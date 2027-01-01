from pathlib import Path
import re
s=Path('../split/f.hpp').read_text()
a=Path('../../../cells/analog/analog.cpp').read_text().split('int main')[0].split('\n',1)[1]
s=a+s[s.index('using Vec'):s.index('void prune(')]+'};\n'+s[s.index('Knob settings()'):s.index('using State=Model::State;')]
Path('scaled.hpp').write_text('#include "../../../net.hpp"\n'+re.sub(r'\b48\b','DIM',s)+'using State=Model::State;\n')
