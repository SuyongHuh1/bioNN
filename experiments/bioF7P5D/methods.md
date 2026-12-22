# F7-P5D 재현과 열 정의

Debian g++ 14.2.0, Python 3, NumPy. 저장소의 깨끗한 사본 experiments/bioF7P5D에서 실행한다. 사전등록과 코드의 커밋은 e981334다. analysis.py와 audit.py는 확인 결과를 보기 전에 썼다.

```sh
set -eu
base64 -d raw.tar.xz.b64 | tar -xJf -
sha256sum -c --quiet hashes.txt
cp cases.csv cases.expected
python3 analysis.py >check.txt
cmp check.txt summary.txt
cmp cases.csv cases.expected
python3 audit.py
```

전체 재실행은 raw가 없는 별도 사본에서 hashes.txt를 expected.txt로 복사한 뒤 bash launch.sh, cmp hashes.txt expected.txt를 실행한다. 2코어에서 약 13분 걸린다.

## raw의 행

- S, 시드, 방식, 단계(0~3), 경험 1~4의 다음 하나, 그 단계의 수정 수. 네 경험을 차례로 배운 경로다.
- R, 시드, 방식, 경험 1, 다른 순서, 수정 수. 경험 1 뒤에 105·432를 배운 경로다.
- M, 시드, 방식, 경험 1~4, 수정 수. 네 경험을 섞어 배운 경로다.
- Q, 시드, 방식, 경험 1, 다른 순서, 수정 수. 둘을 섞어 배운 경로다.
- N, 시드, 방식, 경험 번호(1~3은 경험 2~4, 4는 다른 순서), 성적, 수정 수. 처음부터 따로 배운 경로다.

cases.csv는 같은 행을 모은 것이다.

## 구현 세부

- 감각 세포 32개 중 8개로 자극을 만들고 서로 4개까지만 겹치게 24개를 뽑는다. P5C의 12개와 자극이 다르다.
- 한 에포크는 배우는 경험의 두 순서를 섞어 한 번씩 준 것이다. 섞어 배움은 여덟 순서를 섞어 준다. 경험마다 받는 횟수는 차례로 배울 때와 같다.
- 방식 3은 고치는 확률만 1/5이고 나머지는 방식 0과 같다. 방식 2의 배우는 틱은 순서마다 4~9번째 틱 중 서로 다른 둘이다.
- audit.py는 행 수, 성적이 네 번의 평균인지, 사전 판정 구간 12개를 NumPy 없이 다시 계산한다. 시뮬레이터를 따로 구현한 검증은 아니다.
