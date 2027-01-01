from pathlib import Path
s=Path('test.cpp').read_text()
s=s.replace('for(string cat:','''auto keep=[&](auto &v,auto f){
                v.erase(remove_if(v.begin(),v.end(),f),v.end());
            };
            keep(C,[&](int i){auto &q=m.m[i];int b=q.best();return b<0||q.c[b]<=k.theta;});
            keep(U,[&](int i){return m.u[i]==0;});
            keep(W,[&](int i){return m.W[i]==0;});
            if(!weak)cerr<<seed<<","<<C.size()<<","<<U.size()<<","<<W.size()<<"\\n";
            for(string cat:''')
s=s.replace('int(C.size())*loss/100','int(round(C.size()*loss/100.))')
s=s.replace('int(U.size())*loss/100','int(round(U.size()*loss/100.))').replace('int(W.size())*loss/100','int(round(W.size()*loss/100.))')
Path('active.cpp').write_text(s)
s=Path('analyze.py').read_text().replace('scores.csv','active.csv').replace('means.csv','live_means.csv').replace('se.csv','live_se.csv')
Path('active_stats.py').write_text(s)
