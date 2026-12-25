# F7-N4 스위치와 재현

    g++ -std=c++17 -O3 -march=native -ffp-contract=off -w run.cpp -o run
    python3 measure.py ./run     # 2코어에서 약 75분. cases.csv를 새로 쓴다
    python3 analysis.py | diff - summary.txt

바탕은 [F7-N3](../bioF7N3/methods.md)다. LAT 8만 주면 N3와 출력이 같다.

|스위치|뜻|
|---|---|
|HF|떠올리는 문턱. 맞은 몫 × 말하는 결과가 맞은 정도가 이것을 넘어야 한다(N3 0.4)|
|LN 1|이어진 자극을 세기 × 8이 아니라, 그 자극의 가장 센 이음을 1로 맞춰 켠다|
|LTH|이보다 약한 이음은 전하지 않는다|
|WIN 6 W0 .3|만남 이웃이 이어진 여섯 칸을 듣는다. 들어오는 수가 늘어 처음 세기를 낮췄다|
|WAV n|문턱 대신 겨루기. 이웃마다 가장 센 세포 하나가 켜져 떠올리고, 쉬고, 다음이 켜지기를 n번|
|MUL 1|떠올리는 세포를 모는 힘이 자극 + 결과가 아니라 자극 × 결과다. 켜지는 문턱 1은 그대로다|
|TW 1, 2|떠올려진 자극끼리도 겨룸|
|FF|이어진 자극이 만남 세포를 이만큼 누르기도 함|
|GW, GR 1|가장 먼저 켜질 이웃보다 GW배 늦으면 켜지지 못함. GR 1이면 읽을 때만|

새 시드로 잰 회로는 [arms.json](arms.json)에 있다. TW, FF, GW는 개발 시드에서만 봤다.

진단 코드: [dev/rules.cpp](dev/rules.cpp)는 떠올리는 규칙 25가지를 같은 경험에서 견준다. [dev/diag.cpp](dev/diag.cpp)는 완벽한 이음을 넣고(ORA) 이긴 세포의 답을 센다. 둘 다 dev 폴더에서 컴파일한다.
