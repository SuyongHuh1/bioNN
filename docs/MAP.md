# 실험 지도 · 무엇이 최신이고, 무엇을 합치고, 무엇이 끝났나

> **현재 연구 계획 · 2026-12-27** — [전체 우선순위와 판정 기준](ROADMAP.md) · [다음 작업 · L18 재현과 선택 효과 검증](VALIDATION.md)
>
> Q3-Core v1은 시간 기억 기준으로 유지한다. 아래의 본줄기·최신·다음 작업 표기는 각 기록 작성 당시 기준이다.

---

2026-12-26, 커밋 519a1d0 기준. 처음 보는 사람은 1절과 2절만 읽으면 된다. 실험의 목적과 수치는 [05 종합](05-LOCAL-LEARNING.md)과 각 폴더의 README가 기준이다.

**폴더 이름의 알파벳은 모델의 이름이 아니다.** L에는 서로 다른 회로 둘이 섞여 있고, E는 모델이 아니라 N 계열을 재는 테스트다. 그래서 여기서는 회로로 나누고 E는 따로 둔다.

## 1. 지금 어디까지 왔나

> **방향 점검(2026-12-26).** N2부터 사람이 넣은 조건과 지정이 많다는 사용자의 지적에 따라 모두 갈라 적었다. 무엇이 기교이고 무엇을 할지는 [07 저절로 되는 것과 시킨 것](07-NATURAL.md). **사용자의 결정으로 본줄기를 가(N)에서 라(R)로 옮긴다.** N은 T3에서 멈추고, 어떤 효과가 있으면 풀리는지 알려 주는 정답지로 둔다. 2절의 1~3은 N을 이어 갈 때의 계획이라 미룬다.

|회로|하는 일|기준|최신|상태|
|---|---|---|---|---|
|**가. 만남 세포**|되짚는 신호 없이, 세포끼리 겨루며 배움|[N1](../experiments/bioF7N1/)|[N5](../experiments/bioF7N5/)|보관(정답지)|
|**나. 깊은 학습**|신호를 거꾸로 되짚어 안쪽을 고침|[L14](../experiments/bioF7L14/)|[U7](../experiments/bioF7U7/), K와 U2의 규칙을 함께 켠 [L18](../experiments/bioF7L18/)|보관|
|**다. 과정 기억**|한 층에서 다음 장면을 잇고 순서와 시간을 담음|[L12](../experiments/bioF7L12/)|[L12](../experiments/bioF7L12/)|원리를 가에 옮길 것|
|**라. 한 무리**|층과 시간 칸 없이 서로 이은 세포가 시간을 가리고 스스로 이어 떠올림|[R2](../experiments/bioF7R2/)|[R5](../experiments/bioF7R5/)|**본줄기**. 조합 세포가 저절로 생기지만 순도가 낮아 답을 방해하는 것이 막힘. [Q1](../experiments/bioF7Q1/)은 같은 문제의 곁가지 탐색|

F7-L 이전의 폴더는 5절에 있다. 회로마다 과제와 크기가 달라, 다른 회로의 정확도끼리 바로 견줄 수 없다.

## 2. 다음에 할 것 (차례대로)

모델은 N 하나로 이어 간다. E는 합치는 대상이 아니다. E에서 효과가 확인된 것만 N의 다음 버전에 옮긴다.

1. **N의 바탕은 N5다**(결과가 나옴. 고정 문턱 없이 N3와 성적이 같다). E4의 테스트에서 살아남은 연결만 N으로 옮긴다. E4가 재는 후보는 셋이다. 안 온 자극을 기다리기(KO), 때 가리기(GATE), 시간 칸 여덟(WIN 8). 옮길 때 확인할 것:
   - 새 연결의 처음 세기가 N3와 N5는 .35, E4의 테스트 조건은 .5다. N3의 개발에서 .5는 both의 처음 보는 조합을 75~78%에서 50~59%로 낮췄다. E3에서는 낮은 세기가 사이에 낀 자극에 불리했다.
   - 듣는 시간 칸이 N3와 N5는 넷, E4의 테스트 조건은 여덟이다.
   - E4는 옆 연결을 끈 N2에서 잰다. 옆 연결이 있는 N3, N5에서도 같은 효과가 나는지는 따로 재야 한다.
2. **다의 원리를 가로.** 코드가 아니라 원리를 옮긴다. 회로가 다르다. 후보는 넘어갈 때의 지친 정도 새기기(L10), 본 만큼만 남는 읽기와 끝 알기(L11), 겪을수록 굳기(L12)다. 까닭: N1은 16장면 과정 24개를 혼자 끝까지 잇는 비율이 5.0%이고, E4의 개발에서는 후보 연결을 켜자 긴 과정의 다음 한 장면이 71%에서 52%로 떨어졌다(시드 하나).
3. **회로 축소(seq S18b)를 가에서 다시 시험.** 가벼움을 다룰 때 한다. 4절에 있다.

**합치지 않는다.** N4(xor를 올리면 both가 떨어짐), L15(연결이 세 배쯤 더 듦), L16과 L17(L18에서 K와 U2를 함께 켠 것보다 나아지지 않음), U7과 N1의 결합([U7](../experiments/bioF7U7/) 6절에서 거둠).

## 3. 회로별 계보

표시: **기준** 견줄 때 쓰는 것 · **진행** 결과를 기다림 · **부품** 뒤 버전에 들어 있음 · **보관** 끝났지만 다시 쓸 수 있음 · **곁가지** 이어 가지 않음 · **진단** 모델이 아니라 원인을 가린 것

