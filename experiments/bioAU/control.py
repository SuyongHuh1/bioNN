from pathlib import Path
s=Path('check.cpp').read_text().replace('bool split=atoi(argv[2]);','int split=atoi(argv[2]);').replace('newmask.reset(keys[i]);','newmask.reset(keys[split==1?i:i+64]);').replace('{"own","sum","gate","mis","corr","corrgate","corrsum","corrmis","jointgate"}','{"own","gate","jointgate"}')
Path('control.cpp').write_text(s)
