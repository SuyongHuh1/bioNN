"""굳힌 언어 모델에 기억을 잇는다. 모델은 가르치지 않는다. 증거는 후보 답의 로그 점수에 더하고(정리 1), 견주는 쪽은 같은 기억을 글로 읽힌다.
python3 lm.py 모델.gguf 세계 첫시드 배움 시험 결과.pkl"""
import sys, os, time, pickle; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0,str(H)); from gain import *
COLOR = ('red','blue','green','yellow')
LOOK = (('a ripe tomato','a fire engine','a ripe strawberry','a stop sign'),('a clear sky','the deep sea','denim jeans','a sapphire'),('fresh grass','a lime','spinach leaves','a frog'),('a lemon','a ripe banana','a sunflower','an egg yolk'))
SIT = ['the door opens','the door closes','the temperature drops','the temperature rises','the fan stops','the fan starts','a card is inserted','a card is removed','the battery is low','the battery is full','the network goes down','the network comes back','the lid is lifted','the lid is shut','the alarm rings','the alarm is silenced','the belt slows','the belt speeds up','the tank is empty','the tank is full','the switch is pressed','the switch is released','a part is loaded','a part is unloaded','the pressure falls','the pressure climbs','the motor idles','the motor stalls','the timer ends','the timer begins','the valve opens','the valve closes']
def unit(a): return 'ABCDEFGHJKLMNPQRSTUVWXYZ'[a%24]+str(10+a//24)
def clue(W):      # AI가 보는 것: 정답의 색을 에둘러 말하는 증언. 22%는 다른 색을 말한다
    r = np.random.default_rng(abs(W['s'])+9); y = W['y']; bad = r.random(len(y)) < .22; v = np.where(bad,(y+r.integers(1,V,len(y)))%V,y); return [LOOK[k][r.integers(4)] for k in v],v
HEAD = "<|im_start|>system\nYou answer briefly.<|im_end|>\n<|im_start|>user\nEach machine has a lamp that is red, blue, green or yellow. Its color depends on the machine and on the situation. A witness who saw the lamp is wrong about one time in four.\n"
def story(W, i, seen, notes=''):      # 물음의 꼴은 개발 시드 5, 6에서 글로 읽히는 쪽에도 가장 좋은 것으로 골랐다
    a,g,_ = W['Q'][i]; return f"{HEAD}{notes}Machine {unit(a)}, when {SIT[g]}. Witness: \"The lamp was the same color as {seen}.\"\nWhat color is the lamp of {unit(a)} now?<|im_end|>\n<|im_start|>assistant\nThe witness saw the color of {seen}, so the lamp is"
def notes_own(W, i):
    a,g,_ = W['Q'][i]; z = [(v,t >= len(W['e1'])) for t,(b,q,v) in enumerate(W['e1']+W['e2']) if b == a and q == g]
    return f"Past records of {unit(a)} when {SIT[g]}: "+(', '.join(COLOR[v]+(' (recent)' if n else '') for v,n in z) or 'none')+'.\n'
def notes_near(W, i, top=20):      # near()와 같은 순서로 고른 닮은 기계 스물의 기록
    a,g,_ = W['Q'][i]; A,G = W['A'],W['G']
    if '_h' not in W:
        h = defaultdict(list); [h[b,q].append((t,v)) for t,(b,q,v) in enumerate(W['e1']+W['e2'])]; B = np.full((A,G),-1); [B.__setitem__(k,x[-1][1]) for k,x in h.items()]; W['_h'] = h,B
    h,B = W['_h']; both = (B[a] >= 0)&(B >= 0); both[:,g] = False; n = both.sum(1); k = ((B == B[a])&both).sum(1); z = (k-n/V)/np.sqrt(n+3); z[a] = -9; out = []
    for b in [b for b in np.argsort(-z) if h.get((b,g)) and b != a][:top]: t,v = h[b,g][-1]; out.append(f"{k[b]}/{n[b]} {COLOR[v]}{' (recent)' if t >= len(W['e1']) else ''}")
    return notes_own(W,i)+f"Lamps of the 20 machines most similar to {unit(a)} when {SIT[g]}, each with how often it matched {unit(a)} in other situations: "+', '.join(out)+'.\n'
class LM:
    def __init__(s, path, ctx=1536): from llama_cpp import Llama; s.m = Llama(path,n_ctx=ctx,n_threads=os.cpu_count(),n_batch=512,logits_all=False,verbose=False); s.id = [s.m.tokenize(b' '+c.encode(),add_bos=False) for c in COLOR]; assert all(len(x) == 1 for x in s.id); s.id = [x[0] for x in s.id]
    def score(s, text):      # 앞 물음과 겹치는 앞부분은 다시 읽지 않는다. 토큰 수는 전부 센다
        import llama_cpp as Z; t = s.m.tokenize(text.encode(),add_bos=False,special=True); k = 0; old = getattr(s,'old',[])
        while k < min(len(t),len(old))-1 and t[k] == old[k]: k += 1
        s.m.n_tokens = k; s.m.eval(t[k:]); s.old = t; L = np.ctypeslib.as_array(Z.llama_get_logits_ith(s.m.ctx,-1),shape=(s.m.n_vocab(),)).astype(float); L -= np.logaddexp.reduce(L); return L[s.id],len(t)
def ask(lm, W, text, J):
    see,_ = clue(W); f = dict(none=lambda W,i:'',own=notes_own,near=notes_near)[text]; Z = [lm.score(story(W,i,see[i],f(W,i))) for i in J]; return np.array([z[0] for z in Z]),np.array([z[1] for z in Z])
def memory(j):
    s,wk = j; W = world(s,**wk); m = live(W,fair=1,rest=20); Vo = [voices(m,a,g) for a,g,_ in W['Q']]; return W,{'기억 없음':none(W),'그 칸만':exact(W),'검색 스물':near(W,20),'Q3 답 하나':answer(W,m),'Q3 증거':dated(W,m,Vo)}
def pick(W, n): return np.sort(np.random.default_rng(abs(W['s'])+77).permutation(len(W['Q']))[:n])      # 물음은 종류를 보지 않고 뽑는다
if __name__ == '__main__':      # 세계 첫시드: 앞의 a개는 배움, 뒤의 b개는 시험. 글로 읽히는 쪽은 배움 가운데 c개로 눈금을 맞춘다
    path,name,lo,a,b,c,n,out = sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8]),sys.argv[8]
    with ProcessPoolExecutor(os.cpu_count()) as ex: R = list(ex.map(memory,[(lo+i,WORLD[name]) for i in range(a+b)]))
    lm = LM(path); D = []
    for i,(W,M) in enumerate(R):
        t = time.time(); J = pick(W,n); d = dict(s=W['s'],y=W['y'][J],c=np.array(W['c'])[J],said=clue(W)[1][J],M={k:v[J] for k,v in M.items()},none=ask(lm,W,'none',J))
        if c and (i < c or i >= a): d['own'] = ask(lm,W,'own',J); d['near'] = ask(lm,W,'near',J)
        D.append(d); print(name,i+1,'/',a+b,round(time.time()-t),'초',flush=True); pickle.dump(dict(cut=a,D=D,name=name,model=Path(path).name),open(out,'wb'))
