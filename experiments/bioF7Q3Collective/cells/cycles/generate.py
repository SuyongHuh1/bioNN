from pathlib import Path
s=Path('../cell.cpp').read_text()
s=s[s.index('struct Cell'):s.index('template<class M>')]
l=s.replace('struct Pair {','struct Pair { bitset<48> spent;').replace('if(h<2.6)continue;', 'if(h<2.6 || p.spent[d])continue; p.spent[d]=true; pairs[g][y][old].spent[d]=false;')
assert " ".join(l.split()) in " ".join(Path("../latch.cpp").read_text().split())
q=l.replace('array<double,48>','array<unsigned,48>').replace('double r=last?-expm1(-(now-last)/100):1;', '''unsigned residual=last?4096:0;
        for(int j=0;j<int(now-last)&&residual;j++)
            residual-=((residual<<2)+residual+511)>>9;
        unsigned r=4096-residual;''').replace('double leak=exp(-(now-p.last)/40);','int elapsed=int(now-p.last);')
q=q.replace('double &h=p.h[d];','unsigned &h=p.h[d];').replace('h=leak*h+r*(u[a*D+d]>=threshold);','''for(int j=0;j<elapsed&&h;j++)
                h-=((h<<4)+(h<<3)+h+1023)>>10;
            if(u[a*D+d]>=threshold)h=min(16383u,h+r);''').replace('h<2.6','h<10650')
assert 'exp' not in q and '10650' in q
Path('variants.hpp').write_text(s+l.replace('Cell','Latch')+q.replace('Cell','Fixed'))
