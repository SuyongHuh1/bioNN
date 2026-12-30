"""design.py -> KiCad 7 회로도(kicad/board-a.kicad_sch와 장 다섯), PDF, 네트리스트. 만든 네트리스트를 다시 읽어 design.py와 핀 하나까지 같은지 본다."""
import uuid, subprocess, re, shutil; from pathlib import Path; from design import *
Z = Path(__file__).resolve().parent; K = Z/'kicad'; shutil.rmtree(K,ignore_errors=True); K.mkdir(); G = 2.54
u = lambda *a: str(uuid.uuid5(uuid.NAMESPACE_URL,'/'.join(map(str,('board-a',)+a)))); FX = '(effects (font (size 1.27 1.27)))'; HID = '(effects (font (size 1.27 1.27)) hide)'
q = lambda s: '"'+str(s).replace('"','\\"')+'"'; f = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')
def pin(n, name, x, y, a, t='passive', l=G): return f'(pin {t} line (at {f(x)} {f(y)} {a}) (length {f(l)}) (name {q(name)} {FX}) (number {q(n)} {FX}))'
def shape(p):      # 모양과 핀의 자리: (이름, 그림, {장치의 조각: {핀: (x,y,왼쪽인가)}})
    ref,kind,val,_,_,_,pins = p
    if kind == 'R': return 'R','(symbol "R_1_1" (rectangle (start -2.54 1.016) (end 2.54 -1.016) (stroke (width 0.254) (type default)) (fill (type none))) '+pin(1,'~',-5.08,0,0)+pin(2,'~',5.08,0,180)+')',{1:{1:(-5.08,0,1),2:(5.08,0,0)}}
    if kind == 'C': return 'C','(symbol "C_1_1" (polyline (pts (xy -0.6 2) (xy -0.6 -2)) (stroke (width 0.5) (type default)) (fill (type none))) (polyline (pts (xy 0.6 2) (xy 0.6 -2)) (stroke (width 0.5) (type default)) (fill (type none))) '+pin(1,'~',-5.08,0,0,l=4.48)+pin(2,'~',5.08,0,180,l=4.48)+')',{1:{1:(-5.08,0,1),2:(5.08,0,0)}}
    if kind == 'OPA':
        n = 'DUAL_'+re.sub(r'\W','_',val); s = ''; at = {}
        for i,(o,m,pl) in enumerate(((1,2,3),(7,6,5)),1): s += f'(symbol "{n}_{i}_1" (polyline (pts (xy -5.08 5.08) (xy 5.08 0) (xy -5.08 -5.08) (xy -5.08 5.08)) (stroke (width 0.254) (type default)) (fill (type background))) '+pin(pl,'+',-7.62,2.54,0,'input')+pin(m,'-',-7.62,-2.54,0,'input')+pin(o,'~',7.62,0,180,'passive')+')'; at[i] = {pl:(-7.62,2.54,1),m:(-7.62,-2.54,1),o:(7.62,0,0)}
        s += f'(symbol "{n}_3_1" (rectangle (start -2.54 2.54) (end 2.54 -2.54) (stroke (width 0.254) (type default)) (fill (type background))) '+pin(8,'V+',-5.08,0,0)+pin(4,'V-',5.08,0,180)+')'; at[3] = {8:(-5.08,0,1),4:(5.08,0,0)}; return n,s,at
    n = 'BOX_'+ref; k = sorted(pins)
    if ref in ('J3','J2','J4'): L,Rt = k[::2],k[1::2]
    elif ref == 'J1' or len(k) == 1: L,Rt = [],k
    else: h = (len(k)+1)//2; L,Rt = k[:h],k[h:][::-1]
    m = max(len(L),len(Rt)); W = 5.08 if len(k) == 1 else 10.16; top = (m-1)//2*G; at = {**{a:(-W-G,top-i*G,1) for i,a in enumerate(L)},**{a:(W+G,top-i*G,0) for i,a in enumerate(Rt)}}
    s = f'(symbol "{n}_1_1" (rectangle (start {-W} {f(top+G)}) (end {W} {f(top-m*G)}) (stroke (width 0.254) (type default)) (fill (type background))) '+''.join(pin(a,pins[a][0],x,y,0 if l else 180) for a,(x,y,l) in at.items())+')'; return n,s,{1:at}
