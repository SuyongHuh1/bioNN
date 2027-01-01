"""Re-use all upstream functions and G read/write from branch.cpp."""
import runpy
b=runpy.run_path('prepare.py')['b']
from pathlib import Path
o=b/'ratebuild'
o.mkdir(exist_ok=True)
s=(b/'gated/knockout.hpp').read_text()
assert s.count('.5f*z[d]+u;')==1
(o/'knockout.hpp').write_text(s.replace('.5f*z[d]+u;','(mixedLeak?((d/4)%2?.75f:.25f):.5f)*z[d]+u;'))
(o/'protocol.hpp').write_text(Path('branch.cpp').read_text().split('void testSet(')[0])
