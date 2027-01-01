#!/bin/sh
# 원자료를 받는다. 저장소에는 올리지 않는다
cd "$(dirname "$0")/data" && for x in "wals_values.csv cldf-datasets/wals/master/cldf/values.csv" "grambank_values.csv grambank/grambank/master/cldf/values.csv" "unvotes.csv rfordatascience/tidytuesday/master/data/2021/2021-03-23/unvotes.csv" "rollcalls.csv rfordatascience/tidytuesday/master/data/2021/2021-03-23/roll_calls.csv" "energy.csv owid/energy-data/master/owid-energy-data.csv" "co2.csv owid/co2-data/master/owid-co2-data.csv"; do set -- $x; curl -sSL -o $1 https://raw.githubusercontent.com/$2; done; sha256sum *.csv > ../sha256.txt
