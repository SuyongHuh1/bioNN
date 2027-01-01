# 재현과 구현 경계

작업일 2027-01-02. Linux x86-64, GNU g++ 14.2.0, C++17, -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, GNU sed 및 bash. 루트에서 다음을 실행한다. 원본과 별도 위치에 쓰면 기록을 보존할 수 있다. 최대 8개 프로세스가 병렬로 실행된다.

```bash
cd experiments/bioF7Q3Collective/process/trace/trajectory
bash run.sh dev rebuilt
bash run.sh test rebuilt
bash reuse.sh rebuilt
bash stream.sh rebuilt
for s in dev test reuse stream; do
  cmp "out/$s.sha256" "rebuilt/$s.sha256"
  (cd rebuilt && sha256sum -c "$s.sha256")
done
for x in headers reuse-headers stream-headers; do cmp "out/$x.txt" "rebuilt/$x.txt"; done
```

[기존 online](../online/)과 동일한 생성기·소스·[q50](../forget/cuts.txt)으로 임시 빌드한다. [기저·읽기·선택 소스 해시](out/headers.txt)는 세 실행이 같다. 주 검증 110,208행, 연산 재사용 16,384행, 생애 검증 49,152행. 원시 CSV는 위 명령으로 생성한다. 업로드한 시드별 CSV에는 주요 지표를, results에는 전체 평균과 구간을, checks에는 사전 판정을 보존한다. 셔플·정규 난수·부동소수점 구현이 달라지면 다른 환경에서 파일 해시가 달라질 수 있다.

|시험|코드|시드별 주요 수치|전체 집계|판정|
|---|---|---|---|---|
|배정과 인출|[trial](trial.cpp) · [통계](stats.py)|[test](out/test-seed.csv)|[표](out/test-results.csv)|[기준](out/test-checks.txt)|
|과정 조합|[reuse](reuse.cpp) · [통계](reuse.py)|[reuse](out/reuse-seed.csv)|[표](out/reuse-results.csv)|[기준](out/reuse-checks.txt)|
|기존·신규 동시 판정|[stream](stream.cpp) · [통계](stream.py)|[stream](out/stream-seed.csv)|[표](out/stream-results.csv)|[기준](out/stream-checks.txt)|

## 실행 검증

세 본 실험의 원시 CSV와 집계 파일이 각각 기록된 SHA-256과 일치했다. 세 실행기를 별도로 다시 빌드하고 첫 확인 시드 68101, 68201, 68301을 다시 실행했다. 각 원시 CSV의 첫 시드에 해당하는 1,722행, 256행, 768행이 헤더와 함께 바이트 단위로 일치했다.

## 해석

- trial의 hard는 두 순환, seq와 mix는 12개 순차와 혼합, open은 유한, novel은 open에서 앞 두 기호만 바꾼 15종이다. pos는 읽기 위치, variant는 앞 두 기호의 16진 인덱스 이동량이다. active는 활성 수, miss는 포화 이후 초과 요청, cmp와 updates는 쓰기 중 누적 거리 항과 키 변경 횟수다. owner는 각 경로의 최다 쓰기 위치이며 동률은 무효다. 다른 경로와 같은 최다 위치여도 correct는 0이다. clean은 각 과정이 처음부터 딱 한 블록, 서로 다른 블록을 쓰고 활성 수가 과정 수와 같으며 초과가 없다는 뜻이다. strong은 clean에 모든 선택·연산 검사를 함께 요구한다. O와 K의 사전 활성 16은 자동 배정 점수의 대상이 아니다. 전체 블록이 정확히 나뉘어야 한다는 기준은 이 충돌 과제용이다. 모든 기억의 중첩을 오류로 정의하는 원칙은 아니다.
- 첫 분기 first, 세 단계 전체 seq3, 끝값 last, 원점 120단계 full, 정답 입력을 시점마다 공급한 사건 수 teacher(3개)를 분리한다. 유한 과정의 mid는 앞선 상태들을 알려 주고 동일 블록을 유지한 채 나머지를 맞힌 출발점 수(2개)다. 유한 과정의 full은 seq3와 같다. hamming은 원래 두 이력을 그대로 담은 디지털 해밍 최근접이 경로를 맞혔는지다. 정확 일치 표는 원 이력 2건 모두 적중, 미학습 30건 모두 미등록이다. request는 T와 L의 노화 후 복제본에서 읽을 때 문턱을 넘었는지다. 실제 추가 학습은 reuse·stream에서 따로 한다.
- A3/A20은 이전 방식에 문턱 0.003/0.020을 적용했다. 유한 과정은 관측한 시작 키만 A에 둔다. 원래 6틱을 채울 수 없는 미래를 덧붙이지 않는다. T는 여섯 과거의 전하를 사용하며 L은 선택부에 한해서 누설 계수를 0으로 지정해 틱별 현재 입력만 남긴다. X는 한 블록, K는 원래의 고정 임의 키(쓰기 첫 키, 읽기 여섯 키), random은 T 학습 후 무작위 읽기, zero는 0 전하 하나로 읽기, O는 경로 번호 제공이다. K와 zero는 같은 여섯 전하의 정렬을 보존하지 않는다.
- reuse와 stream에서 i는 평가용 과정, k는 0일 때 원 단서, 나머지는 앞부분 변화다. 각 단서와 시험 시점에서 블록을 한 번 고른 뒤 네 시작점과 64개 연산열의 조합을 전수 평가한다. 매 시작에서 연산 전하는 초기화한다. 관측한 관계 16개 중 정답 single, 세 단계 전체 whole, 마지막 답 last, 순서에 따라 달라지는 pairs 중 양쪽 끝값 동시 성공 both를 보존한다. 순서 관계는 시드 안에서 가능한 쌍을 합산해 비율을 낸다. 계산 중에는 현재 연산 기호만 외부에서 도착한다. 모형 M의 기존 인출 오차 이식은 g=0에만 적용돼 있어, 두 후속 실행은 같은 분포를 실제로 쓰는 g=1,2,3의 W와 R에도 적용한다. 기존 회로 학습은 소프트웨어, 선택 접점만 시행별 오차다.
- reuse의 table은 원 단서 2개와 실제 학습한 개별 전이 32개를 디지털로 저장한 뒤 해밍 검색과 상태 전이를 수행한다. 변형에 대해서는 표가 고정된다. reuse의 after는 변형을 다시 썼는지다. stream은 기존 두 과정(0), 변형 추가(1), 새 두 과정(2), 네 과정 변형 추가(3)를 학습 상태를 유지한 채 잇는다. count와 correct는 단계 내 관측 수와 관측 전 예측 정답 수다. 첫 빈 회로는 예측 실패로 센다. far는 거리 초과 또는 미등록, skip은 쓰기 보류, badskip은 틀린 예측까지 보류한 횟수다. writes와 updates는 누적으로 기록한다. 변형 단계에서는 정책 간 휴식 기회를 같게 하려고 활성 블록 모두에 5회 휴식한다. 초기·신규 단계는 해당 주기에 기록한 블록만 휴식·정리한다. 각 시점 평가는 복제본에서 하므로 평가 오차가 학습으로 돌아가지 않는다.
- 모든 검증에서 시드당 평균을 내고 조건을 짝지어 10,000회 재표집했다. 0/64, 64/64의 부트스트랩 구간은 퇴화한다. 이를 넓은 모집단이 반드시 0%, 100%라는 근거로 삼지 않는다. 시드 전부 성공 시 Wilson 양측 95% 하한은 94.34%다. 각 64개 시드는 독립 초기화와 과제 재배치이며 임의의 실세계 64종이 아니다.
