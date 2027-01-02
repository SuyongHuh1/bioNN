# 실행과 검산

[실험](README.md) · [판정 계획](plan.md) · [수학](math.md)

2027-01-02 · Linux x86-64 · Python 3.12.16 · NumPy 2.3.5 · pandas 2.2.3 · SciPy 1.17.0 · g++ 14.2.0 · C++17 -O3 -DDIM=48

GitHub 기준 7d7c598에서 출발했다. 계획 d940033과 구현 9058faa 이후 본시험을 실행했다. 집계 코드 dac95de는 본시험 실행 중, 본시험 결과를 집계하기 전에 기록했다. 개발 자료만 먼저 보았다. 반전 점수·판독 여유와 연속 경험의 쓰기를 뺀 비교는 별도 설명용 분석이다. 본시험 판정을 소급해 바꾸지 않는다.

저장소 루트에서 아래를 실행한다. 빌드와 원자료는 Git 작업 트리 밖에 둔다. 4개 작업 기준으로 여러 분이 걸릴 수 있다.

~~~bash
set -eo pipefail
cd experiments/bioF7Q3Collective/process/trace/sequence
out=$(mktemp -d)
mkdir -p "$out/h" "$out/data"
export OPENBLAS_NUM_THREADS=1
python3 ../local/build.py "$out/h"
python3 run.py dev "$out/data" --headers "$out/h" --jobs 4
python3 run.py test "$out/data" --headers "$out/h" --jobs 4
python3 stats.py "$out/data" test | cmp - summary.txt
python3 corners.py "$out/data" --headers "$out/h" --jobs 4 | cmp - corners.txt
python3 isolate.py "$out/data" --headers "$out/h" --jobs 4 | cmp - isolate.txt
(cd "$out/data" && sha256sum *.csv) | cmp - raw.sha256
~~~

직전 [실행기](../contingency/run.py)·[과제](../contingency/event.cpp)와 Modes 세포의 해시를 확인한다. 난수 섞기 구현이나 최적화기의 버전이 달라지면 CSV 끝자리 또는 궤적이 달라질 수 있다. [raw.sha256](raw.sha256)은 위 환경의 검사값이다. 원자료는 비공개로 별도 보관한다.

## 행과 열

|CSV|헤더 제외 행 수|단위|
|---|---:|---|
|dev-trial / test-trial|3,200 / 102,400|한 회로의 과제·시작 배치·기·여분 길이별 결과|
|dev-causal / test-causal|1,280 / 40,960|hold의 제외 배열에서 두 이력을 짝지은 개입|
|dev-failure / test-failure|0 / 0|수치 실패 시드|
|corner-state|17,920|반전 분석의 F 전하 48개|
|corner-margin|8,192|두 이력, 네 두 사건 조합의 정답 방향 점수 차와 후속 정답|
|corner-lp|2,048|각 배치와 물리적 제외 조합별 두 판독의 최소 여유|
|half|10,240|같은 한 사건 관측만 남긴 진단에서 7개 열의 정답 수|

- kind는 flip, set0, set1, order0, order1이다. arm은 solo, hold, shuffle, all이다. omit은 0,1,2,3으로 각각 AA,AB,BA,BB를 제외하며 solo와 all은 −1이다. start=0이면 첫 기에서 A가 첫 역할, start=1이면 B가 첫 역할이다. 2기는 반대다. 실제 답의 번호와 명령 기호는 시드에 따라 순열로 바뀐다.
- N부터 BBB까지 각 값은 두 이력 중 해당 F 첫 답과 이후 8열을 모두 맞힌 수다. branch는 15개 사건열의 두 이력에서 첫 선택만 맞힌 합계다. peak와 worst는 시드 진행 중 해당 행까지의 최대 절대 전하와 편향을 포함한 최대 제곱 특징 노름을 32로 나눈 값이다. 판정에는 누적 최대를 쓰지 않는다.
- need는 두 이력에서 정답이 달라야 하는 경우다. fPair, erased는 원래 상태 또는 평균으로 두 전하를 맞췄을 때 F 두 답을 맞힌 여부다. diffWorld는 물리적 경로가 같고 배치가 다른 두 회로에서 F가 달랐던 이력 수다.
- sameF는 같은 배치의 서로 다른 이력이 같은 F 기호를 낸 경우다. nativeG, nativeWrite는 그때 G의 첫 선택 또는 첫 쓰기에 차이가 있는지 표시한다. 클램프는 두 기호를 각 한 번씩 고정한다. postDiff, writeDiff, select, recover, correct는 각각 두 이력의 G 전하 차이, 새 접점 갱신 차이, 첫 G 선택 차이, 원래 두 이력 복원, 과제 정답 둘 일치인 고정 기호 수다. worldFixed는 같은 물리적 경로에서 반대 배치와 비교한 2기호 × 2이력의 동일성 검사 수다. low, high는 두 고정 기호에서 첫 쓰기 차이 노름의 범위다.
- summary의 old 또는 1only는 N,A,B 동시, held는 제외 배열 동시, joint는 이 두 조건의 교집합이다. rest는 나머지 세 배열, known은 rest와 old, all7은 일곱 배열, all3은 세 사건 여덟 가지다. solo와 all에는 hold의 네 질의에 맞춰 같은 회로를 반복 조회하며 시드 분모를 늘리지 않는다. order에서 주 분석은 AB와 BA만이다. AA와 BB는 개별 분석에만 둔다. 퍼센트는 개별 칸의 평균이다.
- corners는 본시험 코드의 learn과 goal을 호출하지 않는다. 역할을 물리적 기호의 홀짝으로 다시 계산해 반전 hold를 재학습하고 네 조합의 전체 정답 수 32,768개를 대조한다. margin은 정답 후보와 반대 후보 점수의 차이다. LP 해는 판정이나 훈련에 쓰지 않는다.
- isolate는 hold의 48칸 섞기와 한 사건의 위치·순서·결과를 모두 보존한다. 24개 연속 사건 자리를 건너뛴다. 각 관측을 초기 전하부터 시작하고 F만 변하므로 해당 자리의 쓰기를 끈 경우와 동일하다. 이 대조에만 한 기 30,720회 쓰기를 사용한다.

수치 실패는 해당 시드에서 모든 조건을 실패로 둔다. 시드 내 길이, 이력, 배치와 극성은 독립 표본으로 세지 않는다. 주 판정의 재표집 설정은 [계획](plan.md)에 있다. 연속 쓰기 제거와 개별 칸의 95% 구간은 추가 분석으로, 다중비교 보정 전의 시드 대응 백분위 구간이다.

헤더를 다시 생성해 개발과 본시험을 재빌드하고 추가 분석 두 개도 재실행했다. CSV 10개(헤더를 뺀 186,240행)와 집계 세 가지가 각각 바이트 단위로 일치했다. 이 검사는 같은 시드의 계산 재현성에 관한 것이며 독립 표본 수를 늘리지 않는다.
