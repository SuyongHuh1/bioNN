set -eu
g++ -std=c++17 -O3 signal.cpp -o signal
./signal
python -c "import pandas as pd;print(pd.read_csv('signal.csv').groupby(['gap','d']).mean().drop(columns='seed').round(6))" | tee signal.txt
