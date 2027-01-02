# 압축 실험 재현 및 집계 정의

[결과](README.md) · [수학](math.md) · [실행 전 등록 be30336](plan.md) · [실행 코드 e5f4538](compact.cpp)

Linux x86-64, g++ 14.2.0 C++17 -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3. 이 디렉터리에서 실행한다. 시드 4개씩 최대 8개 프로세스에서 계산한다.

~~~bash
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
b=$(mktemp -d)
python3 ideal.py | cmp - out/ideal.txt
python3 integer.py | cmp - out/integer.txt
sh run.sh "$b" > "$b/run.log"
python3 analyze.py "$b/compact" "$b/summary" > "$b/analysis.log"
cmp "$b/analysis.log" out/checks.txt
for f in out/*.csv; do cmp "$f" "$b/summary/$(basename "$f")"; done
(cd ../../redirect && sh run.sh "$b" dev && python3 batch.py "$b" 98001 4 compactref)
cp "$b/redirect/compactref.csv" "$b/compact/"
python3 audit.py "$b/compact" test > "$b/audit.log"
cmp "$b/audit.log" out/audit.txt
python3 tradeoff.py "$b/compact" | cmp - out/tradeoff.txt
~~~

[빌드와 실행](run.sh)에서 dev만 실행하려면 두 번째 인자로 dev를 준다. 이전 [네 상황 비교](../../general_exception/compare.cpp)와 [후속 경로](../../alignment/stream.hpp)에서 입력, 시간표, 기저 출력, 전하와 후속 명령열을 그대로 가져온다. G의 예측이나 관측 기호는 다음 물리 입력 전하로 들어가지 않는다. 그래서 같은 입력에서 움직이는 48전하, 가지, 마지막 기호, 관계를 모든 방식이 공유한다. 다른 G의 예측값이나 검사값을 학습에 주지 않는다. native는 기존 회로를 호출하며 검사 시 원래 판정기와 결과를 대조한다. 다른 방식은 각자의 보정량만 사용한다. 평가용 상태 복제는 저장 용량에 세지 않는다.

- [기본 분석](analyze.py)에서 입력 키는 seed, d, mix, env, arm, point다. 개발 98001–98004의 dev.csv 7,392행과 본 98101–98356의 test.csv 473,088행을 분리했다. 독립 표본은 본 시드 256개다. 각 행이 6개 역할 순열과 2개 극성의 12묶음을 요약한다. 각 묶음에는 사슬 2종과 공통·예외 2종이 있다. 원시 2개와 이전 실행기 개발 대조 compactref.csv 2,304행은 비공개로 제공한다. 각 방문의 전체 내부 파형은 저장하지 않았다.
- [검산](audit.py)에서 개발 native의 288행 × 15개 지표는 기존 redirect 실행기와 최대 약 5.01×10⁻¹⁴ 차이였다. 본 실행 후 검산 코드에서 열 이름 clip이 pandas 메서드와 겹쳐 대괄호 참조로 수정했다. 이후 전체 본 자료의 대응 및 포화 검사를 통과했다. 시뮬레이터와 판단 규칙은 그대로다. [검산 로그](out/audit.txt)와 [분석 로그](out/checks.txt)에 원시·집계 SHA-256을 기록했다. 별도 두 빌드의 dev.csv, test.csv, 집계 세 개 및 기본 분석 로그가 바이트 단위로 일치했다.
- [전체 집계](out/means.csv)는 2거리 × 4경로 × 3환경 × 11방식 × 7시점이다. [대표 조건](out/primary.csv)은 d=0, noBB, both의 77개 행이다. [대응 비교](out/effects.csv)는 같은 시점에서 arm 빼기 control이다. L,H는 동일 시드를 대응시켜 10,000회 재표집한 2.5%, 97.5% 분위수다. 난수 시드는 20270212다. [비용 비교](tradeoff.py)는 결과 확인 후 사후에 추가한 분석이다. 다중비교 보정은 하지 않았다.

## 과제와 시점

과거의 공통 기초 학습 1,920회, 관계 이력 1,539회, 옛 답 관측 96회를 거친다. both는 독립 균등 방문과 잠재 시점의 반복·건너뜀, burst는 군집 방문이다. 두 조건 모두 전하를 이월하며 실제 방문 전 공백은 독립적인 4/8틱이다. gridR은 한 순환에 세 경로를 한 번씩 섞고 방문마다 전하를 지운다. 방문표와 전하 처리를 동시에 바꾼 대조다. noBB는 AA, AB, BA를 뜻하고 noAA, noAB, noBA도 이름의 경로만 제외한다.

A,B의 과거는 E–S–P, C,D는 S–E–P다. S는 항상 새 답, E는 A,C만 새 답, P는 A만 새 답이다. 경로 역할 및 사슬은 관측자만 안다. first는 S가 처음 바뀐 직후다. e1, e6, e24는 이 S 한 번 이후 E만 각각 1, 6, 24회 관측했다. mix12, mix24는 별도 복제에서 S로 시작해 두 경로를 총 12, 24회 관측한다. all64는 따로 세 경로를 총 64회 경험할 수 있는 조건이다. 첫 관측은 공통이다. 검사 결과는 학습 상태로 돌아가지 않는다.

## 열 정의

|열|단위 및 의미|
|---|---|
|pre, graph, sep|두 과거 모두 수정 전 연산 성공, 두 과거 모두 정확한 사슬 형성, 검사 때 네 상황 모두에서 세 경로 분리. 각 12묶음 기준|
|ok, pair, seen|네 상황 모두의 수정 전후 세 경로와 후속 8명령열 성공, 숨긴 P 네 기호 모두 정답, 수정 후 P만 뺀 전체 성공. all64에서는 P가 관측될 수 있음|
|N|ok가 1인 시드 수. 12묶음을 전부 맞혀야 함|
|s,e,p|48상황에서 S,E,P 각각의 개별 정답률|
|a,b,c,d0|A,B,C,D 각각의 P 새 기호 출력률. 옛 답과 새 답 이외의 출력은 둘 모두 오답|
|sb,sd|B,D별 S 정답률|
|tie|네 출력 중 최댓값 동점인 검사 비율. 48상황 × 세 경로가 분모|
|reads,writes,changes|과거 G 1,635회 중 방문당 네 단자 합의 예측 읽기 항 수, 갱신 대상으로 지정한 값 수, 실제 값이 달라진 수. 중복 제어 저장소와 평균은 제외|
|move,flips|과거 방문당 공유 위치 이동 비율과 여섯 관계 중 개폐가 바뀐 쌍의 평균 수|
|clip|과거와 해당 새 관측 구간을 합친 방문당 포화한 성분 수. 반올림 뒤 범위를 넘었을 때 집계|
|peak,peakMax|저장한 G 값의 절댓값 중 시드별 최대의 평균과 전체 최대. 누적 계수와 직접 점수는 단위가 달라 크기를 그대로 비교하지 않음|

[고정 그래프 유리수 검산](out/ideal.txt)은 가변 그래프 학습 실험과 분리했다. [8비트 정수 산술 검산](out/integer.txt)은 1회 쓰기에 대한 전수 검사다. 각 프로그램의 연산 횟수나 경과 시간은 칩 측정치에 해당하지 않는다.
