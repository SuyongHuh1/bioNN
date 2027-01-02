# 혼합 길이 실험 재현과 검산

2027-01-02 · Linux x86-64, g++ 14.2.0, C++17 -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, 그림만 Matplotlib 3.10.8과 한글 글꼴

[등록 53ea7b6](plan.md) → [학습과 판정 코드 a0ad5ad](run.py) → [부분 교환 계획 a32a189](diagnosis-plan.md) → [첫 결과와 재검증 사전등록 df545b8](repeat-plan.md) → [재검증과 보충 결과 dee3ce3](repeat.txt). 보충 계획은 개발 결과를 본 뒤에 기록했다. T는 첫 표본에서 대조군이었고 첫 집계 후 다른 시드에서 주 후보로 다시 검증했다. [반원 상한과 우회 전후 차이 계산](analysis.py)은 사후 분석이다.

저장소 루트에서 다음 순서로 실행한다. 기존 헤더를 임시로 재생성하고 해시를 검사한다. 대량의 CSV는 저장소 밖의 임시 폴더에만 생긴다.

~~~bash
set -eo pipefail
cd experiments/bioF7Q3Collective/process/trace/modes
out=$(mktemp -d)
mkdir -p "$out/h" "$out/data"
python3 ../local/build.py "$out/h"
python3 run.py dev "$out/data" --headers "$out/h" --jobs 4
python3 run.py test "$out/data" --headers "$out/h" --jobs 4
python3 stats.py "$out/data" test | cmp - summary.txt
python3 diagnose.py "$out/data" --headers "$out/h" --jobs 4 | cmp - diagnosis.txt
python3 repeat.py repeat "$out/data" --headers "$out/h" --jobs 4
python3 repeat.py report "$out/data" | cmp - repeat.txt
python3 analysis.py "$out/data" | cmp - analysis.txt
(cd "$out/data" && sha256sum -c "$OLDPWD/raw.sha256")
python3 plot.py "$out/lengths.svg"
~~~

[원본 생성기](../local/build.py), [Through](../through/through.cpp)와 [정리 문턱](../forget/cuts.txt)을 사용했다. 최초 실행과 별도 폴더에서 헤더를 새로 만든 검산에서 개발·주 실험·부분 교환·독립 재검증의 CSV 7개와 네 집계의 바이트가 모두 같았다. 사용하는 표준 라이브러리·컴파일러에 따라 셔플과 부동소수점 수치가 다를 수 있다. 원시 CSV는 비공개이고 [해시](raw.sha256)는 공개한다.

## 실험 단위와 열

- dev는 1841901~1841908, test는 1842101~1842356, diagnosis는 1843101~1843356, repeat는 1844101~1844356이다. test 8개 설계, repeat 10개 설계에서 각 쌍은 33길이이고 삼중은 24조건이다. 길이와 과제는 대응 자료다. 독립 단위는 시드이고 실제 뇌 또는 물리소자의 개인차를 나타내지 않는다.
- [run.py](run.py)는 [전하 갱신](cell.hpp)을 모든 호출에서 동시에 수행하도록 하고, 기존 학습에서 매 회차 같은 이력의 16회 관측을 네 길이에 4개씩 배정한다. 두 이력은 동일하게 섞인 길이 목록을 각각 소비한다. [modes.cpp](modes.cpp)에서 G도 640쌍의 각 길이 160회를 섞는다. 훈련 시 경로를 따라 관측을 받고 고정된 앞단의 G 도착 전하는 재사용한다. 실제 인출한 전하와 일치를 검사한다. 관측 중 G의 명령별 단자만 달라지고 F 및 상위 연결은 바뀌지 않는지 검사한다.
- pair의 common은 두 이력의 실제 출력 경로, old는 G의 초기 답 양쪽 유지, f와 g는 두 대응·수정 방향에서 후속 모든 단계가 맞았다는 뜻이다. keep은 수정 뒤 F 정방향 유지다. joint는 이 다섯 조건의 교집합이다. revF와 revG는 두 답이 모두 바뀐 채 완주하는 경우, swapF와 swapG는 전하 교환으로 요구하는 반전을 얻은 경우다. eraseF는 읽기 제거의 구분 실패, clearHits는 전하 없이 배운 뒤 두 수정 배정 중 맞힌 수다. strict는 joint와 두 교환, eraseF, clearHits=0을 함께 요구한다. one은 한쪽 새 답만 6회 관측했을 때 양쪽 G와 F를 모두 맞혔는지다.
- cutOrder·cutCommon·pulse는 각각 순서 구간·마지막 공통 M 전체·첫 공통 M 한 번에만 이웃 항을 끈 평가다. 첫 표본은 A, 재검증은 A와 T에 적용한다. −1은 해당 없음 또는 수치 실패다. norm은 두 이력의 전하 거리다. df와 dg는 양쪽 배정 각각에서 원래 경로와 상대 경로의 후보 간 점수 차를 다시 빼고 그중 작은 값이다. [수학적 조건](math.md)에서 이 값이 양수여도 선택 성공은 보장되지 않는다.
- tri는 기존 세 이력 시험과 동일하게 새로 학습한다. 각 조합에서 한 위치만 예외로 두고 두 극성을 시험한다. position=1이 L에서의 가운데다. legacyResidual은 L의 기존 선형 보간 기준에 대한 잔차로 일반 설계의 오차 지표로 쓰지 않는다.
- peak와 worst는 과제 전체의 전하 최대 절댓값과 편향을 포함한 훈련 입력 최대 제곱노름에 1/32를 곱한 값이다. pair의 used/calls는 F 기본 대응 훈련과 정상 G 한 방향 훈련의 실제 모의 호출당 적용한 이웃 항 수다. 관측 순서를 반복 계산한 실물 비용은 아니다. tri에서는 평가 호출도 포함하므로 비용 비교에 쓰지 않는다. bad=1은 점수·전하 등이 비유한 값에 도달한 경우다. 주 표본에는 없고 독립 재검증 K의 tailA 한 시드가 해당한다. 그 시드의 해당 과제는 모든 길이에서 실패로 보존했다.
- [repeat.py](repeat.py)는 기존 코드를 임시 폴더에서 확장한다. T의 개입 진단 열, W와 P의 두 대조만 추가하고 기존 설계의 정상 전이와 학습은 유지한다. [diagnose.py](diagnose.py)와 [진단 코드](diagnose.cpp)는 d=8에서만 개입한다. 이동 두 종류와 교환 네 종류, 원래 경로를 합쳐 조건당 7행이다. moved=1은 기호가 실제로 달라진 이동이고, 전하 교환은 size개 위치를 두 경로 사이에 맞바꾼다. 무작위 집합과 비활성 집합의 크기 일치, 전체 교환 후 경로 반전, 무개입과 본 판정의 일치를 검사한다.
