"""Ten or so machines of a kind. One of them, and only one, is seen to do something else, 1 to 16 times; or 16 times by eight of them. What do the others of its kind say afterwards?"""
import sys, json; from world import *; from concurrent.futures import ProcessPoolExecutor
P_ = ('odds','fair','aim','echo','dim','later','age','stale','wow','calm_','gain','slow','base','g_','rate')
def f(j):
    n,k,s = j; k = dict(k); rest = k.pop('rest',2); out = {}
    for who,times in ((1,1),(1,4),(1,16),(2,8),(4,4),(8,2)):
        s += int(__import__("os").environ.get("FROM","1220000")); r = np.random.default_rng(s); A,G,K = 128,16,4; kind = r.integers(0,K,A); rule = r.integers(0,1000,(K,G)); put5(**({'part':3 if k.get('odds',.02) else 0}|{x:k[x] for x in k if x in P_})); m = Mem(A,G,s,**{x:v for x,v in k.items() if x not in P_})
        e = [(a,g,int(rule[kind[a],g])) for a in range(A) for g in range(G)]*(2 if len(sys.argv) < 5 else int(sys.argv[4])); random.Random(s).shuffle(e); m.live(e,8); m.live([],rest); mates = np.where(kind == 0)[0]; g = 3; bad = mates[:who]; new = 5000
        e = [(int(a),g,new) for _ in range(times) for a in bad]; step = int(sys.argv[3]) if len(sys.argv) > 3 else 4; [m.live(e[i:i+step],1) for i in range(0,len(e),step)]; m.live([],4); a = [m.ask(b,g)[0] for b in mates[who:]]; own = [m.ask(int(b),g)[0] for b in bad]; w = f'{who}대×{times}'
        out[w+' 겪은 쪽 새 답'] = 100*np.mean([x == new for x in own]); out[w+' 다른 기기: 옛 답'] = 100*np.mean([x == rule[0,g] for x in a]); out[w+' 새 답'] = 100*np.mean([x == new for x in a]); out[w+' 답 못함'] = 100*np.mean([x is None for x in a])
    return n,out
import random
if __name__ == '__main__':
    S = json.loads(sys.argv[1]); o = defaultdict(list)
    with ProcessPoolExecutor(__import__("os").cpu_count()) as ex: [o[n].append(r) for n,r in ex.map(f,[(n,k,s) for n,k in S.items() for s in range(int(sys.argv[2]))])]
    for n,g in o.items(): print(n,' | '.join(f"{k} {np.mean([x[k] for x in g]):.0f}" for k in g[0]))
