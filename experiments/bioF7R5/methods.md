# F7-R5 규칙과 재현

    g++ -std=c++17 -O3 -march=native -ffast-math -w run.cpp -o run
    python3 measure.py ./run     # 2코어에서 약 20분. cases.csv를 새로 쓴다
    python3 analysis.py | diff - summary.txt

[R4](../bioF7R4/methods.md)에 더한 것:

|스위치|뜻|
|---|---|
|HM 3, HR, TGT, LO|문턱이 틱마다 HR × TGT 내리고 켜질 때마다 HR 오른다. TH와 LO 사이. 느린 누름을 더한 뒤 .2보다 낮아지지 않는다|
|FL 1|새 규칙에서 약해지기가 0이 아니라 처음 세기로 향한다. 처음 세기보다 아래면 그대로 둔다|

조합 세포를 세는 법은 plan.md. cases.csv의 when free_off는 남는 세포를 끈 것. purity, time, to_right, to_other는 조합 세포의 평균이고 없으면 0이다.
