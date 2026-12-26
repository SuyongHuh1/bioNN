from pathlib import Path
rows=Path('raw.csv').read_text().splitlines()
for gap in ['jitter','10','14']:
    for place in ['receiver','source']:
        part=[x for x in rows[1:] if x.startswith(x.split(',')[0]+','+gap+','+place+',')]
        assert len(part)==64*7
        Path(f'{gap}-{place}.csv').write_text('\n'.join([rows[0]]+part)+'\n')
