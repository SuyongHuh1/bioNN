set -euo pipefail
for folder in replay confirm; do
  python3 analysis.py "$folder" >"$folder.txt"
  python3 audit.py "$folder"
done
python3 byseed.py
