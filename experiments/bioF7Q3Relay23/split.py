from pathlib import Path
rows=Path('main.csv').read_text().splitlines()
for mode in ['single','diff','same']:
    for gap in ['64','jitter']:
        group=[r for r in rows if r.split(',')[1:3]==[mode,gap]]
        if group:
            assert len(group)==64*18
            Path(f'{mode}-{gap}.csv').write_text('\n'.join([rows[0],*group])+'\n')
