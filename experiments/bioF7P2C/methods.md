# P2-C 재현

Debian g++ 14.2.0, Python 3, NumPy 2.3.5. 깨끗한 별도 사본에서 experiments/bioF7P2C로 이동한다. 먼저 원본 P1의 저장 자료에서 기준행을 만든다.

```sh
set -eu
mkdir source
base64 -d ../bioF7P1/raw.tar.xz.b64 | tar -xJf - -C source
awk -F, '$3!="X" && $2!="WR" && $2!="D"' source/raw/*.csv >ref.csv
```

저장된 궤적만 검증할 때는 아래를 실행한다. 이 경우 기준행 자체의 재생은 생략한다. analysis.py가 궤적의 세 지점과 기준을 별도로 대조한다.

```sh
cp ref.csv actual.csv
python3 pack.py unpack
sha256sum -c --quiet hashes.txt
python3 analysis.py > check.txt
cmp check.txt summary.txt
python3 audit.py
```

전체 재실행 시는 기준행을 만든 뒤 위의 궤적 복원 대신 아래를 실행한다.

```sh
cp hashes.txt expected.txt
bash launch.sh
cmp expected.txt hashes.txt
python3 analysis.py > check.txt
cmp check.txt summary.txt
python3 audit.py
```

build.py는 P1의 생성기와 학습 코드를 읽어 X, WR, D를 제외하고 수정 직후의 읽기 전용 평가를 추가한다. 첫 빌드에서 파일 경로 생성식 괄호를 고쳤다. 학습은 수정하지 않았다. A 진단을 해도 실제 B 학습열 시작 전 이력과 피로는 다시 초기화된다.

각 파일은 B 제시 누계, 강도·지연 누적 수정 수, 동률 실패 A/B 정답 수, 원래 판독 A/B 정답 수의 7열이다. B 0은 A 직후이고 한 에포크는 두 열이다. 수정 묶음 안의 중간 상태는 세지 않는다. 실제 쓰기 수가 늘지 않은 연속 행은 같은 평가를 쓴다. pack.py는 결정적인 첫 열을 빼고 나머지를 열별 차분해 부호 있는 16비트 정수로 압축한다.

cases.csv에서 loss와 gain은 최초 A 손실과 B 완전 회상이다. 빈칸은 관찰되지 않았거나 A 시작 미달이다. order는 시작 A 완전·B 미완성에서 before(손실 먼저), same(동시), kept(B 성공이 먼저), miss(B 미도달), 그 외 other다. first는 최초 공존, recovery는 시작 A 완전 후 손실을 겪고 공존한 적이 있는지다. longest는 최장 공존 관측 길이, duration은 전체 공존 관측 수다. 시간 0을 포함하며 B 시작 완전 회상은 별도 표기한다. 분석의 두 검정 행은 사건 수, 분모, 비율, 평균 ±3.5 표준오차 구간, z=3.5 Wilson 구간, 방향 판정 순이다.
