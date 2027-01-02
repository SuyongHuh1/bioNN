# 재현과 검산

2027-01-02 · Linux x86-64 · g++ 14.2.0 C++17 -O3 -DDIM=48 · Python 3.12.16 · NumPy 2.3.5 · pandas 2.2.3 · SciPy 1.17.0

[본시험 계획 7718f60](plan.md)과 [실행 코드 d1387b1](run.py)을 기록한 후 본시험을 열었다. [노출 진단 76db8c2](dose-plan.md)은 본시험을 본 뒤, [확인 0e923a3](confirm-plan.md)은 그 진단 뒤 각각 새로운 시드에 대해 고정했다. 여유 검사의 수치 구현과 연속 사건 판독의 존재 검사는 사후 분석이다. 여유 계산은 같은 함수 [margin.py](margin.py)를 공유한다.

저장소 루트에서 다음을 실행한다. 기존 접점 코드와 과제 헤더의 해시를 검사한다. Git 작업 트리 밖에 출력한다.

~~~bash
set -eo pipefail
cd experiments/bioF7Q3Collective/process/trace/contingency
out=$(mktemp -d)
mkdir -p "$out/h" "$out/data"
export OPENBLAS_NUM_THREADS=1
python3 ../local/build.py "$out/h"
python3 run.py dev "$out/data" --headers "$out/h" --jobs 4
python3 run.py test "$out/data" --headers "$out/h" --jobs 4
python3 stats.py "$out/data" test | cmp - summary.txt
python3 geometry.py "$out/data" | cmp - geometry.txt
python3 dose.py "$out/data" --headers "$out/h" --jobs 4 | cmp - dose.txt
python3 confirm.py "$out/data" --headers "$out/h" --jobs 4 | cmp - confirm.txt
python3 compose.py "$out/data" --headers "$out/h" --jobs 4 | cmp - compose.txt
(cd "$out/data" && sha256sum *.csv) | cmp - raw.sha256
~~~

전체 CSV 12개, 헤더 제외 477,120행을 새로 만든 헤더와 두 번째 실행에서 다시 생성해 바이트 단위로 대조했다. 컴파일러·표준 라이브러리 난수 섞기·수치해석기 버전이 다를 때는 판독 여유의 끝자리나 궤적이 달라질 수 있다. [해시](raw.sha256)는 위 환경 기준이다. 원시 CSV와 개별 전하는 별도 비공개 묶음에만 둔다.

## 파일과 단위

|파일|행 수|내용|
|---|---:|---|
|dev / test 각 base|384 / 12,288|중립만 학습한 준비 상태에서 F, 직접 G, 경유 G 정답 수|
|dev / test 각 trial|9,216 / 294,912|회로, 시드, 과제, 첫 배치, 학습 기, 길이별 여섯 칸|
|dev / test 각 state|576 / 18,432|사건 0=N, 1=E₀, 2=E₁ 및 이력 0=AB, 1=BA별 F 전하|
|witness|1,024|T, A, S, W의 반전 판독 여유. L·R은 해석적 상한|
|dose|27,648|1배, 16배, 길이 0만 학습한 1배(표기 0)|
|confirm-trial|73,728|16배 독립 확인. 1기와 2기 및 2기 교란|
|confirm-double|12,288|F 정답 기호를 고정한 G, 연속 사건과 중립 대조|
|compose-state / compose-margin|25,600 / 1,024|각 물리적 경로의 F 전하와 두 사건까지 합친 판독의 여유|

- start는 처음 E₀를 유지로 보는 0과 반대로 보는 1이다. 2기는 같은 회로에서 역할을 뒤집는다. phase 3은 1기를 복사한 별도 2기 교란이다. set0, set1은 수정 시 한 값으로 덮어쓰며 flip은 순서를 반전하고 stay는 그대로 둔다.
- trial의 neutral, retain, change는 이력 두 개 중 후속 8열까지 맞힌 개수다. branch는 첫 기호만 맞힌 수, direct와 via는 각각 G까지 독립적으로 검사한 6칸 중 성공 수다. path는 F 진입과 경유 후 M 두 번의 정확성을 확인한다. swap은 이력과 그 정답을 동시에 다시 매긴 일관성 검사다. 독립적인 인과 증거로 세지 않는다.
- firstDiff, zDiff, writeDiff는 역할을 바꾼 상대 회로와 물리적으로 같은 사건을 비교한 횟수다. N을 제외하면 행당 4개다. 두 배치에서 같은 비교가 거꾸로 반복되므로 별도 표본으로 쓰지 않는다. writeDiff와 update는 d=0,3에서만 측정한다. update는 첫 G 갱신 차이의 최대 노름이다.
- delta는 두 사건에서 이력별 전하 차이의 차에 대한 2-노름이다. contrast는 같은 연산을 F 후보 점수 차에 적용한 C다. peak는 최대 절대 전하, worst는 국소 관측의 최대 제곱 특징 노름(편향 포함)을 32로 나눈 값이다. used와 calls는 준비 중 회로 사용량이다. bad는 수치 실패를 뜻한다.
- confirm-double의 K와 M은 유지와 수정 역할을 뜻한다. M은 이 파일의 열 이름에서만 수정이며 일반 명령 M과 별개다. NN은 두 번의 중립이다. clamp는 올바른 F 기호를 고정한 진단이다. compose-state의 A, B는 순서 이력 뒤에 붙인 물리적 사건 E₀, E₁이다.
- 6개 주 차이의 대응 20,000회 재표집은 두 기와 길이, 배치, 극성을 먼저 시드별로 묶는다. Wilson 95% 구간은 각 성공률의 개별 구간이다. 성공 차이의 각 꼬리는 0.05/12로 둔다. 같은 분석 틀을 적용한 두 실험은 합치지 않는다.
