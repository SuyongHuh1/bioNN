set -eu
bash launch.sh main
for i in {0..7}; do ./main "$i" check; done
python analysis.py > results.txt
python clock.py > clock.txt
