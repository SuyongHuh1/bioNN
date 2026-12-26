from pathlib import Path
root=Path('../bioF7Q3Base1')
out=Path('build')
out.mkdir(exist_ok=True)
for name in ('model.hpp','tasks.hpp'):
    text=(root/name).read_text()
    if name=='model.hpp':
        text=text.replace('struct Circuit {','struct Circuit {\n    float rho=1.f,amp=1.f;')
        old='s.w[j]+=.09667f*(x-s.w[j]);'
        assert text.count(old)==1
        text=text.replace(old,'if(rho==1.f) '+old+' else s.w[j]+=.09667f*(x-s.w[j]*(rho+(1.f-rho)*x));')
        assert text.count("threshold*.9f")==1
        text=text.replace("threshold*.9f","threshold*.9f*amp")
        text=text.replace('float rho=', '''int flags=3;
    bool pay=false;
    bool allow(int i,int j)const{
        if(i<192&&j>=192&&j<384)return flags&2;
        if(i>=192&&i<384&&j>=384&&j<480)return flags&1;
        return true;
    }
    float rho=''')
        assert text.count('if(i==p||')==text.count('w[q]*=')==1
        text=text.replace('if(i==p||','if(!allow(p,i)||i==p||').replace('w[q]*=', 'if(pay||allow(i,q))w[q]*=')
    (out/name).write_text(text)
