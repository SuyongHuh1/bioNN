# F7-R4 규칙과 재현

    g++ -std=c++17 -O3 -march=native -ffast-math -w run.cpp -o run
    python3 measure.py ./run     # 2코어에서 약 30분. cases.csv를 새로 쓴다
    python3 analysis.py | diff - summary.txt

[R3](../bioF7R3/methods.md)에 다음을 더했다. 모두 끄면 R3와 출력이 같다(시드 1의 외우기에서 확인).

|스위치|뜻|
|---|---|
|PRE 1|새 규칙. 세포가 켜질 때 들어오는 연결은 w += .1 × x(1 − w). 세포가 켜질 때마다 나가는 연결은 w ×= 1 − .1 × DP. 닿을 때가 아니라 보낼 때 깎는다(닿을 때와 최대 30틱 차이)|
|KS, WS|세포마다 들어오는 연결 KS개를 WS의 .5~1.5배로. 나머지는 0~2 × W0|
|ORA, OAT|조합마다 세포 ORA개를 OAT틱부터 셋 틱 동안 밖에서 켬. 배울 때와 물을 때 모두|
|CS|들어오는 연결의 합을 CS로 묶음. 개발에서만 봄|
|PK, TP|문턱이 제일 세게 밀렸을 때(TP틱에 걸쳐 잊음)의 PK배까지 오름. 개발에서만 봄|

cases.csv의 free_cells는 시험에서 조합 하나 이상에 두 번 넘게(네 번 물음 가운데) 켜진 남는 세포의 수, free_combos는 그 세포 하나가 켜진 조합의 수다.
