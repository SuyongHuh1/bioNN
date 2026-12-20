// Transport delays, independent 256 lanes. Only score selected lanes.
struct Tags { vector<B> early,any,staticV,shortV;
 Tags(int n):early(n),any(n),staticV(n),shortV(n){} };
Tags events(Net& n,const vector<Row>& start,const S& a,Row dest,const vector<int>& delay){
 int N=12*n.d;Tags t(N);
 vector<Row> h=start;vector<array<B,5>> queue(N);
 vector<B> touched(N);vector<array<B,5>> recent(N);
 vector<Row> expected(n.d+1);expected[0]=dest;
 for(int i=0;i<N;i++)expected[1+i/12][i%12]=n.cell(i,expected[i/12],a[i]);
 for(int r=0;r<=4*n.d+1;r++){
  vector<Row> diff(n.d+1);
  if(!r){for(int j=0;j<8;j++)diff[0][j]=h[0][j]^dest[j];h[0]=dest;}
  bool later=false;
  for(int i=0;i<N;i++){
   int l=i/12,k=i%12;
   B& slot=queue[i][r%5];
   if(r>=delay[i]){
     diff[l+1][k]=slot^h[l+1][k];h[l+1][k]=slot;
   }
   B x;
   for(int j=0;j<8;j++)x|=diff[l][n.src[i][j]];
   recent[i][r%5]=x;touched[i]|=x;
   B y=diff[l+1][k],inh;
   for(auto &b:recent[i])inh|=b;
   t.early[i]|=y&~inh;t.any[i]|=y;
   t.shortV[i]|=y&~(x|recent[i][(r+4)%5]);
   queue[i][(r+delay[i])%5]=n.cell(i,h[l],a[i]);
  }
 }
 assert(h==expected);
 for(int i=0;i<N;i++)t.staticV[i]=t.any[i]&~touched[i];
 return t;
}
