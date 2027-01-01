 auto emit=[](auto x){cout.write(reinterpret_cast<const char*>(&x),sizeof(x));};
 emit(seed);emit(kind);
 for(int a=0;a<4;a++)emit(b.m.base.ask(a,0));
 for(int j=0;j<192;j++)emit(b.m.base.u[j]);
 for(int reset=0;reset<2;reset++)for(int i=0;i<256;i++){
    State z{};unsigned char y=0;
    for(int j=0;j<4;j++){
        if(reset)z={};
        y|=b.m.step(dig(i,j),0,z)<<(2*j);
    }
    emit(y);
 }
 return;
