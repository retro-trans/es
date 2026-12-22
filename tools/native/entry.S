! Entry is copied with its data to 8cfc9700 before the game's BSS clear.
! The game's end-of-scene call lands here before the SDK closes the TA lists.
.section .entry,"ax"
.global entry
entry:
    sts.l pr,@-r15
    sts.l mach,@-r15
    sts.l macl,@-r15
    mov.l .Lrender,r0
    jsr @r0
    nop
    lds.l @r15+,macl
    lds.l @r15+,mach
    lds.l @r15+,pr
    mov.l .Lfinish,r0
    jmp @r0
    nop
.balign 4
.Lrender: .long render
.Lfinish: .long 0x8c0e4d00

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
