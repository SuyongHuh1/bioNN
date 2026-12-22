# 재현

깨끗한 저장소 사본의 experiments/bioF7T2에서 진행한다. Debian g++ 14.2.0, Python 3, 검산 시 NumPy 2.3.5. raw가 이미 있다면 별도 사본에서 실행한다.

```sh
set -eu
base64 -d raw.tar.xz.b64 | tar -xJf -
sha256sum -c --quiet hashes.txt
python3 analysis.py > check.txt
cmp check.txt summary.txt
python3 audit.py
```

전체 재실행은 별도 깨끗한 사본에서 다음과 같이 한다.

```sh
set -eu
cp hashes.txt expected.txt
bash launch.sh
cmp hashes.txt expected.txt
python3 analysis.py >check.txt
cmp check.txt summary.txt
python3 audit.py
```

build.py가 기존 bioE0/learner.h에서 복사본 timing.h를 생성한다. 고정 지연의 역추적은 유지하고 지연 제안이 있을 때에만 해당 선의 국소 전압 변화 계산을 바꾼다. 이전 파일은 수정하지 않는다. ref.csv는 M7 raw/101000.csv에서 A극성 0, R2, 상한 0 이상인 8행이다. dev 모드에서는 비교를 위해 W를 코드 2로 출력한다.

본 실험 CSV는 시드, 배선, A극성, 방법(0~4가 W/D/C/DR/CR), 상한, A/B 정답 마스크 순이다. 일반 행 뒤에는 A/B에서 촉발된 수정 수, A/B 실제 제시 수, 누적 오답, 마지막 수정의 전체 제시 번호, 지연 수정 수가 온다. −1은 공통 상한 이하 온전한 묶음으로 재생한 A/B 마스크 뒤 상한과 사용량이다. −2는 강도 초기화 A/B, 지연 초기화 A/B 마스크다. cases.csv의 J와 resetW/resetD는 정답률(%), success는 만점 여부, hit은 성공 경로의 첫 만점까지 제시 수다. summary.txt 비교행은 방법 둘, 지표, 비영 시드 수, 평균차와 하한·상한, 방향 판정으로 읽는다.

현실의 소자 비용을 모사하지 않았다. 동일한 변수 하나를 쓰는 작업을 1회로 센다. 지연의 세 상태와 강도의 두 상태가 갖는 용량도 다르다. 지연 후보 계산은 직전 발화 이력이 필요하고 역전달은 여전히 기존 틱 이력을 사용한다. 현재 문항의 정오만 갱신을 촉발한다. 시뮬레이터 밖에서 위치를 모아 재추첨하는 무작위 대조는 진단용이다.
