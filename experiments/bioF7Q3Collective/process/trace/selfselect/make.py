from pathlib import Path
s=Path('../context/equal.cpp').read_text()
Path('common.inc').write_text(s[:s.index('void number')].replace('"base.inc"','"../context/base.inc"')+s[s.index('Hist pastPath'):s.index('int main')])
Path('init.inc').write_text(s[s.index('int main'):s.index('  for(int rev')])
