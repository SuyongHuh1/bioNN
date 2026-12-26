# F7-R7 규칙과 재현

    g++ -std=c++17 -O3 -march=native -ffast-math -w run.cpp -o run
    python3 measure.py ./run     # 2코어에서 약 5분. cases.csv를 새로 쓴다
    python3 analysis.py | diff - summary.txt
    python3 audit.py             # 등록한 값을 따로 짠 코드로 다시 셈

[R6](../bioF7R6/methods.md)의 split.cpp에 아래를 더했다. 모두 끄면 출력이 같다(시드 5). 시드 하나(240009)를 다시 돌려 cases.csv와 같은 것을 확인했다.

|스위치|뜻|
|---|---|
|AL, TR|따라가는 목표. HP × (제 활동 ÷ HP)^AL. 제 활동은 TR틱에 걸친 평균|
|PK, TP, LO|문턱 = PK × 제가 받은 가장 센 것(TP틱에 걸쳐 잊음). 개발에서만 봄|
|EP|[RF1](../bioF7RF1/methods.md)의 예상. 옛 규칙과 새 규칙 모두에 곱함|
|NEWR 1|R4와 같은 생각의 규칙. 받은 것이 없는 연결은 그대로 두고, 보낼 때마다 DP만큼 약해짐|
|HPR|**진단.** 결과 세포만 목표를 따로 줌|
|ORW, ORG|**진단.** B → 결과 연결을 이상적인 값으로 바꿔 끼움. 개발에서만 봄|

DIAG를 켜면 stderr에 IN(decode, A까지 맞힘, 세포 하나가 켜지는 A의 수, 답에 치우친 정도, 활동)과 LIN(이상적인 합이 맞는 비율, 그 비, 배운 연결의 합이 맞는 비율, 그 비)을 적는다. 조합마다 열 번 물은 것으로 센다. 배운 연결의 합은 세기와 닿는 때만 보고 문턱, 억제, 순서는 보지 않는다.
