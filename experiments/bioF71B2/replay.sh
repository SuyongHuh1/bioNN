set -euo pipefail
sha256sum -c frozen.sha256
sha256sum -c archive.sha256
w=$(mktemp -d)
for f in part{1,2,3}.tar.xz;do tar -xJkf "$f" -C "$w";done
cp observations.sha256 analysis.py audit.py post.py "$w/"
(cd "$w";sha256sum -c observations.sha256 >check.log; wc -l check.log; python3 analysis.py >results.txt;python3 audit.py >audit.txt;python3 post.py >post.txt)
for f in summary.csv positive.csv contrasts.csv types.csv scale.csv armScale.csv cases.csv results.txt audit.txt post.txt;do diff -q "$f" "$w/$f";done
