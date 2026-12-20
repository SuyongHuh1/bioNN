from pathlib import Path
s=Path("race.cpp").read_text()
i=s.index("vector<Mode> modes")
j=s.index("int main")
s=s[:i]+'''vector<Mode> modes={{"central",0,0},{"ideal",0,0},{"delay01",.05,.1},{"layer",.05,-3},{"wave001",.05,.01},{"wave005",.05,.05},{"wave01",.05,.1},{"wave05",.05,.5}};
'''+s[j:]
s=s.replace('deep?"deep.csv":"base.csv"','"wave.csv"').replace('deep?1000:800','deep?1100:800').replace('deep?1100:1000','deep?1200:1000')
s=s.replace('else if(m.delay==-1){','''else if(m.name=="layer"||m.name.substr(0,4)=="wave"){
 // Earliest layer pulse travels one hop in m.delay, then local inhibition takes 0.1.
 vector<double> arrival(d,INFINITY);
 for(int i=0;i<K;i++)arrival[i/36]=min(arrival[i/36],times[i]);
 if(m.delay>0){
 for(int l=1;l<d;l++)arrival[l]=min(arrival[l],arrival[l-1]+m.delay);
 for(int l=d-2;l>=0;l--)arrival[l]=min(arrival[l],arrival[l+1]+m.delay);
 }
 for(int i=0;i<K;i++)if(times[i]<arrival[i/36]+.1)fire.push_back(i);
 }
 else if(m.delay==-1){''')
Path('wave.cpp').write_text(s)
