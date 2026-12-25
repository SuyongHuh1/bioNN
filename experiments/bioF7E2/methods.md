# F7-E2 재현

    g++ -std=c++17 -O3 -march=native -ffp-contract=off -w run.cpp -o bin/e2
    g++ -std=c++17 -O3 -march=native -w ../bioF7E1/run.cpp -o bin/e1
    g++ -std=c++17 -O3 -march=native -w ../bioF7N1/u6/run.cpp -o bin/n1
    python3 measure.py bin        # 코어 둘에서 약 두 시간. 끝난 일은 bin/cases_e2.txt에 남아 이어서 돈다
    python3 analysis.py > summary.txt

run.cpp는 F7-N3의 것이다. `LAT 0 W0 .5`면 F7-N2, `LAT 8`이면 F7-N3다. WD 9는 [시험지](../bioF7E1/methods.md).

|스위치|뜻|
|---|---|
|ARG 0|알아보기에서 가장 센 하나를 고르지 않고 같은 틱에 문턱을 넘은 것을 모두 켬. DTK .001이면 시간을 열 배 잘게|
|ONE 1|결과가 온 뒤 다시 겨루지 않고 예상에서 켜진 세포가 배움(되돌아오는 연결도 쓰이지 않음)|
|INHG 10|경주를 멈추지 않고, 억제 세포가 이웃의 들어온 것에서 10을 뺌|
|LIN 1|시간 칸을 50틱에 고르게 나눔|
|TAPR 1, 2, 3|이웃마다 제비, 세포마다 이어진 넷, 세포마다 아무 넷|
|CUT .6|물을 때만 0.6보다 약한 들어오는 연결을 끊음. 배움은 그대로|
|HF, LAT|N3의 떠올리는 문턱과 전하는 배수|

bare는 ARG 0 DTK .001 ONE 1 INHG 10 PICK 0. cases.csv의 rest는 원래 회로가 내는 나머지 열이고, e2의 마지막 값은 세기 0.6 이상인 들어오는 연결 수다.
