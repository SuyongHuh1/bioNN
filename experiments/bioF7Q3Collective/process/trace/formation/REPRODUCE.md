# 재현 · 두 집단의 전위와 쓰기 범위

2027-01-02 · [결과](README.md) · 출발 24b72f5 · [기존 빌드 환경](../ensemble/REPRODUCE.md)

|시험|사전등록|코드|판정|
|---|---|---|---|
|같은 F에서 접점 전환|[94e27ee](plan.md)|[a511b2e](form.cpp) · [회로](circuit.hpp) · [집계](stats_form.py)|[cdf1905](first.md) · [해시](out/checks.txt)|
|경로 조합·회복·이식|[04c07dd](audit-plan.md)|[09259d6](audit.cpp) · [집계](stats_audit.py)|[5ab2ef7](second.md) · [해시](out/audit-checks.txt)|

Linux x86-64, g++ 14.2.0 C++17 -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, Matplotlib 3.10.8이다. 저장소 루트에서 본 문서가 들어 있는 커밋으로 실행한다.

```bash
set -eu
cd experiments/bioF7Q3Collective/process/trace/formation
b=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 ../selective/build.py "$b"
sh run.sh "$b" > "$b/form.log"
sh audit.sh "$b" > "$b/audit.log"
cmp out/checks.txt "$b/form.log"
cmp out/audit-checks.txt "$b/audit.log"
for file in out/*.csv; do
    cmp "$file" "$b/form-out/$(basename "$file")"
done
python3 plot.py "$b/form-out"
cmp out/formation.svg "$b/form-out/formation.svg"
```

- [빌드](build.sh)는 [이전 L과 ADAPT](../cochange/rate.cpp), [자기·이웃 마스크](../ensemble/width.cpp), [경로 입력](../ensemble/paths.hpp), [과거 생성기](../overlap/design.hpp)를 사용한다. 기존 세 경로의 F 추가 훈련을 관찰하는 함수에 현재 입력과 전하만 전달한다. 2차는 같은 추가 훈련을 세 경로의 조합별로 구성한다. 실제 L 및 ADAPT의 수식은 바꾸지 않았다. 임시 빌드용 헤더만 생성한다.
- 각 스크립트의 마지막 인자에 dev를 붙이면 개발만 실행한다. 최초 실행은 개발 후 같은 바이너리로 본 시험과 집계를 실행했다. 다른 디렉터리에서 [run.sh](run.sh)와 [audit.sh](audit.sh)를 사용해 다시 빌드했다. 두 실행의 원시 CSV 네 개, 모든 요약 CSV와 로그, 재생성한 그림이 바이트 단위로 일치했다. 부동소수점, 컴파일러, 표준 라이브러리와 폰트가 다르면 달라질 수 있다.
- 원자료는 임시 디렉터리의 form-out 아래에 생성된다. 1차 dev.csv 82001–82004, test.csv 82101–82356, 시드마다 54행이고 본 시험은 13,824행이다. 2차 audit-dev.csv 83001–83004, audit-test.csv 83101–83356, 시드마다 10행이고 본 시험은 2,560행이다. [기존 실행기](../cochange/run.py)는 4시드씩 최대 8개 프로세스를 사용한다. 표준입력은 [50 설정](../forget/cuts.txt)이다. 95% Wilson 구간과 시드 대응 10,000회 부트스트랩 백분위 구간(20270128, 20270129)을 사용했다. 구간은 개별 비교용이다.

## 열과 분모

- d는 공통 명령 0 또는 1개이다. 동일 시드에서 두 길이와 여러 k, 역할, 상보 이력을 측정한다. 이들을 독립 시드로 합치지 않는다. [1차](out/means.csv)와 [2차](out/audit-means.csv)는 256개 시드 가운데 경로 전체를 만족한 수를 담는다. joint 또는 N은 경로 구분, 관계 복원, 전환과 연산의 논리곱이다. [1차 시드별](out/paired.csv)과 [2차 시드별](out/audit-paired.csv)의 1은 이 동시 성공이다. 2차 passed는 예측된 실패도 맞히면 1이다.
- 1차 원자료 pre, sep, top은 수정 전 G, 세 가지 구분, 세 가지 사이의 열린 직접 관계에 대한 성공 조합 수다. ok는 공통 검사 ctrl과 pre 및 모든 방향의 목표·후속 명령을 통과한 조합 수다. own은 수정 원천, stay는 수정 뒤 세 가지가 구분된 수로 이들 분모는 36이다. peer, spill, keep은 사슬 끝점이 원천인 24조합에서 직접 이웃의 새 답, 간접 상대의 새 답, 간접 상대의 옛 답 횟수다. [첫 집계](out/means.csv)에서 Rate가 붙은 열과 peer, spill, keep은 조합 비율이다.
- switch와 verify는 첫 입력 교체 및 실제 첫 쓰기 검산으로 각각 끝점 A의 방향 12개다. 모든 36회 첫 쓰기에서 실제 델타를 단언문으로 검사한다. donor, recipient는 양방향 결합 이식 후 6회 판정 12개다. k마다 되풀이된 이 열은 같은 관찰이다. [1차 live](out/live.csv)의 cases와 hits는 수정 전 세 가지가 분리된 조합과 24회 안 최초 합침 시점 적중 수다. AB,BA,AA는 해당 원천의 12조합 중 합침 횟수이며 k16,k17은 AB와 AA에서 첫 합침 횟수다. fast, slow는 각 집단에서 AB와 AA의 전위 차이 절댓값이다.
- 2차 원자료 pre, sep, graph, switch, hyp는 12개 이력에 대한 수이고 hyp는 등록된 분리 또는 충돌이 맞은 수다. ok는 36조합의 6회 연산 성공 횟수다. [회복 자료](out/audit-rescue.csv)는 noBB 전용이다. collision은 24회에서 예측한 쌍이 실제로 합쳐지거나 BA 반복에서 분리가 유지된 수다. k24, reset, balanced, repeat는 36조합에서 연산 성공 횟수다. stable, before, donor, perfect, fitted는 이식 12개 중 고정 게이트, 쓰기 전 모두 옛 답, 제공 측 완주, 이상적 원핫에서의 제공 측 승자 일치, 실제 전위 수식의 승자 일치다. err는 4출력 최대 절대 오차다. 해당 추가 시험을 실행하지 않은 조합의 0은 미측정이다.
- K, 그래프 정답, 수식 예측, 이식, 수정 직전 값으로 되돌리기와 그림의 상대 좌표는 평가용이다. 재노출은 실제로 발생한 입력 전위를 다시 공급해 두 평균만 갱신한다. 이 과정에서 G 출력이나 과거 정답으로 학습하지 않는다. 활성 경로를 외부에서 다시 주는 비용과 물리적 소자 비용은 절감 수치로 산정하지 않았다.
