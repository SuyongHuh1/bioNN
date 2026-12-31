#!/bin/bash
# 놓기 -> 잇기 -> 검사. freerouting 1.9.0(github.com/freerouting/freerouting)의 jar 자리를 FR로 준다
cd "$(dirname "$0")" && python3 layout.py place && (cd pcb && rm -f a.ses && xvfb-run -a java -jar ${FR:-/opt/fr/freerouting.jar} -de a.dsn -do a.ses -mp 60 -mt 0 -da > /tmp/fr.log 2>&1) && python3 layout.py finish && python3 layout.py make
