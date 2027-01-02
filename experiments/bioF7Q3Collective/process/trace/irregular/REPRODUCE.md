# 실행과 자료 · irregular

2027-01-02 · 출발 38f6ff0 · [결론](README.md). 본 문서가 있는 커밋을 내려받아 루트에서 실행한다.

|단계|등록|구현|결과|
|---|---|---|---|
|이미 배운 관계의 접근성|[4375c4d](plan.md)|[0f2bbe9](future.cpp) · [통계](future_stats.py)|[a1dd124](first.md) · [해시](out/checks.txt)|
|불규칙 관측과 전하 경계|[df9ce3e](clock-plan.md)|[4a540ba](clock.cpp) · [통계](clock_stats.py)|[3411ca0](timing.md) · [해시](out/time-checks.txt)|
|경로·관계 대조|[3a33565](oracle-plan.md)|[226c748](oracle.cpp) · [통계](oracle_stats.py)|[3411ca0](timing.md) · [해시](out/or-checks.txt)|
|문턱과 관측 정보|[ec91122](bound-plan.md)|[d76ceb6](bound.cpp) · [통계](bound_stats.py)|[bcc77b0](limits.md) · [해시](out/bound-checks.txt)|

Linux x86-64, g++ 14.2.0, C++17 -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, Matplotlib 3.10.8이다.

```bash
set -eu
cd experiments/bioF7Q3Collective/process/trace/irregular
b=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 ../selective/build.py "$b"
sh future.sh "$b" > "$b/f.log"
sh clock.sh "$b" > "$b/t.log"
sh oracle.sh "$b" > "$b/o.log"
sh bound.sh "$b" > "$b/b.log"
cmp out/checks.txt "$b/f.log"
cmp out/time-checks.txt "$b/t.log"
cmp out/or-checks.txt "$b/o.log"
cmp out/bound-checks.txt "$b/b.log"
for file in out/*.csv; do
    cmp "$file" "$b/irr/$(basename "$file")"
done
python3 plot.py "$b/irr"
cmp out/summary.svg "$b/irr/summary.svg"
```

- [공통 빌드](build.sh)는 formation의 헤더 생성, [기존 G의 실제 입력과 평균](../formation/circuit.hpp), [이전 검사](../formation/audit.cpp)를 가져온다. 원래 실행 소스는 수정하지 않았다. [실행기](../cochange/run.py)는 4시드 단위로 최대 8개 프로세스를 사용하고 [설정 50](../forget/cuts.txt)을 쓴다. 셸 스크립트 마지막에 dev를 주면 개발 시드만 실행한다. 같은 임시 빌드 디렉터리에서는 헤더를 생성하는 컴파일을 차례대로 진행한다.
- 개발 시드는 단계별 84001, 85001, 86001, 87001부터 4개씩이다. 본 시드는 84101, 85101, 86101, 87101부터 각 256개다. 단계 4의 문턱과 전위 시험은 같은 시드다. 원자료는 임시 디렉터리의 irr 아래 dev.csv, test.csv 및 time-, or-, bound-, margin- 접두 파일이다. 본 시드당 차례대로 144, 168, 7, 7, 6행이다. 원시 파일을 생성하는 코드와 해시를 보존한다. 시드 안의 시간·방향·극성·길이는 독립 표본이 아니다. 신뢰구간은 시드의 Wilson 95%, 대응 차이는 10,000회 백분위 재표집(20270130, 20270131, 20270201)이다. 다중비교 동시 구간이 아니다.
- 각 단계의 개발 및 본 시험을 두 빌드 디렉터리에서 대조했다. 최초 개발 과정에서 실행 이름 future가 C++ 표준 헤더와 충돌했고 검색 순서 변경 시 기본 누설 헤더가 먼저 선택되어 전하 동일성 검사가 중단됐다. 출력 이름에 q3를 붙이고 기존 헤더 순서를 복원했다. 시간 본 시험과 그 검산은 전하 동일성 검사를 유지한 수정본으로 실행했다. 첫 집계의 표 열 중복도 수정했다. 실행 환경의 셔플·부동소수점과 글꼴 차이에 따라 바이트는 다를 수 있다.