### 가. 만남 세포

    N1 ─ (줄임) ─ N2 ─ N3 ─ N4 ─ N5

|번호|무엇|표시|
|---|---|---|
|[N1](../experiments/bioF7N1/)|태어나기, 겨루기, 팔 뻗기로 처음 보는 조합까지. xor 97.2%|**기준**|
|[N2](../experiments/bioF7N2/)|세포 한 종류와 규칙 하나로 줄인 바탕. 처음 보는 조합은 못 맞힘|부품|
|[N3](../experiments/bioF7N3/)|N2에 자극 세포끼리의 옆 연결을 더함. both 91.4, xor 66.8%|부품|
|[N4](../experiments/bioF7N4/)|떠올리기를 겨루기에 맡기면 무너짐. 고른 판은 xor 75.5%, both 66.7%|곁가지|
|[N5](../experiments/bioF7N5/)|N3의 떠올리는 문턱이 스스로 자리를 찾음. both 84.4, xor 66.7%로 손으로 고른 0.4와 같음|**최신**. N3를 대신할 바탕|

N5의 코드는 N4에서 왔지만, 스위치의 기본값은 N3의 것이다.

#### E. 가를 재는 테스트

모델의 버전이 아니다. 같은 N 회로를 다시 쓰므로 N과 겹치는 것이 많다. 번호가 커도 더 나은 모델이라는 뜻이 아니다.

|번호|재는 대상|무엇을 재나|N과 겹치는 곳|
|---|---|---|---|
|[E1](../experiments/bioF7E1/)|N1|U3~U7의 과제를 묶은 시험지로 N1의 성적을 적음|회로는 N1 그대로|
|[E2](../experiments/bioF7E2/)|N1, N2, N3|같은 시드로 견주고, N2에 남은 계산을 하나씩 뺌|N2, N3를 다시 잼. 떠올리는 문턱은 N4와 같은 물음|
|[E3](../experiments/bioF7E3/)|N2|사이에 낀 자극에 무너지는 까닭|회로는 N2에 진단용 손질. 그대로 쓸 수 없음|
|[E4](../experiments/bioF7E4/)|N2|시간을 함께 듣는 연결이 E3의 약점을 고치나 (사전등록만)|회로는 N2에 후보 연결. 살아남으면 N으로 옮김|
|[E5](../experiments/bioF7E5/)|N3|켜진 세포만 되짚어도 옆 연결이 사나. 절반쯤|회로는 N3에 스위치 하나|

### 나. 깊은 학습

    L1 ─ L2 ─ L13 ─ L14 ┬ L16 ┬ L17
                        │     └ K1 ┐
                        └ U1 ┬─────┴ K2
                             └ U2 ─ U3 ─ U4 ─ U5 ─ U6 ─ U7
    L18 = K, U2, 먼저 흐르기를 나란히

|번호|무엇|표시|
|---|---|---|
|[L1](../experiments/bioF7L1/) [L2](../experiments/bioF7L2/) [L13](../experiments/bioF7L13/)|국소 규칙 합치기, 이웃끼리의 경주, 있을 때와 없을 때를 견주어 정하기|부품|
|[L14](../experiments/bioF7L14/)|전체에서 하나를 뽑지 않고 이웃마다 시험. 8단계, 경험 여덟에서 99.4%|**기준** (정답을 받음)|
|[L16](../experiments/bioF7L16/) [L17](../experiments/bioF7L17/)|배우기 전에 먼저 흐르기|곁가지|
|[K1](../experiments/bioF7K1/) [K2](../experiments/bioF7K2/)|자극이 그대로인 동안의 흐름 지키기. K2는 U1의 회로에 K1의 규칙을 넣음|보관|
|[U1](../experiments/bioF7U1/) [U2](../experiments/bioF7U2/)|정답 없이 다음 장면으로 배우기, 평소에 조용한 연결 고르기|부품|
|[L18](../experiments/bioF7L18/)|K와 U2가 함께 든 유일한 코드. 개발 시드 넷의 탐색이라 다시 쓰려면 새 시드로 확인해야 함|보관|
|[U3](../experiments/bioF7U3/) [U4](../experiments/bioF7U4/)|처음 보는 조합의 실패와 까닭(섞임)|진단|
|[U5](../experiments/bioF7U5/) [U6](../experiments/bioF7U6/)|자리 스스로 맡기, 공통 표시 더하기|부품|
|[U7](../experiments/bioF7U7/)|무늬는 비우고 표시만 남겨 자리 되쓰기. K는 들어 있지 않음|보관 (U의 끝)|

### 다. 과정 기억

    seq S15 ─ P1 ─ … ─ P5I ┊ P5J ─ … ─ P5R ─ L3 ─ … ─ L12 ─ L15
                           └ 여기서 새 회로로 바뀜

