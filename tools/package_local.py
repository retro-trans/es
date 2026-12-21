"""Prepare local launch scripts and the searchable English cue list."""
from vwf import read
from build import BUILD, VERSION, ROOT, json, shutil
import sys
def package(write):
    print(BUILD, '3 launchers and scene index')
    if not write:return
    if not all((BUILD/f'disc{n}/manifest.json').is_file() for n in (1,2,3)):raise FileNotFoundError('Build discs first')
    for n in (1,2,3):
        (BUILD/f'Play Disc {n}.cmd').write_text('@echo off\ncd /d "%~dp0..\\..\\.."\npy -3.11 tools\\debug.py start '+str(n)+' --write\nif errorlevel 1 pause\n','ascii')
    data={k:v for name in ['movies','voices'] for k,v in read(name).items()}
    template=(ROOT/'tools/scene_index.html').read_text('utf8')
    (BUILD/'Scenes.html').write_text(template.replace('/*DATA*/',json.dumps(data).replace('</','<\\/')),'utf8')
    (BUILD/'Readme.txt').write_text(f"""es | English test build {VERSION}
Open Play Disc 1.cmd in this workspace for the muted Flycast setup.
Keep the three disc directories intact. Use the emulator's change-disc command at swaps.
The game draws both movie and investigation subtitles on the Dreamcast framebuffer.
During Dive Tuning, tap Dreamcast A when the yellow A prompt appears.
The small yellow X in the upper right means you can press Dreamcast X for controls.
The GDI images work without any subtitle plug-in. Disable the old 0.1.0 Lua subtitle
pair when using a separate emulator profile to avoid duplicate investigation captions.
Scenes.html is a searchable English cue list. See ../../../docs/debug_tools.md for details.
Test build. Full route, timing, translation review and hardware validation are pending.
""",'utf8')
if __name__=='__main__':package('--write' in sys.argv)
