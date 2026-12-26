# 재현과 열 정의

기준 3484997의 experiments/bioF7Q3Base1과 이 폴더가 형제 경로다. Q3Base2A 폴더에서 아래처럼 빈 작업 경로를 만든다. Python 3.12 표준 라이브러리와 g++ 14.2를 사용했다. CPU 및 컴파일러에 따른 부동소수점 차이가 생길 수 있다.

```bash
tmp=$(mktemp -d)
ln -s "$(realpath ../bioF7Q3Base1)" "$tmp/bioF7Q3Base1"
mkdir "$tmp/work"
cp prepare.py collect.py run.cpp analysis.py audit.py "$tmp/work/"
cd "$tmp/work"
python prepare.py
g++ -O3 -march=native -ffast-math -std=c++17 run.cpp -o run
python collect.py
python analysis.py > summary.txt
python audit.py
```

- prepare.py는 기준 코드를 build 안에 복사하며 적응 문턱 감소량과 약화 항만 바꾼다. A의 갱신은 원식이다. 목표 두 배는 틱당 문턱 회복을 두 배 빠르게 한다. 실제 발화율이 두 배라는 뜻은 아니다.
- collect.py가 8개 작업을 병렬로 실행한다. F는 정방향, O는 역순에서 답이 뒤집히는 두 방향이다. 방향마다 동일한 난수 시퀀스로 5회 × 16문항을 시험한다. 결과 자극 없이 12~21틱에 더 많이 발화한 채널을 읽는다.
- scores.csv의 fwd, rev에서 1은 정답, 0은 반대 답, t는 발화 동률, s는 침묵이다. status가 train 또는 test이면 폭주다. cut 0은 원래 상태, 1은 입력군 간 차단, 2는 각 입력군 내 차단이다. 학습 직후 상태를 복사해 연결을 끊고 50틱 대기한다. 원래 예약돼 있던 신호는 지우지 않는다. 최대 연결 지연은 19틱이다.
- cases.csv의 acc, silent, wrong, tie, fwd, rev, pair는 백분율이다. pair는 동일한 조합과 반복 번호에서 두 방향이 모두 맞은 비율이다. count와 mass는 끊은 흥분 연결 수와 세기 합이다. summary.txt는 시드 평균과 폭주 수, 사전 판정 구간을 싣는다.
- 비교에서 송신 세포와 지연은 맞지만, 연결 세기와 수신 세포별 제거 수는 다를 수 있다. 두 차단 모두 자극→결과 경로와 억제 회로를 보존한다. 차단이 무효여도 다른 내부 경로가 불필요하다고 결론내릴 수 없다.
