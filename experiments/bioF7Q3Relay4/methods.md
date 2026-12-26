# 재현

c3fcbf9의 bioF7Q3Base1, bioF7Q3Relay3과 형제 경로를 유지한다. g++ 14.2 및 Python 3 표준 라이브러리. CPU와 컴파일 옵션에 따라 수치가 달라질 수 있다. 원자료를 덮어쓰지 않도록 임시 폴더를 사용한다. 이 폴더에서 시작한다.

```bash
set -e
tmp=$(mktemp -d)
ln -s "$(realpath ../bioF7Q3Base1)" "$tmp/bioF7Q3Base1"
mkdir "$tmp/work" "$tmp/bioF7Q3Relay3"
cp *.py run.cpp replication.md "$tmp/work/"
cp ../bioF7Q3Relay3/{run.cpp,prepare.py} "$tmp/bioF7Q3Relay3/"
cp cases.csv "$tmp/first.csv"
cp repeat.csv "$tmp/second.csv"
cd "$tmp/bioF7Q3Relay3"
python3 prepare.py
g++ -O3 -march=native -ffast-math -std=c++17 run.cpp -o run
cd "$tmp/work"
python3 prepare.py
g++ -O3 -march=native -ffast-math -std=c++17 run.cpp -o run
python3 collect.py
python3 analysis.py
python3 audit.py
cmp cases.csv ../first.csv
```

이어서 [반복 계획](replication.md)의 명령을 실행하고 repeat에서 다음을 확인한다.

```bash
cmp cases.csv ../../second.csv
python3 -c "import sys;sys.path.insert(0,'..');import audit;audit.load('cases.csv',384000,48)"
```

## 자료 읽기

- F는 두 가중치 수정 모두 허용하는 경로를 1로, 초기값 고정을 0으로 표시한다. P는 0에서도 송신 약화를 허용한다. 11은 F11로 공유한다. 첫 비트가 A→B, 둘째가 B→결과다.
- R, M, S는 **개입한** 경로가 1이다. R은 F00의 값을 F11에 그대로 이식한다. M은 이식한 값을 발신 세포별로 원래 경로 합에 맞춘다. S는 각 발신 세포의 연결된 목적지 안에서 F11 값을 섞는다. err는 M과 S의 최대 행합 상대오차다. 다른 조건은 0을 기록한다. summary의 S11은 기준 순점수다.
- 표는 앞의 0을 포함한 16자 XOR 문자열이다. answers는 반복 5 × B 4 × A 4 순서다. 1 정답, 0 반대 답, s 침묵, t 발화 동률이다. 시험마다 학습 직후 상태를 복사해 50틱 기다린 뒤 결과 자극 없이 23~32틱 발화를 센다. 학습을 꺼도 적응과 피로 등 활동 상태는 변한다.
- F에서 고정 가중치의 초기값 일치를 실행 중 검사한다. audit.py는 첫 16시드의 F11과 원래 Relay3 C 정상 및 자기 재생 판정을 비교한다. 동일 문항의 세 기증자 행은 한 번만 센다.
- 각 시드에 학습 7회, 15조건 × 80시험이다. 회로별 80개 답이나 세포를 독립 표본으로 세지 않는다. 시험 중 전역 정오 비교는 모델의 가중치 수정에 쓰이지 않는다. 경로 지정은 실험자의 개입이다.
