# F7-E1 쓰는 법

```
g++ -std=c++17 -O3 -march=native -w run.cpp -o e1
python3 measure.py ./e1          # 등록 시드 192000~192011. 코어 둘에서 약 38분
python3 analysis.py > summary.txt
```
g++ 13.3.0, Ubuntu 24.04에서 돌렸다.

## 다른 회로로 재기
- **N1을 고친 것**: 고친 run.cpp에 `diff ../bioF7N1/run.cpp run.cpp`로 나오는 줄만 옮긴다. 모두 시험지를 읽고 채점하는 줄이다. 그다음 `python3 measure.py ./새것 첫시드 끝시드 새것.csv`, `python3 analysis.py 새것.csv`. 다른 스위치는 arms.json을 베껴 고치고 다섯째 인자로 준다. 등록한 비교 갈래(memo, wide)가 없으면 판정은 건너뛰고 성적표만 나온다.
- **전혀 다른 회로**: `Exam ex(seed,type,rev,세계,M,D,G)`를 만들고, `ex.cue(b)`가 주는 (무늬, 틱)을 차례로 보여 준 뒤 떠올린 장면을 `ex.answer(b,s)`와 견준다. `s`가 비면 고요함이다. 겪게 할 때는 `ex.held[b]`인 조합을 뺀다.
- 고친 것을 고르는 데 쓴 시드로 성적을 적지 않는다. 192000~192011은 공개된 N1의 값을 낸 시드라, 같은 시드로 짝지어 견주는 데만 쓰고 고르는 데는 쓰지 않는다.

## 스위치
WD 9 시험지. XW 세계(1 xor, 2 both, 3 two, 4 three, 5 order와 slow, 6 recent, 7 vary), XM 자극 수, XD 자극 하나의 틱, XG 두 자극 사이의 틱(XW 1). 나머지는 [N1의 methods](../bioF7N1/methods.md)와 같다. DUO 1이 split, EXT 0이 memo, W가 쓰는 시간이다.

## 출력
cases.csv: 과제, 갈래, 시드, 배선(0, 5), 과제 짝(0, 1), 겪은 횟수, 부분(all 여덟 줄, up 위 넷, low 아래 넷), 겪은 조합, 처음 보는 조합, 알아보는 세포와 그 연결, 만남 세포와 그 연결, 믿을 만한 만남 세포.
xor, both, two, three, wait는 조합을 한 번씩, 사이의 자극이 매번 바뀌는 order, slow, recent, vary는 두 번씩 묻는다. 묻는 동안에는 배우지 않고, 끝나면 활동을 묻기 전으로 되돌린다.
