// Scene storage, Embree plumbing and the frame pipeline. One renderer per process, single threaded:
// the film is rendered by running several processes on different shots.
#include <embree4/rtcore.h>
#include <vector>
#include <cstring>
#include <cmath>
#include <cstdio>
#include <algorithm>
#include <chrono>
#include "rt_ispc.h"
using namespace ispc; using std::vector;
struct InstIn { float m[12]; int mesh, mat; float tint[3]; float emit, off; int mask; };
struct FrameIn {
  float cp[3], cr[3], cu[3], cf[3]; float tx, ty; int cut, frame; float time; int nl; Light lights[8]; Env env; float amb[3];
  float fogcol[3]; float fogden, fogh0, fogfall, fogmax; float fogglow[3]; float glowy, glowr; int nsh, ngi; float gimax, giclamp; float scroll, heat;
  float volden, volfall, volh0, volg, volnoise; int volsteps; float volmax; float volcol[3];
  float shutter, foc, ap, cocmax, bloom; int aa, prewarm, dofN, mbN; Grade grade;
};
struct PartIn { float p[3], q[3]; float r; float col[3]; float a; int type; };
struct MeshS { vector<float> V, Vp, N, UV, C; vector<unsigned> F; vector<uint16_t> FM; ::RTCScene sc = nullptr; ::RTCGeometry g = nullptr; bool dyn = false; };
struct TexS { vector<float> px; int w, h; };
static ::RTCDevice dev; static ::RTCScene top; static vector<MeshS *> ms; static vector<Mesh> md; static vector<Inst> is; static vector<InstIn> isIn; static vector<::RTCGeometry> ig; static vector<Mat> mt; static vector<TexS *> tx; static vector<Tex> td;
static Scn S; static HBuf B; static FBuf F; static vector<float> bn; static vector<vector<float>> store; static bool have = false; static int W, H; static double tim[12];
static double now() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
static float *buf(size_t n) { store.emplace_back(n + 64, 0.f); float *p = store.back().data(); return (float *)(((uintptr_t)p + 63) & ~(uintptr_t)63); }
static float *mb[3], *hs[4], *ho[4], *vb[5], *vt2[4], *tmx, *tmy; static vector<float *> bl[3]; static vector<int> blw, blh; static int tw, th; static const int TS = 24;
static float *sc2[5];
extern "C" {
void rt_init(int w, int h, const float *noise) {
  W = w; H = h; dev = rtcNewDevice("threads=1,verbose=0,isa=avx512,frequency_level=simd512"); top = nullptr; bn.assign(noise, noise + 4096); store.reserve(400);
  F.w = w; F.h = h; float **fp[] = {&F.r, &F.g, &F.b, &F.z, &F.vx, &F.vy, &F.nx, &F.ny, &F.nz}; for (auto p : fp) *p = buf(w * h); F.id = (int *)buf(w * h); F.edge = (int *)buf(w * h + 64);
  B.w = w / 2; B.h = h / 2; B.sw = B.w + 32; size_t n = (size_t)B.sw * (B.h + 32); float **bp[] = {&B.z, &B.px, &B.py, &B.pz, &B.nx, &B.ny, &B.nz, &B.vx, &B.vy, &B.len, &B.hz, &B.hnx, &B.hny, &B.hnz, &B.hlen}; for (auto p : bp) *p = buf(n); for (int c = 0; c < 5; c++) { B.c[c] = buf(n); B.hc[c] = buf(n); B.t[c] = buf(n); sc2[c] = buf(n); }
  for (size_t i = 0; i < n; i++) B.z[i] = B.hz[i] = 1e30f;
  for (int i = 0; i < 3; i++) mb[i] = buf(w * h); for (int i = 0; i < 4; i++) { hs[i] = buf(w * h / 4); ho[i] = buf(w * h / 4); vt2[i] = buf(w * h / 16); } for (int i = 0; i < 5; i++) vb[i] = buf(w * h / 16 + 64);
  tw = (w + TS - 1) / TS; th = (h + TS - 1) / TS; tmx = buf(tw * th * 2); tmy = buf(tw * th * 2); int bw = w, bh = h; for (int l = 0; l < 7; l++) { bw = (bw + 1) / 2; bh = (bh + 1) / 2; blw.push_back(bw); blh.push_back(bh); for (int c = 0; c < 3; c++) bl[c].push_back(buf(bw * bh)); }
}
void rt_reset() { for (auto g : ig) rtcReleaseGeometry(g); ig.clear(); if (top) rtcReleaseScene(top); top = rtcNewScene(dev); rtcSetSceneFlags(top, ::RTC_SCENE_FLAG_DYNAMIC); rtcSetSceneBuildQuality(top, ::RTC_BUILD_QUALITY_MEDIUM); for (auto m : ms) { if (m->g) rtcReleaseGeometry(m->g); if (m->sc) rtcReleaseScene(m->sc); delete m; } ms.clear(); md.clear(); is.clear(); isIn.clear(); for (auto t : tx) delete t; tx.clear(); td.clear(); mt.clear(); have = false; }
int rt_mesh(int nv, const float *V, const float *N, const float *UV, const float *C, int nf, const unsigned *Fi, const uint16_t *FM, int dyn) {
  auto m = new MeshS; m->V.assign(V, V + 3 * nv); m->V.resize(3 * nv + 4); if (N) m->N.assign(N, N + 3 * nv); if (UV) m->UV.assign(UV, UV + 2 * nv); if (C) m->C.assign(C, C + 3 * nv); m->F.assign(Fi, Fi + 3 * nf); if (FM) m->FM.assign(FM, FM + nf); else m->FM.assign(nf, 0); m->dyn = dyn; if (dyn) m->Vp = m->V;
  m->sc = rtcNewScene(dev); rtcSetSceneFlags(m->sc, dyn ? ::RTC_SCENE_FLAG_DYNAMIC : ::RTC_SCENE_FLAG_ROBUST); rtcSetSceneBuildQuality(m->sc, dyn ? ::RTC_BUILD_QUALITY_LOW : ::RTC_BUILD_QUALITY_MEDIUM); m->g = rtcNewGeometry(dev, ::RTC_GEOMETRY_TYPE_TRIANGLE); rtcSetGeometryBuildQuality(m->g, dyn ? ::RTC_BUILD_QUALITY_REFIT : ::RTC_BUILD_QUALITY_MEDIUM);
  rtcSetSharedGeometryBuffer(m->g, ::RTC_BUFFER_TYPE_VERTEX, 0, ::RTC_FORMAT_FLOAT3, m->V.data(), 0, 12, nv); rtcSetSharedGeometryBuffer(m->g, ::RTC_BUFFER_TYPE_INDEX, 0, ::RTC_FORMAT_UINT3, m->F.data(), 0, 12, nf); rtcSetGeometryMask(m->g, 0xFFFFFFFF); rtcCommitGeometry(m->g); rtcAttachGeometryByID(m->sc, m->g, 0); rtcCommitScene(m->sc);
  ms.push_back(m); Mesh d; d.V = m->V.data(); d.Vp = dyn ? m->Vp.data() : nullptr; d.N = N ? m->N.data() : nullptr; d.UV = UV ? m->UV.data() : nullptr; d.C = C ? m->C.data() : nullptr; d.F = m->F.data(); d.FM = m->FM.data(); md.push_back(d); return (int)ms.size() - 1;
}
void rt_mesh_update(int id, const float *V, const float *N, int cut) { auto m = ms[id]; size_t n = m->V.size() - 4; if (cut) memcpy(m->Vp.data(), V, 4 * n); else memcpy(m->Vp.data(), m->V.data(), 4 * n); memcpy(m->V.data(), V, 4 * n); if (N && m->N.size()) memcpy(m->N.data(), N, 4 * n); rtcUpdateGeometryBuffer(m->g, ::RTC_BUFFER_TYPE_VERTEX, 0); rtcCommitGeometry(m->g); rtcCommitScene(m->sc); }
void rt_mats(int n, const Mat *m) { mt.assign(m, m + n); }
int rt_tex(int w, int h, const float *p) { auto t = new TexS; t->w = w; t->h = h; t->px.assign(p, p + 4 * w * h); tx.push_back(t); Tex d; d.px = t->px.data(); d.w = w; d.h = h; td.push_back(d); return (int)tx.size() - 1; }
void rt_insts(int n, const InstIn *a, int cut) {
  int old = (int)is.size(); is.resize(n); isIn.resize(n);
  for (int i = 0; i < n; i++) {
    const InstIn &q = a[i]; Inst &d = is[i]; bool fresh = i >= old; if (i < old && isIn[i].mesh != q.mesh) { rtcDetachGeometry(top, i); rtcReleaseGeometry(ig[i]); fresh = true; }
    bool moved = fresh || memcmp(isIn[i].m, q.m, 48) || isIn[i].mask != q.mask; if (fresh || cut || (q.mask & 256)) memcpy(d.p, q.m, 48); else memcpy(d.p, d.m, 48); memcpy(d.m, q.m, 48);
    if (moved) { const float *m = q.m; // inverse transpose, scale-free up to normalisation
      float a00 = m[0], a01 = m[1], a02 = m[2], a10 = m[4], a11 = m[5], a12 = m[6], a20 = m[8], a21 = m[9], a22 = m[10]; float c[9] = {a11 * a22 - a12 * a21, a12 * a20 - a10 * a22, a10 * a21 - a11 * a20, a02 * a21 - a01 * a22, a00 * a22 - a02 * a20, a01 * a20 - a00 * a21, a01 * a12 - a02 * a11, a02 * a10 - a00 * a12, a00 * a11 - a01 * a10}; float det = a00 * c[0] + a01 * c[1] + a02 * c[2]; float s = det < 0 ? -1.f : 1.f; float mxv = 0; for (float v : c) mxv = std::max(mxv, std::fabs(v)); s /= std::max(mxv, 1e-30f); for (int k = 0; k < 9; k++) d.n[k] = c[k] * s; }
    d.mesh = q.mesh; d.mat = q.mat; memcpy(d.tint, q.tint, 12); d.emit = q.emit; d.off = q.off;
    if (fresh) { ::RTCGeometry g = rtcNewGeometry(dev, ::RTC_GEOMETRY_TYPE_INSTANCE); rtcSetGeometryInstancedScene(g, ms[q.mesh]->sc); rtcSetGeometryTimeStepCount(g, 1); if (i < (int)ig.size()) ig[i] = g; else ig.push_back(g); rtcAttachGeometryByID(top, g, i); }
    if (moved || ms[q.mesh]->dyn) { rtcSetGeometryMask(ig[i], q.mask & 255); rtcSetGeometryTransform(ig[i], 0, ::RTC_FORMAT_FLOAT3X4_ROW_MAJOR, q.m); rtcCommitGeometry(ig[i]); }
    isIn[i] = q;
  }
  for (int i = n; i < old; i++) { rtcDetachGeometry(top, i); rtcReleaseGeometry(ig[i]); } if (n < old) ig.resize(n); rtcCommitScene(top);
}
static void light(bool cont, int extra) {
  half_pass(&S, &B, cont ? 1 : 0); size_t n = (size_t)B.sw * (B.h + 32);
  std::swap(B.z, B.z); memcpy(B.hz, B.z, 4 * n); // history stores depth measured in the camera that made it
  memcpy(B.hnx, B.nx, 4 * n); memcpy(B.hny, B.ny, 4 * n); memcpy(B.hnz, B.nz, 4 * n); memcpy(B.hlen, B.len, 4 * n);
  atrous(&B, B.c, B.t, 1, 0.012f, 0, 5); for (int c = 0; c < 5; c++) memcpy(B.hc[c], c < 2 ? B.c[c] : B.t[c], 4 * n); if (extra) return;
  atrous(&B, B.t, B.c, 2, 0.012f, 0, 5); atrous(&B, B.c, B.t, 4, 0.012f, 2, 5); atrous(&B, B.t, B.c, 1, 0.012f, 2, 5);
}
static void copy(const FrameIn *f) {
  S.rtc = (decltype(S.rtc))top; S.meshes = md.data(); S.insts = is.data(); S.mats = mt.data(); S.texs = td.data(); S.bn = bn.data(); S.W = W; S.H = H; Cam c; memcpy(c.pos, f->cp, 12); memcpy(c.right, f->cr, 12); memcpy(c.up, f->cu, 12); memcpy(c.fwd, f->cf, 12); c.tx = f->tx; c.ty = f->ty; S.camp = (f->cut || !have) ? c : S.cam; S.cam = c;
  memcpy(S.lights, f->lights, sizeof S.lights); S.nl = f->nl; S.env = f->env; memcpy(S.amb, f->amb, 12); memcpy(S.fogcol, f->fogcol, 12); S.fogden = f->fogden; S.fogh0 = f->fogh0; S.fogfall = f->fogfall; S.fogmax = f->fogmax; memcpy(S.fogglow, f->fogglow, 12); S.glowy = f->glowy; S.glowr = f->glowr; S.nsh = f->nsh; S.ngi = f->ngi; S.gimax = f->gimax; S.giclamp = f->giclamp; S.scroll = f->scroll; S.heat = f->heat; S.time = f->time; S.frame = f->frame;
  S.volden = f->volden; S.volfall = f->volfall; S.volh0 = f->volh0; S.volg = f->volg; S.volnoise = f->volnoise; S.volsteps = f->volsteps; S.volmax = f->volmax; memcpy(S.volcol, f->volcol, 12);
}
static void splat(const FrameIn *f, int n, const PartIn *P) {
  const float *cp = f->cp; float fy = H * 0.5f / f->ty, fx = W * 0.5f / f->tx;
  for (int i = 0; i < n; i++) { const PartIn &p = P[i]; float a[2], b[2], z0 = 0; bool ok = true;
    for (int k = 0; k < 2; k++) { const float *w = k ? p.q : p.p; const Cam &c = k ? S.camp : S.cam; float q[3] = {w[0] - c.pos[0], w[1] - c.pos[1], w[2] - c.pos[2]}; float z = q[0] * c.fwd[0] + q[1] * c.fwd[1] + q[2] * c.fwd[2]; if (z < 0.02f) { ok = false; break; } float x = q[0] * c.right[0] + q[1] * c.right[1] + q[2] * c.right[2], y = q[0] * c.up[0] + q[1] * c.up[1] + q[2] * c.up[2]; float *o = k ? b : a; o[0] = W * 0.5f + x / z * fx; o[1] = H * 0.5f - y / z * fy; if (!k) z0 = z; }
    if (!ok) continue; float r = p.r < 0 ? -p.r : p.r * fy / z0; float coc = (f->ap > 0 && p.r >= 0) ? std::min(std::fabs(f->ap * 2 * (z0 - f->foc) / z0), f->cocmax * 2) : 0; float rr = std::max(r + coc, 0.75f); float dx = (b[0] - a[0]) * f->shutter, dy = (b[1] - a[1]) * f->shutter; float dl = std::sqrt(dx * dx + dy * dy); if (dl > 260) { dx *= 260 / dl; dy *= 260 / dl; dl = 260; }
    float area = std::min(1.f, (r * r) / (rr * rr)) * (rr * 3.1416f / (rr * 3.1416f + 2 * dl)); float al = p.a * area; if (p.type == 0) al = std::min(al, 1.f); if (al < 0.0015f) continue; float x1 = a[0] + dx, y1 = a[1] + dy; int X0 = std::max(0, (int)(std::min(a[0], x1) - rr - 1)), X1 = std::min(W - 1, (int)(std::max(a[0], x1) + rr + 1)), Y0 = std::max(0, (int)(std::min(a[1], y1) - rr - 1)), Y1 = std::min(H - 1, (int)(std::max(a[1], y1) + rr + 1)); if (p.type != 2 && (X1 - X0 > 900 || Y1 - Y0 > 900)) continue;
    float il = dl > 0.01f ? 1 / (dl * dl) : 0; float soft = std::max(1.0f, rr * (coc > 1 ? 0.25f : 0.6f));
    for (int y = Y0; y <= Y1; y++) for (int x = X0; x <= X1; x++) { int j = y * W + x; bool hid = F.z[j] < z0; if (hid && p.type != 2) continue; float px = x + 0.5f - a[0], py = y + 0.5f - a[1]; float t = std::min(1.f, std::max(0.f, (px * dx + py * dy) * il)); float ex = px - t * dx, ey = py - t * dy; float d = std::sqrt(ex * ex + ey * ey); float c; if (p.type == 2) { c = (std::exp(-4.8f * d * d / (rr * rr)) - 0.008f) * (hid ? 0.6f : 1.f); if (c <= 0) continue; } else c = (rr - d) / soft + 0.3f; if (c <= 0) continue; c = std::min(c, 1.f) * al; if (p.type == 0) { F.r[j] += (p.col[0] - F.r[j]) * c; F.g[j] += (p.col[1] - F.g[j]) * c; F.b[j] += (p.col[2] - F.b[j]) * c; } else { F.r[j] += p.col[0] * c; F.g[j] += p.col[1] * c; F.b[j] += p.col[2] * c; } }
  }
}
void rt_render(const FrameIn *f, int np, const PartIn *P, unsigned char *out) {
  double t0 = now(); copy(f); 
  if (f->cut || !have) { for (int k = 0; k < f->prewarm; k++) { S.frame = f->frame - f->prewarm + k; light(k > 0, 1); } S.frame = f->frame; light(f->prewarm > 0, 0); } else light(true, 0); have = true; double t1 = now(); tim[0] += t1 - t0;
  full_pass(&S, &B, &F); double t2 = now(); tim[1] += t2 - t1; if (f->aa > 0) { int n = find_edges(&F, f->shutter, f->foc, f->ap); aa_pass(&S, &B, &F, n, n > W * H / 7 ? std::min(f->aa, 2) : f->aa); tim[8] += n; } double t3 = now(); tim[2] += t3 - t2;
  if (f->volden > 0) { int w = W / 4, h = H / 4; vol_pass(&S, w, h, vb[0], vb[1], vb[2], vb[3], vb[4]); for (int c = 0; c < 4; c++) { vol_blur(w, h, vb[c], vt2[0], vb[4], 1); vol_blur(w, h, vt2[0], vb[c], vb[4], 0); } vol_apply(&F, w, h, vb[0], vb[1], vb[2], vb[3], vb[4], f->volmax); } double t4 = now(); tim[3] += t4 - t3;
  if (f->shutter > 0) { float mx = 0.11f * H; tilemax(&F, TS, tw, th, tmx, tmy, f->shutter, mx); float *ax = tmx + tw * th, *ay = tmy + tw * th; float any = 0; for (int j = 0; j < th; j++) for (int i = 0; i < tw; i++) { float bm = -1, bx = 0, by = 0; for (int q = -3; q <= 3; q++) for (int p = -3; p <= 3; p++) { int a = i + p, b = j + q; if (a < 0 || b < 0 || a >= tw || b >= th) continue; float x = tmx[b * tw + a], y = tmy[b * tw + a]; float m = x * x + y * y; float l = std::sqrt(m); if (std::max(std::abs(p), std::abs(q)) > 1 && l * 0.5f < (std::max(std::abs(p), std::abs(q)) - 1) * TS) continue; if (m > bm) { bm = m; bx = x; by = y; } } ax[j * tw + i] = bx; ay[j * tw + i] = by; any = std::max(any, bm); }
    if (any > 0.4f) { motion_blur(&F, mb, TS, tw, th, ax, ay, f->shutter, mx, f->mbN, bn.data(), f->frame); std::swap(F.r, mb[0]); std::swap(F.g, mb[1]); std::swap(F.b, mb[2]); } } double t5 = now(); tim[4] += t5 - t4;
  if (f->ap > 0) { coc_half(&F, hs, f->foc, f->ap, f->cocmax); dof_gather(W / 2, H / 2, hs, ho, f->dofN, f->cocmax, bn.data()); dof_smooth(W / 2, H / 2, ho, hs); dof_smooth(W / 2, H / 2, hs, ho); dof_mix(&F, ho, f->foc, f->ap, f->cocmax); } double t6 = now(); tim[5] += t6 - t5;
  if (np > 0) splat(f, np, P);
  if (f->bloom > 0) { float *src[3] = {F.r, F.g, F.b}; for (int c = 0; c < 3; c++) { down2(src[c], W, H, bl[c][0], blw[0], blh[0]); for (size_t l = 1; l < blw.size(); l++) down2(bl[c][l - 1], blw[l - 1], blh[l - 1], bl[c][l], blw[l], blh[l]); for (size_t l = blw.size() - 1; l > 0; l--) up2add(bl[c][l - 1], blw[l - 1], blh[l - 1], bl[c][l], blw[l], blh[l], 0.62f, 0.45f); up2add(src[c], W, H, bl[c][0], blw[0], blh[0], f->bloom, 1 - f->bloom); } } double t7 = now(); tim[6] += t7 - t6;
  finish(&F, &f->grade, out, bn.data(), f->frame); tim[7] += now() - t7;
}
void rt_times(double *o) { memcpy(o, tim, sizeof tim); memset(tim, 0, sizeof tim); }
void rt_depth(float *o) { memcpy(o, F.z, 4 * (size_t)W * H); }
int rt_sizes(int *o) { o[0] = sizeof(FrameIn); o[1] = sizeof(InstIn); o[2] = sizeof(Mat); o[3] = sizeof(PartIn); o[4] = sizeof(Light); o[5] = sizeof(Env); o[6] = sizeof(Grade); return 7; }
}
