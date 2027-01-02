# 쓰기 위치와 수동 감쇠 실험 재현

등록 d55d4e5, 2027-01-02. Linux x86-64, g++ 14.2.0, C++17 -O3 -DDIM=48, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3을 사용했다. 이 폴더에서 bash로 실행한다. 이전 헤더를 임시 폴더에 추출하므로 같은 폴더에 순차 실행한다.

~~~bash
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
b=$(mktemp -d)
python3 ../selective/build.py "$b"
sh run.sh "$b" > "$b/new.log"
tail -n +3 "$b/new.log" | cmp - out/checks.txt
for f in out/*.csv; do cmp "$f" "$b/scope/$(basename "$f")"; done
python3 check_math.py | cmp - out/math.txt
(cd ../alignment && sh run.sh "$b" dev)
python3 ../cochange/run.py "$b" q3align 94001 4 200 "$(head -1 "$b/alignment/dev.csv")" "$b/scope/reference.csv"
python3 analyze.py "$b/scope" audit
~~~

본 시험 전에 [설계](plan.md)를 커밋했다. 최초에는 개발 실행 후 같은 바이너리로 본 시드를 실행했다. 원시 파일이 생성 중일 때 집계가 행 수 검사에서 중단되어 전체 행이 생성된 후 다시 집계했다. 새 빌드 디렉터리에서 위 스크립트로 반복한 개발·본 원시 파일과 집계 네 개가 처음과 바이트 단위로 같았다. 이전 alignment 실행기의 개발 tag 144행 × 14개 필드와 비교한 불일치는 0개다.

- [실행](run.sh)은 기존 단계에서 임시 생성한 knockout.hpp의 R 갱신 항 한 곳에만 대조용 쓰기 선택을 추가한다. 원래 경로에서는 이 입력이 비어 있다. [시뮬레이터](scope.cpp)는 각 원천에서 같은 상태를 복제한다. 전하·입력·기저·현재 가지·잔차 계산 방법·두 평균·관계 학습은 그대로다. R이 달라진 뒤의 실제 잔차와 출력까지 같도록 강제하지 않는다.
- 시드당 초기화 36층 × 3방식, 연동과 순열 4층 × 5방식이다. 이 중 48개는 쓰기 3 × 읽기 2 × 시점 2, 나머지 80개는 기본 읽기와 쓰기에서 시점 2, 별도 음성 12행이어서 748행이다. 개발 94001–94004는 2,992행, 본 94101–94356은 191,488행이다. 각 시드 안에서 이력과 관측을 대응했다. 하나의 합성 과제군이며 외부 자료에 대한 신뢰 구간은 아니다.
- [분석](analyze.py)의 원시 pre,sep,graph,switch,far는 12개 이력, near,peer,spill,keep은 24개, ok,after,own은 36개가 분모다. pre는 수정 전의 성공, sep와 after는 수정 전후 세 가지 분리, graph는 정확한 사슬, switch는 대응 이력 두 개에서 원천의 접점 16개가 정확히 교환된 경우다. near,far는 직접·간접 열림 수, peer,spill,keep은 끝점 수정 뒤 직접 전파·간접 오염·간접 보존이다. 후속 명령 실패나 다른 답이면 spill과 keep이 모두 0일 수 있다. links는 미사용 쌍 포함 12×6개의 물리 쌍이 분모다.
- [means](out/means.csv)는 시드 평균이다. select는 near/24−far/12, transfer는 (peer−spill)/24, joint는 분리·그래프·전환·연산을 모두 통과한 시드 비율이다. N은 그 수다. lo와 hi는 Wilson 95% 구간이다. 사전 절대선 판정은 6회가 기준이고 24회는 보존 점검이다. changes,columns,l1은 수정당 평균으로 각각 원래 선택과 다른 마스크의 비율, 열린 열 수, 편향과 두 평균을 제외한 논리 R의 절대 변화량 합이다. 물리 펄스나 에너지 실측값이 아니다.
- [effects](out/effects.csv)는 앞 조건에서 뒤 조건을 뺀 차이와 10,000회 시드 대응 백분위 구간이다. 예를 들어 tag-write-swap은 원래 쓰기에서 교환 쓰기를 뺀 값이다. interaction은 linked 차이에서 independent 차이를 뺀 값이다. [null](out/null.csv)은 독립 공정 증분이다. 소자 잡음을 넣지 않았다.
- 원시 dev.csv와 test.csv, 시드별 paired.csv는 실행 위치의 scope/에 생긴다. 공개 기록에는 [SHA-256](out/checks.txt), 소스와 조건별 집계를 두었다. paired.csv는 주 조건의 256시드 × 6개 읽기·쓰기 조합이다. [수학 검산](math.md)은 가설 판정 후 해석을 위한 보충 계산이다.
