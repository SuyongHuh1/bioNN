# 실행·검산 · coupled

2027-01-02 · [결과](README.md) · 출발 e52f6bc. 저장소의 같은 커밋을 내려받아 루트에서 실행한다.

|시험|등록|구현·결과|개발 첫 시드|본 첫 시드|시드당 행|
|---|---|---|---:|---:|---:|
|흔적 × G 쓰기|[da70e09](plan.md)|[cd51703](link.hpp), [5f7cdba](report.py), [b1d9d65](out/means.csv)|88001|88101|203|
|방향과 부호 편향|[5f7cdba](direction-plan.md)|[b1d9d65](direction.py), [73bf619](out/dir-bias.csv)|90001|90101|72|
|시점의 조건부 효과|[73bf619](timing-plan.md)|[d674582](timing.py)|91001|91101|36|
|독립 증분과 열거|[da70e09](plan.md) 5항|[4f30fd2](bayes.md)|별도|89101|[설명](bayes.md)|

각 C++ 단계는 개발 4시드, 본 256시드다. 등록과 구현 사이에 판정선을 바꾸지 않았다. 방향 대조는 첫 개발 관찰을 보고 새 시드로 등록했다. 시간 순열은 앞 두 시험에서 clock의 예외를 확인한 후 등록했다. 이력은 독립 시험 간에 다르며 한 시험 안에서 조건 간에 대응한다. 기저·학습·방문 및 경로 시드는 기존 [clock.cpp](../irregular/clock.cpp)를 상속한다. 재표집 RNG는 20270202, 20270204, 20270205다. Linux x86-64, g++ 14.2.0 -O3 -std=c++17 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, Matplotlib 3.10.8로 실행했다.

~~~bash
set -eu
cd experiments/bioF7Q3Collective/process/trace/coupled
b=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 ../selective/build.py "$b"
sh run.sh "$b" > "$b/first.log"
sh direction.sh "$b" > "$b/dir.log"
sh timing.sh "$b" > "$b/tm.log"
tail -n +3 "$b/first.log" | cmp - out/checks.txt
tail -n +3 "$b/dir.log" | cmp - out/dir-checks.txt
tail -n +3 "$b/tm.log" | cmp - out/tm-checks.txt
for f in out/*.csv; do
  case "$f" in out/bayes*) continue ;; esac
  cmp "$f" "$b/coupled/$(basename "$f")"
done
python3 plot.py "$b/coupled"
cmp "$b/coupled/summary.svg" out/summary.svg
mkdir "$b/oracle"
cp bayes.py "$b/oracle/"
python3 "$b/oracle/bayes.py"
for f in out/bayes*.csv; do cmp "$f" "$b/oracle/$f"; done
~~~

[첫 시험](run.sh)은 임시 경로 coupled/에 dev.csv와 test.csv를 생성한다. [방향](direction.sh)과 [시점](timing.sh)에는 dir-, tm- 접두사가 붙는다. 실행기의 원시 결과와 요약 15개 CSV가 각 단계의 두 빌드에서 바이트 단위로 일치했다. 위 세 명령은 앞의 두 줄에 개발·본 해시, 나머지에 집계·검사 결과를 남긴다. 소스의 헤더를 임시 위치에 추출하므로 같은 b에서는 순차 실행한다. 첫 집계 스크립트는 이전 stats 모듈과의 이름 충돌을 피해 report.py로 저장했다. 방향 생성기의 치환 위치가 한 곳인지 확인하는 단언이 처음에 걸려 enum 끝까지 지정한 뒤 컴파일했다. 이 두 조치는 데이터 생성 규칙에 영향을 주지 않는다.

## 이전 결과와 회귀 대조

~~~bash
(cd ../irregular && sh clock.sh "$b" dev)
python3 ../cochange/run.py "$b" q3couple 85001 4 203 "$(head -1 "$b/coupled/dev.csv")" "$b/coupled/old.csv"
python3 audit.py "$b"
~~~

이전 개발 파일의 SHA-256은 [기록](../irregular/out/time-checks.txt)과 같다. 교집합 4시드 × 2거리 × 4조합 × 6환경에서 실제 ADAPT의 12개 열을 비교했다. 2,304개 중 불일치 0이다. [새 실행기](couple.cpp)는 각 방문을 초기화하는 조건에서만 G 이전 3개 고정 전하 궤적을 재사용한다. 실제 p, 마스크와 G는 매번 다시 계산한다. 다른 전하 경계에 이 최적화를 확장하지 않는다. [방향](direction.py)과 [시점](timing.py)은 첫 실행기를 읽고 등록한 비교 부분만 임시 C++ 파일에 추가한다. 기록용 통계와 대조용 비트는 학습기로 돌아가지 않는다. 예외는 이름에 명시된 오프라인 순열 대조다.

## 표 사전

- [means](out/means.csv), [dir-means](out/dir-means.csv), [tm-means](out/tm-means.csv)에서 N은 전부 완주한 시드 수, lo·hi는 Wilson 95% 비율 구간, threshold는 절대선이다. pre·sep·graph·switch·near·far·select는 수정 전, ok·after·own·peer·spill·keep은 6회 뒤, final은 24회 뒤다. 원자료 pre·sep·graph·switch·far는 12개, near·peer·spill·keep은 24개, ok·after·final·own은 36개가 분모다. 요약의 같은 열은 비율이다. sepN·graphN·okN·finalN은 해당 항목이 전부 맞은 시드 수다. given=1은 평가자가 p를 알려준 조건이다.
- [첫 비교](out/effects.csv), [방향](out/dir-effects.csv), [시간](out/tm-effects.csv)은 각각 pulse, dir, model 열이 앞인 대응 차이다. result는 ok 비율이다. joint와 select는 완주와 직접−간접 열림이다. 10,000회 시드 단위 백분위 구간으로, 이항 관찰의 불확실성은 별도 Wilson 구간으로 본다. 개별 구간이며 전체 탐색에 대한 동시 보장은 없다. [주 시드별 값](out/primary.csv)도 남겼다.
- [독립 음성 대조](out/null.csv)와 noise=1은 독립 공정 증분이다. 기기 잡음 실험과 구분한다. anyOpen은 12가지 배정·극성 중 하나 이상의 물리 쌍이 열린 경우의 평균 비율이다. allSix는 미사용 쌍 포함 6개 물리 쌍 중 열린 비율이다. [부호](out/dir-bias.csv)의 n과 g 뒤 두 자리는 현재 e, 과거 f이다. raw와 filtered는 같은 상태에서 센 긴 구간의 합이다.
- passRate는 실제 검출 비율(순열에서는 주입 비율), meanAbs는 자기 양의 접점 한 곳의 평균 절대 가중치 변화다. 전류 실측값은 없다. addPerVisit은 방문당 0이 아닌 관계 증분 수다. 누설과 G 전체 쓰기는 포함하지 않으며 기존 ADAPT는 별도 증분 계측을 생략했다. triesPerVisit은 문턱 전 적격 비교 수다. 표지는 공통 꼬리·수정 중에도 동작하지만 이 비용·부호 통계는 앞 1,539회만 집계한다.

