# F7-Q4 규칙과 재현

    g++ -std=c++17 -O3 -march=native -ffast-math -w run.cpp -o run
    python3 measure.py ./run     # 2코어에서 약 18분. cases.csv를 새로 쓴다
    python3 analysis.py | diff - summary.txt

회로와 값은 [Q3](../bioF7Q3/methods.md)와 같다(arms.json의 base). 새 스위치를 켜지 않으면 Q3과 출력이 같다.

|스위치|뜻|
|---|---|
|BIG 4, OUT|조합 서른둘을 결과 OUT개에 아무렇게나 고르게 나눔|
|BLK 1|네모로 나눔. A와 B의 번호는 시드마다 섞는다. OUT 8은 (A 둘 × B 둘) 하나, 4는 그런 네모 둘, 2는 (A 넷 × B 둘) 둘이 한 결과|
|HOLD 1|A마다 하나, B마다 둘, 결과마다 고르게 여덟을 빼 둠|
|HY|결과 세포의 목표 활동량에만 곱함. **진단용 기교**|

맞음: 결과가 올 때쯤 답 무리가 다른 어느 무리보다 많이 켜져야 한다. 같거나 침묵이면 틀린 것이다.

**cases.csv.** cells 무리마다 켜지는 결과 세포, own과 other 그 세포가 네 번에 두 번 넘게 켜진 제 결과와 남의 결과의 조합 수, rect_share A 둘 넘게 B 둘 넘게 켜지는 세포의 몫, rect_fill 그 세포가 켜진 조합 수 ÷ (A의 수 × B의 수), rect_random 같은 수의 조합을 아무렇게나 골랐을 때의 값.
