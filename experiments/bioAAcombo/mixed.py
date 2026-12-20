from pathlib import Path
s=Path('small.cpp').read_text().replace('small.csv','mix.csv').replace('for(int m=0;m<4;m++)','for(int m=0;m<3;m++)').replace('int s=g()%65536,ed=0;', 'mt19937 gen(7111+t*32+r);int s=g()%65536,ed=0;')
start=s.index(' if((err>>row')
end=s.index(' if(k==128',start)
s=s[:start]+''' int b=gen()%15;b+=b>=j;
 bool pair=m==2||(m==1&&(gen()&1));
 if(err>>row&1){ed+=1+pair;s^=1<<j;if(pair)s^=1<<b;}
''' +s[end:]
Path('mix.cpp').write_text(s)
