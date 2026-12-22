# F7-P5A/B 재현과 열 정의

사전등록과 코드는 확인 실행 전에 브랜치 claude/seq-memory의 [b86a4bf](https://github.com/SuyongHuh1/bioNN/commit/b86a4bf) tracks/seq/S21-switch에 올렸다. plan.md와 run.cpp는 그 파일(s.cpp) 그대로다. plan의 "이 트랙"은 seq이며, 사용자 요청으로 본실험 자리로 옮겼다. 집계는 표시 형식과 표를 늘렸고 판정식은 바꾸지 않았다. 원자료는 같다.

Debian g++ 14.2.0, Python 3, NumPy. 저장소의 깨끗한 사본 experiments/bioF7P5AB에서 실행한다.

원자료 재집계:

```sh
set -eu
base64 -d raw.tar.xz.b64 | tar -xJf -
sha256sum -c --quiet hashes.txt
python3 analysis.py >check.txt
cmp check.txt summary.txt
python3 audit.py
```

전체 재실행은 raw가 없는 별도 사본에서 한다. 2코어에서 약 5분 걸린다.

```sh
set -eu
cp hashes.txt expected.txt
bash launch.sh
cmp hashes.txt expected.txt
python3 analysis.py >check.txt
cmp check.txt summary.txt
```

## 원자료 열

raw의 각 행은 T, 시드, 안쪽까지 고침 여부(모두 0), 방식 0~6, 훈련 길이, 검사 길이, 둘 다, 전환, 맞음, 반복, 강도 수정 수다. 비율은 두 문맥의 평균이라 한 시드에서 0, 0.5, 1이다. 방식 2는 신호 시점을 여덟 번 뽑아 평균한다. cases.csv는 같은 값을 열 이름과 함께 모은 것이다.

## 구현 세부

- 학습은 첫 3틱을 뺀 모든 틱의 불일치를 모아 한 열이 끝날 때 연결마다 한 번 추첨한다. 최대 확률은 1−exp(−1/16)이다.
- 문턱은 3틱 길이의 두 순서를 번갈아 60열 주며 맞추고 이후 고정한다. 모든 길이와 방식이 같은 초기 배선, 문턱, 수정 난수 초기값을 쓴다.
- 전환 세포는 감각 세포 구간과 그 양쪽에 8칸 간격으로 놓인 홀수 자리 16개다. 켜지면 다른 안쪽 세포와 같은 연결로 신호를 보낸다. 흥분과 억제가 섞여 있다.
- 방식 4의 피로는 안쪽 세포와 같다. 켜질 때 문턱이 1 오르고 틱마다 exp(−1/16)배로 준다. 바깥 자극으로 켜진 것도 센다.
- audit.py는 analysis.py와 코드를 나누지 않고 행 수, 값의 범위, 둘 다와 맞음의 관계, 주요 구간 21개를 다시 계산한다. 시뮬레이터를 따로 구현한 검증은 아니다.
