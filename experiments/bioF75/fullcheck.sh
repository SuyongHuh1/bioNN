set -euo pipefail
r=$(mktemp -d ../repeat75XXXXXXXX)
cp observe.inc run.cpp launch.sh verify.py plan.md "$r/"
(cd "$r" && bash launch.sh)
(cd "$r" && sha256sum -c ../bioF75/observations.sha256 >checked && wc -l checked)
