struct NonFinite{};
// One state per existing component. A pair reads both OLD voltages.
char design='L';
bool breakEdge=false;
const float rho=sqrtf(13.f)/4;
const float drive=(1.f-rho)/rho;
struct Audit{
    float peak=0;
    double worst=0;
    bool bad=false;
    void feature(const Vec& f){
        double k=1;
        for(float v:f)k+=double(v)*v;
        worst=max(worst,k/32.);
        bad|=!isfinite(k);
    }
} audit;
template<char D> inline float updateVoltage(const Vec& prev,int j,float u){
    const float x=prev[j];
    if constexpr(D=='R'){
        if(breakEdge)return .5f*x+u;
        return .5f*x+(j%2?-.75f:.75f)*prev[j^1]+u;
    }
    if constexpr(D=='H')return .5f*x+(j%2?-.25f:.25f)*x+u;
    if constexpr(D=='C')return rho*x+drive*u;
    return .5f*x+u;
}
inline void advance(Vec& z,const Vec& old,const array<bool,DIM>& dead,const float *input,float strength){
    auto batch=[&](auto type){
        for(int j=0;j<DIM;j++){
            z[j]=dead[j]?0:updateVoltage<decltype(type)::value>(old,j,strength*input[j]);
            audit.peak=max(audit.peak,fabs(z[j]));
            audit.bad|=!isfinite(z[j]);
        }
    };
    switch(design){
    case 'R':batch(integral_constant<char,'R'>{});break;
    case 'H':batch(integral_constant<char,'H'>{});break;
    case 'C':batch(integral_constant<char,'C'>{});break;
    default:assert(design=='L');batch(integral_constant<char,'L'>{});
    }
}
