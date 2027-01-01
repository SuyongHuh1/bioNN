# 재현 안내

Linux x86-64, GNU g++ 14.2.0 -O3 -std=c++17 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, bash, GNU sed와 sha256sum. 저장소 루트에서 실행한다. 별도 장치, 외부 자료, 추가 가중치가 필요하지 않다.

```bash
cd experiments/bioF7Q3Collective/process/trace/scope
mkdir -p rebuilt
bash run.sh dev rebuilt
bash run.sh test rebuilt
bash swap.sh rebuilt
for a in dev test swap; do
  cmp "out/$a.sha256" "rebuilt/$a.sha256"
  (cd rebuilt && sha256sum -c "$a.sha256")
done
cmp out/headers.txt rebuilt/headers.txt
cmp out/headers.txt rebuilt/swap-headers.txt
```

원시 결과까지 기본 위치에서 다시 만들려면 위 명령의 rebuilt 인자를 생략한다. 이때 해당 시드들의 out 집계도 다시 생성된다. 원래 out을 두고 사후 검산하려면 아래를 사용한다.

```bash
cp rebuilt/test.csv out/test.csv
python3 audit.py > rebuilt/audit.txt
cmp out/audit.txt rebuilt/audit.txt
```

- [run.sh](run.sh)는 임시 디렉터리에 기존 생성기와 원본을 복사한 뒤 net.hpp, capacity/scaled.hpp, context/base.inc를 만든다. 기준 회로와 [SHA-256](out/headers.txt)이 같다. 개발 시드 65001–65008, 확인 66001–66512. [scope.cpp](scope.cpp)가 행별 결과를 만들고 [stats.py](stats.py)가 사전등록 지표를 계산한다. 176행/시드. [개발](out/dev-report.txt)과 [확인](out/test-report.txt)을 분리했다. 초기 임시 빌드의 split/test.cpp 복사 누락은 개발 중 수정했다.
- [swap.sh](swap.sh)는 같은 실험 생성기의 B,C 과거 자극만 교환하도록 임시 사본을 만들고 [swap.cpp](swap.cpp)를 붙인다. 추가 시드 67001–67256. [swap.py](swap.py)가 대응 집계를 한다. [audit.py](audit.py)는 A 직전 B,C 출력 계기만 추가한 복제에서 swap.csv 해시가 같은지 보고 개별 시행의 교집합을 센다. 사후 기술 분석이다.
- 원시 dev.csv, test.csv(90,112행), swap.csv(2,048행)는 명령으로 생성한다. GitHub에는 [확인 시드별 주요 값](out/test-seed.csv), [확인 전체 집계](out/test-summary.csv), [교환 시드별 값](out/swap-seed.csv), [교환 집계](out/swap-summary.csv), [사후 검산](out/audit.txt)과 각 실행 원시 파일·집계 해시를 둔다. 요약은 반올림되어 있다. 표준 라이브러리의 난수분포·셔플 구현과 부동소수점 연산에 따라 다른 환경의 행 해시는 달라질 수 있다.

## 열 해석

dev.csv와 test.csv는 헤더가 없다. [stats.py](stats.py)의 names 순서다. 공통 앞 14열은 시드, w, t, 경로, 노출 수 또는 중간 간격, B−C 변화, H−I 변화, 동시 성공, B 변화, C 변화, A의 옛 출력과 새 출력, 두 프로브 출력이다. 경로 R은 BT와 CT 뒤의 A, W는 B와 C 주소 자체를 묻는다. 두 경로의 점수 단위와 성공 조건은 다르다.

- R, R0(과거 집단 생략), Rz(쓰기 전 z 지움), both(W 뒤), omit(A의 W 노출 생략 뒤)의 나머지는 단서 없는 B−C 변화, 학습한 과정의 마진 변화, 분모, 관계 내적, 검산 최대오차, 기저 B,C 출력이다. x=0은 무쓰기다. 집계에서 R0.success는 장기 학습 생략 후 6회, R0.joint는 기본 R의 0회 노출이다.
- W, W0(과거 집단 생략), Wz(A 직전 h 지움), late(A를 32틱 뒤에 제공)의 나머지는 B,C 직전 출력, 펄스 수, 고확신 불일치, 수식 오차, H,I 동시 성공, 72개 옛 답 중 정답 수와 A 생략 대조의 정답 수, A 생략 때 B,C 출력, 휴식 수, 마지막 지연이다. 뒤의 5는 5회 휴식 결과다. 펄스·불일치·검산은 사건 시점 값이다.
- swap.csv는 헤더가 있다. flip은 B와 C의 선행 학습 결과 교환 여부다. r, wgt는 두 경로의 점수 변화 차, rhi, whi는 H,I 버전이다. ok는 원래 방향의 R6 진단이다. b,c는 W 후 출력이다. direct, shared, full은 A의 직접 기억 활성, 공유 단독, 둘을 합친 응답이다. normal과 hide는 휴식 뒤 R 추가 효과의 B−C 차이와 직접 기억 일시 제거 대조다. pre, now, rest는 B의 사건 전·직후·휴식 후 마진이다. *comp는 2를 제외한 최강 경쟁 출력, *dir는 직접 접점 활성, b5는 휴식 후 B다.
- 비율은 CSV에 0~1로 들어간다. J는 점수 차이의 상호작용 대비다. 시드마다 네 칸을 먼저 짝지어 평균하고 시드 512개 또는 256개를 10,000회 복원추출한다. 본 검증의 97.5%는 두 점수 가설용이고, 95%는 개별 진단용이다. 교환 검증은 97.5%다. 한 과제 계열의 무작위 초기화·배치·자극에 대한 불확실성이다.
