from pathlib import Path
s=Path('../bioF7Org5/join.inc').read_text()
a=s.index(' for(int m=0;')
b=s.index('   hook=',a)
c=s.index('   };',b)
d=s.index('     for(int t=25;',c)
e=s.index('     for(int i:rd)',d)
code=(s[:a]+Path('relay.inc').read_text()+"""
 for(int e=0;e<64;e++)lag[e]=e%2?29:1;
 for(int arm=0;arm<7;arm++)for(int pulse=-1;pulse<4;pulse++){
   if(!arm&&pulse>=0)continue;
"""+s[b:c].replace('     if(!m)return;','')+"""
     if(!arm||(pulse>=0&&(!stream||t!=32+pulse)))return;
     if(t<3&&!stream)return;
     int *X=z.s.x[t+(t<3?46:0)];
     for(int k=0;k<32;k++){
       int a=(k/2)*2+dest[arm][k];
#ifdef QUEUE
       for(int q=0;q<2;q++){
         int j=q?bg[k]:recv[k];
         Y[target[a^q]]+=n.sign[j]*X[j];
       }
#else
       Y[target[a]]+=n.sign[recv[k]]*X[recv[k]];
       Y[target[a^1]]+=n.sign[bg[k]]*X[bg[k]];
#endif
     }
"""+s[c:d]+"""
     if(pulse>=0){bits(32+pulse,target);continue;}
     for(int t=29;t<=32;t++)bits(t,recv);
     for(int t=32;t<=35;t++)bits(t,target);
"""+s[e:])
import sys
if '--source' in sys.argv:
    code=code.replace('arm=0;arm<7','arm=3;arm<7').replace('pulse<4','pulse<0')
    code=code.replace('int a=(k/2)*2+dest[arm][k];','int a=(k/2)*2+dest[3+arm%2][k];')
    code=code.replace('for(int q=0;q<2;q++){','for(int q=0;q<2;q++){if(q!=(arm>=5))continue;')
    code=code.replace('target[a^q]','target[a]').replace('Y[target[a]]+=n.sign[recv','if(arm<5)Y[target[a]]+=n.sign[recv')
    code=code.replace('Y[target[a^1]]','else Y[target[a]]')
print(code)
