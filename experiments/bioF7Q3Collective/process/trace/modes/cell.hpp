// Only the path to NEXT voltage changes. Reads are simultaneous.
struct NonFinite{};
char design;
bool cutEdge=false;
struct Audit{
    float peak=0;
    double worst=0;
    long long calls=0, used=0;
    bool study=false;
    void feature(const Vec& f){
        double k=1;
        for(double v:f)k+=v*v;
        if(!isfinite(k))throw NonFinite{};
        worst=max(worst,k/32);
    }
    void emit(ostream& os,bool bad=false){
        os<<','<<peak<<','<<worst<<','<<used<<','<<calls<<','<<bad<<'\n';
    }
} audit;
template<char D>
void advanceImpl(Vec& z,Vec old,const float* u,float strength){
    static constexpr float gains[]={.25f,.5f,.625f,.75f};
    int use=0;
    for(int j=0;j<DIM;j++){
        float v=strength*u[j],a=.5f*old[j];
        if constexpr(D=='R'||D=='V'){
            float g=D=='R'?.75f:gains[(j/2)%4];
            a+=(j%2?-g:g)*old[j^1];use++;
        }
        if constexpr(D=='K'||D=='A'||D=='S'||D=='T'){
            if(D!='K'&&v==0)a=(31.f/32)*old[j];
            else if(D!='S'&&!cutEdge){
                int nbr=(j&~3)+((j+1)&3);
                float g=(D=='T'&&j%4==3?7.f:-7.f)/16;
                a+=g*old[nbr];use++;
            }
        }
        z[j]=a+v;
        if(!isfinite(z[j]))throw NonFinite{};
        audit.peak=max(audit.peak,abs(z[j]));
    }
    if(audit.study){audit.calls++;audit.used+=use;}
}
void advanceState(Vec& z,const float* u,float strength){
    switch(design){
    case 'L':return advanceImpl<'L'>(z,z,u,strength);
    case 'R':return advanceImpl<'R'>(z,z,u,strength);
    case 'V':return advanceImpl<'V'>(z,z,u,strength);
    case 'K':return advanceImpl<'K'>(z,z,u,strength);
    case 'U':
    case 'A':return advanceImpl<'A'>(z,z,u,strength);
    case 'S':return advanceImpl<'S'>(z,z,u,strength);
    case 'T':return advanceImpl<'T'>(z,z,u,strength);
    default:abort();
    }
}
