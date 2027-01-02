# 재현 · 같은 결과를 내는 과정과 공유 접점

2027-01-02 · 출발 52b047b · [질문과 판정](README.md) · [앞선 구현](../overlap/REPRODUCE.md)

|순서|등록|구현|결과|
|---|---|---|---|
|1. 실제 쓰기 입력|[fa6fac5](plan.md)|[606cbd0](early.cpp) · [공통](paths.hpp) · [집계](early_stats.py)|[8ace658](first.md) · [해시](out/checks.txt)|
|2. 공유 접점 수|[c91a2c4](width-plan.md)|[782ccef](width.cpp) · [집계](width_stats.py)|[f11a9bc](width.md) · [해시](out/width-checks.txt)|

Linux x86-64, g++ 14.2.0, C++17 -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, 그림은 Matplotlib 3.10.8이다. 본 문서가 포함된 커밋을 내려받고 루트에서 실행한다.

```bash
set -eu
cd experiments/bioF7Q3Collective/process/trace/ensemble
b=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 ../selective/build.py "$b"
sh early.sh "$b" > "$b/early.log"
sh width.sh "$b" > "$b/width.log"
tail -n +2 "$b/early.log" | cmp - out/checks.txt
cmp out/width-checks.txt "$b/width.log"
for f in out/*.csv; do
    cmp "$f" "$b/ens/$(basename "$f")"
done
python3 plot.py "$b/ens"
cmp out/width.svg "$b/ens/width.svg"
```

- [기존 빌드](../overlap/build.sh)로 [ADAPT](../cochange/rate.cpp)와 [공통 전방 경로](../cochange/branch.cpp)를 추출한다. [실행기](../cochange/run.py)가 4시드씩 최대 8개 프로세스를 사용한다. 표준입력은 [기존 설정](../forget/cuts.txt)이다. 시드별 결과를 순서대로 합친다. 1차는 개발을 별도 실행해 원래 로그에서 첫 줄이 빠졌다. 맨 아래 해시 목록에는 개발 원자료도 들어 있다.
- 첫 빌드와 별도 디렉터리에서 빌드한 재검증본 사이에 개발·본 원시 CSV 네 개와 요약 CSV 전부가 바이트 단위로 같았다. 그림도 재생성해 비교했다. 생성한 기본 헤더의 SHA-256 앞 12자리는 task.hpp c1bb1132a1a6, contacts_model.hpp 6a476646c81e, knockout.hpp 25e18d9c66cb다. 도구 버전, 부동소수점 순서, 폰트 차이로 파일 바이트가 달라질 수 있다.
- 1차 개발 80001–80004, 본 시험 80101–80356이다. 시드당 120행, 본 시험 30,720행이다. 2차 개발 81001–81004, 본 시험 81101–81356이다. 시드당 280행, 본 시험 71,680행이다. 원시 파일은 명령의 임시 경로 아래 ens에 dev.csv, test.csv, width-dev.csv, width-test.csv로 남는다. [시드별 1차](out/primary.csv)와 [시드별 2차](out/width-primary.csv)는 사슬 6회에서 성공한 조합 수 0~36을 담는다.
- d는 합류 뒤 공통 명령 수, chain은 사슬 1 또는 한 쌍 0, k는 새 관측의 누적 횟수다. 시드별로 6가지 역할 배정 × 과거 부호 두 가지 × 수정 원천 세 곳이다. 각 조합은 같은 G 이력 뒤의 복제본에서 시작한다. d와 k, 평가용 순열을 독립 표본으로 늘리지 않았다. 성공률은 Wilson 95%, 차이는 [기존 집계](../selective/stats.py)를 이용한 시드 단위 10,000회 대응 부트스트랩 백분위 구간이다. 난수 시드는 20270126, 20270127이다. 구간은 각 비교별이며 동시 신뢰대가 아니다.

## 검산과 열 해석

- [기존 생성기](../overlap/design.hpp)로 관측을 만들고, 시점 안의 방문 순서를 **물리적 경로**에 고정한다. 같은 F 조건의 초기화와 추가 학습에서 F 관측만 같게 하고 G 기저값과 이후 관측 기호는 원래대로 둔다. prior는 경로별 F 관측이 다르다. 기존 F를 추가로 학습할 때 경로마다 640회씩 제시한다. 방문 때 학습기는 경로의 활동을 읽고 각 출력에 도착한 관측을 받는다. 변화 결합은 G를 쓴 다음 갱신한다. 역할, 직접 관계, 극성, 원천 여부, 지표는 환경 생성 또는 검사에만 쓴다.
- [1차 신호](out/contact.csv)에서 dz, df는 각각 z와 읽기 입력의 세 쌍 중 최단거리, small은 두 차이 벡터의 작은 특잇값이다. maxRF, maxBF, maxCurrent와 span은 F 가중치, 편향, 접점별 입력 기여, 그 경로 차이의 최대 절댓값이다. p는 서로 다른 가지 수, patterns는 실제 G 입력 종류 수다. writeDist는 각 경로에 같은 기호를 한 번 제시한 복제본에서 그 기호의 G 가중치 변화 사이 최단거리다. 편향은 같아 거리에 영향을 주지 않는다.
- [1차 집계](out/means.csv)와 [2차 집계](out/width-means.csv)에서 pre, learn, ok는 수정 전 세 G 성공, 원천 학습과 연산, 전체 완주 비율이다. ctrl은 공통 전이와 F 검사, stable은 수정 도중 입력이 유지된 비율이다. top은 수정 전 열린 결합의 정답 일치율이다. 결합이 정확해도 이웃 입력을 0으로 가릴 수 있다. N과 recover는 각각 ok, top이 36/36인 시드 수다. group은 관계 복원 수치 기준이며 다른 F를 미리 경험한 대조의 자율성을 의미하지 않는다.
- peer, spill, keep은 사슬 끝점이나 한 쌍의 연결된 쪽이 원천인 24조합에서 직접 상대의 새 답, 무관 상대의 새 답, 무관 상대의 옛 답과 후속 성공 비율이다. dl, dh는 peer−spill의 구간이다. 2차 center는 사슬 중앙이 원천인 12조합에서 양끝의 새 답 비율이다. 한 쌍의 center에는 의미가 없다. active, other는 첫 수정 직전 끝점과 중앙의 비영 입력 수 평균이다. 한 쌍에서는 각각 연결된 쪽과 고립점이다. worstMedian은 목표와 최강 대안 점수 차의 시드별 최솟값에 대한 중앙값이다.
- [2차 대응 차이](out/width-effects.csv)는 전체 성공 여부의 시드별 차이이다. [그림](plot.py)은 이론값과 2차 집계만 읽는다. 비교와 그림은 학습에 들어가지 않는다.
