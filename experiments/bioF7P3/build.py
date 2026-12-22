from pathlib import Path
p=Path('../bioF7P1')
exec((p/'build.py').read_text().replace("Path('original.cpp')","(p/'original.cpp')"))
s=(p/'run.cpp').read_text()
Path('common.h').write_text(s[:s.index('static Trial base')])
