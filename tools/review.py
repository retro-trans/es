"""Generate the offline English scene index without game data."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def render():
    directory = ROOT / 'work/translation/en'
    data = {}
    for name in ('movies', 'voices'):
        recordings = json.loads((directory / (name + '.en.json')).read_text('utf8'))
        if data.keys() & recordings.keys():
            raise ValueError('Duplicate recording ID')
        data.update(recordings)
    template = (ROOT / 'tools/scene_index.html').read_text('utf8')
    return template.replace('/*DATA*/', json.dumps(data).replace('</', '<\\/'))

if __name__ == '__main__':
    output = ROOT / 'work/output/Scenes.html'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render(), 'utf8')
    print(output)
