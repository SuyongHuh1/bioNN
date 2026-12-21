set -euo pipefail
sha256sum -c frozen.sha256
r=$(mktemp -d)
cp raw.part* *.sha256 analysis.py audit.py paired.py "$r/"
(cd "$r"
cat raw.part* >raw.tar.xz
sha256sum -c archive.sha256
tar -xJkf raw.tar.xz
sha256sum -c observations.sha256 matched.sha256 small.sha256 >checked
wc -l checked
python3 analysis.py
python3 audit.py >audit.txt
python3 paired.py >paired.txt)
for f in summary.csv tests.csv audit.txt paired.txt;do diff -q "$f" "$r/$f";done
