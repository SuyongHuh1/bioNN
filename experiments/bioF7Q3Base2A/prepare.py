from pathlib import Path
root=Path('../bioF7Q3Base1')
out=Path('build')
out.mkdir(exist_ok=True)
for name in ('model.hpp','tasks.hpp','probe.hpp'):
    text=(root/name).read_text()
    if name=='model.hpp':
        text=text.replace('struct Circuit {','struct Circuit {\n    float rho=1.f,target=1.f;')
        old='s.w[j]+=.09667f*(x-s.w[j]);'
        assert text.count(old)==1
        text=text.replace(old,'if(rho==1.f) '+old+' else s.w[j]+=.09667f*(x-s.w[j]*(rho+(1.f-rho)*x));')
        assert text.count(".02848f*.004726f")==1
        text=text.replace(".02848f*.004726f",".02848f*.004726f*target")
    (out/name).write_text(text)
