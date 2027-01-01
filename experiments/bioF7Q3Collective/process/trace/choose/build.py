from pathlib import Path
p=Path('../reinstate')
s=(p/'fast.cpp').read_text()
s=s[:s.index('struct Stats')]+(s[s.index('void experiment('):s.index(' for(int lap=0;')])
s+=(Path('trial.inc').read_text()+(p/'fast.cpp').read_text().split('int main(')[1])
Path('test.cpp').write_text(s)
