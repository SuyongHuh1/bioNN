# P3 재현과 측정 범위

Debian g++ 14.2.0, Python 3, NumPy 2.3.5. 깨끗한 저장소 사본의 experiments/bioF7P3에서 실행한다. 원자료만 검증하려면 다음을 쓴다.

```sh
set -eu
base64 -d raw.tar.xz.b64 | tar -xJf -
sha256sum -c --quiet hashes.txt
python3 analysis.py >check.txt
cmp check.txt summary.txt
python3 audit.py
```

전체 재실행은 위와 별도 사본에서 진행한다.

```sh
set -eu
cp hashes.txt expected.txt
bash launch.sh
cmp hashes.txt expected.txt
python3 analysis.py >check.txt
cmp check.txt summary.txt
python3 audit.py
```

build.py는 P1의 원본 모형·초기화·문턱 보정·측정 코드를 사용한다. P1의 103000 W 아홉 행이 ref.csv다. 검증 모드에서만 수정 수를 단계별로 출력한다. 본 실행의 모든 비용 계수는 A부터 누적되므로 B 시작의 0행은 A 종점의 복사본과 동일해야 한다. P1처럼 제시 순서와 추첨의 난수열을 단계마다 초기화하지만 회로에는 단계 번호를 전달하지 않는다.

CSV는 시드, 방법, 단계(0=A, 1=B), 단계 내 제시한 열 수, 임시분 없는 A/B 점수, 실제 예측 상태의 A/B 점수, 보류 중인 수, 총 제안, 즉시 확정, 총 임시 기록, 후속 확정, 반대 증거로 폐기, 만료, 예측 오답 비트 수다. 정답 수는 첫 단서만 준 4항목 기준이며 공동 1위는 실패다. 이후 집계의 A와 old는 각각 A 직후 및 B 직후의 A 식별률, B는 B 직후 B 식별률이다. minimum은 시드마다 두 식별률 중 작은 값을 택한 뒤 평균한다. loss16은 A 종점−B 16열 후 A 식별률로 양수가 손실이다. test는 방법 둘, 지표, 기준, 비영 시드 수, 평균·하한·상한, 방향 판정 순이다.

T와 M의 임시 변화는 실제로 다음 예측과 다른 입력선의 수정에 영향을 준다. 한 감각 세포의 여러 임시 변화는 같은 열의 전압을 공유한다. 각 판정은 나머지 선을 그대로 둔 채 해당 선만 뺀 효과다. Q의 임시 제안은 발화에 참여하지 않으며 기존 전압에서 한 선만 가상 적용한다. 이 모형은 한 열을 마칠 때 잔여 시간을 한 칸 줄이며, 확인과 폐기 때 같은 선에 새 제안을 받지 않는다. 임시 상태를 지우는 검사는 복사 효과만 계산하며 후속 학습에 남지 않는다. 쓰기는 즉시 확정과 후속 확정의 합으로 센다. 임시 기록·타이머·추가 판정의 물리적 비용은 포함하지 않는다.
