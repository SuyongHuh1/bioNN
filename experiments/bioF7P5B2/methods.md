# F7-P5B2 재현과 열 정의

Debian g++ 14.2.0, Python 3, NumPy. 저장소의 깨끗한 사본 experiments/bioF7P5B2에서 실행한다. 사전등록과 코드의 커밋은 1ce6b1d다. analysis.py와 audit.py는 실행 중, 결과를 보기 전에 썼다.

원자료 재집계:

```sh
set -eu
base64 -d raw.tar.xz.b64 | tar -xJf -
sha256sum -c --quiet hashes.txt
python3 analysis.py >check.txt
cmp check.txt summary.txt
python3 audit.py
base64 -d cases.csv.xz.b64 | xz -dc | cmp - cases.csv
```

전체 재실행은 raw와 recheck가 없는 별도 사본에서 한다. 2코어에서 약 14분 걸린다.

```sh
set -eu
cp hashes.txt expected.txt
bash launch.sh
cmp hashes.txt expected.txt
```

## 열

- raw (1부): V, 시드, 늘 7틱 여부, 방식 0~7, 에포크(512 또는 2048), 검사 길이, 둘 다, 전환, 맞음, 반복, 강도 수정 수.
- recheck (2부): P5A/B와 같은 열이다. T, 시드, 안쪽까지 고침 여부(0), 방식, 훈련 길이, 검사 길이, 둘 다, 전환, 맞음, 반복, 수정 수. 판정에는 12틱 검사만 쓴다.
- cases.csv는 두 부분을 열 이름과 함께 합친 것이다. part 1과 2로 구분한다.

비율은 두 문맥의 평균이다. 방식 2는 검사에서 신호 시점을 여덟 번 뽑아 평균한다.

## 구현 세부

- run.cpp는 P5A/B의 run.cpp에 방식 7과 매번 다른 길이의 훈련을 더했다. recheck.cpp는 P5A/B의 run.cpp에서 12틱과 네 방식만 돌게 한 것이다.
- 모든 방식은 같은 초기 배선, 문턱, 수정 난수 초기값과 같은 제시 순서·길이 난수를 쓴다. 늘 7틱인 회로는 제시 순서까지 같고 길이만 7로 바꾼다.
- 변화 감지 세포는 두 번째 자극의 첫 틱과, 공통 자극이 끝난 첫 틱에 켜진다. 검사에서는 바깥 자극이 끊긴 틱이 뒤의 것에 해당한다.
- audit.py는 행 수, 값의 범위, 둘 다와 맞음의 관계, 사전 판정 구간 13개를 NumPy 없이 다시 계산한다. 시뮬레이터를 따로 구현한 검증은 아니다.
