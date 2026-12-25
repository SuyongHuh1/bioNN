# F7-R3 규칙과 재현

    g++ -std=c++17 -O3 -march=native -ffast-math -w run.cpp -o run
    python3 measure.py ./run     # 2코어에서 약 10분. cases.csv를 새로 쓴다
    python3 analysis.py | diff - summary.txt

회로는 [R2](../bioF7R2/methods.md)와 같다. 기본값을 R2의 slow로 바꿨다(TH 1, GL .1, TS 100).

|스위치|뜻|
|---|---|
|WD|1 시간만 다른 여섯 경험, 2 일곱 자극의 줄 셋, 3 xor, 4 both, 5 halves, 6 외우기|
|SEQ 1|여덟 조합씩 네 묶음을 차례로(세계 6)|
|DP|약해지는 빠르기 ÷ 굵어지는 빠르기. 1이면 R2의 규칙|

맞음: 시험 때 결과가 올 무렵(−4~+5틱) 답 무리가 다른 후보보다 많이 켜져야 한다. 결과가 둘이면 둘 다 맞아야 한다. silent는 한 결과라도 후보가 하나도 켜지지 않은 비율. 활동이 12%를 넘어 이어지면 폭주로 보고 0으로 친다(limit 99999).

끝날 때 stderr에 남는 세포가 무엇에 켜지는지 적는다.
