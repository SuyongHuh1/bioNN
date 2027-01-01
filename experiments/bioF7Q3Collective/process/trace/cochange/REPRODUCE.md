# Q3 공동 변화 시험 재현

2027-01-02 · 기본 회로 4a4bbbe에서 출발. [이전 재현법](../selective/REPRODUCE.md).

|단계|사전등록|실행기·채점|결과|
|---|---|---|---|
|동일한 기존 세포와 국소 델타|[5319ce8](plan.md)|[b165cdb](first.cpp)|[a84667f](first.md)|
|가지 결합 · 세 경로 · 빈도 스트레스|[865fab4](branch-plan.md)|[5c9f1f8](branch.cpp)|[1db344c](branch.md)|
|시간상수 분산 · 변화율 추정|[aa33a7c](rate-plan.md)|[3d8dac6](rate.cpp)|[88f4c4e](rate.md)|
|기본 응답 반전 및 G 축약 검산|[88f4c4e](audit-plan.md)|[코드](audit.cpp)|[검산 결과](README.md)|

Linux x86-64, g++ 14.2.0, C++17 -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3. 저장소 루트에서 시작한다. 임시 빌드에 작성하며 이전 실험은 변경하지 않는다.

```bash
set -eu
cd experiments/bioF7Q3Collective/process/trace/cochange
b=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 ../selective/build.py "$b"
sh first.sh "$b" > "$b/checks.txt"
sh branch.sh "$b" > "$b/branch-checks.txt"
sh rate.sh "$b" > "$b/rate-checks.txt"
sh audit.sh "$b" > "$b/audit-checks.txt"
for name in checks.txt branch-checks.txt rate-checks.txt audit-checks.txt; do
  cmp "out/$name" "$b/$name"
done
for f in out/*.csv; do
  cmp "$f" "$b/results/$(basename "$f")"
done
```

## 실행과 입력

- [공통 실행](run.py)은 최대 8개 프로세스로 시드 4개씩 순서대로 합친다. [과거 생성](history.hpp)은 간선 중복도·각 경로의 전이 빈도·두 경로의 현재 기호 분포·동시 변화 수를 검사한다. 모든 벤치마크는 ../forget/cuts.txt의 50 설정을 불러온다. 기본 헤더 SHA-256은 task.hpp c1bb1132…, contacts_model.hpp 6a476646…, knockout.hpp 25e18d9c…다. [준비 코드](prepare.py)는 기본 헤더의 전체 해시를 검사하고 G에서만 R 직전의 특징을 교체하는 한 줄과 빈번한 이력 생성기를 임시 폴더에 만든다. [3차 생성기](rate-build.py)는 이 헤더에서 전하 누설 한 곳을 바꾼다. 2차의 전방·후속 연산과 G 학습 코드를 재사용한다.
- 1차 개발 74001–74004, 본 시험 74101–74356, 시드당 768행. 2차 개발 75001–75004, 본 시험 75101–75356, 시드당 336행. 3차 개발 76001–76004, 본 시험 76101–76356, 시드당 512행. 검산 개발 77001–77004, 본 시험 77101–77356, 시드당 48행. 각 단계 원시 CSV는 위 명령으로 results 디렉터리에 재생성한다. 시드별 주 결과와 집계 파일은 저장소 out에 있다. 빌드·플랫폼에 따라 부동소수점·셔플·CSV 바이트가 달라질 수 있다.
- 원자료 [1차 해시](out/checks.txt) · [2차 해시](out/branch-checks.txt) · [3차 해시](out/rate-checks.txt) · [검산 해시](out/audit-checks.txt). 독립 빌드에서 개발·본 시험과 집계의 해시 일치를 확인했다. 이는 동일한 코드·환경의 재현성이다.

## 채점과 열 이름

- d는 합류 후 공통 명령 수, a는 변경 경로, b는 두 경로일 때 상대, 세 경로일 때 결합 상대다. dep=1 행은 함께 변한 상대, 0은 독립 상대다. 세 경로는 두 행이 같은 시험의 결과다. ctrl은 공통 20개와 해당 F 전부, pre는 변경 전 모든 G, ready는 개입 직후의 사전 검사다. A는 변경 경로의 새 답, B는 상대가 새 답을, old는 옛 답을 내고 후속 연산까지 완주했음을 뜻한다. B와 old는 합이 1보다 작을 수 있다.
- 1차 ma,mb,post는 변경 직전 A,B와 변경 후 B의 새 답−옛 답 점수 차다. q,err는 고정 특징 전달식의 계수와 절대 오차다. Q22에서 두 열의 0은 미적용 표시다. 2차 q0,q6는 수정 전후 게이트를 고정한다고 보았을 때 6회 전달 계수다. open은 마지막 상대 가지 개방, distinct는 F에서 실제로 나온 서로 다른 기호 수다. 3차 high는 변화율 1/2, mix는 두 시간상수, midpoint와 small은 세 경로에서 관측한 중점 거리와 차이 행렬의 작은 특잇값이다. 두 경로에서는 두 기하 열의 0은 미적용이다.
- [1차](first.py) · [2차](branch.py) · [3차](rate.py) 채점. plus와 zero는 각각 공동 변화와 독립 조건이다. diff는 두 조건에서 B가 새 답으로 바뀐 비율 차이다. joint는 모든 방향과 세계 및 제어 연산의 논리곱이고 Gjoint는 기존 연산 검사를 뺀 진단이다. pass는 동시 성공률·Wilson 하한·전이 차이의 공통 조건만 표시한다. 2,3차 추가 대응 대조를 적용한 최종 판정은 각 checks 파일의 support를 따른다. 비율 열은 시드 안에서 먼저 평균한 뒤 시드에 같은 가중치를 준다.
- 시드별 이항 성공은 Wilson 95% 구간, 대응 차이는 10,000회 백분위 부트스트랩이다. 이전 selective/stats.py의 함수를 사용한다. 난수는 평균 차이에 20270121, 단계별 대조에는 20270122, 20270123이다. 표본 내 모두 같은 차이는 부트스트랩 구간 폭이 0이 된다. 시드 밖의 절대 보장이 아니다. 다중 비교 보정 없는 진단을 별도 확정 발견으로 해석하지 않는다.

추가 검산은 [실행 스크립트](audit.sh)와 [채점](audit.py)을 사용한다. inv=1은 과거 기호의 반전, base는 G 기저값이 원래 기호와 같은지, hold는 독립 상대 완주, reset은 G의 R,b만 지운 대조다. calls는 학습 방문 수, error는 전개 G와 별도 축약 G의 최대 전위 차이, mismatch와 testMiss는 각각 학습 중과 사전·사후의 승자 차이다. reset 대조의 방문은 축약 비교 수에 포함하지 않았다. 시드별 검산표의 각 이항 열은 24개 배정과 조건에서의 최솟값이다.
