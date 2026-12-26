from pathlib import Path
exec(Path('../bioF7Q3Relay4/prepare.py').read_text())
p=Path('build/model.hpp')
s=p.read_text().replace('vector<float> w,v','vector<float> pr=vector<float>(N),w,v').replace('int flags=3;', 'int flags=3; bool ep=false;')
s=s.replace('observer.input(i,exc,inhib);','observer.input(i,exc,inhib); if(ep)s.pr[i]=s.pr[i]*leak[i]+exc;')
s=s.replace('if(learn)for(int i:fired)for(int p=0;p<N;p++){','''if(learn)for(int i:fired){
            float er=ep?max(0.f,1-.6f*s.pr[i]/max(.2f,threshold+s.adapt[i]-.02848f+s.slow)):1;
            s.pr[i]=0;
            for(int p=0;p<N;p++){''').replace('else s.w[j]+=.09667f*','else s.w[j]+=.09667f*er*').replace('        for(int i:fired){\n            float *w','        }\n        for(int i:fired){\n            float *w')
p.write_text(s)
