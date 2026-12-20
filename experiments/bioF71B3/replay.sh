set -euo pipefail
sha256sum -c frozen.sha256
w=$(mktemp -d)
cp raw.part* archive.sha256 observations.sha256 analysis.py "$w/"
(cd "$w"; cat raw.part* >raw.tar.xz; sha256sum -c archive.sha256; tar -xJkf raw.tar.xz; sha256sum -c observations.sha256 >check.log; wc -l check.log; python3 analysis.py >results.txt)
for f in results.txt primary.csv coverage.csv metrics.csv;do diff -q "$f" "$w/$f";done
python3 history.py >"$w/history.txt"
diff -q history.txt "$w/history.txt"
