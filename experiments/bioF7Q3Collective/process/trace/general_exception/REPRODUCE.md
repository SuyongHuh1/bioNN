# 공통 변화와 예외 시험 재현

[등록](plan.md) 44bfbbe · [시뮬레이션](compare.cpp) 및 [분석](analyze.py) 9a22469 · [결과](README.md) · [계산](math.md)

Linux x86-64, g++ 14.2.0 C++17 -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3. 이 디렉터리에서 실행한다. 저장소의 앞선 실험 헤더와 고정값을 읽는다. 출력은 새 임시 경로에만 생성한다. 첫 실행과 두 번째 독립 빌드에서 dev, test, paired, means, effects, primary의 바이트가 모두 같았다. 256개 본 시드를 두 번 실행해도 표본 수는 256이다.

~~~bash
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
b=$(mktemp -d)
python3 ../selective/build.py "$b"
sh run.sh "$b" > "$b/full.log"
tail -n +3 "$b/full.log" | cmp - out/checks.txt
for f in out/*.csv; do cmp "$f" "$b/ge/$(basename "$f")"; done
python3 check_math.py | cmp - out/math.txt
~~~

별도 검산은 같은 셸에서 다음과 같이 한다. 두 실행기의 초기화 경계 3개 × 경로 구성 4개 × 거리 2개 × 개발 시드 4개에서 원래 쓰기의 과거 12개 이력에 대한 pre, sep, graph를 각각 비교한다. 이전 실행기와 같은 역할 배열로 집계한 stderr를 사용한다. 본 시험의 pre와 graph는 두 과거를 **동시에** 요구하므로 이 값과 구별한다.

~~~bash
(cd ../alignment && sh run.sh "$b" dev)
python3 ../cochange/run.py "$b" q3align 95001 4 200 "$(head -1 "$b/alignment/dev.csv")" "$b/ref.csv"
GE_AUDIT=1 sh run.sh "$b" dev > "$b/log-dev" 2> "$b/check-dev"
python3 -u audit.py "$b" | cmp - out/audit.txt
~~~

[복제 대조](audit.py)는 별도 바이너리에서 A·B의 S 중심 과거를 C·D에도 복제한다. 평가 정답은 그대로 두고 S·E 관측을 네 회로에 다시 제시한다. 매 방문에 A=C, B=D 상태 동일성과 검사 시점의 출력 범주 동일성을 단언한다. h12의 6개 방식 × 12묶음 × 256시드에서 동시 정답은 0건이다. 주 회로의 비교에서는 방문마다 두 방식의 평균, 표지, 마지막 관측, 관계 결합이 일치해야 하며 검사 경로는 쓰기를 하지 않는다. 이번 조건에서 관계는 관측 기호와 가지로 학습해 출력값이 직접 관여하지 않는다. [검산 로그](out/audit.txt) · [해시와 주 결과](out/checks.txt)

## 행과 조건

- 개발 시드는 95001–95004, 본 시드는 95101–95356이다. 시드당 4조합 × 2거리 × 9환경 × 2회로에 주 조건 추가 대조 4개를 더한 148개 조합을 11시점에 검사한다. 개발 6,512행, 본 416,768행이다. 같은 시드·조건 안에서 관측 순서·공백·초기화를 대응시킨다. 12묶음과 네 상황은 독립 표본이 아니다.
- noBB = AB·BA·AA, noAA = AB·BA·BB, noBA = AB·AA·BB, noAB = BA·AA·BB. d는 두 경로가 합쳐진 뒤의 추가 거리 조건이다. gridR, iidR, bothR은 매 방문 전 전하 초기화다. 나머지는 이월한다. iid, both, skew, burst, mix는 공백 4/8틱, both08은 0/8틱이다. 과거의 grid는 세 경로를 묶음 안에서 섞고 iid는 균등 독립, both는 iid에 잠재 진행의 반복·건너뜀을 합친다. skew, burst, mix는 각각 불균형·군집·둘의 결합이다. 신규 관측열은 [등록표](plan.md)의 별도 추출이다.
- native와 self만 전 조건에 있다. late, off, givenN, givenS는 주 조건만 검사한다. 처음부터 자기 접점만 쓴다는 것은 이웃이 열릴 수 있는 G 학습의 첫 방문부터 R 쓰기 대상이 활성 가지의 12열이라는 뜻이다. 둘 다 편향, 평균, 관계 결합은 갱신하고 이웃 열을 읽는다. 기저의 공통 초기화·휴식·F 학습에는 차이가 없다. [실행 스크립트](run.sh)가 직전 쓰기 실험의 단일 갱신 변경을 그대로 추출한다.
- h는 P를 가린 시험, n은 P도 발생할 수 있는 자연 재노출 시험이다. 숫자는 첫 S를 포함한 총 방문 수다. Before, After는 h에서 최초 E, n에서 최초 P 직전과 직후다. 시드 안에서 12개 묶음이 방문 순서를 공유한다. 해당 사건이 없으면 그 전후 2행에 n=0을 쓴다. 고정 시점은 항상 12묶음이다.

## CSV 읽기

- 원시 dev.csv·test.csv는 시드별 횟수이며 n은 유효 묶음 수, t는 방문 수 합계다. eSeen, pSeen은 그 시점까지 해당 경로를 본 묶음 수다. eFirst는 **전체 열**에서 E가 P보다 앞서는 수다. h에서는 24회 내 E 도달 수다. 현재 이용 가능한 정보와 혼동하지 않는다. 관측 순서 기록은 평가 전용이다.
- [means.csv](out/means.csv)는 유효 묶음 수로 나눈 뒤 시드별로 평균한다. valid는 유효 시드 수, reach는 256개 중 그 비율이다. pre는 두 과거 모두의 옛 연산 성공, sep0와 graph는 두 과거의 세 가지 분리 및 세 경로 사이 정확한 사슬 형성, sep는 검사 때 네 상황에서 모두 분리된 비율이다. 남는 네 번째 가지의 연결은 graph에 포함하지 않는다.
- a,b,c,d0는 A,B,C,D에서 P가 새 답을 낸 비율이다. other는 옛 답도 새 답도 아닌 비율, pAcc는 단순 정답률이며 두 값은 4n으로 나눈다. changed는 A와 B에서 P의 출력 범주가 달라진 비율이다. 두 제3답은 한 범주로 취급한다. interaction은 a−b−c+d0이다. pair는 네 칸 모두의 P 기호 정답이다. ok는 수정 전·후 세 경로, 후속 8개 명령열과 경로 유효성까지 모두 요구한다. allA–allD는 이를 각 칸에서 따로 센다. seenOK는 수정 후 P의 기호와 그 후속 검사 조건을 뺀 것으로, 이전 세 경로 정답 및 F 유효성은 여전히 필요하다.
- n64에서 stable은 n24와 n64 양쪽의 ok, lost는 n24만, gain은 n64만 성공한 비율이다. 사이의 모든 시점을 보장하지 않는다. writes는 4(1635n+t)로 나눈 방문당 열린 R 쓰기 열 수다. 편향과 평균은 제외한다. 물리적 쓰기 횟수나 에너지 측정값은 아니다.
- N은 12묶음 모두에서 ok인 시드 수, joint는 그 비율, lo·hi는 Wilson 95% 구간이다. passed는 모든 시드가 유효하고 205개 이상 완주하며 하한이 0.70을 넘는지 표시한다. partial은 P 네 칸 동시 정답과 상호작용의 두 하한이 양수인지를 표시한다. 자연 재노출 뒤의 partial은 미관측 전이의 증거가 아니다.
- [primary.csv](out/primary.csv)는 주 조건의 66행과 지표별 구간이다. [effects.csv](out/effects.csv)는 arm에서 control을 뺀 대응 차이다. L·H는 시드 재표집 10,000회 백분위 95% 구간이고 난수 시드는 20270209다. 주 비교 외에는 다중비교 보정을 하지 않은 탐색 구간이다. 상수 0의 부트스트랩 구간이 모집단에서 불가능성을 뜻하지 않는다.
- 원시 파일과 주 조건 h12의 시드별 변환값 paired.csv, 복제 대조 clone.csv는 실행 위치의 ge/에 생성된다. 저장소에는 원시 파일을 넣지 않았다.
