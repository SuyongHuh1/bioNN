# 재현과 계측 정의

2027-01-02 · [생물학적 검토](biology.md) · [등록 c9001fd](plan.md) · [실행기 27ca2f9](window.cpp) · [집계](analyze.py) · [추가 검산](exact.py)

Linux x86-64, g++ 14.2.0, C++17 -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3. 이 디렉터리에서 실행한다. 다운로드한 소스 전체가 필요하다.

~~~bash
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
b=$(mktemp -d)
ref=$(mktemp -d)
(cd ../compact && sh run.sh "$ref" dev)
sh run.sh "$b" dev
python3 ../../cochange/run.py "$ref" q3compact 99001 4 1848 "$(head -1 "$ref/compact/dev.csv")" "$b/window/reference.csv"
python3 audit.py "$b/window"
sh run.sh "$b" test > "$b/run.log"
cmp "$b/run.log" out/checks.txt
python3 audit.py "$b/window" full > "$b/audit.log"
cmp "$b/audit.log" out/audit.txt
python3 exact.py | cmp - out/exact.txt
for f in out/*.csv; do cmp "$f" "$b/summary/$(basename "$f")"; done
~~~

[빌드](run.sh)는 기존 [이력과 방문](../../alignment/stream.hpp)에 F 학습 직전 빠른 전위와 F 종료 후 독립 검사만 계측한다. 기존 평균은 원래 코드에서 얻는다. span·leak은 같은 F 표본을 첫 관측부터 순차 처리한다. 실행기 내 배열은 이력을 공유하는 시험 장치다. 실제 센서에서는 상태 두 개만 갱신한다. 센서가 미래 표본을 보거나 G가 F의 실제 경로 번호를 받지 않는다. G는 전위, 기저와 관측값만 입력받는다. 출력 점수나 참 사슬은 다음 전하를 결정하지 않는다. 네 가지 쓰기 방식은 공통 물리 입력과 관계 상태를 재사용한다.

개발 4시드 32,256행과 직전 실행기 개발 대조 7,392행, 본 256시드 2,064,384행이다. 시드×거리×경로 조합×환경×센서×관계식×쓰기×시점이 한 행이다. 네 상황별 원시 파형 전체는 저장하지 않았다. 결과 확인 후 독립적인 산술 검산과 해석을 추가했다. 시드별 원시 CSV는 비공개다.

- [이전 열 정의와 과제](../compact/REPRODUCE.md)를 유지했다. A·B는 E–S–P, C·D는 S–E–P다. S는 새 기호, E는 A·C에서 새 기호, P는 A에서만 새 기호다. 이 역할은 실험 장치가 부여한다. 매 시드 6역할과 두 극성의 12묶음이다. ok는 각 묶음의 두 과거, 네 상황의 세 답과 후속 명령열 8개가 모두 맞는 비율이다. N은 12묶음을 모두 통과한 시드 수다. P를 숨긴 시점과 다시 관측할 수 있는 all64를 구별한다.
- [전체 평균](out/means.csv)은 8,064행, [대표 조건](out/primary.csv)은 336행, [대응 차이](out/effects.csv)는 378행이다. controlRoute, controlRule, control로 지정한 비교군을 앞의 후보에서 뺀 값이다. L·H는 256시드를 대응시켜 10,000번 재표집한 개별 95% 구간이다. 12개 역할과 극성을 독립 시드로 간주하지 않는다. 모든 구간은 개별 비교용이다.
- sepF는 F 직후 별도 복제에서 첫 G 방문과 같은 공백으로 세 경로를 검사한 분리율이다. emptyF는 이 시점 범위 폭이 0인 비율로 mean은 미적용 0이다. sep0은 과거 G가 끝난 시점의 분리, sep는 해당 검사에서 네 상황 모두 분리다. drift는 같은 물리 경로를 다시 볼 때 직전과 가지가 달라진 수를 과거 1,635회 전체로 나눈 값이다. 첫 방문은 분자에서 제외한다.
- eligible은 기존 시간 후보, kept는 적용 후 남긴 후보, inner는 남긴 것 중 이웃 표지 f가 1인 수, longer는 남긴 것 중 M≥3, adds는 0이 아닌 실제 관계 증분이다. 모두 과거 방문당 값이다. tag의 inner는 포함 조건을 요구하지 않는다. absent는 과거 종료 시 세 가지가 구별되고 해당 가지 쌍의 비영 증분이 한 번도 없었던 비율이다. 각 이력에서 최종 가지의 세 쌍을 분모에 넣는다. 충돌 이력의 분자는 0이다. 분리된 이력 안의 비율은 집계 absent를 sep0으로 나눠 구한다. 분리 이전의 가지 변경이 있을 수 있다. 지지할 증거가 있었는지는 이 지표만으로 알 수 없다.
- a는 새 답이 필요한 A의 적중률, keep은 B·C·D에서 실제 옛 기호를 낸 비율 (4p−a)/3, bal은 두 비율 평균이다. 다른 기호와 오답은 보존으로 세지 않는다. reads는 예측에 쓰는 보정량 네 개, writes는 갱신을 시도하는 네 출력 합계다. two는 선택한 이웃 중 현재 가지의 직접 이웃 밖에 있는 대상 수, far는 d8에서 선택한 이웃 밖으로 편향만 쓴 대상 수다. 이 수치는 값이 그대로인 경우도 세며 실제 변경량은 changes로 따로 본다. two와 far는 서로 다른 분류다. 관계·센서 접근 및 제어 비용은 포함하지 않는다.

## 독립 빌드와 사후 계측

별도 디렉터리에서 독립 빌드를 두 번 수행했다. 개발·본 원시 CSV와 [분석 로그](out/checks.txt) 및 집계 CSV 3개가 바이트 단위로 일치했다. [대응 검산](out/audit.txt)은 이전 실행기의 q8 672행 23지표와 본실험의 모든 4시드 블록에서 조건 일치 여부를 검사한 결과다.

[사후 계측 계획 7feb7ce](diagnostic-plan.md)에 따라 입력·과거·주 조건을 다시 계산했다. 위 재현 절차 뒤에 다음을 실행한다.

~~~bash
python3 diagnose.py "$b" | cmp - out/diagnosis.txt
~~~

[계측기](diagnose.py)는 기존 C++ 소스에서 센서 상태와 묶음별 사슬·성공의 교차 집계만 꺼낸다. 별도 진단이므로 주 실행기와 사전 기준은 그대로다. F와 과거 G에서 끝점별 안쪽 이동 기회와 실제 이동, 갱신 뒤 두 범위가 다른 방문 수, 갱신 전 판독이 다른 방문 수, 이동 기회가 있으나 실제 이동이 없는 이력 수를 센다. F의 코드는 계측용이다. 주 조건 교차표의 두 주변합을 주 판정 집계와 대조한다. [계측 결과](out/diagnosis.txt)에는 합계만 있다.
