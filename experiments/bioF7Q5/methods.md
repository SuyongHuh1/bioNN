# F7-Q5 규칙과 재현

    g++ -std=c++17 -O3 -march=native -ffast-math -w run.cpp -o run
    python3 measure.py ./run     # 2코어에서 약 6분. cases.csv를 새로 쓴다
    python3 analysis.py | diff - summary.txt

바탕은 [R9](../bioF7R9/methods.md)의 run.cpp다. 새 스위치를 켜지 않으면 표준 출력이 같다. Q3의 값은 KN 대신 SC .5로 신호를 나눈다. 느린 억제의 셈이 Q3과 조금 달라 값이 똑같지는 않다.

|스위치|뜻|제자리에서 할 수 있나|
|---|---|---|
|EB, TB2|세포가 켜지면 k틱 앞에 켜졌던 세포로 *가는* 연결이 EB·e^(−k/TB2)·(1−w)만큼 굵어진다|예|
|ORL 1, 2|같은 무리 자극끼리의 연결을 넣음. 1 시험할 때만, 2 배울 때부터. 세포마다 짝 무리에서 ON개, 세기 OL, 1~OD틱|**아니오. 진단**|
|WRG 1|ORL을 다른 무리끼리로|**진단**|
|RCL 1, 2|결과 RT틱 뒤 같은 무리의 A를(2면 B도) 세 틱 동안 민다|**아니오. 진단**|

**stderr.** LINK: 연결이 있는 짝의 평균 세기(A 같은 무리, 다른 무리, B 같은, 다른, 결과에서 A로)와 결과 뒤에 떠오른 A의 수. PAIR: 결과 세포 하나로 들어오는 A들의 짝 가운데 같은 무리의 몫(시드마다 평균).
