import sys; sys.argv=['q','1480000','1','고르기']
exec(open('fixed.py').read().split("if __name__=='__main__':\n    ex=")[0])
FX,SIDE,TG,UP=(6,8,32,4),16,16,.125; L.logto.argtypes=[C.c_char_p]
import glob
for i,q in enumerate(((512,16,4,4,'이상적',4,.2,.05),(512,16,16,4,'이상적',4,.2,.05),(32,8,2,2,'이상적',1,.5,0))): L.logto(f'rtl/w{i}.log'.encode()); go((1480000+i,)+q); L.logto(b'')
