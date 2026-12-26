# Q3Base1X 재현

부모 폴더에 [bioF7Q3Base1](../bioF7Q3Base1/)의 model.hpp, tasks.hpp, probe.hpp가 필요하다(70a7684). GCC 14.2.0, Python 3.12.16. 원자료를 그대로 둔 채 python3 audit.py | diff - joint.md 로 두 표와 사후 집계를 검산한다. 원본 재실행은 같은 상대 경로의 빈 복사본에서 소스만 가지고 실행한다.

```bash
g++ -std=c++17 -O3 -march=native -ffast-math run.cpp -o run
python3 measure.py
python3 split.py
python3 analysis.py
python3 prepare.py
g++ -std=c++17 -O3 -march=native -ffast-math local.cpp -o local
python3 local.py
python3 results.py
```

CSV는 새로만 생성한다. 첫 실행의 cases.csv는 split.py로 [정방향](cases0.csv)과 [역방향](cases1.csv)으로 나눠 보관했다. prepare.py는 기존 헤더를 build로 복사하며 가중치 갱신 한 줄만 분기한다. 같은 시드 안에서 초기 배선, 분할과 난수를 공유한다. 훈련량이 다른 F와 O는 제시열 자체가 같지 않다. 열 table은 A 우선 16자리 정방향 정답 문자열이다. 앞의 0을 보존한다. A 세포 0~191, B 192~383, 결과 384~479, 기타 480~579. 입력 기준 시간은 0,7틱이고 결과는 16틱이다. 12~21틱 판독, 복제 후 50틱 휴지, 16조합 × 5반복이다. bits, fwd, rev는 반복 우선 1 정답, 0 반대, t 발화 동률, s 침묵이다. 독립 단위는 시드다.

## 첫 실험
네 자리 숫자는 전체 가중치, 입력·결과·나머지 적응 문턱 순서다. 0은 F, 1은 O다. 이식 행의 첫 글자는 수신 망이며 direct는 입력→결과, rest는 그 여집합, ii는 입력→입력, into는 결과 수신 전체, out은 결과 송신 전체다. 표에서 역방향 열을 제외한 값은 정방향이다. first와 second는 각 자극의 세 틱 안에 해당 채널 48세포가 낸 발화 수다. weight는 직접 세기 합이다. a,b,other는 판독 창에 해당 출처에서 각 결과 세포로 온 누적 흥분량의 세포·시험 평균이다. 지연과 발화 이력으로 복원하고 최고 여유 세포에서 실제 전류와 일치함을 확인한다. overlap은 같은 틱 같은 세포에서 두 직접 입력의 작은 값 누적이다. margin은 판독 창 전체 결과 세포 중 최대 발화 직전 전위 빼기 문턱이고 threshold,fast는 그때의 문턱과 빠른 억제다. 세 값은 시험별로 구한 뒤 평균한다. 단일 시점으로 과거 억제를 배제할 수 없다.

## 추가 실험
[지연별 세기](mass.csv)와 [채점 기록](scores.csv). A1~A19와 B1~B19는 송신 지연별 직접 가중치 합이다. F용은 A14~18 및 B7~11, 역순용은 반대로 잡았다. ρ는 흔적이 0일 때의 약화 배수이며 발화 후 별도의 출력 약화는 유지한다. gain은 결과 무리만 시험 중 증폭하는 진단으로 rho=1의 O에 한한다. 추가 실험은 임시 상태까지 보존한 훈련본을 복제했다. 모든 결과는 경험한 조합의 재생이다. 새 규칙이 쓰는 신호는 발화, 도착 흔적과 자기 가중치뿐이다. 지연 설계, 무리 지정, 억제와 목표 활동량은 Base1과 같이 남아 있다.
