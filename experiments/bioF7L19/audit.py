# analysis.py와 코드를 나누지 않고 여덟 물음의 차이와 구간을 다시 센다
import csv,math
rows=list(csv.reader(open('cases.csv')));h=rows[0];rows=rows[1:]
def g(t,a,k):return [float(r[h.index(k)]) for r in sorted((r for r in rows if r[0]==t and r[1]==a),key=lambda r:int(r[2]))]
def ci(x):
    n=len(x);m=sum(x)/n;s=math.sqrt(sum((v-m)**2 for v in x)/(n-1));return round(m,2),round(m-4*s/math.sqrt(n),2),round(m+4*s/math.sqrt(n),2)
d=lambda t,a,b,k:[p-q for p,q in zip(g(t,a,k),g(t,b,k))]
L=lambda t,a:[p+q for p,q in zip(g(t,a,'near_links'),g(t,a,'long_links'))]
w=lambda t,a,n:[l/(s/100*n*15) for l,s in zip(L(t,a),g(t,a,'steps'))]
print(1,ci(d('c24','branch','L12','own')));print(2,ci(d('c16','branch','random','own')),ci(d('c24','branch','random','own')))
print(3,ci([p/q for p,q in zip(L('c24','branch'),L('c24','every'))]));print(4,ci(d('c24','branch','every','own')));print(5,ci(d('c24','branch','every','steps')))
print(6,ci(g('c8','branch','own')),ci(g('c24','branch','own')))
print(7,ci([p/q for p,q in zip(g('c24','branch-thin','long_links'),g('c24','branch-thin','near_links'))]))
print(8,ci([p-q for p,q in zip(w('c24','branch',24),w('c8','branch',8))]))
