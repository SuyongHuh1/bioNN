set -eu
g++ -std=c++17 -O2 sizes.cpp -o sizes
./sizes >sizes.txt
python3 audit.py
