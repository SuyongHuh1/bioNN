# F7-P5B3 재현과 열 정의

Debian g++ 14.2.0, Python 3, NumPy. 저장소의 깨끗한 사본 experiments/bioF7P5B3에서 실행한다. 사전등록과 코드의 커밋은 da68152다. analysis.py와 audit.py는 확인 결과를 보기 전에 썼다.

```sh
set -eu
base64 -d raw.tar.xz.b64 | tar -xJf -
sha256sum -c --quiet hashes.txt
python3 analysis.py >check.txt
cmp check.txt summary.txt
python3 audit.py
base64 -d cases.csv.xz.b64 | xz -dc | cmp - cases.csv
```

전체 재실행은 raw가 없는 별도 사본에서 hashes.txt를 expected.txt로 복사한 뒤 bash launch.sh, cmp hashes.txt expected.txt를 실행한다. 2코어에서 약 7분 걸린다.

raw의 열은 G, 시드, 감각 피로 여부, 배우는 순간 0~4, 에포크(512 또는 2048), 검사 길이, 둘 다, 전환, 맞음, 반복, 강도 수정 수다. 비율은 두 문맥의 평균이다. cases.csv는 같은 값을 열 이름과 함께 모은 것이다.

- run.cpp는 P5B2의 run.cpp에 배우는 순간을 고르는 gate를 더했다. 첫 3틱에서 배우지 않는 것, 어긋남을 모아 한 열이 끝날 때 연결마다 한 번 추첨하는 것은 그대로다.
- 한 열에서 둘레가 바뀌는 틱은 두 번이다. 첫 자극에서 1로, 1에서 마지막 자극으로 바뀔 때다. 방식 4는 같은 두 번을 4번째 틱부터 고른다.
- 방식 3과 4가 고르는 틱의 난수는 제시 순서와 수정의 난수와 따로 둔다. 모든 방식의 제시 순서와 길이는 같다.
- 전환 세포 16개는 이 실험에서 늘 꺼져 있다. P5A/B·P5B2와 배선을 맞추기 위해 남겼다.
- audit.py는 행 수, 값의 범위, 사전 판정 구간 7개를 NumPy 없이 다시 계산한다. 시뮬레이터를 따로 구현한 검증은 아니다.
