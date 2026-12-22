# F7-P1 재현

기준 자료는 [seq S15](https://github.com/SuyongHuh1/bioNN/tree/4b03c441cbb272aa1510bbbeedb6fb0b52886f57/tracks/seq/S15-predict-next)의 f.cpp와 raw.tar.xz다. 각각 SHA256 8b39b72fc835a72a335af03f828162ae24149d99286f8d9dab7573f668b4d4d3, efd2aba1583b211aab9e9413c1cb673a642f8c997c55993310be33844557af84 일치를 확인했다. original.cpp는 f.cpp 그대로이며 ref.csv는 시드 순으로 A행만 이어 붙였다. 원래 B 단계는 다시 실행하지 않았다.

Debian g++ 14.2.0, Python 3, NumPy 2.3.5. 저장소의 깨끗한 별도 사본에서 experiments/bioF7P1로 이동한다. 원자료 집계만 검증할 때는 아래처럼 실행한다.

```sh
set -eu
base64 -d raw.tar.xz.b64 | tar -xJf -
sha256sum -c --quiet hashes.txt
python3 analysis.py > check.txt
cmp check.txt summary.txt
python3 audit.py
```

전체 재실행은 raw와 replay가 없는 별도 사본에서 진행한다.

```sh
set -eu
cp hashes.txt expected.txt
bash reproduce.sh
bash launch.sh
cmp hashes.txt expected.txt
python3 analysis.py > check.txt
cmp check.txt summary.txt
python3 audit.py
```

## 구현

build.py는 원본에서 망 초기화, 자극 생성, 시뮬레이터, H 학습, 판독 함수를 가져온다. W/WR/D/C/CR은 run.cpp에서 감각 세포의 4~9번째 틱만 학습한다. 외부 입력과 이웃에서 예측한 발화가 다를 때 기존 문턱 영향도를 시점별로 합친 뒤 각 연결에서 한 번 추첨한다. C의 지연을 바꾸면 같은 선의 모든 시점에 영향을 준다. 현재 입력 한 열의 시뮬레이션이 끝난 뒤에만 변경한다. 지연이 바뀌어도 과거 상태를 다시 계산해 학습에 넣지 않는다. H는 원본의 역방향 이력 순회가 필요하다.

보정은 각 쌍을 30번씩 섞어 사용한다. A 실험에서 B의 자극을 문턱 보정에 노출하지 않는다. 12개 자극 목록은 평가 때 모두 사용한다. A와 X는 같은 초기 배선에서 각각 보정하므로 두 과제의 문턱이 다를 수 있다. X에서 1을 거치는 두 경로의 마지막 항목을 검사할 땐 실제로 첫 두 자극을 강제한다. 맥락에 따른 분기와 자율적인 세 단계 연쇄 성공은 다른 측정이다.

## 열 정의

시드별 CSV는 시드, 방법, 현재 학습 단계, 에포크, 검사 대상, 첫 단서 뒤 정답 수(4개 중), 동률 제외 정답 수, 첫 두 자극 뒤 동률 제외 종점 정답 수(2개 중), 자유 회상 발화 TP/FP/FN, 현재 단계 강도 수정 수, 지연 수정 수, 무작위 순열 뒤 수정값이 달라진 수정 위치 수, 초기 지연 복원 후 정답 수, 복원 후 종점 정답 수 순이다. B 단계의 복원은 A 이전 지연으로 되돌린다. 두 검사행의 쓰기 비용은 중복 합산하지 않는다. 원본 F1은 실제 열을 계속 제시하며 얻은 예측에 관한 값이고 P1은 첫 단서 뒤 외부 자극을 끊은 동안 32세포 × 6틱 × 두 열의 발화 F1이다. 채점 결과를 수정에 쓰지 않는다.

summary에서 방법별 각 행의 첫 세 수는 0·64·512에포크 식별률(%), strict는 동률 제외 식별률, resetEnd는 초기 지연 복원 후 두 끝 모두 정답인 비율(%), full/end n은 첫 단서 뒤 네 정답을 모두 맞힌 수와 두 자극을 준 뒤 끝을 모두 맞힌 수다. test 행은 방법 둘, 지표, 기준, 비영 시드 수, 평균과 구간, 방향 판정이다. 마지막 세 줄의 순서는 W/C/CR이다.
