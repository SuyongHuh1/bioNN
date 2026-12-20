from pathlib import Path
s=Path('follow.cpp').read_text()
s=s[:s.index(' vector<string> modes')]+''' int faults=atoi(argv[4]);
 vector<string> modes={"paired","adapt","longak","ak"};
 for(auto mode:modes)for(int blocks:{8,16}){
 if((mode=="paired"||mode=="adapt")&&blocks==16)continue;
 string kind=mode=="longak"?"long":mode=="ak"?"adapt":mode;
 bool ak=mode=="longak"||mode=="ak";
 '''+s[s.index(' auto surv='):]
s=s.replace('toggle(goal,idx[1]);','toggle(goal,idx[1]);').replace('flip(goal,idx[0]);flip(goal,idx[1]);','for(int f=0;f<atoi(argv[4]);f++)flip(goal,idx[f]);')
s=s.replace('tie(3,idx)','tie(faultsN,idx)').replace('masks{}','masks{}').replace('B,16>,3','B,16>,4').replace('r<3','r<faultsN').replace('3*blocks','faultsN*blocks').replace('3*K*blocks','faultsN*K*blocks').replace('3*(128','faultsN*(128').replace('384+nonempty','128*faultsN+nonempty').replace('int start=','int faultsN=atoi(argv[4])==4?4:3;int start=')
Path('extend.cpp').write_text(s)
