# 재현 및 해석

기준 58fe3b5의 형제 폴더 bioF7S2, bioF7S3이 필요하다. 모델을 직접 고치지 않고 prepare.py가 S3의 model.hpp와 run.cpp를 읽어 별도 사본을 만든다. Python 3 표준 라이브러리와 g++ 14.2 사용. CPU와 컴파일러가 다르면 수치가 달라질 수 있다. 이 폴더에서 시작한다.

```bash
set -e
tmp=$(mktemp -d)
for n in bioF7S2 bioF7S3; do ln -s "$(realpath ../$n)" "$tmp/$n"; done
mkdir "$tmp/work"
cp *.py tail.inc "$tmp/work/"
cp raw.csv protect.csv "$tmp/"
cd "$tmp/work"
python3 audit_s2.py
python3 prepare.py
g++ -std=c++17 -O3 -march=native -ffast-math study.cpp -o study
python3 collect.py
python3 check.py
python3 analysis.py
python3 protect.py
python3 protect-analysis.py
cmp raw.csv ../raw.csv
cmp protect.csv ../protect.csv
```

- [S2 검산](audit.txt)은 S2의 seeds.csv에서 2,832개 정답 횟수를 가져와 4자리 비율로 바꾼 뒤 원래 분석의 16개 판정만 재계산한다. 침묵, 보조 과제, 세포 유사도는 이 집계로 복원할 수 없다. 별도 로컬 부분 실행에서는 비교 가능한 274개 정답 횟수가 모두 일치했다.
- [기준 코드 확인](check.txt)은 두 시드에서 S3의 원본 run.cpp와 개입 없는 연구 코드의 정답·침묵 횟수를 주 시험과 연속 시험에서 대조한 것이다. S3에서 공개한 시드 460000의 event G=14 H·Q 정답 횟수도 비교했다.
- 채널은 22개, 채널당 48세포다. 사건 시작은 0,14,21,30틱, 각 3틱이다. 시험에서는 마지막 자극을 제외하고 26~35틱의 두 결과 채널 발화를 센다. 상태 복사 시험은 매 문항 학습 직후 상태로 돌아가고, 연속 시험은 같은 과제 안에서 상태를 이어 간다. 문제 사이 50틱 대기한다. 시험 상태는 어느 경우에도 훈련으로 복귀하지 않는다.
- raw.csv는 머리 없는 행이다. 첫 두 필드는 시드와 회로(R, E, RG, EG)다. stats 행은 이어서 훈련 발화 수, 평균 배수, 교환 대상 비율이다. 일반 행은 가지(T, X, N), 추가 회차, 과제(W, H, Q), 연속 여부(0/1), 시험 수, 정답, 오답, 침묵, 동률 순이다. W는 기존 24조합, H는 보류한 8조합, Q는 첫 자극으로 길을 구분하는 두 과정이다. X의 0회차 H도 뒤집힌 목표로 채점한다. N은 H만 학습한 대조다. G는 훈련 중 매 틱 같은 채널에서 동시에 발화한 세포가 둘 이상이면 내부 예상에 따른 강화 배수를 순환 교환했다. 합은 보존하나 실제 수정량과 궤적은 달라진다.
- protect.csv는 E 전용으로 회로 필드를 생략한다. rate 행의 세 항목은 해당 추가 구간의 발화 수, 계산한 평균 e, 송신 약화에 적용한 평균 배수다. T0는 공통 시작점이다. U는 무개입, A는 발화별, M은 해당 시드·가지에서 A의 평균을 일괄 적용한다. 예측의 정오를 직접 재지 않는다.
- [주 분석](summary.txt)의 S는 정답률에서 반대 답 승률을 뺀 값이다. 구간은 시드별 평균 ±4.5 표준오차로 기술 구간이다. yes는 하한이 기준 초과, no는 상한이 기준 이하, ?는 미결이다. 16시드에서 같은 문제 형태를 사용했다. 40회차 보조에서 별도 문항을 독립 표본으로 세지 않았다.
