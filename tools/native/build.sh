#!/bin/bash
set -eu
cross="$PWD/work/cache/cross/usr"
export PATH="$cross/bin:$PATH"
export LD_LIBRARY_PATH="$cross/lib/x86_64-linux-gnu"
src="$PWD/tools/native"
cd work/cache/native
sh4-linux-gnu-gcc-10 -B"$cross/bin/" -m4-nofpu -ml -fno-pic -fno-pie -fno-stack-protector -ffreestanding -fno-builtin -fno-asynchronous-unwind-tables -O2 -I. -c "$src/renderer.c" -o renderer.o
sh4-linux-gnu-as -little "$src/entry.S" -o entry.o
sh4-linux-gnu-as -little "$src/vga.S" -o vga.o
sh4-linux-gnu-objcopy -j .text -O binary vga.o vga.bin
sh4-linux-gnu-ld -EL -T "$src/link.ld" -o sub.elf entry.o renderer.o
sh4-linux-gnu-objcopy -O binary sub.elf sub.bin
sh4-linux-gnu-objdump -d sub.elf > sub.lst
sh4-linux-gnu-size sub.elf
