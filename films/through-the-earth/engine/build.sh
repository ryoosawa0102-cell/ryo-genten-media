#!/bin/bash
# usage: build.sh <dir with ispc/ embree4/> <output dir>
set -e; cd "$(dirname "$0")"; D=$1; O=$2; mkdir -p $O
$D/ispc/bin/ispc --target=avx512skx-x16 -O3 --opt=fast-math --pic --woff -I$D/embree4/include rt.ispc -o $O/rt.o -h $O/rt_ispc.h
g++ -O3 -march=native -std=c++17 -fPIC -shared -I$O -I$D/embree4/include host.cpp $O/rt.o -o $O/librt.so -L$D/embree4/lib -lembree4 -Wl,-rpath,$D/embree4/lib
