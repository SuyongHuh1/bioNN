import csv,glob
def read(root,old):
 out={};slots={}
 for f in sorted(glob.glob(root+'/raw/*.csv')):
  for r in csv.reader(open(f)):
   if r[0]=='K':
    s,i,*j=map(int,r[1:]);slots[s,i]=j
   elif r[0]=='H':
    s,v,h,t,u,a,w,b=map(int,r[1:])
   else:
    i,n,p,*d=map(int,r)
    if old and (n or t==64):continue
    k=s,v,h,t,u,a,i
    assert k not in out and (s,i) in slots and len(d)==22 and d[:9]==[0]*8+[1]
    out[k]=(w,b,p,d,n)
 return slots,out
def verify():
 slots,x=read('../bioF7D13',True);slots2,y=read('.',False)
 assert slots==slots2 and len(slots)==512 and len(x)==24576 and len(y)==40960
 for k,r in x.items():
  assert r[:4]==y[k][:4],k
  s,v,h,t,u,a,i=k
  if t==128:assert y[s,v,h,129,u,a,i][0]==r[0]
 for w,b,p,d,n in y.values():
  assert b%2==p%2==0 and 0<=n<=sum(d[14:]) and 2*n>=abs(p-b) and (2*n-abs(p-b))%4==0
 return y
if __name__=='__main__':print('OK',len(verify()))
