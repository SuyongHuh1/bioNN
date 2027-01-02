set -eu
b=$(realpath "$1")
(
 cd ../cochange
 python3 rate-build.py "$b"
 sed '/^void evaluate(/,$d' rate.cpp > "$b/ratebuild/learning.hpp"
)
python3 - "$b" <<'PY'
from pathlib import Path
import sys
d=Path(sys.argv[1])/'ratebuild'
p=d/'protocol.hpp'
s=p.read_text()
a='bool control3(Run&r,const Task&t){'
b='auto z=a[i].z;r.teach(a[i].x,g,t.out[i],z);'
assert s.count(a)==s.count(b)==1
p.write_text(s.replace(a,'void seenF(Model&,int,const State&);\n'+a).replace(b,'seenF(m,a[i].x,a[i].z);'+b))
src=Path('../ensemble/width.cpp').read_text().split('using WeightLog=')[0]
(d/'mask.hpp').write_text(src+'}\n')
PY
g++ -std=c++17 -O3 -DDIM=48 -Wall -Wextra -Wno-unused-parameter -I../ensemble -I../cochange -I"$b/ratebuild" -I"$b/gated" -I"$b" "${2:-form}.cpp" -o "$b/${2:-form}"
