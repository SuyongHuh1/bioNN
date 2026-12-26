# F7-R6 규칙과 재현

    F="-std=c++17 -O3 -march=native -ffast-math -w"
    g++ $F run.cpp -o run; g++ $F split.cpp -o split
    python3 measure.py ./run ./split    # 2코어에서 약 15분. cases.csv를 새로 쓴다
    python3 analysis.py | diff - summary.txt
    python3 audit.py

**run.cpp**는 [R5](../bioF7R5/methods.md)에 아래를 더했다. 끄면 R5와 출력이 같다(외우기 시드 1).

|스위치|뜻|
|---|---|
|OQ, OC, OJ|손으로 켜는 세포를 망가뜨림. 반쪽만 맞는 조합 열에서 켜질 확률, 세포가 있는 조합의 비율, 켜지는 때의 흔들림(±틱). 배울 때와 물을 때 모두|
|LI, IE, IM, IT, ID, IL, IF|배우는 억제. p가 켜지고 IL틱 뒤부터 IT로 옅어지는 흔적 y가 남은 동안 q가 켜지면 M += IE·y·(IM−M). p가 켜질 때마다 M ×= 1−IE·ID이고 IL틱 뒤 q에서 M을 뺀다. IF 1이면 남는 세포끼리만|
|EP|[RF1](../bioF7RF1/methods.md)의 예상. 개발에서만 봄|

**split.cpp**는 [Q2](../bioF7Q2/README.md)에 아래를 더했다. 끄면 Q2와 출력이 같다(시드 101).

|스위치|뜻|
|---|---|
|SC|연결 하나가 싣는 몫. 세포를 k배로 늘리고 1/k로 둠|
|HX|둔해지는 한도|

셋째 과제의 회로에는 맡은 것이 없는 세포가 없다. split은 B를 받는 세포 가운데 A에 따라 켜지는 정도가 크게 갈리는 것의 비율이다. 갈렸다고 해서 답이 같은 A끼리 묶였다는 뜻은 아니다. 시드 하나씩(230004, 230107)을 다시 돌려 cases.csv와 같은 것을 확인했다.
