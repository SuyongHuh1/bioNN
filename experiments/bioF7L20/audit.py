# analysis.py와 코드를 나누지 않고 등록한 물음을 다시 센다
import csv,math
rows=list(csv.reader(open('cases.csv')));h=rows[0];rows=rows[1:]
def g(t,a,k):return [float(r[h.index(k)]) for r in sorted((r for r in rows if r[0]==t and r[1]==a),key=lambda r:int(r[2]))]
def ci(x):
    n=len(x);m=sum(x)/n;s=math.sqrt(sum((v-m)**2 for v in x)/(n-1));return round(m,2),round(m-4*s/math.sqrt(n),2),round(m+4*s/math.sqrt(n),2)
d=lambda t,a,b,k:[p-q for p,q in zip(g(t,a,k),g(t,b,k))]
L=lambda t,a:[p+q for p,q in zip(g(t,a,'near_links'),g(t,a,'long_links'))]
w=lambda t,a,n:[l/(s/100*n*15) for l,s in zip(L(t,a),g(t,a,'steps'))]
print(1,ci(d('c24','stim-only','branch','spread')));print(2,ci(d('c24','branch','no-yield','own')));print(3,ci(d('c24','cell','L12','own')))
print(4,ci(d('c24','cell','branch','own')));print(5,ci(d('c24','cell','branch','steps')));print(6,ci([p/q for p,q in zip(L('c24','one'),L('c24','branch'))]))
print(7,ci(d('c24','one','L12','own')),ci(d('c24','one','branch','own')));print(8,ci(d('c24','one','L12','steps')));print(9,ci([p-q for p,q in zip(w('c24','one',24),w('c8','one',8))]))
