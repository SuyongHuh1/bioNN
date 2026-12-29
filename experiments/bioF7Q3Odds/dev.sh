i=0; for c in "0 3" ".02 3" ".02 6" ".02 7"; do set -- $c; ODDS=$1 PART=$2 LEAN=1 python3 run.py 0 1 ${T:-3,5,6,7,8,9} > /tmp/d$i.txt || exit; i=$((i+1)); done
python3 - <<'P'
f=[[l.rsplit(' ',1) for l in open(f'/tmp/d{i}.txt')] for i in range(4)]
print('그대로 | 둘 다(단서 쪽) | 가입만(세포 쪽) | 둘 다(세포 쪽)')
for r in zip(*f): print(f"{r[0][0]:55s}",*[f"{float(x[1]):6.1f}" for x in r])
P
