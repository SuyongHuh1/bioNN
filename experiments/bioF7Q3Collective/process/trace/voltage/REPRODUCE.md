# 실행과 검산

2027-01-02 · [결과](README.md) · [구조](leak.hpp) · [주 계획](plan.md) · [판독 진단](diagnostic.md)

Linux x86-64, g++ 14.2.0, C++17 -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0. 그림은 Matplotlib과 한글 글꼴을 사용한다.

- 이전 기준 38767e2 → 주 계획 609456b → 셀과 검사 a763ddd. 개발 1870101~1870108에서 셀을 검산한 뒤 1871101~1871356 본시험을 실행했다. 집계 66349ed는 본시험 실행 중 결과를 열기 전 기록했다.
- 개발 표본을 본 뒤 추가 진단 95b139e를 본시험 실행 중에 기록했다. 판독 가능성의 첫 계산이 오래 걸려 그 계산을 멈추고 HiGHS 내부점법을 우선 사용해 완주했다. 관측과 과제, 표본, 여유 기준은 유지했다. 최대 2,000회 후 다른 해법을 시도하며 계산한 해를 원래 좌표에서 재검증한다.
- 개발과 본시험은 두 번 빌드하여 여섯 CSV와 집계를 바이트 단위로 대조했다. 추가 진단의 상태를 별도 실행으로 다시 생성하고 검산했다. 같은 시드의 재현은 독립 표본을 추가하지 않는다.

## 저장소 루트에서 실행

~~~bash
set -eo pipefail
cd experiments/bioF7Q3Collective/process/trace/voltage
out=$(mktemp -d)
mkdir -p "$out/data" "$out/h"
export OPENBLAS_NUM_THREADS=1
python3 ../local/build.py "$out/h"
python3 run.py dev "$out/data" --headers "$out/h" --jobs 4
python3 run.py test "$out/data" --headers "$out/h" --jobs 4
python3 stats.py "$out/data" test | cmp - summary.txt
python3 behavior.py "$out/data" | cmp - behavior.txt
python3 verify.py "$out/data" --headers "$out/h" --jobs 4 | cmp - verify.txt
python3 downstream.py "$out/data" --headers "$out/h" --jobs 4 | cmp - downstream.txt
(cd "$out/data" && sha256sum *.csv) | cmp - raw.sha256
python3 plot.py
~~~

[기존 빌드](../sequence/run.py)와 [기존 일정](../sequence/sequence.cpp)의 해시를 확인한다. 기존 헤더를 임시 폴더에서만 생성해 T 전이를 호출하는 자리를 [P와 T를 함께 실행하는 함수](leak.hpp)로 대체한다. 원래 파일은 수정하지 않는다. 관측 없이 같은 상태를 재사용하는 최적화는 F 전에 F가 호출되지 않으며 사건 훈련에서 F만 갱신하기 때문에 가능하다. 실행 중 전체 재호출로 대조한다. 컴파일러 및 표준 라이브러리의 난수 섞기, 수치해석기 버전에 따라 마지막 자리나 경로가 달라질 수 있다. [원자료 검사값](raw.sha256)은 위 환경 기준이다.

## 비공개 CSV 9개, 헤더 제외 237,632행

|파일|행 수|내용|
|---|---:|---|
|dev-f / test-f|4,160 / 133,120|F의 두 이력 정답 수와 후속 명령열|
|dev-g / test-g|1,536 / 49,152|배치가 반대인 모델끼리의 G 개입|
|dev-failure / test-failure|0 / 0|수치 또는 필수 경로 실패 시드|
|matched|256|초기 가중치, 활성 위치, F 진입 상태 검산|
|downstream|49,152|직접 관측으로 훈련한 진단 G의 결과 및 G 전하|
|margins|256|사후 선형 판독의 여유|

- **공통**에서 cell은 T 또는 P다. kind는 flip, set0, set1, order0, order1이고 omit은 −1이면 한 사건 학습, 0~3이면 AA·AB·BA·BB 중 해당 배열 제외다. start=0,1은 첫 배치이고 phase는 1,2다. d는 합류 뒤 여분의 공통 명령 수다. 한 쪽의 수치 또는 필수 진입 오류는 대응 시드 단위로 실패 처리한다.
- **F**의 N,A,B,AA,AB,BA,BB는 두 이력 중 첫 답과 이후 세 단계의 8개 명령열 모두를 맞힌 수다. 긴 구간에서 시험하지 않은 두 사건 칸은 −1이다. first는 첫 선택만 맞힌 합계다. peak와 worst는 해당 시드에서 그때까지의 최대 절대 전하와 편향 포함 제곱 특징 노름을 32로 나눈 값이다. okpath는 진입이 정확한 횟수다. 이전 프로그램과 개발 11,200개 칸이 일치한다.
- **G**에서 두 시작 방향은 한 행의 한 쌍이다. event와 h는 물리적 사건과 과거 순서다. y0,y1은 서로 다른 목표 번호이며 fixed는 양쪽에 똑같이 넣은 F 후보 번호다. fOK는 원래 F가 양쪽 모두 맞았는지 표시한다. native 계열은 같은 자연 출력을 냈는지, G 선택이 달랐는지, G 전하와 첫 갱신 차이 크기, 양쪽 G가 맞았는지를 담는다. 이 값은 fixed에 따라 중복되므로 자연 조건에서는 fixed=0 행만 센다.
- postStep은 F 직후 노름 차이, active는 첫 전하 차이를 만든 좌표 수다. post와 write는 G 전하와 새 G 갱신의 차이 노름이다. scoreGap은 두 배치의 정답 방향 G 점수 차이 평균이다. forcedDiff, correct, wrong, full은 기호를 고정했을 때 G가 달라졌는지, 양쪽이 모두 맞거나 반대였는지, 양쪽 후속 경로도 맞았는지를 센다. b로 시작하는 G 성과는 중립의 기호를 균형 있게 맞춘 별도 G다. clampOK와 balancedPath는 두 M을 거친 경로 및 공통 누설 대조의 진입 검사다.
- **downstream**의 e는 N,A,B를 0~2로 표시한다. 새 G는 1기에서 두 회로의 예시를 섞어 직접 학습한다. 두 시작 배치의 거리 16,384개를 주 시험과 대조했다. margins는 1기 단독 및 두 기 동시의 최소 부호 여유를 담는다. 사후 해는 회로에 주지 않는다.

주 판정은 시드 내 모든 조건을 먼저 묶은 뒤 Wilson 개별 95% 구간 및 시드 대응 재표집 20,000회(1871000)를 사용한다. 두 주 차이의 각 꼬리는 0.05/4다. 나머지는 보정 전의 설명용 구간이다. 자연 출력의 선택 비교 재표집 난수는 1871200이다. 모든 시드의 결과가 같을 때 대응 재표집 구간은 한 점으로 모일 수 있어 성공률의 Wilson 구간을 함께 제공한다.
