# F7-L2 재현

    g++ -std=c++17 -O3 -march=native -w run.cpp -o run
    ulimit -s 65536; ./run 152000 DIR 1 WIDE 1 LO 0 HI 4 KEEP 1 KA .5 KF .02 RT .2 RACE 1 RF .1 DEP 8 END 34 DIAG 1
    base64 -d raw.tar.xz.b64 | tar -xJf - ; python3 analysis.py raw | diff - summary.txt

방식별 스위치와 시드는 arms.json, 개발은 dev/arms.json과 dev/dev.csv에 있다. [F7-L1](../bioF7L1/methods.md)의 스위치에 다음을 더했다.

|스위치|뜻|
|---|---|
|RACE|0 문턱, 1 경주, 2 문턱도 넘고 경주도 이겨야(cap), 3 둘 중 하나(floor)|
|POOL, RF|경주하는 이웃의 수, 켜지는 비율|
|OUTR|1이면 출력도 경주에 든다. 확인에서는 0|

경주의 비김은 세포마다 정해진 차례로 가른다. 단서가 들어오는 동안 입력 세포는 경주에서 빠진다. 행의 형식은 L1과 같다. RACE 0은 L1의 5개 파일과 바이트까지 같았다. 8·12단계는 배선 5에서 출력 자리를 찾지 못해 SKIP 행만 남는다.

집계 코드는 실행 뒤 한 번 고쳤다. SKIP 행을 만나면 멈추던 것을 건너뛰게 했고 판정 기준은 바꾸지 않았다.
