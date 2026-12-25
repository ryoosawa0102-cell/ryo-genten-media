#include "common.isph"
#include "shade.isph"
// ---------- half resolution: geometry + lighting samples ----------
static inline float3 camray(const uniform Scn *uniform S, float px, float py, uniform float w, uniform float h) {
  float u = (px / w * 2 - 1) * S->cam.tx; float v = (1 - py / h * 2) * S->cam.ty; return norm(mku(S->cam.fwd) + mku(S->cam.right) * u + mku(S->cam.up) * v);
}
export void half_pass(const uniform Scn *uniform S, uniform HBuf *uniform B, uniform int pass) {
  uniform int w = B->w; uniform int h = B->h; uniform int sw = B->sw; uniform float3 co = mku(S->cam.pos); uniform float3 fw = mku(S->cam.fwd);
  foreach_tiled (y = 0 ... h, x = 0 ... w) {
    int i = (y + PADH) * sw + x + PADH; Prim r; float3 d = camray(S, x + 0.5f, y + 0.5f, w, h); trace_prim(S, co, d, false, r);
    if (!r.hit) { B->z[i] = 1e30f; B->px[i] = 0; B->nx[i] = 0; B->ny[i] = 0; B->nz[i] = 0; B->c[0][i] = 1; B->c[1][i] = 1; B->c[2][i] = 0; B->c[3][i] = 0; B->c[4][i] = 0; B->len[i] = 0; }
    else {
      Surf s = r.s; float3 p = s.p; float3 n = s.n; uniform int nsh = S->nsh; uniform int ngi = S->ngi; float v0 = 0; float v1 = 0; float3 E = mk(0, 0, 0); 
      foreach_unique (mi in s.mat) { }
      float wrap = S->mats[s.mat].sss; 
      if (S->nl > 0) for (uniform int k = 0; k < nsh; k++) { float3 ld; float dist; float3 e = light_e(&S->lights[0], p, n, bnoise(S, x, y, 2 * k), bnoise(S, x, y, 2 * k + 1), wrap, ld, dist); if (lum(e) > 1e-5f && S->lights[0].shadow) v0 += shadow(S, p, s.ng, ld, dist); else v0 += 1; }
      if (S->nl > 1) for (uniform int k = 0; k < nsh; k++) { float3 ld; float dist; float3 e = light_e(&S->lights[1], p, n, bnoise(S, x, y, 2 * k + 9), bnoise(S, x, y, 2 * k + 10), wrap, ld, dist); if (lum(e) > 1e-5f && S->lights[1].shadow) v1 += shadow(S, p, s.ng, ld, dist); else v1 += 1; }
      for (uniform int l = 2; l < S->nl; l++) { float3 ld; float dist; float3 e = light_e(&S->lights[l], p, n, bnoise(S, x, y, 19 + 2 * l), bnoise(S, x, y, 20 + 2 * l), wrap, ld, dist); if (lum(e) > 1e-4f) { if (S->lights[l].shadow) e = e * shadow(S, p, s.ng, ld, dist); E = E + e; } }
      float3 t, b; onb(n, t, b); bool doG = !((pass > 0) && (((x + y + S->frame) & 1) != 0)); float3 Eg = mk(0, 0, 0);
      cif (doG) for (uniform int g = 0; g < ngi; g++) { float u1 = bnoise(S, x, y, 40 + 5 * g); float u2 = bnoise(S, x, y, 41 + 5 * g); u1 = (u1 + g) / ngi; float rr = sqrt(u1); float ph = 2 * PI * u2; float3 gd = norm(t * (rr * cos(ph)) + b * (rr * sin(ph)) + n * sqrt(max(0.0f, 1 - u1))); 
        Eg = Eg + indirect(S, p + s.ng * 2e-3f, gd, S->gimax, bnoise(S, x, y, 42 + 5 * g), bnoise(S, x, y, 43 + 5 * g), bnoise(S, x, y, 44 + 5 * g), false, false) * (1.0f / ngi); }
      B->z[i] = dot(p - co, fw) * 1.0f; B->px[i] = p.x; B->py[i] = p.y; B->pz[i] = p.z; B->nx[i] = n.x; B->ny[i] = n.y; B->nz[i] = n.z; if (S->mats[s.mat].flags & F_GLASS) B->z[i] = r.t; else if (r.trans.x < 0.999f) B->z[i] = r.t * dot(d, fw);
      float c0 = v0 / nsh; float c1 = v1 / nsh; float c2 = E.x + Eg.x; float c3 = E.y + Eg.y; float c4 = E.z + Eg.z; float len = 1; bool lost = !doG;
      // temporal reuse: where was this point last frame?
      uniform float3 pc = mku(S->camp.pos); float3 q = s.pp - pc; float qz = dot(q, mku(S->camp.fwd)); 
      if (pass > 0 && qz > 1e-3f) {
        float hx = (dot(q, mku(S->camp.right)) / (qz * S->camp.tx) * 0.5f + 0.5f) * w - 0.5f; float hy = (0.5f - dot(q, mku(S->camp.up)) / (qz * S->camp.ty) * 0.5f) * h - 0.5f; 
        if (hx > -0.5f && hy > -0.5f && hx < w - 0.5f && hy < h - 0.5f) {
          int xi = (int)floor(hx); int yi = (int)floor(hy); float fx = hx - xi; float fy = hy - yi; float sw_ = 0; float hl = 0; float a0 = 0; float a1 = 0; float a2 = 0; float a3 = 0; float a4 = 0;
          for (uniform int k = 0; k < 4; k++) { int j = (yi + (k >> 1) + PADH) * sw + xi + (k & 1) + PADH; float zz = B->hz[j]; float ww = ((k & 1) ? fx : 1 - fx) * ((k >> 1) ? fy : 1 - fy); float nd = B->hnx[j] * n.x + B->hny[j] * n.y + B->hnz[j] * n.z; ww = (abs(zz - qz) < 0.06f * qz + 0.01f && nd > 0.75f) ? ww : 0.0f;
            if (ww > 0) { sw_ += ww; a0 += ww * B->hc[0][j]; a1 += ww * B->hc[1][j]; a2 += ww * B->hc[2][j]; a3 += ww * B->hc[3][j]; a4 += ww * B->hc[4][j]; hl += ww * B->hlen[j]; } }
          if (sw_ > 0.02f) { float iw = 1 / sw_; len = min(hl * iw + 1, 14.0f); float al = 1 / len; float as = max(al, 0.16f); if (!doG) { al = 0; len = max(len - 1, 1.0f); lost = false; } c0 = mix(a0 * iw, c0, as); c1 = mix(a1 * iw, c1, as); c2 = mix(a2 * iw, c2, al); c3 = mix(a3 * iw, c3, al); c4 = mix(a4 * iw, c4, al); }
        }
      }
      cif (lost) { float3 gd = norm(n + mk(bnoise(S, x, y, 40), bnoise(S, x, y, 41), bnoise(S, x, y, 42)) * 1.6f - 0.8f); float3 g1 = indirect(S, p + s.ng * 2e-3f, gd, S->gimax, bnoise(S, x, y, 42), bnoise(S, x, y, 43), bnoise(S, x, y, 44), false, false); c2 += g1.x; c3 += g1.y; c4 += g1.z; }
      B->c[0][i] = c0; B->c[1][i] = c1; B->c[2][i] = c2; B->c[3][i] = c3; B->c[4][i] = c4; B->len[i] = len;
    }
  }
}
// edge-aware blur, one a-trous level. src/dst hold the 5 channels
export void atrous(uniform HBuf *uniform B, uniform float *uniform src[5], uniform float *uniform dst[5], uniform int step, uniform float szn, uniform int c0, uniform int c1) {
  uniform int w = B->w; uniform int h = B->h; uniform int sw = B->sw; uniform float kr[3] = {0.375f, 0.25f, 0.0625f};
  for (uniform int y = 0; y < h; y++) {
    uniform int row = (y + PADH) * sw + PADH;
    foreach (x = 0 ... w) {
      int i = row + x; float z = B->z[i];
      if (z > 1e29f) { for (uniform int c = c0; c < c1; c++) dst[c][i] = src[c][i]; }
      else {
        float nx = B->nx[i]; float ny = B->ny[i]; float nz = B->nz[i]; float px = B->px[i]; float py = B->py[i]; float pz = B->pz[i]; float isz = 1.0f / (szn * z * step + 1e-4f); float ws = kr[0] * kr[0]; float a[5]; for (uniform int c = c0; c < c1; c++) a[c] = src[c][i] * ws; float li = src[c0][i];
        for (uniform int dy = -2; dy <= 2; dy++) { uniform int yy = y + dy * step; if (yy < 0 || yy >= h) continue; 
          for (uniform int dx = -2; dx <= 2; dx++) { if (dx == 0 && dy == 0) continue; uniform int o = dy * step * sw + dx * step; uniform float kk = kr[abs(dx)] * kr[abs(dy)];
            float zz = B->z[i + o]; float pd = abs((B->px[i + o] - px) * nx + (B->py[i + o] - py) * ny + (B->pz[i + o] - pz) * nz); float nd = max(0.0f, B->nx[i + o] * nx + B->ny[i + o] * ny + B->nz[i + o] * nz); nd *= nd; nd *= nd; nd *= nd; float ww = kk * nd * max(0.0f, 1 - pd * isz); ww = zz > 1e29f ? 0.0f : ww; ww = abs(zz - z) > 0.12f * z ? 0.0f : ww;
            ws += ww; for (uniform int c = c0; c < c1; c++) a[c] += ww * src[c][i + o]; } }
        float iw = 1 / ws; for (uniform int c = c0; c < c1; c++) dst[c][i] = a[c] * iw;
      }
    }
  }
}
// ---------- full resolution ----------
struct Out { float3 c; float z, vx, vy; int id; float3 n; };
static void sample_px(const uniform Scn *uniform S, const uniform HBuf *uniform B, float px, float py, Out &o) {
  uniform float3 co = mku(S->cam.pos); uniform float3 fw = mku(S->cam.fwd); float3 d = camray(S, px, py, S->W, S->H); Prim r; trace_prim(S, co, d, true, r); float3 L; float3 wp;
  if (!r.hit) { L = envc(S, r.d, true); cif (S->env.aurora > 0) L = L + aurora(S, r.d, 0.5f + 0.5f * sin(px * 12.9898f + py * 78.233f)) * S->env.aurora; if (S->fogden > 0) L = fogmix(S, L, r.o, r.d, 1e4f); o.z = 1e30f; o.id = -1; o.n = mk(0, 0, 0); wp = co + d * 1e5f; float3 q = mku(S->camp.pos) + d * 1e5f; r.s.pp = q; r.s.p = wp; }
  else {
    Surf s = r.s; float cosv = max(-dot(s.n, r.d), 0.15f); float foot = r.t * 2 * S->cam.ty / S->H / cosv; MEv m; eval_mat(S, s, r.d, foot, false, m);
    // bilateral fetch from the half-res light buffer
    uniform int w = B->w; uniform int h = B->h; uniform int sw = B->sw; float hx = px * 0.5f - 0.5f; float hy = py * 0.5f - 0.5f; int xi = (int)floor(hx); int yi = (int)floor(hy); float fx = hx - xi; float fy = hy - yi; float ws = 0; float a[5]; for (uniform int c = 0; c < 5; c++) a[c] = 0; float best = 1e30f; float bb[5]; for (uniform int c = 0; c < 5; c++) bb[c] = 0.5f;
    for (uniform int k = 0; k < 4; k++) { int j = (clamp(yi + (k >> 1), 0, h - 1) + PADH) * sw + clamp(xi + (k & 1), 0, w - 1) + PADH; float zz = B->z[j]; if (zz < 1e29f) { float3 dp = mk(B->px[j], B->py[j], B->pz[j]) - s.p; float pd = abs(dot(dp, s.n)); float nd = sat(B->nx[j] * s.n.x + B->ny[j] * s.n.y + B->nz[j] * s.n.z); float e = pd / (foot * 6 + 1e-3f) + 3 * (1 - nd) + 0.02f * len3(dp) / (foot + 1e-4f); float ww = (((k & 1) ? fx : 1 - fx) * ((k >> 1) ? fy : 1 - fy) + 0.02f) * exp(-min(e, 30.0f)); ws += ww; for (uniform int c = 0; c < 5; c++) a[c] += ww * B->c[c][j]; if (e < best) { best = e; for (uniform int c = 0; c < 5; c++) bb[c] = B->c[c][j]; } } }
    if (ws > 1e-4f) { for (uniform int c = 0; c < 5; c++) a[c] /= ws; } else for (uniform int c = 0; c < 5; c++) a[c] = bb[c];
    float3 E = mk(a[2], a[3], a[4]); float3 V = -1.0f * r.d; float3 dif = E; float3 spc = mk(0, 0, 0); float f0 = m.metal > 0.5f ? 0.0f : 0.04f; float3 sc = mix3(mk(1, 1, 1), m.alb * 1.6f, m.metal); 
    for (uniform int l = 0; l < S->nl; l++) { float3 ld; float dist; float3 e = light_e(&S->lights[l], s.p, m.n, 0.0f, 0.0f, m.sss, ld, dist); float vis = l == 0 ? a[0] : l == 1 ? a[1] : 0.8f; if (l < 2) { float geo = m.sss > 0 ? 1.0f : ss(-0.05f, 0.12f, dot(s.ng, ld)); dif = dif + e * (vis * geo); } if (m.spec > 0) { float nl = max(dot(m.n, ld), 0.02f); spc = spc + e * (vis * min(ggx(m.n, V, ld, m.rough, mix(f0, 0.7f, m.metal)) / nl, 30.0f)); } }
    float amod = 0.72f + 0.28f * dot(m.n, s.n); dif = dif * amod; L = m.emi + m.alb * dif * (1 - 0.85f * m.metal);
    cif (m.spec > 0) { float cs = sat(dot(m.n, V)); float F = fres(cs, mix(0.04f, 0.65f, m.metal)) * (1 - 0.6f * m.rough); cif ((S->mats[s.mat].flags & F_REFL) != 0) { float3 rd = r.d + m.n * (2 * cs); float nd = dot(rd, s.ng); if (nd < 0.02f) rd = rd + s.ng * (0.02f - nd); spc = spc + indirect(S, s.p + s.ng * 2e-3f, norm(rd), 1e5f, 0.5f, 0.5f, 0.5f, true, true) * F; } else spc = spc + E * F * 0.6f; L = L + spc * sc * m.spec; }
    if (S->fogden > 0) L = fogmix(S, L, r.o, r.d, len3(s.p - r.o));
    o.z = r.t * dot(d, fw); o.id = s.inst * 64 + s.mat; o.n = s.n; wp = s.p;
  }
  o.c = L * r.trans + r.add; o.c.x = min(max(o.c.x, 0.0f), 60.0f); o.c.y = min(max(o.c.y, 0.0f), 60.0f); o.c.z = min(max(o.c.z, 0.0f), 60.0f);
  // motion of this point across the frame, in pixels
  float3 q1 = r.s.pp - mku(S->camp.pos); float z1 = max(dot(q1, mku(S->camp.fwd)), 1e-3f); float x1 = (dot(q1, mku(S->camp.right)) / (z1 * S->camp.tx) * 0.5f + 0.5f) * S->W; float y1 = (0.5f - dot(q1, mku(S->camp.up)) / (z1 * S->camp.ty) * 0.5f) * S->H;
  float3 q0 = wp - co; float z0 = max(dot(q0, fw), 1e-3f); float x0 = (dot(q0, mku(S->cam.right)) / (z0 * S->cam.tx) * 0.5f + 0.5f) * S->W; float y0 = (0.5f - dot(q0, mku(S->cam.up)) / (z0 * S->cam.ty) * 0.5f) * S->H; o.vx = x0 - x1; o.vy = y0 - y1;
}
export void full_pass(const uniform Scn *uniform S, const uniform HBuf *uniform B, uniform FBuf *uniform F) {
  uniform int w = S->W; uniform int h = S->H;
  foreach_tiled (y = 0 ... h, x = 0 ... w) { Out o; int i = y * w + x; sample_px(S, B, x + 0.5f, y + 0.5f, o); F->r[i] = o.c.x; F->g[i] = o.c.y; F->b[i] = o.c.z; F->z[i] = o.z; F->vx[i] = o.vx; F->vy[i] = o.vy; F->id[i] = o.id; F->nx[i] = o.n.x; F->ny[i] = o.n.y; F->nz[i] = o.n.z; }
}
export uniform int find_edges(const uniform FBuf *uniform F, uniform float shut, uniform float foc, uniform float ap) {
  uniform int w = F->w; uniform int h = F->h; uniform int n = 0;
  for (uniform int y = 0; y < h; y++) foreach (x = 0 ... w) {
    int i = y * w + x; int xl = max(x - 1, 0); int xr = min(x + 1, w - 1); int yu = max(y - 1, 0) * w; int yd = min(y + 1, h - 1) * w; int j[4]; j[0] = y * w + xl; j[1] = y * w + xr; j[2] = yu + x; j[3] = yd + x; bool e = false; float z = F->z[i]; float mvx = F->vx[i] * shut; float mvy = F->vy[i] * shut; float zc = min(z, 1e7f); bool fast = mvx * mvx + mvy * mvy > 36.0f || abs(ap * (zc - foc) / zc) > 1.3f; // smeared by motion anyway
    cif (!fast) { float l = F->r[i] * 0.3f + F->g[i] * 0.6f + F->b[i] * 0.1f;
    for (uniform int k = 0; k < 4; k++) { int q = j[k]; float zz = F->z[q]; float lq = F->r[q] * 0.3f + F->g[q] * 0.6f + F->b[q] * 0.1f; e = e || F->id[q] != F->id[i] || (z < 1e29f && (F->nx[q] * F->nx[i] + F->ny[q] * F->ny[i] + F->nz[q] * F->nz[i] < 0.93f || abs(zz - z) > 0.06f * z)) || abs(l - lq) > 0.25f * (l + lq) + 0.03f; } }
    if (e) n += packed_store_active(&F->edge[n], i);
  }
  return n;
}
export void aa_pass(const uniform Scn *uniform S, const uniform HBuf *uniform B, uniform FBuf *uniform F, uniform int n, uniform int ns) {
  uniform int w = S->W; uniform float jx[8] = {0.375f, -0.125f, 0.125f, -0.375f, 0.21f, -0.29f, 0.44f, -0.05f}, jy[8] = {0.125f, 0.375f, -0.375f, -0.125f, -0.44f, -0.21f, 0.33f, 0.08f};
  foreach (k = 0 ... n) {
    int i = F->edge[k]; int x = i % w; int y = i / w; float3 c = mk(F->r[i], F->g[i], F->b[i]); float wt = 1 / (1 + lum(c)); float3 a = c * wt; float ws = wt; float zmin = F->z[i]; float vx = F->vx[i]; float vy = F->vy[i];
    for (uniform int s = 0; s < ns; s++) { Out o; sample_px(S, B, x + 0.5f + jx[s], y + 0.5f + jy[s], o); float k2 = 1 / (1 + lum(o.c)); a = a + o.c * k2; ws += k2; if (o.z < zmin) { zmin = o.z; vx = o.vx; vy = o.vy; } }
    a = a / ws; F->r[i] = a.x; F->g[i] = a.y; F->b[i] = a.z; F->z[i] = zmin; F->vx[i] = vx; F->vy[i] = vy;
  }
}
// ---------- volumetric light at quarter resolution ----------
export void vol_pass(const uniform Scn *uniform S, uniform int w, uniform int h, uniform float *uniform vr, uniform float *uniform vg, uniform float *uniform vb, uniform float *uniform vt, uniform float *uniform vz) {
  uniform float3 co = mku(S->cam.pos); uniform float3 fw = mku(S->cam.fwd); uniform float3 vc = mku(S->volcol); uniform int N = S->volsteps;
  foreach_tiled (y = 0 ... h, x = 0 ... w) {
    float3 d = camray(S, x + 0.5f, y + 0.5f, w, h); RTCRayHit rh; float3 o = co; bool hit = isect(S, o, d, 1e-3f, S->volmax, 1, true, rh); float t1 = hit ? rh.ray.tfar : S->volmax; 
    cif (hit && (S->mats[S->insts[(int)rh.hit.instID[0]].mat < 0 ? 0 : S->insts[(int)rh.hit.instID[0]].mat].flags & F_GLASS) != 0) { hit = isect(S, o, d, t1 + 0.01f, S->volmax, 1, true, rh); t1 = hit ? rh.ray.tfar : S->volmax; }
    float j = bnoise(S, x, y, 90); float3 L = mk(0, 0, 0); float T = 1; float dt = t1 / N;
    for (uniform int k = 0; k < N; k++) {
      float t = (k + j) * dt; float3 p = o + d * t; float den = S->volden; if (S->volfall > 0) den *= exp(-max((p.y - S->volh0) * S->volfall, -4.0f)); if (S->volnoise > 0) { float nz = fbm(p * S->volnoise + mk(S->time * 0.11f, -S->time * 0.05f, S->time * 0.07f), 2); den *= sat(nz * 3.2f - 0.7f) * 1.5f; }
      float3 e = mk(0, 0, 0); uniform int nl = min(S->nl, 4);
      for (uniform int l = 0; l < nl; l++) { if (S->lights[l].pad) continue; float3 ld; float dist; float3 a = light_e(&S->lights[l], p, d, bnoise(S, x, y, 91 + k + l), bnoise(S, x, y, 92 + k + l), 40.0f, ld, dist); if (lum(a) > 1e-4f) { float g = S->volg; float c = dot(d, ld); float ph = (1 - g * g) / pow(max(1 + g * g - 2 * g * c, 1e-3f), 1.5f) * 0.25f; float v = 1; if (S->lights[l].shadow && l < 2) v = shadow(S, p, mk(0, 0, 0), ld, dist); e = e + a * (ph * v); } }
      e = e + mku(S->amb) * 0.25f; float a = 1 - exp(-den * dt); L = L + e * vc * (T * a); T *= 1 - a;
    }
    int i = y * w + x; vr[i] = L.x; vg[i] = L.y; vb[i] = L.z; vt[i] = T; vz[i] = t1 * dot(d, fw);
  }
}
export void vol_blur(uniform int w, uniform int h, const uniform float *uniform a, uniform float *uniform b, const uniform float *uniform z, uniform int horiz) {
  foreach (y = 0 ... h, x = 0 ... w) { int i = y * w + x; float s = 0; float ws = 0; float zi = z[i]; for (uniform int k = -3; k <= 3; k++) { int j = horiz ? y * w + clamp(x + k, 0, w - 1) : clamp(y + k, 0, h - 1) * w + x; float ww = exp(-0.18f * k * k) * (abs(z[j] - zi) < 0.15f * zi + 0.2f ? 1.0f : 0.02f); s += a[j] * ww; ws += ww; } b[i] = s / ws; }
}
export void vol_apply(uniform FBuf *uniform F, uniform int w, uniform int h, const uniform float *uniform vr, const uniform float *uniform vg, const uniform float *uniform vb, const uniform float *uniform vt, const uniform float *uniform vz, uniform float vmax) {
  uniform float sx = (uniform float)w / F->w; uniform float sy = (uniform float)h / F->h;
  foreach (y = 0 ... F->h, x = 0 ... F->w) { int i = y * F->w + x; float hx = (x + 0.5f) * sx - 0.5f; float hy = (y + 0.5f) * sy - 0.5f; int xi = (int)floor(hx); int yi = (int)floor(hy); float fx = hx - xi; float fy = hy - yi; float z = min(F->z[i], vmax); float a = 0; float b = 0; float c = 0; float t = 0; float ws = 0;
    for (uniform int k = 0; k < 4; k++) { int j = clamp(yi + (k >> 1), 0, h - 1) * w + clamp(xi + (k & 1), 0, w - 1); float ww = (((k & 1) ? fx : 1 - fx) * ((k >> 1) ? fy : 1 - fy) + 1e-3f) / (0.02f + abs(vz[j] - z) / z); a += ww * vr[j]; b += ww * vg[j]; c += ww * vb[j]; t += ww * vt[j]; ws += ww; }
    float iw = 1 / ws; F->r[i] = F->r[i] * t * iw + a * iw; F->g[i] = F->g[i] * t * iw + b * iw; F->b[i] = F->b[i] * t * iw + c * iw; }
}
// ---------- lens ----------
export void tilemax(const uniform FBuf *uniform F, uniform int ts, uniform int tw, uniform int th, uniform float *uniform tx, uniform float *uniform ty, uniform float shut, uniform float mx) {
  for (uniform int j = 0; j < th; j++) for (uniform int i = 0; i < tw; i++) { uniform float bm = 0; uniform float bx = 0; uniform float by = 0; for (uniform int y = j * ts; y < min((j + 1) * ts, F->h); y += 2) { float mm = 0; float mvx = 0; float mvy = 0; foreach (x = i * ts ... min((i + 1) * ts, F->w)) { float vx = F->vx[y * F->w + x] * shut; float vy = F->vy[y * F->w + x] * shut; float m = vx * vx + vy * vy; if (m > mm) { mm = m; mvx = vx; mvy = vy; } } uniform float r = reduce_max(mm); if (r > bm) { bm = r; for (uniform int q = 0; q < programCount; q++) if (extract(mm, q) == r) { bx = extract(mvx, q); by = extract(mvy, q); } } }
      uniform float l = sqrt(bm); if (l > mx) { bx *= mx / l; by *= mx / l; } tx[j * tw + i] = bx; ty[j * tw + i] = by; }
}
export void motion_blur(const uniform FBuf *uniform F, uniform float *uniform o[3], uniform int ts, uniform int tw, uniform int th, const uniform float *uniform tx, const uniform float *uniform ty, uniform float shut, uniform float mx, uniform int N, const uniform float *uniform bn, uniform int frame) {
  uniform int w = F->w; uniform int h = F->h;
  foreach (y = 0 ... h, x = 0 ... w) {
    int i = y * w + x; float jn = frac(bn[(y & 63) * 64 + (x & 63)] + frame * 0.618034f) - 0.5f; int ti = clamp((int)(((float)x + jn * ts * 0.5f) / ts), 0, tw - 1); int tj = clamp((int)(((float)y + jn * ts * 0.5f) / ts), 0, th - 1); float vx = tx[tj * tw + ti]; float vy = ty[tj * tw + ti]; float vl = sqrt(vx * vx + vy * vy);
    if (vl < 0.6f) { o[0][i] = F->r[i]; o[1][i] = F->g[i]; o[2][i] = F->b[i]; }
    else {
      float z = F->z[i]; float cx = F->vx[i] * shut; float cy = F->vy[i] * shut; float cl = min(sqrt(cx * cx + cy * cy), mx); float ws = 1.0f / max(cl, 0.5f); float a = F->r[i] * ws; float b = F->g[i] * ws; float c = F->b[i] * ws;
      for (uniform int k = 0; k < N; k++) { float t = ((k + 0.5f + jn * 0.95f) / N - 0.5f); int sx = clamp((int)(x + 0.5f + vx * t), 0, w - 1); int sy = clamp((int)(y + 0.5f + vy * t), 0, h - 1); int j = sy * w + sx; float zz = F->z[j]; float dl = abs(t) * vl; float sl = min(sqrt(F->vx[j] * F->vx[j] + F->vy[j] * F->vy[j]) * shut, mx); float iz = min(z, 1e6f); float jz = min(zz, 1e6f); float fg = sat(1 - (jz - iz) / (0.03f * min(iz, jz) + 1e-3f)); float bg = sat(1 - (iz - jz) / (0.03f * min(iz, jz) + 1e-3f)); float ww = fg * sat(1 - dl / max(sl * 0.5f + 0.5f, 0.5f)) + bg * sat(1 - dl / max(cl * 0.5f + 0.5f, 0.5f)) + (1 - ss(0.95f * sl * 0.5f, 1.05f * sl * 0.5f + 0.5f, dl)) * (1 - ss(0.95f * cl * 0.5f, 1.05f * cl * 0.5f + 0.5f, dl)) * 2; ww /= max(1.0f, 1.0f); ws += ww * 0.12f; ww *= 0.12f; a += F->r[j] * ww; b += F->g[j] * ww; c += F->b[j] * ww; }
      o[0][i] = a / ws; o[1][i] = b / ws; o[2][i] = c / ws; }
  }
}
export void coc_half(const uniform FBuf *uniform F, uniform float *uniform o[4], uniform float foc, uniform float ap, uniform float mx) { // half-res colour + signed circle of confusion
  uniform int w = F->w / 2; uniform int h = F->h / 2;
  foreach (y = 0 ... h, x = 0 ... w) { float a = 0; float b = 0; float c = 0; float ws = 0; float zc = 1e30f; for (uniform int k = 0; k < 4; k++) { int j = (2 * y + (k >> 1)) * F->w + 2 * x + (k & 1); float l = 1 / (1 + 0.6f * F->r[j] + 0.6f * F->g[j]); a += F->r[j] * l; b += F->g[j] * l; c += F->b[j] * l; ws += l; zc = min(zc, F->z[j]); } int i = y * w + x; o[0][i] = a / ws; o[1][i] = b / ws; o[2][i] = c / ws; float z = min(zc, 1e7f); o[3][i] = clamp(ap * (z - foc) / z, -mx, mx); }
}
export void dof_gather(uniform int w, uniform int h, uniform float *uniform s[4], uniform float *uniform o[4], uniform int N, uniform float mx, const uniform float *uniform bn) {
  foreach (y = 0 ... h, x = 0 ... w) {
    int i = y * w + x; float cc = s[3][i]; float ca = abs(cc); float a = s[0][i]; float b = s[1][i]; float c = s[2][i]; float tot = 1; float rot = bn[(y & 63) * 64 + (x & 63)] * 6.2831853f; float cr = cos(rot); float sr = sin(rot); float nearc = 0;
    for (uniform int k = 1; k <= N; k++) { uniform float rr = sqrt((k - 0.3f) / N) * mx; uniform float th = k * 2.39996323f; uniform float ux = cos(th) * rr; uniform float uy = sin(th) * rr; float dx = ux * cr - uy * sr; float dy = ux * sr + uy * cr; int sx = clamp((int)(x + 0.5f + dx), 0, w - 1); int sy = clamp((int)(y + 0.5f + dy), 0, h - 1); int j = sy * w + sx; float sc = s[3][j]; float sa = abs(sc); if (sc > cc) sa = clamp(sa, 0.0f, ca * 2.0f); float m = ss(rr - 1.0f, rr + 1.0f, sa); float inv = 1.0f / tot; a += mix(a * inv, s[0][j], m); b += mix(b * inv, s[1][j], m); c += mix(c * inv, s[2][j], m); tot += 1; if (sc < -0.5f) nearc += m; }
    float it = 1 / tot; o[0][i] = a * it; o[1][i] = b * it; o[2][i] = c * it; o[3][i] = max(ca, mx * sat(nearc * it * 2.2f)); }
}
export void dof_smooth(uniform int w, uniform int h, uniform float *uniform a[4], uniform float *uniform b[4]) { // 3x3 tidy-up of the bokeh noise
  for (uniform int c = 0; c < 4; c++) foreach (y = 0 ... h, x = 0 ... w) { int i = y * w + x; float k = ss(0.6f, 2.0f, a[3][i]); float s = 0; float ws = 0; for (uniform int v = -1; v <= 1; v++) for (uniform int u = -1; u <= 1; u++) { int j = clamp(y + v, 0, h - 1) * w + clamp(x + u, 0, w - 1); uniform float g = (u == 0 ? 2.0f : 1.0f) * (v == 0 ? 2.0f : 1.0f); float q = (u == 0 && v == 0) ? g : g * k; s += a[c][j] * q; ws += q; } b[c][i] = s / ws; }
}
export void dof_mix(uniform FBuf *uniform F, uniform float *uniform o[4], uniform float foc, uniform float ap, uniform float mx) {
  uniform int w = F->w / 2; uniform int h = F->h / 2;
  foreach (y = 0 ... F->h, x = 0 ... F->w) { int i = y * F->w + x; float hx = x * 0.5f - 0.25f; float hy = y * 0.5f - 0.25f; int xi = (int)floor(hx); int yi = (int)floor(hy); float fx = hx - xi; float fy = hy - yi; float v[4]; for (uniform int c = 0; c < 4; c++) v[c] = 0; for (uniform int k = 0; k < 4; k++) { int j = clamp(yi + (k >> 1), 0, h - 1) * w + clamp(xi + (k & 1), 0, w - 1); float ww = ((k & 1) ? fx : 1 - fx) * ((k >> 1) ? fy : 1 - fy); for (uniform int c = 0; c < 4; c++) v[c] += ww * o[c][j]; }
    float z = min(F->z[i], 1e7f); float own = abs(clamp(ap * (z - foc) / z, -mx, mx)); float t = ss(0.35f, 1.3f, max(own, v[3] * (z > foc ? 1.0f : 1.0f) * (v[3] > own + 1 ? 1.0f : 0.0f))); F->r[i] = mix(F->r[i], v[0], t); F->g[i] = mix(F->g[i], v[1], t); F->b[i] = mix(F->b[i], v[2], t); }
}
export void down2(const uniform float *uniform a, uniform int w, uniform int h, uniform float *uniform b, uniform int bw, uniform int bh) {
  foreach (y = 0 ... bh, x = 0 ... bw) { float s = 0; for (uniform int j = -1; j <= 2; j++) for (uniform int i = -1; i <= 2; i++) { uniform float k = ((i == 0 || i == 1) ? 3.0f : 1.0f) * ((j == 0 || j == 1) ? 3.0f : 1.0f) / 64.0f; s += k * a[clamp(2 * y + j, 0, h - 1) * w + clamp(2 * x + i, 0, w - 1)]; } b[y * bw + x] = s; }
}
export void up2add(uniform float *uniform a, uniform int w, uniform int h, const uniform float *uniform b, uniform int bw, uniform int bh, uniform float k, uniform float keep) {
  uniform float sx = (uniform float)bw / w; uniform float sy = (uniform float)bh / h;
  foreach (y = 0 ... h, x = 0 ... w) { float hx = (x + 0.5f) * sx - 0.5f; float hy = (y + 0.5f) * sy - 0.5f; int xi = (int)floor(hx); int yi = (int)floor(hy); float fx = hx - xi; float fy = hy - yi; float s = 0; for (uniform int q = 0; q < 4; q++) { int j = clamp(yi + (q >> 1), 0, bh - 1) * bw + clamp(xi + (q & 1), 0, bw - 1); s += ((q & 1) ? fx : 1 - fx) * ((q >> 1) ? fy : 1 - fy) * b[j]; } int i = y * w + x; a[i] = a[i] * keep + s * k; }
}
// AgX-style display transform (fit by B. Wrensch), then grade, vignette, grain, 8 bit
static inline float agxc(float x) { float x2 = x * x; float x4 = x2 * x2; return 15.5f * x4 * x2 - 40.14f * x4 * x + 31.96f * x4 - 6.868f * x2 * x + 0.4298f * x2 + 0.1191f * x - 0.00232f; }
struct Grade { float expo, sat, con, vig; float lift[3], gain[3]; float grain, fade; float fadecol[3]; float ca; float pad[2]; };
export void finish(const uniform FBuf *uniform F, const uniform Grade *uniform G, uniform unsigned int8 *uniform out, const uniform float *uniform bn, uniform int frame) {
  uniform int w = F->w; uniform int h = F->h;
  for (uniform int y = 0; y < h; y++) foreach (x = 0 ... w) {
    int i = y * w + x; float ux = (x + 0.5f) / w - 0.5f; float uy = (y + 0.5f) / h - 0.5f; float r2 = ux * ux * 1.3f + uy * uy; float cs = G->ca * r2 * w; int xr = clamp((int)(x + 0.5f + ux * cs), 0, w - 1); int xb = clamp((int)(x + 0.5f - ux * cs), 0, w - 1); float r = F->r[y * w + xr]; float g = F->g[i]; float b = F->b[y * w + xb]; float ex = G->expo * (1 - G->vig * r2 * 1.6f); r *= ex; g *= ex; b *= ex;
    float a0 = 0.842479062253094f * r + 0.0784335999999992f * g + 0.0792237451477643f * b; float a1 = 0.0423282422610123f * r + 0.878468636469772f * g + 0.0791661274605434f * b; float a2 = 0.0423756549057051f * r + 0.0784336f * g + 0.879142973793104f * b;
    uniform float mn = -12.47393f; uniform float mxx = 4.026069f; a0 = agxc(sat((log(max(a0, 1e-10f)) * 1.442695f - mn) / (mxx - mn))); a1 = agxc(sat((log(max(a1, 1e-10f)) * 1.442695f - mn) / (mxx - mn))); a2 = agxc(sat((log(max(a2, 1e-10f)) * 1.442695f - mn) / (mxx - mn)));
    a0 = pow(max(a0, 0.0f), G->con); a1 = pow(max(a1, 0.0f), G->con); a2 = pow(max(a2, 0.0f), G->con); float l = 0.2126f * a0 + 0.7152f * a1 + 0.0722f * a2; a0 = l + (a0 - l) * G->sat; a1 = l + (a1 - l) * G->sat; a2 = l + (a2 - l) * G->sat;
    float o0 = 1.19687900512017f * a0 - 0.0980208811401368f * a1 - 0.0990297440797205f * a2; float o1 = -0.0528968517574562f * a0 + 1.15190312990417f * a1 - 0.0989611768448433f * a2; float o2 = -0.0529716355144438f * a0 - 0.0980434501171241f * a1 + 1.15107367264116f * a2;
    o0 = o0 * G->gain[0] + G->lift[0] * (1 - o0); o1 = o1 * G->gain[1] + G->lift[1] * (1 - o1); o2 = o2 * G->gain[2] + G->lift[2] * (1 - o2); o0 = mix(o0, G->fadecol[0], G->fade); o1 = mix(o1, G->fadecol[1], G->fade); o2 = mix(o2, G->fadecol[2], G->fade);
    float gn = frac(bn[((y + frame * 29) & 63) * 64 + ((x + frame * 47) & 63)] + (frame & 255) * 0.618034f) + frac(bn[((y + frame * 13 + 21) & 63) * 64 + ((x + frame * 19 + 33) & 63)] + (frame & 255) * 0.754877f) - 1.0f; float ga = (G->grain * (1 - 0.6f * l) + 0.6f / 255) * gn; int k = 3 * i;
    out[k] = (unsigned int8)(int)clamp((o0 + ga) * 255 + 0.5f, 0.0f, 255.0f); out[k + 1] = (unsigned int8)(int)clamp((o1 + ga) * 255 + 0.5f, 0.0f, 255.0f); out[k + 2] = (unsigned int8)(int)clamp((o2 + ga) * 255 + 0.5f, 0.0f, 255.0f);
  }
}
