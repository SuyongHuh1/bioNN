# F7-T6 재현

    g++ -std=c++17 -O3 -march=native -ffp-contract=off -w run.cpp -o t6
    python3 measure.py ./t6       # 코어 둘에서 약 80분. 끊기면 이어서 돈다
    python3 analysis.py > summary.txt

run.cpp는 [F7-T5](../bioF7T5/methods.md)의 것에 아래를 더했다. 모두 0이면 앞의 세계에서 맞힌 값이 같다.

|스위치|뜻|
|---|---|
|WD 10|한 회로에 세 과제. 외우기(WD 5의 경험 32가지), 버리기(시험지의 order, XM 8), 긴 과정(PRC 24, LEN 16)|
|TASK|1 외우기, 2 버리기, 4 긴 과정을 더한 값. 7이면 셋 모두. 과제마다 256 x 8번|
|MIX 0, 1, 2|무작위로 섞음, 외우기 버리기 과정 차례로, 거꾸로|
|REST|경험이 끝날 때마다 고요한 틱|
|DIAG 3|버리기를 물을 때 답을 아는 이웃과 나머지에서 켜진 세포 수와 말한 힘|
|HARD, KQ, KH, NOR|많이 쓰인 세포가 천천히 바뀜, 맞힌 세포가 예민해짐, 자주 켜진 이웃이 지침, 들은 양으로 나눔(개발에서만)|

cases.csv에서 part가 cells인 줄은 a 답을 아는 이웃에서 켜진 세포 수, b 나머지다. force는 말한 힘이다.
