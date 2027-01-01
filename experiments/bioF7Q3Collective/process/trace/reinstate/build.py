from pathlib import Path
s=Path('../split/f.hpp').read_text().split('void num(')[0]
assert s.count('int out=max_element(x.begin()')==1
s=s.replace('struct Model{','struct Model{\n    Scores logitsSeen{};').replace('int out=max_element(x.begin()', 'logitsSeen=x;int out=max_element(x.begin()')
Path('core.hpp').write_text(s)
