"""Implementation audit of the q8 update. Counts are not measured hardware data."""
from itertools import product
from math import floor, ceil

def clamp(x):
    return min(127,max(-128,x))

def word_update(local,neighbor,observed_minus_base):
    # Inputs are integer codes. Branch routing and the mark are upstream.
    target=observed_minus_base << 5
    residual=target-local
    scaled=(residual<<3)-residual
    wide=(neighbor<<4)+scaled
    assert -256<=residual<=255 and -2048<=scaled<=2047
    assert -4096<=wide<=4095
    result=(abs(wide)+8)>>4
    return target, clamp(-result if wide<0 else result)

def reference(local,neighbor,d):
    delta=d-local/32
    t=(neighbor/32+delta*(7/16))*32
    return int((local/32+delta)*32),clamp(floor(t+.5) if t>=0 else ceil(t-.5))

if __name__=='__main__':
    n=0
    for u,v,d in product(range(-128,128),range(-128,128),(-1,0,1)):
        assert reference(u,v,d)==word_update(u,v,d)
        n+=1
    print('q8 current and neighbor update, exact agreement across',n,'scalar inputs')
    print('storage 8 signed bits, residual 9 bits, times seven 12 bits, combined numerator 13 bits')
    # A single update reaching the low rounding limit cannot move a neighbor.
    for v in range(-128,128):
        for u in (1,-1):
            assert word_update(u,v,0)==(0,v)
    print('plus or minus one LSB of residual produces zero neighbor change')
