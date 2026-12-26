# 재현 및 자료 해석

f158e70 기준 experiments/bioF7Q3Base1과 이 폴더가 형제 경로다. Python 3.12 표준 라이브러리, g++ 14.2를 사용했다. 부동소수점, CPU 및 라이브러리에 따라 결과가 달라질 수 있다. 이 폴더에서 시작한다.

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
python precision.py
python audit.py
cmp answers.csv "$tmp/expected.csv"
sha256sum raw.csv
```

prepare.py는 기준 사본에 Relay1의 약화와 진폭 스위치만 둔다. 전체 시드와 표는 collect.py에 있다. 외부 진폭은 학습 결과 자극에도 적용된다. 훈련 순열과 시험 난수의 시드는 각각 회로 시드+714, +991이다. 시험은 학습 직후 상태에서 매번 복사해 50틱 대기한다. 정상 궤적에서 0~32틱에 B군 192세포가 보낸 뒤 32틱까지 도착한 결과 96세포 대상 흥분만 기록한다. 다른 경로는 계속 동작한다. 재생 시 대기부터 B→결과 경로를 끊으므로 자기 재생 일치를 확인한다. 출력 변화가 다시 내부에 영향을 줄 수 있다.

answers.part.aa, answers.part.ab를 순서대로 연결하면 판정 원자료가 된다. 회로별 N과 R은 반복 5 × B 4 × A 4 순으로 80자다. T,P,J,E,F는 각 문항에 원래 A를 제외한 세 A의 오름차순으로 3자씩, 총 240자다. 판정 1은 원래 정답, 0은 반대 답, s는 침묵, t는 발화 동률이다. 기증자 구분은 사후 분석에서만 사용한다. table은 4×4 행 우선 순서의 문자열이므로 앞의 0을 보존한다.

cases.csv의 s는 같은 답을 주는 다른 A, o는 반대 답을 주는 A다. hit, wrong, silent, tie는 원래 답, 반대 답, 침묵, 발화 동률의 백분율이다. 예컨대 Powrong은 반대 답 기증자의 세포별 배분을 썼을 때 기증자 답이 이긴 비율이다. 기호 s/o까지 있는 열은 순점수, 개입 문자 하나만 있는 열은 같은 답과 반대 답의 순점수 차 K다. R은 자기 재생 순점수다. 두 대문자는 앞 K에서 뒤 K를 뺀 값이다. mass는 원본 흥분 중 공통 틱의 몫(%), both와 one은 공통 또는 한쪽만 신호가 있던 평균 틱 수다. err는 회로별 최대 상대오차다. summary.txt의 J와 interaction은 기술 통계다.

첫 실행 raw.csv의 SHA256은 536e643288de486f605f08840bf92345f1f993ce94c44074e23142628029f054다. initial.txt는 첫 실행의 원래 집계다. audit.py는 같은 행인지로 기증자 관계를 다시 구해 K를 검산한다. 최초에는 도착량 오차에서 중단됐다. 수정한 검산은 그 초과 내역을 명시적으로 확인해 실패를 유지하고 별도 재계산과 비교한다.

precision.py는 run.cpp를 바탕으로 wide.cpp를 생성한다. 엄격한 배정밀도 정규화로 만든 배열의 상대오차를 검사하며 회로에 더할 때는 다시 단정밀도가 된다. wide.csv는 원래 방식도 함께 반복한 두 시드의 480행이다. ct, cp는 고정밀 정규화 사용 시 T, P 판정이다. errors.csv에는 원래 방식의 초과 틱과 두 목표 합·실제 합·절대오차가 있다. 재실행 시 파일이 겹치지 않도록 새 임시 경로에서 작업한다.