|번호|무엇|표시|
|---|---|---|
|[P1](../experiments/bioF7P1/) [P2](../experiments/bioF7P2/) [P2C](../experiments/bioF7P2C/) [P3](../experiments/bioF7P3/) [P4](../experiments/bioF7P4/)|다음 자극의 예측으로 순서를 배움. 맥락이 얼마나 가나, 언제 잃나|진단|
|[P5AB](../experiments/bioF7P5AB/) [P5B2](../experiments/bioF7P5B2/) [P5B3](../experiments/bioF7P5B3/) [P5C](../experiments/bioF7P5C/) [P5D](../experiments/bioF7P5D/)|유지와 전환. 바뀐 순간에만 배우기(P5B3)|진단|
|[P5E](../experiments/bioF7P5E/) [P5F](../experiments/bioF7P5F/) [P5G](../experiments/bioF7P5G/) [P5H](../experiments/bioF7P5H/) [P5I](../experiments/bioF7P5I/)|스스로 이어 떠올리기, 굳는 시간, 되켜기, 버팀|진단|
|[P5J](../experiments/bioF7P5J/) [P5K](../experiments/bioF7P5K/) [P5L](../experiments/bioF7P5L/)|이어 켜진 횟수로 쌓기, 겪을수록 느려지는 풀림, 세포의 양보|부품|
|[P5M](../experiments/bioF7P5M/) [P5N](../experiments/bioF7P5N/) [P5O](../experiments/bioF7P5O/)|뒤 무리, 새기기와 불러오기, 시간과 넓이|진단|
|[P5P](../experiments/bioF7P5P/) [P5Q](../experiments/bioF7P5Q/) [P5R](../experiments/bioF7P5R/)|입구도 배우기, 어긋남 규칙|부품|
|[L3](../experiments/bioF7L3/) [L4](../experiments/bioF7L4/) [L5](../experiments/bioF7L5/)|바뀔 때만 잇기, 바뀐 순간 알아채기, 맞은 것 지키기|부품|
|[L6](../experiments/bioF7L6/) [L7](../experiments/bioF7L7/)|직후에 되뇌기, 띄워 외우기|진단|
|[L8](../experiments/bioF7L8/)|한 자극이 쓰는 세포를 줄이면 덜 덮어씀|부품|
|[L9](../experiments/bioF7L9/)|무엇을 내보내야 받는 쪽이 바로 쓰나|부품 (내보내기)|
|[L10](../experiments/bioF7L10/) [L11](../experiments/bioF7L11/)|시간 새기기, 본 만큼만 남는 읽기, 끝 알기|부품|
|[L12](../experiments/bioF7L12/)|겪을수록 굳기. 과정 32개에서 순서 0.4→37.8%|**기준**|
|[L15](../experiments/bioF7L15/)|L12에 오래 남는 활동에서 오는 연결을 더함|곁가지|
|[L19](../experiments/bioF7L19/)|L15의 긴 연결을 갈림길에서만 새김. 늘 새기는 것보다 연결 27% 적고 제 길을 더 잘 고름. 나눠 쓸수록 가벼워지지는 않음|부품|
|[L20](../experiments/bioF7L20/)|갈림 신호를 세포 혼자 아는 것으로 바꿔도 길을 찾음. 연결 한 종류와 규칙 하나로 줄이면 42% 가볍지만 순서를 많이 잃음. L19의 원인 추측은 틀림|진단|

### 라. 한 무리

