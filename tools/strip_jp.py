"""Check the English-only exports before staging. No bilingual input is shipped."""
import json
import re
from pathlib import Path

def check():
    folder = Path(__file__).resolve().parents[1] / 'work/translation/en'
    files = sorted(folder.glob('*.en.json'))
    if not files:
        raise ValueError('Missing English exports')
    for path in files:
        data = json.loads(path.read_text(encoding='utf8'))
        if re.search(r'[\u3040-\u30ff\u3400-\u9fff\uff66-\uff9f]', json.dumps(data,ensure_ascii=False)):
            raise ValueError(f'Japanese text in {path.name}. Remove source text before staging.')
    print(f'Checked {len(files)} English-only exports')

if __name__ == '__main__':
    check()
