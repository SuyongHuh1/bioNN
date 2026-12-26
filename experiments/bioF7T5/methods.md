# F7-T5 재현

    g++ -std=c++17 -O3 -march=native -ffp-contract=off -w run.cpp -o t5
    python3 measure.py ./t5       # 코어 둘에서 약 70분. 끊기면 이어서 돈다
    python3 analysis.py > summary.txt    # ../bioF7E4, T3, T4의 cases.csv도 읽는다

run.cpp는 [F7-T4](../bioF7T4/methods.md)의 것에 SPL(막 온 자극의 세기를 두 때만 듣는 이웃에게만 줌, 개발에서만)을 더했다.

자취의 세기는 시간 칸 b(0~15)에서 1 − AD × b/16 + FR × exp(−b/2)다. 이 회로는 AD .5, FR 1, 깎는 양 GB .3이다.
회로 이름: one 이 회로, loud FR 3, weak GB .1, t3_loud T3에서 AD를 빼고 FR 3, t3_small T3에서 이웃 하나의 세포를 32개로. give와 mix는 T3와 T4의 값이다.
