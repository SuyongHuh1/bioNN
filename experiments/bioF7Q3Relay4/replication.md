# 독립 반복 계획

첫 16시드에서 I=16.797 [2.567,31.027]로 5 초과 미결이었다. F10과 F00이 모두 침묵해 I가 11−01과 같았다. 첫 표본은 그대로 미결로 두고 합치지 않는다. 같은 8표를 6회씩 새 48시드 384000~384047에 배정한다. 실행 파일, 주가설, 판정 경계, 구간, 보조 대조는 원래 등록과 같다. 이 반복으로 시드 변동만 더 확인하며 다른 과제로의 일반화를 주장하지 않는다. 이번 반복으로 종료한다.

첫 실행 폴더에서 다음을 실행한다.

```bash
mkdir repeat
cp run repeat/
sed 's/\*2$/*6/;s/383/384/g' collect.py > repeat/collect.py
sed 's/383000,383016/384000,384048/;s/==240/==720/;s/==16/==48/' analysis.py > repeat/analysis.py
cd repeat
python3 collect.py
python3 analysis.py > summary.txt
```

저장소의 repeat.csv는 repeat/cases.csv, repeat.txt는 repeat/summary.txt이다.
