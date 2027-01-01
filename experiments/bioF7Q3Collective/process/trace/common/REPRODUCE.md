# 실행과 검산

저장소 루트에서 아래 명령을 실행한다. 실험일 2027-01-02, Linux x86-64 GNU g++ 14.2.0 C++17 -O3 -DDIM=48, GNU sed·bash, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3. 새 폴더에 쓰며 매번 임시 작업 공간에서 생성기와 C++를 빌드한다. 최대 8개 프로세스다. 다른 C++ 난수·라이브러리와 부동소수점 구현에서는 바이트가 달라질 수 있다.

```bash
cd experiments/bioF7Q3Collective/process/trace/common
bash run.sh dev rebuilt
bash run.sh test rebuilt
bash choice.sh test rebuilt
bash audit.sh rebuilt
for f in dev test choice audit; do
  cmp "out/$f.sha256" "rebuilt/$f.sha256"
  (cd rebuilt && sha256sum -c "$f.sha256")
done
bash run.sh check verify
bash choice.sh check verify
head -2593 rebuilt/test.csv | cmp - verify/check.csv
head -97 rebuilt/choice.csv | cmp - verify/checkchoice.csv
```

## 동결 시점과 자료

- [주 사전등록](plan.md) 4c1c947 → [실행](run.sh)·[회로](common.cpp)·[집계](stats.py) 5db4909 → [128시드 판정](out/test-checks.txt) c835998. [시드별 주요 값](out/test-seed.csv) · [전체 평균과 구간](out/test-results.csv) · [원시 파일과 결과 해시](out/test.sha256).
- [선택 추가 등록](choice-plan.md) c835998 → [실행](choice.sh)·[회로](choice.cpp)·[집계](choice.py) a777b37 → [64시드 판정](out/choice-checks.txt) c1d20b9. [시드별 주요 값](out/choice-seed.csv) · [전체](out/choice-results.csv) · [해시](out/choice.sha256).
- [기전 분석 계획](audit-plan.md) c1d20b9 · [실행](audit.sh) · [코드](audit.cpp) · [시드별 모든 행](out/audit.csv) · [해시](out/audit.sha256). 추가 확인 시드가 없는 사후 재실행이다.
- 포함한 기존 26개 파일(이 계열의 common.cpp와 choice.cpp 포함)의 로컬 git blob 해시를 a777b37의 원격 값과 비교했다. [빌드 산출물 헤더](out/test-headers.txt)는 이전 trajectory/out/stream-headers.txt와 같다. 원본은 그대로 두고 trajectory/trial.cpp의 main 앞, reuse.cpp의 testComposition 앞, stream.cpp의 phase 앞 부분을 합쳐 컴파일한다. 각 통계 파일은 원시 CSV에서 재생성 가능하다. 개발 10,368행, 본 331,776행, 추가 6,144행이다. 68501과 68701을 별도 빌드로 실행해 첫 2,592행과 96행, 헤더를 포함해 바이트 일치를 확인했다.

## 주 시험 열

동일 시드마다 과제, 초기화와 학습 노출 순서가 같다. 정책에 따라 소비하는 잡음 표본과 실제 갱신은 달라질 수 있다. 학습 행 단위의 원시 로그는 저장하지 않는다. 시험 CSV는 관측 횟수별 결과다. 공통 입력 열과 도달한 상태의 중복이 있으므로 64개 시퀀스는 독립 표본이 아니다.

