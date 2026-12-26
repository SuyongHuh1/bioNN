# 사용법과 재현

## 새 기능을 추가하는 인터페이스
C++17에서 model.hpp 한 파일이면 회로를 쓸 수 있다. 입력 비트 i는 i번째 48세포 채널을 한 틱 자극한다. 이 실험에서는 0~9를 쓴다. 시간표와 판독은 호출자가 담당한다. 회로의 입력은 외부 자극, 학습 활성 여부뿐이다. 훈련 도중 정답 검사나 전역 오차는 전달하지 않는다. 학습 플래그는 훈련 내내 참이고 동결 시험에서만 거짓이다. 적응 문턱은 시험에서도 변한다.

```cpp
#include "model.hpp"
int main() {
    base1::Circuit circuit(375000);  // 기본 간격 37
    auto state = circuit.initial;
    std::vector<int> fired;
    circuit.step(state, 1u << 0, true, fired);
    auto copy = state;
    circuit.step(copy, 0u, false, fired);
}
```

한 틱마다 발화 목록을 새로 채운다. 연속 경험은 같은 state를 재사용한다. 동일 배선에서 가중치와 적응 문턱만 남기려면 initial을 복사한 뒤 w와 adapt를 덮어쓴다. 복제 실험은 난수 상태를 별도 고정한다. 활동 이동평균이 기준을 넘으면 Burst 예외가 난다. 고정 모델에서 새 기능을 평가할 때는 회로 대신 과제와 검사 코드를 바꾼다. 회로 규칙 자체를 고칠 때는 새 실험 폴더로 분기한다.

## 코드와 실행
GCC 14.2.0, Python 3.12.16. 원자료 폴더에서는 make check로 재집계한다. 재실행은 빈 폴더에 Makefile과 cpp, hpp, py 파일만 복사한 후 아래 순서로 한다. measure.py, more.py는 CSV가 이미 있으면 중단한다. 예시 출력은 같은 이름을 쓰므로 원본 폴더에서 실행하지 않는다.

```bash
make
./replay > replay.txt
python3 measure.py
python3 analysis.py > summary.md
python3 more.py
python3 compare.py > more.md
TRIAL=1 ./run 375000 one 0110011010011001 > example.txt
make check
```

재생은 [Q3T4 원자료](../bioF7Q3T4/cases.csv) 시드 374000 c37P의 기본 창 정오열, 활성 세포 수, 자기·타 조합 반응 수를 대조했다. 동일한 모든 내부 상태를 보증하지 않는다. CPU와 컴파일러에 따라 부동소수점과 난수열이 달라질 수 있다. 첫 추가 실험 호출은 측정 전 파이썬 가져오기 오류가 나서 목록을 직접 생성하도록 고쳤다. observer.hpp는 run.cpp에서 main 전까지를 그대로 잘라 공유하는 파일로 audit.py에서 일치를 검산한다.

## 원자료 읽기
- cases.csv의 one, core, edge는 간격 1, 37, 연결별 무작위다. reverse는 역순 단독, joint는 두 순서 혼합, chain은 두 과정 학습이다. table은 A 우선 16개 조합의 정방향 결과로 앞자리 0도 보존한다. chain은 이 표를 쓰지 않는다. bits는 5반복 × 16조합, 1 정답 0 반대 답 t 동률 s 침묵이다. chain은 5반복 × 2과정에서 첫 전이를 기록하고 path에 네 번의 전이를 이어 적는다. chain은 첫 장면 3틱만 제시한다.
- base는 원상태, half와 gain은 동결 시험에서만 두 결과 무리의 빠른 억제 절반 또는 흥분 도착량 1.1배다. quiet는 가중치와 적응 문턱, weights는 가중치만, adapt는 적응 문턱만 남기며 나머지는 초기화한다. 고정 망과 지연은 항상 유지한다. dead는 폭주 중단이다.
- base에서만 침묵한 시험마다 12~21틱 전체 결과 세포 중 문턱에 가장 가까웠던 순간을 찾는다. close는 부족분이 0.1351 미만인 횟수다. gap, exc, fast, both는 해당 순간의 부족분, 흥분, 빠른 억제, A와 B 경로 도착량 중 작은 값의 합이다. A·B는 해당 입력을 받는 세포가 보낸 신호이며 외부 자극만의 인과 효과는 아니다. 나머지 조건의 0은 미측정이다.
- trace.csv는 첫 침묵 예시의 시간별 결과 채널 최대 여유 세포다. prev는 누설 후 전위, exc와 fast는 흥분과 억제, voltage는 잡음·하한 적용 뒤 전위, threshold는 느린 억제 slow와 피로·적응을 더한 문턱, spikes는 무리의 발화 수다. edges.csv는 해당 세포에 도착한 기여가 0이 아닌 연결의 발신 시점과 세기다. 다른 사례는 TRIAL을 0~79로 지정해 재생한다. 관찰 세포는 틱마다 다를 수 있다.
- more.csv는 추가 계획의 다섯 조건이다. fwd와 rev는 해당 방향의 판독 기록이며 input, output은 개입 전 학습 직후의 적응 문턱 보정값 평균이다. perm은 각 무리 안에서 섞고 avg는 무리 평균으로 바꾼다. 둘 다 외부 진단이다. 표본 단위는 시드로, 구간은 사전등록한 기술 구간이다.
