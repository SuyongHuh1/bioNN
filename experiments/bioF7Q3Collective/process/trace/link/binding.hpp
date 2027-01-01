using U=vector<float>;
State advanceZ(State z,int a,const U&u){
 for(int d=0;d<DIM;d++)z[d]=.5f*z[d]+u[a*DIM+d];
 return z;
}
State encode(Hist h,const U&u){
 State z{};for(int a:h)z=advanceZ(z,a,u);return z;
}
float gapZ(const State&a,const State&b){
 float s=0;for(int i=0;i<DIM;i++)s+=abs(a[i]-b[i]);return s/DIM;
}
struct Key{
 State w{};bool on=false;
 void learn(const State&z){
  if(!on){w=z;on=true;}
  else for(int d=0;d<DIM;d++)w[d]+=.25f*(z[d]-w[d]);
 }
 float dist(const State&z)const{return on?gapZ(w,z):1.e6f;}
};
struct Mark{
 Key k[5];
 float dist(const State&z,int duration)const{
  float best=1.e6f;
  for(int j=0;j<duration;j++)best=min(best,k[j].dist(z));
  return best;
 }
};
