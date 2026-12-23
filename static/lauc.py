"""Puzzle Hall: Sudoku, KenKen, Math Maze, Cross Math and Pinball Recall.

Run:  pip install flask  &&  python app.py   then open http://127.0.0.1:5000
Python generates every puzzle; the browser handles play and checking.
"""
import random
from math import prod
from flask import Flask, jsonify, request, render_template_string

app = Flask(__name__)
SCORES = []  # in-memory pinball leaderboard


# ---------------------------------------------------------------- Sudoku
def count(g, limit=2):
    """Count solutions (stops at limit) using fewest-candidates-first search."""
    best = None
    for i in range(81):
        if g[i] == 0:
            r, c = divmod(i, 9)
            used = {g[r * 9 + k] for k in range(9)} | {g[k * 9 + c] for k in range(9)} | {
                g[(r // 3 * 3 + a) * 9 + c // 3 * 3 + b] for a in range(3) for b in range(3)}
            cand = [v for v in range(1, 10) if v not in used]
            if best is None or len(cand) < len(best[1]):
                best = (i, cand)
                if len(cand) <= 1:
                    break
    if best is None:
        return 1
    i, cand = best
    n = 0
    for v in cand:
        g[i] = v
        n += count(g, limit - n)
        g[i] = 0
        if n >= limit:
            break
    return n


def make_sudoku(level):
    def perm():
        return [b * 3 + i for b in random.sample(range(3), 3) for i in random.sample(range(3), 3)]
    R, C, D = perm(), perm(), random.sample(range(1, 10), 9)
    sol = [D[(3 * (R[r] % 3) + R[r] // 3 + C[c]) % 9] for r in range(9) for c in range(9)]
    puzzle, holes = sol[:], 0
    goal = {"easy": 38, "medium": 46, "hard": 52}.get(level, 38)
    for i in random.sample(range(81), 81):
        if holes >= goal:
            break
        keep = puzzle[i]
        puzzle[i] = 0
        if count(puzzle[:], 2) == 1:
            holes += 1
        else:
            puzzle[i] = keep
    return {"puzzle": puzzle, "solution": sol}


# ---------------------------------------------------------------- KenKen
def make_kenken(n):
    base, rows, cols = random.sample(range(1, n + 1), n), random.sample(range(n), n), random.sample(range(n), n)
    sol = [[base[(rows[r] + cols[c]) % n] for c in range(n)] for r in range(n)]
    owner = [[-1] * n for _ in range(n)]
    cages = []
    cells = [(r, c) for r in range(n) for c in range(n)]
    random.shuffle(cells)
    for r, c in cells:
        if owner[r][c] >= 0:
            continue
        cid, group = len(cages), [(r, c)]
        owner[r][c] = cid
        want = random.choice([1, 2, 2, 2, 3, 3])
        while len(group) < want:
            opts = [(a + da, b + db) for a, b in group for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if 0 <= a + da < n and 0 <= b + db < n and owner[a + da][b + db] < 0]
            if not opts:
                break
            p = random.choice(opts)
            owner[p[0]][p[1]] = cid
            group.append(p)
        vals = [sol[a][b] for a, b in group]
        if len(vals) == 1:
            op, t = "", vals[0]
        else:
            hi, lo = max(vals), min(vals)
            choices = ["+", "×"]
            if len(vals) == 2:
                choices.append("−")
                if hi % lo == 0:
                    choices.append("÷")
            op = random.choice(choices)
            t = {"+": sum(vals), "×": prod(vals), "−": hi - lo, "÷": hi // lo}[op]
        cages.append({"cells": [list(p) for p in group], "op": op, "t": t})
    return {"n": n, "cages": cages, "sol": [x for row in sol for x in row]}


# ------------------------------------------------------------- Math Maze
def maze_eval(grid, path):
    v, op = None, None
    for i in path:
        x = grid[i]
        if isinstance(x, int):
            v = x if v is None else v + x if op == "+" else v - x if op == "−" else v * x
        else:
            op = x
    return v


def random_path(n):
    goal, path, seen = n * n - 1, [0], {0}

    def dfs(i):
        if i == goal:
            return True
        r, c = divmod(i, n)
        nb = [(r + a) * n + c + b for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
              if 0 <= r + a < n and 0 <= c + b < n]
        random.shuffle(nb)
        for j in nb:
            if j not in seen:
                seen.add(j)
                path.append(j)
                if dfs(j):
                    return True
                path.pop()
        return False
    dfs(0)
    return path


def make_maze(n=5):
    while True:
        grid = [random.randint(1, 9) if (i // n + i % n) % 2 == 0 else random.choice("+−×") for i in range(n * n)]
        path = random_path(n)
        t = maze_eval(grid, path)
        if 0 < t <= 200 and len(path) <= 13:
            return {"n": n, "grid": grid, "target": t, "path": path}


# ------------------------------------------------------------ Cross Math
def ap(x, o, y):
    return x + y if o == "+" else x - y if o == "-" else x * y


def calc(a, o1, b, o2, c):
    if o2 == "*" and o1 != "*":
        return ap(a, o1, ap(b, "*", c))
    return ap(ap(a, o1, b), o2, c)


def make_cross():
    while True:
        v = [random.randint(1, 9) for _ in range(9)]
        rops = [[random.choice("+-*") for _ in range(2)] for _ in range(3)]
        cops = [[random.choice("+-*") for _ in range(2)] for _ in range(3)]
        rres = [calc(v[3 * r], *rops[r][:1], v[3 * r + 1], rops[r][1], v[3 * r + 2]) for r in range(3)]
        cres = [calc(v[c], cops[c][0], v[3 + c], cops[c][1], v[6 + c]) for c in range(3)]
        if all(0 <= x <= 150 for x in rres + cres):
            blank = set(random.sample(range(9), 5))
            return {"given": [0 if i in blank else x for i, x in enumerate(v)], "sol": v,
                    "rops": rops, "cops": cops, "rres": rres, "cres": cres}


# ------------------------------------------------------------------ API
@app.get("/api/sudoku")
def api_sudoku():
    return jsonify(make_sudoku(request.args.get("d", "easy")))


@app.get("/api/kenken")
def api_kenken():
    return jsonify(make_kenken(min(6, max(3, request.args.get("n", 4, type=int)))))


@app.get("/api/maze")
def api_maze():
    return jsonify(make_maze())


@app.get("/api/cross")
def api_cross():
    return jsonify(make_cross())


@app.route("/api/scores", methods=["GET", "POST"])
def api_scores():
    if request.method == "POST":
        d = request.get_json(silent=True) or {}
        s = d.get("score")
        if isinstance(s, int) and 0 <= s < 1000:
            SCORES.append({"name": (str(d.get("name") or "Anonymous"))[:16], "score": s})
    return jsonify(sorted(SCORES, key=lambda x: -x["score"])[:5])


@app.get("/")
def index():
    return render_template_string(PAGE)


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Puzzle Hall</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&family=Bricolage+Grotesque:wght@600;800&display=swap">
<style>
:root{--ink:#17213B;--paper:#E7ECF2;--card:#fff;--teal:#0E7C86;--amber:#F4B63F;--red:#D2495B;--green:#2E9E5B;--line:#C5CEDA;--soft:#F0F3F7}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.45 "Atkinson Hyperlegible",system-ui,sans-serif;display:grid;grid-template-columns:210px 1fr;min-height:100vh}
nav{background:var(--ink);padding:24px 14px;display:flex;flex-direction:column;gap:4px}
nav b{font:800 24px "Bricolage Grotesque",sans-serif;color:#fff;padding:0 10px 18px}
nav button{all:unset;cursor:pointer;color:#B9C3D8;padding:10px;border-left:4px solid transparent;border-radius:2px}
nav button:hover{color:#fff}
nav button[aria-current=true]{color:#fff;border-left-color:var(--amber);background:#232F52}
main{padding:28px clamp(14px,4vw,48px)}
h1{font:800 clamp(30px,5vw,46px)/1.05 "Bricolage Grotesque",sans-serif;margin:0 0 6px}
#how{margin:0 0 20px;max-width:60ch;color:#42506E}
button,select,input{font:inherit}
.bar{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0;align-items:center}
.bar button,.pad button{background:var(--ink);color:#fff;border:0;border-radius:6px;padding:8px 14px;cursor:pointer}
.bar button.ghost,.pad button.ghost{background:#fff;color:var(--ink);border:1px solid var(--ink)}
.bar select,.bar input{padding:7px 10px;border:1px solid var(--ink);border-radius:6px;background:#fff}
button:focus-visible,.cell:focus-visible,canvas:focus-visible{outline:3px solid var(--amber);outline-offset:2px}
.pad{display:flex;flex-wrap:wrap;gap:6px;width:min(92vw,468px)}
.pad button{min-width:44px;height:44px;flex:1;font-weight:700}
.grid{display:grid;width:min(92vw,468px);aspect-ratio:1;background:var(--card);border:3px solid var(--ink)}
.cell{display:flex;align-items:center;justify-content:center;border:1px solid var(--line);font-size:clamp(16px,5vw,28px);cursor:pointer;position:relative;user-select:none;font-variant-numeric:tabular-nums}
.sudoku{grid-template-columns:repeat(9,1fr)}
.given{font-weight:700;background:var(--soft);cursor:default}
.sel{background:#FFE9B0!important}
.bad{color:var(--red)}
.br{border-right:3px solid var(--ink)}.bb{border-bottom:3px solid var(--ink)}
.kt{border-top:3px solid var(--ink)}.kr{border-right:3px solid var(--ink)}.kb{border-bottom:3px solid var(--ink)}.kl{border-left:3px solid var(--ink)}
.tag{position:absolute;top:2px;left:4px;font-size:clamp(10px,2.6vw,13px);font-weight:700;color:var(--teal)}
.maze{grid-template-columns:repeat(5,1fr);gap:4px;background:none;border:0;padding:0}
.maze .cell{border:2px solid var(--ink);border-radius:8px;background:#fff;font-weight:700}
.maze .op{background:var(--soft);color:var(--teal);border-radius:50%}
.maze .on{background:var(--teal);color:#fff;border-color:var(--teal)}
.maze .end{border-color:var(--amber);box-shadow:inset 0 0 0 3px var(--amber)}
.xm{grid-template-columns:repeat(7,1fr);background:none;border:0}
.xm .cell{border:0;cursor:default}
.xm .num{border:2px solid var(--ink);background:#fff;cursor:pointer;margin:3px}
.xm .num.given{background:var(--soft);cursor:default}
.xm .res{font-weight:700}
.xm .ok{color:var(--green)}.xm .no{color:var(--red)}
.stat{display:flex;gap:22px;margin:14px 0;font-weight:700}
.stat span{font-size:1.3em;font-variant-numeric:tabular-nums}
canvas.pin{width:min(92vw,360px);height:auto;background:var(--ink);border-radius:18px;border:4px solid #2B3A66;cursor:pointer;touch-action:manipulation}
ol{padding-left:22px;margin:6px 0}
#msg{min-height:1.6em;margin-top:14px;font-weight:700}
#msg.ok{color:var(--green)}#msg.bad{color:var(--red)}
@media(max-width:760px){body{grid-template-columns:1fr}nav{flex-direction:row;overflow-x:auto;padding:10px}nav b{display:none}nav button{white-space:nowrap;border-left:0;border-bottom:4px solid transparent}nav button[aria-current=true]{border-bottom-color:var(--amber)}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
</style></head>
<body>
<nav id="nav"><b>Puzzle Hall</b></nav>
<main><h1 id="title"></h1><p id="how"></p><div id="stage"></div><div id="msg" role="status"></div></main>
<script>
const $=s=>document.querySelector(s);
const h=(t,a={},...k)=>{const e=document.createElement(t);for(const[n,v]of Object.entries(a)){if(n=='class')e.className=v;else if(n.startsWith('on'))e[n]=v;else e.setAttribute(n,v)}k.flat().forEach(x=>e.append(x));return e};
const say=(t,ok)=>{const m=$('#msg');m.textContent=t;m.className=ok===undefined?'':ok?'ok':'bad'};
const btn=(t,f,c='')=>h('button',{class:c,onclick:f},t);
const bar=(...k)=>h('div',{class:'bar'},...k);
const pick=(opts,cur,f)=>h('select',{onchange:e=>f(e.target.value)},...opts.map(([v,l])=>h('option',{value:v,...(v==cur?{selected:''}:{})},l)));
const keypad=(n,f)=>h('div',{class:'pad'},...Array.from({length:n},(_,i)=>btn(i+1,()=>f(String(i+1)))),btn('Erase',()=>f(''),'ghost'));
const api=async u=>(await fetch(u)).json();
let keyHandler=null;addEventListener('keydown',e=>keyHandler&&keyHandler(e));
const digitKey=f=>e=>{if(/^[1-9]$/.test(e.key))f(e.key);else if(e.key=='Backspace'||e.key=='Delete')f('')};

/* ---------- Sudoku ---------- */
async function sudoku(st){
 let d='easy',D,v,sel=-1;const board=h('div',{class:'grid sudoku'});
 const clash=i=>{const x=v[i];if(!x)return false;const r=i/9|0,c=i%9;return v.some((y,j)=>{if(j==i||y!=x)return false;const a=j/9|0,b=j%9;return a==r||b==c||((a/3|0)==(r/3|0)&&(b/3|0)==(c/3|0))})};
 const draw=()=>board.replaceChildren(...v.map((x,i)=>{const r=i/9|0,c=i%9;let k='cell';if(D.puzzle[i])k+=' given';if(i==sel)k+=' sel';if(clash(i))k+=' bad';if(c%3==2&&c<8)k+=' br';if(r%3==2&&r<8)k+=' bb';return h('div',{class:k,onclick:()=>{sel=i;draw()}},x||'')}));
 const put=s=>{if(sel<0||D.puzzle[sel])return;v[sel]=+s;draw()};
 const load=async()=>{D=await api('/api/sudoku?d='+d);v=D.puzzle.slice();sel=-1;draw();say('')};
 keyHandler=digitKey(put);
 st.append(board,bar(btn('New puzzle',load),pick([['easy','Easy'],['medium','Medium'],['hard','Hard']],d,x=>{d=x;load()}),
  btn('Check',()=>{const e=v.filter(x=>!x).length,w=v.filter((x,i)=>x&&x!=D.solution[i]).length;
   if(!e&&!w)say('Solved. Every row, column and box is right.',true);else say(w?`${w} wrong, ${e} empty.`:`${e} cells still empty. Nothing wrong so far.`,!w)}),
  btn('Hint',()=>{if(sel>=0&&!D.puzzle[sel]){v[sel]=D.solution[sel];draw()}else say('Select an empty cell first.',false)},'ghost')),keypad(9,put));
 load();
}

/* ---------- KenKen ---------- */
async function kenken(st){
 let n=4,D,v,sel=-1,own;const board=h('div',{class:'grid'}),padBox=h('div');
 const dup=i=>{const x=v[i];if(!x)return false;const r=i/n|0,c=i%n;return v.some((y,j)=>j!=i&&y==x&&((j/n|0)==r||j%n==c))};
 const cageOk=c=>{const a=c.cells.map(([r,q])=>v[r*n+q]);if(a.some(x=>!x))return null;const s=a.reduce((p,x)=>p+x,0),m=a.reduce((p,x)=>p*x,1),hi=Math.max(...a),lo=Math.min(...a);return c.op==''?a[0]==c.t:c.op=='+'?s==c.t:c.op=='×'?m==c.t:c.op=='−'?hi-lo==c.t:hi/lo==c.t};
 const draw=()=>{board.style.gridTemplateColumns=`repeat(${n},1fr)`;board.replaceChildren(...v.map((x,i)=>{const r=i/n|0,c=i%n,k=own[i],cg=D.cages[k];
  const edge=(a,b)=>{const rr=r+a,cc=c+b;return rr<0||cc<0||rr>=n||cc>=n||own[rr*n+cc]!==k};
  let cl='cell'+(edge(-1,0)?' kt':'')+(edge(0,1)?' kr':'')+(edge(1,0)?' kb':'')+(edge(0,-1)?' kl':'');if(i==sel)cl+=' sel';if(dup(i))cl+=' bad';
  const first=Math.min(...cg.cells.map(([a,b])=>a*n+b))==i;
  return h('div',{class:cl,onclick:()=>{sel=i;draw()}},first?h('span',{class:'tag'},cg.t+cg.op):'',x||'')}))};
 const put=s=>{if(sel<0)return;v[sel]=+s;draw()};
 const load=async()=>{D=await api('/api/kenken?n='+n);v=Array(n*n).fill(0);own={};D.cages.forEach((c,k)=>c.cells.forEach(([r,q])=>own[r*n+q]=k));sel=-1;padBox.replaceChildren(keypad(n,put));draw();say('')};
 keyHandler=digitKey(x=>{if(+x<=n)put(x)});
 st.append(board,bar(btn('New puzzle',load),pick([[4,'4 × 4'],[5,'5 × 5'],[6,'6 × 6']],n,x=>{n=+x;load()}),
  btn('Check',()=>{const e=v.filter(x=>!x).length,d=v.some((_,i)=>dup(i)),bad=D.cages.filter(c=>cageOk(c)===false).length;
   if(!e&&!d&&!bad)say('Solved. Every cage and line checks out.',true);else say([e&&`${e} empty`,d&&'repeated digits in a row or column',bad&&`${bad} cage${bad>1?'s':''} off`].filter(Boolean).join(', ')+'.',false)}),
  btn('Hint',()=>{if(sel>=0){v[sel]=D.sol[sel];draw()}else say('Select a cell first.',false)},'ghost')),padBox);
 load();
}

/* ---------- Math Maze ---------- */
async function mathmaze(st){
 let D,path=[];const board=h('div',{class:'grid maze'}),stat=h('div',{class:'stat'});
 const ev=p=>{let v=null,op=null;p.forEach(i=>{const x=D.grid[i];if(typeof x=='number')v=v===null?x:op=='+'?v+x:op=='−'?v-x:v*x;else op=x});return v};
 const goal=()=>D.n*D.n-1;
 const draw=(show)=>{const p=show||path;board.replaceChildren(...D.grid.map((x,i)=>h('div',{class:'cell'+(typeof x!='number'?' op':'')+(p.includes(i)?' on':'')+(i==goal()?' end':''),tabindex:0,onclick:()=>step(i)},x)));
  stat.replaceChildren(h('div',{},'Total ',h('span',{},ev(p)??'–')),h('div',{},'Target ',h('span',{},D.target)))};
 const step=i=>{const last=path[path.length-1];
  if(!path.length){if(i!=0)return say('Start at the top-left number.',false);path=[0]}
  else if(i==last)path.pop();
  else{const r=i/D.n|0,c=i%D.n,lr=last/D.n|0,lc=last%D.n;if(path.includes(i)||Math.abs(r-lr)+Math.abs(c-lc)!=1)return;path.push(i)}
  draw();say('');
  if(path[path.length-1]==goal()){const t=ev(path);t==D.target?say('You reached the target.',true):say(`Ended on ${t}, not ${D.target}. Undo and try another route.`,false)}};
 const load=async()=>{D=await api('/api/maze');path=[];draw();say('')};
 st.append(stat,board,bar(btn('New maze',load),btn('Undo',()=>{path.pop();draw();say('')},'ghost'),btn('Reset',()=>{path=[];draw();say('')},'ghost'),btn('Show a route',()=>{draw(D.path);say('One valid route is highlighted.')},'ghost')));
 load();
}

/* ---------- Cross Math ---------- */
async function crossmath(st){
 let D,v,sel=-1;const board=h('div',{class:'grid xm'});
 const ap=(x,o,y)=>o=='+'?x+y:o=='-'?x-y:x*y;
 const calc=(a,o1,b,o2,c)=>o2=='*'&&o1!='*'?ap(a,o1,ap(b,'*',c)):ap(ap(a,o1,b),o2,c);
 const sym=o=>o=='*'?'×':o=='-'?'−':'+';
 const rowOk=r=>{const a=v.slice(3*r,3*r+3);return a.some(x=>!x)?null:calc(a[0],D.rops[r][0],a[1],D.rops[r][1],a[2])==D.rres[r]};
 const colOk=c=>{const a=[v[c],v[3+c],v[6+c]];return a.some(x=>!x)?null:calc(a[0],D.cops[c][0],a[1],D.cops[c][1],a[2])==D.cres[c]};
 const st2=k=>k===null?'':k?' ok':' no';
 const draw=()=>{const cs=[];for(let r=0;r<7;r++)for(let c=0;c<7;c++){let t='',k='cell';
  if(r%2==0&&c%2==0&&c<5){const i=(r/2)*3+c/2;t=v[i]||'';k+=' num'+(D.given[i]?' given':'')+(i==sel?' sel':'');cs.push(h('div',{class:k,onclick:()=>{if(!D.given[i]){sel=i;draw()}}},t));continue}
  if(r%2==0&&c%2==1&&c<5)t=sym(D.rops[r/2][(c-1)/2]);
  else if(r%2==1&&c%2==0&&c<5)t=sym(D.cops[c/2][(r-1)/2]);
  else if((r%2==0&&c==5)||(r==5&&c%2==0&&c<5))t='=';
  else if(r%2==0&&c==6){t=D.rres[r/2];k+=' res'+st2(rowOk(r/2))}
  else if(r==6&&c%2==0&&c<5){t=D.cres[c/2];k+=' res'+st2(colOk(c/2))}
  cs.push(h('div',{class:k},t))}board.replaceChildren(...cs)};
 const put=s=>{if(sel>=0){v[sel]=+s;draw();if([0,1,2].every(r=>rowOk(r))&&[0,1,2].every(c=>colOk(c)))say('Every equation balances.',true);else say('')}};
 const load=async()=>{D=await api('/api/cross');v=D.given.slice();sel=-1;draw();say('')};
 keyHandler=digitKey(put);
 st.append(board,bar(btn('New puzzle',load),btn('Hint',()=>{if(sel>=0){v[sel]=D.sol[sel];draw()}else say('Select an empty square first.',false)},'ghost')),keypad(9,put));
 load();
}

/* ---------- Pinball Recall ---------- */
async function pinball(st){
 const W=360,H=500,B=[[90,130],[270,130],[180,235],[90,345],[270,345]],C=['#F4B63F','#2FB6C2','#EE6F83','#9C8CFF','#5CD08B'],F=[262,330,392,494,587];
 const cv=h('canvas',{width:W,height:H,class:'pin',tabindex:0,'aria-label':'Pinball table'}),x=cv.getContext('2d');
 const stat=h('div',{class:'stat'}),board=h('ol'),name=h('input',{placeholder:'Your name',maxlength:16});
 let ball,glow=[0,0,0,0,0],seq=[],pos=0,state='idle',actx;
 const home=()=>ball={x:W-30,y:H-50};home();
 const sleep=ms=>new Promise(r=>setTimeout(r,ms));
 const beep=i=>{try{actx=actx||new AudioContext();const o=actx.createOscillator(),g=actx.createGain();o.frequency.value=F[i];o.type='triangle';g.gain.setValueAtTime(.18,actx.currentTime);g.gain.exponentialRampToValueAtTime(.001,actx.currentTime+.35);o.connect(g).connect(actx.destination);o.start();o.stop(actx.currentTime+.36)}catch(e){}};
 const hit=i=>{glow[i]=1;beep(i)};
 const move=(px,py,ms)=>new Promise(res=>{const s={...ball},t0=performance.now();const f=()=>{const k=Math.min(1,(performance.now()-t0)/ms),e=k*k*(3-2*k);ball.x=s.x+(px-s.x)*e;ball.y=s.y+(py-s.y)*e-Math.sin(k*Math.PI)*30;k<1?requestAnimationFrame(f):(ball.x=px,ball.y=py,res())};f()});
 const draw=()=>{if(!cv.isConnected)return;x.clearRect(0,0,W,H);
  x.strokeStyle='#2B3A66';x.lineWidth=3;x.beginPath();x.moveTo(W-52,60);x.lineTo(W-52,H-20);x.stroke();
  x.strokeStyle='#8FA0C8';x.lineWidth=8;x.lineCap='round';x.beginPath();x.moveTo(95,H-40);x.lineTo(150,H-18);x.moveTo(W-95-52,H-40);x.lineTo(W-150-52,H-18);x.stroke();
  B.forEach(([bx,by],i)=>{glow[i]*=.95;x.save();x.shadowColor=C[i];x.shadowBlur=glow[i]*40;x.fillStyle=C[i];x.globalAlpha=.35+.65*glow[i];x.beginPath();x.arc(bx,by,34,0,7);x.fill();x.restore();x.strokeStyle=C[i];x.lineWidth=4;x.beginPath();x.arc(bx,by,34,0,7);x.stroke()});
  x.fillStyle='#E8EEF9';x.beginPath();x.arc(ball.x,ball.y,11,0,7);x.fill();requestAnimationFrame(draw)};
 const refresh=async()=>{const s=await api('/api/scores');board.replaceChildren(...(s.length?s:[{name:'No scores yet',score:''}]).map(r=>h('li',{},`${r.name}${r.score!==''?' — '+r.score:''}`)))};
 const level=()=>stat.replaceChildren(h('div',{},'Path length ',h('span',{},seq.length)));
 const round=async()=>{state='show';seq.push(Math.floor(Math.random()*5));level();say('Watch the ball…');await sleep(500);for(const i of seq){await move(B[i][0],B[i][1],450);hit(i);await sleep(250)}state='input';pos=0;say('Your turn. Tap the bumpers in the same order.')};
 const over=async()=>{state='idle';const s=seq.length-1;say(`Missed. You recalled ${s} step${s==1?'':'s'}.`,false);await fetch('/api/scores',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({score:s,name:name.value})});refresh()};
 cv.onclick=async e=>{if(state!='input')return;const b=cv.getBoundingClientRect(),px=(e.clientX-b.left)*W/b.width,py=(e.clientY-b.top)*H/b.height;
  const i=B.findIndex(([bx,by])=>Math.hypot(px-bx,py-by)<42);if(i<0)return;state='busy';await move(B[i][0],B[i][1],180);hit(i);
  if(i!=seq[pos])return over();pos++;if(pos==seq.length){say('Path cleared.',true);await sleep(700);round()}else state='input'};
 const start=()=>{if(state=='show'||state=='busy')return;seq=[];home();round()};
 st.append(stat,cv,bar(btn('Launch',start),name),h('div',{},h('b',{},'Top recalls'),board));
 level();refresh();draw();say('Press Launch. The ball visits bumpers in a growing order; repeat it.');
}

const games=[['sudoku','Sudoku','Fill every row, column and 3×3 box with 1–9, no repeats.',sudoku],
 ['kenken','KenKen','Fill the grid so no number repeats in a row or column. Each outlined cage must hit its target using its operation.',kenken],
 ['maze','Math Maze','Trace a route from the top-left to the gold square. Numbers and operators alternate, and the total is worked left to right. Land on the target.',mathmaze],
 ['cross','Cross Math','Fill the empty squares with 1–9 so every row and column equation is true. Multiplication goes first.',crossmath],
 ['pinball','Pinball Recall','Watch the ball bounce off bumpers, then repeat the same order from memory. The path grows one bumper each round.',pinball]];
function show(id){const g=games.find(x=>x[0]==id)||games[0];keyHandler=null;location.hash=g[0];
 document.querySelectorAll('nav button').forEach(b=>b.setAttribute('aria-current',b.dataset.id==g[0]));
 $('#title').textContent=g[1];$('#how').textContent=g[2];say('');const s=$('#stage');s.replaceChildren();g[3](s)}
games.forEach(g=>$('#nav').append(h('button',{'data-id':g[0],onclick:()=>show(g[0])},g[1])));
show(location.hash.slice(1));
</script></body></html>"""

if __name__ == "__main__":
    app.run(debug=True)