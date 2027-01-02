# 같은 전하 사이 교차결합 실험 재현

2027-01-02 · Linux x86-64 · g++ 14.2.0 / libstdc++ · C++17 -O3 -DDIM=48 · Python 3.12.16 · NumPy 2.3.5 · pandas 2.2.3 · 그림만 Matplotlib 3.10.8과 한글 글꼴 사용

[설계 44f33d8](plan.md) → [실행과 집계 고정 0c92a60](https://github.com/SuyongHuh1/bioNN/commit/0c92a60175eac8d5465074956f58c6b097c23a6f) → [수치 실패 기록 수정 faa62a7](run-note.md) → [결과와 사후 진단 f2a4545](probe.md). probe는 주 결과를 본 뒤 같은 시드에서 수행한 설명용 재검사다. 사전등록된 별도 확인 실험으로 세지 않는다.

저장소 루트에서 실행한다. 헤더와 원자료는 저장소 바깥에 둔다.

~~~bash
set -eo pipefail
cd experiments/bioF7Q3Collective/process/trace/recurrence
out=$(mktemp -d)
mkdir -p "$out/headers" "$out/data"
python3 ../local/build.py "$out/headers"
for stage in dev old test
do
  python3 run.py "$stage" "$out/data" --headers "$out/headers" --jobs 4
done
python3 stats.py "$out/data" dev > "$out/dev.txt"
python3 ../through/run.py test "$out/through" --jobs 4
python3 stats.py "$out/data" old "$out/through"
python3 stats.py "$out/data" test | cmp - summary.txt
python3 probe.py "$out/data" --headers "$out/headers" | cmp - probe.txt
(cd "$out/data" && sha256sum -c "$OLDPWD/raw.sha256")
python3 plot.py "$out/phase.svg"
~~~

[run.py](run.py)는 원본 [Through](../through/through.cpp), [국소 모형 생성기](../local/build.py)가 만든 두 헤더, [정리 표](../forget/cuts.txt)의 해시를 확인한다. 임시 번역 단위에서만 전하 갱신을 [동시 갱신](circuit.hpp)으로 바꾸고 [개입·수식 검사](checks.hpp)를 삽입한다. 설계 열의 H와 C는 누설 대조 이름이다. 기존 학습 선택 변수 arm은 전부 L이다. [분석](stats.py)은 256개 시드를 통째로 재표집한다. 전체 시행 행 수를 독립 표본 수로 쓰지 않는다.

- 개발은 1833901~1833904, 이전 실행 재현은 1820101~1820356, 확인은 1834101~1834356이다. 이전 시드에서는 L의 기존 두 이력 1,792행 29열과 세 이력 6,144행 13열을 모든 값에 대해 대조했다. 전부 일치했다. 이전의 전하 예상식은 두 입력을 단정밀도로 먼저 빼므로 L 검산에도 그 순서를 유지했다. 다른 세 설계의 검산은 배정밀도 입력 차이를 사용한다.
- 확인은 병렬 작업 수 8, 재검증은 별도 디렉터리에서 원본 헤더를 다시 생성해 작업 수 7로 수행했다. test CSV 세 개, 사후 진단 CSV 한 개, summary.txt와 probe.txt를 바이트 단위로 비교해 모두 같았다. 다른 컴파일러·표준 라이브러리에서 셔플 및 수치 결과가 달라질 수 있다. 원시 CSV는 비공개이고 [해시](raw.sha256)와 집계만 게시한다.
- pair는 11조건 × 4설계 × 256시드다. common부터 errGain까지는 [기존 열](../through/REPRODUCE.md)을 따른다. cutOK·cutF·cutG·back은 R의 d=8에서만 해당한다. 개입 전후 모두 정상 F·양측 G를 함께 비교한다. G의 쓰기는 끝난 상태로 시험 경로에서만 교차선을 끊는다. 해당하지 않는 경우는 −1이다.
- triple은 4묶음 × 3위치 × 2극성 × 4설계 × 256시드다. position=1이 L의 가운데, height는 그 점에서 나머지 두 점이 만드는 직선까지의 거리다. errAffine은 L에 맞춘 과거 보간식의 잔차여서 나머지 설계에서 오차 검정으로 사용하지 않는다. peak는 호출 후 전하의 최대 절댓값, worst는 학습 중 편향 포함 최대 특징 제곱노름을 32로 나눈 값이다. bad=1은 [수치 실패](run-note.md)로 처리한다.
- time은 33길이 × 4설계 × 256시드다. common은 온라인 이력과 현재 답, f와 g는 d=0 훈련을 유지한 채 각 길이에서 두 대응과 후속 명령을 모두 맞혔는지다. joint는 세 열의 교집합이다. pair의 교환·제거·복원까지 요구한 joint와 구별한다.
- [사후 코드](probe.py)는 [진단 실행기](probe.cpp)로 17,408행을 만든다. d=0 훈련에서 33길이, d=8 훈련에서는 같은 길이만 각각 2배정씩이다. clear는 해당 훈련 길이에서만 채점하고 d별 행에는 같은 값을 반복한다. Df·Dg는 두 후보의 점수 차를 두 이력 사이에 다시 뺀 값이다. center는 그 점수 차 두 개의 평균이다. 정상 F·G의 모든 d별 성공이 원래 time 결과와 같아야 한다. 정방향과 두 답 모두 반전은 양쪽 배정을 모두 요구한다. 그림에는 이 비율과 전하 거리만 사용한다.
