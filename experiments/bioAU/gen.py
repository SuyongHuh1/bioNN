from pathlib import Path
s=Path('au.cpp').read_text().replace('2700;seed<2780','2800;seed<2880')
s=s.replace('{"own","random","half","shuffle","clean","cleanhalf"}','{"own","mask","clamp","shrink","joint","corr","corrslow","corrmask","corrclamp"}')
s=s.replace('double delta=target-(activity(history,i)&tr).count()/128.;','''if((mode=="mask"||mode=="corrmask")&&damaged[i]==n.init[i])continue;
 int layer=i/12;
 bool clamp=mode=="clamp"||mode=="corrclamp";
 auto &inputs=clamp?ref[layer]:history[layer];
 B y=clamp?n.cell(i,inputs,a[i]):activity(history,i);
 B y0=activity(ref,i);
 double basic=target-(y&tr).count()/128.;
 double p=(mode=="corrslow"||mode=="shrink")?.015:.12;''')
s=s.replace('if(u(g)<.12*abs(delta)', '''double delta=basic;
 if(mode=="joint"||mode.rfind("corr",0)==0){
 B x=inputs[n.src[i][k]],x0=ref[layer][n.src[i][k]];
 if(n.inv[i]>>k&1){x.flip();x0.flip();}
 if(mode=="joint")delta=(int((x0&y0&tr).count())-int((x&y&tr).count()))/128.;
 else delta=(int(((x^y)&tr).count())-int(((x0^y0)&tr).count()))/128.;
 }
 if(u(g)<p*abs(delta)''')
Path('follow.cpp').write_text(s)
