"""Q3-Broad, and every line knows how usual it is. ODDS=0 is Q3-Broad exactly."""
import sys; from pathlib import Path
D3_ = Path(__file__).resolve().parent; sys.path.insert(1,str(D3_.parent/'bioF7Q3Broad')); sys.path.insert(1,str(D3_.parent/'bioF7Q3Bench'))
import broad; from broad import *
so4 = D3_/'libodds.so'
if not so4.exists() or so4.stat().st_mtime < (D3_/'odds.cpp').stat().st_mtime: t_ = f'{so4}.{os.getpid()}'; (D3_/f'h{os.getpid()}.cpp').write_text((D3_.parent/'bioF7Q3Bench'/'hurt.cpp').read_text().replace('../bioF7Q3Broad/broad.cpp','odds.cpp')); subprocess.run(['g++','-O3','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',t_,str(D3_/f'h{os.getpid()}.cpp')],check=True); os.replace(t_,so4); (D3_/f'h{os.getpid()}.cpp').unlink()
O_ = C.CDLL(str(so4))
for f_n in ('make','gone','night','step','rd','count','map_','ties'): getattr(O_,f_n).argtypes = getattr(broad.M_,f_n).argtypes
O_.make.restype = C.c_void_p; O_.hurt.argtypes = [C.c_void_p,C.c_float,C.c_int]
def put(odds, part=3): SET['broad'] = (O_,KI2,{**KF2,'odds':odds,'part':part})      # part: 1 the current, 2 the joining, 3 both
