! VGA/NTSC Patch Beta Release 1, transcribed from the supplied
! VGA_1ST_READ.BIN. This block is installed at 0x8c0ff080.
.text

! Use the physical cable pins even though the SDK initializes as TV.
.Lvideo_init:
    sts.l    pr,@-r15
    mov.l    .Lsdk_video,r3
    mov.l    .Lsdk_flags,r4
    mov.l    .Lpvr,r5
    bsr      .Lis_vga
    nop
    bt       .Lvga_init
    add      #-4,r4
    mov      #0,r0
    mov.l    r0,@(0,r4)
    mov.l    @(4,r4),r0
    or       #3,r0
    xor      #3,r0
    mov.l    r0,@(4,r4)
    lds.l    @r15+,pr
    mov.l    .Lstock_ntsc,r0
    jmp      @r0
    nop

! Set up the 31 kHz timing table for VGA.
.Lvga_init:
    mov.l    .Lsdk_output,r0
    jsr      @r0
    mov      #0,r4
    mov.l    .Lsdk_video,r3
    mov.l    .Lsdk_flags,r4
    mov.l    .Lpvr,r5
    mova     .Lvga_table,r0
    mov      r0,r7
    mov.l    @r7+,r1
    mov.l    @(0,r4),r0
    tst      #16,r0
    mov      #0,r0
    bf       .Lset_control
    mov      #1,r0
.Lset_control:
    shll8    r0
    or       r0,r1
    mov.l    r1,@(36,r3)
    mov      #8,r0
    or       r0,r1
    bsr      .Lwrite_reg
    mov      #58,r0
    bsr      .Lwrite_next
    mov      #17,r0
    bsr      .Lwrite_next
    mov      #23,r0
    bsr      .Lis_vga
    mov.l    @r7+,r1
    bf       .Lset_sync
    mov      #-17,r0
    and      r0,r1
.Lset_sync:
    bsr      .Lwrite_reg
    mov      #52,r0
    bsr      .Lwrite_next
    mov      #54,r0
    bsr      .Lwrite_next
    mov      #51,r0
    bsr      .Lwrite_next
    mov      #53,r0
    bsr      .Lwrite_next
    mov      #55,r0
    bsr      .Lwrite_next
    mov      #56,r0
    mov.l    @r7+,r1
    mov.l    @(48,r4),r0
    mov.l    r1,@(56,r4)
    add      r0,r1
    mov.l    r1,@(40,r3)
    bsr      .Lwrite_reg
    mov      #59,r0
    mov.l    @r7+,r1
    extu.w   r1,r0
    add      #4,r4
    mov.l    r0,@(60,r4)
    add      #-4,r4
    mov      r1,r0
    shll16   r0
    mov.l    r0,@(60,r4)
    mov.l    @(52,r4),r0
    add      r0,r1
    shll16   r0
    add      r0,r1
    mov.l    r1,@(44,r3)
    bsr      .Lwrite_reg
    mov      #60,r0
    lds.l    @r15+,pr
    bra      .Lwrite_next
    mov      #50,r0

! Second entry from 0x8c0e30a0. Load display geometry and read control.
.Ldisplay_setup:
    sts.l    pr,@-r15
    mov.l    .Lpvr,r5
    mov.l    .Lsdk_display,r3
    mov.l    .Lsdk_flags,r4
    mov.l    @(0,r3),r1
    bsr      .Lwrite_reg
    mov      #26,r0
    mov.l    @(4,r3),r1
    bsr      .Lwrite_reg
    mov      #27,r0
    bsr      .Lis_vga
    mov.l    @(12,r3),r1
    bf       .Lset_size
    mov.l    .Lsize_mask,r0
    and      r0,r1
    mov      #16,r0
    shll16   r0
    or       r0,r1
    mov.l    @(0,r4),r0
    tst      #32,r0
    bt       .Lset_size
    mov.l    .Lextra_lines,r0
    add      r0,r1
.Lset_size:
    bsr      .Lwrite_reg
    mov      #23,r0
    mov.l    @(16,r3),r1
    bsr      .Lwrite_reg
    mov      #19,r0
    bsr      .Lis_vga
    nop
    mov      #72,r0
    bt/s     .Lset_scaler
    mov.l    @(r0,r3),r1
    mov      #-1,r1
    shll8    r1
.Lset_scaler:
    bsr      .Lwrite_reg
    mov      #70,r0
    mov      #76,r0
    mov.l    @(r0,r3),r1
    bsr      .Lwrite_reg
    mov      #61,r0
    mov.l    @(24,r3),r1
    bsr      .Lwrite_reg
    mov      #18,r0
    bsr      .Lis_vga
    mov.l    @(20,r3),r1
    bf       .Lset_read_mode
    swap.w   r1,r0
    or       #128,r0
    swap.w   r0,r1
    mov.l    @(0,r4),r0
    tst      #32,r0
    mov      #2,r0
    bf       .Lset_read_mode
    or       r0,r1
.Lset_read_mode:
    mov.l    r1,@(20,r3)
    mov      #-2,r0
    and      r0,r1
    bsr      .Lwrite_reg
    mov      #17,r0
    mov      #80,r0
    mov.l    @(r0,r3),r1
    mov      #8,r0
    or       r0,r1
    bsr      .Lwrite_reg
    mov      #58,r0
    bsr      .Lis_vga
    nop
    bf/s     .Ldone
    lds.l    @r15+,pr
    mov.l    .Lsdk_output,r0
    jmp      @r0
    mov      #0,r4
.Ldone:
    rts
    nop

! r5 is the PVR base, r0 the register index, r7 the timing cursor.
.Lwrite_next:
    mov.l    @r7+,r1
.Lwrite_reg:
    shll2    r0
    rts
    mov.l    r1,@(r0,r5)

! Set T when PDTRA bits 9:8 indicate VGA.
.Lis_vga:
    mov.l    .Lpdtra,r0
    mov.w    @r0,r0
    shlr8    r0
    and      #3,r0
    rts
    cmp/eq   #0,r0
.Lsdk_video:
    .long    0x8cf8819c
.Lsdk_flags:
    .long    0x8cf87edc
.Lpvr:
    .long    0xa05f8000
.Lpdtra:
    .long    0xff800030
.Lsdk_display:
    .long    0x8cf88170
.Lsize_mask:
    .long    0xc00fffff
.Lextra_lines:
    .long    0x0003c000
.Lstock_ntsc:
    .long    0x8c0ff3c4
.Lsdk_output:
    .long    0x8c0c78b4

! Timing data retained in the supplied patch. TV uses stock_ntsc.
    .long    0x00160000
    .long    0x00000000
    .long    0x00000000
    .long    0x00000114
    .long    0x020c0359
    .long    0x00150104
    .long    0x007e0345
    .long    0x00240204
    .long    0x07d6c63f
    .long    0x000000a4
    .long    0x00120012
    .long    0x03450000
.Lvga_table:
    .long    0x00160000
    .long    0x00800000
    .long    0x00000000
    .long    0x00000100
    .long    0x020c0359
    .long    0x00150208
    .long    0x007e0345
    .long    0x00280208
    .long    0x03f1933f
    .long    0x000000a8
    .long    0x00280028
    .long    0x03450000
    .asciz   "VGA/NTSC Patch Beta Release 1"
