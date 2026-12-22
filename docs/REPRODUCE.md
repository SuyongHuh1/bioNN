# 자료 복원과 재검증

> **현재 기준** [중간점검 ②](F7-C7-REVIEW.md) · [다음 작업](NEXT.md) · [복사용 프롬프트](PROMPT.md) · [F7-C7](../experiments/bioF7C7/README.md) · [F7-C6](../experiments/bioF7C6/README.md)

> **이전 단계별 기록** [F7-C5 완료](../experiments/bioF7C5/README.md) · [F7-C4 완료](../experiments/bioF7C4/README.md) · [F7-C3 완료](../experiments/bioF7C3/README.md) · [F7-C2 완료](../experiments/bioF7C2/README.md) · [F7-C1 완료](../experiments/bioF7C1/README.md) · [중간점검 1](../experiments/bioF7Review1/README.md) · [F7-6Q 완료](../experiments/bioF76Q/README.md) · [F7-6P 완료](../experiments/bioF76P/README.md) · [중복 점검](F7-6P-REVIEW.md) · [F7-6O 완료](../experiments/bioF76O/README.md) · [F7-6N 완료](../experiments/bioF76N/README.md) · [F7-6M 완료](../experiments/bioF76M/README.md) · [F7-6L 완료](../experiments/bioF76L/README.md) · [F7-6K 완료](../experiments/bioF76K/README.md) · [F7-6J 완료](../experiments/bioF76J/README.md) · [F7-6I 완료](../experiments/bioF76I/README.md) · [F7-6H 완료](../experiments/bioF76H/README.md) · [F7-6G 완료](../experiments/bioF76G/README.md) · [F7-6F 완료](../experiments/bioF76F/README.md) · [F7-6E 완료](../experiments/bioF76E/README.md) · [F7-6D 완료](../experiments/bioF76D/README.md) · [F7-6C 완료](../experiments/bioF76C/README.md) · [F7-6B 완료](../experiments/bioF76B/README.md) · [F7-6A 및 보충](../experiments/bioF76A/README.md) · [F7-5A/B 완료](../experiments/bioF75/README.md) · [F7-M](../experiments/bioF7M/README.md) · [F7-4](../experiments/bioF74/README.md) · [중간 점검](F7-REVIEW.md) · [F6](F6.md) · [다음 세션 요청](PROMPT.md). 아래는 E3 당시 기록이다. 후속 실험은 사전 계획과 결과를 GitHub에 계속 보존한다.


## 인수인계 시 우선 확인할 재생 절차

저장소 루트에서 각 명령을 별도로 실행한다. 실험별 README의 의존성과 원자료를 먼저 확인한다.

```bash
set -eo pipefail
(cd experiments/bioF72D && bash replay.sh)
(cd experiments/bioF7C6 && bash verify.sh)
(cd experiments/bioF7C7 && bash run.sh | diff - summary.txt)
```

- [F7-2D](../experiments/bioF72D/README.md)는 archive.sha256에 raw.part00~07과 결합본, observations.sha256에 515개 항목이 있다. replay.sh는 보관 자료의 해시와 재집계를 확인한다. 원 회로 전체 재실행 절차는 별도다.
- [C6](../experiments/bioF7C6/README.md)의 masks.gz와 [C7](../experiments/bioF7C7/README.md)의 events는 스크립트에서 임시 생성한다. C2~C4 원자료와 bioE0 헤더가 필요하다. C6 압축 재생본은 별도 업로드하지 않았다.
- 이번 문서 점검에서는 명령과 기록을 대조했다. 전체 저장소 해시 검증이나 위 세 실험의 재실행은 하지 않았다.

## 저장소 사본 만들기

Linux 또는 WSL에서 아래처럼 실행한다. Git과 Python 3.9 이상 및 표준 라이브러리의 lzma 지원이 필요하다. 실험 실행 전에도 압축 해제와 작업 복사본을 위해 1 GiB 이상 여유를 권한다.

```bash
git clone https://github.com/SuyongHuh1/bioNN.git
cd bioNN
git rev-parse HEAD
python3 tools/restore.py
sha256sum -c MANIFEST.sha256 > /tmp/bionn-check.log
wc -l /tmp/bionn-check.log
```

- [검증 목록](../MANIFEST.sha256)은 experiments 아래 2,594개 파일을 대상으로 한다. 코드, 계획과 작은 결과 등 1,756개는 Git 경로에 직접 있다. 관측 파일 838개는 하나의 tar.xz를 60조각으로 나눠 [data](../data/)에 저장했다. 개별 조각은 독립된 압축 파일이 아니다.
- [복원기](../tools/restore.py)는 [조각 검사값](../data/PARTS.sha256)과 기존 파일을 대조한 뒤 누락된 압축 자료만 원래 위치에 만든다. 처음에는 Restored 838 files, 두 번째에는 Restored 0 files가 예상된다. 두 경우 모두 2,594개와 60조각을 검증한다. 복원된 관측 파일은 .gitignore에 들어 있어 Git에서 추적하지 않는다.
- 기존 파일이 변경되어 있으면 복원기가 중단된다. 수정본을 보존하고 새 사본에서 시작한다. Git 직접 수록 파일을 지웠을 경우에도 새 사본이 필요하다. 압축 자료에 직접 수록 파일의 중복본은 없다.
- 이 목록은 이번 작업 공간에서 확보한 연구 파일 기준이다. 컴파일 산출물, 캐시, 중복 압축본은 제외했다. 다른 VM의 초기 H-B 코드와 로그는 확보하지 못했다. [초기 기록](01-ORIGINS.md)의 대화 기반 수치와 구별한다.

## E3 집계부터 확인하기

Python 3.12 환경에 numpy, pandas를 준비한다. 아래 검사는 저장된 CSV에서 요약을 다시 계산한다. 실험 자체를 새로 돌리는 비용은 들지 않는다.

```bash
work=$(mktemp -d)
cp -a experiments "$work/"
cd "$work/experiments/bioE3"
python3 analysis.py > "$work/e3.txt"
diff -u results.txt "$work/e3.txt"
python3 extra.py > "$work/aux.txt"
diff -u extra.txt "$work/aux.txt"
```

시뮬레이션을 반복하려면 복사본에서 [E3 설명](../experiments/bioE3/README.md)과 [실행 스크립트](../experiments/bioE3/reproduce.sh)를 먼저 읽는다. E3는 GNU C++17과 Bash를 사용하며 8개 프로세스를 실행한다. 일부 초기 실험에는 SciPy, 합성 실험에는 Yosys 등 별도 도구가 필요하다. 상대경로 의존성이 있어 전체 실험 트리를 복사한다. 실행 파일명이나 원래 세션의 절대경로가 남아 있으면 복사본에서 조정한다.

다른 실험은 [색인](INDEX.md)의 각 README와 계획을 우선한다. 이 저장본은 완전한 환경 이미지가 아니다. 해시 일치는 보관 무결성을 의미한다. 전체 실험의 독립 재실행이나 생물학적 검증은 별도 과제다.