|번호|무엇|표시|
|---|---|---|
|[R1](../experiments/bioF7R1/)|흥분·억제 세포를 한 무리로 이음. 순서 99%, 간격 81%, 첫 자극만으로 4~6째까지 53%. 길이는 못 가림|부품|
|[R2](../experiments/bioF7R2/)|R1에 누름이 오래 남는 억제 세포를 더함. 4~6째까지 89%. N5식 문턱 규칙을 대신함. 길이는 못 가림|**기준**|
|[R3](../experiments/bioF7R3/)|R2의 약점 찾기. 약해지기를 느리게 하면 halves의 처음 보는 조합 70%. xor 8%, 차례로 배우면 첫 묶음 75→14%|진단|
|[R4](../experiments/bioF7R4/)|헛것이 된 신호만 약해지는 새 규칙 + 손으로 넣은 조합 세포면 외우기 47→86%, 첫 묶음 13→49%. 하나만으로는 안 됨. 센 처음 배선은 실패|진단. **새 규칙은 다음 바탕**|
|[R5](../experiments/bioF7R5/)|조용하면 예민해지고 연결이 처음 세기로 돌아가면 조합 세포가 저절로 생김(0→16.5개). 남의 조합에도 절반쯤 켜져 외우기는 45→30%로 떨어짐|진단. 합치지 않음|
|[R6](../experiments/bioF7R6/)|조합 세포는 순도가 절반이면 쓸모가 없음. 배우는 억제는 순도를 못 올림. 자극을 받는 세포가 갈라지는 길(Q2)은 세포를 늘리고 목표를 낮추면 앞자극 여덟에서 78%이나, 같은 값이 넷에서는 침묵|진단. 목표 활동을 세포가 스스로 찾는 것이 다음|
|[R7](../experiments/bioF7R7/)|제 활동을 따라가는 목표는 실패. 막힌 곳은 확인: B는 드물게, 결과 세포는 자주 켜져야 하는데 목표를 나눠 가짐. 결과 세포만 따로 주면 A 4, 6, 8에서 79~87%(진단. 사람이 정해 준 것)|진단|
|[R8](../experiments/bioF7R8/)|모든 세포가 같은 값인 채 R4의 규칙을 씀. B 둘의 xor에서 A 2, 4, 8이 90, 71, 86%이나 열둘과 외우기에서는 모두 폭주. 겪은 xor는 Q3이 더 나음|곁가지. 이어 가지 않음|
|[R9](../experiments/bioF7R9/)|목표 활동과 느린 억제를 빼고, 먼저 켜진 작은 묶음만 넘김. 값 하나로 앞자극 2~12에서 91~77%, 외우기 65%. 걸리는 시간이 있어야 함. 이어 떠올리기, 잊음, 처음 보는 조합은 안 됨|**바탕 후보**|
|[R10](../experiments/bioF7R10/)|R9의 코드 그대로, 천천히 배우고 걸리는 시간을 늘림. 값 하나로 A 여덟 xor 87%와 첫 자극만으로 잇기 4~6째 90%를 함께 함. A 16에서 76%, 외우기 76%. 잊음(18%)과 처음 보는 조합(0%)은 안 됨|**바탕 후보**|
|[Q1](../experiments/bioF7Q1/)|R1에 가장 작은 xor. 예민함이 움직이면 73.7%. 조합 세포는 생기지만 답을 이끌지 못함|곁가지|
|[Q2](../experiments/bioF7Q2/)|묶는 세포 없이, 앞의 A에 따라 다른 B 세포가 켜지며 가장 작은 xor 89.4%. A가 셋만 돼도 71%로 떨어짐|탐색. R에 옮길 후보|
|[Q3](../experiments/bioF7Q3/)|결과를 받는 세포들이 조합을 나눠 맡음. 값 하나로 2x2~8x4의 xor 77~94%, 자리 96개면 조합 서른둘 97%. 외우기 56%, 처음 보는 조합 0%|R에 옮길 후보|
|[Q4](../experiments/bioF7Q4/)|Q3의 외우기가 막히는 까닭. 드물어서가 아니라 섞여서. 네모로 짜인 외우기 95%, 아무렇게나 54%|진단|
|[Q5](../experiments/bioF7Q5/)|처음 보는 조합. 같은 무리 자극끼리의 연결을 손으로 넣으면 0에서 82%. 저절로는 생기지 않음(5%). 빈 고리 셋을 가림|진단|
|[Q3Review](../experiments/bioF7Q3Review/)|Q3Base1 검토. 부품 넷과 자극→결과 직접 연결만 남겨도 겪은 xor 100%. 안쪽 연결은 쓰이지 않음|검토|
|[Q3Opinion](../experiments/bioF7Q3Opinion/)|Q3Base1에 대한 의견. 단순한 판이 때의 흔들림(±2틱 88.5%)과 상관없는 자극 하나(94.8%)를 더 잘 견딤. A에서 결과까지 23틱이면 0.1%로 꺼짐|의견|
|[Q3Core2](../experiments/bioF7Q3Core2/)|Q3-Core v1에 신호의 머묾과 접점의 맞은 비율을 더함. ±2틱 흔들림에서 8회 겪은 뒤 24.9에서 89.0%, 쌍을 늘리면 100%. v1은 겪을수록 나빠짐(86에서 43%). 같은 규칙의 표보다 낫지는 않음|시간 기억의 새 후보|
|[Q3Out](../experiments/bioF7Q3Out/)|Q3-Core2가 답 대신 직접 겪음·관련 기억·맞은 비율·겹친 정도를 넘김. 똑같은 작은 판독기의 점수 44.6에서 70.0. 색인 붙인 표(70.7)보다 낫지는 않음. 저장 이점은 Q3Scale에서 거둠|출력의 새 후보|
|[Q3Scale](../experiments/bioF7Q3Scale/)|경험 2만 개까지 저장을 잼. 경험 하나에 접점 하나가 들어 촘촘한 색인을 이기지 못함. 맥락이 맞을 때도 전류를 보태면 관련 단서의 모임 19에서 95%. 단서를 묶으면 절반 아래로 줄 수 있음(계산)|진단. **Gather는 다음 바탕**|
|[Q3Bundle](../experiments/bioF7Q3Bundle/)|같은 길을 간 단서들이 가운데 세포를 함께 쓰고 제 접점을 놓음. 경험당 저장 36에서 7~16비트, 겪은 것 99% 넘게 남음. 규칙이 없으면 묶지 않음. 드물게 겪은 작은 세계에서는 관련 기억이 줄고, 고르는 일은 코드가 함|Q3Spike의 바탕|
|[Q3Spike](../experiments/bioF7Q3Spike/)|Q3Bundle이 세고 고르던 일을 신호의 경주로 바꿈. 저장과 정답이 거의 그대로, 문턱 ±50%와 펄스 유실 15%도 견딤. 같은 양을 쉬어도 사이사이 쉬면 정답 3~4%p 높음. 맞은 비율의 셈은 아직 코드|Q3Weight의 바탕|
|[Q3Weight](../experiments/bioF7Q3Weight/)|접점의 두 숫자를 아홉 칸 세기 하나로 바꿈. 정답 0.7~3.9%p 높고 저장도 늘지 않음. 규칙이 바뀌면 한 번 더 겪어 95%(횟수는 26%). 30%가 어긋나는 세계에서는 98에서 93%로 뒤짐. 단서 4096에서 갈라진 묶음이 남음|Q3Pull의 바탕|
|[Q3Pull](../experiments/bioF7Q3Pull/)|묶음마다 "최근에 자주 켜진 만큼"의 값 하나(2비트). 단서 4096에서 묶음 197에서 48, 새 조합 오답 3.3에서 0.9%, 저장 12.4에서 10.9비트. 다른 세계에서는 이득도 해도 거의 없음. 오답과 저장의 이득은 뜻 없는 고정 순위로도 대부분 나옴|Q3Steady의 바탕|
|[Q3Steady](../experiments/bioF7Q3Steady/)|먼저 켜지는 것이 답함(약하면 늦음), 꺼진 접점은 맞으면 두 칸, 함께 쓰는 접점은 반 칸씩. 30%가 어긋나도 98.9%(횟수 둘 96.4), 규칙이 바뀐 직후 98.2%(26.0), 보통 세계 97에서 99%. 한 번만 겪은 예외는 29에서 9%로 잃음|Q3Local의 바탕|
|[Q3Local](../experiments/bioF7Q3Local/)|명부·타이머·장부를 없애고 접점(제 양끝, 제 세기, 제 지연선)과 세포(들어온 전류)만으로 다시 씀. 규칙이 있는 세계에서 정답은 뒤지지 않고 저장은 같거나 적음(단서 4096에서 11.5에서 8.4비트). 단서 16384도 99.6%. 규칙이 없는 세계와 드문 예외에서는 뒤짐. 묶는 차례와 쉬는 신호는 아직 정해 둠|Q3Volt의 바탕|
|[Q3Volt](../experiments/bioF7Q3Volt/)|묶는 차례를 지우고 줄의 전압, 새는 전류, 새는 축전기만 남김. 같은 차례가 저절로 나오고 정답은 모든 세계에서 그대로. 예외 10%에서는 새 조합 83에서 80%. 배선의 전압 강하가 약점: 가지를 미는 힘이 달린 접점 수의 세 배는 돼야 안전. 꺼진 접점의 누설은 견딤|Q3Whole의 바탕|
|[Q3Sag](../experiments/bioF7Q3Sag/)|미는 힘을 고정하고 단서 256에서 16384까지 키움. 새 것이 조금씩 들어오면 새 조합 97% 이상, 뒤섞이면 50~70%. 견디는 강하는 맥락이 많을수록 큼(식). 더한 규칙은 밤에 켜지는 횟수를 줄일 뿐 결과는 낫지 않음|크기의 한계. |
|[Q3Whole](../experiments/bioF7Q3Whole/)|Core1부터 Sag까지를 하나로 합쳐 성격이 다른 세계 29에 값을 바꾸지 않고 넣음. 21에서 이상적인 표와 5%p 안, 넷은 약해지고 넷은 무너짐. 맥락에 따라 무리가 다르면 70%, 단서가 무리를 옮기면 35%(시간), 둘 다 자신 있게 틀림|**앞 기준 회로. 다양한 상황의 기준 시험**|
|[Q3Many](../experiments/bioF7Q3Many/)|단서가 묶음 셋까지 듦. 무리를 옮기는 세계 33 → 90%, 여러 어려움이 섞인 세계 90 → 93%. 맥락에 따라 무리가 다른 세계는 안 풀림(70%, 자리 하나일 때와 같음. 앞의 원인 추측이 틀림). 흔들림·붐빔에는 약해져 버티는 상황이 21에서 17로|Q3Free가 대신함|
|[Q3Free](../experiments/bioF7Q3Free/)|Q3Many에 손으로 넣은 조건 넷과 고른 값 하나를 뺌. 접점은 흐르는 만큼만 밀고, 먼저 온 것이 맞혔으면 나머지는 군더더기. 옮김 42 → 90% 유지. 다만 붐빔, 늘 같은 방해, 무리 40개, 맥락 셋은 Whole보다 못해 한 회로로 다 되지는 않음(버팀 18, Whole 19). 남은 큰 손질은 묶음이 켜지면 여덟 배로 듣기|Q3Flow의 바탕|
|[Q3Flow](../experiments/bioF7Q3Flow/)|틀린 답을 하나씩 열어 보니 무리를 잘못 묶은 것이 아니라 같은 무리가 조각나 서로 배우지 못했음. "다른 묶음이 켠 가지는 안 배운다"는 조건 하나를 뺌. 옮김 41 → 88%, Whole이 버티던 21을 다 지키고 23이 버팀. 두 얼굴은 못 풀고 맥락 32에서는 92 → 78%로 나빠짐|앞 기준 회로. Q3Face의 바탕|
|[Q3Face](../experiments/bioF7Q3Face/)|두 얼굴의 원인을 찾음. 밤에 겪지 않은 맥락의 줄까지 켜서, 묶음이 넘겨짚은 말이 겪은 증거와 같은 무게로 제 짝을 밀어냈음. 겪은 줄만 켜게 함. 두 얼굴 72 → 79%, 맥락 16은 76 → 88, 맥락 32는 80 → 92, 옮김 81 → 92%. 두 얼굴은 아직 표보다 15%p 모자람(틀린 묶음이 반대 증거를 밤에 지움)|**시간 기억의 기준 회로(강하 없는 판)**|
|[Q3Drop](../experiments/bioF7Q3Drop/)|답하기, 쓰기, 묶음 줄까지 전압 위로 옮기고 네 곳 모두 처지게 함. 병목은 묶기 하나. 문턱을 켜진 가지의 평균 전압에서 얻는 기준 줄을 두니 버팀 23으로 강하 없는 회로와 같음(고정 문턱은 10). 배선을 그대로 두고 단서 512에서 16384까지 새 조합 97%. 뒤섞여 들어오는 2048은 3 → 97%|Q3Bare의 바탕. 밤이 많으면 옮김이 무너지는 결함이 있음|
|[Q3Bare](../experiments/bioF7Q3Bare/)|여덟 배로 듣기와 갈아타기를 뺌. 켜진 묶음은 전류를 되돌려 보내고, 함께 켜진 단서와 묶음 사이에 접점이 자람. 앞 회로들이 밤 20번이면 옮김이 90 → 37%로 무너지는 것을 찾아, 단서와 맥락의 교차점도 맞으면 켜지고 틀리면 꺼지는 접점으로 만들어 고침(86%). 버팀 23 그대로. 저장은 1.2~2.5배, 규칙이 막 바뀐 직후는 4~10%p 못함|Q3Atlas의 바탕|
|[Q3Atlas](../experiments/bioF7Q3Atlas/)|숫자, 소자의 흠, 세계의 축을 넓게 흔들고 제비로 뽑은 세계 60개에 넣음. 고른 숫자에는 둔감. 뽑은 세계에서는 표보다 중앙값 11.5%p 모자람(고른 스물아홉이 후했음), 듣는 창을 2틱으로 하면 7.1. 문턱이 고르지 않으면 묶음 하나가 다 삼키는 절벽을 찾아 제동을 넣음(48 → 79%). 남은 약점은 붐빔과 두 얼굴|Q3Crowd의 바탕. 소자 조건표|
|[Q3Crowd](../experiments/bioF7Q3Crowd/)|붐빌 때 무너지는 까닭을 찾음. 묶음이 맞았을 때의 상이 맥락이 다른 구성원에게까지 갔음. 켜진 가지의 맥락으로만 되돌아가게 하고, 한 맥락에서 가장 찬 가지만 이으며, 남이 기다리던 결과로는 새로 배우지 않음. 붐빔과 옮김이 겹치면 70 → 89%, 스물아홉 가운데 버팀 20 → 26, 뽑은 세계의 차이 −17.5 → −5.6. 창은 2틱으로 고정. 남은 것은 두 얼굴, 큰 회로의 붐빔과 우연(63 → 47로 나빠짐)|Q3Large의 바탕|
|[Q3Large](../experiments/bioF7Q3Large/)|큰 회로가 붐비면 무너지던 까닭은 배선의 기준을 켜진 가지의 평균으로 잡은 것. 가장 처진 가지로 바꾸니 단서 2048의 붐빔과 우연이 51 → 94%로, 강하 없는 회로와 같아짐. 내 묶음들의 말이 갈리는 맥락에 제 접점을 심판으로 남겨 두 얼굴 +4, 옮김 +5%p. 뽑은 세계의 차이 −4.4 → −1.6. 두 얼굴은 다 풀리지 않았고(무리가 많을 때), 70:30으로 갈리는 세계의 기억은 87 → 78로 나빠짐|Q3Own의 바탕|
|[Q3Own](../experiments/bioF7Q3Own/)|전역으로 고르던 최저 전압을 제 줄만 보는 누름으로 바꿔도 잃는 것이 없음. 맥락 줄끼리의 시트가 어느 맥락이 함께 가는지를 스스로 배우고, 묶음은 이어진 줄만 물며, 묶음이 없는 줄은 더 세게 밈. 두 얼굴 85 → 93, 무리 8은 66 → 91%. 뽑은 세계 +5.5, 두 얼굴 +11.3%p. 새로 생긴 드문 무너짐 둘(차례로 오는 무리의 망각, 우연과 붐빔이 겹칠 때 시트가 안 이어짐)|Q3Ties의 바탕|
|[Q3Ties](../experiments/bioF7Q3Ties/)|Q3Own의 드문 무너짐 둘을 고침. 갓 든 단서의 헛방은 가입 세기만큼만 묶음을 깎고, 시트의 이어짐은 제 맥락 줄에서 가장 센 교차점에 견줘 정함. 새로 뽑은 세계 100개에서 Q3Large보다 +7.5 ± 2.6, 표와의 중앙 차이 0. 스물아홉 가운데 버팀 28, 무너짐 0. 무리가 둘뿐인 두 얼굴은 남음|**시간 기억의 최신**|
|[W1](../experiments/bioF7W1/)|R10의 규칙은 그대로 두고 연결의 모양만 바꿈. 연결이 나르는 시간의 길이가 가르기와 묶기를 정함. 26을 20틱으로 줄이면 상황 있는 처음 보는 조합 36에서 79%. 겹치는 자극과 상황 없는 처음 보는 조합은 남음|끝남|
|[S2](../experiments/bioF7S2/)|한 회로, 같은 시간표, 다른 필요. 처음 보는 조합을 막는 것은 갈라짐이 아니라 가운데를 건너뛰는 지름길(끊으면 7에서 74%, 길 찾기 100% 그대로). S1의 설명과 섞기 구상은 틀림. 먼 연결을 드물게 하면 절반쯤 저절로 되지만 이어 떠올리기를 잃음|끝남|
|[S3](../experiments/bioF7S3/)|신호가 시간이 아니라 사건으로 낡음(억제가 터질 때마다 옅어짐). 지름길을 지정해 끊지 않고도 처음 보는 조합 19에서 72, 길 찾기 96, 방해 자극 63에서 81. 외우기 75에서 37(대부분 침묵)|**앞선 후보. 다음: 새 관계 더하기**|
|[S4](../experiments/bioF7S4/)|뇌와 다른 점 셋을 구현. 안쪽 이어달리기가 32틱의 빈 시간을 건넘(0에서 74). 두 번째는 못 넘김: "예상된 것은 덜 배운다"가 안쪽을 굶김. 가지와 배우는 전달 시간은 보태지 않음. 이어 떠올리기를 잃음|부품 후보. 이어지되 멈추는 활동은 S5|
|[S5](../experiments/bioF7S5/)|이어지되 멈추는 안쪽을 찾음. 못 찾음(1300가지). 안쪽만의 억제를 두면 바깥 일과 함께 살 수 있음. 그러나 자극마다의 길이 하나로 합쳐져 "무엇이었나"가 흐려짐|탐색. **다음: 길이 합쳐지지 않게**|
|[S1](../experiments/bioF7S1/)|막힌 문제 열네 가지를 한 벌로. R10이 바탕으로 맞음. 안쪽은 필요하고 저절로 생기지만 늘 갈라서 넓히기를 막음. 덜 갈라지면 처음 보는 조합 95%|**다음 구상**|
|[RF1](../experiments/bioF7RF1/)|신호의 여운과 "예상된 만큼 덜 배우기"를 더함. 30틱보다 긴 같은 토막 뒤에 제 길을 고름(토막 셋 93%, R3는 51%). 두 자극 묶기와 잊음은 재지 않음|부품 후보|

