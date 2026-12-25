# F7-R2 규칙과 재현

    g++ -std=c++17 -O3 -march=native -ffast-math -w run.cpp -o run
    python3 measure.py ./run     # 2코어에서 몇 분. cases.csv를 새로 쓴다
    python3 analysis.py | diff - summary.txt

[R1](../bioF7R1/methods.md)과 같고 다음만 더했다.

**느린 억제 세포 120.** 빠른 억제 세포와 같은 문턱(6)과 새는 빠르기로 흥분 세포 모두에게서 받는다. 켜질 때마다 누름 S가 GL/120만큼 오르고, S는 100틱의 시간 상수로 풀린다. S만큼 모든 흥분 세포가 켜지기 어려워진다. 배우지 않는다. 경험 사이에 비우지 않는다.

|스위치|뜻|
|---|---|
|GL, TS|느린 누름의 세기, 풀리는 시간. GL 0이면 없음|
|HM 2, TGT, HR|N5식. 틱마다 모든 문턱이 HR × (켜진 비율 − TGT)만큼 움직임|
|HM 1|세포마다 제 활동을 따라 움직임. 개발에서만 봄|

GL 0 HM 0의 출력은 R1과 같다(시드 1에서 확인). 나머지 스위치와 cases.csv는 R1과 같다.
