from pathlib import Path
s=Path('analysis.py').read_text().replace("'lag.txt'","'lag.txt','group.txt'").replace("RP00 RL'","RP00 RL RG'").replace("'RI','RL'","'RI','RL','RG'")
exec(s)
