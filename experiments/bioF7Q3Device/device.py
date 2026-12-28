"""Q3-Trim with its strengths kept in devices that have been measured. Values and where they come from: README."""
import sys; from pathlib import Path
D2_ = Path(__file__).resolve().parent; sys.path.insert(1,str(D2_.parent/'bioF7Q3Trim'))
import trim; from trim import *
so2 = D2_/'libdevice.so'
if not so2.exists() or so2.stat().st_mtime < (D2_/'device.cpp').stat().st_mtime: t_ = f'{so2}.{os.getpid()}'; subprocess.run(['g++','-O3','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',t_,str(D2_/'device.cpp')],check=True); os.replace(t_,so2)
M_ = C.CDLL(str(so2))
for f_n in ('make','gone','night','step','rd','count','map_'): getattr(M_,f_n).argtypes = getattr(L_,f_n).argtypes
M_.make.restype = C.c_void_p
KI2 = dict(d1=7,d2=21,by=9,side=40,pair=2,raw=0,verify=0,calm=0); KF2 = dict(trim.KF|dict(grain=.4),lev=0,nu=.01,nd=-.01,skew=1,c2c=0,d2d=0,off=0,tau=0,rhow=0,born=.4,down=.25,tie=.7)
assert M_.sizes() == len(KI2)+len(KF2); SET['device'] = (M_,KI2,KF2)
# pulses across the range, bend up / down, spread of one pulse (share of the range), resistance when on, on/off
RAW = {'CMO/HfOx':(22,2.,-2.,.041,11.2e3,9.9,1.4),'AlOx/HfO2':(40,1.94,-.61,.05,16.9e3,4.43,1),'PCM (GST)':(100,.105,2.4,.015,4.71e3,19.8,1),'EpiRAM (SiGe)':(64,.5,-.5,.02,81e3,50.2,1),'FeFET (HZO)':(32,1.75,1.46,.005,559e3,45,1),'PCMO':(50,3.68,-6.76,.01,23e6,6.84,1),'Ag:a-Si':(97,2.4,-4.88,.035,26e6,12.5,1),'Knowm W (PCB)':(20,2.,-2.,.05,13e3,35,1)}      # Knowm: resistance and ratio are measured, the pulses are my guess
def dev(n, line=500., wire=.35, leak=1e9, d2d=.1, **k):
    """line: ohms of the driver, wire: ohms from one cell to the next, leak: ohms through which the capacitor empties."""
    if 'PCB' in n: line,wire,d2d = min(line,100.),0.,max(d2d,.3)      # an analog switch, no wire to speak of, and parts that differ
    N,u,d,s,Ron,q,sk = RAW[n]; Ron = k.pop('Ron',Ron); return {**dict(lev=N,nu=u,nd=d,skew=sk,c2c=s,d2d=d2d,off=1/q,rho=line/Ron,rhow=wire/Ron,tau=leak/Ron,spread=.1,offs=.03),**k}
