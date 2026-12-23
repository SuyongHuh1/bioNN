exec(open('/tmp/p5/h.py').read())
for m,k,pc in ((1024,8,1),(2048,8,1),(1024,16,.25),(1024,16,1)):
    for e in (0,.01,.03):
        if m==2048 and e==.01: continue
        go('%d/%d 자리 %g 입구 %g'%(m,k,pc,e),'MA',m,'KA',k,'PC',pc,*(('EI',e) if e else ()))
