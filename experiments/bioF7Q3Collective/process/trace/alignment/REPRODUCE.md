# 시간 판별과 학습 실험의 재현

기준은 3759045다. 첫 등록 18adb91, 첫 구현 576cf7c 및 a7954e2, 집계 e96b72e, 보완 등록 14853a9, 고정표 구현 3759045다. 이 시점의 fixed.sh는 마지막에 호출하는 집계 파일이 빠져 있었다. 이번에 [fixed_stats.py](fixed_stats.py)를 추가했다. 기존 발생기와 학습식을 유지했다. 독립 음성에서는 sep를 채점하지 않으므로 서로 다른 방식의 경로 구분 일치 검사는 noise 층 안에서 한다. 첫 검산에서 음성 0과 일반 구분 수를 비교하던 검사만 고쳤다.

Linux x86-64, g++ 14.2.0, C++17, -O3, DIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3을 사용했다. 이 폴더에서 bash로 실행한다. 빌드 경로를 공유하는 명령은 순서대로 실행한다.

~~~bash
set -eu
b=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 ../selective/build.py "$b"
python3 exact.py | cmp - out/exact.txt
python3 third.py | cmp - out/third.txt
sh run.sh "$b" > "$b/align.log"
tail -n +5 "$b/align.log" | cmp - out/checks.txt
sh fixed.sh "$b" > "$b/fix.log"
tail -n +5 "$b/fix.log" | cmp - out/fix-checks.txt
for f in out/*.csv; do cmp "$f" "$b/alignment/$(basename "$f")"; done
(cd ../coupled && sh run.sh "$b" > "$b/prior.log")
tail -n +3 "$b/prior.log" | cmp - ../coupled/out/checks.txt
python3 ../cochange/run.py "$b" q3align 88001 4 200 "$(head -1 "$b/alignment/dev.csv")" "$b/alignment/old.csv"
python3 audit.py "$b"
~~~

기존 coupled 첫 시험의 6개 CSV와 첫 alignment의 12개 CSV는 원시 파일과 요약을 포함해 각각 기록된 SHA-256과 일치했다. 과거 tag와 공통인 개발 112행 × 17열이 같다. 두 열거의 표준 출력도 기존 파일과 같았다. 보완 원시 파일은 빌드 폴더의 alignment/ 아래에 생성되는 disc-dev, disc-test, fix-dev, fix-test CSV 네 개다. 원시 파일은 저장소에 넣지 않았고 [해시](out/fix-checks.txt)와 집계를 남겼다. 실행 후 아래 명령으로 집계만 재검증할 수 있다.

~~~bash
OPENBLAS_NUM_THREADS=1 python3 fixed_stats.py "$b/alignment" | cmp - out/fix-checks.txt
~~~

## 표의 단위

- 첫 시험은 개발 92001–92004, 본 92101–92356, 보완은 개발 93001–93004, 본 93101–93356이다. 한 시드당 첫 시험의 시간·학습은 44·200행, 보완은 8·72행이다. 세부 조건과 기준은 [첫 등록](plan.md), [보완 등록](evidence-plan.md)을 따른다. 구간은 각각 20270206·20270207로 10,000회 시드 재표집했다.
- disc의 pos,neg는 후보 수다. phase, time, blind, post 뒤 A는 시드 내 AUROC, B는 시드 내 평균 제곱 확률 오차다. 단일 클래스면 A는 −1로 저장하고 평균에서만 제외한다. [fix-time](out/fix-time.csv)의 eligible은 유효 시드 수, extra는 blind−time이다. h1은 제3가지 변화, k는 유효 세 경로 중 H>0인 후보, n1,n0는 그중 변화 여부별 수, t1,t0는 실제 일치 수다.
- fix의 pre,sep,graph,switch,far는 12개 이력, near,peer,spill,keep은 24개 직접 관계 또는 끝점 수정, ok,after,final,own은 36개 수정 중 성공 수다. final은 24회 수정 뒤다. links는 12×6개 물리 쌍 중 열림 수, writes는 첫 1,539방문 × 12개 이력에서 0이 아닌 관계 가산 횟수다. noise=1에서 연산 항목은 채점하지 않는다.
- [fix-means](out/fix-means.csv)는 시드별 비율의 평균, N은 엄격 완주 수, L·H는 Wilson 95% 구간이다. [fix-effects](out/fix-effects.csv)는 model−control, L·H 접미사는 개별 시드 대응 95% 구간이다. 일치 사후확률과 관계 증분을 구분한다. 보완의 표는 독립 증분 네 분포에서 사전에 계산했고 학습 결과로 조정하지 않았다.