가와 과제가 달라 숫자로 견줄 수 없다. 처음 보는 조합과 잊음은 R3에서 쟀다.

## 4. 이어지지 않았지만 다시 볼 것

대체됐다는 근거가 없는 것들이다.

|무엇|왜 다시 보나|주의|
|---|---|---|
|**회로 축소** seq [S16~S18b](https://github.com/SuyongHuh1/bioNN/tree/claude/seq-memory/tracks/seq)|연결을 14~15%만 남겨도 회상을 잃지 않음(새 시드 256개). N2는 연결을 약 173만 개 깔아 둠|S15 회로의 결과다. 가에서 되는지는 모른다. 두 기억의 공존은 풀지 못했다. main이 아니라 브랜치에 있다|
|**초기 H-B** ([01 기원](01-ORIGINS.md))|순서 800개를 98~99% 회상했다는 기록|**원본 코드가 저장소에 없다.** 합류와 복제 절차를 사람이 넣었다. 지금 회로와 같은 과제로 견준 적이 없다|
|**[bioX](../experiments/bioX/)**|판단부를 Verilog로 쓰고 합성과 논리 검증까지 함. 저장소에서 유일하다|전력을 잰 것이 아니다. 하드웨어 단계에서 본다|
|**세포마다 받는 연결의 수** ([P5J](../experiments/bioF7P5J/))|네 경험을 3.99개 담지만 앞 회로처럼 세포마다 24개로 묶으면 약 0.8개|묶은 값은 탐색이다. 최신이 늘 낫지는 않다는 보기다|

## 5. 예전 폴더

|폴더|무엇|표시|
|---|---|---|
|[E0](../experiments/bioE0/)|512세포 회로의 배선 코드(net.h). 기억의 흔적과 복원|**사용 중. 지우면 가와 나가 모두 깨진다**|
|[E05](../experiments/bioE05/)|어떤 관계가 남았나|진단|
|[E1](../experiments/bioE1/) [E2](../experiments/bioE2/) [E3](../experiments/bioE3/)|과거 성공에 따른 보호, 상황별 보호, 출력 나누기. F7-E1~E4와 다른 실험이다. E3은 여러 옛 실험의 코드가 불러 쓴다|보호 규칙은 채택 안 함|
|[F1base](../experiments/bioF1base/) [Fbridge](../experiments/bioFbridge/) [F2A](../experiments/bioF2A/) [F3A](../experiments/bioF3A/)|배우지 않는 배선에 과거가 남나|진단|
|[F4A](../experiments/bioF4A/) [F413A](../experiments/bioF413A/) [F44A](../experiments/bioF44A/) [F45A](../experiments/bioF45A/) [F45B](../experiments/bioF45B/) [F46A](../experiments/bioF46A/)|정보는 있는데 왜 정답 쪽으로 가지 않나|진단|
|[F5start](../experiments/bioF5start/) [F52](../experiments/bioF52/) [F530](../experiments/bioF530/) [F53A](../experiments/bioF53A/) [F54A](../experiments/bioF54A/) [F54A2](../experiments/bioF54A2/) [F54A3](../experiments/bioF54A3/) [F54B](../experiments/bioF54B/) [F54C](../experiments/bioF54C/) [F54D](../experiments/bioF54D/)|틀린 답에서 거꾸로 되짚어 고칠 곳 찾기. L1의 출발점|L1로 대체됨|
|[F60](../experiments/bioF60/) [F61](../experiments/bioF61/) [F61F](../experiments/bioF61F/)|두 과제의 답이 한 회로에 담길 수 있나|진단|
|[0](../experiments/bioF70/) [1A](../experiments/bioF71A/) [1B0](../experiments/bioF71B0/) [1B1](../experiments/bioF71B1/) [1B2](../experiments/bioF71B2/) [1B3](../experiments/bioF71B3/) [2A](../experiments/bioF72A/) [2B](../experiments/bioF72B/) [2C](../experiments/bioF72C/) [2D](../experiments/bioF72D/)|무엇이 앞의 기능을 지키나, 어디를 고치면 좋나|진단|
|[3](../experiments/bioF73/) [4](../experiments/bioF74/) [5](../experiments/bioF75/)|임시 수정과 조건부 유지|채택 안 함|
|[6A](../experiments/bioF76A/) [6B](../experiments/bioF76B/) [6C](../experiments/bioF76C/) [6D](../experiments/bioF76D/) [6E](../experiments/bioF76E/) [6F](../experiments/bioF76F/) [6G](../experiments/bioF76G/) [6H](../experiments/bioF76H/) [6I](../experiments/bioF76I/) [6J](../experiments/bioF76J/) [6K](../experiments/bioF76K/) [6L](../experiments/bioF76L/) [6M](../experiments/bioF76M/) [6N](../experiments/bioF76N/) [6O](../experiments/bioF76O/) [6P](../experiments/bioF76P/) [6Q](../experiments/bioF76Q/)|수정 하나가 다른 답과 다음 배움에 주는 영향|진단|
|[Review1](../experiments/bioF7Review1/)|중간점검 1|진단|
|[C1](../experiments/bioF7C1/) [C2](../experiments/bioF7C2/) [C3](../experiments/bioF7C3/) [C4](../experiments/bioF7C4/) [C5](../experiments/bioF7C5/) [C6](../experiments/bioF7C6/) [C7](../experiments/bioF7C7/)|손상을 미리 알아 막기|채택 안 함|
|[D5](../experiments/bioF7D5/) [D6](../experiments/bioF7D6/) [D10](../experiments/bioF7D10/) [D11](../experiments/bioF7D11/) [D12](../experiments/bioF7D12/) [D13](../experiments/bioF7D13/) [D14](../experiments/bioF7D14/)|나뉜 회로, 경로의 갈라짐, 교란이 사라지는 까닭. D7~D9는 D6 폴더에 있다|진단|
|[M](../experiments/bioF7M/) [M1](../experiments/bioF7M1/) [M2](../experiments/bioF7M2/) [M3](../experiments/bioF7M3/)|논문 모델과의 비교, 충분히 익힌 뒤의 보호|채택 안 함|
|[M4](../experiments/bioF7M4/) [M5](../experiments/bioF7M5/) [M6](../experiments/bioF7M6/) [M7](../experiments/bioF7M7/)|두 과제를 섞어 배우기. M7의 규칙과 과제가 L1의 비교 기준|L1로 대체됨 (만점 16/64 → 64/64)|
|[T1](../experiments/bioF7T1/) [T2](../experiments/bioF7T2/)|시간 분리와 지연 배우기|우위 미결, 채택 안 함|
|[bio_next](../experiments/bio_next/) [U](../experiments/bioU/) [X](../experiments/bioX/) [Z](../experiments/bioZ/) [AB](../experiments/bioAB/) [AC](../experiments/bioAC/) [AF](../experiments/bioAF/) [AH](../experiments/bioAH/) [AP](../experiments/bioAP/) [AR](../experiments/bioAR/) [AU](../experiments/bioAU/)|기억 할당, 회상과 새 연결의 충돌, 연결 하나씩 고치기|이어지지 않음|
|[AW](../experiments/bioAW/) [AX1](../experiments/bioAX1/) [AY](../experiments/bioAY/) [AZ](../experiments/bioAZ/) [BA](../experiments/bioBA/) [BC](../experiments/bioBC/) [BG](../experiments/bioBG/) [BH](../experiments/bioBH/) [BI](../experiments/bioBI/) [BJ](../experiments/bioBJ/) [BL](../experiments/bioBL/) [BO](../experiments/bioBO/) [BP](../experiments/bioBP/)|손상 복구, 임시 변화와 확정|이어지지 않음|
|[BQ](../experiments/bioBQ/) [BR](../experiments/bioBR/) [BR2](../experiments/bioBR2/) [BS](../experiments/bioBS/) [BT](../experiments/bioBT/) [BU](../experiments/bioBU/) [Xbranch](../experiments/bioXbranch/) [Y1](../experiments/bioY1/) [Zcombo](../experiments/bioZcombo/) [AAcombo](../experiments/bioAAcombo/) [ABcombo](../experiments/bioABcombo/) [ACcombo](../experiments/bioACcombo/) [ADcombo](../experiments/bioADcombo/) [AEcombo](../experiments/bioAEcombo/)|시간에 걸친 읽기, 분기, 여러 단계의 조합|이어지지 않음|

"이어지지 않음"은 지금 코드가 불러 쓰거나 물려받은 흔적을 찾지 못했다는 뜻이다. 틀렸거나 뒤떨어진다는 뜻이 아니다.

## 6. 지킬 것

- **폴더를 옮기거나 지우지 않는다.** 코드가 `../bioE0/net.h`, `../bioF7L1/common.h`, `../bioF7E1/exam.h`처럼 서로를 불러 쓴다. 분류는 이 문서에서만 바꾼다.
- **새 실험은 "어느 회로에서, 무엇을 바탕으로"를 첫 줄에 적는다.** 보기: "가. 만남 세포 · 바탕 N5". 실험을 마치면 1~3절의 표시를 고친다.
- **E는 테스트로만 쓴다.** 모델은 N의 번호로만 올린다. E에서 확인된 것을 N으로 옮기면 그 N의 README에 어느 E에서 왔는지 적는다.

## 7. 2026-12-26에 고친 문서

- README, NEXT, HANDOFF, PROMPT의 맨 위에 이 지도를 걸고, 여러 곳에 남아 있던 "최신"을 "이전"으로 바꿨다. INDEX와 SESSION의 "현재 기준"은 F7-C7 때의 기준이라고 적었다.
- N2~N4의 README가 "16장면 과정"이라고 적은 값은 과정 8개 × 8장면이라 이름을 바로잡았다. N2의 70.5%는 N1의 5.0%(24개 × 16장면)가 아니라 100%([E2](../experiments/bioF7E2/), 같은 시드)와 견주어야 한다.

## 8. 이 지도를 만든 방법

L, U, K, N, E는 코드끼리 겹치는 줄과 스위치를 견주어 계보를 정했다. L1~L11과 P 계열은 주로 종합 문서와 README로, F7 이전은 종합 문서와 README의 앞부분, 코드가 불러 쓰는 파일로 분류했다. 원자료를 다시 계산하지는 않았다.
