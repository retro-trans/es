! Entry is copied with its data to 8cfc9700 before the game's BSS clear.
! The original flip function saved r10..r14. Its normal exit jumps here.
.section .entry,"ax"
.global entry
entry:
    mov.l @r15+,r10
    mov.l @r15+,r11
    mov.l @r15+,r12
    mov.l @r15+,r13
    mov.l @r15+,r14
    sts.l pr,@-r15
    sts.l mach,@-r15
    sts.l macl,@-r15
    mov.l .Lrender,r0
    jsr @r0
    nop
    lds.l @r15+,macl
    lds.l @r15+,mach
    lds.l @r15+,pr
    rts
    nop
.balign 4
.Lrender: .long render

! Each stock call to the X guide comes here with its original arguments.
! Record this frame's poll, then tail-call the unchanged game routine.
.org 0x24
.global guide_poll
guide_poll:
    mov.l .Lseen_ptr,r0
    mov #1,r1
    mov.l r1,@r0
    mov.l .Lguide,r0
    jmp @r0
    nop
.Lseen_ptr: .long guide_seen
.Lguide: .long 0x8c02551e
.global guide_seen
guide_seen: .long 0
