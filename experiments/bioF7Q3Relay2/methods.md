# 자료와 재현

기준 3310587의 experiments/bioF7Q3Base1과 형제 경로에서 실행한다. Python 3.12 표준 라이브러리, g++ 14.2. 부동소수점과 난수 순열은 환경에 따라 달라질 수 있다. 이 폴더에서 시작한다.

```bash
tmp=$(mktemp -d)
ln -s "$(realpath ../bioF7Q3Base1)" "$tmp/bioF7Q3Base1"
mkdir "$tmp/work"
cp *.py run.cpp "$tmp/work/"
cat answers.part.aa answers.part.ab > "$tmp/expected.csv"
cd "$tmp/work"
python prepare.py
g++ -O3 -march=native -ffast-math -std=c++17 run.cpp -o run
python collect.py
python analysis.py
python audit.py
python extra.py
cmp answers.csv "$tmp/expected.csv"
sha256sum raw.csv
```

문항 판정은 answers.part.aa와 answers.part.ab를 순서대로 이어 붙인다. 각 행의 N과 R은 반복 5 × B 4 × A 4 순서의 80자다. T, TM, I, IM, J는 문항마다 순열 4회를 붙인 320자다. 1은 정답, 0은 반대 답, s는 침묵, t는 발화 동률이다. 세부 도착량을 포함한 raw.csv는 위 명령으로 생성한다. 원 실행 20,480행의 SHA256은 4c402c25780f309de33b20b64c21c390138d8deaf96a4f2a5d7d4d977dec84d8 이다.

기존 Relay1의 장거리 학습과 판독을 사용한다. 각 반복과 B에서 A 네 개가 시험 난수를 공유한다. 판독은 23~32틱이다. B→결과를 시험에서만 끊고 원래의 다른 틱 발신분과 개입한 18~22틱 발신분을 더한다. T는 발신자별 시간 순열, I는 채널 안 발신자 순열, J는 채널과 지연이 같은 발신자 순열이다. T와 TM은 동일 순열, I와 IM도 동일 순열이다. TM은 수신 세포별 시간 합, IM은 틱별 수신 집단 합을 원래 값으로 맞춘다. 한 묶음의 새 합이 0이면 원래 신호를 복구한다. 전체 96세포 대상이며 정답과 무관하다.

cases.csv에서 acc, wrong, silent, tie는 각각 정답, 오답, 침묵, 발화 동률의 백분율이다. 개입 문자만 있는 열은 순점수다. mt, mi, mj는 원래 세포·틱 위치에서 없어진 발화의 비율, wt, wi, wj는 원래 대비 도착량 %, ft, fi는 복구한 도착량 몫 %, restoreT, restoreI는 복구가 일어난 시험 %다. err는 최대 상대오차다. 계산 단위는 시드며 4회 순열은 표본 수를 늘리지 않는다.
