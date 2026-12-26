import subprocess as sp,sys
from pathlib import Path
script=Path('stats.py').read_text().replace('trace.csv','suppress.csv')
output=sp.check_output([sys.executable,'-c',script],text=True)
print(output[output.index('stage 0'):],end='')
