s=open('../bioAU/control.cpp').read().replace('2900','3000').replace('2980','3080')
s=s[:s.index(' B oldmask')]+''' B oldmask,newmask,shared;int size=64;
 for(int i=0;i<64;i++){oldmask.set(keys[i]);newmask.set(keys[i<split?i:i+64]);if(i<split)shared.set(keys[i]);}
 vector<int>perm(keys.begin(),keys.begin()+split);mt19937 pg(seed+100*d);shuffle(perm.begin(),perm.end(),pg);
 vector<B> scrambled(N);
 for(int i=0;i<N;i++)for(int j=0;j<split;j++)scrambled[i][keys[j]]=activity(ref,i)[perm[j]];
 for(string mode:{"jointgate","paired","shuffle","ungated"}){
'''+s[s.index(' bool clean='):]
s=s.replace('if(r==0||r==8||r==32||r==64)','if(r==0||r==64)')
s=s[:s.index(' double target=')]+''' int layer=i/12;auto &inputs=history[layer];
 B y=activity(history,i),y0=activity(ref,i),valid=shared;
 if(mode=="shuffle")y0=scrambled[i];
 double penalty=0;
 for(int z=0;z<8;z++){
 int j=n.src[i][z];
 if(mode=="jointgate")penalty+=abs(int((ref[layer][j]&oldmask).count())-int((inputs[j]&newmask).count()))/64.;
 else if(mode!="ungated")valid&=~(ref[layer][j]^inputs[j]);
 }
 double p=.12;
 for(int k=0;k<8;k++){
 B x=inputs[n.src[i][k]],x0=ref[layer][n.src[i][k]];
 if(n.inv[i]>>k&1){x.flip();x0.flip();}
 double delta;
 if(mode=="jointgate")delta=(int((x0&y0&oldmask).count())-int((x&y&newmask).count()))/64.;
 else delta=(int((x&y0&valid).count())-int((x&y&valid).count()))/64.;
'''+s[s.index(' if(u(g)'):]
open('aw.cpp','w').write(s)
