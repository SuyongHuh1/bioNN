# 재현과 원자료

cbbf615 기준 형제 폴더 bioF7Q3Base1, bioF7Q3Relay4, bioF7Q3Relay6, bioF7S1을 사용한다. g++ 14.2와 Python 3 표준 라이브러리로 실행했다. 컴파일러와 CPU가 다르면 수치 차이가 생길 수 있다. 이 폴더에서 실행한다.

```bash
set -e
tmp=$(mktemp -d)
for n in bioF7Q3Base1 bioF7Q3Relay4 bioF7Q3Relay6 bioF7S1; do ln -s "$(realpath ../$n)" "$tmp/$n"; done
mkdir "$tmp/work"
cp *.py controls.hpp "$tmp/work/"
cat Q.part.a{a,b,c,d,e} > "$tmp/Q.txt"
cat R.part.a{a,b,c,d} > "$tmp/R.txt"
cp lag.txt group.txt combined.txt "$tmp/"
cd "$tmp/work"
python3 prepare.py
g++ -O3 -march=native -ffast-math -std=c++17 main.cpp -o Q
g++ -O3 -march=native -ffast-math -std=c++17 -DRBRANCH main.cpp -o R
python3 check.py
python3 collect.py Q
python3 collect.py R
python3 lag.py
python3 analysis.py > summary.txt
python3 group.py
python3 group-analysis.py > combined.txt
for f in Q.txt R.txt lag.txt group.txt combined.txt; do cmp "$f" "../$f"; done
```

- prepare.py는 Relay6의 코드에 개입을 넣는다. R19는 먼저 시드별 배수 목록을 임시 bin 파일에 쓰고 이후 RO·RT·RM이 읽는다. 원순서 재생에서는 발화마다 배수와 전체 길이가 맞는지 확인한다. check.py는 385000에서 Relay6의 Q, QP(3간격), R19(100틱)를 대조한다. Q의 원형과 QP는 수치 재현을 위해 기존 식을 그대로 쓴다.
- 자료 머리는 시드, 앞의 0을 포함한 XOR 표, 조건이다. stats는 훈련 발화 수, 계산한 평균 배수, 실제 적용 평균 배수, 원래 목록 길이 초과 비율, 다른 세포와 동시에 발화한 비율(RG는 같은 채널 내), 틱별 적용 전후 배수 합 차이의 절댓값 최댓값이다. RM은 목록을 돌지 않고 평균을 쓴다. RI와 RG에서는 합을 보존하며 RG는 채널별 합도 코드에서 검산한다.
- 이후 행은 경험 시작 간격, 회차, 제시 순서의 16판정(1 정답, 0 반대 답, s 침묵, t 발화 동률), 판독창 밖과 안의 결과군 총발화 수, 회차 종료 시 결과군 평균 적응값이다. 표의 outside·inside는 문항당 발화 수다. 정답 비교는 판독용으로만 사용했다.
- 각 경험은 A 0~2, B 18~20, 훈련 결과 27~29틱이다. 제시 순서 난수는 훈련 seed+714, 시험 seed+1414다. 훈련 120회차, 연속 인출 40회차 중 31~40회차를 집계했다. 각 간격의 시작 상태는 학습 직후 사본이다. 창은 23~32틱이다. 간격이 달라지면 소비되는 잡음열도 달라진다.
- 시드 평균 ±4.5 표준오차는 8표에 조건부인 기술 구간이다. 대비에서 yes는 구간 하한이 5%p 초과, no는 상한이 5%p 이하, ?는 미결이다. QL·QD 후보 자체의 hit, wrong, out에는 각각 60% 초과, 20% 미만, 문항당 1 미만 기준을 썼다. 시드가 독립 단위다.
