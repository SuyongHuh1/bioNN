if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); P = dict(ref=1,mineok=1,one=1,judge=0)
    for A,gp in ((2048,0),(2048,2),(4096,2)):
        for n,v in (('기준',{}),('옮김',dict(move=.3)),('두 얼굴',dict(faces=1)),('예외',dict(exc=.1)),('우연 20%',dict(chance=.2))):
            if A == 4096 and n in ('예외','기준'): continue
            print(f"\n단서 {A}, {'붐빔' if gp == 0 else '보통'}, {n}"); w = dict(A=A,gap=gp,naps=20 if A == 4096 else 5,**v); show([('앞 회로',w,P,0),('고친 회로',w,{},0),('  강하 없음',w,dict(rho=0),0)],range(lo,lo+(1 if A == 4096 else N)))