EN = {1:'Supply and reference voltages',2:'16 memristors and their switches',3:'Row routing, two cells, write/measure amp',4:'Two answer lines and comparators',5:'To the DE10-Nano'}; root = u('root'); sheets = {i:u('sheet',i) for i in PAGES}; H = f'(kicad_sch (version 20230121) (generator board_a) '
def page(i):
    lib = {}; body = []; x,y = 45.72,17.78; col = 78.74; order = sorted((p for p in PARTS if p[5] == i),key=lambda p:(p[1] in 'RC',p[1] == 'C'))
    for p in order:
        ref,kind,val,fp,key,_,pins = p; n,s,at = shape(p); lib.setdefault(n,f'(symbol {q("boarda:"+n)} (pin_numbers {"hide" if kind in "RC" else ""}) (pin_names (offset 0.5) {"hide" if kind in "RC" else ""}) (in_bom yes) (on_board yes) (property "Reference" "{ref[0]}" (at 0 0 0) {FX}) (property "Value" {q(n)} (at 0 0 0) {FX}) (property "Footprint" "" (at 0 0 0) {HID}) (property "Datasheet" "" (at 0 0 0) {HID}) {s})'.replace('(pin_numbers )',''))
        for unit,pp in at.items():
            ys = [v[1] for v in pp.values()]; up,dn = max(ys)+7.62,-min(ys)+5.08
            if kind in 'RC': up,dn = 5.08,2.54
            if y+up+dn > (160 if x > 170 else 192): y = 17.78; x += col
            y = round((y+up)/G)*G; cy = y; ty = cy-(max(ys)+(3.2 if kind in 'RC' else 6.6 if kind == 'OPA' and unit < 3 else 4.2))
            body.append(f'(symbol (lib_id {q("boarda:"+n)}) (at {f(x)} {f(cy)} 0) (unit {unit}) (in_bom yes) (on_board yes) (dnp no) (uuid {u(ref,unit)}) (property "Reference" {q(ref)} (at {f(x-3)} {f(ty)} 0) {FX}) (property "Value" {q(val)} (at {f(x+3)} {f(ty)} 0) (effects (font (size 1.27 1.27)) (justify left))) (property "Footprint" {q(fp)} (at {f(x)} {f(cy)} 0) {HID}) (property "Datasheet" "" (at {f(x)} {f(cy)} 0) {HID}) '+''.join(f'(pin {q(a)} (uuid {u(ref,unit,a)})) ' for a in pp)+f'(instances (project "board-a" (path "/{root}/{sheets[i]}" (reference {q(ref)}) (unit {unit})))))')
            for a,(px,py,l) in pp.items():
                net = pins[a][1]; X,Y = x+px,cy-py
                if net is None: body.append(f'(no_connect (at {f(X)} {f(Y)}) (uuid {u("nc",ref,a)}))'); continue
                e = X-G if l else X+G; body.append(f'(wire (pts (xy {f(X)} {f(Y)}) (xy {f(e)} {f(Y)})) (stroke (width 0) (type default)) (uuid {u("w",ref,a)}))'); body.append(f'(global_label {q(net)} (shape passive) (at {f(e)} {f(Y)} {180 if l else 0}) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify {"right" if l else "left"})) (uuid {u("l",ref,a)}) (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {f(e)} {f(Y)} 0) {HID}))')
            y = cy+dn
    return H+f'(uuid {u("page",i)}) (paper "A4") (title_block (title {q(f"Board A {i}/5  {EN[i]}")}) (date "2026-12-30") (rev "0.1")) (lib_symbols {" ".join(lib.values())}) {" ".join(body)})'
for i in PAGES: (K/f'p{i}.kicad_sch').write_text(page(i))
r = H+f'(uuid {root}) (paper "A4") (title_block (title "Board A") (date "2026-12-30") (rev "0.1")) (lib_symbols) '
for i,t in PAGES.items(): r += f'(sheet (at 40.64 {f(20.32+25.4*i-20.32)}) (size 101.6 15.24) (fields_autoplaced) (stroke (width 0.15) (type solid)) (fill (color 0 0 0 0)) (uuid {sheets[i]}) (property "Sheetname" {q(f"{i}. {EN[i]}")} (at 40.64 {f(25.4*i-.7)} 0) (effects (font (size 1.8 1.8)) (justify left bottom))) (property "Sheetfile" "p{i}.kicad_sch" (at 40.64 {f(25.4*i+15.8)} 0) (effects (font (size 1.27 1.27)) (justify left top))) (instances (project "board-a" (path "/{root}" (page "{i+1}"))))) '
(K/'board-a.kicad_sch').write_text(r+f'(sheet_instances (path "/" (page "1"))))'); (K/'board-a.kicad_pro').write_text('{"meta":{"filename":"board-a.kicad_pro","version":1},"schematic":{"legacy_lib_dir":"","legacy_lib_list":[]}}')
for a in (['pdf','-o','schematic.pdf'],['netlist','-o','board-a.net']): x = subprocess.run(['kicad-cli','sch','export',a[0],a[1],str(Z/a[2]),str(K/'board-a.kicad_sch')],capture_output=True,text=True); print(a[0],x.returncode,(x.stdout+x.stderr)[-300:])
t = (Z/'board-a.net').read_text(); t = t[t.index('(nets'):]; got = {}
for b in t.split('(net (code')[1:]: name = re.search(r'\(name "([^"]*)"',b)[1]; got[name.lstrip('/')] = sorted(re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"',b))
want = {k:sorted(v) for k,v in nets().items()}; got = {k:v for k,v in got.items() if not k.startswith('unconnected')}; print('KiCad가 읽은 선',len(got),'적은 선',len(want),'핀까지 같음',got == want); print([(k,got.get(k),want.get(k)) for k in set(got)|set(want) if got.get(k) != want.get(k)][:4])
