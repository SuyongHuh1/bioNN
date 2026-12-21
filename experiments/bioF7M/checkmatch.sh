set -euo pipefail
r=$(mktemp -d ../repeatBudgetXXXXXXXX)
cp match.sh matched.cpp matched.sha256 "$r/"
(cd "$r"; bash match.sh ../bioF7M;sha256sum -c matched.sha256 >checked;wc -l checked)
