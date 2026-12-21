ENTRY(entry)
SECTIONS {
  . = 0x8cfc9700;
  .entry : { *(.entry) }
  ASSERT(guide_poll == 0x8cfc9724, "Guide entry moved")
  ASSERT(guide_seen == 0x8cfc9738, "Guide flag moved")
  . = 0x8cfc9740;
  .state : { KEEP(*(.state)) }
  .text : { *(.text*) }
  .rodata : { *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
  ASSERT(SIZEOF(.bss) == 0, "State must be explicitly initialized")
  ASSERT(. <= 0x8cfe9700, "Subtitle payload too large")
  /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) }
}
