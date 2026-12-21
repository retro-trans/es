set -e
mkdir -p work/cache/cross; cd work/cache/cross
for p in g/gcc-10-cross-ports/gcc-10-sh4-linux-gnu_10.2.1-6cross1_amd64.deb g/gcc-10-cross-ports/cpp-10-sh4-linux-gnu_10.2.1-6cross1_amd64.deb b/binutils/binutils-sh4-linux-gnu_2.35.2-2_amd64.deb i/isl/libisl23_0.23-1_amd64.deb m/mpclib3/libmpc3_1.2.0-1_amd64.deb; do echo "$p"; test -s "${p##*/}" || curl -fsSL --retry 2 https://deb.debian.org/debian/pool/main/$p -o "${p##*/}"; dpkg-deb -x "${p##*/}" .; done
export LD_LIBRARY_PATH=$PWD/usr/lib/x86_64-linux-gnu
ldd usr/lib/gcc-cross/sh4-linux-gnu/10/cc1
usr/bin/sh4-linux-gnu-as --version
usr/bin/sh4-linux-gnu-gcc-10 --version
