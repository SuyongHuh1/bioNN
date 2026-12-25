# F7-T3 재현

    g++ -std=c++17 -O3 -march=native -ffp-contract=off -w run.cpp -o e5
    python3 measure.py ./e5       # 코어 둘에서 약 35분
    python3 analysis.py > summary.txt    # ../bioF7E4/cases.csv도 읽는다

run.cpp는 [F7-E4](../bioF7E4/methods.md)의 것에 스위치를 더했다. 모두 0이면 출력이 글자까지 같다.

|스위치|뜻|
|---|---|
|GB|세포가 한 번 켜질 때마다 다른 이웃의 세포가 쌓은 것에서 빼는 양(문턱 1). 0보다 크면 경주를 멈추지 않고 60틱 동안 주고받는다. 같은 이웃은 쌓은 것을 모두 잃고, 켜진 세포는 비우고 다시 쌓는다. 한 번이라도 켜진 세포가 배우고 말한다|
|AD|옅어짐. 시간 칸 b의 자취를 1 − AD × b/16의 세기로 켠다|
|TT|주고받는 틱. 60|
|CW 1|말할 때 켜진 횟수만큼 센다(쓰지 않음)|
|FULL 1|기다림이 약하게 온 자극도 온 것으로 친다(확인 뒤 개발에서만)|
|DIAG 2|배울 때 켜진 이웃의 비율과, 그 가운데 가장 최근 자극을 듣는 이웃의 몫을 stderr로 냄|

cases.csv에서 part가 speak인 줄은 a 켜진 이웃의 비율, b 그 가운데 최근 자극을 듣는 몫이다. nw_give는 기다림을 뺀 것이다.
