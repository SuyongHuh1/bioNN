from pathlib import Path
s=Path('assoc.cpp').read_text()
s=s.replace('ofstream c("context"+to_string(id)+".csv"),r("reuse"+to_string(id)+".csv");','ofstream c("probe"+to_string(id)+".csv");')
s=s[:s.index(' c<<"seed')] + ''' c<<"seed,gap,mode,rev,before,during,late,partner,align,win,both\\n";
''' +s[s.index(' for(int seed='):]
s=s[:s.index(' for(int h:{0,1})')]+'''
 State y[2];int before=0,early=0,late=0,partner=0;
 Result v[2];
 for(int h=0;h<2;h++){y[h]=z;y[h].rest(64);prime(y[h],n,h,gap,false);v[h]=probe(z,n,t,rev^h,h,gap);}
 for(int i=0;i<128;i++)for(int j=0;j<3;j++)before+=y[0].x[3-j][i]!=y[1].x[3-j][i];
 for(int b=0;b<2;b++){State q[2]={y[0],y[1]};
 for(int l=0;l<10;l++){
 for(auto &w:q)w.step(n,3,0,b,-1,l<6,false,-2);
 for(int i=0;i<128;i++)if(q[0].x[l%4][i]!=q[1].x[l%4][i]){
 if(i>=16){if(l<2)early++;else late++;}else if(i%2&&l>=2)partner++;}
 }}
 c<<seed<<','<<gap<<','<<mode<<','<<rev<<','<<before<<','<<early<<','<<late<<','<<partner<<','<<(v[0].sim+v[1].sim)/2<<','<<(v[0].win+v[1].win)/2<<','<<(v[0].sim>0&&v[1].sim>0)<<'\\n';
 }
 }
 }
}
'''
Path('diag.cpp').write_text(s)
