# 처음부터 국소학습한 과정 기억 재현

2027-01-02 · [계획](plan.md) · [관측 순서 검산](validation.md) · [추가 검산 계획](control-plan.md) · [주 결과](results.md)

기준 74f4a38. 본 시험 b531ba6 → eb45a77 → 8aa2f7e → e2a9c99, 추가 검산 53aa0f2 → beffdab. Linux x86-64, g++ 14.2.0, C++17 -O3 -DDIM=48, Python 3.12.16, numpy 2.3.5, pandas 2.2.3, GNU coreutils. 확인 시드는 각 시험 128개, 개발은 각 4개다. 실행 파일은 부모 폴더에 쓰지 않는다.

저장소 루트에서 실행한다.

```bash
set -eu
cd experiments/bioF7Q3Collective/process/trace/local
b=$(mktemp -d)
python3 build.py "$b"
g++ -O2 -std=c++17 -DDIM=48 -I"$b" check.cpp -o "$b/check"
"$b/check"
for mode in dev old test; do python3 run.py "$b" "$mode" "$b/out"; done
python3 control.py "$b" "$b/out"
OPENBLAS_NUM_THREADS=1 python3 stats.py "$b/out"
cmp out/hashes.txt "$b/out/hashes.txt"
cmp out/control-hashes.txt "$b/out/control-hashes.txt"
(cd "$b/out" && sha256sum -c hashes.txt && sha256sum -c control-hashes.txt)
```

- [생성기](build.py)는 기존 [세포](../../../archive/core.hpp), [Analog](../../../cells/analog/analog.cpp), [읽기](../allocation/test.cpp), [배선](../split/build.py), [폭 설정](../capacity/build.py), [학습 진행](../capacity/run.cpp)에서 필요한 부분만 가져온다. 기존 release의 net.hpp 및 scaled.hpp 해시를 검사한다. O,D,K 전용과 [국소 규칙](contacts.hpp) 전용을 별도로 컴파일한다. 후자에는 기존 역전파·휴식·교사 경쟁 갱신 진입점이 없다. [check.cpp](check.cpp)는 출력과 관측 교란 시 U 독립성, W와 c의 개별 단자, R의 경쟁자·다른 특징에 대한 독립성을 개발 시드에서 점검한다.
- [실행기](study.cpp)는 [원형](../release/release.cpp)의 과제, 초기 경험, 전하·예측·후속 검사와 [되먹임](../release/loop.cpp)의 명령 생성과 재입력을 사용한다. G는 상위 계산에 관여하지 않으므로 변화가 없는 예시의 입력·전하를 모의실험에서 재사용한다. 훈련 후 양방향·제거·교환 회로의 U,W,c와 다른 출력 연결이 같은지, 해당 훈련 과정을 다시 실행했을 때 동일한 상태가 나오는지 단언문으로 검사한다. 물리적 장치의 이력 버퍼 또는 계산 절감으로 계산하지 않는다.
- [실행](run.py)은 네 시드 단위로 최대 여덟 작업을 병렬 처리하고 순서대로 합친다. [기존 시드 검사](verify.py)는 이전에 저장한 시드별 값을 허용한 출력 반올림 내에서 대조한다. [추가 검산](control.py)은 별도 바이너리에 직접 접점 비활성 조건과 [수식 검산](diagnostic.hpp)을 넣는다. [통계](stats.py)는 시드 쌍 단위로 10,000회, 난수 20270111을 고정한다. 실험군과 무관하게 같은 시드 순번을 뽑는다. 각 조건별 95% 구간이고 다중비교 보정은 없다. 짧은 이진 결과의 하한은 Wilson과 백분위 중 작은 값이다. 긴 시험은 한 시드의 명령열 평균을 재표집하므로 모든 시드가 같으면 구간이 점으로 줄어든다.
- [원자료 해시](out/hashes.txt)와 [추가 자료 해시](out/control-hashes.txt)에 대형 CSV를 포함한다. 원자료는 위 명령으로 다시 만든다. dev 484행, old 2,816행, test 15,488행, control 5,632행, six 384행이다. 이 행들은 독립 표본 수가 아니다. 컴파일러·수치 환경에 따라 원자료 해시가 다를 수 있다.

## 열 정의

- arm은 계획의 학습 조건이다. prior=S는 단일 합류 시험, N/A/B는 별도 긴 시험의 대응이다. d는 공통 단계 수, age=0은 이상 조건, 1은 초기 학습 완료 후 또는 G 변경 후 U,W,R에 추가한 기존 10초 스냅샷이다. 훈련과 직접 접점·편향은 이상적이다.
- W0, Wrest, W는 20개 전이에서 초기 관측 직후, 휴식 직후, 정리까지 끝난 뒤 직접 접점 없이 W로만 낸 정답 비율이다. Brest는 직접 접점을 지우기 전 휴식 직후 기저 응답, base는 최종 기저 응답, direct는 마지막 직접 접점 사용률, step과 all20은 전하 0에서 최종 회로로 한 단계씩 시험한 평균과 전부 정답 여부다. u2는 사용한 네 U행의 제곱노름 평균이다.
- pre는 두 경로의 실제 합류 전까지 전부 성공, F는 두 분기와 모든 후속 연산 동시 완주, XF는 전하 교환 후 반대 답으로 완주, ZF는 제거 후 정상 완주다. 개입 위치는 짧은 시험의 인출 직전, 긴 시험의 공통 구간 중간이다. PF/YF는 긴 시험의 재입력 생략/고정이다. opposite는 개입 없이 반대 답으로 완주, priorG는 기존 G 완주, hit는 분기까지 개별 성공, end는 개별 끝값, dz는 실제 두 전하의 거리다. trainOK는 긴 G의 학습 접두부 동시 완주 여부다.
- I는 한쪽만 6회, R은 양쪽 각 640회 새 학습 후 G 양방향과 F 보존을 동시에 요구한다. XI,XR은 쓰기 직전 전하 교환 후 반대 결과, ZI,ZR은 쓰기 전하 제거 후 정상 결과다. legacyI와 legacyXI는 원답 G의 사전 성공 요구를 뺀 비교용이다. changed,held는 한쪽 6회 뒤 바꿀 쪽과 지킬 쪽 완주율이고 Ionly,Ronly는 F 판정을 빼고 G만 평가한다. G 인출 전하 제거의 양쪽 동시 성공이 없는지도 코드가 검사한다. 긴 31단계 G는 평가하지 않았다. 짧은 시험의 PF,YF, 긴 시험의 첫 수정량 등 해당 없는 수치는 0으로 적는다.
- self,cross,gain,error는 짧은 첫 수정에서 자기와 상대의 새 답−원답 점수 변화, 차이, 해당하는 국소 델타 항의 이론 오차다. maxFactor는 진단 전용 최대 학습률×확장 특징 제곱노름이다. 계측값은 갱신에 사용하지 않는다. 오차 복제본의 학습 통계는 오차 전 수치다.
- out의 means 파일은 조건 평균, base 파일은 20개 동시 성공 하한과 최댓값, gates 파일은 F,I,R 각각의 판정이다. deltaO는 원형과의 대응 차이, lowDeltaO는 그 하한, cutDiffLow는 해당 전하 제거와의 차이 하한이다. test-O/L/S와 old-O/L은 짧은 시험 0/1, 긴 F는 8개 중 성공 수, 긴 I/R은 7개 중 성공 수다. six의 self,other는 여섯 번째 변경 후 각각의 점수 차, positive는 양수 비율, min_other는 상대 경로 최솟값, error는 수식과의 최대 절대 오차다.
