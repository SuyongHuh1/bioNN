# D6~9 재생 안내

[실행 전 계획](plan.md)과 [구현](run.cpp)을 함께 본다. 5a2f9e4의 D5 실행기를 바탕으로 했다. 첫 빌드에서 중복된 후보 부족 분기가 아직 정의되지 않은 mode를 참조해 컴파일에 실패했다. 앞 분기에서 이미 처리해 도달하지 않는 해당 행을 삭제했다. 개발 84000~84001에서 dup16, div16의 반전별 결과 8행을 D5 보관 자료와 대조했다. 진단을 더한 뒤에도 128회 경로까지 바이트 일치했다.

## 회로 재실행

저장소의 이 폴더에서 Linux, GNU g++ 14.2 C++17, Python 3.10 이상, GNU coreutils 및 xargs가 필요하다. 이전 실험의 이름이나 결과를 덮어쓰지 않도록 옆에 임시 사본을 생성한다. ../bioE0/net.h가 필요하다. shell 명령은 bash에서 실행한다.

~~~bash
set -euo pipefail
w=$(mktemp -d ../D6repeatXXXXXXXX)
cp run.cpp case.inc launch.sh ref.csv analysis.py audit.py case.py "$w/"
(cd "$w" && bash launch.sh)
diff hashes.txt "$w/hashes.txt"
(cd "$w" && python3 analysis.py >summary.txt && python3 audit.py && python3 case.py >case.txt)
for f in summary.txt case.txt groups.csv; do diff "$w/$f" "$f"; done
~~~

## 보관 자료만 검산

~~~bash
set -euo pipefail
w=$(mktemp -d)
cp analysis.py audit.py case.py sample.csv hashes.txt "$w/"
base64 -d raw.tar.xz.b64 | tar -xJ -C "$w"
(cd "$w" && sha256sum -c hashes.txt && python3 analysis.py >summary.txt && python3 audit.py && python3 case.py >case.txt)
for f in summary.txt case.txt groups.csv; do diff "$w/$f" "$f"; done
~~~

## 자료 구조와 가정

- raw 파일 이름은 두 연속 시드 중 첫 번호다. 구조 코드는 0 유지, 양수 교차, 음수 내부 재배선이며 절댓값은 변경 슬롯 수다. 송신자는 자기 자신과 교체 당시 이미 입력인 세포를 뺀 뒤 같은 부호에서 고른다. 이미 처리한 슬롯의 원 송신자가 나중 슬롯에 다시 올 수 있다. 지연은 슬롯에 고정한다. 내부 대조도 원래 국소 범위를 넘어 256세포 전체를 후보로 쓴다. T0는 시작 구조이며 최종 배선은 T0에서 달라진다. 교차/내부 모두 동일 복제 출발에서도 양쪽에 독립 재배선이 들어간다.
- R은 seed,구조,rev,초기화,초기 A·직후 A·직전 B·최종 A·최종 B 정오 마스크,각 과제 수정수,느린 선 수(0),영역별 최종 A 두 값·B 두 값,초기 상수,직후 A 점수 네 값,128회 B 제시 후 A 정오를 기록한다. 이후 행은 seed,구조,초기화,rev 순이다.
- S는 시점(0,64,128,256), A/B 활동 교집합과 합집합 크기, 두 영역 활동의 같은 위치 교집합과 합집합 크기, A의 구별된 내부 패턴 수, 8행 중 영역 답이 다른 수다. 각 경험의 네 입력에서 한 번이라도 발화한 세포×틱을 사용한다. 두 영역끼리는 A·B 총 여덟 입력을 합쳐 영역 내 인덱스를 대응시킨다. 독립 생성에서는 같은 번호가 기능적으로 동등하다는 보장이 없다.
- E는 수정 허용 선 수, 전체·각 과제 첫 64회·각 과제 마지막 64회 순으로 A/B 수정 집합 교집합·합집합 크기다. 반복 수정도 한 선으로 센다. 전후반에는 각각 A와 B의 같은 길이 구간을 비교했다.
- G는 B 제시 위치(0 시작), 이어서 태그와 A 4행 B 4행의 정답 대조 전 점수다. −1 전체, −2 직전, 0 이상 개별 선, −3·−4 각 영역 수신 선 묶음. events.csv에서 onlyU는 무손실 B 개선이 단독으로는 없었음, missedU는 단독 변화량을 원점에 더해도 U가 안 됨, needBothAreas는 양쪽에 걸친 U 중 어느 한 영역 묶음만 적용하면 둘 다 U 실패를 뜻한다. 뒤 지표는 모든 부분집합에 대한 필요성 검사가 아니다. 점수 동점은 0이다.
- P는 시점, A64 마스크, 선 번호와 반전 뒤 A 마스크다. 앞 절반은 A64에서 B 첫 입력의 역신호가 큰 순서, 나머지는 같은 수의 균등 무작위 선이다. 두 표본 간 중복은 허용한다. 현재 회로가 이 진단에 쓰인 미래 B 입력이나 채점값을 학습에 사용하지 않는다. 역신호 순위 선택도 진단 전용이다.
- sample.csv의 X는 84030 부분집합 비트 마스크 다음 각 행의 첫째·둘째 영역 점수와 최초 내부·출력 비가산 발화 위치(512×틱+세포 번호)다. 최초 위치는 전체 일곱 선에서만 해석하며 −1은 미검출이다. 최소 부분집합에서의 최초 위치를 뜻하지 않는다.
- metrics.csv와 events.csv는 로컬 재집계 산출물이다. groups.csv의 비율은 %이고 perfect는 전체 정답률이 아닌 8/8 실행 비율이다. 각 열은 결측을 제외한 경로 평균이다. summary.txt의 구간은 계획대로 시드 내 평균 후 시드 등가중이다. 각 줄은 유효 시드 수, 비영 시드 수, 평균, 하한, 상한, 판정 순이다. dAct는 최종−초기, dEdit는 후반−전반, dRisk와 dRandom은 각각 동일 교란의 A128−A64 차이, extra는 dRisk−dRandom이다. 64시드의 희소 사건은 근사 구간에 특히 주의한다.
