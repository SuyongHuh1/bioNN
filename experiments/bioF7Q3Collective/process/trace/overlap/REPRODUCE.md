# 과정과 중첩 실험 재현

2027-01-02 · 출발 5e86ca2 · [분석](README.md) · [기존 구현](../cochange/REPRODUCE.md)

|단계|사전등록|실행과 채점|판정과 해시|
|---|---|---|---|
|1차|[876ff5f](plan.md)|[5665421](overlap.cpp) · [채점](stats_overlap.py)|[d51c829](first.md) · [해시](out/checks.txt)|
|2차|[002f342](test-plan.md)|[ba4f130](test.cpp) · [채점](stats_test.py)|[8f4915d](second.md) · [해시](out/test2-checks.txt)|

Linux x86-64, g++ 14.2.0, C++17 -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3. 그림에 Matplotlib 3.10.8을 사용했다. 루트에서 실행한다.

```bash
set -eu
cd experiments/bioF7Q3Collective/process/trace/overlap
b=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 ../selective/build.py "$b"
sh run.sh "$b" > "$b/checks.txt"
sh test.sh "$b" > "$b/test2-checks.txt"
cmp out/checks.txt "$b/checks.txt"
cmp out/test2-checks.txt "$b/test2-checks.txt"
for f in out/*.csv; do
    cmp "$f" "$b/overlap-out/$(basename "$f")"
done
python3 plot.py "$b/overlap-out"
```

- [빌드](build.sh)는 ../cochange/rate-build.py와 그 시점의 rate.cpp에서 학습기와 전방 경로를 그대로 추출한다. [공통 설정](design.hpp)에서 기존 initial 단계의 두 F 관측을 동일하게 할 때 G 기저 관측까지 바뀌지 않게 한다. 이후 control3는 F 학습과 검사에만 사용한다. 모든 G 실제 관측과 채점에는 원래 기호 순열을 사용한다. 지연 대조 외에는 인접한 실제 쓰기에서만 변화 흔적을 갱신한다. 동일 전하 복사본에서의 읽기 검사는 학습에 들어가지 않는다.
- 개발·본 시드는 1차 78001–78004 및 78101–78356, 2차 79001–79004 및 79101–79356이다. 각 실행의 시드당 2,016행, 최종 원자료 각 516,096행이다. ../cochange/run.py가 4시드 단위로 최대 8개 프로세스를 사용하고 출력을 순서대로 합친다. ../forget/cuts.txt의 50 설정을 쓴다. 원시 CSV는 임시 폴더의 overlap-out에 남는다. 새로 생성한 기본 헤더와 별도로 생성해 둔 헤더에서 재빌드하고 개발·최종 원자료 해시 및 모든 요약 CSV를 대조했다. 실행 환경과 라이브러리에 따라 부동소수점·셔플·출력 바이트가 바뀔 수 있다.
- 시드 내부에서 역할 순열과 해당 원천을 먼저 평균하거나 모두 맞혀야 하는 논리곱을 적용한다. 성공의 구간은 Wilson 95%, 차이는 시드별 10,000회 대응 백분위 부트스트랩(20270124, 20270125)이다. d는 합류 후 공통 명령 수로, 두 길이는 독립 표본이 아니다. 모든 역할을 바꾼 시험은 기호 재명명 대칭을 포함하며 독립 과제로 세지 않는다.

## 열의 의미

- i, j는 평가 역할 A, B에 대응한 실제 경로 인덱스이고 C는 남은 경로다. a는 실제 바뀌는 평가 역할 0·1·2다. k는 새 기호의 누적 관측 수, reps는 마지막 공통 관측 수다. chain=0은 분리, 1은 사슬이다. ctrl은 F와 일반 명령, pre는 수정 전 세 G 완주다. hit, keep, goal의 1·2·4 비트가 각각 역할 A·B·C의 새 답 완주, 옛 답 완주, 변경 요구를 가리킨다.
- graph, post의 1·2·4 비트는 AB·BC·CA 쌍의 개방이다. 서로 다른 세 승자가 없거나 가지 입력을 쓰지 않으면 −1로 둔다. 이 경우 recover=0은 해당 그래프를 복원할 수 없다는 채점 규칙이다. p는 서로 다른 선택 기호 수다. z는 구별된 전하 수이고 patterns는 G의 실제 입력 수다. ctrl 실패를 주 판정에서 빼지 않는다.
- direct, spill, protected 또는 protect는 끝점 개입에서 직접 상대와 간접 상대의 새 답, 간접 상대의 옛 답 완주율이다. 분리 과제는 연결된 쪽을 수정하고 고립 경로를 보호한다. ok는 한 배정과 원천에서의 성공, joint는 시드 내 모든 경우의 동시 성공이다. N은 동시 성공 수다. behavior와 group은 각각 절대 기준 표시이고 추가 대응 대조는 effects 파일을 함께 본다.
- diag=1일 때만 끝점 전이식의 q,ma,mc,after,err를 기전 진단에 사용한다. ma,mc는 쓰기 전 두 끝점의 새 답−옛 답 마진, after는 반대쪽 수정 후 마진이다. 2차의 splits는 각 과거 시점 종료 직후 같은 가중치에서 세 승자가 동시에 구분된 횟수다. seen은 이 스냅샷에서 서로 다른 기호 수, writes는 실제 과거 및 종료 쓰기에 사용한 기호 수다. worst는 세 과정 중 가장 약한 목표 답−최대 경쟁 답, freshWorst는 전부 새 답 기준으로 계산한 값이다. weakestMedian은 시드 안의 모든 역할 배정과 원천 중 가장 낮은 worst의 시드 중앙값이다. strict는 목표 점수가 동점 없이 우세할 때만 성공으로 본다.
- [첫 시드별 자료](out/primary.csv) · [추가 시드별 자료](out/test2-primary.csv) · [단계별 전달 계수](out/mechanism.csv) · [그림 생성](plot.py). 그림은 실측된 시뮬레이션 요약만 그린다.
