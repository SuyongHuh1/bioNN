# F7-E4 재현

    g++ -std=c++17 -O3 -march=native -ffp-contract=off -w run.cpp -o bin/e4
    g++ -std=c++17 -O3 -march=native -w ../bioF7E1/run.cpp -o bin/e1
    g++ -std=c++17 -O3 -march=native -w ../bioF7N1/u6/run.cpp -o bin/n1
    python3 measure.py bin        # 코어 둘에서 약 한 시간 반(다른 일과 함께 돌림)
    python3 analysis.py > summary.txt

run.cpp는 [F7-E3](../bioF7E3/methods.md)의 것에 스위치 셋을 더했다. 모두 0이면 출력이 글자까지 같다.

|스위치|뜻|
|---|---|
|KO|기다림의 세기. 세포마다 들어오는 연결 옆에 기다림 u를 둔다. 0에서 시작해, 켜질 때마다 그 자극이 그때 왔으면 1, 아니면 0 쪽으로 10%씩 간다. 지금 오지 않은 자극의 u를 더해 KO배만큼 들어온 것에서 뺀다|
|GATE 1|이웃이 듣는 가장 이른 칸보다 더 최근의 칸에 자취가 있으면 그 이웃은 켜지지 않는다|
|WIN 8|이어진 여덟 칸을 듣는다|
|BLIND 1|기다림이 때를 따지지 않는다. 어느 칸이든 그 자극이 왔으면 온 것으로 친다|

cases.csv의 cells는 쓰인 만남 세포, links는 세기 0.6 이상인 들어오는 연결(N1은 모든 연결)이다.
