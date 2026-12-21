set -euo pipefail
r=$(mktemp -d ../repeat74XXXXXXXX)
cp probe.inc run.cpp launch.sh verify.py plan.md "$r/"
(cd "$r" && bash launch.sh)
(cd "$r" && sha256sum -c ../bioF74/observations.sha256 >checked && wc -l checked)
