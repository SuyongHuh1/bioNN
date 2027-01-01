static int stage, bits;
static void approx(float *x){
    // Rounded gap in eighths, clipped at 6. The table is built offline.
    static constexpr unsigned char lut[]={TABLE_VALUES};
    float top=*max_element(x,x+4);
    unsigned a[4],sum=0;
    for(int v=0;v<4;v++){a[v]=lut[int(min(48.f,(top-x[v])*8+.5f))];sum+=a[v];}
    for(int v=0;v<4;v++){
        unsigned rem=a[v],code=0;
        for(int j=0;j<bits;j++){
            rem<<=1;code<<=1;
            if(rem>=sum){code++;rem-=sum;}
        }
        x[v]=ldexpf(float(code+(2*rem>=sum)),-bits);
    }
}
// Model a dyadic coefficient by its signed shift-add expansion. The
// multiplicand remains float; this is not a bit-true full circuit.
static float mul(float a,float b){
    if(stage<3)return a*b;
    int code=lroundf(ldexpf(a,bits));
    float s=0;
    for(int j=abs(code);j;j>>=1){
        if(j&1)s+=b;
        b+=b;
    }
    return ldexpf(code<0?-s:s,-bits);
}
static float bucket(float lit,float top){
    if(top<=0)return 0;
    if(lit>=.75f*top)return 1;
    if(lit>=.375f*top)return .5f;
    if(lit>=.1875f*top)return .25f;
    if(lit>=.09375f*top)return .125f;
    return 0;
}
static float scaled(float scale,float lr,float x){
    if(stage!=4)return lr*x;
    return .1f*(lr==0?0:scale*x);
}
