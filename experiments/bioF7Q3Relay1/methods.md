# 재현 및 검산

기준 9163cee의 experiments/bioF7Q3Base1과 이 디렉터리가 형제 경로다. Python 3.12 표준 라이브러리, g++ 14.2. CPU 및 컴파일러에 따라 수치 차이가 생길 수 있다. 원자료는 압축한 뒤 세 조각으로 나누었다. 아래는 Q3Relay1에서 시작한다.

```bash
tmp=$(mktemp -d)
ln -s "$(realpath ../bioF7Q3Base1)" "$tmp/bioF7Q3Base1"
mkdir "$tmp/work"
cp *.py run.cpp "$tmp/work/"
cat raw.b64.aa raw.b64.ab raw.b64.ac | base64 -d | gzip -dc > "$tmp/work/raw.csv"
cd "$tmp/work"
sha256sum raw.csv
python analysis.py
python audit.py
python extra.py
```

원본 raw.csv SHA256 bf368e95c40168d64ce8882f3009d4ea0b741813b0088ce838075ff429b12dfe. 시뮬레이션부터 다시 하려면 위에서 만든 임시 work 안에서 다음을 실행한다.

```bash
mkdir rerun
cp *.py run.cpp rerun/
ln -s "$tmp/bioF7Q3Base1" bioF7Q3Base1
cd rerun
python prepare.py
g++ -O3 -march=native -ffast-math -std=c++17 run.cpp -o run
python collect.py
python analysis.py
python audit.py
python extra.py
```

prepare.py가 임시 사본에서만 진폭과 약화 계수를 설정한다. ρ=1은 기존 식 그대로다. 진폭은 훈련 때 결과 자극에도 적용된다. 훈련과 시험에 동일한 자극 배수를 썼다. 따라서 둘째 자극 약화만의 효과를 분리하지 않았다.

raw.csv는 시드, 표, 간격, 조건, 반복 r, B, A 순서로 정렬된다. initial과 trained는 같은 B의 48세포 중 B 시작부터 5틱 동안 발화한 비트 집합이다. 정수로 읽는다. normal과 cut은 정상과 첫 자극군→결과 차단, d0~d3는 각 A의 B→결과 신호를 사용한 판정이다. 1은 원래 답, 0은 반대 답, s는 침묵, t는 발화 동률이다. 짧은 조건은 개입 열을 비운다. 직접 차단은 시험에서 첫 자극군의 지연된 재발화까지 영향을 준다.

동결은 가중치만 고정한다. 모든 시험에서 상태를 복사하고 50틱을 기다린다. 전달 재생에는 첫 자극 시작 이후 발신한 B군 전체의 신호만 쓴다. 재생 대조에서 대기 중 B→결과 경로도 차단되므로 정상과의 판정 일치를 확인한다. 발화 순서나 전위 궤적의 완전한 동일성을 검사한 것은 아니다. 동일 답 기증자는 1명, 반대 답은 2명 모두 사용한다. 같은 반복과 B에서 각 기증자가 각 비교에 같은 비율로 들어간다. 정오와 기증자 분류는 학습을 마친 뒤 분석한다.

cases.csv의 initial과 trained는 평균 활성 세포 수, before와 after는 다른 A와의 거리에서 같은 A와의 거리를 뺀 값, change는 학습 전후 차이다. replay는 판정 일치율, same과 opposite는 원래 답 정답률, donor는 반대 답을 가진 기증자의 답이 이긴 비율이다. audit.py는 10,240행의 거리 계산을 비트별 빈도로 교차 검산한다. extra.py는 사후 분석이다.
