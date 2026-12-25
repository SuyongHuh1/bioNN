# F7-N5 규칙과 재현

    g++ -std=c++17 -O3 -march=native -ffp-contract=off -w run.cpp -o run
    python3 measure.py ./run     # 2코어에서 약 90분. cases.csv를 새로 쓴다
    python3 analysis.py | diff - summary.txt

바탕은 [F7-N3](../bioF7N3/methods.md)다. LAT 8만 주면 N3와 출력이 같다(뒤에 문턱과 떠오른 수 두 칸이 더 붙는다). N4의 스위치도 남아 있지만 모두 껐다.

**움직이는 문턱.** 사건마다 떠오른 세포 수 n을 센다. 문턱 += 0.003 × (min(n, 9) − 3) / 3. 0 아래로는 내려가지 않는다. 층에 하나다. 배울 때만 움직인다. 떠오르는 정도(맞은 몫 × 결과가 맞은 정도)는 1을 넘지 않는다.

|스위치|뜻|
|---|---|
|HF|문턱의 시작값. KT가 없으면 고정값|
|KT|한 사건에 떠오를 수. 0이면 문턱이 움직이지 않음|
|RR|움직이는 빠르기 0.003|
|SOFT|떠오르는 정도에 더하는 흔들림의 크기|
|PG|먼저 떠오른 수마다 그 자리에서 더 누르는 세기. 개발에서만 봄|

**cases.csv.** threshold 그때의 문턱, recalled 앞 시험 뒤부터 한 사건에 떠오른 세포 수의 평균.

[dev/rules.cpp](dev/rules.cpp)는 문턱을 움직이는 방법들을 같은 경험에서 견준다. dev 폴더에서 컴파일한다.