- arm은 [설계표](README.md) 참조. C라는 글자는 실험 내 세 번째 경험, 직접 접점, 표식 제거 정책에 각각 쓰인다. CSV id=2가 세 번째 경험이며 arm=C는 표식 제거 대조다. phase 0은 A,B 직후, 1은 C 추가, 2는 A만 p, 3은 C에 p. phase 0의 C는 읽기만 하는 사전 검사다. r은 해당 구간에서 전이별 제시 수. world ±1 중 phase 0~2는 동일 출력을 서로 다른 마지막 답과 비교한다. phase 3부터 실제 학습이 다르다.
- delay 0,2,8,32에서 64개 경로의 pre는 공통 구간 누적 정답 수, fork는 b까지, pair는 **세 경험 모두** b까지 일치(phase 0은 A,B만), through는 b 뒤 공통 연산까지, chain은 p 포함 전부, end는 마지막만 맞힌 수다. pair는 경험별 행에 반복된다. 한 조합의 중간 입력은 회로의 직전 답이다. 연산자만 외부에서 준다. 단일 연산은 전하 0에서 uv 8개, hidden은 그중 A,B 각 4개와 C 7개, branch와 post는 b와 p 각 4개 정답 수다. pcode는 4개 실제 예측을 2비트씩 이어 붙인 검산용이다.
- slot과 active는 선택 위치와 활성 수다. miss는 포화 횟수다. records는 누적 연산 학습 요청 수(see 또는 teach), keywrites는 키 묶음 학습 횟수, changes는 실제로 값이 바뀐 키 성분 수다. 키 수치 변화는 전체 소자 쓰기 펄스 수와 다르다. heads는 노화 전 R,b 비영 수다. support는 상태 4×연산 4 범위에서 읽을 근거가 있는 위치 수, direct와 gone은 직접 활성, 이관 표식 수다. foreign은 A만 p를 볼 때 A 이외에 간 학습 요청과 요청 없이 바뀐 다른 슬롯 수다. H는 정확 표라 키 생성과 연산 갱신을 구분한다.
- items, ok, borrow, skipped, teach는 **해당 구간** 누적 관측 수, 도착 전 정답, 외부 사용, 연산 학습 생략, 읽기 학습 횟수다. initial은 첫 한 건, first와 latest는 첫·최근 한 바퀴의 정답 수다. other는 개별 16건 탐침의 외부 사용, external은 전체 시퀀스의 외부 사용이다. L,J는 평가 개입이며 학습 열은 S와 같다. S,D 및 표식 제거는 아직 열린 적 없는 먼 단서에서 적합한 외부 근거도 없으면 침묵을 오답으로 센다. T,P는 가까운 기존 위치에서 예측하고 H는 최근접 관측 또는 0을 쓴다. 시험 인출은 모두 활성 위치에서 시작한다.
- 각 구간 앞 여섯 회는 see, 기록한 블록에서 rest 한 번(내부 다섯 번), 이후 80회는 한 회차 두 번씩 teach한다. 매 열 번째 회차에는 그 회차에서 기록한 블록에 prune(0,0)을 적용한다. 기존 구현은 직접 접점의 경우 물리 연산 0에서만 가지치기한다. 연산 배치는 시드별로 섞었다. 결과를 본 뒤 물리 번호를 선택하지 않는다.

## 추가 시험과 판정법

- ranked 0은 물리 우선, 1은 과거 응답 비교. side 0,1은 C의 두 입력이 따른 A,B이며 두 조건을 시드 안에서 함께 평균한다. rounds는 C의 p 각 입력 노출 수. old는 A,B 8개, seen과 new는 C의 관측·미관측 각 2개, reverse는 같은 미관측 예측을 정반대 관계로 채점한다. retained는 C에 직접 또는 이관 표식으로 남은 관측 위치 수(0~2)다. branch는 세 경험 동시 64건, chain과 last는 정확한 경로상 C의 미관측 입력을 만나는 32건의 전체·끝값이다. flip과 fliplast는 반대 정답이다. 시작점 네 개를 모두 넣어 이 32건이 균형을 이루게 했다.
- probes, calls, ties는 단일 p 탐침 12건의 추가 출력 계산·복수 후보 비교·동률 수다. seq가 붙으면 전체 192개 경로에 해당한다. perstep은 그 추가 계산 수를 192×(delay+3)으로 나눈 값이다. aligned는 C의 정답 원천이 A,B 중 낮은 물리 순서인 경우다. 선택 추가 판정에서 S0 기본 판정은 미관측 p만 쓰며, checks에 함께 나오는 네 지표 묶음은 보조다.
- 시드별 평균의 대응 재표집 구간은 각 지표별 95%이며 다중 비교 보정은 없다. 판정은 사전등록한 기준별 하한 또는 상한이다. 주 시험 checks의 Wilson은 차이 지표를 제외한 비율이 모두 90% 이상인 시드 비중에 대한 보조 구간이다. 같은 128시드의 사후 진단을 별도 성공 표본에 합산하지 않는다.
