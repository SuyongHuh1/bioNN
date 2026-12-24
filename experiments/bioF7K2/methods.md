# F7-K2 재현

    g++ -std=c++17 -O3 -march=native -w run.cpp -o run
    python3 measure.py ./run     # 2코어에서 약 50분. cases.csv를 새로 쓴다
    python3 analysis.py | diff - summary.txt

회로, 세계, 읽기는 [F7-U1](../bioF7U1/methods.md), 구간은 [F7-L16](../bioF7L16/methods.md), 규칙(PRT, CH)은 [F7-K1](../bioF7K1/methods.md)과 같다. 새 스위치를 끄면 U1과 출력이 같은 것을 두 조건(시드 180001, 180002, 1024회)에서 확인했고, 시드 184003을 다시 돌려 표와 같은 것을 확인했다.

acc는 여덟 줄을 통째로 맞힌 경험의 비율, lines는 맞은 줄의 비율, edits는 회로마다 남긴 안쪽 수정의 평균이다. 줄마다 출력을 두는 U1의 OR 스위치는 이 판에서 쓸 수 없다.
