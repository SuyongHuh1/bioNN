# F7-R8 규칙과 재현

    g++ -std=c++17 -O3 -march=native -ffast-math -w run.cpp -o run
    python3 measure.py ./run     # 2코어에서 약 25분. cases.csv를 새로 쓴다
    python3 analysis.py | diff - summary.txt

[R6](../bioF7R6/methods.md)의 split.cpp와 [Q2](../bioF7Q2/README.md)에 더한 것:

|스위치|뜻|
|---|---|
|TR|세포의 목표 활동이 제가 켜진 비율을 TR틱에 걸쳐 따라감. HP에서 출발. 0이면 고정|
|HF|그 바닥|

새 규칙은 이미 있던 NEWR 1과 DP다. 켜질 때 w += ETA·x(1−w), 보낼 때마다 w ×= 1−DP. 값은 arms.json에 있고, 앞에 적은 q2를 뒤에 적은 값이 덮어쓴다.
dead는 활동이 12%를 넘어 이어진 것. 작은 세계는 50, 큰 세계는 0으로 친다.
