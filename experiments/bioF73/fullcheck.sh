set -euo pipefail
r=$(mktemp -d ../repeat73XXXXXXXX)
cp run.cpp launch.sh verify.py plan.md "$r/"
(cd "$r" && bash launch.sh)
(cd "$r" && sha256sum -c ../bioF73/observations.sha256 >checked && wc -l checked)
