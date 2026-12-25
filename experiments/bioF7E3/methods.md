# F7-E3 재현

    g++ -std=c++17 -O3 -march=native -ffp-contract=off -w run.cpp -o e3
    python3 measure.py ./e3       # 코어 둘에서 약 15~20분
    python3 analysis.py > summary.txt

run.cpp는 [F7-E2](../bioF7E2/methods.md)의 것이다. 새 스위치가 모두 0이면 출력이 글자까지 같다. order4는 WD 9 XW 5 XM 4, wait26은 WD 9 XW 1 XG 26.

|스위치|뜻|
|---|---|
|W0|새 연결의 처음 세기. N2는 .5|
|WIN|이웃이 듣는 이어진 시간 칸의 수. N2는 4|
|FIXD 1|사이의 자극을 늘 같은 것으로|
|ONLY 1|답 장면에서만 배움|
|CLR 1|경험이 시작될 때 앞의 자취를 지움|
|VOTE 1|첫 자극과 마지막 자극의 칸을 모두 듣는 이웃만 말함(물을 때만)|
|ORA 1|무늬마다 다른 알아보는 세포를 정해 줌|
|TAPR 4|이웃마다 떨어진 두 때(두 칸씩)를 들음. NM 3584와 함께|
|DIAG 1|이웃별 답을 stderr로 냄|

cases.csv: part가 all이면 x 겪은 조합, y 처음 보는 조합. hear3, 2, 1, 0은 첫째와 마지막을 다 들은 이웃, 마지막만, 첫째만, 못 들은 이웃이고 x 켜진 횟수, y 그 가운데 맞는 장면 쪽으로 기운 횟수, groups 이웃 수다. 한 조합의 틀린 장면은 같은 첫 자극으로 만들 수 있는 다른 답이다.
