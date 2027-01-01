# Q3 공통 관계와 예외의 연속 시험 재현

2027-01-02. [첫 사전등록](plan.md) 9b1be9a → [코드](select.cpp) b65e1df → [첫 결과](first.md) f176962. [자기 예측 사전등록](return-plan.md) 367c416 → [코드](return.cpp) 46bfb42 → [결과](out/return-intervals.csv) 2ef20b0. [유한 반복의 수식 대조](identity.cpp)는 두 결과를 본 뒤의 사후 검산이다.

Linux x86-64, g++ 14.2.0 -std=c++17 -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3. 저장소 루트에서 실행한다. 기존 세포·훈련 코드를 편집하지 않는다.

```bash
set -eu
cd experiments/bioF7Q3Collective/process/trace/selective
b=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 build.py "$b"
g++ -std=c++17 -O3 -DDIM=48 -I"$b" return.cpp -o "$b/return"
g++ -std=c++17 -O3 -DDIM=48 -I"$b" identity.cpp -o "$b/identity"
for mode in dev test; do
  python3 run.py "$b" "$mode" "$b/out"
  python3 return_run.py "$b" "$mode" "$b/out"
done
python3 stats.py "$b/out" > "$b/out/checks.txt"
python3 return_stats.py "$b/out" > "$b/out/return-checks.txt"
"$b/identity" < ../forget/cuts.txt > "$b/out/identity.csv"
python3 identity.py "$b/out" > "$b/out/identity-checks.txt"
for log in checks.txt return-checks.txt identity-checks.txt; do
  cmp "out/$log" "$b/out/$log"
done
```

실행기는 원본 [빌드](../local/build.py)와 [T 생성 단계](../local/control.py)로 기존 셀과 과제를 다시 만든다. 헤더 해시는 task.hpp c1bb1132…, contacts_model.hpp 6a476646…, knockout.hpp 25e18d9c…다. 기존 산출물을 재사용할 때와 새 임시 폴더에서 생성할 때 두 본 시험과 개발 시험의 원자료·요약 해시가 각각 일치했다. 원자료는 위 명령으로 다시 만든다. 컴파일러와 난수 라이브러리 차이로 바이트가 달라질 수 있다. [첫 원자료 검산](out/checks.txt) · [자기 예측 검산](out/return-checks.txt) · [추가 분석 검산](out/identity-checks.txt).

## 자료와 평가

- 첫 시험은 개발 72001–72004, 확정 72101–72356, 총 확정 9,216행이다. 자기 예측 시험은 개발 73001–73004, 확정 73101–73356, 총 확정 7,168행이다. 군과 지연은 같은 시드의 대응 조건이다. 각 시험 안에서만 시드 단위 10,000회 대응 재표집한다. 백분위 95% 구간, 이진 성공률은 Wilson 양측 하한과 백분위 하한 중 작은 값, 상한은 큰 값이다. 난수 20270112, 20270113. 개별 구간이며 다중비교 보정은 없다. 관측 방향과 경로 조합을 별도 시드로 세지 않는다.
- 시작은 기저 20개, 기존 분기 F, G의 원답과 모든 후속 세 명령 8개 조합을 포함한다. 쓰기 중 U,W,c 및 G 이외의 읽기 연결은 불변이다. 첫 시험은 변하지 않는 명령 전하를 매번 복사하고 재실행 일치를 검사한다. 두 번째는 G가 다음 전하에 들어가므로 학습과 평가 때마다 경로를 다시 계산한다. 교환은 복제한 진단 조건에 한정한다. 정상 회로는 다른 경로의 입력·정답을 함께 보지 않는다.
- 첫 파일의 start, transfer는 시드별 이진 값이다. k1…k16은 실제 전이 단계를 생략하고 초기 공통 응답에서 직접 한 경로만 바꾼 양방향 성공이다. active는 첫 전이 6회 후 관측 1을 내는 G 출력에서 R 변화의 절댓값이 1e−7을 넘는 차원 수의 방향 평균이며 편향은 뺀다. cos, dz는 확장 특징 코사인과 전하 거리, spill은 두 방향 평균 계수다. err, ratioErr는 전이 계수와 비례식의 최대 오차다. margin은 같은 쪽을 바꾼 뒤 상대의 2−1 점수 차를 최초 전이 성공 방향에서만 1/2씩 합친 값이다. ties는 이 비례식 대조에서 점수 차의 절댓값이 1e−5 미만인 사례 수다.
- 두 번째 시험의 transfer는 시드 안의 전이 성공 비율, transferAll은 관측값 교환과 두 방향 모두 통과한 이진 값이다. rank, rank6은 같은 쪽에서만 연속 학습한 12회 및 마지막 6회 확장 특징 행벡터의 수치 랭크다. 두 번 직교화한 잔차 노름이 1e−6을 넘으면 새 방향으로 센다. change와 change6은 랭크가 1을 넘는 비율이다. afterFirst와 afterLast는 각각 마지막 공통 관측 또는 마지막 예외 관측 직전과 갱신 후 평가에서 재입력 코드가 달라진 비율이다. sameMean은 같은 쪽에서만 쓴 조합의 전이와 수정 동시 성공 평균이다.
- one은 이전 관계를 한 경로에서만 학습, two는 전이 확인 뒤 두 경로에 각각 32회씩 더 관측한 조건이다. 두 번째 시험은 그 뒤 숫자 1과 6으로 예외의 노출 횟수를 표시한다. Pre는 전이 및 수정 전 보존, All은 사전 조건과 양 경로·후속 연산의 전체 성공이다. Same,Other는 전이 원천과 수정 대상이 같거나 다른 경우만 묶은 이진 지표다. WX,WZ는 예외 쓰기 직전 교환·제거, RX,RZ는 마지막 인출 직전 교환·제거다. 교환은 반대 결과까지 요구한다. 시드 단위 교환 값이 All과 일치하며 제거 값은 0인지 검사한다. New,Keep은 이전 전이 여부로 선별하지 않은 변경·유지 경로 자체의 성공률이다. Opp는 상대에서 2가 1보다 높은 비율, Ties는 상대의 두 점수 차가 1e−5 이내인 비율이다. Mean은 이전 전이를 포함한 개별 조합 성공의 평균이다.
- [첫 시험 평균](out/means.csv), [구간](out/intervals.csv), [주 조건 시드별 점수](out/primary.csv), [자기 예측 평균](out/return-means.csv), [구간](out/return-intervals.csv), [주 조건 시드별 점수](out/return-primary.csv)를 보관한다. 차이는 각각 C2, B22와 대응 비교한다. 보조 진단 [identity-summary.csv](out/identity-summary.csv)의 단위는 시드당 두 방향이다. transfer는 첫 전이에서 상대의 1−0 점수 차가 양수인 건수, certified는 근사 잔차를 고려해도 여섯 번째 예외에서 상대의 2−1 점수 차가 양수임을 보장한 건수, flip1,flip6은 그 부호가 실제로 양수인 건수다.
