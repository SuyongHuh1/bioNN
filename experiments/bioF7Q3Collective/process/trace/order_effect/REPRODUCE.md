# 관측 순서와 표지 대조 재현

2027-01-02 · [등록 4cf13a6](plan.md) · [구현 e08cc66](order.cpp) · [보충 범위 c97305d](diagnostics-plan.md) · [판정](README.md)

Linux x86-64, g++ 14.2.0 C++17 -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3. 현재 디렉터리에서 아래 순서로 실행한다. 앞선 회로의 추출 과정을 재사용한다. 실행 결과는 지정한 임시 폴더에만 저장된다.

~~~bash
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset ORDER_AUDIT ORDER_DETAIL
b=$(mktemp -d)
python3 ../selective/build.py "$b"
sh run.sh "$b" > "$b/order.log"
cmp "$b/order.log" out/checks.txt
python3 check_math.py | cmp - out/math.txt
python3 detail.py "$b"
(cd ../general_exception && sh run.sh "$b" dev)
python3 ../cochange/run.py "$b" q3compare 96001 4 1628 "$(head -1 "$b/ge/dev.csv")" "$b/order/ref.csv"
python3 audit.py "$b/order" | cmp - out/audit.txt
python3 sensitivity.py "$b/order" | cmp - out/sensitivity.txt
for f in out/*.csv; do cmp "$f" "$b/order/$(basename "$f")"; done
~~~

## 비교와 검산

- [실행](run.sh)은 기존 네 상황 실행기의 main 앞까지 직접 포함한다. 첫 G부터의 쓰기·결합·전하·유효성 검사는 같은 코드를 호출한다. [배치](batch.py)는 시드당 본체 416행, 검산 16행을 분리한다. 개발 시드 96001–96004, 본 시드 96101–96356이다. [이전 실행기 대조](audit.py)는 개발 시드 64행에서 각 회로의 과거 양쪽 성공, 분리, 사슬 형성이 일치해야 한다. 실험 길이와 순서가 달라 이후 결과는 직접 대조하지 않는다.
- 같은 시드·팔·거리·경로 구성 안에서 12묶음의 역할과 극성을 평균한다. 한 묶음의 네 채점 상황과 네 민감도 대조는 같은 상태에서 복제한다. 마스크와 전하가 답에 의존하지 않는 구간만 사전 계산한다. P는 관측으로 주지 않는다. 복제·표지 치환·전하 초기화·정답 부여와 측정은 외부 시험 장치다.
- [집계](analyze.py)는 시드 내 12묶음을 독립 표본으로 세지 않는다. L,H는 같은 시드를 묶어 10,000회 재표집한 백분위 95% 구간이다. 난수 시드는 20270210이다. N은 12묶음 전체 동시 성공 시드 수이고 lo,hi는 Wilson 구간이다. passed는 완주 205개 이상이면서 하한이 0.70을 넘는 경우, partial은 pair와 interaction의 하한이 모두 양수인 경우다. 사전등록한 기전과 기능 확인 외의 구간은 다중비교 보정을 하지 않은 탐색용이다.
- [전체](out/means.csv)는 2거리 × 4경로 조합 × 2쓰기 × (두 방문 6종 + 네 순서 각각 5종) = 416행이다. [대표 조건](out/primary.csv)은 noBB, d=0의 52행이다. [대응 차이](out/effects.csv)의 cut은 같은 순서 live에서 대조를 뺀 값, order는 shuffle에서 다른 순서를 뺀 값, order_by_cut은 live의 순서 차이에서 fixed의 순서 차이를 뺀 값이다.
- dev.csv, test.csv는 각 1,664행, 106,496행의 시드별 원시 집계다. paired.csv는 주 조건 13,312행의 분석용 변환값이다. dev-audit.csv, test-audit.csv에는 수치 검산 및 사슬별 사례 수를 담았다. ref.csv는 과거 실행기의 자료다. detail.csv는 동일 주 조건만 재생한 [추가 관측](detail.py)이다. 각 방문의 전압 시계열은 저장하지 않았다. 이 7개 파일은 저장소 밖에서 별도 제공한다.

## 지표 정의

|열|정의|
|---|---|
|pre, sep|양쪽 과거의 세 경로 연산 성공, 검사 시 네 상황 모두 세 경로 분리|
|ok, pair, seen|네 상황의 전체 연산 성공, P 기호 네 개 정답, P의 수정 후 기호와 후속 검사만 제외한 연산 성공|
|a, b, c, d0, acc|[A–D](../general_exception/plan.md)별 P 새 답률, 네 칸 단순 정확도|
|interaction|a−b−c+d0, 답 선택에서 나타난 상호작용|
|ms, me, margin|S가 새 답일 때 E의 새 답과 옛 답 간 P 전위차 차이, S 중심 값과 E 중심 값 및 그 차|
|js, je, j, absj|각 사슬의 S·E 전위 이중차, 사슬 간 차, 두 사슬 절대 이중차 평균|
|write, shift, link|첫 E 직후 j의 출력 쓰기, 이동평균, 관계 개폐 기여. 이 순서에 조건부|
|pulse, flip, opp|첫 S를 옛 답에서 새 답으로 바꿀 때 E 쓰기량 차, 부호 반전율, S가 새 답일 때 E의 두 기호에서 각각 올바른 부호가 나타난 비율|
|mask, edge|S에 따른 E의 쓰기 열 변화율, 네 답 중 S–E의 개폐가 서로 다른 비율|
|eligible, weight|초기 두 가지의 직전 기호가 옛 답이며 서로 다르고 시간 비교가 성립하는 비율, E 갱신 후 해당 결합의 이중차. 동일 가지의 결합은 0|
|next, absnext|첫 E 이후 동일한 새 S를 한 번 더 보여 주고 측정한 j와 사슬별 절댓값 평균|
|diffP|같은 cut에서 shuffle과 P 기호가 달라진 비율. 네 출력 기호를 그대로 비교하고 시드당 48건을 센다|

write부터 absnext까지는 SE에서만 측정한다. 긴 순서의 해당 열과 SE의 diffP는 자리표시 0이다. [검산](out/audit.csv)의 separate는 첫 S·E 쓰기와 직후 P 읽기 가지가 서로 다른 건수다. immediate, delayed는 표지 치환으로 네 가지 기호 조건 중 하나라도 P 전위차가 달라진 건수, separateDelayed는 separate에 속한 delayed다. [추가 검산](diagnostics.md)은 같은 가지 재사용과 크기 문턱까지 비교한다. [본 실행 로그](out/checks.txt) · [수치 검산](out/audit.txt) · [보충 계산](out/sensitivity.txt).
