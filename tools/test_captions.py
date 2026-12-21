"""Host replay of the production C renderer, with all hardware access mapped to buffers."""
import argparse,subprocess
from native_subs import ROOT, OUT, generate, source_id
def test(write):
    header,trace=generate()
    if (OUT/'source.sha').read_text()!=source_id(header) or (OUT/'tables.h').read_text()!=header:
        raise ValueError('Rebuild native_subs.py --write before testing')
    exe=OUT/'replay.exe'
    print('Exercise',len(trace),'pages in every applicable decoder')
    if write:
        subprocess.run(['gcc','-O2','-Wall','-I'+str(OUT),str(ROOT/'tools/native/test.c'),'-o',str(exe)],check=True)
        subprocess.run([str(exe)],check=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    test(p.parse_args().write)
