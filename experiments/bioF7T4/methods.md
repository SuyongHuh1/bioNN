# F7-T4 재현

    g++ -std=c++17 -O3 -march=native -ffp-contract=off -w run.cpp -o t4
    python3 measure.py ./t4       # 코어 둘에서 약 세 시간. 끊기면 이어서 돈다
    python3 analysis.py > summary.txt    # ../bioF7E4, ../bioF7T3의 cases.csv도 읽는다

run.cpp는 [F7-T3](../bioF7T3/methods.md)의 것에 스위치를 더했다. 모두 0이면 맞힌 값이 같다.

|스위치|뜻|
|---|---|
|TAPR 5, WIN 2|이웃마다 시간 칸 열여섯에서 고른 두 칸만 듣는다. 120가지 짝을 차례로 준다|
|NW 52, WW 8|앞의 이웃 52곳은 이어진 여덟 칸을 듣는다|
|GW|넓은 이웃에 들어온 것의 배수. 1을 썼다|
|FR 3, FB 2|칸 b의 자취를 1 + 3 × exp(−b/2)의 세기로 켠다|
|OP 2|말할 때 켜짐과 꺼짐 연결의 차이를 세제곱한다|
|FULL 1|기다림은 약하게라도 온 자극을 온 것으로 친다|
|MAG, SQ, EU|기다림을 온 세기만큼 배움, 기다림의 제곱만 힘을 냄, 기다림이 바뀌는 속도(개발에서만)|
