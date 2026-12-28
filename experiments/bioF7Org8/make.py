from pathlib import Path
import subprocess
s=subprocess.check_output(['python3','make.py'],cwd='../bioF7Org7',text=True)
print(s[:s.index(' for(int arm=0;')]+s[s.index('   hook='):s.index('     if(!arm||')]+
      '   };\n'+Path('observe.inc').read_text())
