# F7-L3 재현

    g++ -std=c++17 -O3 -mavx2 run.cpp -o run
    OPENBLAS_NUM_THREADS=1 python3 measure.py ./run      # 2코어에서 약 28분. cases.csv를 새로 쓴다
    python3 -W ignore analysis.py | diff - summary.txt
    cd extra && OPENBLAS_NUM_THREADS=1 python3 measure.py ../run && python3 -W ignore analysis.py   # 약 13분

회로의 바탕과 값은 [F7-P5R](../bioF7P5R/methods.md)과 같다. 새 스위치를 모두 끄면 P5R의 원자료와 바이트까지 같다(개발 도중 판마다 시드 하나씩, 새로 적는 X·B·Q 줄은 빼고). 원자료 줄은 크기 때문에 남기지 않고 시드마다의 값만 cases.csv에 두었다. 시드 네 개를 다시 돌려 표와 같은 것을 확인했다.

|스위치|뜻|
|---|---|
|TR 1|바뀐 첫 틱에만 앞 무리에서 새 무리로 잇는다. TR 2는 머무는 동안에도 앞 자극의 마지막 무리에서 잇는다|
|TD 1|자극이 머무는 동안 앞 자극의 마지막 무리가 계속 민다. 단서를 끊고 떠올릴 때는 쓰지 않는다|
|WM 3, WD|견줌. 받은 예상(RTT에서 1)과 제 입구에 맞은 정도로 틀림을 정하고 그 연결을 WD만큼 약하게|
|IS, LT|안쪽 요청, 덜 켜지기. 틀린 예상에 보탠 몫이 LT를 넘은 세포의 그때 감각 입구를 약하게|
|IR|안쪽 요청, 덜 켜지기. 앞앞 무리에서 온 연결을 약하게(확인에서는 0)|
|IU|안쪽 요청, 대신 켜지기. 그 자극에 맞고 실제로 온 무리를 더 미는 켜지지 않은 세포로 가는 앞앞 무리의 연결을 세게|
|PW 0|오래가는 연결도 똑같이 약하게|
|SHF 1|요청을 받을 세포를 섞는다|
|SH 1|맥락 과제|
|DUMP|진단을 자극마다 몇 번 재는가|

cases.csv: stored0~2 단서에서 바뀐 감각 수별 담긴 수(감각으로 읽기), two_step1 두 걸음, group1 무리로 읽기, recognized 알아봄, novel 처음 보는 것 가르기, just_after 직후, links 세포끼리, links_all 모두. ctx_는 두 자극을 준 뒤: stored 담긴 맥락(0~64), linear 켜진 무리를 가장 잘 읽은 정답률(능형 회귀, 열두 번 중 여덟 번으로 맞추고 네 번으로 잼), group·sense 실제 떠올림, other 같은 가운데의 다른 다음. cue_는 자극 하나만 준 뒤. err_는 틀린 떠올림 가운데 지금 것(다음 것)과 감각 넷 이상이 겹치고 반대쪽보다 더 닮은 비율. linear부터 sense까지는 32번 이상 겪은 일만이다. 맥락이 아닌 과제의 ctx_는 앞 자극 둘을 준 뒤의 셋째 자극이다.
