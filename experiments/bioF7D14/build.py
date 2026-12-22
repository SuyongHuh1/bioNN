from pathlib import Path
s=Path('../bioF7D13/run.cpp').read_text()
s=s.replace('int writes=0;', '''int writes=0;
     static Brain ctrl;ctrl=b;
     auto dest=b.valid;mt19937 pr(9700000+seed);shuffle(dest.begin(),dest.end(),pr);
     int mp[4096];for(size_t j=0;j<dest.size();j++)mp[b.valid[j]]=dest[j];''')
s=s.replace('static Brain z;z=b;', 'static Brain z;z=step==129?ctrl:b;').replace('memcmp(z.w,b.w','memcmp(z.w,step==129?ctrl.w:b.w')
s=s.replace('mask:{0,1,2,4,8,15}','mask:{0}').replace("cout<<i<<','<<mask", """int nout=0;for(int q:z.outs)for(int t=14;t<22;t++)nout+=ref[t+3][q]!=z.x[t+3][q];
          cout<<i<<','<<nout""")
s=s.replace('writes++;','''writes++;
        int j=mp[q];int &cw=ctrl.w[j/8][j%8];cw=3*ctrl.sg[j/8][j%8]-cw;
        assert(abs(w)==abs(cw));''').replace('if(++step%64==0)snapshot(step);','if(++step==128){snapshot(128);snapshot(129);}')
Path('run.cpp').write_text(s)
