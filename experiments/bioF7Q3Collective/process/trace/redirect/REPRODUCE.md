# S를 다시 관측하지 않는 실험의 재현

[결과](README.md) · [실행 전 등록 9af0ff1](plan.md) · [구현 ea41a89](redirect.cpp) · [수식](math.md)

Linux x86-64, g++ 14.2.0 C++17 -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3에서 실행했다. 이 디렉터리에서 시작한다. 생성물은 저장소 밖의 임시 디렉터리에 둔다.

~~~bash
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset ORDER_AUDIT ORDER_DETAIL
b=$(mktemp -d)
python3 ../selective/build.py "$b"
python3 check_math.py | cmp - out/math.txt
sh run.sh "$b" > "$b/run.log"
tail -n +5 "$b/run.log" | cmp - out/checks.txt
(cd ../order_effect && sh run.sh "$b" dev)
python3 ../cochange/run.py "$b" q3order 97001 4 416 "$(head -1 "$b/order/dev.csv")" "$b/redirect/ref.csv"
python3 regression.py "$b/redirect" > "$b/raudit.log"
python3 audit.py "$b/redirect" >> "$b/raudit.log"
cmp "$b/raudit.log" out/audit.txt
for f in out/*.csv; do cmp "$f" "$b/redirect/$(basename "$f")"; done
~~~

[실행기](run.sh)는 앞선 [네 상황 과제](../general_exception/compare.cpp)의 입력, 가지, 관계와 판정을 공유한다. [배치](batch.py)는 4시드씩 최대 8개 프로세스를 사용한다. 개발 97001–97004, 본 97101–97356이다. 단축 실행은 위의 빌드 직후 `sh run.sh "$b" dev`로 한다. [회귀 검사](regression.py)는 직전 실행기에 이번 개발 시드를 넣고 기존 쓰기의 S→E 한 번과 32행 × 14개 지표를 비교한다. 개발 때 같은 가지의 공유 기여 예상값에 전용 4열까지 센 검산식을 8열로 바로잡았다. 학습 규칙에는 변화가 없다. [기전 검산](audit.py)은 표지 조건, 가지 재사용, 그림자 복제 간 동일성, 안정 부분집합의 분모와 전용 열 보존을 검사한다.

[닫힌식 검산](out/math.txt)과 [본 분석](out/checks.txt), [검산과 해시](out/audit.txt)를 제공한다. 같은 환경에서 별도 빌드 디렉터리 두 곳의 아래 11개 CSV가 바이트 단위로 일치했다. 같은 시드에 대한 재현 확인이며 독립적인 표본을 추가한 것은 아니다.

## 자료와 통계

|자료|데이터 행 수|내용|
|---|---:|---|
|[means.csv](out/means.csv)|576|거리 2 × 경로 조합 4 × 과거 환경 3 × 방식 8 × E 횟수 3|
|[primary.csv](out/primary.csv)|24|noBB, d=0, both의 모든 지표와 구간|
|[effects.csv](out/effects.csv)|21|주 조건에서 같은 k의 arm 빼기 control, 시드 대응|
|[stable.csv](out/stable.csv)|576|가지 충돌과 접근 안정성, 안정 묶음에 조건부인 결과|
|[stable-effects.csv](out/stable-effects.csv)|12|주 조건의 안정 묶음에서 대응 차이|
|dev.csv, test.csv|2,304 / 147,456|시드별 12묶음 집계|
|dev-check.csv, test-check.csv|2,304 / 147,456|같은 키에 대한 검산용 건수와 합|
|paired.csv|6,144|본 주 조건의 시드별 분석값|
|ref.csv|1,664|이전 순서 실험의 개발 대조|

마지막 여섯 CSV는 비공개 원시 자료로 별도 제공한다. 전압 전체 시계열은 저장하지 않았다. 원시 자료만으로 재집계하려면 여섯 파일을 같은 폴더에 놓고 해당 폴더 경로를 인자로 [analyze.py](analyze.py), [regression.py](regression.py), [audit.py](audit.py)를 차례로 실행한다. paired.csv와 집계 파일들은 다시 만들어진다.

시드마다 6개 역할 순열과 2개 극성, 총 12묶음을 먼저 평균한다. 한 묶음에 [A–D](plan.md)의 4개 채점 상황과 S가 옛 답인 4개 별도 복제가 있다. L,H는 시드 단위 10,000회 대응 재표집의 2.5%, 97.5% 분위수다. 난수 시드는 20270211이다. N은 12묶음 모두 전체 성공한 시드 수이고 lo,hi는 그 비율의 Wilson 구간이다. passed는 N이 205 이상이며 하한이 0.70을 넘을 때 1이다. partial은 pair와 interaction의 하한이 둘 다 양수라는 보조 표시다. 사전등록한 두 주 판정 외 비교는 다중비교 보정을 하지 않은 탐색 결과다.

## 지표

|열|정의|
|---|---|
|pre, sep0, graph|수정 전 두 과거에서 모두 세 경로 성공, 세 경로 분리, 정확한 사슬 형성. 사슬은 사용한 세 가지 사이에서 검사|
|sep, distinct, stable|네 상황 모두 검사 시 세 경로 분리, 첫 S·첫 E 쓰기와 검사 P 가지 분리, 그 분리에 더해 이후 모든 E가 첫 E와 같은 가지이며 검사 S·E는 첫 가지, 검사 P는 수정 전 가지와 일치|
|ok, pair, seen|네 상황 전체 성공, 네 P 기호 정답, 수정 후 P의 기호와 후속 검사만 제외한 연산 성공|
|a, b, c, d0, acc|A–D별 P 새 답률, P 네 기호의 단순 정확도. 다른 기호를 내도 오답|
|interaction, ms, me, margin, j|a−b−c+d0, S 중심과 E 중심 각각의 P 공통−예외 전위 효과, 두 효과의 차 ms−me, 이 차에서 S가 옛 답인 별도 복제의 같은 차를 뺀 값|
|sa–sd, ea–ed, oldP|각 상황에서 S와 E의 개별 기호 정답률, S가 옛 답인 별도 복제에서 P가 옛 답을 낸 비율|
|reach, pastRate|첫 E에 변화 표지를 포함한 이동 조건이 맞은 비율, 과거 1,635회 중 실제 이동 비율. reach는 이동하지 않는 방식에서도 같은 조건을 검사|
|sharedC, sharedX, up, down|첫 S 직후 대비 S의 첫 가지 공유 8열이 만드는 새−옛 전위 성분 변화량의 공통·예외 평균, 각각 +0.00001 초과·−0.00001 미만 비율. 가지 충돌도 포함|
|privateMax, localErr, peak|E가 S 가지를 자기 가지로 한 번도 쓰지 않았을 때 S 전용 4열의 최대 절대 변화, 첫 E 공유 변화 및 이동 효과 식의 최대 절대 오차, P 두 단자 전위차의 최대 절댓값. 집계의 Max 추가 접미사는 시드 평균 대신 시드 최댓값|
|valid, good, held, cleanM, cleanI, cleanC, cleanX|안정 묶음 수, 해당 묶음의 ok, pair, margin, interaction, sharedC, sharedX. 원시 검산 파일은 합, 공개 표는 valid로 나눈 값. 0건인 72행의 조건부 값은 공란|
|noAlias, eligible, safe|E가 처음 S의 가지로 들어가지 않은 비율, 네 상황 중 첫 E에서 이동 조건을 만족한 개별 건수, 그중 해당 상황의 가지까지 안정인 건수|
|flipP, kept, dropB, dropD|기존 쓰기와 P 기호가 다른 비율, S·E 두 기호 정답률, B와 D 각각에서 P 정답과 S 오답이 겹친 비율|

시드당 reach와 noAlias, 공유 성분은 12묶음 × 두 사슬 기준이다. eligible, safe, flipP, kept는 48상황, dropB와 dropD는 각각 12상황 기준이다. 원시 검산 파일의 비율 항목은 건수다. 안정 조건부 비교는 모든 시드를 재표집한 뒤 합계의 비율로 구한다. n은 안정 묶음 수, seeds는 한 묶음 이상 남는 시드 수다. 이 선별 결과는 주 판정에 사용하지 않는다.

물리 쓰기 비용은 측정하지 않았다. 이전 실행기의 보조 열 카운터는 이동한 쓰기를 세지 않으므로 여기서는 출력이나 판정에 사용하지 않는다. 계수 합과 제곱합 비교는 [수식](math.md)의 적용 범위에서만 해석한다.
