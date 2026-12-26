# 재현
GCC 14.2.0, Python 3.12.16. 원자료를 덮어쓰지 않도록 새 작업 폴더에 run.cpp, Q3_arms.json, measure.py, analysis.py, audit.py, A.md~D.md만 복사한다.

```bash
g++ -std=c++17 -O3 -march=native -ffast-math run.cpp -o run
for p in A B C D; do python3 measure.py "$p" || exit 1; done
python3 analysis.py
python3 audit.py
```

measure.py는 기존 CSV가 있으면 중지한다. JOBS 환경변수로 병렬 수 조정(기본 8). 아키텍처와 표준 라이브러리 차이로 난수와 부동소수점이 달라질 수 있다. audit.py만 기존 폴더에서 실행하면 시뮬레이션 없이 커밋된 CSV와 표를 확인한다.

CSV 한 행은 조건과 시드, 학습 단계와 검사 묶음 하나다. stage 0은 첫 학습 직후(섞기는 전체 종료), 1은 순차의 두 번째 학습 직후다. group −1은 전체, 0은 앞, 1은 뒤 묶음이다. acc, silent, tie는 %, tie에 침묵 포함. rate는 훈련 중 틱당 흥분성 세포당 발화 수다. active는 한 조합 이상에서 5회 시험 합계 5발 이상 낸 결과 세포 수, own과 other는 그 세포당 자기와 다른 결과 조합 수다(없으면 0). bits는 반복 우선, 그 안에서 조합 번호 순 정오다. dead는 폭주로 중단한 여부다. 이후 미측정 행은 정확도만 0으로 벌점 처리하며 나머지는 빈칸으로 둔다. 표에서 C의 조건 뒤 숫자 둘은 stage와 group이다.

단위는 시드다. 정오 비트 수를 독립 표본 수로 간주하지 않는다. 짝차 구간은 사전등록의 기술 구간이며 여러 검정의 가족별 오류율을 보장하지 않는다. 0~100을 벗어나는 구간도 그대로 표시한다. CSV의 비트는 정오만 기록하므로 동률인 항목의 번호나 개별 세포 신원을 역추적하지 못한다. C의 처음/끝 전이는 두 시점 비교이며 도중에 끊기지 않았는지 알 수 없다.
