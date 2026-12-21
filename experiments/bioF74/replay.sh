set -eu
sha256sum -c frozen.sha256
w=$(mktemp -d)
cp raw.part* archive.sha256 observations.sha256 analysis.py audit.py "$w/"
(cd "$w"
cat raw.part* >raw.tar.xz
sha256sum -c archive.sha256
tar -xJkf raw.tar.xz
sha256sum -c observations.sha256 >check.log
wc -l check.log
python3 analysis.py
python3 audit.py >audit.txt)
for f in audit.txt *.csv;do diff -q "$f" "$w/$f";done
