# 재현

bioF7Q3Relay8과 bioF7S3이 형제 디렉터리인 저장소 사본에서 이 폴더로 들어간다. Python 3 표준 라이브러리와 g++ 14.2, 8개 작업을 사용했다. run.py가 Relay8의 prepare.py로 파생 파일을 다시 만든다. 원본 보존을 위해 새 체크아웃을 권한다. 컴파일러와 CPU에 따라 차이가 날 수 있다.

```bash
set -e
python3 run.py
python3 analyze.py | diff - summary.txt
python3 extra.py
python3 extra_analysis.py | diff - extra_summary.txt
```

시드 486000~486015, E 설정, 120회차 혼합 학습, T만 사용한다. [Relay8 조건](../bioF7Q3Relay8/methods.md)과 동일하다. 초기 200틱 예열 뒤 0,14,21,30틱에 A,g,B,Y를 각 3틱 제시한다. Y는 g와 B 속성의 XOR이다. 인출에서는 Y 자극을 생략한다. Q는 별도 채널을 쓴다. HR=0이라 적응 문턱의 ad 변화는 없고 피로 fa와 억제는 유지된다.

- early와 late는 H 각 5회와 40회 상태다. cut은 시험 직전 지정 가중치 0, old는 같은 위치의 5회 값을 복사한다. AB는 A→B, AY는 A→Y, Both는 두 경로, Shared는 g→B와 B→Y와 g→Y, All은 모든 흥분성 가중치다. earlyCut은 5회 Both 차단이다. 이미 전달 중인 신호는 편집하지 않는다. 시험 전 50틱 휴식한다.
- relearn은 40회 직후 W 각 한 번을 무작위 순서로 재제시한다. rest는 학습을 켠 채 같은 시간 무자극, naive는 예열한 초기 회로에 동일 순서와 길이로 W 각 한 번을 제시한다. 같은 난수 시드라도 외부 입력 수가 다르면 난수 소비량이 다르다.
- cont=0은 각 시험을 저장 상태에서 시작한다. cont=1은 과제 내에서만 상태를 잇는다. 시드당 W 96, H 64, Q 60회다. hit와 wrong은 26~35틱 발화 수가 엄격히 더 많은 쪽으로 결정한다. silent는 양쪽 0, tie는 양의 동률이다. correct_first와 wrong_first에는 반대쪽이 끝까지 발화하지 않은 경우도 포함한다. same은 같은 틱 최초 발화, both는 양쪽 모두 발화다. 마지막 두 열은 오답 중 먼저 발화한 쪽별 횟수다.
- 보충은 cont=0의 W와 H만 쓴다. noWrongI와 noRightI는 26틱부터 각각 오답 또는 정답 세포에서 억제 세포로 가는 연결을 0으로 만든다. 발화는 그대로 채점하며 매 문항 연결을 복구한다. 과거에 이미 유발된 억제는 남는다. up과 down은 각각 5회보다 증가 또는 감소한 A→B 가중치만 복원한다. joint는 AB와 Shared를 복원한다. wrong_only는 오답만 발화, both_wrong_first_wrong은 양쪽 발화 중 오답 선행 및 최종 오답, fix와 lost는 같은 시험의 late 대비 정답 전환과 정답 상실 횟수다.
- csv는 횟수, 요약은 시드 평균 백분율과 짝차(%p)다. 구간은 평균 ±4.5 표준오차다. 시드가 분석 단위다. 여러 조작의 효과를 합산해 기여율로 해석하지 않는다.