## 기호와 파일

- noBB, noAA, noBA, noAB는 네 경로 중 **제외한 경로**다. d는 합류 뒤 공통 명령 수, k 또는 reps는 같은 원천에 가한 변경 횟수다. G의 과거 513시점은 동일한 생성기를 사용하고, 공통 옛 관측 32시점 뒤 원천을 바꾼다. 세 경로를 한 번씩 방문하지 않는 조건에서 시점마다 관측하는 수는 세 번이지만 일부는 누락·중복된다. G 이력은 1,635방문이다.
- [접근 집계](out/means.csv)에서 eligible은 6회에 성공한 시드(유지) 또는 6회 성공·24회 실패한 시드(회복)다. success는 해당 시드에서 유지 또는 회복한 수다. ever는 한 번이라도 구분과 모든 연산을 통과한 수, last는 마지막 시점, finalWindow는 마지막 128회를 전부 맞힌 수다. firstMedian은 한 번이라도 통과한 시드의 첫 통과 방문 수 중앙값이다. late는 후반 절반의 동시 성공 비율, lateSep는 세 원천별 분리 비율, fraction은 36개 조합 단위 연산 성공 비율이다. 해당 시드가 없는 조건은 조건부 구간을 비운다. [시드 표](out/flags.csv)는 24회 이후로 비트 0은 일시 완주, 1은 마지막 128회 연속 성공, 2는 세 원천 모두에서 동시에 한 번 이상 세 가지가 구분된 경우다. [분포 차이](out/effects.csv).
- [시간 집계](out/time-means.csv)에서 N은 공동 성공 수다. pre, sep, graph, switch, ok는 각각 사전 연산, 구분, 사슬 복원, 정확한 사전 접점 전환, 6회 연산이 모든 조건에서 성공한 시드 수다. after는 6회 뒤 구분, final은 24회 연산, canon은 6회 뒤 기준 전하·명령 간격으로 인출한 연산이다. Rate 열은 조합 단위 비율이다. own은 원천 새 답, peer는 끝점 수정에서 직접 전이, spill은 간접 새 답, keep은 간접 옛 답의 연산까지 성공한 비율이다. direct, other, events는 물리적으로 인접한 서로 다른 경로의 변화 공분산과 사용한 관측 쌍 수다. [시간 시드 표](out/time-flags.csv)의 bits는 [검사 로그](out/time-checks.txt)의 조건 순서대로 최하위부터 공동 성공 여부다. [대응 차이](out/time-effects.csv).
- [대조 집계](out/or-means.csv)와 [시드](out/or-seeds.csv)에서 graph와 op는 경로 제공 시 12개 관계 복원 수 및 36개 연산 완주 수를 각각 모두 만족한 시드, fop는 관계도 제공한 조건의 조합별 완주 수다. 집계 열 fixedOp는 36개를 모두 맞힌 시드 수다. [시간구간](out/or-moments.csv) 범주 1,2는 동일한 직접 구간 길이 1과 2, 3은 서로 다른 직접 구간, 4는 간접 쌍이다. 동일한 직접 구간 3 이상은 사전 범주 밖이다.
- [문턱 집계](out/bound-means.csv)와 [시드](out/bound-seeds.csv)의 base, theta, bias, both는 기존 두 값, 벌점만 변경, 열림 문턱만 변경, 두 값 모두 변경이 가능한 경우다. margin은 기존 θ에서 모든 직접 결합 중 최솟값과 모든 간접 결합 중 최댓값 차이다. [전위](out/margin-means.csv)에서 h는 내부 공백, z와 J는 네 점 구분, q는 양자화 후 서로 다른 점 네 개, n은 균등 중심에서 세 가지, m은 가장 가까운 비교 문턱까지의 거리다. [그림](plot.py)은 집계만 읽는다.
