# 38 Minutes to the Other Side of the World（地球の裏側まで 落ちて38分）

16分25秒の動画です。映像・音楽・効果音・語り・字幕のすべてを、このフォルダのコードから作っています。撮影した映像、素材集、画像生成AIは使っていません。

## 中身

| 役割 | ファイル |
| --- | --- |
| 台本（英語の語り・日本語の字幕） | `script.py` |
| 語りの合成（Kokoro-82M） | `voice.py` |
| 時間割（語りの長さから、字幕と場面の時刻を決める） | `timeline.py` |
| 落下の計算（PREM の密度モデル）・地震波の道すじ | `physics.py`, `waves.py` |
| 描画エンジン（Embree + ISPC + C++） | `engine/`, `engine.py`, `host.py` |
| 形・人物・道具・質感 | `geo.py`, `actors.py`, `assets.py`, `kit.py`, `looks.py` |
| 場面とカメラ（章ごと。`sc_n.py` が NOLCA のエンディング） | `sc_a.py` … `sc_n.py` |
| 音楽・効果音・ミックス | `sound.py`, `score.py`, `fx.py`, `mix.py` |
| 仕上げ（1080p、深さと時計、「42分」、字幕） | `finish.py` |
| 1本の動画と、ページ用の小分け | `mux.py` |
| 字幕ファイル・サムネイル | `subs.py`, `thumb.py` |

## 作り直す手順（Linux、AVX-512 の CPU）

作業場所を `FILM_SCRATCH`（以下 `$S`）に決めます。

1. 用意する物
   - Python: `numpy scipy numba pillow soundfile scikit-image shapely mapbox_earcut fonttools onnxruntime kokoro-onnx`、ほかに ffmpeg
   - `$S/dl/ispc`（ISPC 1.27）、`$S/dl/embree4`（Embree 4.4）: どちらも GitHub の配布物
   - `$S/tts/kokoro-v1.0.onnx`、`$S/tts/voices-v1.0.bin`: kokoro-onnx の配布物
   - `$S/fonts/`: `Jost.ttf`、`BIZUDGothic-Bold.ttf`、`Caveat.ttf`、`OldStandard.ttf`、`OldStandardB.ttf`、`OldStandardI.ttf`（google/fonts）
   - `$S/data/`: `land50.geojson`、`lakes50.geojson`（Natural Earth の 1:50m）
2. エンジン: `engine/build.sh $S/dl $S/build4`、続けて `export FILM_BUILD=$S/build4`
3. 語りと時間割: `python voice.py $S/vo 0/1`、`python timeline.py`
4. 場面: `python film.py run 0/4` から `3/4` までを同時に動かす（1場面だけなら `python film.py run 0/1 場面名`）。場面の中に映る写真と画面は `python stills.py` で先に書き出す（使う場面は冒頭の説明にあります）。エンディングだけは `FILM_SIZE=1920x1080 python film.py run 0/1 n1 n2`
5. 音: `python score.py a b c d e f g h i j k l m n`、`python fx.py a b c d e f g h i j k l m n`、`python mix.py`
6. 仕上げ: `python finish.py run`（同時に4つまで）、`python mux.py`。完成品は `$S/out/film.mp4`
   軽い版（1080pのまま約340 MB）は、同じ2つの命令に `FILM_LIGHT=1` を付ける。完成品は `$S/out-light/film.mp4`。「動画の確認ページ」に置いているのは、この軽い版

見た目の確認は `python film.py sheet OUT 640 場面名 …`、字幕などを重ねた絵は `python finish.py still OUT 秒,秒,…`。

## 使った物の権利

- 語りの声: Kokoro-82M（Apache License 2.0）
- 書体: Jost、BIZ UDGothic、Caveat、Old Standard TT（SIL Open Font License）
- 海岸線: Natural Earth（パブリックドメイン）
