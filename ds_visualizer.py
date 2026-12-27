"""Visual Lab - animated data structures, sorting, AI search and IS cryptography.

get_ds_lab_html() returns one self-contained HTML page (HTML + CSS + JavaScript).
main.py shows it inside the "Visual Lab" tool with streamlit.components.v1.html().
Nothing here needs the internet or an API key - the animations run in the browser.

Contents (pseudocode shown in C++):  Array, Stack, Queue, Circular Queue,
Singly / Doubly / Circular Singly / Circular Doubly Linked List, Binary Tree,
Binary Search Tree, Bubble / Insertion / Selection / Quick / Merge Sort.
AI (pseudocode shown in Python): DFS and Iterative Deepening (trees),
Uniform Cost and Bidirectional Search (graphs), Minimax and Alpha-Beta (game trees).
Students can grow / shrink the pictures, make random ones, or type their own.
"""

DS_LAB_HEIGHT = 1700   # the page shrinks itself to its content, but never grows past this

DS_LAB_HTML = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');
:root{--ink:#13213f;--muted:#64748b;--line:#e2e8f0;--ac:#4f7be0;--ad:#3b5fc4;--al:#e3ecff;
--good:#16a34a;--ok:#0d9488;--mid:#d97706;--warn:#ea580c;--bad:#dc2626;}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:transparent;font-family:'Plus Jakarta Sans',system-ui,'Segoe UI',sans-serif;color:var(--ink)}
.app{padding:4px 2px 18px}
/* ---- navigation ---- */
.cats{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:10px}
.cat{border:0;cursor:pointer;display:flex;align-items:center;gap:8px;padding:10px 18px;border-radius:14px;font:700 14px 'Plus Jakarta Sans',sans-serif;
 color:var(--cc);background:#fff;border:1.5px solid var(--cl);box-shadow:0 6px 14px -10px rgba(7,26,61,.5);transition:.2s}
.cat:hover{transform:translateY(-2px)}
.cat.on{color:#fff;background:linear-gradient(135deg,var(--cc),var(--cd));border-color:transparent;box-shadow:0 12px 22px -12px var(--cc)}
.items{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px}
.item{border:1.5px solid var(--line);background:#fff;cursor:pointer;padding:7px 15px;border-radius:999px;font:600 13px 'Plus Jakarta Sans',sans-serif;color:#334155;transition:.2s}
.item:hover{border-color:var(--ac);color:var(--ad)}
.item.on{background:var(--al);border-color:var(--ac);color:var(--ad);box-shadow:inset 0 0 0 1px var(--ac)}
/* ---- header ---- */
.hd{display:flex;flex-wrap:wrap;gap:12px 16px;align-items:center;padding:16px 20px;border-radius:20px;margin-bottom:14px;
 background:linear-gradient(120deg,var(--al),#fff 70%);border:1px solid #fff;box-shadow:0 14px 30px -22px rgba(7,26,61,.5),inset 0 1px 0 #fff}
.hd .ic{width:58px;height:58px;flex:none;border-radius:18px;display:grid;place-items:center;font-size:28px;color:#fff;
 background:linear-gradient(135deg,var(--ac),var(--ad));box-shadow:0 12px 22px -10px var(--ac),inset 0 1px 0 rgba(255,255,255,.4)}
.hd h2{margin:0;font:700 26px 'Fraunces',Georgia,serif;color:var(--ink);letter-spacing:-.01em}
.hd p{margin:3px 0 0;color:#475569;font-size:13.5px;line-height:1.5;max-width:700px}
.hd .use{font-size:12px;color:var(--ad);font-weight:700;margin-top:4px}
.badges{display:flex;gap:8px;flex-wrap:wrap;flex:1 1 100%;margin-top:2px}
.bd{padding:6px 12px;border-radius:12px;background:#fff;border:1px solid var(--line);font-size:11px;color:var(--muted);font-weight:700;text-transform:uppercase;letter-spacing:.06em;text-align:center}
.bd b{display:block;font:700 15px 'JetBrains Mono',ui-monospace,Consolas,monospace;letter-spacing:0;text-transform:none;margin-top:1px}
.good{color:var(--good)}.ok{color:var(--ok)}.mid{color:var(--mid)}.warn{color:var(--warn)}.bad{color:var(--bad)}.info{color:var(--ad)}
/* ---- stage ---- */
.stagecard{position:relative;border-radius:22px;background:#fff;border:1px solid var(--line);padding:10px;margin-bottom:12px;
 box-shadow:0 18px 40px -26px rgba(7,26,61,.45),inset 0 1px 0 #fff;
 background-image:radial-gradient(circle,#dbe4f3 1px,transparent 1.4px);background-size:22px 22px}
#wrap{overflow-x:auto;overflow-y:hidden}
#sizer{position:relative;margin:0 auto}
#app{display:flow-root}
#stage{position:absolute;left:0;top:0;transform-origin:0 0}
#stage>div{position:absolute;left:0;top:0;transition:transform .55s cubic-bezier(.22,.8,.2,1),opacity .35s,background .3s,box-shadow .3s,width .45s,height .45s,border-color .3s,color .3s}
.box{border-radius:12px;display:flex;align-items:center;justify-content:center;font:800 18px 'Plus Jakarta Sans',sans-serif;color:#fff;
 background:linear-gradient(145deg,var(--ac),var(--ad));box-shadow:0 10px 18px -10px rgba(7,26,61,.55),inset 0 1px 0 rgba(255,255,255,.4);z-index:2}
.box.empty{background:rgba(148,163,184,.10);border:2px dashed #cbd5e1;color:transparent;box-shadow:none;z-index:0}
.box.zero{background:#fff;color:var(--ad);border:2px solid #dbe4f3;box-shadow:none}
.box.freed{background:repeating-linear-gradient(45deg,#f1f5f9,#f1f5f9 6px,#e2e8f0 6px,#e2e8f0 12px);border:2px dashed #cbd5e1;box-shadow:none;z-index:0}
.box.wall{background:linear-gradient(180deg,#94a3b8,#64748b);border-radius:6px;box-shadow:none}
.box.cur{background:linear-gradient(145deg,#fbbf24,#f59e0b);box-shadow:0 0 0 5px rgba(245,158,11,.28),0 12px 20px -10px #f59e0b}
.box.found,.box.new{background:linear-gradient(145deg,#34d399,#059669);box-shadow:0 0 0 5px rgba(16,185,129,.28),0 12px 20px -10px #059669}
.box.del{background:linear-gradient(145deg,#fb7185,#e11d48);box-shadow:0 0 0 5px rgba(244,63,94,.28),0 12px 20px -10px #e11d48}
.box.cmp{background:linear-gradient(145deg,#fcd34d,#f59e0b);box-shadow:0 0 0 5px rgba(245,158,11,.28)}
.box.swp{background:linear-gradient(145deg,#fb7185,#e11d48);box-shadow:0 0 0 5px rgba(244,63,94,.25)}
.box.piv{background:linear-gradient(145deg,#a78bfa,#6d28d9);box-shadow:0 0 0 5px rgba(124,58,237,.25)}
.box.min{background:linear-gradient(145deg,#2dd4bf,#0f766e);box-shadow:0 0 0 5px rgba(20,184,166,.25)}
.box.srt{background:linear-gradient(145deg,#4ade80,#16a34a)}
.box.vis{background:linear-gradient(145deg,#2dd4bf,#0f766e)}
.box.lf{background:linear-gradient(145deg,#60a5fa,#2563eb)}
.box.rt{background:linear-gradient(145deg,#f472b6,#db2777)}
.box.circ{border-radius:50%}
.box.tri-up,.box.tri-down{border-radius:0;align-items:center;font-size:15px;box-shadow:none}
.box.tri-up{clip-path:polygon(50% 2%,98% 98%,2% 98%);padding-top:18px}
.box.tri-down{clip-path:polygon(2% 2%,98% 2%,50% 98%);padding-bottom:16px}
.box.leaf{border-radius:10px;background:linear-gradient(145deg,#fef3c7,#fcd34d);color:#78350f}
.box.limline{background:transparent;border-top:3px dashed #db2777;box-shadow:none;height:0;z-index:0}
.box.dim{opacity:.35!important;filter:grayscale(.6)}
.box.fr{box-shadow:0 0 0 4px rgba(168,85,247,.35)}
.box.bwd{background:linear-gradient(145deg,#f472b6,#be185d)}
.box.fwd{background:linear-gradient(145deg,#60a5fa,#1d4ed8)}
.box.mx{background:linear-gradient(145deg,#34d399,#047857)}.box.mn{background:linear-gradient(145deg,#fb923c,#c2410c)}
.ln.dash{--lc:#cbd5e1;opacity:.7}
.txt.sm{font:700 11px 'JetBrains Mono',monospace;color:#64748b}
.txt.abl{font:700 10.5px 'JetBrains Mono',monospace;color:#9d174d;background:#fff;border-radius:6px;padding:1px 0;box-shadow:0 2px 6px rgba(7,26,61,.12)}
.txt.cost{font:800 11.5px 'JetBrains Mono',monospace;color:#9d174d;background:#fff;border-radius:8px;padding:1px 0;box-shadow:0 2px 6px rgba(7,26,61,.15)}
.box.bar{align-items:flex-start;padding-top:6px;font-size:15px;border-radius:10px 10px 4px 4px}
.box.sm{font-size:13px;border-radius:9px}
.box.null{background:#f1f5f9;color:#64748b;font:700 11px 'JetBrains Mono',monospace;border:2px solid #cbd5e1;box-shadow:none;z-index:1}
.box.band{background:rgba(79,123,224,.06);border:2px dashed var(--ac);box-shadow:none;z-index:0;align-items:flex-start;justify-content:flex-start;padding:4px 8px;font-size:11px;color:var(--ad)}
.box.baseline{background:#cbd5e1;border-radius:2px;box-shadow:none;height:3px}
.box.outbar{background:linear-gradient(90deg,#f8fafc,#eef2ff);color:var(--ink);border:1.5px solid #dbe4f3;box-shadow:none;justify-content:flex-start;padding:0 14px;font:700 13px 'Plus Jakarta Sans',sans-serif;gap:8px;z-index:0}
.box.outbar i{font-style:normal;display:inline-grid;place-items:center;min-width:30px;height:26px;padding:0 6px;border-radius:8px;color:#fff;background:linear-gradient(145deg,var(--ac),var(--ad));font-size:13px}
.box.formula{background:linear-gradient(135deg,#0f172a,#1e293b);color:#e2e8f0;font:600 13px 'JetBrains Mono',ui-monospace,monospace;justify-content:flex-start;padding:0 16px;box-shadow:0 12px 22px -14px #0f172a}
.box.formula sup{font-size:11px;color:#fbbf24;margin-left:1px}
.box.kcard{background:#fff;color:var(--ink);border:1.5px solid #dbe4f3;justify-content:flex-start;padding:0 16px;font:600 13px 'Plus Jakarta Sans',sans-serif;box-shadow:0 12px 22px -16px rgba(7,26,61,.45)}
.box.kcard sup{font-size:11px;color:var(--ad)}
.box.node{background:#fff;border:2px solid var(--ac);padding:0;overflow:hidden;font-size:15px}
.cells{display:flex;width:100%;height:100%}
.c{display:flex;align-items:center;justify-content:center;height:100%}
.c.p{flex:0 0 56px;background:#f0fdfa;color:#0f766e;font:700 10px 'JetBrains Mono',ui-monospace,monospace}
.c.d{flex:0 0 46px;color:#fff;font:800 17px 'Plus Jakarta Sans',sans-serif;background:linear-gradient(145deg,var(--ac),var(--ad))}
.node.cur{border-color:#f59e0b;box-shadow:0 0 0 5px rgba(245,158,11,.3)}.node.cur .c.d{background:linear-gradient(145deg,#fbbf24,#f59e0b)}
.node.found,.node.new,.node.fl{border-color:#10b981;box-shadow:0 0 0 5px rgba(16,185,129,.3)}.node.found .c.d,.node.new .c.d,.node.fl .c.d{background:linear-gradient(145deg,#34d399,#059669)}
.node.del{border-color:#f43f5e;box-shadow:0 0 0 5px rgba(244,63,94,.3)}.node.del .c.d{background:linear-gradient(145deg,#fb7185,#e11d48)}
.node.vis .c.d{background:linear-gradient(145deg,#2dd4bf,#0f766e)}
.txt{font:700 12px 'Plus Jakarta Sans',sans-serif;color:var(--muted);text-align:center;z-index:3}
.txt.idx{font:600 12px 'JetBrains Mono',monospace;color:#94a3b8}
.txt.addr{font:600 10.5px 'JetBrains Mono',monospace;color:#0f766e}
.txt.info{font:700 14px 'Plus Jakarta Sans',sans-serif;color:var(--ink);text-align:left}
.txt.hint{font:500 12px 'Plus Jakarta Sans',sans-serif;color:#64748b;text-align:left}
.txt.big{font:700 22px 'Fraunces',Georgia,serif;color:var(--ad);text-align:left}
.txt .pl{display:inline-block;min-width:100%;padding:3px 0;border-radius:999px;font-size:10.5px;font-weight:800;letter-spacing:.04em;color:#fff}
.pl.head{background:linear-gradient(135deg,#10b981,#047857)}.pl.tail{background:linear-gradient(135deg,#fb7185,#be123c)}
.pl.cur{background:linear-gradient(135deg,#fbbf24,#d97706)}.pl.prev{background:linear-gradient(135deg,#a78bfa,#6d28d9)}
.pl.temp{background:linear-gradient(135deg,#f87171,#b91c1c)}.pl.front{background:linear-gradient(135deg,#10b981,#047857)}
.pl.rear{background:linear-gradient(135deg,#fb7185,#be123c)}.pl.top{background:linear-gradient(135deg,#6366f1,#4338ca)}
.pl.key{background:linear-gradient(135deg,#6366f1,#4338ca)}.pl.piv{background:linear-gradient(135deg,#a78bfa,#6d28d9)}
.pl.min{background:linear-gradient(135deg,#2dd4bf,#0f766e)}.pl.ptr{background:linear-gradient(135deg,#f59e0b,#d97706)}
.ln{height:3px;margin-top:-1.5px;border-radius:2px;transform-origin:0 50%;background:var(--lc,#475569);z-index:1}
.ln.head::after{content:'';position:absolute;right:-2px;top:50%;margin-top:-6px;border-left:10px solid var(--lc,#475569);border-top:6px solid transparent;border-bottom:6px solid transparent}
.ln.a{--lc:var(--ad)}.ln.b{--lc:#9333ea}.ln.f{--lc:#f59e0b}.ln.e{--lc:#a5b4c8;height:2.5px}
.ln.g{--lc:#16a34a}
/* ---- note + controls ---- */
.note{display:flex;gap:12px;align-items:center;padding:12px 16px;border-radius:16px;background:#fff;border:1px solid var(--line);border-left:6px solid var(--ac);
 margin-bottom:12px;min-height:54px;box-shadow:0 10px 22px -18px rgba(7,26,61,.5);font-size:14.5px;font-weight:600;line-height:1.5}
.note.err{border-left-color:#e11d48;background:#fff1f2;color:#9f1239}
.note .sb{flex:none;padding:4px 10px;border-radius:999px;background:var(--al);color:var(--ad);font:800 11.5px 'JetBrains Mono',monospace}
.note.err .sb{background:#ffe4e6;color:#be123c}
.ctl{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-end;padding:14px 16px;border-radius:18px;background:#fff;border:1px solid var(--line);margin-bottom:12px;
 box-shadow:0 14px 30px -24px rgba(7,26,61,.5)}
.fld label{display:block;font-size:11px;font-weight:800;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;margin-bottom:4px}
.fld input{width:130px;padding:9px 12px;border-radius:12px;border:1.5px solid var(--line);font:600 14px 'JetBrains Mono',monospace;background:#f8fafc;outline:0;color:var(--ink)}
.fld input:focus{border-color:var(--ac);box-shadow:0 0 0 3px var(--al)}
.fld.wide input{width:210px}
#fT input{width:340px}
.ops{display:flex;flex-wrap:wrap;gap:8px}
.op{border:0;cursor:pointer;padding:10px 16px;border-radius:12px;font:700 13px 'Plus Jakarta Sans',sans-serif;color:#fff;transition:.18s;
 box-shadow:inset 0 1px 0 rgba(255,255,255,.35),0 10px 16px -12px rgba(7,26,61,.7)}
.op:hover{transform:translateY(-2px);filter:brightness(1.07)}.op:active{transform:translateY(0)}
.op.add{background:linear-gradient(135deg,#10b981,#047857)}.op.rem{background:linear-gradient(135deg,#fb7185,#be123c)}
.op.find{background:linear-gradient(135deg,#60a5fa,#2563eb)}.op.trv{background:linear-gradient(135deg,#a78bfa,#6d28d9)}
.op.go{background:linear-gradient(135deg,var(--ac),var(--ad))}.op.misc{background:linear-gradient(135deg,#94a3b8,#475569)}
.player{display:flex;align-items:center;gap:10px;margin-left:auto;padding:6px 10px;border-radius:14px;background:#f1f5f9}
.pb{width:38px;height:38px;border:0;border-radius:11px;cursor:pointer;font-size:15px;color:var(--ad);background:#fff;box-shadow:0 6px 12px -8px rgba(7,26,61,.6);transition:.15s}
.pb:hover{background:var(--al)}.pb.pp{background:linear-gradient(135deg,var(--ac),var(--ad));color:#fff}
.spd{display:flex;align-items:center;gap:6px;font-size:11px;font-weight:800;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.spd input{accent-color:var(--ac);width:90px}
.prog{height:5px;border-radius:5px;background:#e2e8f0;overflow:hidden;margin-bottom:12px}
.prog i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--ac),var(--ad));transition:width .3s}
/* ---- bottom ---- */
.bot{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:12px;align-items:start}
.card{border-radius:18px;background:#fff;border:1px solid var(--line);padding:14px 16px;box-shadow:0 14px 30px -24px rgba(7,26,61,.5)}
.card h4{margin:0 0 10px;font:800 12px 'Plus Jakarta Sans',sans-serif;text-transform:uppercase;letter-spacing:.1em;color:var(--ad)}
.code{background:linear-gradient(160deg,#0f172a,#1e293b);border:0;color:#e2e8f0;overflow-x:auto}
.code h4{color:#93c5fd}
.cl{display:flex;gap:10px;padding:3px 8px;border-radius:8px;font:500 12.5px/1.55 'JetBrains Mono',ui-monospace,Consolas,monospace;white-space:pre;transition:.2s;color:#cbd5e1}
.cl .no{color:#64748b;width:14px;text-align:right;flex:none}
.cl.decl{color:#7f93b8;font-style:italic;background:rgba(148,163,184,.08)}
.cl.decl+.cl:not(.decl){margin-top:6px}
.cl.on{background:linear-gradient(90deg,rgba(251,191,36,.28),rgba(251,191,36,.06));color:#fff;box-shadow:inset 3px 0 0 #fbbf24}
table{width:100%;border-collapse:separate;border-spacing:0 6px}
th{font:800 10.5px 'Plus Jakarta Sans',sans-serif;text-transform:uppercase;letter-spacing:.1em;color:#94a3b8;text-align:left;padding:0 8px}
td{background:#f8fafc;padding:7px 8px;font-size:12.5px;vertical-align:middle}
td:nth-child(3){min-width:120px}
td:first-child{border-radius:10px 0 0 10px;font-weight:700}td:last-child{border-radius:0 10px 10px 0;color:var(--muted)}
.tp{display:inline-block;padding:3px 9px;border-radius:999px;font:800 11px 'JetBrains Mono',monospace;background:#fff;border:1.5px solid currentColor;white-space:nowrap}
@media(max-width:820px){.bot{grid-template-columns:1fr}.player{margin-left:0}}
/* ================= IS CRYPTOGRAPHY LAB (its own look) ================= */
.cx-app{--cy:#22d3ee;--cy2:#0891b2;--am:#fbbf24;--am2:#d97706;--gr:#34d399;--gr2:#059669;--ink2:#0b1530;--k:1}
.cx-hd{display:flex;gap:16px;align-items:center;padding:16px 20px;border-radius:20px;margin-bottom:12px;
 background:linear-gradient(120deg,#d5f5fb,#fff 70%);border:1px solid #fff;box-shadow:0 14px 30px -22px rgba(7,26,61,.5)}
.cx-hd .ic{width:58px;height:58px;flex:none;border-radius:18px;display:grid;place-items:center;font-size:28px;color:#fff;
 background:linear-gradient(135deg,#0891b2,#0e7490);box-shadow:0 12px 22px -10px #0891b2}
.cx-hd h2{margin:0;font:700 25px 'Fraunces',Georgia,serif;color:var(--ink)}
.cx-hd p{margin:3px 0 0;color:#475569;font-size:13.5px;line-height:1.5}
.cx-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.cx-chip{border:1.5px solid #a5e3ef;background:#fff;color:#0e7490;border-radius:999px;padding:4px 11px;font:700 11.5px 'Plus Jakarta Sans',sans-serif;cursor:pointer;transition:.15s}
.cx-chip:hover,.cx-chip.on{background:#0e7490;color:#fff;border-color:#0e7490}
.cx-in{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end;padding:14px 16px;border-radius:18px;background:#fff;border:1px solid var(--line);margin-bottom:12px;box-shadow:0 14px 30px -24px rgba(7,26,61,.5)}
.cx-in .f label{display:block;font-size:11px;font-weight:800;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;margin-bottom:4px}
.cx-in .f input{padding:9px 12px;border-radius:12px;border:1.5px solid var(--line);font:600 14px 'JetBrains Mono',monospace;background:#f8fafc;outline:0;color:var(--ink);width:150px}
.cx-in .f input:focus{border-color:#0891b2;box-shadow:0 0 0 3px #cff3f9}
.cx-in .f.w input{width:230px}
.cx-btns{display:flex;flex-wrap:wrap;gap:8px}
.cx-b{border:0;cursor:pointer;padding:10px 16px;border-radius:12px;font:700 13px 'Plus Jakarta Sans',sans-serif;color:#fff;transition:.18s;box-shadow:inset 0 1px 0 rgba(255,255,255,.35),0 10px 16px -12px rgba(7,26,61,.7)}
.cx-b:hover{transform:translateY(-2px);filter:brightness(1.08)}
.cx-b.k{background:linear-gradient(135deg,#f59e0b,#b45309)}.cx-b.e{background:linear-gradient(135deg,#10b981,#047857)}
.cx-b.d{background:linear-gradient(135deg,#fb7185,#be123c)}.cx-b.a{background:linear-gradient(135deg,#0891b2,#0e7490)}.cx-b.m{background:linear-gradient(135deg,#94a3b8,#475569)}
.cx-err{color:#be123c;font-weight:700;font-size:13px;width:100%}
.cx-main{display:grid;grid-template-columns:230px minmax(0,1fr);gap:12px;align-items:start}
.cx-steps{border-radius:18px;background:#fff;border:1px solid var(--line);padding:10px;max-height:640px;overflow:auto;box-shadow:0 14px 30px -24px rgba(7,26,61,.5)}
.cx-ph{font:800 10.5px 'Plus Jakarta Sans',sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#0e7490;margin:10px 6px 4px}
.cx-ph:first-child{margin-top:2px}
.cx-st{display:flex;gap:8px;align-items:flex-start;width:100%;text-align:left;border:0;background:transparent;cursor:pointer;padding:6px 8px;border-radius:10px;font:600 12.5px/1.35 'Plus Jakarta Sans',sans-serif;color:#475569}
.cx-st i{font-style:normal;flex:none;width:20px;height:20px;border-radius:50%;display:grid;place-items:center;font-size:10.5px;font-weight:800;background:#eef2f7;color:#64748b}
.cx-st:hover{background:#f1f5f9}.cx-st.done i{background:#cff3f9;color:#0e7490}
.cx-st.on{background:linear-gradient(90deg,#d5f5fb,#fff);color:var(--ink)}.cx-st.on i{background:#0891b2;color:#fff}
.cx-stage{border-radius:22px;overflow:hidden;background:radial-gradient(900px 400px at 80% -20%,#17306b,transparent 60%),linear-gradient(160deg,#0b1530,#101d3f);
 box-shadow:0 26px 50px -28px rgba(7,26,61,.8);border:1px solid #1e3a6e;color:#e2e8f0}
.cx-top{display:flex;align-items:center;gap:12px;padding:14px 18px;border-bottom:1px solid rgba(148,163,184,.18)}
.cx-tag{flex:none;padding:4px 10px;border-radius:999px;background:rgba(34,211,238,.14);color:var(--cy);font:800 11px 'JetBrains Mono',monospace;border:1px solid rgba(34,211,238,.35)}
.cx-top h3{margin:0;font:700 19px 'Fraunces',Georgia,serif;color:#fff;flex:1}
.cx-why{flex:none;border:1px solid rgba(251,191,36,.5);background:rgba(251,191,36,.12);color:var(--am);border-radius:999px;padding:6px 12px;font:700 12px 'Plus Jakarta Sans',sans-serif;cursor:pointer}
.cx-why:hover{background:rgba(251,191,36,.25)}
.cx-scene{padding:22px 20px 14px;min-height:330px}
.cx-say{margin:0 18px 16px;padding:12px 16px;border-radius:14px;background:rgba(255,255,255,.06);border-left:4px solid var(--cy);font-size:14.5px;line-height:1.55;color:#e2e8f0}
.cx-say b{color:#fff}.cx-say .k{color:var(--am)}.cx-say .g{color:var(--gr)}
.cx-player{display:flex;align-items:center;gap:10px;margin:12px 0;padding:8px 12px;border-radius:14px;background:#f1f5f9}
.cx-player .pb{width:38px;height:38px;border:0;border-radius:11px;cursor:pointer;font-size:15px;color:#0e7490;background:#fff;box-shadow:0 6px 12px -8px rgba(7,26,61,.6)}
.cx-player .pb.pp{background:linear-gradient(135deg,#0891b2,#0e7490);color:#fff}
.cx-prog{flex:1;height:6px;border-radius:6px;background:#dbe4f0;overflow:hidden}.cx-prog i{display:block;height:100%;width:0;background:linear-gradient(90deg,#22d3ee,#0891b2);transition:width .3s}
.cx-cnt{font:800 12px 'JetBrains Mono',monospace;color:#0e7490;min-width:64px;text-align:right}
.cx-concept{display:none;border-radius:18px;padding:16px 20px;margin-top:12px;background:#fffbeb;border:1.5px solid #fcd34d;box-shadow:0 14px 30px -24px rgba(146,64,14,.6);animation:cxIn .35s ease both}
.cx-concept.open{display:block}
.cx-concept h4{margin:0 0 6px;font:700 18px 'Fraunces',Georgia,serif;color:#92400e;display:flex;justify-content:space-between}
.cx-concept h4 button{border:0;background:transparent;font-size:18px;cursor:pointer;color:#92400e}
.cx-concept p,.cx-concept li{font-size:14px;line-height:1.6;color:#451a03;margin:4px 0}
.cx-concept code{background:#fef3c7;border-radius:6px;padding:1px 6px;font:600 13px 'JetBrains Mono',monospace;color:#7c2d12}
.cx-concept .ex{margin-top:8px;padding:10px 12px;border-radius:12px;background:#fff;border:1px dashed #f59e0b;font:600 13px/1.6 'JetBrains Mono',monospace;color:#7c2d12;white-space:pre-wrap}
/* ---- animated pieces ---- */
@keyframes cxIn{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
@keyframes cxPop{from{opacity:0;transform:translateY(10px) scale(.55)}to{opacity:1;transform:none}}
@keyframes cxDrop{from{opacity:0;transform:translateY(-34px) rotate(-8deg)}to{opacity:1;transform:none}}
@keyframes cxSlide{to{transform:translate(var(--dx,0),var(--dy,0))}}
@keyframes cxGlow{0%,100%{box-shadow:0 0 0 0 rgba(251,191,36,0)}50%{box-shadow:0 0 0 6px rgba(251,191,36,.35)}}
@keyframes cxDraw{to{stroke-dashoffset:0}}
.cx-a{opacity:0;animation:cxIn .5s ease both;animation-delay:calc(var(--d,0) * 120ms * var(--k))}
.cx-row{display:flex;align-items:center;gap:12px;margin:7px 0;min-height:36px}
.cx-rl{width:170px;flex:none;text-align:right;font:700 13px 'Plus Jakarta Sans',sans-serif;color:#94a3b8}
.cx-tiles{display:flex;gap:5px;align-items:center}
.cx-gap{width:10px}
.cx-bit{width:30px;height:34px;border-radius:9px;display:grid;place-items:center;font:800 16px 'JetBrains Mono',monospace;
 opacity:0;animation:cxPop .45s cubic-bezier(.2,.9,.3,1.4) both;animation-delay:calc(var(--d,0) * 70ms * var(--k))}
.cx-bit.b1{background:linear-gradient(145deg,#22d3ee,#0891b2);color:#04222b;box-shadow:0 0 14px -4px #22d3ee}
.cx-bit.b0{background:#1b2a4f;color:#7dd3fc;border:1.5px solid #2c4377}
.cx-bit.key.b1{background:linear-gradient(145deg,#fcd34d,#d97706);color:#3b1d02;box-shadow:0 0 14px -4px #fbbf24}
.cx-bit.key.b0{background:#33260b;color:#fcd34d;border-color:#7c5a12}
.cx-bit.res.b1{background:linear-gradient(145deg,#6ee7b7,#059669);color:#022c22;box-shadow:0 0 14px -4px #34d399}
.cx-bit.res.b0{background:#0d3328;color:#6ee7b7;border-color:#166b52}
.cx-bit.hl{outline:2.5px solid #f472b6;outline-offset:2px}
.drop .cx-bit{animation-name:cxDrop}
.cx-bit.mv{animation:cxPop .45s both,cxSlide .9s ease-in-out forwards;animation-delay:0ms,calc(900ms * var(--k))}
.cx-note{opacity:0;animation:cxIn .5s both;animation-delay:calc(var(--d,0) * 70ms * var(--k));font:600 13px 'JetBrains Mono',monospace;color:#cbd5e1}
.cx-bar{display:flex;align-items:center;gap:12px;margin:2px 0}
.cx-bar span{width:170px;text-align:right;font:800 13px 'JetBrains Mono',monospace;color:var(--am)}
.cx-bar i{display:block;height:2px;width:0;background:linear-gradient(90deg,var(--am),var(--cy));animation:cxW .6s ease forwards;animation-delay:calc(var(--d,0) * 70ms * var(--k))}
@keyframes cxW{to{width:var(--w,300px)}}
.cx-legend{margin-top:10px;font:600 12px 'JetBrains Mono',monospace;color:#94a3b8}
.cx-flex{display:flex;flex-wrap:wrap;gap:26px;align-items:center}
.cx-col{display:flex;flex-direction:column;gap:6px}
.cx-mat{display:inline-flex;flex-direction:column;align-items:center;gap:6px}
.cx-mt{font:700 12px 'Plus Jakarta Sans',sans-serif;color:#94a3b8;letter-spacing:.06em;text-transform:uppercase}
.cx-grid{display:grid;grid-template-columns:92px 92px;gap:10px;padding:10px;border-radius:16px;border:2px solid #2c4377;background:rgba(255,255,255,.03)}
.cx-cell{position:relative;height:58px;border-radius:12px;display:grid;place-items:center;font:800 18px 'JetBrains Mono',monospace;color:#e0f2fe;
 background:linear-gradient(150deg,#1d3a75,#16264d);border:1.5px solid #335a9e;opacity:0;animation:cxPop .5s both;animation-delay:calc(var(--d,0) * 90ms * var(--k))}
.cx-cell small{position:absolute;top:3px;left:7px;font:700 10px 'Plus Jakarta Sans',sans-serif;color:#7dd3fc}
.cx-cell.mv{animation:cxPop .5s both,cxSlide 1s ease-in-out forwards;animation-delay:0ms,calc(1000ms * var(--k))}
.cx-cell.hl{border-color:var(--am);animation:cxPop .5s both,cxGlow 1.4s ease-in-out 2;animation-delay:calc(var(--d,0) * 90ms * var(--k)),calc(600ms * var(--k))}
.cx-cell.new{background:linear-gradient(150deg,#0f5c46,#0b3d30);border-color:#34d399;color:#d1fae5}
.cx-arrow{font:800 30px 'Plus Jakarta Sans',sans-serif;color:var(--cy);opacity:0;animation:cxIn .5s both;animation-delay:calc(var(--d,0) * 120ms * var(--k))}
.cx-line{white-space:nowrap;font:600 17px/1.5 'JetBrains Mono',monospace;color:#e2e8f0;margin:5px 0;opacity:0;animation:cxIn .5s both;animation-delay:calc(var(--d,0) * 260ms * var(--k))}
.cx-line.big{font-size:21px}.cx-line .k{color:var(--am)}.cx-line .g{color:var(--gr)}.cx-line .cy{color:var(--cy)}.cx-line .m{color:#94a3b8;font-size:14px}
.cx-box{display:inline-block;padding:4px 14px;border-radius:12px;border:2px solid var(--gr);color:var(--gr);background:rgba(52,211,153,.1);font-weight:800}
.cx-card{display:inline-flex;flex-direction:column;gap:2px;padding:12px 18px;border-radius:16px;min-width:150px;background:rgba(255,255,255,.06);border:1.5px solid #335a9e;opacity:0;animation:cxIn .55s both;animation-delay:calc(var(--d,0) * 200ms * var(--k))}
.cx-card small{font:800 10.5px 'Plus Jakarta Sans',sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#94a3b8}
.cx-card b{font:800 22px 'JetBrains Mono',monospace;color:#fff}
.cx-card.pub{border-color:var(--gr);background:rgba(52,211,153,.1)}.cx-card.pub b{color:var(--gr)}
.cx-card.prv{border-color:#f472b6;background:rgba(244,114,182,.1)}.cx-card.prv b{color:#f9a8d4}
.cx-card.key{border-color:var(--am);background:rgba(251,191,36,.1)}.cx-card.key b{color:var(--am)}
.cx-tbl{border-collapse:separate;border-spacing:0 5px;font:600 14px 'JetBrains Mono',monospace}
.cx-tbl th{font:800 11px 'Plus Jakarta Sans',sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#7dd3fc;text-align:left;padding:2px 12px}
.cx-tbl td{padding:7px 12px;background:rgba(255,255,255,.05);color:#e2e8f0}
.cx-tbl tr{opacity:0;animation:cxIn .45s both;animation-delay:calc(var(--d,0) * 200ms * var(--k))}
.cx-tbl tr.ok td{background:rgba(52,211,153,.16);color:#d1fae5}.cx-tbl tr.no td{color:#94a3b8}
.cx-tbl td:first-child{border-radius:10px 0 0 10px}.cx-tbl td:last-child{border-radius:0 10px 10px 0}
.cx-ladder{display:inline-grid;grid-template-columns:auto auto auto;font:700 17px 'JetBrains Mono',monospace;color:#e2e8f0}
.cx-ladder>div{padding:4px 12px;opacity:0;animation:cxIn .4s both;animation-delay:calc(var(--d,0) * 170ms * var(--k))}
.cx-ladder .dv{border-right:2px solid #7dd3fc;color:#7dd3fc;text-align:right}
.cx-ladder .vl{border-bottom:2px solid #7dd3fc}.cx-ladder .rm{color:var(--am)}
.cx-ldiv{display:inline-grid;grid-template-columns:auto auto;font:700 19px/1.4 'JetBrains Mono',monospace;color:#e2e8f0}
.cx-ldiv>div{padding:0 10px;text-align:right;opacity:0;animation:cxIn .45s both;animation-delay:calc(var(--d,0) * 260ms * var(--k))}
.cx-ldiv .dv{border-right:2px solid #7dd3fc;color:#7dd3fc}
.cx-ldiv .top{border-bottom:2px solid #7dd3fc}
.cx-ldiv .sub{border-bottom:2px solid #475569;color:#94a3b8}
.cx-ldiv .rem{color:var(--gr)}
.cx-env{display:inline-flex;align-items:center;gap:10px;padding:10px 16px;border-radius:14px;background:rgba(255,255,255,.06);border:1.5px dashed #64748b;font:800 18px 'JetBrains Mono',monospace;opacity:0;animation:cxIn .5s both;animation-delay:calc(var(--d,0) * 200ms * var(--k))}
.cx-svg circle.pt{fill:#334f8a;transition:.3s}
.cx-svg circle.on{fill:var(--cy)}
.cx-svg .lab{font:800 12px 'JetBrains Mono',monospace}
.cx-svg path.draw{stroke-dasharray:600;stroke-dashoffset:600;animation:cxDraw 1.2s ease forwards;animation-delay:calc(var(--d,0) * 150ms * var(--k))}
.cx-svg .pop{opacity:0;animation:cxPop .45s both;animation-delay:calc(var(--d,0) * 150ms * var(--k));transform-box:fill-box;transform-origin:center}
@media(max-width:860px){.cx-main{grid-template-columns:1fr}.cx-steps{max-height:220px}.cx-rl,.cx-bar span{width:110px}}

</style></head>
<body>
<div class="app" id="app">
  <div class="cats" id="cats"></div>
  <div class="items" id="items"></div>
  <div id="stdLab">
  <div class="hd"><div class="ic" id="hIcon"></div><div><h2 id="hName"></h2><p id="hTag"></p><div class="use" id="hUse"></div></div><div class="badges" id="hBadges"></div></div>
  <div class="stagecard"><div id="wrap"><div id="sizer"><div id="stage"></div></div></div></div>
  <div class="prog"><i id="progBar"></i></div>
  <div class="note" id="note"></div>
  <div class="ctl">
    <div class="fld" id="f1"><label id="l1">Value</label><input id="in1" type="number" placeholder="e.g. 25"></div>
    <div class="fld" id="f2"><label id="l2">Index</label><input id="in2" type="number" placeholder="e.g. 2"></div>
    <div class="fld wide" id="fT"><label id="lT">Your data</label><input id="inT" type="text" placeholder=""></div>
    <div class="fld wide" id="fL"><label>Your numbers</label><input id="inL" type="text" placeholder="e.g. 5, 3, 9, 1, 7"></div>
    <div class="ops" id="ops"></div>
    <div class="player">
      <button class="pb" id="bPrev" title="Previous step">⏮</button>
      <button class="pb pp" id="bPlay" title="Play / Pause">⏸</button>
      <button class="pb" id="bNext" title="Next step">⏭</button>
      <div class="spd">Speed <input id="spd" type="range" min="0.5" max="3" step="0.25" value="1"></div>
    </div>
  </div>
  <div class="bot">
    <div class="card code"><h4 id="codeTitle">Pseudocode (C++)</h4><div id="code"></div></div>
    <div class="card"><h4 id="cxTitle">Time complexity</h4><table id="cx"></table></div>
  </div>
</div>

  <div id="cryptoApp" class="cx-app" style="display:none">
    <div class="cx-hd"><div class="ic" id="cxIc"></div><div style="flex:1"><h2 id="cxName"></h2><p id="cxDesc"></p><div class="cx-chips" id="cxChips"></div></div></div>
    <div class="cx-in"><div id="cxFields" style="display:flex;flex-wrap:wrap;gap:12px"></div><div class="cx-btns" id="cxOps"></div><div class="cx-err" id="cxErr"></div></div>
    <div class="cx-main">
      <div class="cx-steps" id="cxSteps"></div>
      <div>
        <div class="cx-stage">
          <div class="cx-top"><span class="cx-tag" id="cxTag"></span><h3 id="cxStepTitle"></h3><button class="cx-why" id="cxWhy"></button></div>
          <div class="cx-scene" id="cxScene"></div>
          <div class="cx-say" id="cxSay"></div>
        </div>
        <div class="cx-player"><button class="pb" id="cxPrev" title="Previous step">⏮</button><button class="pb pp" id="cxPlay" title="Play / Pause">▶</button><button class="pb" id="cxNext" title="Next step">⏭</button><button class="pb" id="cxRe" title="Replay this step">↻</button>
          <div class="cx-prog"><i id="cxProg"></i></div><span class="cx-cnt" id="cxCnt"></span>
          <div class="spd">Speed <input id="cxSpd" type="range" min="0.5" max="2.5" step="0.25" value="1"></div></div>
        <div class="cx-concept" id="cxConcept"></div>
      </div>
    </div>
  </div>
</div>
<script>
'use strict';
/* =====================================================================
   VISUAL LAB - engine
   * Every operation is turned into a list of "steps". A step is a picture
     (scene) + a message + the pseudocode line that is running.
   * The renderer keeps one HTML element per object (box / label / arrow),
     so when the next step moves an object, CSS transitions animate it.
   ===================================================================== */
const $ = s => document.querySelector(s);
let _id = 100;
const uid = () => ++_id;
const clone = o => JSON.parse(JSON.stringify(o));
const addrOf = id => '0x' + (0x2000 + ((id * 37) % 251) * 16).toString(16).toUpperCase();
const range = (a, b) => { const r = []; for (let i = a; i <= b; i++) r.push(i); return r; };
const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

/* ---------- scene item builders ---------- */
const B = (k, x, y, w, h, html, cls) => ({ t: 'b', k, x, y, w, h, html: html == null ? '' : String(html), cls: cls || '' });
const T = (k, x, y, html, cls, w) => ({ t: 't', k, x, y, w: w || 80, html, cls: cls || '' });
const L = (k, x1, y1, x2, y2, cls, head) => ({ t: 'l', k, x1, y1, x2, y2, cls: cls || '', head: head !== false });
const PL = (k, pts, cls) => pts.slice(1).map((p, i) => L(k + '_' + i, pts[i][0], pts[i][1], p[0], p[1], cls, i === pts.length - 2));
const pill = (k, x, y, name, text, w) => T(k, x, y, `<span class="pl ${name}">${text || name.toUpperCase()}</span>`, '', w || 56);

/* ---------- renderer ---------- */
const stage = $('#stage');
const els = new Map();

function place(el, it) {
  if (it.t === 'l') {
    const dx = it.x2 - it.x1, dy = it.y2 - it.y1;
    el.className = 'ln ' + it.cls + (it.head ? ' head' : '');
    el.style.width = Math.hypot(dx, dy) + 'px';
    el.style.transform = `translate(${it.x1}px,${it.y1}px) rotate(${Math.atan2(dy, dx)}rad)`;
  } else if (it.t === 't') {
    el.className = 'txt ' + it.cls;
    if (el._h !== it.html) { el.innerHTML = it.html; el._h = it.html; }
    el.style.width = it.w + 'px';
    el.style.transform = `translate(${it.x - it.w / 2}px,${it.y}px)`;
  } else {
    el.className = 'box ' + it.cls;
    if (el._h !== it.html) { el.innerHTML = it.html; el._h = it.html; }
    el.style.width = it.w + 'px';
    el.style.height = it.h + 'px';
    el.style.transform = `translate(${it.x}px,${it.y}px)`;
  }
}

function clearStage() { stage.innerHTML = ''; els.clear(); }

function fit(W, H) {
  const avail = $('#wrap').clientWidth - 4;
  const s = Math.max(0.5, Math.min(1, avail / W));
  stage.style.width = W + 'px';
  stage.style.height = H + 'px';
  stage.style.transform = `scale(${s})`;
  $('#sizer').style.width = (W * s) + 'px';
  $('#sizer').style.height = (H * s) + 'px';
}

function render(sc) {
  const seen = new Set();
  for (const it of sc.items) {
    seen.add(it.k);
    let el = els.get(it.k);
    if (!el) {
      el = document.createElement('div');
      place(el, it);
      el.style.opacity = 0;
      stage.appendChild(el);
      els.set(it.k, el);
      requestAnimationFrame(() => requestAnimationFrame(() => { el.style.opacity = 1; }));
    } else {
      place(el, it);
    }
  }
  const gone = [];
  els.forEach((el, k) => { if (!seen.has(k)) gone.push(k); });
  gone.forEach(k => {
    const el = els.get(k); els.delete(k);
    el.style.opacity = 0;
    setTimeout(() => el.remove(), 380);
  });
  fit(sc.W, sc.H);
}

/* ---------- player ---------- */
const P = { steps: [], i: 0, timer: null };
const delay = () => 1250 / parseFloat($('#spd').value);

function showNote(s, i, n) {
  const note = $('#note');
  note.className = 'note' + (s.err ? ' err' : '');
  note.innerHTML = (n > 1 ? `<span class="sb">STEP ${i + 1}/${n}</span>` : '') + `<span>${s.msg || ''}</span>`;
  $('#progBar').style.width = (n > 1 ? (i / (n - 1)) * 100 : 100) + '%';
}

function highlightLine(ln) {
  document.querySelectorAll('#code .cl:not(.decl)').forEach((e, i) => e.classList.toggle('on', i === ln));
}

function autosize() {
  /* measure the CONTENT (not the frame), otherwise the frame grows a little on every step */
  try {
    const h = Math.min(1700, Math.ceil($('#app').getBoundingClientRect().height) + 12);
    if (Math.abs((window.frameElement.offsetHeight || 0) - h) > 4) window.frameElement.style.height = h + 'px';
  } catch (err) { /* fixed height is used */ }
}
window.addEventListener('resize', () => setTimeout(autosize, 120));

function show(i) {
  P.i = i;
  const s = P.steps[i];
  render(s);
  setTimeout(autosize, 120);
  showNote(s, i, P.steps.length);
  highlightLine(s.ln);
}

function stop() { clearInterval(P.timer); P.timer = null; $('#bPlay').textContent = '▶'; }
function play() {
  stop();
  if (P.i >= P.steps.length - 1) return;
  $('#bPlay').textContent = '⏸';
  P.timer = setInterval(() => {
    if (P.i >= P.steps.length - 1) { stop(); return; }
    show(P.i + 1);
  }, delay());
}
function load(steps, auto) {
  stop();
  P.steps = steps; P.i = 0; show(0);
  if (auto && steps.length > 1) play();
}

$('#bPlay').onclick = () => { if (P.timer) stop(); else { if (P.i >= P.steps.length - 1) P.i = 0, show(0); play(); } };
$('#bNext').onclick = () => { stop(); if (P.i < P.steps.length - 1) show(P.i + 1); };
$('#bPrev').onclick = () => { stop(); if (P.i > 0) show(P.i - 1); };
$('#spd').oninput = () => { if (P.timer) play(); };

/* ---------- structures registry + groups ---------- */
const S = {};
const GROUPS = [
  { id: 'linear', name: 'Linear', icon: '📚', ac: '#4f7be0', ad: '#3b5fc4', al: '#e3ecff', items: ['array', 'stack', 'queue', 'cqueue'] },
  { id: 'linked', name: 'Linked Lists', icon: '🔗', ac: '#0d9488', ad: '#0a6f66', al: '#d7f5f1', items: ['sll', 'dll', 'csll', 'cdll'] },
  { id: 'tree', name: 'Trees', icon: '🌳', ac: '#7c3aed', ad: '#5b21b6', al: '#ece5ff', items: ['gtree', 'bt', 'bst'] },
  { id: 'sort', name: 'Sorting', icon: '📊', ac: '#e8890c', ad: '#c2410c', al: '#ffefd2', items: ['bubble', 'insertion', 'selection', 'quick', 'merge'] },
  { id: 'ai', name: 'AI Trees', icon: '🧠', lang: 'Python', ac: '#db2777', ad: '#9d174d', al: '#fde4f1', items: ['dfs', 'ids', 'bidir', 'ucs', 'minimax', 'alphabeta'] },
  { id: 'crypto', name: 'IS Cryptography', icon: '🔐', lang: 'Python', ac: '#0891b2', ad: '#0e7490', al: '#d5f5fb', items: ['des', 'aes', 'rsa', 'ecc'] }
];
let curId = null, model = null, curOp = null;

function cxc(t) {
  if (/n²/.test(t)) return 'bad';
  if (/n log n/.test(t)) return 'warn';
  if (/log n/.test(t)) return 'ok';
  if (/O\(n\)/.test(t)) return 'mid';
  if (/O\(1\)/.test(t)) return 'good';
  return 'info';
}

function buildNav(gid) {
  $('#cats').innerHTML = GROUPS.map(g =>
    `<button class="cat ${g.id === gid ? 'on' : ''}" data-g="${g.id}" style="--cc:${g.ac};--cd:${g.ad};--cl:${g.al}">${g.icon} ${g.name}</button>`).join('');
  const g = GROUPS.find(x => x.id === gid);
  $('#items').innerHTML = g.items.map(id => `<button class="item ${id === curId ? 'on' : ''}" data-s="${id}">${S[id].name}</button>`).join('');
  document.querySelectorAll('.cat').forEach(b => b.onclick = () => select(GROUPS.find(x => x.id === b.dataset.g).items[0]));
  document.querySelectorAll('.item').forEach(b => b.onclick = () => select(b.dataset.s));
}

/* A code line written as '@tag|text' can be highlighted by name: emit(msg, hl, 'tag') */
function parseCode(op) {
  const raw = (op && op.code) ? (typeof op.code === 'function' ? op.code(model) : op.code) : [];
  const lines = [], tags = {};
  raw.forEach((l, i) => {
    const m = /^@(\w+)\|([\s\S]*)$/.exec(l);
    if (m) { tags[m[1]] = i; lines.push(m[2]); } else lines.push(l);
  });
  return { lines, tags };
}

function setCode(op) {
  curOp = op;
  const info = parseCode(op);
  const decl = (S[curId] && S[curId].decl) || [];
  $('#code').innerHTML =
    decl.map(l => `<div class="cl decl"><span class="no"></span><span>${esc(l)}</span></div>`).join('') +
    info.lines.map((l, i) => `<div class="cl"><span class="no">${i + 1}</span><span>${esc(l)}</span></div>`).join('');
}

function select(id) {
  stop();
  curId = id;
  const st = S[id];
  const g = GROUPS.find(x => x.items.includes(id));
  const app = $('#app');
  app.style.setProperty('--ac', g.ac); app.style.setProperty('--ad', g.ad); app.style.setProperty('--al', g.al);
  if (st.crypto) {                       /* IS Cryptography has its own animated lab */
    buildNav(g.id);
    $('#stdLab').style.display = 'none'; $('#cryptoApp').style.display = '';
    CX.open(id); setTimeout(autosize, 120);
    return;
  }
  if (typeof CX !== 'undefined') CX.stop();
  $('#stdLab').style.display = ''; $('#cryptoApp').style.display = 'none';
  model = st.init();
  buildNav(g.id);
  $('#hIcon').textContent = st.icon;
  $('#hName').textContent = st.name;
  $('#hTag').textContent = st.tag;
  $('#hUse').textContent = st.use;
  $('#hBadges').innerHTML = st.badges(model).map(b => `<div class="bd">${b[0]}<b class="${cxc(b[1])}">${b[1]}</b></div>`).join('');
  $('#cxTitle').textContent = st.cxTitle || 'Time complexity';
  $('#cx').innerHTML = '<tr><th>' + st.cxHead + '</th><th>' + (st.cxTime || 'Time') + '</th><th>' + (st.cxWhy || 'Why') + '</th></tr>' +
    st.cx(model).map(r => `<tr><td>${r[0]}</td><td><span class="tp ${cxc(r[1])}">${r[1]}</span></td><td>${r[2] || ''}</td></tr>`).join('');
  const needs = new Set(); st.ops.forEach(o => (o.needs || []).forEach(n => needs.add(n)));
  $('#f1').style.display = needs.has('v') ? '' : 'none';
  $('#f2').style.display = needs.has('i') ? '' : 'none';
  $('#fL').style.display = needs.has('list') ? '' : 'none';
  $('#fT').style.display = needs.has('text') ? '' : 'none';
  $('#lT').textContent = st.textLabel || 'Your data';
  $('#inT').placeholder = st.textHint || '';
  $('#l2').textContent = st.posLabel || 'Index';
  $('#l1').textContent = st.valLabel || 'Value';
  $('#codeTitle').textContent = 'Pseudocode (' + (g.lang || 'C++') + ')';
  $('#ops').innerHTML = st.ops.map(o => `<button class="op ${o.cls || 'misc'}" data-op="${o.id}">${o.label}</button>`).join('');
  document.querySelectorAll('.op').forEach(b => b.onclick = () => runOp(b.dataset.op));
  clearStage();
  setCode(st.ops.find(o => o.code && !o.instant) || st.ops[0]);
  load([Object.assign({}, st.scene(model, {}), { msg: st.hello, ln: -1 })], false);
}

function readArgs(op) {
  const a = {};
  const need = op.needs || [];
  if (need.includes('v')) {
    a.v = parseInt($('#in1').value, 10);
    if (isNaN(a.v)) return { error: 'Please type a number in the Value box first.' };
    if (a.v < -999 || a.v > 999) return { error: 'Please use a value between -999 and 999.' };
  }
  if (need.includes('i')) {
    a.i = parseInt($('#in2').value, 10);
    if (isNaN(a.i)) {
      if (op.opt && op.opt.includes('i')) a.i = undefined;
      else return { error: 'Please type a number in the ' + (S[curId].posLabel || 'Index') + ' box first.' };
    }
  }
  if (need.includes('text')) {
    a.text = $('#inT').value.trim();
    if (!a.text) return { error: 'Please type your data in the "' + (S[curId].textLabel || 'text') + '" box first.' };
  }
  if (need.includes('list')) {
    const nums = $('#inL').value.split(/[\s,;]+/).filter(Boolean).map(Number);
    if (nums.length < 2 || nums.length > 12 || nums.some(x => isNaN(x) || x < 1 || x > 99)) {
      return { error: 'Type 2 to 12 numbers between 1 and 99, separated by commas.' };
    }
    a.list = nums;
  }
  return a;
}

function runOp(opId) {
  const st = S[curId];
  const op = st.ops.find(o => o.id === opId);
  stop();
  const a = readArgs(op);
  if (a.error) {
    load([Object.assign({}, st.scene(model, {}), { msg: a.error, err: true, ln: -1 })], false);
    return;
  }
  const m = clone(model);
  const steps = [];
  const tags = parseCode(op).tags;
  const emit = (msg, hl, ln) => {
    hl = hl || {};
    const line = typeof ln === 'string' ? (tags[ln] == null ? -1 : tags[ln]) : (ln == null ? -1 : ln);
    steps.push(Object.assign({}, st.scene(m, hl), { msg, ln: line, err: !!hl.err }));
  };
  try { op.run(m, a, emit); }
  catch (e) { console.error(e); emit('Something went wrong: ' + e.message, { err: true }); }
  if (!steps.length) emit('Done.', {});
  model = m;
  if (op.code) setCode(op);
  load(steps, true);
}

window.__ds = { S, P, select, runOp, get model() { return model; } };

/* =====================================================================
   LINEAR STRUCTURES: Array, Stack, Queue, Circular Queue
   Pseudocode is C++.  A line written '@tag|text' is highlighted by emit(..., 'tag').
   ===================================================================== */
const mkItem = v => ({ id: uid(), v });

/* ----------------------------- ARRAY ----------------------------- */
const arrCnt = m => m.a.filter(Boolean).length;

S.array = {
  name: 'Array', icon: '▦', cxHead: 'Operation', posLabel: 'Index',
  decl: ['int arr[maxSize];   int count = 0;'],
  tag: 'A row of boxes stored side by side in memory. Every box has an index, so any element can be reached instantly.',
  use: 'Used in: lookup tables, image pixels, buffers, matrices',
  hello: 'Try it: type a value and an index, then press an operation. Watch how elements shift to make room.',
  badges: () => [['Access', 'O(1)'], ['Search', 'O(n)'], ['Insert', 'O(n)'], ['Delete', 'O(n)']],
  cx: () => [
    ['Access by index', 'O(1)', 'address = base + index × size'],
    ['Search (unsorted)', 'O(n)', 'may check every element'],
    ['Insert at end', 'O(1)', 'if there is free space'],
    ['Insert at index', 'O(n)', 'shift elements to make room'],
    ['Delete at index', 'O(n)', 'shift elements to close the gap'],
    ['Space', 'O(n)', 'n elements stored']],
  init: () => ({ cap: 10, a: [12, 45, 7, 23, 56].map(mkItem).concat(Array(5).fill(null)) }),
  scene(m, h) {
    const it = [], X = i => 46 + i * 74, Y = 120;
    m.a.forEach((c, i) => {
      it.push(B('s' + i, X(i), Y, 64, 64, '', 'empty'));
      it.push(T('ix' + i, X(i) + 32, Y + 72, '[' + i + ']', 'idx', 50));
    });
    m.a.forEach((c, i) => {
      if (!c) return;
      let cl = '';
      if (h.cur === i) cl = 'cur';
      if ((h.shift || []).includes(i)) cl = 'cmp';
      if (h.found === i) cl = 'found';
      if (h.del === i) cl = 'del';
      if (h.nw === c.id) cl = 'new';
      it.push(B('n' + c.id, X(i), Y, 64, 64, c.v, cl));
    });
    if (h.cur != null) it.push(pill('ptr', X(h.cur) + 32, Y - 34, 'ptr', 'i ▼', 50));
    it.push(T('c1', 130, 28, 'count = ' + arrCnt(m), 'info', 200));
    it.push(T('c2', 330, 28, 'maxSize = ' + m.cap, 'info', 200));
    it.push(T('base', 46 + 330, Y + 112, 'Memory is contiguous: address of arr[i] = base + i × sizeof(int)', 'hint', 660));
    return { items: it, W: X(m.cap - 1) + 64 + 40, H: 280 };
  },
  ops: [
    {
      id: 'append', label: '＋ Add at end', cls: 'add', needs: ['v'],
      code: ['void append(int value) {', '@chk|    if (count == maxSize) { cout << "Overflow"; return; }', '@wr|    arr[count] = value;', '@inc|    count++;', '}'],
      run(m, a, emit) {
        const n = arrCnt(m);
        emit(`Is there free space?  count ${n} < maxSize ${m.cap}`, {}, 'chk');
        if (n >= m.cap) return emit('Array is full — Overflow! No room for more elements.', { err: true }, 'chk');
        const c = mkItem(a.v); m.a[n] = c;
        emit(`Write ${a.v} at index ${n}. One step only → O(1)`, { nw: c.id }, 'wr');
        emit(`count is now ${n + 1}`, {}, 'inc');
      }
    },
    {
      id: 'insert', label: '⤵ Insert at index', cls: 'add', needs: ['v', 'i'],
      code: ['void insertAt(int index, int value) {', '@chk|    if (count == maxSize) { cout << "Overflow"; return; }', '@shift|    for (int k = count - 1; k >= index; k--)', '@mv|        arr[k + 1] = arr[k];          // shift right', '@wr|    arr[index] = value;', '@inc|    count++;', '}'],
      run(m, a, emit) {
        const n = arrCnt(m);
        if (n >= m.cap) return emit('Array is full — Overflow!', { err: true }, 'chk');
        if (a.i < 0 || a.i > n) return emit(`Index must be between 0 and ${n}.`, { err: true }, 'chk');
        emit(`Insert ${a.v} at index ${a.i}: everything from index ${a.i} must move one place right.`, { cur: a.i }, 'chk');
        for (let k = n - 1; k >= a.i; k--) {
          emit(`Shift arr[${k}] → arr[${k + 1}]`, { cur: k, shift: [k] }, 'mv');
          m.a[k + 1] = m.a[k]; m.a[k] = null;
          emit(`${m.a[k + 1].v} moved one place right`, { cur: k + 1 }, 'shift');
        }
        const c = mkItem(a.v); m.a[a.i] = c;
        emit(`The slot is free: write ${a.v} into arr[${a.i}]`, { nw: c.id }, 'wr');
        emit(`Done. ${n - a.i} element(s) had to move → O(n). count = ${n + 1}`, {}, 'inc');
      }
    },
    {
      id: 'delete', label: '✕ Delete at index', cls: 'rem', needs: ['i'],
      code: ['@fn|void deleteAt(int index) {', '@shift|    for (int k = index; k < count - 1; k++)', '@mv|        arr[k] = arr[k + 1];          // shift left', '@dec|    count--;', '}'],
      run(m, a, emit) {
        const n = arrCnt(m);
        if (a.i < 0 || a.i >= n) return emit(`Index must be between 0 and ${n - 1}.`, { err: true }, 'fn');
        emit(`Delete arr[${a.i}] = ${m.a[a.i].v}`, { del: a.i }, 'fn');
        m.a[a.i] = null;
        emit('The slot is empty. Close the gap by shifting the rest to the left.', {}, 'shift');
        for (let k = a.i + 1; k < n; k++) {
          emit(`Shift arr[${k}] → arr[${k - 1}]`, { cur: k, shift: [k] }, 'mv');
          m.a[k - 1] = m.a[k]; m.a[k] = null;
          emit(`${m.a[k - 1].v} moved one place left`, { cur: k - 1 }, 'shift');
        }
        emit(`Done. count is now ${n - 1}. Shifting cost O(n).`, {}, 'dec');
      }
    },
    {
      id: 'search', label: '🔍 Search value', cls: 'find', needs: ['v'],
      code: ['int search(int value) {', '@loop|    for (int k = 0; k < count; k++)', '@cmp|        if (arr[k] == value) return k;', '@nf|    return -1;                      // not found', '}'],
      run(m, a, emit) {
        const n = arrCnt(m);
        for (let k = 0; k < n; k++) {
          emit(`Is arr[${k}] = ${m.a[k].v} equal to ${a.v}?`, { cur: k }, 'cmp');
          if (m.a[k].v === a.v) return emit(`Found ${a.v} at index ${k} 🎉`, { found: k }, 'cmp');
        }
        emit(`${a.v} is not in the array (checked all ${n} elements).`, {}, 'nf');
      }
    },
    {
      id: 'access', label: '⚡ Access index', cls: 'find', needs: ['i'],
      code: ['int access(int index) {', '@rd|    return arr[index];     // base address + index * sizeof(int)', '}'],
      run(m, a, emit) {
        const n = arrCnt(m);
        if (a.i < 0 || a.i >= n) return emit(`Index must be between 0 and ${n - 1}.`, { err: true }, 'rd');
        emit(`arr[${a.i}] = ${m.a[a.i].v}. The computer jumps straight there — no searching → O(1)`, { found: a.i }, 'rd');
      }
    }
  ]
};

/* ----------------------------- STACK ----------------------------- */
S.stack = {
  name: 'Stack', icon: '🥞', cxHead: 'Operation', posLabel: 'Index',
  decl: ['int arr[maxSize];   int top = -1;      // count = top + 1'],
  tag: 'Last In, First Out (LIFO). You can only add or remove at the top — like a pile of plates.',
  use: 'Used in: undo / redo, browser back button, function calls, bracket checking',
  hello: 'Push a value onto the stack, then pop it off. Notice only the TOP is ever touched.',
  badges: () => [['Push', 'O(1)'], ['Pop', 'O(1)'], ['Peek', 'O(1)'], ['Search', 'O(n)']],
  cx: () => [
    ['Push', 'O(1)', 'add on top'],
    ['Pop', 'O(1)', 'remove from top'],
    ['Peek / Top', 'O(1)', 'just look at the top'],
    ['Search', 'O(n)', 'must pop through the stack'],
    ['Space', 'O(n)', 'n elements stored']],
  init: () => ({ cap: 6, s: [15, 40, 8].map(mkItem) }),
  scene(m, h) {
    const it = [], cx = 250, w = 150, bh = 40, g = 6, top = 62;
    const sy = i => top + (m.cap - 1 - i) * (bh + g);
    const H = top + m.cap * (bh + g) + 26;
    it.push(B('wl', cx - w / 2 - 14, top - 6, 8, m.cap * (bh + g) + 12, '', 'wall'));
    it.push(B('wr', cx + w / 2 + 6, top - 6, 8, m.cap * (bh + g) + 12, '', 'wall'));
    it.push(B('wf', cx - w / 2 - 14, top + m.cap * (bh + g) + 2, w + 36, 8, '', 'wall'));
    for (let i = 0; i < m.cap; i++) {
      it.push(B('e' + i, cx - w / 2, sy(i), w, bh, '', 'empty'));
      it.push(T('ix' + i, cx + w / 2 + 34, sy(i) + 12, '[' + i + ']', 'idx', 40));
    }
    m.s.forEach((c, i) => {
      let cl = '';
      if (h.found === c.id) cl = 'found';
      if (h.del === c.id) cl = 'del';
      if (h.nw === c.id) cl = 'new';
      it.push(B('n' + c.id, cx - w / 2, sy(i), w, bh, c.v, cl));
    });
    if (h.hv) it.push(B('n' + h.hv.id, cx - w / 2, 6, w, bh, h.hv.v, h.hvc || 'new'));
    const ti = m.s.length - 1;
    it.push(pill('top', cx - w / 2 - 62, ti >= 0 ? sy(ti) + 8 : sy(0) + 8, 'top', ti >= 0 ? 'TOP ▶' : 'TOP = −1', 64));
    it.push(T('i1', 560, 80, 'count = ' + m.s.length, 'info', 200));
    it.push(T('i2', 560, 108, 'maxSize = ' + m.cap, 'info', 200));
    it.push(T('i3', 560, 136, 'isEmpty = ' + (m.s.length === 0), 'info', 200));
    it.push(T('i4', 560, 164, 'isFull = ' + (m.s.length === m.cap), 'info', 200));
    it.push(T('i5', 560, 220, 'LIFO', 'big', 200));
    it.push(T('i6', 560, 258, 'Last In, First Out', 'hint', 200));
    return { items: it, W: 720, H };
  },
  ops: [
    {
      id: 'push', label: '⬇ Push', cls: 'add', needs: ['v'],
      code: ['void push(int value) {', '@chk|    if (top == maxSize - 1) {          // full?', '@err|        cout << "Stack Overflow";  return;', '    }', '@wr|    arr[++top] = value;                // count = top + 1', '}'],
      run(m, a, emit) {
        emit(`Push ${a.v}: first check if the stack is full (count ${m.s.length}, maxSize ${m.cap}).`, {}, 'chk');
        if (m.s.length >= m.cap) return emit('Stack Overflow! The stack is full, nothing can be pushed.', { err: true }, 'err');
        const c = mkItem(a.v);
        emit(`${a.v} is ready to go on top.`, { hv: c }, 'wr');
        m.s.push(c);
        emit(`top moves up to index ${m.s.length - 1} and ${a.v} is stored there → O(1)`, { nw: c.id }, 'wr');
      }
    },
    {
      id: 'pop', label: '⬆ Pop', cls: 'rem',
      code: ['int pop() {', '@chk|    if (top == -1) {                   // empty?', '@err|        cout << "Stack Underflow";  return -1;', '    }', '@rd|    return arr[top--];                 // read the top, then move down', '}'],
      run(m, a, emit) {
        if (!m.s.length) return emit('Stack Underflow! The stack is empty, nothing to pop.', { err: true }, 'err');
        const c = m.s[m.s.length - 1];
        emit(`The top element is ${c.v}.`, { del: c.id }, 'rd');
        m.s.pop();
        emit(`pop returns ${c.v}; top moves down to index ${m.s.length - 1}.`, { hv: c, hvc: 'del' }, 'rd');
        emit(`${c.v} has left the stack → O(1)`, {}, 'rd');
      }
    },
    {
      id: 'peek', label: '👁 Peek', cls: 'find',
      code: ['int peek() {', '@chk|    if (top == -1) return -1;          // empty', '@rd|    return arr[top];                   // do not remove it', '}'],
      run(m, a, emit) {
        if (!m.s.length) return emit('The stack is empty — nothing to peek.', { err: true }, 'chk');
        const c = m.s[m.s.length - 1];
        emit(`peek shows ${c.v} but leaves it on the stack.`, { found: c.id }, 'rd');
      }
    }
  ]
};

/* ------------------------ QUEUE (array based) ------------------------ */
const qCount = m => (m.r >= m.f ? m.r - m.f + 1 : 0);

S.queue = {
  name: 'Queue', icon: '🚶', cxHead: 'Operation', posLabel: 'Index',
  decl: ['int arr[maxSize];   int front = 0, rear = -1, count = 0;'],
  tag: 'First In, First Out (FIFO). Add at the rear, remove from the front — like people waiting in a line.',
  use: 'Used in: printer jobs, CPU scheduling, call centres, breadth-first search',
  hello: 'Enqueue a few values, then dequeue. After dequeuing, look at the free slots on the left — they cannot be reused!',
  badges: () => [['Enqueue', 'O(1)'], ['Dequeue', 'O(1)'], ['Peek', 'O(1)'], ['Search', 'O(n)']],
  cx: () => [
    ['Enqueue', 'O(1)', 'add at the rear'],
    ['Dequeue', 'O(1)', 'remove from the front'],
    ['Peek / Front', 'O(1)', 'look at the front'],
    ['Search', 'O(n)', 'walk from front to rear'],
    ['Space', 'O(n)', 'n slots (some may be wasted)']],
  init: () => ({ cap: 6, f: 0, r: 2, a: [10, 20, 30].map(mkItem).concat(Array(3).fill(null)) }),
  scene(m, h) {
    const it = [], X = i => 70 + i * 96, Y = 100;
    for (let i = 0; i < m.cap; i++) {
      const used = m.a[i];
      it.push(B('s' + i, X(i), Y, 76, 76, '', (!used && i < m.f) ? 'freed' : 'empty'));
      it.push(T('ix' + i, X(i) + 38, Y + 84, '[' + i + ']', 'idx', 50));
    }
    m.a.forEach((c, i) => {
      if (!c) return;
      let cl = '';
      if (h.found === c.id) cl = 'found';
      if (h.del === c.id) cl = 'del';
      if (h.nw === c.id) cl = 'new';
      it.push(B('n' + c.id, X(i), Y, 76, 76, c.v, cl));
    });
    const n = qCount(m);
    if (n > 0) {
      it.push(pill('front', X(m.f) + 38, Y + 108, 'front', 'FRONT ▲', 70));
      it.push(pill('rear', X(m.r) + 38, Y + (m.f === m.r ? 132 : 108), 'rear', 'REAR ▲', 70));
    }
    it.push(T('out', 70, Y - 40, '◀ Dequeue (out)', 'hint', 150));
    it.push(T('in', X(m.cap - 1) + 76 - 10, Y - 40, 'Enqueue (in) ▶', 'hint', 150));
    /* spaced status line, same style as the Stack side panel */
    const sx = [110, 290, 470, 670];
    it.push(T('s1', sx[0], 262, 'front = ' + (n ? m.f : 0), 'info', 150));
    it.push(T('s2', sx[1], 262, 'rear = ' + (n ? m.r : -1), 'info', 150));
    it.push(T('s3', sx[2], 262, 'count = ' + n, 'info', 150));
    it.push(T('s4', sx[3], 262, 'maxSize = ' + m.cap, 'info', 170));
    if (h.warn) it.push(T('wn', 380, 296, h.warn, 'hint', 640));
    return { items: it, W: X(m.cap - 1) + 76 + 70, H: 330 };
  },
  ops: [
    {
      id: 'enq', label: '➕ Enqueue', cls: 'add', needs: ['v'],
      code: ['void enqueue(int value) {', '@chk|    if (rear == maxSize - 1) {         // rear reached the end', '@err|        cout << "Queue Full";  return;', '    }', '@wr|    arr[++rear] = value;', '@inc|    count++;', '}'],
      run(m, a, emit) {
        emit(`Enqueue ${a.v}: is there room after the rear? (rear = ${qCount(m) ? m.r : -1}, last index = ${m.cap - 1})`, {}, 'chk');
        if (m.r >= m.cap - 1) {
          const free = m.f;
          return emit(free > 0
            ? `Queue Full! rear is at the last slot, even though ${free} slot(s) on the left are free but unusable. This is why we need a Circular Queue →`
            : 'Queue Full! All slots are occupied.', { err: true, warn: free > 0 ? '⚠ Wasted space on the left' : '' }, 'err');
        }
        m.r++;
        const c = mkItem(a.v); m.a[m.r] = c;
        emit(`rear moves to ${m.r} and ${a.v} is stored.`, { nw: c.id }, 'wr');
        emit(`count is now ${qCount(m)} → the whole enqueue is O(1)`, { nw: c.id }, 'inc');
      }
    },
    {
      id: 'deq', label: '➖ Dequeue', cls: 'rem',
      code: ['int dequeue() {', '@chk|    if (count == 0) {                  // empty?', '@err|        cout << "Queue Underflow";  return -1;', '    }', '@rd|    int value = arr[front++];          // take from the front', '@dec|    count--;', '@rst|    if (count == 0) { front = 0;  rear = -1; }   // reset', '    return value;', '}'],
      run(m, a, emit) {
        if (!qCount(m)) return emit('Queue Underflow! The queue is empty.', { err: true }, 'err');
        const c = m.a[m.f];
        emit(`The front element is ${c.v}. It leaves first (FIFO).`, { del: c.id }, 'rd');
        m.a[m.f] = null; m.f++;
        emit(`front moves to ${m.f}. The slot behind it is now free, but it can never be reused.`, { warn: '⚠ Wasted space on the left' }, 'dec');
        if (m.f > m.r) {
          m.f = 0; m.r = -1;
          emit('count is 0, so front and rear are reset.', {}, 'rst');
        }
      }
    },
    {
      id: 'peek', label: '👁 Peek front', cls: 'find',
      code: ['int peek() {', '@chk|    if (count == 0) return -1;', '@rd|    return arr[front];', '}'],
      run(m, a, emit) {
        if (!qCount(m)) return emit('The queue is empty.', { err: true }, 'chk');
        const c = m.a[m.f];
        emit(`The front element is ${c.v}.`, { found: c.id }, 'rd');
      }
    }
  ]
};

/* ------------------------ CIRCULAR QUEUE ------------------------ */
S.cqueue = {
  name: 'Circular Queue', icon: '🔄', cxHead: 'Operation', posLabel: 'Index',
  decl: ['int arr[maxSize];   int front = 0, rear = -1, count = 0;'],
  tag: 'A queue whose end connects back to its start, so freed slots are reused. Indexes wrap around using the % (modulo) operator.',
  use: 'Used in: CPU scheduling (round robin), keyboard buffers, streaming data',
  hello: 'Enqueue until it is full, dequeue a few, then enqueue again — the rear wraps around to the freed slots.',
  badges: () => [['Enqueue', 'O(1)'], ['Dequeue', 'O(1)'], ['Peek', 'O(1)'], ['Space', 'O(n)']],
  cx: () => [
    ['Enqueue', 'O(1)', 'rear = (rear + 1) % maxSize'],
    ['Dequeue', 'O(1)', 'front = (front + 1) % maxSize'],
    ['Peek / Front', 'O(1)', 'arr[front]'],
    ['isFull / isEmpty', 'O(1)', 'check count'],
    ['Space', 'O(n)', 'no wasted slots']],
  init: () => ({ cap: 6, f: 0, n: 3, a: [10, 20, 30].map(mkItem).concat(Array(3).fill(null)) }),
  scene(m, h) {
    const it = [], cx = 230, cy = 172, R = 112, N = m.cap;
    const pos = (i, r) => { const t = -Math.PI / 2 + i * 2 * Math.PI / N; return [cx + r * Math.cos(t), cy + r * Math.sin(t)]; };
    for (let i = 0; i < N; i++) {
      const [x, y] = pos(i, R), [tx, ty] = pos(i, R + 46);
      it.push(B('s' + i, x - 29, y - 29, 58, 58, '', 'empty'));
      it.push(T('ix' + i, tx, ty - 8, '[' + i + ']', 'idx', 40));
    }
    m.a.forEach((c, i) => {
      if (!c) return;
      let cl = '';
      if (h.found === c.id) cl = 'found';
      if (h.del === c.id) cl = 'del';
      if (h.nw === c.id) cl = 'new';
      const [x, y] = pos(i, R);
      it.push(B('n' + c.id, x - 29, y - 29, 58, 58, c.v, cl + ' circ'));
    });
    const rearIdx = m.n ? (m.f + m.n - 1) % N : -1;
    if (m.n > 0) {
      const [fx, fy] = pos(m.f, R - 58), [rx, ry] = pos(rearIdx, R - (rearIdx === m.f ? 84 : 58));
      it.push(pill('front', fx, fy - 9, 'front', 'FRONT', 58));
      it.push(pill('rear', rx, ry - 9, 'rear', 'REAR', 58));
    }
    it.push(T('c1', cx, cy - 18, '<b style="font-size:22px;color:#13213f">' + m.n + ' / ' + N + '</b>', '', 80));
    it.push(T('c2', cx, cy + 8, 'count', 'hint', 80));
    const fm = h.fm ? h.fm : `front = ${m.f}<br>rear = ${rearIdx < 0 ? -1 : rearIdx}<br>count = ${m.n}<br>maxSize = ${N}`;
    it.push(B('fm', 440, 112, 330, 112, '<div style="line-height:1.7">' + fm + '</div>', 'formula'));
    it.push(T('fn', 605, 236, 'Formula: next = (index + 1) % maxSize', 'hint', 330));
    return { items: it, W: 800, H: 350 };
  },
  ops: [
    {
      id: 'enq', label: '➕ Enqueue', cls: 'add', needs: ['v'],
      code: ['void enqueue(int value) {', '@chk|    if (count == maxSize) {            // full?', '@err|        cout << "Queue Full";  return;', '    }', '@mod|    rear = (rear + 1) % maxSize;       // wrap around', '@wr|    arr[rear] = value;', '@inc|    count++;', '}'],
      run(m, a, emit) {
        emit(`Enqueue ${a.v}: is the queue full? count ${m.n} / maxSize ${m.cap}`, {}, 'chk');
        if (m.n >= m.cap) return emit('Queue Full! Every slot is occupied.', { err: true }, 'err');
        const old = m.n ? (m.f + m.n - 1) % m.cap : (m.f - 1 + m.cap) % m.cap;
        const idx = (m.f + m.n) % m.cap;
        emit(`New rear index = (${old} + 1) % ${m.cap} = ${idx}`, { fm: `rear = (${old} + 1) % ${m.cap}<br>     = ${idx}` }, 'mod');
        const c = mkItem(a.v); m.a[idx] = c; m.n++;
        emit(`${a.v} is stored at index ${idx}${idx < old ? ' — the rear wrapped around to the start!' : ''}`, { nw: c.id, fm: `rear = ${idx}${idx < old ? '  (wrapped!)' : ''}<br>count = ${m.n}` }, 'wr');
        emit(`count is now ${m.n} → O(1)`, { nw: c.id }, 'inc');
      }
    },
    {
      id: 'deq', label: '➖ Dequeue', cls: 'rem',
      code: ['int dequeue() {', '@chk|    if (count == 0) {                  // empty?', '@err|        cout << "Queue Underflow";  return -1;', '    }', '@rd|    int value = arr[front];', '@mod|    front = (front + 1) % maxSize;     // wrap around', '@dec|    count--;', '    return value;', '}'],
      run(m, a, emit) {
        if (!m.n) return emit('Queue Underflow! The queue is empty.', { err: true }, 'err');
        const c = m.a[m.f];
        emit(`The front element is ${c.v}; it leaves first.`, { del: c.id }, 'rd');
        const nf = (m.f + 1) % m.cap;
        m.a[m.f] = null;
        const fm = `front = (${m.f} + 1) % ${m.cap}<br>      = ${nf}`;
        m.f = nf; m.n--;
        emit(`front moves to (${(nf - 1 + m.cap) % m.cap} + 1) % ${m.cap} = ${nf}. The freed slot can be reused later.`, { fm }, 'mod');
        emit(`count is now ${m.n}`, {}, 'dec');
      }
    },
    {
      id: 'peek', label: '👁 Peek front', cls: 'find',
      code: ['int peek() {', '@chk|    if (count == 0) return -1;', '@rd|    return arr[front];', '}'],
      run(m, a, emit) {
        if (!m.n) return emit('The queue is empty.', { err: true }, 'chk');
        const c = m.a[m.f];
        emit(`The front element is ${c.v}.`, { found: c.id }, 'rd');
      }
    }
  ]
};

/* =====================================================================
   LINKED LISTS: singly, doubly, circular singly, circular doubly
   One engine, four variants (flags: doubly, circular).
   ===================================================================== */
const cells = (D, p, v, n) => D
  ? `<div class="cells"><span class="c p">${p}</span><span class="c d">${v}</span><span class="c p">${n}</span></div>`
  : `<div class="cells"><span class="c d">${v}</span><span class="c p">${n}</span></div>`;

function llScene(m, h) {
  const D = m.doubly, C = m.circular, n = m.nodes.length;
  const w = D ? 158 : 102, gap = D ? 52 : 56, X0 = D ? 66 : 40, Y = 150, Hh = 62;
  const X = i => X0 + i * (w + gap);
  const mid = Y + Hh / 2, it = [];
  const nodeAt = i => (C ? m.nodes[((i % n) + n) % n] : m.nodes[i]);

  /* nodes */
  m.nodes.forEach((nd, i) => {
    const nx = nodeAt(i + 1), pv = nodeAt(i - 1);
    let cl = 'node';
    if ((h.vis || []).includes(nd.id)) cl += ' vis';
    if (h.cur === i) cl += ' cur';
    if (h.found === i) cl += ' found';
    if (h.nw === nd.id) cl += ' new';
    if (h.del === i) cl += ' del';
    it.push(B('n' + nd.id, X(i), Y, w, Hh, cells(D, pv ? addrOf(pv.id) : 'NULL', nd.v, nx ? addrOf(nx.id) : 'NULL'), cl));
    it.push(T('ad' + nd.id, X(i) + w / 2, Y + Hh + 4, '@' + addrOf(nd.id), 'addr', 80));
  });

  /* arrows between neighbours */
  for (let i = 0; i < n - 1; i++) {
    if (D) {
      it.push(L('f' + m.nodes[i].id, X(i) + w, Y + 20, X(i + 1), Y + 20, 'a'));
      it.push(L('b' + m.nodes[i + 1].id, X(i + 1), Y + Hh - 20, X(i) + w, Y + Hh - 20, 'b'));
    } else {
      it.push(L('f' + m.nodes[i].id, X(i) + w, mid, X(i + 1), mid, 'a'));
    }
  }

  /* NULL terminators (non-circular) */
  if (!C) {
    if (n > 0) {
      const last = n - 1, ny = D ? Y + 20 : mid;
      it.push(B('nullR', X(last) + w + 36, ny - 16, 46, 32, 'NULL', 'null'));
      it.push(L('fnull', X(last) + w, ny, X(last) + w + 36, ny, 'a'));
      if (D) {
        it.push(B('nullL', 6, Y + Hh - 20 - 16, 46, 32, 'NULL', 'null'));
        it.push(L('bnull', X(0), Y + Hh - 20, 52, Y + Hh - 20, 'b'));
      }
    } else {
      it.push(B('nullE', X0 + 6, mid - 16, 56, 32, 'NULL', 'null'));
    }
  }

  /* circular loop arrows */
  if (C && n > 0) {
    const bot = Y + Hh, last = n - 1;
    const x1 = X(last) + w - 24, x2 = X(0) + 24, ly = bot + 40;
    it.push(...PL('lf', [[x1, bot], [x1, ly], [x2, ly], [x2, bot]], 'a'));
    if (D && n > 1) {
      const y1 = bot + 64, bx1 = X(0) + w - 24, bx2 = X(last) + 24;
      it.push(...PL('lb', [[bx1, bot], [bx1, y1], [bx2, y1], [bx2, bot]], 'b'));
    }
  }

  /* pointer pills (HEAD / TAIL / cur / prev / temp), stacked above nodes */
  const headIdx = h.headAt !== undefined ? h.headAt : (n ? 0 : -1);
  const tailIdx = (D || C) ? (h.tailAt !== undefined ? h.tailAt : n - 1) : -2;
  const labs = [['head', headIdx, 'HEAD'], ['tail', tailIdx, 'TAIL'], ['cur', h.cur, 'cur'], ['prev', h.prev, 'prev'], ['temp', h.temp, 'temp']];
  const stack = {};
  labs.forEach(([name, idx, text]) => {
    if (idx === undefined || idx === null || idx < 0 || idx >= n) return;
    const k = stack[idx] || 0; stack[idx] = k + 1;
    it.push(pill('p_' + name, X(idx) + 30, Y - 28 - k * 22, name, text + ' ▼', 56));
  });
  if (n === 0) it.push(pill('p_head', X0 + 34, mid - 54, 'head', 'HEAD ▼', 56));

  /* floating new node (while its pointers are being set) */
  if (h.fl) {
    const f = h.fl, fx = Math.max(6, X(f.at) - (w + gap) / 2), fy = 6;
    const txt = p => (p === undefined ? '?' : p === null ? 'NULL' : p === 'self' ? addrOf(f.node.id) : (m.nodes[p] ? addrOf(m.nodes[p].id) : 'NULL'));
    it.push(B('n' + f.node.id, fx, fy, w, Hh, cells(D, txt(f.pv), f.node.v, txt(f.nx)), 'node fl'));
    if (typeof f.nx === 'number' && m.nodes[f.nx]) it.push(L('fln', fx + w * 0.78, fy + Hh, X(f.nx) + w * 0.3, Y - 2, 'f'));
    if (D && typeof f.pv === 'number' && m.nodes[f.pv]) it.push(L('flp', fx + w * 0.22, fy + Hh, X(f.pv) + w * 0.7, Y - 2, 'f'));
  }

  /* traversal output */
  if (h.out) it.push(B('out', 20, Y + Hh + 100 + (C ? 54 : 0), 520, 34, '<span>Visited:</span>' + h.out.map(v => `<i>${v}</i>`).join(''), 'outbar'));

  const W = Math.max(720, X(Math.max(n, 1)) + 70);
  return { items: it, W, H: Y + Hh + 118 + (C ? (D ? 50 : 30) : 0) };
}

function makeLL(id, name, icon, D, C) {
  const mk = v => ({ id: uid(), v });
  const limit = m => m.nodes.length >= 7;
  const LIM = 'Demo limit: this lab shows at most 7 nodes.';
  const fl = (nd, at, extra) => ({ fl: Object.assign({ node: nd, at }, extra || {}) });
  const NEW = D ? 'new Node{value, nullptr, nullptr}' : 'new Node{value, nullptr}';

  /* ------------ operations (steps are tagged with code-line names) ------------ */
  function insertHead(m, a, emit) {
    const n = m.nodes.length;
    if (limit(m)) return emit(LIM, { err: true }, 'create');
    const nd = mk(a.v);
    emit(`Create a new node holding ${a.v}.`, fl(nd, 0), 'create');
    if (n === 0) {
      emit(C ? 'The list is empty → newNode->next points to itself.' : 'The list is empty → the new node is the whole list.',
        fl(nd, 0, { nx: C ? 'self' : null, pv: D ? (C ? 'self' : null) : undefined }), 'empty');
      m.nodes.unshift(nd);
      return emit('head' + ((D || C) ? ' and tail' : '') + ' now point to the new node.', { nw: nd.id }, 'empty');
    }
    emit(C && !D ? 'newNode->next = tail->next   (the old head).' : 'newNode->next = head.',
      fl(nd, 0, { nx: 0, pv: (D && C) ? n - 1 : (D ? null : undefined) }), 'next');
    if (D || C) emit(D && C ? 'head->prev = newNode;  tail->next = newNode.' : D ? 'head->prev = newNode   (the old head now points back).' : 'tail->next = newNode   (the last node now points to the new head).',
      fl(nd, 0, { nx: 0, pv: (D && C) ? n - 1 : (D ? null : undefined) }), 'link2');
    m.nodes.unshift(nd);
    emit('The new node joins the list at the front.', { nw: nd.id, headAt: 1 }, (D || C) ? 'link2' : 'next');
    emit('head now points to the new node → O(1), no traversal needed.', { nw: nd.id }, 'head');
  }

  function insertTail(m, a, emit) {
    const n = m.nodes.length;
    if (limit(m)) return emit(LIM, { err: true }, 'create');
    const nd = mk(a.v);
    emit(`Create a new node holding ${a.v}.`, fl(nd, n), 'create');
    if (n === 0) {
      emit('The list is empty, so the new node is the first node' + ((D || C) ? ' (head and tail).' : ' (head).'), fl(nd, 0, { nx: C ? 'self' : null, pv: D ? (C ? 'self' : null) : undefined }), 'empty');
      m.nodes.push(nd);
      return emit('head' + ((D || C) ? ' and tail' : '') + ' now point to the new node.', { nw: nd.id }, 'empty');
    }
    if (!D && !C) {
      for (let i = 0; i < n; i++) emit(i === 0 ? 'cur = head' : 'cur = cur->next', { cur: i, fl: { node: nd, at: n, nx: null } }, i === 0 ? 'walkinit' : 'walk2');
      emit('cur->next == nullptr → cur is the last node.', { cur: n - 1, fl: { node: nd, at: n, nx: null } }, 'walk');
      m.nodes.push(nd);
      return emit(`cur->next = newNode   → we walked ${n} node(s): O(n)`, { nw: nd.id, cur: n - 1 }, 'link');
    }
    emit(C ? (D ? 'newNode->next = head;  newNode->prev = tail.' : 'newNode->next = tail->next   (the head).') : 'newNode->prev = tail.',
      fl(nd, n, { nx: C ? 0 : null, pv: D ? n - 1 : undefined }), 'next');
    m.nodes.push(nd);
    emit(C ? (D ? 'tail->next = newNode;  head->prev = newNode.' : 'tail->next = newNode.') : 'tail->next = newNode.', { nw: nd.id, tailAt: n - 1 }, 'link2');
    emit('tail = newNode → O(1), the tail pointer saved us from walking.', { nw: nd.id }, 'tail');
  }

  function insertAt(m, a, emit) {
    const n = m.nodes.length;
    if (limit(m)) return emit(LIM, { err: true }, 'create');
    if (a.i < 0 || a.i > n) return emit(`Position must be between 0 and ${n}.`, { err: true }, 'special');
    if (a.i === 0) { emit('Position 0 is the front → same as insertHead.', {}, 'special'); return insertHead(m, a, emit); }
    if (a.i === n) { emit(`Position ${n} is the end → same as insertTail.`, {}, 'special'); return insertTail(m, a, emit); }
    const nd = mk(a.v);
    emit(`Create a new node holding ${a.v}.`, fl(nd, a.i), 'create');
    for (let k = 0; k < a.i; k++) emit(k === 0 ? 'cur = head' : 'cur = cur->next', { cur: k, fl: { node: nd, at: a.i } }, k === 0 ? 'walkinit' : 'walk2');
    emit('Reached the node just before the position.', { cur: a.i - 1, fl: { node: nd, at: a.i } }, 'walk2');
    emit(D ? 'newNode->next = cur->next;  newNode->prev = cur.' : 'newNode->next = cur->next.',
      { cur: a.i - 1, fl: { node: nd, at: a.i, nx: a.i, pv: D ? a.i - 1 : undefined } }, 'next');
    m.nodes.splice(a.i, 0, nd);
    emit(D ? 'cur->next->prev = newNode;  cur->next = newNode.' : 'cur->next = newNode.', { nw: nd.id, cur: a.i - 1 }, 'link2');
    emit('Inserted. Only pointers changed — but finding the position took O(n).', { nw: nd.id }, 'link2');
  }

  function deleteHead(m, a, emit) {
    const n = m.nodes.length;
    if (!n) return emit('List is empty — nothing to delete.', { err: true }, 'empty');
    emit('temp = head   (remember the node to delete).', { temp: 0, del: 0 }, 'temp');
    if (n === 1) {
      emit('It is the only node → the list becomes empty.', { temp: 0, del: 0 }, C ? 'one' : 'head');
      m.nodes.pop();
      return emit('delete temp → the list is now empty.', {}, 'free');
    }
    emit(C ? (D ? 'head = head->next;  head->prev = tail;  tail->next = head.' : 'tail->next = temp->next   (skip the old head).') : 'head = head->next.',
      { temp: 0, del: 0, headAt: 1 }, 'head');
    if (D && !C) emit('head->prev = nullptr   (the new head has nothing before it).', { temp: 0, del: 0, headAt: 1 }, 'link2');
    m.nodes.shift();
    emit('delete temp → the old head is gone. O(1)', { headAt: 0 }, 'free');
  }

  function deleteTail(m, a, emit) {
    const n = m.nodes.length;
    if (!n) return emit('List is empty — nothing to delete.', { err: true }, 'empty');
    if (n === 1) {
      emit('Only one node: it is both head and tail.', { del: 0, temp: 0 }, 'one');
      m.nodes.pop();
      return emit('The list is now empty.', {}, 'free');
    }
    if (!D) {
      for (let i = 0; i < n - 1; i++) emit(i === 0 ? 'cur = head' : 'cur = cur->next', { cur: i }, i === 0 ? 'walkinit' : 'walk2');
      emit(C ? 'cur->next == tail → cur is the node before the tail.' : 'cur->next->next == nullptr → cur is the second-last node.', { cur: n - 2, del: n - 1 }, 'walk');
      emit(C ? 'cur->next = tail->next;  delete tail;  tail = cur.' : 'delete cur->next;  cur->next = nullptr.', { cur: n - 2, del: n - 1 }, 'free');
      m.nodes.pop();
      return emit('Deleted the last node. We had to walk the whole list → O(n).', {}, 'free');
    }
    emit('temp = tail   (no walking needed: the tail pointer is known).', { temp: n - 1, del: n - 1 }, 'temp');
    emit(C ? 'tail = tail->prev;  tail->next = head;  head->prev = tail.' : 'tail = tail->prev   (the previous node is one step back).', { temp: n - 1, del: n - 1, tailAt: n - 2 }, 'tail');
    if (!C) emit('tail->next = nullptr.', { temp: n - 1, del: n - 1, tailAt: n - 2 }, 'link2');
    m.nodes.pop();
    emit('delete temp → deleted in O(1) thanks to the prev pointer.', {}, 'free');
  }

  function deleteValue(m, a, emit) {
    const n = m.nodes.length;
    if (!n) return emit('List is empty — nothing to delete.', { err: true }, 'init');
    for (let i = 0; i < n; i++) {
      emit(`Is ${m.nodes[i].v} equal to ${a.v}?`, { cur: i, prev: i > 0 ? i - 1 : undefined }, 'loop');
      if (m.nodes[i].v === a.v) {
        emit(`Found ${a.v}.`, { found: i, cur: i, prev: i > 0 ? i - 1 : undefined }, 'nf');
        emit(i === 0 ? 'It is the head → head = cur->next.' : (D ? 'cur->prev->next = cur->next;  cur->next->prev = cur->prev   (skip the node).' : 'prev->next = cur->next   (skip the node).'),
          { del: i, cur: i, prev: i > 0 ? i - 1 : undefined, headAt: i === 0 ? (n > 1 ? 1 : -1) : undefined }, 'unlink');
        m.nodes.splice(i, 1);
        return emit('delete cur → node deleted. Finding it cost O(n).', {}, 'free');
      }
      if (i < n - 1) emit('Not equal → move on: prev = cur;  cur = cur->next.', { cur: i, prev: i > 0 ? i - 1 : undefined }, 'adv');
    }
    emit(`${a.v} is not in the list.`, {}, 'nf');
  }

  function search(m, a, emit) {
    const n = m.nodes.length;
    if (!n) return emit('List is empty.', { err: true }, 'init');
    for (let i = 0; i < n; i++) {
      emit(`Is ${m.nodes[i].v} equal to ${a.v}?`, { cur: i }, 'cmp');
      if (m.nodes[i].v === a.v) return emit(`Found ${a.v} at position ${i} 🎉`, { found: i }, 'cmp');
      if (i < n - 1) emit('Not equal → cur = cur->next.', { cur: i }, 'adv');
    }
    emit(C ? `Back at the head after one full circle → ${a.v} is not in the list.` : `Reached nullptr → ${a.v} is not in the list.`, {}, 'nf');
  }

  function traverse(m, a, emit) {
    const n = m.nodes.length;
    if (!n) return emit('List is empty.', { err: true }, 'init');
    const out = [], seen = [];
    for (let i = 0; i < n; i++) {
      out.push(m.nodes[i].v); seen.push(m.nodes[i].id);
      emit(`Visit ${m.nodes[i].v}`, { cur: i, vis: seen.slice(0, -1), out: out.slice() }, 'visit');
    }
    emit(C ? 'cur reached the head again → stop. (A circular list never ends with nullptr.)' : 'cur became nullptr → traversal finished.', { out: out.slice() }, 'loop');
  }

  /* ------------ C++ code (tagged lines are highlighted while the step runs) ------------ */
  const T_NODE = D ? 'new Node{value, nullptr, nullptr}' : 'new Node{value, nullptr}';
  const code = {
    ih: D && C ? ['void insertHead(int value) {', `@create|    Node* newNode = ${T_NODE};`, '@empty|    if (head == nullptr) { head = tail = newNode; newNode->next = newNode->prev = newNode; return; }', '@next|    newNode->next = head;   newNode->prev = tail;', '@link2|    head->prev = newNode;   tail->next = newNode;', '@head|    head = newNode;', '}']
      : D ? ['void insertHead(int value) {', `@create|    Node* newNode = ${T_NODE};`, '@empty|    if (head == nullptr) { head = tail = newNode; return; }', '@next|    newNode->next = head;', '@link2|    head->prev = newNode;', '@head|    head = newNode;', '}']
        : C ? ['void insertHead(int value) {', `@create|    Node* newNode = ${T_NODE};`, '@empty|    if (tail == nullptr) { tail = newNode; newNode->next = newNode; return; }', '@next|    newNode->next = tail->next;          // the old head', '@link2|    tail->next = newNode;                // newNode is the new head', '@head|    // head is now tail->next', '}']
          : ['void insertHead(int value) {', `@create|    Node* newNode = ${T_NODE};`, '@next|    newNode->next = head;', '@head|    head = newNode;', '}'],
    it: !D && !C ? ['void insertTail(int value) {', `@create|    Node* newNode = ${T_NODE};`, '@empty|    if (head == nullptr) { head = newNode; return; }', '@walkinit|    Node* cur = head;', '@walk|    while (cur->next != nullptr)', '@walk2|        cur = cur->next;', '@link|    cur->next = newNode;', '}']
      : D && C ? ['void insertTail(int value) {', `@create|    Node* newNode = ${T_NODE};`, '@empty|    if (head == nullptr) { head = tail = newNode; newNode->next = newNode->prev = newNode; return; }', '@next|    newNode->next = head;   newNode->prev = tail;', '@link2|    tail->next = newNode;   head->prev = newNode;', '@tail|    tail = newNode;', '}']
        : D ? ['void insertTail(int value) {', `@create|    Node* newNode = ${T_NODE};`, '@empty|    if (tail == nullptr) { head = tail = newNode; return; }', '@next|    newNode->prev = tail;', '@link2|    tail->next = newNode;', '@tail|    tail = newNode;', '}']
          : ['void insertTail(int value) {', `@create|    Node* newNode = ${T_NODE};`, '@empty|    if (tail == nullptr) { tail = newNode; newNode->next = newNode; return; }', '@next|    newNode->next = tail->next;          // the head', '@link2|    tail->next = newNode;', '@tail|    tail = newNode;', '}'],
    ia: ['void insertAt(int pos, int value) {        // 0 = head,  count = tail', '@special|    if (pos == 0) { insertHead(value); return; }', '    if (pos == count) { insertTail(value); return; }', `@create|    Node* newNode = ${T_NODE};`, '@walkinit|    Node* cur = head;', '@walk2|    for (int i = 0; i < pos - 1; i++)  cur = cur->next;', D ? '@next|    newNode->next = cur->next;   newNode->prev = cur;' : '@next|    newNode->next = cur->next;', D ? '@link2|    cur->next->prev = newNode;   cur->next = newNode;' : '@link2|    cur->next = newNode;', '}'],
    dh: D && C ? ['void deleteHead() {', '@empty|    if (head == nullptr) return;', '@temp|    Node* temp = head;', '@one|    if (head == tail) { head = tail = nullptr; }', '@head|    else { head = head->next;   head->prev = tail;   tail->next = head; }', '@free|    delete temp;', '}']
      : D ? ['void deleteHead() {', '@empty|    if (head == nullptr) return;', '@temp|    Node* temp = head;', '@head|    head = head->next;', '@link2|    if (head != nullptr) head->prev = nullptr;   else tail = nullptr;', '@free|    delete temp;', '}']
        : C ? ['void deleteHead() {', '@empty|    if (tail == nullptr) return;', '@temp|    Node* temp = tail->next;             // the head', '@one|    if (temp == tail) tail = nullptr;    // only node', '@head|    else tail->next = temp->next;        // skip the old head', '@free|    delete temp;', '}']
          : ['void deleteHead() {', '@empty|    if (head == nullptr) return;', '@temp|    Node* temp = head;', '@head|    head = head->next;', '@free|    delete temp;', '}'],
    dt: D && C ? ['void deleteTail() {', '@empty|    if (head == nullptr) return;', '@temp|    Node* temp = tail;', '@one|    if (head == tail) { head = tail = nullptr; }', '@tail|    else { tail = tail->prev;   tail->next = head;   head->prev = tail; }', '@free|    delete temp;', '}']
      : D ? ['void deleteTail() {', '@empty|    if (tail == nullptr) return;', '@temp|    Node* temp = tail;', '@tail|    tail = tail->prev;', '@link2|    if (tail != nullptr) tail->next = nullptr;   else head = nullptr;', '@free|    delete temp;', '}']
        : C ? ['void deleteTail() {', '@empty|    if (tail == nullptr) return;', '@one|    if (tail->next == tail) { delete tail; tail = nullptr; return; }', '@walkinit|    Node* cur = tail->next;              // the head', '@walk|    while (cur->next != tail)', '@walk2|        cur = cur->next;', '@free|    cur->next = tail->next;   delete tail;   tail = cur;', '}']
          : ['void deleteTail() {', '@empty|    if (head == nullptr) return;', '@one|    if (head->next == nullptr) { delete head; head = nullptr; return; }', '@walkinit|    Node* cur = head;', '@walk|    while (cur->next->next != nullptr)', '@walk2|        cur = cur->next;', '@free|    delete cur->next;   cur->next = nullptr;', '}'],
    dv: ['void deleteValue(int value) {', '@init|    Node* cur = head;   Node* prev = nullptr;', '@loop|    while (cur != nullptr && cur->data != value) {' + (C ? '    // circular: stop after one round' : ''), '@adv|        prev = cur;   cur = cur->next;', '    }', '@nf|    if (cur == nullptr) return;                 // not found', D ? '@unlink|    cur->prev->next = cur->next;   cur->next->prev = cur->prev;   // skip cur' : '@unlink|    if (prev == nullptr) head = cur->next;  else prev->next = cur->next;', '@free|    delete cur;', '}'],
    se: ['bool search(int value) {', '@init|    Node* cur = head;', '@loop|    while (cur != nullptr) {' + (C ? '          // circular: repeat count times' : ''), '@cmp|        if (cur->data == value) return true;', '@adv|        cur = cur->next;', '    }', '@nf|    return false;                       // not found', '}'],
    tr: ['void traverse() {', '@init|    Node* cur = head;', '@loop|    while (cur != nullptr) {' + (C ? '          // circular: stop when cur == head again' : ''), '@visit|        cout << cur->data << " ";', '@adv|        cur = cur->next;', '    }', '}']
  };

  const cx = [
    ['Insert at head', 'O(1)', C ? 'tail->next is the head' : 'only head changes'],
    ['Insert at tail', D || C ? 'O(1)' : 'O(n)', D || C ? 'tail pointer — no walking' : 'walk to the last node (O(1) with a tail pointer)'],
    ['Insert at position', 'O(n)', 'walk to the position'],
    ['Delete head', 'O(1)', 'move head forward'],
    ['Delete tail', D ? 'O(1)' : 'O(n)', D ? 'tail->prev gives the previous node' : 'need the node before the tail'],
    ['Delete by value', 'O(n)', 'search first, then relink'],
    ['Search / Access k-th', 'O(n)', 'no indexing — follow the links'],
    ['Space', 'O(n)', D ? 'two pointers per node' : 'one pointer per node']];

  const tags = {
    sll: 'Each node holds data and the address of the NEXT node. The list is reached only through head and ends at nullptr.',
    dll: 'Each node holds data plus the addresses of the NEXT and the PREVIOUS node, so you can walk both ways.',
    csll: 'The last node points back to the first one, so the list is a closed loop with no nullptr. We keep a tail pointer (head = tail->next).',
    cdll: 'Both directions and a closed loop: tail->next = head and head->prev = tail. Every node always has a neighbour on each side.'
  };
  const uses = {
    sll: 'Used in: stacks / queues, hash-table chains, music playlists',
    dll: 'Used in: browser history, undo / redo, text editors',
    csll: 'Used in: round-robin scheduling, multiplayer turns',
    cdll: 'Used in: media players (repeat), carousel / LRU caches'
  };
  const decls = {
    sll: ['struct Node { int data;  Node* next; };', 'Node* head = nullptr;'],
    dll: ['struct Node { int data;  Node* prev;  Node* next; };', 'Node *head = nullptr, *tail = nullptr;'],
    csll: ['struct Node { int data;  Node* next; };', 'Node* tail = nullptr;      // head is tail->next'],
    cdll: ['struct Node { int data;  Node* prev;  Node* next; };', 'Node *head = nullptr, *tail = nullptr;']
  };

  S[id] = {
    name, icon, cxHead: 'Operation', posLabel: 'Position', decl: decls[id],
    tag: tags[id], use: uses[id],
    hello: 'Look at the node boxes: the small cells hold ADDRESSES (@0x…) of neighbouring nodes. Run an operation and watch the pointers.',
    badges: () => [['Insert head', 'O(1)'], ['Insert tail', D || C ? 'O(1)' : 'O(n)'], ['Search', 'O(n)'], ['Delete tail', D ? 'O(1)' : 'O(n)']],
    cx: () => cx,
    init: () => ({ doubly: D, circular: C, nodes: [10, 20, 30].map(mk) }),
    scene: llScene,
    ops: [
      { id: 'ih', label: '⇤ Insert head', cls: 'add', needs: ['v'], code: code.ih, run: insertHead },
      { id: 'it', label: '⇥ Insert tail', cls: 'add', needs: ['v'], code: code.it, run: insertTail },
      { id: 'ia', label: '⤵ Insert at pos', cls: 'add', needs: ['v', 'i'], code: code.ia, run: insertAt },
      { id: 'dh', label: '✕ Delete head', cls: 'rem', code: code.dh, run: deleteHead },
      { id: 'dt', label: '✕ Delete tail', cls: 'rem', code: code.dt, run: deleteTail },
      { id: 'dv', label: '✕ Delete value', cls: 'rem', needs: ['v'], code: code.dv, run: deleteValue },
      { id: 'se', label: '🔍 Search', cls: 'find', needs: ['v'], code: code.se, run: search },
      { id: 'tr', label: '➜ Traverse', cls: 'trv', code: code.tr, run: traverse }
    ]
  };
}

makeLL('sll', 'Singly Linked List', '➡', false, false);
makeLL('dll', 'Doubly Linked List', '↔', true, false);
makeLL('csll', 'Circular Singly Linked List', '🔁', false, true);
makeLL('cdll', 'Circular Doubly Linked List', '♾', true, true);

/* =====================================================================
   TREES: Binary Tree and Binary Search Tree (non-linear structures)
   ===================================================================== */
const tn = v => ({ id: uid(), v, l: null, r: null });

function treeNodes(root) {
  const arr = [];
  (function go(n, d) { if (!n) return; go(n.l, d + 1); arr.push({ n, d }); go(n.r, d + 1); })(root, 0);
  return arr;
}
const treeSize = root => treeNodes(root).length;

function treeScene(m, h) {
  const list = treeNodes(m.root);
  const pos = new Map();
  list.forEach((o, i) => pos.set(o.n.id, { x: 56 + i * 56, y: 44 + o.d * 80, n: o.n }));
  const maxD = list.reduce((a, o) => Math.max(a, o.d), 0);
  const it = [];
  list.forEach(o => {
    const p = pos.get(o.n.id);
    [o.n.l, o.n.r].forEach((c, k) => {
      if (!c) return;
      const q = pos.get(c.id);
      it.push(L('e' + o.n.id + (k ? 'r' : 'l'), p.x, p.y, q.x, q.y, 'e', false));
    });
  });
  list.forEach(o => {
    const p = pos.get(o.n.id), id = o.n.id;
    let cl = 'circ';
    if ((h.vis || []).includes(id)) cl += ' vis';
    if (h.cur === id) cl += ' cur';
    if (h.found === id) cl += ' found';
    if (h.nw === id) cl += ' new';
    if (h.del === id) cl += ' del';
    it.push(B('n' + id, p.x - 22, p.y - 22, 44, 44, o.n.v, cl));
  });
  const W = Math.max(720, 112 + list.length * 56);
  const baseY = 44 + maxD * 80 + 56;
  if (!list.length) it.push(T('emp', W / 2, 90, 'The tree is empty — insert a value to create the root.', 'hint', 420));
  if (h.out) it.push(B('out', 20, baseY, W - 40, 36, '<span>Output:</span>' + h.out.map(v => `<i>${v}</i>`).join(''), 'outbar'));
  if (h.q) it.push(T('q', 20 + 260, baseY + 42, 'Queue: [ ' + h.q.join(', ') + ' ]', 'hint', 520));
  return { items: it, W, H: Math.max(300, baseY + (h.out ? 90 : 36)) };
}

/* ---- traversals (shared) ---- */
function doTraverse(m, kind, emit) {
  const out = [], vis = [];
  const visit = (n, msg, ln) => { out.push(n.v); vis.push(n.id); emit(msg, { cur: n.id, vis: vis.slice(0, -1), out: out.slice() }, ln); };
  if (!m.root) return emit('The tree is empty.', { err: true }, 'base');
  if (kind === 'pre') {
    (function go(n) {
      if (!n) return;
      visit(n, `Visit ${n.v} first (Root → Left → Right)`, 'visit');
      go(n.l); go(n.r);
    })(m.root);
  } else if (kind === 'in') {
    (function go(n) {
      if (!n) return;
      if (n.l) emit(`At ${n.v}: go to the LEFT child first`, { cur: n.id, vis: vis.slice(), out: out.slice() }, 'left');
      go(n.l);
      visit(n, `Left side done → visit ${n.v} (Left → Root → Right)`, 'visit');
      go(n.r);
    })(m.root);
  } else if (kind === 'post') {
    (function go(n) {
      if (!n) return;
      if (n.l || n.r) emit(`At ${n.v}: children first`, { cur: n.id, vis: vis.slice(), out: out.slice() }, 'left');
      go(n.l); go(n.r);
      visit(n, `Both children done → visit ${n.v} (Left → Right → Root)`, 'visit');
    })(m.root);
  } else {
    const q = [m.root];
    while (q.length) {
      const n = q.shift();
      if (n.l) q.push(n.l);
      if (n.r) q.push(n.r);
      out.push(n.v); vis.push(n.id);
      emit(`Visit ${n.v}, then add its children to the queue`, { cur: n.id, vis: vis.slice(0, -1), out: out.slice(), q: q.map(x => x.v) }, 'visit');
    }
  }
  emit(kind === 'in' && m.kind === 'bst' ? 'Done — inorder of a BST always comes out SORTED ✨' : 'Traversal complete. Every node visited once → O(n).', { out: out.slice(), vis: vis.slice() }, null);
}
const trvCode = {
  pre: ['void preorder(Node* node) {', '@base|    if (node == nullptr) return;', '@visit|    cout << node->data << " ";          // Root', '@left|    preorder(node->left);                // Left', '@right|    preorder(node->right);               // Right', '}'],
  in: ['void inorder(Node* node) {', '@base|    if (node == nullptr) return;', '@left|    inorder(node->left);                 // Left', '@visit|    cout << node->data << " ";          // Root', '@right|    inorder(node->right);                // Right', '}'],
  post: ['void postorder(Node* node) {', '@base|    if (node == nullptr) return;', '@left|    postorder(node->left);               // Left', '@right|    postorder(node->right);              // Right', '@visit|    cout << node->data << " ";          // Root', '}'],
  lvl: ['void levelOrder() {', '    queue<Node*> q;   q.push(root);', '@loop|    while (!q.empty()) {', '@pop|        Node* node = q.front();   q.pop();', '@visit|        cout << node->data << " ";', '@push|        if (node->left)  q.push(node->left);', '        if (node->right) q.push(node->right);', '    }', '}']
};
const trvOps = () => [
  { id: 'pre', label: 'Preorder', cls: 'trv', code: trvCode.pre, run: (m, a, e) => doTraverse(m, 'pre', e) },
  { id: 'in', label: 'Inorder', cls: 'trv', code: trvCode.in, run: (m, a, e) => doTraverse(m, 'in', e) },
  { id: 'post', label: 'Postorder', cls: 'trv', code: trvCode.post, run: (m, a, e) => doTraverse(m, 'post', e) },
  { id: 'lvl', label: 'Level order', cls: 'trv', code: trvCode.lvl, run: (m, a, e) => doTraverse(m, 'lvl', e) }
];
const TREE_LIMIT = 15;

/* ------------------------- BINARY TREE ------------------------- */
function btFrom(vals) {
  const root = tn(vals[0]), q = [root]; let i = 1;
  while (i < vals.length) {
    const n = q.shift();
    n.l = tn(vals[i++]); q.push(n.l);
    if (i < vals.length) { n.r = tn(vals[i++]); q.push(n.r); }
  }
  return root;
}

S.bt = {
  name: 'Binary Tree', icon: '🌿', cxHead: 'Operation', posLabel: 'Index',
  tag: 'A hierarchy where every node has at most two children: LEFT and RIGHT. There is no ordering rule between values.',
  use: 'Used in: expression trees, file systems, decision making, game states',
  hello: 'Insert values — a binary tree fills level by level, left to right. Then try the four traversals.',
  badges: () => [['Insert', 'O(n)'], ['Search', 'O(n)'], ['Traversal', 'O(n)'], ['Space', 'O(n)']],
  cx: () => [
    ['Insert (level order)', 'O(n)', 'find the first free spot'],
    ['Search', 'O(n)', 'no order → check every node'],
    ['Traversals', 'O(n)', 'each node visited once'],
    ['Space', 'O(n)', 'n nodes (O(h) recursion stack)']],
  decl: ['struct Node { int data;  Node *left, *right; };', 'Node* root = nullptr;'],
  init: () => ({ kind: 'bt', root: btFrom([8, 3, 10, 1, 6, 14, 4]) }),
  scene: treeScene,
  ops: [
    {
      id: 'ins', label: '＋ Insert', cls: 'add', needs: ['v'],
      code: ['void insert(int value) {', '@create|    Node* newNode = new Node{value, nullptr, nullptr};', '@root|    if (root == nullptr) { root = newNode; return; }', '    queue<Node*> q;   q.push(root);', '@loop|    while (!q.empty()) {', '@pop|        Node* node = q.front();   q.pop();', '@left|        if (node->left == nullptr)  { node->left = newNode;  return; }', '@right|        if (node->right == nullptr) { node->right = newNode; return; }', '@push|        q.push(node->left);   q.push(node->right);', '    }', '}'],
      run(m, a, emit) {
        if (treeSize(m.root) >= TREE_LIMIT) return emit('Demo limit: this lab shows at most 15 nodes.', { err: true }, 'create');
        const nd = tn(a.v);
        if (!m.root) { m.root = nd; return emit(`The tree was empty, so ${a.v} becomes the root.`, { nw: nd.id }, 'root'); }
        const q = [m.root];
        while (q.length) {
          const n = q.shift();
          emit(`Check ${n.v}: left is ${n.l ? 'taken' : 'FREE'}, right is ${n.r ? 'taken' : 'FREE'}`, { cur: n.id }, 'pop');
          if (!n.l) { n.l = nd; return emit(`${n.v} has no left child → insert ${a.v} there`, { nw: nd.id }, 'left'); }
          if (!n.r) { n.r = nd; return emit(`${n.v} has no right child → insert ${a.v} there`, { nw: nd.id }, 'right'); }
          q.push(n.l, n.r);
        }
      }
    },
    {
      id: 'find', label: '🔍 Search', cls: 'find', needs: ['v'],
      code: ['bool search(int value) {', '    queue<Node*> q;   q.push(root);', '@loop|    while (!q.empty()) {', '@pop|        Node* node = q.front();   q.pop();', '@cmp|        if (node->data == value) return true;', '@push|        if (node->left)  q.push(node->left);', '        if (node->right) q.push(node->right);', '    }', '@nf|    return false;', '}'],
      run(m, a, emit) {
        if (!m.root) return emit('The tree is empty.', { err: true }, 'nf');
        const q = [m.root];
        while (q.length) {
          const n = q.shift();
          emit(`Is ${n.v} equal to ${a.v}?`, { cur: n.id }, 'cmp');
          if (n.v === a.v) return emit(`Found ${a.v} 🎉 (a plain binary tree has no order, so we had to look around)`, { found: n.id }, 'cmp');
          if (n.l) q.push(n.l);
          if (n.r) q.push(n.r);
        }
        emit(`${a.v} is not in the tree (all nodes checked → O(n)).`, {}, 'nf');
      }
    },
    ...trvOps(),
    {
      id: 'clear', label: '↺ Reset sample', cls: 'misc', instant: true,
      run(m, a, emit) { m.root = btFrom([8, 3, 10, 1, 6, 14, 4]); emit('Sample binary tree loaded.', {}, null); }
    },
    {
      id: 'empty', label: '🗑 Clear', cls: 'misc', instant: true,
      run(m, a, emit) { m.root = null; emit('Tree cleared. Insert a value to start again.', {}, null); }
    }
  ]
};

/* ------------------------- BINARY SEARCH TREE ------------------------- */
function bstFrom(vals) {
  let root = null;
  vals.forEach(v => {
    const nd = tn(v);
    if (!root) { root = nd; return; }
    let c = root;
    for (;;) {
      if (v < c.v) { if (!c.l) { c.l = nd; break; } c = c.l; }
      else { if (!c.r) { c.r = nd; break; } c = c.r; }
    }
  });
  return root;
}
const BAL = [50, 30, 70, 20, 40, 60, 80];
const SKEW = [10, 20, 30, 40, 50, 60, 70];

S.bst = {
  name: 'Binary Search Tree', icon: '🌳', cxHead: 'Operation', posLabel: 'Index',
  tag: 'A binary tree with a rule: values in the LEFT subtree are smaller, values in the RIGHT subtree are larger. That rule makes searching fast.',
  use: 'Used in: dictionaries, databases (indexes), autocomplete, sorted data',
  hello: 'Insert values and see how each one goes left (smaller) or right (larger). Load the "Skewed" demo to see the worst case.',
  badges: () => [['Search', 'O(log n)'], ['Insert', 'O(log n)'], ['Delete', 'O(log n)'], ['Worst', 'O(n)']],
  cx: () => [
    ['Search', 'O(log n)', 'half of the tree is skipped each step'],
    ['Insert', 'O(log n)', 'follow one path down'],
    ['Delete', 'O(log n)', '3 cases: leaf, one child, two children'],
    ['Min / Max', 'O(log n)', 'keep going left / right'],
    ['Traversals', 'O(n)', 'each node visited once'],
    ['Worst case (skewed)', 'O(n)', 'sorted inserts make a chain — try the demo'],
    ['Space', 'O(n)', 'n nodes']],
  decl: ['struct Node { int data;  Node *left, *right; };', 'Node* root = nullptr;'],
  init: () => ({ kind: 'bst', root: bstFrom(BAL) }),
  scene: treeScene,
  ops: [
    {
      id: 'ins', label: '＋ Insert', cls: 'add', needs: ['v'],
      code: ['Node* insert(Node* node, int value) {', '@base|    if (node == nullptr) return new Node{value, nullptr, nullptr};', '@left|    if (value < node->data)       node->left  = insert(node->left,  value);', '@right|    else if (value > node->data)  node->right = insert(node->right, value);', '@dup|    // equal value: duplicate, ignore', '    return node;', '}'],
      run(m, a, emit) {
        if (treeSize(m.root) >= TREE_LIMIT) return emit('Demo limit: this lab shows at most 15 nodes.', { err: true }, 'base');
        const nd = tn(a.v);
        if (!m.root) { m.root = nd; return emit(`The tree was empty, so ${a.v} becomes the root.`, { nw: nd.id }, 'base'); }
        let c = m.root;
        for (;;) {
          if (a.v === c.v) return emit(`${a.v} already exists — a BST does not store duplicates.`, { found: c.id, err: true }, 'dup');
          const left = a.v < c.v;
          emit(`Compare ${a.v} with ${c.v}: ${left ? `${a.v} < ${c.v} → go LEFT` : `${a.v} > ${c.v} → go RIGHT`}`, { cur: c.id }, left ? 'left' : 'right');
          const nx = left ? c.l : c.r;
          if (!nx) {
            if (left) c.l = nd; else c.r = nd;
            return emit(`Empty spot found → ${a.v} is attached as the ${left ? 'left' : 'right'} child of ${c.v}`, { nw: nd.id }, 'base');
          }
          c = nx;
        }
      }
    },
    {
      id: 'find', label: '🔍 Search', cls: 'find', needs: ['v'],
      code: ['bool search(Node* node, int value) {', '@null|    if (node == nullptr) return false;           // empty spot: not found', '@found|    if (value == node->data) return true;', '@go|    if (value < node->data) return search(node->left,  value);', '    return search(node->right, value);', '}'],
      run(m, a, emit) {
        let c = m.root, steps = 0;
        if (!c) return emit('The tree is empty.', { err: true }, 'null');
        while (c) {
          steps++;
          if (a.v === c.v) return emit(`Found ${a.v} after ${steps} comparison(s) 🎉`, { found: c.id }, 'found');
          emit(`${a.v} ${a.v < c.v ? '<' : '>'} ${c.v} → go ${a.v < c.v ? 'LEFT' : 'RIGHT'} (the other half is skipped)`, { cur: c.id }, 'go');
          c = a.v < c.v ? c.l : c.r;
        }
        emit(`Reached an empty spot → ${a.v} is not in the tree.`, {}, 'null');
      }
    },
    {
      id: 'del', label: '✕ Delete', cls: 'rem', needs: ['v'],
      code: ['Node* deleteNode(Node* node, int value) {', '    if (node == nullptr) return nullptr;', '@find|    if (value < node->data)       node->left  = deleteNode(node->left,  value);', '    else if (value > node->data)  node->right = deleteNode(node->right, value);', '    else {', '@leaf|        if (!node->left && !node->right) { delete node; return nullptr; }       // Case 1: leaf', '@one|        if (!node->left)  { Node* t = node->right; delete node; return t; }     // Case 2: one child', '        if (!node->right) { Node* t = node->left;  delete node; return t; }', '@two|        Node* s = node->right;   while (s->left) s = s->left;   // Case 3: inorder successor', '        node->data = s->data;                                     // copy its value here', '@dels|        node->right = deleteNode(node->right, s->data);          // then delete the successor', '    }', '    return node;', '}'],
      run(m, a, emit) {
        let c = m.root, par = null;
        if (!c) return emit('The tree is empty.', { err: true }, 'find');
        while (c && c.v !== a.v) {
          emit(`${a.v} ${a.v < c.v ? '<' : '>'} ${c.v} → go ${a.v < c.v ? 'LEFT' : 'RIGHT'}`, { cur: c.id }, 'find');
          par = c; c = a.v < c.v ? c.l : c.r;
        }
        if (!c) return emit(`${a.v} is not in the tree.`, {}, 'find');
        const replace = (node, child) => { if (!par) m.root = child; else if (par.l === node) par.l = child; else par.r = child; };
        emit(`Found ${a.v}.`, { del: c.id }, 'find');
        if (!c.l && !c.r) {
          emit('Case 1: it is a LEAF → simply remove it.', { del: c.id }, 'leaf');
          replace(c, null);
        } else if (!c.l || !c.r) {
          emit('Case 2: ONE child → that child takes its place.', { del: c.id }, 'one');
          replace(c, c.l || c.r);
        } else {
          emit('Case 3: TWO children → find the inorder successor (smallest value in the right subtree).', { del: c.id }, 'two');
          let s = c.r, sp = c;
          emit(`Go to the right child ${s.v}, then keep going left.`, { del: c.id, cur: s.id }, 'two');
          while (s.l) { sp = s; s = s.l; emit(`Go left → ${s.v}`, { del: c.id, cur: s.id }, 'two'); }
          emit(`Successor is ${s.v}. Copy it into the node being deleted.`, { del: c.id, found: s.id }, 'two');
          c.v = s.v;
          emit(`${a.v} is replaced by ${s.v}. Now delete the successor node.`, { found: c.id, del: s.id }, 'dels');
          if (sp === c) sp.r = s.r; else sp.l = s.r;
          return emit('Deleted. The BST rule still holds.', {}, 'dels');
        }
        emit('Deleted. The BST rule still holds.', {}, null);
      }
    },
    {
      id: 'min', label: '⬇ Min', cls: 'find',
      code: ['int findMin(Node* node) {', '@loop|    while (node->left != nullptr)', '@go|        node = node->left;', '@res|    return node->data;', '}'],
      run(m, a, emit) {
        let c = m.root; if (!c) return emit('The tree is empty.', { err: true }, 'loop');
        while (c.l) { emit(`${c.v} has a left child → keep going left`, { cur: c.id }, 'go'); c = c.l; }
        emit(`No left child → the minimum is ${c.v}`, { found: c.id }, 'res');
      }
    },
    {
      id: 'max', label: '⬆ Max', cls: 'find',
      code: ['int findMax(Node* node) {', '@loop|    while (node->right != nullptr)', '@go|        node = node->right;', '@res|    return node->data;', '}'],
      run(m, a, emit) {
        let c = m.root; if (!c) return emit('The tree is empty.', { err: true }, 'loop');
        while (c.r) { emit(`${c.v} has a right child → keep going right`, { cur: c.id }, 'go'); c = c.r; }
        emit(`No right child → the maximum is ${c.v}`, { found: c.id }, 'res');
      }
    },
    ...trvOps(),
    {
      id: 'bal', label: '⚖ Balanced demo', cls: 'misc', instant: true,
      run(m, a, emit) { m.root = bstFrom(BAL); emit('Balanced tree: height 3 for 7 nodes → searching needs at most 3 steps.', {}, null); }
    },
    {
      id: 'skew', label: '📉 Skewed demo', cls: 'misc', instant: true,
      run(m, a, emit) { m.root = bstFrom(SKEW); emit('Skewed tree: values were inserted in sorted order, so it became a chain. Searching now takes up to 7 steps → O(n)!', { err: true }, null); }
    },
    {
      id: 'empty', label: '🗑 Clear', cls: 'misc', instant: true,
      run(m, a, emit) { m.root = null; emit('Tree cleared. Insert a value to start again.', {}, null); }
    }
  ]
};

/* =====================================================================
   SORTING: Bubble, Insertion, Selection, Quick, Merge
   ===================================================================== */
const DEMO = [38, 72, 15, 90, 44, 27, 63, 51];
const mkArr = vals => vals.map(v => ({ id: uid(), v }));

function sortScene(m, h) {
  const n = m.arr.length, X = i => 44 + i * 64, base = 262, bh = v => 26 + v * 2.05;
  const merge = m.mode === 'pos';
  const it = [];
  if (h.rng) it.push(B('band', X(h.rng[0]) - 8, 14, (h.rng[1] - h.rng[0] + 1) * 64 + 0, base - 8, `range [${h.rng[0]}..${h.rng[1]}]`, 'band'));
  it.push(B('base', 24, base, n * 64 + 36, 3, '', 'baseline'));
  m.arr.forEach((o, i) => {
    let cl = 'bar';
    if (h.lf && i >= h.lf[0] && i <= h.lf[1]) cl += ' lf';
    if (h.rt && i >= h.rt[0] && i <= h.rt[1]) cl += ' rt';
    if ((h.srt || []).includes(i)) cl += ' srt';
    if (h.min === i) cl += ' min';
    if (h.piv === i) cl += ' piv';
    if (h.wr === i) cl += ' new';
    if ((h.cmp || []).includes(i)) cl += ' cmp';
    if ((h.swp || []).includes(i)) cl += ' swp';
    const k = merge ? 'p' + i : 'n' + o.id;
    it.push(B(k, X(i), base - bh(o.v), 48, bh(o.v), o.v, cl));
    it.push(T('ix' + i, X(i) + 24, base + 8, '[' + i + ']', 'idx', 44));
    if (h.piv === i) it.push(pill('pv', X(i) + 24, base - bh(o.v) - 26, 'piv', 'PIVOT', 52));
    if (h.min === i) it.push(pill('mn', X(i) + 24, base - bh(o.v) - 26, 'min', 'MIN', 52));
    if (h.key === i) it.push(pill('ky', X(i) + 24, base - bh(o.v) - 26, 'key', 'KEY', 52));
    if (h.ptr === i) it.push(pill('pt', X(i) + 24, base - bh(o.v) - (h.piv === i || h.min === i ? 50 : 26), 'ptr', 'i', 40));
  });
  const c = h.cnt || { c: 0, s: 0 };
  it.push(T('cnt', 24 + 190, 0, `Comparisons: <b style="color:#13213f">${c.c}</b> &nbsp;·&nbsp; ${merge ? 'Writes' : 'Swaps'}: <b style="color:#13213f">${c.s}</b>`, 'info', 380));
  let H = base + 46;
  if (h.aux) {
    const ay = base + 54;
    it.push(T('auxl', 24 + 40, ay + 4, 'Left half', 'hint', 80));
    h.aux.L.forEach((v, j) => it.push(B('al' + j, 120 + j * 46, ay, 40, 30, v, 'sm lf' + (h.aux.i === j ? ' cmp' : (j < h.aux.i ? ' srt' : '')))));
    const rx = 120 + h.aux.L.length * 46 + 40;
    it.push(T('auxr', rx + 14, ay + 4, 'Right half', 'hint', 80));
    h.aux.R.forEach((v, j) => it.push(B('ar' + j, rx + 64 + j * 46, ay, 40, 30, v, 'sm rt' + (h.aux.j === j ? ' cmp' : (j < h.aux.j ? ' srt' : '')))));
    H = ay + 44;
  }
  return { items: it, W: Math.max(720, 44 + n * 64 + 40), H };
}

/* ---------------- algorithms (each one emits steps) ---------------- */
function algoBubble(m, emit) {
  const a = m.arr, n = a.length; let c = 0, s = 0; const sorted = [];
  for (let i = 0; i < n - 1; i++) {
    let swapped = false;
    emit(`Pass ${i + 1}: bubble the largest remaining value to the right.`, { srt: sorted.slice(), cnt: { c, s } }, 'pass');
    for (let j = 0; j < n - 1 - i; j++) {
      c++;
      emit(`Compare ${a[j].v} and ${a[j + 1].v}`, { cmp: [j, j + 1], srt: sorted.slice(), cnt: { c, s } }, 'cmp');
      if (a[j].v > a[j + 1].v) {
        const x = a[j].v, y = a[j + 1].v;
        [a[j], a[j + 1]] = [a[j + 1], a[j]]; s++; swapped = true;
        emit(`${x} > ${y} → swap them`, { swp: [j, j + 1], srt: sorted.slice(), cnt: { c, s } }, 'swap');
      }
    }
    sorted.push(n - 1 - i);
    emit(`${a[n - 1 - i].v} is now in its final place.`, { srt: sorted.slice(), cnt: { c, s } }, 'early');
    if (!swapped) { emit('No swaps in this pass → the list is sorted, so we can stop early.', { srt: range(0, n - 1), cnt: { c, s } }, 'early'); return { c, s }; }
  }
  emit('Sorted! ✅', { srt: range(0, n - 1), cnt: { c, s } }, null);
}

function algoInsertion(m, emit) {
  const a = m.arr, n = a.length; let c = 0, s = 0;
  for (let i = 1; i < n; i++) {
    emit(`Take ${a[i].v} (the KEY) and insert it into the sorted part on its left.`, { key: i, srt: range(0, i - 1), cnt: { c, s } }, 'key');
    let j = i;
    while (j > 0) {
      c++;
      emit(`Is ${a[j - 1].v} > ${a[j].v} ?`, { cmp: [j - 1, j], srt: range(0, i).filter(x => x !== j && x !== j - 1), cnt: { c, s } }, 'cmp');
      if (a[j - 1].v > a[j].v) {
        [a[j - 1], a[j]] = [a[j], a[j - 1]]; s++;
        emit('Yes → shift it one place to the left', { swp: [j - 1, j], srt: range(0, i).filter(x => x !== j && x !== j - 1), cnt: { c, s } }, 'swap');
        j--;
      } else {
        emit('No → the key is in the right place', { srt: range(0, i), cnt: { c, s } }, 'done');
        break;
      }
    }
    if (j === 0) emit('The key reached the front.', { srt: range(0, i), cnt: { c, s } }, 'done');
  }
  emit('Sorted! ✅', { srt: range(0, n - 1), cnt: { c, s } }, null);
}

function algoSelection(m, emit) {
  const a = m.arr, n = a.length; let c = 0, s = 0;
  for (let i = 0; i < n - 1; i++) {
    let mn = i;
    emit(`Find the smallest value in positions ${i}..${n - 1}.`, { min: mn, srt: range(0, i - 1), cnt: { c, s } }, 'start');
    for (let j = i + 1; j < n; j++) {
      c++;
      emit(`Is ${a[j].v} smaller than the current minimum ${a[mn].v}?`, { cmp: [j], min: mn, srt: range(0, i - 1), cnt: { c, s } }, 'cmp');
      if (a[j].v < a[mn].v) { mn = j; emit(`Yes → new minimum is ${a[mn].v}`, { min: mn, srt: range(0, i - 1), cnt: { c, s } }, 'cmp'); }
    }
    if (mn !== i) {
      [a[i], a[mn]] = [a[mn], a[i]]; s++;
      emit(`Swap the minimum into position ${i}`, { swp: [i, mn], srt: range(0, i - 1), cnt: { c, s } }, 'swap');
    } else emit(`${a[i].v} is already the smallest → no swap`, { srt: range(0, i - 1), cnt: { c, s } }, 'swap');
  }
  emit('Sorted! ✅', { srt: range(0, n - 1), cnt: { c, s } }, null);
}

function algoQuick(m, emit) {
  const a = m.arr, n = a.length; let c = 0, s = 0; const done = new Set();
  const D = () => [...done];
  function qs(lo, hi) {
    if (lo > hi) return;
    if (lo === hi) { done.add(lo); emit(`[${lo}] has a single element → already in place.`, { srt: D(), cnt: { c, s } }, 'base'); return; }
    const p = a[hi].v; let i = lo;
    emit(`Pivot = ${p} (the last value of [${lo}..${hi}])`, { piv: hi, rng: [lo, hi], ptr: i, srt: D(), cnt: { c, s } }, 'piv');
    for (let j = lo; j < hi; j++) {
      c++;
      emit(`Is ${a[j].v} < pivot ${p} ?`, { cmp: [j], piv: hi, rng: [lo, hi], ptr: i, srt: D(), cnt: { c, s } }, 'cmp');
      if (a[j].v < p) {
        if (i !== j) { [a[i], a[j]] = [a[j], a[i]]; s++; emit('Yes → move it into the left (smaller) group', { swp: [i, j], piv: hi, rng: [lo, hi], ptr: i, srt: D(), cnt: { c, s } }, 'cmp'); }
        else emit('Yes → it is already in the left group', { piv: hi, rng: [lo, hi], ptr: i, srt: D(), cnt: { c, s } }, 'cmp');
        i++;
      }
    }
    if (i !== hi) { [a[i], a[hi]] = [a[hi], a[i]]; s++; }
    done.add(i);
    emit(`Put the pivot ${p} in its final position ${i}. Smaller values are left, bigger values are right.`, { swp: i !== hi ? [i, hi] : [], rng: [lo, hi], srt: D(), cnt: { c, s } }, 'place');
    qs(lo, i - 1); qs(i + 1, hi);
  }
  qs(0, n - 1);
  emit('Sorted! ✅', { srt: range(0, n - 1), cnt: { c, s } }, null);
}

function algoMerge(m, emit) {
  m.mode = 'pos';
  const a = m.arr, n = a.length; let c = 0, w = 0;
  m.arr = a.map((o, i) => ({ id: i, v: o.v }));
  const A = m.arr;
  function merge(l, mid, r) {
    const L = A.slice(l, mid + 1).map(o => o.v), R = A.slice(mid + 1, r + 1).map(o => o.v);
    let i = 0, j = 0, k = l;
    const base = { rng: [l, r], lf: [l, mid], rt: [mid + 1, r] };
    emit(`Merge the two sorted halves [${l}..${mid}] and [${mid + 1}..${r}].`, Object.assign({ aux: { L, R, i, j }, cnt: { c, s: w } }, base), 'merge');
    while (i < L.length && j < R.length) {
      c++;
      emit(`Compare ${L[i]} (left) with ${R[j]} (right) → the smaller one goes first`, Object.assign({ aux: { L, R, i, j }, cnt: { c, s: w } }, base), 'cmp');
      const takeL = L[i] <= R[j];
      A[k] = { id: k, v: takeL ? L[i++] : R[j++] }; w++;
      emit(`Write ${A[k].v} into position ${k}`, Object.assign({ wr: k, aux: { L, R, i, j }, cnt: { c, s: w } }, base), 'take');
      k++;
    }
    while (i < L.length) { A[k] = { id: k, v: L[i++] }; w++; emit(`Right half is empty → copy ${A[k].v} from the left half`, Object.assign({ wr: k, aux: { L, R, i, j }, cnt: { c, s: w } }, base), 'take'); k++; }
    while (j < R.length) { A[k] = { id: k, v: R[j++] }; w++; emit(`Left half is empty → copy ${A[k].v} from the right half`, Object.assign({ wr: k, aux: { L, R, i, j }, cnt: { c, s: w } }, base), 'take'); k++; }
  }
  function ms(l, r) {
    if (l >= r) return;
    const mid = (l + r) >> 1;
    emit(`Split [${l}..${r}] into [${l}..${mid}] and [${mid + 1}..${r}]`, { rng: [l, r], lf: [l, mid], rt: [mid + 1, r], cnt: { c, s: w } }, 'split');
    ms(l, mid); ms(mid + 1, r); merge(l, mid, r);
  }
  ms(0, n - 1);
  emit('Sorted! ✅', { srt: range(0, n - 1), cnt: { c, s: w } }, null);
}

function makeSort(id, name, icon, tag, use, code, algo, cxRows, badges) {
  S[id] = {
    name, icon, tag, use, cxHead: 'Case', posLabel: 'Index',
    hello: 'Press "Sort" and watch each comparison and swap. Use "New random" or type your own numbers to try different inputs.',
    badges: () => badges, cx: () => cxRows,
    init: () => ({ mode: 'id', orig: DEMO.slice(), arr: mkArr(DEMO) }),
    scene: sortScene,
    ops: [
      { id: 'sort', label: '▶ Sort', cls: 'go', code, run: (m, a, emit) => { algo(m, emit); } },
      {
        id: 'rand', label: '🎲 New random', cls: 'misc', instant: true,
        run(m, a, emit) {
          const v = []; while (v.length < 8) { const x = 10 + Math.floor(Math.random() * 88); if (!v.includes(x)) v.push(x); }
          m.orig = v; m.arr = mkArr(v); m.mode = 'id'; emit('A new random array is ready. Press Sort!', {}, null);
        }
      },
      {
        id: 'reset', label: '↺ Reset', cls: 'misc', instant: true,
        run(m, a, emit) { m.arr = mkArr(m.orig); m.mode = 'id'; emit('Array reset to the unsorted values.', {}, null); }
      },
      {
        id: 'mine', label: 'Use my numbers', cls: 'find', needs: ['list'], instant: true,
        run(m, a, emit) { m.orig = a.list.slice(); m.arr = mkArr(a.list); m.mode = 'id'; emit('Your numbers are loaded. Press Sort!', {}, null); }
      }
    ]
  };
}

makeSort('bubble', 'Bubble Sort', '🫧',
  'Repeatedly compares neighbouring values and swaps them if they are in the wrong order. Large values "bubble up" to the end.',
  'Used in: teaching, tiny or almost-sorted lists',
  ['void bubbleSort(int a[], int n) {', '@pass|    for (int i = 0; i < n - 1; i++) {', '        bool swapped = false;', '        for (int j = 0; j < n - 1 - i; j++) {', '@cmp|            if (a[j] > a[j + 1]) {', '@swap|                swap(a[j], a[j + 1]);   swapped = true;', '            }', '        }', '@early|        if (!swapped) break;          // already sorted', '    }', '}'],
  algoBubble,
  [['Best case', 'O(n)', 'already sorted: one pass, no swaps'], ['Average case', 'O(n²)', 'about n²/4 swaps'], ['Worst case', 'O(n²)', 'reverse order'], ['Space', 'O(1)', 'sorts in place'], ['Stable?', 'Yes', 'equal values keep their order']],
  [['Best', 'O(n)'], ['Average', 'O(n²)'], ['Worst', 'O(n²)'], ['Space', 'O(1)']]);

makeSort('insertion', 'Insertion Sort', '🃏',
  'Builds the sorted list one value at a time: pick the next value (the key) and slide it left until it fits — like sorting playing cards in your hand.',
  'Used in: small arrays, nearly sorted data, as part of faster sorts',
  ['void insertionSort(int a[], int n) {', '@key|    for (int i = 1; i < n; i++) {', '        int j = i;                    // a[i] is the key', '@cmp|        while (j > 0 && a[j - 1] > a[j]) {', '@swap|            swap(a[j - 1], a[j]);   j--;', '        }', '@done|        // a[0..i] is now sorted', '    }', '}'],
  algoInsertion,
  [['Best case', 'O(n)', 'already sorted: one comparison per item'], ['Average case', 'O(n²)', ''], ['Worst case', 'O(n²)', 'reverse order'], ['Space', 'O(1)', 'sorts in place'], ['Stable?', 'Yes', 'equal values keep their order']],
  [['Best', 'O(n)'], ['Average', 'O(n²)'], ['Worst', 'O(n²)'], ['Space', 'O(1)']]);

makeSort('selection', 'Selection Sort', '🎯',
  'Finds the smallest value in the unsorted part and swaps it to the front. Repeat until everything is sorted.',
  'Used in: teaching, when swaps are expensive (it makes few)',
  ['void selectionSort(int a[], int n) {', '@start|    for (int i = 0; i < n - 1; i++) {', '        int min = i;', '        for (int j = i + 1; j < n; j++)', '@cmp|            if (a[j] < a[min])  min = j;', '@swap|        swap(a[i], a[min]);', '    }', '}'],
  algoSelection,
  [['Best case', 'O(n²)', 'still scans everything'], ['Average case', 'O(n²)', ''], ['Worst case', 'O(n²)', ''], ['Space', 'O(1)', 'sorts in place'], ['Stable?', 'No', 'swaps can reorder equal values']],
  [['Best', 'O(n²)'], ['Average', 'O(n²)'], ['Worst', 'O(n²)'], ['Space', 'O(1)']]);

makeSort('quick', 'Quick Sort', '⚡',
  'Divide and conquer: choose a PIVOT, put smaller values on its left and bigger values on its right, then sort each side the same way.',
  'Used in: standard library sorts, databases, large data sets',
  ['void quickSort(int a[], int lo, int hi) {', '@base|    if (lo >= hi) return;', '@piv|    int pivot = a[hi];   int i = lo;', '    for (int j = lo; j < hi; j++)', '@cmp|        if (a[j] < pivot) {  swap(a[i], a[j]);  i++;  }', '@place|    swap(a[i], a[hi]);                // pivot is now in its final place', '@rec|    quickSort(a, lo, i - 1);   quickSort(a, i + 1, hi);', '}'],
  algoQuick,
  [['Best case', 'O(n log n)', 'pivot splits the list evenly'], ['Average case', 'O(n log n)', 'fastest in practice'], ['Worst case', 'O(n²)', 'pivot is always the smallest or largest'], ['Space', 'O(log n)', 'recursion stack'], ['Stable?', 'No', '']],
  [['Best', 'O(n log n)'], ['Average', 'O(n log n)'], ['Worst', 'O(n²)'], ['Space', 'O(log n)']]);

makeSort('merge', 'Merge Sort', '🧬',
  'Divide and conquer: split the list in halves until single items remain, then merge the halves back together in sorted order.',
  'Used in: sorting linked lists, external (disk) sorting, stable sorting',
  ['void mergeSort(int a[], int lo, int hi) {', '    if (lo >= hi) return;', '@split|    int mid = (lo + hi) / 2;', '    mergeSort(a, lo, mid);   mergeSort(a, mid + 1, hi);', '@merge|    merge(a, lo, mid, hi);            // combine two sorted halves', '}', '', 'void merge(int a[], int lo, int mid, int hi) {', '    int i = lo, j = mid + 1, k = 0;   int temp[100];', '@cmp|    while (i <= mid && j <= hi)', '@take|        temp[k++] = (a[i] <= a[j]) ? a[i++] : a[j++];', '    // copy what is left, then copy temp back into a[lo..hi]', '}'],
  algoMerge,
  [['Best case', 'O(n log n)', 'always splits and merges'], ['Average case', 'O(n log n)', ''], ['Worst case', 'O(n log n)', 'predictable and safe'], ['Space', 'O(n)', 'needs a helper array'], ['Stable?', 'Yes', 'equal values keep their order']],
  [['Best', 'O(n log n)'], ['Average', 'O(n log n)'], ['Worst', 'O(n log n)'], ['Space', 'O(n)']]);


/* =====================================================================
   AI SEARCH  (pseudocode in Python)
   * DFS and Iterative Deepening  -> a TREE   (student can grow / shrink / replace it)
   * Uniform Cost and Bidirectional -> a real GRAPH (cycles, many paths; student can edit it)
   * Minimax and Alpha-Beta -> a GAME TREE (student can add levels, change branching, own values)
   ===================================================================== */
const NODE_CAP = 22, GRAPH_CAP = 14;
const rnd = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
const chips = (arr, fmt) => arr.length ? arr.map(v => `<i>${fmt ? fmt(v) : v}</i>`).join('') : '<em style="color:#94a3b8;font-weight:600">empty</em>';
const barItem = (i, W, baseY, b) => B('bar' + i, 20, baseY + i * 40, W - 40, 34, '<span>' + b.l + ':</span>' + chips(b.v, b.f), 'outbar');

/* ============================ SEARCH TREE ============================ */
const DEFAULT_CH = { 1: [2, 3, 4], 2: [5, 6], 3: [7], 4: [8, 9], 5: [10], 6: [11, 12], 7: [], 8: [13], 9: [], 10: [], 11: [], 12: [], 13: [] };

function normalizeTree(ch) {                     // renumber nodes 1..N in breadth-first order
  const map = { 1: 1 }, out = { 1: [] }, q = [1]; let next = 2;
  while (q.length) {
    const o = q.shift();
    (ch[o] || []).forEach(c => { map[c] = next++; out[map[o]].push(map[c]); out[map[c]] = []; q.push(c); });
  }
  return out;
}

function tInfo(ch) {
  const par = {}, depth = {}, pos = {}; let leaf = 0, maxD = 0;
  (function go(n, d) {
    depth[n] = d; maxD = Math.max(maxD, d);
    const kids = ch[n] || [];
    if (!kids.length) { pos[n] = { x: 80 + leaf * 84, y: 48 + d * 84 }; leaf++; return; }
    kids.forEach(c => { par[c] = n; go(c, d + 1); });
    const xs = kids.map(c => pos[c].x);
    pos[n] = { x: (Math.min(...xs) + Math.max(...xs)) / 2, y: 48 + d * 84 };
  })(1, 0);
  return { par, depth, pos, maxD, leaves: leaf, N: Object.keys(ch).length };
}
const pathVia = (par, n) => { const p = []; for (let x = n; x != null; x = par[x]) p.unshift(x); return p; };

function searchTreeScene(m, h) {
  const info = tInfo(m.ch), P = info.pos, it = [];
  const W = Math.max(720, 100 + info.leaves * 84), baseY = 48 + info.maxD * 84 + 52;
  const dim = new Set(h.dim || []), vis = new Set(h.vis || []), fr = new Set(h.fr || []);
  const onPath = new Set();
  (h.path || []).forEach((n, i, arr) => { if (i > 0) onPath.add(n + '|' + arr[i - 1]).add(arr[i - 1] + '|' + n); });
  Object.keys(m.ch).forEach(k => (m.ch[k] || []).forEach(c => {
    const n = +k;
    it.push(L('e' + c, P[n].x, P[n].y, P[c].x, P[c].y, onPath.has(n + '|' + c) ? 'g' : (dim.has(c) ? 'e dash' : 'e'), false));
  }));
  Object.keys(P).forEach(k => {
    const id = +k, p = P[id];
    let cl = 'circ';
    if (vis.has(id)) cl += ' vis';
    if (fr.has(id)) cl += ' fr';
    if (dim.has(id)) cl += ' dim';
    if (h.cur === id) cl += ' cur';
    if (h.found === id) cl += ' found';
    it.push(B('n' + id, p.x - 22, p.y - 22, 44, 44, id, cl));
  });
  if (h.goal && P[h.goal]) it.push(pill('goal', P[h.goal].x, P[h.goal].y - 46, 'head', 'GOAL', 46));
  it.push(pill('start', P[1].x, P[1].y - 46, 'top', 'START', 52));
  if (h.limit != null) {
    it.push(B('lim', 20, 48 + h.limit * 84 + 40, W - 40, 0, '', 'limline'));
    it.push(T('limt', W - 90, 48 + h.limit * 84 + 44, 'depth limit = ' + h.limit, 'hint', 150));
  }
  (h.bars || []).forEach((b, i) => it.push(barItem(i, W, baseY, b)));
  return { items: it, W, H: baseY + (h.bars || []).length * 40 + 18 };
}

function treeGrow(m) {
  const info = tInfo(m.ch);
  const ids = Object.keys(m.ch).map(Number), edge = ids.filter(n => info.depth[n] === info.maxD);
  let next = Math.max(...ids) + 1, added = 0;
  for (const n of edge) {
    const k = 1 + ((n + info.maxD) % 2) + (n % 3 === 0 ? 1 : 0);
    for (let j = 0; j < k && Object.keys(m.ch).length < NODE_CAP; j++) { m.ch[n].push(next); m.ch[next] = []; next++; added++; }
  }
  m.ch = normalizeTree(m.ch);
  return added;
}
function treeShrink(m) {
  const info = tInfo(m.ch);
  if (info.maxD <= 1) return false;
  Object.keys(m.ch).map(Number).filter(n => info.depth[n] === info.maxD).forEach(n => {
    m.ch[info.par[n]] = m.ch[info.par[n]].filter(c => c !== n); delete m.ch[n];
  });
  m.ch = normalizeTree(m.ch);
  return true;
}
function treeRandom() {
  const ch = { 1: [] }, depth = { 1: 0 }, q = [1]; let next = 2;
  while (q.length) {
    const n = q.shift();
    if (depth[n] >= 3) continue;
    const k = n === 1 ? rnd(2, 3) : rnd(0, 3);
    for (let j = 0; j < k && next <= 16; j++) { ch[n].push(next); ch[next] = []; depth[next] = depth[n] + 1; q.push(next); next++; }
  }
  return normalizeTree(ch);
}
function parseTree(text) {
  const ch = {}, seen = new Set();
  for (const part of text.split(/[;\n]+/).map(s => s.trim()).filter(Boolean)) {
    const mm = /^(\d+)\s*>\s*([\d\s,]*)$/.exec(part);
    if (!mm) return { error: `I could not read "${part}". Use the form  parent>child,child ;  for example  1>2,3 ; 2>4,5` };
    const p = +mm[1], kids = mm[2].split(',').map(s => s.trim()).filter(Boolean).map(Number);
    ch[p] = (ch[p] || []).concat(kids); kids.forEach(k => { if (seen.has(k) || k === 1) return; seen.add(k); });
    kids.forEach(k => { if (ch[k] === undefined) ch[k] = []; });
  }
  if (ch[1] === undefined) return { error: 'The tree needs a root node 1 (start with something like  1>2,3 ).' };
  const owners = {};
  for (const p of Object.keys(ch)) for (const c of ch[p]) { if (owners[c] || c === 1) return { error: `Node ${c} has more than one parent (or points back to the root). A tree node has exactly one parent.` }; owners[c] = p; }
  const norm = normalizeTree(ch);
  if (Object.keys(norm).length > NODE_CAP) return { error: `Please use at most ${NODE_CAP} nodes.` };
  if (Object.keys(norm).length < 3) return { error: 'Please use at least 3 nodes.' };
  return { ch: norm };
}

function treeOps(runOp) {
  return [
    runOp,
    { id: 'big', label: '＋ Bigger tree', cls: 'add', instant: true,
      run(m, a, emit) { const n = treeGrow(m); emit(n ? `Added a new level (${n} new node(s)). The tree now has ${Object.keys(m.ch).length} nodes.` : `The tree is already at its maximum size (${NODE_CAP} nodes).`, n ? {} : { err: true }, null); } },
    { id: 'small', label: '－ Smaller tree', cls: 'rem', instant: true,
      run(m, a, emit) { const ok = treeShrink(m); emit(ok ? `Removed the deepest level. ${Object.keys(m.ch).length} nodes left.` : 'The tree needs at least 2 levels.', ok ? {} : { err: true }, null); } },
    { id: 'rand', label: '🎲 Random tree', cls: 'misc', instant: true,
      run(m, a, emit) { m.ch = treeRandom(); emit(`A new random tree with ${Object.keys(m.ch).length} nodes.`, {}, null); } },
    { id: 'mine', label: '✎ Use my tree', cls: 'find', needs: ['text'], instant: true,
      run(m, a, emit) { const r = parseTree(a.text); if (r.error) return emit(r.error, { err: true }, null); m.ch = r.ch; emit(`Your tree is loaded (${Object.keys(m.ch).length} nodes, renumbered 1..N level by level).`, {}, null); } }
  ];
}
const treeGoal = (m, a, emit, tag) => {
  if (m.ch[a.v] === undefined) { emit(`Choose a goal node between 1 and ${Object.keys(m.ch).length}.`, { err: true }, tag); return false; }
  return true;
};

function aiDef(id, o) {
  S[id] = Object.assign({
    cxHead: 'Property', posLabel: 'Start node', valLabel: 'Goal node',
    hello: 'Type a goal node and press Run. Use the other buttons to make the picture bigger, smaller, random, or type your own.'
  }, o);
}
const treeText = { textLabel: 'Your tree (parent>children ;)', textHint: 'e.g.  1>2,3,4 ; 2>5,6 ; 3>7 ; 4>8' };

/* ------------------------------ DFS ------------------------------ */
aiDef('dfs', Object.assign({
  name: 'Depth First Search', icon: '⬇', scene: searchTreeScene, init: () => ({ ch: clone(DEFAULT_CH) }),
  tag: 'Go as DEEP as possible along one branch first; when you hit a dead end, backtrack and try the next branch. It uses a stack (LIFO).',
  use: 'Used in: puzzles & mazes, finding paths, cycle detection, topological sort',
  badges: () => [['Time', 'O(b^m)'], ['Space', 'O(b·m)'], ['Complete', 'No*'], ['Optimal', 'No']],
  cx: () => [
    ['Time', 'O(b^m)', 'b = branching factor, m = maximum depth'],
    ['Space', 'O(b·m)', 'only the current path + siblings are stored'],
    ['Complete?', 'No*', '*fails on infinite or cyclic graphs'],
    ['Optimal?', 'No', 'may find a longer path first']],
  ops: treeOps({
    id: 'run', label: '▶ Run DFS', cls: 'go', needs: ['v'],
    code: ['def dfs(start, goal):', '@init|    stack = [start]', '@loop|    while stack:', '@pop|        node = stack.pop()                    # newest first (LIFO)', '@goal|        if node == goal:  return path_to(node)', '@push|        for child in reversed(children[node]):', '            stack.append(child)                # go deeper first', '    return None'],
    run(m, a, emit) {
      if (!treeGoal(m, a, emit, 'init')) return;
      const info = tInfo(m.ch), stack = [1], vis = [];
      const bars = () => [{ l: 'Stack (top on the right)', v: stack.slice() }, { l: 'Visited order', v: vis.slice() }];
      emit(`DFS starts at node 1: put it on the stack. Goal = ${a.v}.`, { goal: a.v, fr: [1], bars: bars() }, 'init');
      while (stack.length) {
        const n = stack.pop(); vis.push(n);
        emit(`Pop ${n} from the stack (the newest node is explored first).`, { goal: a.v, cur: n, vis: vis.slice(0, -1), fr: stack.slice(), bars: bars() }, 'pop');
        if (n === a.v) { const p = pathVia(info.par, n); return emit(`Goal ${a.v} found! Path: ${p.join(' → ')}`, { goal: a.v, found: n, vis: vis.slice(0, -1), path: p, bars: bars() }, 'goal'); }
        const kids = m.ch[n];
        if (kids.length) {
          kids.slice().reverse().forEach(c => stack.push(c));
          emit(`Push the children ${kids.join(', ')}. The leftmost is on top, so we go deeper into it first.`, { goal: a.v, cur: n, vis: vis.slice(0, -1), fr: stack.slice(), bars: bars() }, 'push');
        } else emit(`${n} is a leaf (dead end) → backtrack to the next node on the stack.`, { goal: a.v, cur: n, vis: vis.slice(0, -1), fr: stack.slice(), bars: bars() }, 'push');
      }
      emit(`The stack is empty: node ${a.v} was not reached.`, { err: true, goal: a.v, vis: vis.slice(), bars: bars() }, 'loop');
    }
  })
}, treeText));

/* ------------------- Iterative Deepening Search ------------------- */
aiDef('ids', Object.assign({
  name: 'Iterative Deepening Search', icon: '🔁', scene: searchTreeScene, init: () => ({ ch: clone(DEFAULT_CH) }),
  tag: 'Run depth-limited DFS with limit 0, then 1, then 2 … until the goal is found. It has the small memory of DFS and finds the shallowest goal like BFS.',
  use: 'Used in: game playing (chess engines), search with unknown depth',
  badges: () => [['Time', 'O(b^d)'], ['Space', 'O(b·d)'], ['Complete', 'Yes'], ['Optimal', 'Yes*']],
  cx: () => [
    ['Time', 'O(b^d)', 'd = depth of the shallowest goal; repeated work is small'],
    ['Space', 'O(b·d)', 'same small memory as DFS'],
    ['Complete?', 'Yes', 'if the branching factor is finite'],
    ['Optimal?', 'Yes*', '*when every step costs the same']],
  ops: treeOps({
    id: 'run', label: '▶ Run IDS', cls: 'go', needs: ['v'],
    code: ['def ids(start, goal, max_depth):', '@outer|    for limit in range(max_depth + 1):', '@dls|        result = depth_limited(start, goal, limit)', '            if result:  return result', '', 'def depth_limited(node, goal, limit):', '@goal|    if node == goal:  return path_to(node)', '@cut|    if limit == 0:  return None            # cut-off: do not go deeper', '@push|    for child in children[node]:', '        result = depth_limited(child, goal, limit - 1)', '        if result:  return result'],
    run(m, a, emit) {
      if (!treeGoal(m, a, emit, 'outer')) return;
      const info = tInfo(m.ch);
      for (let limit = 0; limit <= info.maxD; limit++) {
        const dimmed = Object.keys(info.depth).filter(k => info.depth[k] > limit).map(Number);
        const stack = [[1, 0]], vis = [];
        const bars = () => [{ l: 'Depth limit', v: [limit] }, { l: 'Stack', v: stack.map(x => x[0]) }, { l: 'Visited in this round', v: vis.slice() }];
        emit(`Round ${limit + 1}: depth limit = ${limit}. Start again from the root; nodes deeper than ${limit} are off limits.`, { goal: a.v, limit, dim: dimmed, bars: bars() }, 'outer');
        while (stack.length) {
          const [n, d] = stack.pop(); vis.push(n);
          if (n === a.v) { const p = pathVia(info.par, n); return emit(`Goal ${a.v} found at depth ${d} with limit ${limit}. Path: ${p.join(' → ')}`, { goal: a.v, limit, dim: dimmed, found: n, path: p, vis: vis.slice(0, -1), bars: bars() }, 'goal'); }
          if (d === limit) {
            emit(`Visit ${n}: depth ${d} = limit → cut-off, do not expand.`, { goal: a.v, limit, dim: dimmed, cur: n, vis: vis.slice(0, -1), bars: bars() }, 'cut');
          } else {
            m.ch[n].slice().reverse().forEach(c => stack.push([c, d + 1]));
            emit(`Visit ${n} (depth ${d}): push its children.`, { goal: a.v, limit, dim: dimmed, cur: n, vis: vis.slice(0, -1), bars: bars() }, 'push');
          }
        }
        emit(`Limit ${limit} finished without finding ${a.v}. Increase the limit.`, { goal: a.v, limit, dim: dimmed, vis: vis.slice(), bars: bars() }, 'outer');
      }
      emit(`Node ${a.v} was not found.`, { err: true, goal: a.v }, 'outer');
    }
  })
}, treeText));

/* ============================== GRAPH ============================== */
const DEFAULT_GRAPH = { n: 8, e: [[1, 2, 4], [1, 3, 1], [1, 4, 3], [2, 5, 2], [3, 5, 6], [3, 4, 2], [4, 6, 5], [5, 7, 3], [6, 7, 1], [5, 8, 7], [7, 8, 2]] };

function adjOf(g) {
  const adj = {}; for (let i = 1; i <= g.n; i++) adj[i] = [];
  g.e.forEach(([a, b, w]) => { adj[a].push([b, w]); adj[b].push([a, w]); });
  return adj;
}
function gLayout(g) {
  const adj = adjOf(g), layer = { 1: 0 }, q = [1];
  while (q.length) { const x = q.shift(); adj[x].forEach(([y]) => { if (layer[y] === undefined) { layer[y] = layer[x] + 1; q.push(y); } }); }
  let maxL = Math.max(...Object.values(layer));
  for (let i = 1; i <= g.n; i++) if (layer[i] === undefined) layer[i] = maxL + 1;
  maxL = Math.max(...Object.values(layer));
  const groups = {}; for (let i = 1; i <= g.n; i++) (groups[layer[i]] = groups[layer[i]] || []).push(i);
  const pos = {}, rows = Math.max(...Object.values(groups).map(a => a.length));
  const hgt = Math.max(240, rows * 74);
  Object.keys(groups).forEach(l => groups[l].forEach((id, k) => { pos[id] = { x: 80 + l * 150, y: 50 + (k + 0.5) * hgt / groups[l].length }; }));
  return { pos, W: Math.max(720, 160 + maxL * 150), baseY: 50 + hgt + 36, adj };
}

function graphScene(m, h) {
  const g = m, lay = gLayout(g), P = lay.pos, it = [];
  const vis = new Set(h.vis || []), fwd = new Set(h.fwd || []), bwd = new Set(h.bwd || []), fr = new Set(h.fr || []);
  const onPath = new Set();
  (h.path || []).forEach((n, i, arr) => { if (i > 0) onPath.add(n + '|' + arr[i - 1]).add(arr[i - 1] + '|' + n); });
  g.e.forEach(([a, b, w], i) => {
    const good = onPath.has(a + '|' + b);
    it.push(L('ge' + a + '_' + b, P[a].x, P[a].y, P[b].x, P[b].y, good ? 'g' : 'e', false));
    if (m.weighted) it.push(T('gc' + a + '_' + b, (P[a].x + P[b].x) / 2, (P[a].y + P[b].y) / 2 - 10, w, 'cost', 24));
  });
  for (let id = 1; id <= g.n; id++) {
    const p = P[id]; let cl = 'circ';
    if (vis.has(id)) cl += ' vis';
    if (fwd.has(id)) cl += ' fwd';
    if (bwd.has(id)) cl += ' bwd';
    if (fr.has(id)) cl += ' fr';
    if (h.cur === id) cl += ' cur';
    if (h.found === id) cl += ' found';
    it.push(B('n' + id, p.x - 22, p.y - 22, 44, 44, id, cl));
    if (h.g && h.g[id] != null) it.push(T('g' + id, p.x, p.y + 24, 'g=' + h.g[id], 'sm', 56));
  }
  if (h.goal && P[h.goal]) it.push(pill('goal', P[h.goal].x, P[h.goal].y - 46, 'head', 'GOAL', 46));
  const st = h.start || 1;
  if (P[st]) it.push(pill('start', P[st].x, P[st].y - 46, 'top', 'START', 52));
  if (h.meet && P[h.meet]) it.push(pill('meet', P[h.meet].x, P[h.meet].y + 26, 'ptr', '★ MIDPOINT', 82));
  const bars = h.bars || [];
  bars.forEach((b, i) => it.push(barItem(i, lay.W, lay.baseY, b)));
  return { items: it, W: lay.W, H: lay.baseY + bars.length * 40 + 18 };
}

function randomGraph() {
  const n = 8, e = [], has = new Set(), key = (a, b) => Math.min(a, b) + '-' + Math.max(a, b);
  for (let i = 2; i <= n; i++) { const j = rnd(1, i - 1); e.push([j, i, rnd(1, 9)]); has.add(key(j, i)); }
  for (let t = 0; t < 5; t++) { const a = rnd(1, n), b = rnd(1, n); if (a !== b && !has.has(key(a, b))) { has.add(key(a, b)); e.push([Math.min(a, b), Math.max(a, b), rnd(1, 9)]); } }
  return { n, e };
}
function parseGraph(text) {
  const e = [], seen = new Set(); let n = 0;
  for (const part of text.split(/[,;\n]+/).map(s => s.trim()).filter(Boolean)) {
    const mm = /^(\d+)\s*-\s*(\d+)(?:\s*:\s*(\d+))?$/.exec(part);
    if (!mm) return { error: `I could not read "${part}". Use the form  a-b:cost ,  for example  1-2:4, 1-3:1, 2-4:2` };
    const a = +mm[1], b = +mm[2], w = mm[3] ? +mm[3] : 1;
    if (a === b) return { error: `Edge "${part}" connects a node to itself.` };
    if (a < 1 || b < 1 || a > GRAPH_CAP || b > GRAPH_CAP) return { error: `Use node numbers from 1 to ${GRAPH_CAP}.` };
    if (w < 1 || w > 99) return { error: 'Edge costs must be between 1 and 99.' };
    const k = Math.min(a, b) + '-' + Math.max(a, b);
    if (seen.has(k)) return { error: `The edge ${k} is written twice.` };
    seen.add(k); e.push([Math.min(a, b), Math.max(a, b), w]); n = Math.max(n, a, b);
  }
  if (e.length < 2) return { error: 'Please give at least 2 edges.' };
  const used = new Set(); e.forEach(([a, b]) => { used.add(a); used.add(b); });
  for (let i = 1; i <= n; i++) if (!used.has(i)) return { error: `Node ${i} has no edge. Use node numbers 1..${n} without gaps.` };
  if (!used.has(1)) return { error: 'Node 1 must be used (it is the default start node).' };
  return { n, e };
}
function graphOps(runOp) {
  return [
    runOp,
    { id: 'big', label: '＋ Add node', cls: 'add', instant: true,
      run(m, a, emit) {
        if (m.n >= GRAPH_CAP) return emit(`The graph is at its maximum size (${GRAPH_CAP} nodes).`, { err: true }, null);
        m.n++; const k = rnd(1, 2), used = new Set();
        for (let j = 0; j < k; j++) { let t = rnd(1, m.n - 1); if (used.has(t)) continue; used.add(t); m.e.push([t, m.n, rnd(1, 9)]); }
        emit(`Node ${m.n} was added and connected to node(s) ${[...used].join(', ')}.`, {}, null);
      } },
    { id: 'small', label: '－ Remove node', cls: 'rem', instant: true,
      run(m, a, emit) {
        if (m.n <= 4) return emit('The graph needs at least 4 nodes.', { err: true }, null);
        const gone = m.n; m.e = m.e.filter(([x, y]) => x !== gone && y !== gone); m.n--;
        emit(`Node ${gone} and its edges were removed.`, {}, null);
      } },
    { id: 'rand', label: '🎲 Random graph', cls: 'misc', instant: true,
      run(m, a, emit) { const g = randomGraph(); m.n = g.n; m.e = g.e; emit('A new random connected graph with 8 nodes.', {}, null); } },
    { id: 'rst', label: '↺ Example graph', cls: 'misc', instant: true,
      run(m, a, emit) { m.n = DEFAULT_GRAPH.n; m.e = clone(DEFAULT_GRAPH.e); emit('The example graph is back.', {}, null); } },
    { id: 'mine', label: '✎ Use my graph', cls: 'find', needs: ['text'], instant: true,
      run(m, a, emit) { const r = parseGraph(a.text); if (r.error) return emit(r.error, { err: true }, null); m.n = r.n; m.e = r.e; emit(`Your graph is loaded: ${m.n} nodes, ${m.e.length} edges.`, {}, null); } }
  ];
}
const graphGoal = (m, a, emit, tag) => {
  const st = a.i == null ? 1 : a.i;
  if (a.v < 1 || a.v > m.n) { emit(`Choose a goal node between 1 and ${m.n}.`, { err: true }, tag); return false; }
  if (st < 1 || st > m.n) { emit(`Choose a start node between 1 and ${m.n}.`, { err: true }, tag); return false; }
  return true;
};
const graphText = { textLabel: 'Your graph (a-b:cost)', textHint: 'e.g.  1-2:4, 1-3:1, 2-4:2, 3-4:5' };

/* --------------------- Uniform Cost Search (graph) --------------------- */
aiDef('ucs', Object.assign({
  name: 'Uniform Cost Search', icon: '💰', scene: graphScene,
  init: () => ({ n: DEFAULT_GRAPH.n, e: clone(DEFAULT_GRAPH.e), weighted: true }),
  tag: 'Searches a weighted GRAPH. Always expand the node with the LOWEST total path cost g so far (a priority queue). It finds the cheapest path — not the one with the fewest steps.',
  use: 'Used in: route planning with distances / prices, Dijkstra\'s algorithm',
  badges: () => [['Time', 'O(b^(1+C*/ε))'], ['Space', 'O(b^(1+C*/ε))'], ['Complete', 'Yes'], ['Optimal', 'Yes']],
  cx: () => [
    ['Time', 'O(b^(1+C*/ε))', 'C* = cost of the best path, ε = smallest step cost'],
    ['Space', 'O(b^(1+C*/ε))', 'the priority queue can grow large'],
    ['Complete?', 'Yes', 'if every step cost is greater than 0'],
    ['Optimal?', 'Yes', 'goal is tested when POPPED, not when pushed']],
  ops: graphOps({
    id: 'run', label: '▶ Run UCS', cls: 'go', needs: ['v', 'i'], opt: ['i'],
    code: ['def ucs(start, goal):', '@init|    frontier = [(0, start)]                 # priority queue ordered by cost g', '    best = {start: 0}', '@loop|    while frontier:', '@pop|        g, node = heappop(frontier)           # CHEAPEST first', '            if g > best[node]:  continue         # old, more expensive entry', '@goal|        if node == goal:  return g, path_to(node)', '@push|        for nb, step in graph[node]:', '            if g + step < best.get(nb, inf):     # found a cheaper way', '                best[nb] = g + step', '                heappush(frontier, (g + step, nb))', '    return None'],
    run(m, a, emit) {
      if (!graphGoal(m, a, emit, 'init')) return;
      const start = a.i == null ? 1 : a.i, adj = adjOf(m), par = {};
      let fr = [[0, start]]; const gm = { [start]: 0 }, closed = new Set(), order = [];
      const bars = () => [{ l: 'Priority queue (cheapest first)', v: fr.slice(), f: x => `${x[1]} (g=${x[0]})` }, { l: 'Expanded order', v: order.slice() }];
      const base = () => ({ start, goal: a.v, g: Object.assign({}, gm), fr: fr.map(x => x[1]), vis: [...closed], bars: bars() });
      emit(`Start at node ${start} with cost g = 0. Goal = ${a.v}.`, base(), 'init');
      while (fr.length) {
        fr.sort((x, y) => x[0] - y[0] || x[1] - y[1]);
        const [g, n] = fr.shift();
        if (closed.has(n)) continue;
        closed.add(n); order.push(n);
        emit(`Pop the cheapest node: ${n} with g = ${g}.`, Object.assign(base(), { cur: n, vis: [...closed].filter(x => x !== n) }), 'pop');
        if (n === a.v) { const p = pathVia(par, n); return emit(`Goal ${a.v} reached with the lowest total cost ${g}. Path: ${p.join(' → ')}`, Object.assign(base(), { found: n, path: p }), 'goal'); }
        const upd = [];
        adj[n].forEach(([nb, w]) => {
          if (closed.has(nb)) return;
          if (gm[nb] == null || g + w < gm[nb]) { gm[nb] = g + w; par[nb] = n; fr.push([g + w, nb]); upd.push(`${nb} (g=${g + w})`); }
        });
        emit(upd.length ? `Look at the neighbours of ${n}: a cheaper way was found for ${upd.join(', ')}.` : `Nothing cheaper through ${n}.`, Object.assign(base(), { cur: n, vis: [...closed].filter(x => x !== n) }), 'push');
      }
      emit(`Node ${a.v} cannot be reached from node ${start}.`, { err: true, goal: a.v, start }, 'loop');
    }
  })
}, graphText, { posLabel: 'Start node (optional)' }));

/* ---------------------- Bidirectional search (graph) ---------------------- */
aiDef('bidir', Object.assign({
  name: 'Bidirectional Search', icon: '↔', scene: graphScene,
  init: () => ({ n: DEFAULT_GRAPH.n, e: clone(DEFAULT_GRAPH.e), weighted: false }),
  tag: 'Search a GRAPH from the START and from the GOAL at the same time (breadth-first on both sides). When the two searches meet, that is the MIDPOINT, and the path is complete.',
  use: 'Used in: route finding (maps), social-network "degrees of separation"',
  badges: () => [['Time', 'O(b^(d/2))'], ['Space', 'O(b^(d/2))'], ['Complete', 'Yes'], ['Optimal', 'Yes*']],
  cx: () => [
    ['Time', 'O(b^(d/2))', 'two small searches instead of one big one (b^d)'],
    ['Space', 'O(b^(d/2))', 'both frontiers must be stored'],
    ['Complete?', 'Yes', 'when both sides use BFS'],
    ['Optimal?', 'Yes*', '*when every step costs the same (counts steps, not costs)']],
  ops: graphOps({
    id: 'run', label: '▶ Run bidirectional', cls: 'go', needs: ['v', 'i'], opt: ['i'],
    code: ['def bidirectional(start, goal):', '@init|    fwd, bwd = {start: None}, {goal: None}      # visited + parent', '    qf, qb = deque([start]), deque([goal])', '@loop|    while qf and qb:', '@fexp|        node = qf.popleft()                      # expand from START', '@fchk|        for nb in graph[node]:', '            if nb in bwd:  return join(nb)       # the searches MEET', '            if nb not in fwd:  fwd[nb] = node;  qf.append(nb)', '@bexp|        node = qb.popleft()                      # expand from GOAL', '@bchk|        for nb in graph[node]:', '            if nb in fwd:  return join(nb)       # the searches MEET', '            if nb not in bwd:  bwd[nb] = node;  qb.append(nb)'],
    run(m, a, emit) {
      if (!graphGoal(m, a, emit, 'init')) return;
      const start = a.i == null ? 1 : a.i, adj = adjOf(m);
      if (a.v === start) return emit('Start and goal are the same node — nothing to search.', { start, goal: a.v, found: start }, 'init');
      const fp = { [start]: null }, bp = { [a.v]: null }, qf = [start], qb = [a.v];
      /* [CHANGED] the bars show only the nodes on the ROUTE: START -> current node (forward)
         and GOAL -> current node (backward). At the end they hold exactly the final path halves. */
      let fwdPath = [start], bwdPath = [a.v];
      const backChain = x => { const p = []; for (let n = x; n != null; n = bp[n]) p.push(n); return p.reverse(); };
      let fullPath = null;
      const bars = () => [{ l: 'Forward search path (START → midpoint)', v: fwdPath.slice() }, { l: 'Backward search path (GOAL → midpoint)', v: bwdPath.slice() }]
        .concat(fullPath ? [{ l: 'Full path (START → GOAL)', v: fullPath.slice() }] : []);
      const base = () => ({ start, goal: a.v, fwd: Object.keys(fp).map(Number), bwd: Object.keys(bp).map(Number), bars: bars() });
      const join = x => { const p1 = pathVia(fp, x); const p2 = []; for (let n = bp[x]; n != null; n = bp[n]) p2.push(n); return p1.concat(p2); };
      emit(`Two searches start together: one from node ${start} (blue), one from the goal ${a.v} (pink).`, base(), 'init');
      while (qf.length && qb.length) {
        for (const side of ['f', 'b']) {
          const q = side === 'f' ? qf : qb, mine = side === 'f' ? fp : bp, other = side === 'f' ? bp : fp;
          if (!q.length) break;
          const n = q.shift();
          if (side === 'f') fwdPath = pathVia(fp, n); else bwdPath = backChain(n);
          emit(`${side === 'f' ? 'START' : 'GOAL'} side: expand node ${n}.`, Object.assign(base(), { cur: n }), side === 'f' ? 'fexp' : 'bexp');
          for (const [x] of adj[n]) {
            if (other[x] !== undefined) {
              mine[x] = n;
              const path = join(x);
              fwdPath = pathVia(fp, x); bwdPath = backChain(x); fullPath = path;
              return emit(`The two searches MEET at node ${x} — the midpoint! Path: ${path.join(' → ')} (${path.length - 1} steps)`, Object.assign(base(), { found: x, meet: x, path }), side === 'f' ? 'fchk' : 'bchk');
            }
            if (mine[x] === undefined) { mine[x] = n; q.push(x); }
          }
          emit(`Neighbours of ${n} are added to the ${side === 'f' ? 'forward' : 'backward'} queue.`, Object.assign(base(), { cur: n }), side === 'f' ? 'fchk' : 'bchk');
        }
      }
      emit('The two searches never met: the goal cannot be reached.', { err: true, goal: a.v, start }, 'loop');
    }
  })
}, graphText, { posLabel: 'Start node (optional)' }));

/* ====================== Adversarial search: game tree ====================== */
const GAME_EX = [3, 5, 6, 9, 1, 2, 0, -1];
const gInf = v => (v === Infinity ? '+∞' : v === -Infinity ? '−∞' : v);
const gName = i => (i <= 26 ? String.fromCharCode(64 + i) : 'N' + i);
const MAX_LEAVES = 27;

function gShape(m) {
  const b = m.b, d = m.d, kids = {}, depth = { 1: 0 };
  const total = b === 1 ? d + 1 : (Math.pow(b, d + 1) - 1) / (b - 1);
  for (let i = 1; i <= total; i++) {
    const first = b * (i - 1) + 2;
    if (first <= total) { kids[i] = []; for (let k = 0; k < b; k++) { kids[i].push(first + k); depth[first + k] = depth[i] + 1; } }
  }
  const firstLeaf = total - Math.pow(b, d) + 1, leaves = Math.pow(b, d);
  const sp = leaves <= 8 ? 92 : leaves <= 16 ? 62 : 46, pos = {};
  const gapY = d <= 3 ? 98 : 86;
  for (let i = firstLeaf; i <= total; i++) pos[i] = { x: 60 + (i - firstLeaf) * sp, y: 46 + d * gapY };
  for (let i = firstLeaf - 1; i >= 1; i--) { const xs = kids[i].map(c => pos[c].x); pos[i] = { x: (Math.min(...xs) + Math.max(...xs)) / 2, y: 46 + depth[i] * gapY }; }
  return { total, firstLeaf, leaves, kids, depth, pos, W: Math.max(780, 120 + leaves * sp), baseY: 46 + d * gapY + 52 };
}
function randLeaves(n) { return Array.from({ length: n }, () => rnd(-9, 9)); }

function gameScene(m, h) {
  const sh = gShape(m), it = [], vals = h.vals || {}, pruned = new Set(h.pruned || []);
  for (let i = 2; i <= sh.total; i++) {
    const par = Math.floor((i - 2) / m.b) + 1, a = sh.pos[par], b = sh.pos[i];
    const best = h.best && h.best.includes(i);
    it.push(L('e' + i, a.x, a.y, b.x, b.y, best ? 'g' : (pruned.has(i) ? 'e dash' : 'e'), false));
    if (pruned.has(i) && !pruned.has(par)) it.push(T('pr' + i, a.x + (b.x - a.x) * 0.68 + 16, a.y + (b.y - a.y) * 0.68 - 10, '<span class="pl temp">✂ pruned</span>', '', 60));
  }
  for (let i = 1; i <= sh.total; i++) {
    const p = sh.pos[i], leaf = i >= sh.firstLeaf, isMax = sh.depth[i] % 2 === 0, cur = h.cur === i;
    const html = vals[i] != null ? gInf(vals[i]) : '?';
    if (leaf) {
      it.push(B('n' + i, p.x - 24, p.y - 17, 48, 34, m.leaves[i - sh.firstLeaf], 'leaf' + (cur ? ' cur' : '') + (pruned.has(i) ? ' dim' : '') + (vals[i] != null && !cur ? ' srt' : '')));
    } else {
      const cls = (isMax ? 'tri-up' : 'tri-down') + (cur ? ' cur' : (isMax ? ' mx' : ' mn')) + (pruned.has(i) ? ' dim' : '');
      it.push(B('n' + i, p.x - 30, p.y - 27, 60, 54, html, cls));
      it.push(T('nm' + i, p.x + 38, p.y - 8, gName(i), 'sm', 24));
      if (h.ab && h.ab[i] && !pruned.has(i)) it.push(T('ab' + i, p.x, p.y + 30, `α=${gInf(h.ab[i][0])}  β=${gInf(h.ab[i][1])}`, 'abl', 112));
    }
  }
  it.push(T('lg1', sh.W - 110, 14, '▲ MAX player', 'hint', 150));
  it.push(T('lg2', sh.W - 110, 36, '▼ MIN player', 'hint', 150));
  it.push(T('cnt', 160, sh.baseY, `Leaves evaluated: <b style="color:#13213f">${h.evals || 0}</b> of ${sh.leaves}`, 'info', 300));
  it.push(T('lvl', 160, sh.baseY + 28, `Levels = ${m.d}    Branching = ${m.b}`, 'hint', 300));
  if (h.result != null) it.push(T('res', sh.W - 200, sh.baseY, `Value of the root = <b style="color:#9d174d">${h.result}</b>`, 'info', 320));
  if (h.pathTxt) it.push(T('pth', sh.W - 200, sh.baseY + 28, 'Best path: <b style="color:#047857">' + h.pathTxt + '</b>', 'info', 320));
  return { items: it, W: sh.W, H: sh.baseY + 58 };
}

function gameRun(ab) {
  return (m, a, emit) => {
    const sh = gShape(m), vals = {}, pruned = new Set(), abv = {};
    let evals = 0;
    const snap = extra => Object.assign({ vals: Object.assign({}, vals), pruned: [...pruned], ab: ab ? Object.fromEntries(Object.entries(abv).map(([k, v]) => [k, v.slice()])) : null, evals }, extra || {});
    const markSub = i => { pruned.add(i); (sh.kids[i] || []).forEach(markSub); };
    function go(i, alpha, beta) {
      if (i >= sh.firstLeaf) {
        evals++; vals[i] = m.leaves[i - sh.firstLeaf];
        emit(`Leaf under ${gName(Math.floor((i - 2) / m.b) + 1)} is evaluated: value = ${vals[i]}.`, snap({ cur: i }), 'leaf');
        return vals[i];
      }
      const isMax = sh.depth[i] % 2 === 0;
      let best = isMax ? -Infinity : Infinity;
      abv[i] = [alpha, beta];
      emit(`Visit ${gName(i)} (${isMax ? 'MAX' : 'MIN'} node)${ab ? `, α = ${gInf(alpha)}, β = ${gInf(beta)}` : ''}.`, snap({ cur: i }), isMax ? 'max' : 'min');
      for (const k of sh.kids[i]) {
        if (ab && beta <= alpha) {
          markSub(k);
          emit(`PRUNE! β (${gInf(beta)}) ≤ α (${gInf(alpha)}) → the rest of ${gName(i)}'s children can never change the answer, so skip ${k >= sh.firstLeaf ? 'that leaf' : gName(k) + ' and its whole subtree'}.`, snap({ cur: i }), 'prune');
          continue;
        }
        const v = go(k, alpha, beta);
        if (isMax) { best = Math.max(best, v); alpha = Math.max(alpha, best); } else { best = Math.min(best, v); beta = Math.min(beta, best); }
        vals[i] = best; abv[i] = [alpha, beta];
        emit(`${gName(i)} (${isMax ? 'MAX takes the larger' : 'MIN takes the smaller'}) → best so far = ${best}${ab ? `;  α = ${gInf(alpha)}, β = ${gInf(beta)}` : ''}.`, snap({ cur: i }), ab ? 'upd' : 'rec');
      }
      return best;
    }
    const root = go(1, -Infinity, Infinity);
    const best = [];
    for (let n = 1; sh.kids[n];) {
      const nx = sh.kids[n].find(k => !pruned.has(k) && vals[k] === vals[n]);
      if (nx == null) break;
      best.push(nx); n = nx;
    }
    const bestKid = best[0];
    const pathTxt = [1].concat(best.filter(n => n < sh.firstLeaf)).map(gName).join(' → ') + ' → ' + root;
    emit(`Done! The root value is ${root}: MAX should choose ${gName(bestKid)}. Path: ${pathTxt}. ${ab ? `Only ${evals} of ${sh.leaves} leaves were evaluated — ${sh.leaves - evals} were pruned.` : `All ${sh.leaves} leaves were evaluated.`}`,
      snap({ result: root, best, pathTxt }), null);
  };
}

const leavesFor = (d, b) => Math.pow(b, d);
const gameOps = ab => [
  { id: 'run', label: ab ? '▶ Run Alpha-Beta' : '▶ Run Minimax', cls: 'go', code: ab ? [
    'def alphabeta(node, alpha, beta, is_max):', '@leaf|    if is_leaf(node):  return value(node)', '@max|    if is_max:', '        best = -inf', '        for child in children(node):', '@rec|            best = max(best, alphabeta(child, alpha, beta, False))', '@upd|            alpha = max(alpha, best)', '@prune|            if beta <= alpha:  break            # PRUNE: skip the rest', '        return best', '@min|    else:', '        best = +inf', '        for child in children(node):', '            best = min(best, alphabeta(child, alpha, beta, True))', '            beta = min(beta, best)', '            if beta <= alpha:  break            # PRUNE', '        return best'
  ] : [
    'def minimax(node, is_max):', '@leaf|    if is_leaf(node):  return value(node)        # evaluate the leaf', '@max|    if is_max:', '        best = -inf', '        for child in children(node):', '@rec|            best = max(best, minimax(child, False))', '        return best', '@min|    else:', '        best = +inf', '        for child in children(node):', '            best = min(best, minimax(child, True))', '        return best'
  ], run: gameRun(ab) },
  { id: 'lvlup', label: '＋ Add level', cls: 'add', instant: true,
    run(m, a, emit) {
      if (m.d >= 4 || leavesFor(m.d + 1, m.b) > MAX_LEAVES) return emit('The tree cannot get any bigger here (maximum 4 levels / 27 leaves). Try a smaller branching first.', { err: true }, null);
      m.d++; m.leaves = randLeaves(leavesFor(m.d, m.b)); emit(`Now ${m.d} levels, ${m.leaves.length} leaves (new random values).`, {}, null);
    } },
  { id: 'lvldn', label: '－ Remove level', cls: 'rem', instant: true,
    run(m, a, emit) {
      if (m.d <= 2) return emit('The tree needs at least 2 levels.', { err: true }, null);
      m.d--; m.leaves = randLeaves(leavesFor(m.d, m.b)); emit(`Now ${m.d} levels, ${m.leaves.length} leaves (new random values).`, {}, null);
    } },
  { id: 'br', label: '⇄ Branching 2 / 3', cls: 'misc', instant: true,
    run(m, a, emit) {
      const nb = m.b === 2 ? 3 : 2;
      if (leavesFor(m.d, nb) > MAX_LEAVES) return emit('Branching 3 needs at most 3 levels. Remove a level first.', { err: true }, null);
      m.b = nb; m.leaves = randLeaves(leavesFor(m.d, nb)); emit(`Each MAX/MIN node now has ${m.b} children (${m.leaves.length} leaves).`, {}, null);
    } },
  { id: 'rand', label: '🎲 New leaf values', cls: 'misc', instant: true,
    run(m, a, emit) { m.leaves = randLeaves(leavesFor(m.d, m.b)); emit('New random leaf values. Press Run!', {}, null); } },
  { id: 'ex', label: '↺ Example tree', cls: 'misc', instant: true,
    run(m, a, emit) { m.d = 3; m.b = 2; m.leaves = GAME_EX.slice(); emit('The example tree (3 levels, 2 children) is back.', {}, null); } },
  { id: 'mine', label: '✎ My leaf values', cls: 'find', needs: ['text'], instant: true,
    run(m, a, emit) {
      const nums = a.text.split(/[\s,;]+/).filter(Boolean).map(Number), need = leavesFor(m.d, m.b);
      if (nums.some(isNaN) || nums.some(x => x < -99 || x > 99)) return emit('Use whole numbers between -99 and 99, separated by commas.', { err: true }, null);
      if (nums.length !== need) return emit(`This tree has ${need} leaves, but you typed ${nums.length} value(s).`, { err: true }, null);
      m.leaves = nums; emit('Your leaf values are loaded. Press Run!', {}, null);
    } }
];
const gameText = { textLabel: 'Your leaf values', textHint: 'e.g.  3, 5, 6, 9, 1, 2, 0, -1' };

aiDef('minimax', Object.assign({
  name: 'Minimax', icon: '♟', scene: gameScene,
  init: () => ({ d: 3, b: 2, leaves: GAME_EX.slice() }),
  tag: 'Two-player game search. MAX (▲) picks the largest value, MIN (▼) picks the smallest. Values travel from the leaves up to the root, assuming both play perfectly.',
  use: 'Used in: chess, tic-tac-toe, checkers and other two-player games',
  hello: 'Press Run Minimax. Then try "＋ Add level", the branching button, or type your own leaf values.',
  badges: () => [['Time', 'O(b^m)'], ['Space', 'O(b·m)'], ['Complete', 'Yes'], ['Optimal', 'Yes*']],
  cx: () => [
    ['Time', 'O(b^m)', 'every leaf of the game tree is evaluated'],
    ['Space', 'O(b·m)', 'it is a depth-first search'],
    ['Complete?', 'Yes', 'for a finite game tree'],
    ['Optimal?', 'Yes*', '*against a perfect opponent']],
  ops: gameOps(false)
}, gameText));

aiDef('alphabeta', Object.assign({
  name: 'Alpha-Beta Pruning', icon: '✂', scene: gameScene,
  init: () => ({ d: 3, b: 2, leaves: GAME_EX.slice() }),
  tag: 'Minimax with a shortcut. α = the best value MAX can already guarantee, β = the best MIN can guarantee. When β ≤ α the remaining branches cannot matter, so they are pruned.',
  use: 'Used in: chess engines, any game AI that must search deeper in less time',
  hello: 'Press Run Alpha-Beta and compare: same answer as Minimax, but some leaves are never evaluated. Try a bigger tree!',
  badges: () => [['Best case', 'O(b^(m/2))'], ['Worst case', 'O(b^m)'], ['Space', 'O(b·m)'], ['Same answer', 'Yes']],
  cx: () => [
    ['Best case', 'O(b^(m/2))', 'perfect move ordering: search twice as deep'],
    ['Worst case', 'O(b^m)', 'no pruning possible (same as Minimax)'],
    ['Space', 'O(b·m)', 'depth-first search'],
    ['Result', 'Same as Minimax', 'pruning never changes the final value']],
  ops: gameOps(true)
}, gameText));

/* =====================================================================
   SIMPLE TREE (general tree): any number of children per node
   ===================================================================== */
const GT_SAMPLE = { v: 1, k: [{ v: 2, k: [{ v: 5, k: [] }, { v: 6, k: [{ v: 11, k: [] }] }] }, { v: 3, k: [{ v: 7, k: [] }] }, { v: 4, k: [{ v: 8, k: [] }, { v: 9, k: [] }, { v: 10, k: [] }] }] };
const GT_LIMIT = 16, GT_MAXD = 4;
const gtBuild = t => ({ id: uid(), v: t.v, kids: t.k.map(gtBuild) });
function gtAll(root) { const out = []; (function go(n, d, par) { if (!n) return; out.push({ n, d, par }); n.kids.forEach(c => go(c, d + 1, n)); })(root, 0, null); return out; }
const gtFind = (root, v) => gtAll(root).find(o => o.n.v === v);
const gtHeight = n => (n ? (n.kids.length ? 1 + Math.max(...n.kids.map(gtHeight)) : 0) : -1);

function gtScene(m, h) {
  const it = [], pos = new Map(); let leaf = 0, maxD = 0;
  (function lay(n, d) {
    if (!n) return; maxD = Math.max(maxD, d);
    if (!n.kids.length) { pos.set(n.id, { x: 130 + leaf * 76, y: 56 + d * 86 }); leaf++; return; }
    n.kids.forEach(c => lay(c, d + 1));
    const xs = n.kids.map(c => pos.get(c.id).x);
    pos.set(n.id, { x: (Math.min(...xs) + Math.max(...xs)) / 2, y: 56 + d * 86 });
  })(m.root, 0);
  const all = gtAll(m.root);
  const W = Math.max(760, 200 + leaf * 76 + 230);
  for (let d = 0; d <= maxD && m.root; d++) it.push(T('lv' + d, 40, 56 + d * 86 - 8, 'Level ' + d, 'hint', 70));
  all.forEach(o => o.n.kids.forEach(c => {
    const a = pos.get(o.n.id), b = pos.get(c.id);
    it.push(L('e' + c.id, a.x, a.y, b.x, b.y, (h.edges || []).includes(c.id) ? 'g' : 'e', false));
  }));
  all.forEach(o => {
    const p = pos.get(o.n.id), id = o.n.id;
    let cl = 'circ';
    if ((h.vis || []).includes(id)) cl += ' vis';
    if ((h.mark || []).includes(id)) cl += ' found';
    if ((h.alt || []).includes(id)) cl += ' piv';
    if (h.cur === id) cl += ' cur';
    if (h.nw === id) cl += ' new';
    if ((h.del || []).includes(id)) cl += ' del';
    it.push(B('n' + id, p.x - 23, p.y - 23, 46, 46, o.n.v, cl));
    if (h.badge && h.badge[id] != null) it.push(T('bd' + id, p.x + 30, p.y - 30, `<span class="pl ptr">${h.badge[id]}</span>`, '', 54));
  });
  if (m.root) it.push(pill('root', pos.get(m.root.id).x, 56 - 50, 'top', 'ROOT', 52));
  else it.push(T('emp', W / 2, 90, 'The tree is empty — press "Reset sample".', 'hint', 420));
  /* terminology / facts panel on the right */
  const n = all.length, leaves = all.filter(o => !o.n.kids.length).length;
  const facts = h.facts || [`Nodes = ${n}`, `Leaves = ${leaves}`, `Height = ${Math.max(gtHeight(m.root), 0)}`, `Max degree = ${n ? Math.max(...all.map(o => o.n.kids.length)) : 0}`];
  it.push(B('facts', W - 220, 40, 200, 26 + facts.length * 26, '<div style="line-height:26px">' + facts.join('<br>') + '</div>', 'formula'));
  const baseY = 56 + maxD * 86 + 60;
  if (h.out) it.push(B('out', 20, baseY, W - 40, 34, '<span>Output:</span>' + h.out.map(v => `<i>${v}</i>`).join(''), 'outbar'));
  if (h.q) it.push(T('q', 300, baseY + 42, 'Queue: [ ' + h.q.join(', ') + ' ]', 'hint', 560));
  return { items: it, W, H: Math.max(320, baseY + (h.out ? 90 : 20)) };
}

S.gtree = {
  name: 'Simple Tree', icon: '🌲', cxHead: 'Operation', posLabel: 'Parent value', valLabel: 'Value',
  decl: ['struct Node { int data;  vector<Node*> children; };   // any number of children', 'Node* root;'],
  tag: 'A general (simple) tree: one ROOT at the top, and every other node has exactly ONE parent but can have ANY number of children. There are no cycles.',
  use: 'Used in: folders & files, organisation charts, family trees, HTML/DOM, menus',
  hello: 'Press "📖 Terminology" to learn root, parent, child, siblings, leaf, degree, level and height. Add a child: type the new Value and the Parent value.',
  badges: () => [['Insert', 'O(n)'], ['Search', 'O(n)'], ['Traversal', 'O(n)'], ['Space', 'O(n)']],
  cx: () => [
    ['Find a node', 'O(n)', 'no ordering rule → may check every node'],
    ['Add child', 'O(n)', 'find the parent, then O(1) to attach'],
    ['Delete subtree', 'O(n)', 'find it, then remove it with its children'],
    ['Traversals', 'O(n)', 'each node visited once'],
    ['Space', 'O(n)', 'n nodes, n − 1 edges']],
  init: () => ({ root: gtBuild(GT_SAMPLE) }),
  scene: gtScene,
  ops: [
    {
      id: 'terms', label: '📖 Terminology', cls: 'go',
      code: ['// Tree terminology', '@root|root     : the only node with no parent', '@pc|parent / child : an edge goes from parent down to child', '@sib|siblings : children of the same parent', '@leaf|leaf     : a node with no children (degree 0)', '@int|internal : a node with at least one child', '@deg|degree   : number of children of a node', '@lvl|level    : number of edges from the root (root = level 0)', '@hgt|height   : longest root → leaf path (in edges)', '@sub|subtree  : a node together with all its descendants'],
      run(m, a, emit) {
        if (!m.root) return emit('The tree is empty — press "Reset sample" first.', { err: true }, null);
        const all = gtAll(m.root), r = m.root;
        emit(`ROOT = ${r.v}. It is the top node and the only node without a parent.`, { mark: [r.id], facts: ['ROOT = ' + r.v] }, 'root');
        const p = all.find(o => o.n.kids.length >= 2) || all.find(o => o.n.kids.length);
        if (p) {
          emit(`${p.n.v} is the PARENT of ${p.n.kids.map(c => c.v).join(', ')}. They are its CHILDREN.`, { cur: p.n.id, mark: p.n.kids.map(c => c.id), edges: p.n.kids.map(c => c.id), facts: ['Parent = ' + p.n.v, 'Children = ' + p.n.kids.map(c => c.v).join(', ')] }, 'pc');
          if (p.n.kids.length > 1) emit(`${p.n.kids.map(c => c.v).join(', ')} are SIBLINGS: they share the same parent ${p.n.v}.`, { alt: p.n.kids.map(c => c.id), facts: ['Siblings = ' + p.n.kids.map(c => c.v).join(', ')] }, 'sib');
        }
        const leaves = all.filter(o => !o.n.kids.length), inner = all.filter(o => o.n.kids.length);
        emit(`LEAVES (no children): ${leaves.map(o => o.n.v).join(', ')}.`, { mark: leaves.map(o => o.n.id), facts: ['Leaves = ' + leaves.length] }, 'leaf');
        emit(`INTERNAL nodes (at least one child): ${inner.map(o => o.n.v).join(', ')}.`, { alt: inner.map(o => o.n.id), facts: ['Internal = ' + inner.length] }, 'int');
        const badge = {}; all.forEach(o => { badge[o.n.id] = 'deg ' + o.n.kids.length; });
        const maxDeg = Math.max(...all.map(o => o.n.kids.length));
        emit(`DEGREE = number of children. The degree of the tree is the largest one: ${maxDeg}.`, { badge, facts: ['Degree of tree = ' + maxDeg] }, 'deg');
        const lb = {}; all.forEach(o => { lb[o.n.id] = 'L' + o.d; });
        emit('LEVEL (depth) = edges from the root. The root is level 0, its children level 1, and so on.', { badge: lb, facts: ['Root level = 0'] }, 'lvl');
        const H = gtHeight(r), deep = all.filter(o => o.d === H).map(o => o.n);
        const pathTo = target => { const path = []; (function go(n) { path.push(n); if (n === target) return true; for (const c of n.kids) if (go(c)) return true; path.pop(); return false; })(r); return path; };
        const pth = deep.length ? pathTo(deep[0]) : [r];
        emit(`HEIGHT of the tree = ${H}: the longest path from the root to a leaf is ${pth.map(n => n.v).join(' → ')} (${H} edges).`, { vis: pth.map(n => n.id), edges: pth.slice(1).map(n => n.id), facts: ['Height = ' + H] }, 'hgt');
        const sub = inner.find(o => o.n !== r) || inner[0];
        if (sub) {
          const ids = gtAll(sub.n).map(o => o.n.id);
          emit(`SUBTREE of ${sub.n.v}: the node ${sub.n.v} with all of its descendants.`, { mark: ids, edges: ids.filter(x => x !== sub.n.id), facts: ['Subtree size = ' + ids.length] }, 'sub');
        }
        emit(`Summary: ${all.length} nodes, ${all.length - 1} edges (always n − 1 in a tree), ${leaves.length} leaves, height ${H}.`, {}, null);
      }
    },
    {
      id: 'add', label: '＋ Add child', cls: 'add', needs: ['v', 'i'],
      code: ['void addChild(int parentValue, int value) {', '@find|    Node* parent = find(root, parentValue);      // O(n)', '@chk|    if (parent == nullptr) return;               // no such parent', '@create|    Node* child = new Node{value, {}};', '@push|    parent->children.push_back(child);           // O(1)', '}'],
      run(m, a, emit) {
        if (!m.root) { m.root = { id: uid(), v: a.v, kids: [] }; return emit(`The tree was empty, so ${a.v} becomes the ROOT.`, { nw: m.root.id }, 'create'); }
        const all = gtAll(m.root);
        if (all.length >= GT_LIMIT) return emit(`Demo limit: this lab shows at most ${GT_LIMIT} nodes.`, { err: true }, 'chk');
        if (gtFind(m.root, a.v)) return emit(`${a.v} is already in the tree. Use a different value so every node is unique.`, { err: true, mark: [gtFind(m.root, a.v).n.id] }, 'chk');
        const seen = [];
        for (const o of all) {
          seen.push(o.n.id);
          emit(`Looking for the parent ${a.i}: is it ${o.n.v}?`, { cur: o.n.id, vis: seen.slice(0, -1) }, 'find');
          if (o.n.v === a.i) {
            if (o.d >= GT_MAXD) return emit(`Demo limit: the tree can be at most ${GT_MAXD} levels deep.`, { err: true, cur: o.n.id }, 'chk');
            const c = { id: uid(), v: a.v, kids: [] };
            o.n.kids.push(c);
            return emit(`Found ${a.i}. ${a.v} is added as its child number ${o.n.kids.length}. A node may have any number of children.`, { nw: c.id, cur: o.n.id, edges: [c.id] }, 'push');
          }
        }
        emit(`There is no node ${a.i}, so the child could not be added.`, { err: true }, 'chk');
      }
    },
    {
      id: 'del', label: '✕ Delete subtree', cls: 'rem', needs: ['v'],
      code: ['void deleteSubtree(Node* node) {', '@kids|    for (Node* c : node->children)  deleteSubtree(c);   // children first', '@free|    delete node;', '}', '// and remove it from its parent\'s children list'],
      run(m, a, emit) {
        const f = m.root && gtFind(m.root, a.v);
        if (!f) return emit(`${a.v} is not in the tree.`, { err: true }, 'kids');
        const ids = gtAll(f.n).map(o => o.n.id);
        emit(`Deleting ${a.v} also deletes everything below it (${ids.length} node(s)).`, { del: ids }, 'kids');
        if (!f.par) m.root = null; else f.par.kids = f.par.kids.filter(c => c !== f.n);
        emit(`Subtree removed. ${m.root ? gtAll(m.root).length + ' nodes left.' : 'The tree is now empty.'}`, {}, 'free');
      }
    },
    {
      id: 'find', label: '🔍 Search', cls: 'find', needs: ['v'],
      code: ['Node* find(Node* node, int value) {', '@base|    if (node == nullptr) return nullptr;', '@cmp|    if (node->data == value) return node;', '@kids|    for (Node* c : node->children) {', '        Node* r = find(c, value);   if (r) return r;', '    }', '@nf|    return nullptr;', '}'],
      run(m, a, emit) {
        if (!m.root) return emit('The tree is empty.', { err: true }, 'base');
        const seen = [];
        for (const o of gtAll(m.root)) {
          seen.push(o.n.id);
          emit(`Is ${o.n.v} equal to ${a.v}?`, { cur: o.n.id, vis: seen.slice(0, -1) }, 'cmp');
          if (o.n.v === a.v) return emit(`Found ${a.v} at level ${o.d} 🎉`, { mark: [o.n.id] }, 'cmp');
        }
        emit(`${a.v} is not in the tree (all ${seen.length} nodes checked → O(n)).`, {}, 'nf');
      }
    },
    {
      id: 'pre', label: 'Preorder', cls: 'trv',
      code: ['void preorder(Node* node) {', '@base|    if (node == nullptr) return;', '@visit|    cout << node->data << " ";          // node first', '@kids|    for (Node* c : node->children) preorder(c);', '}'],
      run(m, a, emit) {
        if (!m.root) return emit('The tree is empty.', { err: true }, 'base');
        const out = [], vis = [];
        (function go(n) { out.push(n.v); vis.push(n.id); emit(`Visit ${n.v}, then its children from left to right`, { cur: n.id, vis: vis.slice(0, -1), out: out.slice() }, 'visit'); n.kids.forEach(go); })(m.root);
        emit('Preorder complete (node → children).', { out, vis }, null);
      }
    },
    {
      id: 'post', label: 'Postorder', cls: 'trv',
      code: ['void postorder(Node* node) {', '@base|    if (node == nullptr) return;', '@kids|    for (Node* c : node->children) postorder(c);', '@visit|    cout << node->data << " ";          // node last', '}'],
      run(m, a, emit) {
        if (!m.root) return emit('The tree is empty.', { err: true }, 'base');
        const out = [], vis = [];
        (function go(n) { if (n.kids.length) emit(`At ${n.v}: visit all children first`, { cur: n.id, vis: vis.slice(), out: out.slice() }, 'kids'); n.kids.forEach(go); out.push(n.v); vis.push(n.id); emit(`All children done → visit ${n.v}`, { cur: n.id, vis: vis.slice(0, -1), out: out.slice() }, 'visit'); })(m.root);
        emit('Postorder complete (children → node).', { out, vis }, null);
      }
    },
    {
      id: 'lvl', label: 'Level order', cls: 'trv',
      code: ['void levelOrder() {', '    queue<Node*> q;   q.push(root);', '@loop|    while (!q.empty()) {', '@pop|        Node* node = q.front();   q.pop();', '@visit|        cout << node->data << " ";', '@push|        for (Node* c : node->children) q.push(c);', '    }', '}'],
      run(m, a, emit) {
        if (!m.root) return emit('The tree is empty.', { err: true }, 'loop');
        const q = [m.root], out = [], vis = [];
        while (q.length) { const n = q.shift(); n.kids.forEach(c => q.push(c)); out.push(n.v); vis.push(n.id); emit(`Visit ${n.v}, then add its ${n.kids.length} child(ren) to the queue`, { cur: n.id, vis: vis.slice(0, -1), out: out.slice(), q: q.map(x => x.v) }, 'visit'); }
        emit('Level order complete (level 0, level 1, level 2 …).', { out, vis }, null);
      }
    },
    { id: 'reset', label: '↺ Reset sample', cls: 'misc', instant: true, run(m, a, emit) { m.root = gtBuild(GT_SAMPLE); emit('Sample tree loaded.', {}, null); } }
  ]
};


/* =====================================================================
   IS CRYPTOGRAPHY LAB  —  its own animated engine (no pseudocode)
   DES and AES follow the class notes method and wording; RSA follows the
   Step #1 … Step #6 notes; ECC uses the curve equations step by step.
   Every step has a concept: press "What is this?" or a concept chip.
   ===================================================================== */
const CX = (() => {
  const q = s => document.querySelector(s);
  const X = (a, b) => a.split('').map((c, i) => (c === b[i] ? '0' : '1')).join('');
  const B8 = n => n.toString(2).padStart(8, '0');
  const esc2 = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  let id = null, steps = [], si = 0, timer = null;

  /* ---------------- drawing helpers (return HTML) ---------------- */
  function tiles(bits, o) {
    o = o || {};
    const step = o.step == null ? 1 : o.step, d0 = o.d0 || 0;
    let h = '';
    bits.split('').forEach((b, i) => {
      if (o.group && i && i % o.group === 0) h += '<i class="cx-gap"></i>';
      const mv = o.move && o.move[i] != null ? ' mv' : '';
      const st = `--d:${d0 + i * step};` + (mv ? `--dx:${o.move[i]}px;` : '');
      h += `<b class="cx-bit b${b} ${o.t || ''}${mv}${(o.hl || []).includes(i) ? ' hl' : ''}" style="${st}">${b}</b>`;
    });
    return `<div class="cx-row ${o.cls || ''}"><span class="cx-rl">${o.label || ''}</span><span class="cx-tiles">${h}</span>` +
      (o.note ? `<span class="cx-note" style="--d:${d0 + bits.length * step + 2}">${o.note}</span>` : '') + '</div>';
  }
  const bar = (lab, d, w) => `<div class="cx-bar"><span>${lab}</span><i style="--d:${d};--w:${w || 300}px"></i></div>`;
  function xorRows(a, b, la, lb, lr, o) {
    o = o || {};
    const g = o.group || 4, r = X(a, b), n = a.length;
    return tiles(a, { label: la, group: g, step: .5 }) +
      tiles(b, { label: lb, group: g, t: 'key', cls: 'drop', d0: n * .5 + 2, step: .5 }) +
      bar('XOR ⊕', n + 4, n * 35 + (n / g - 1) * 15) +
      tiles(r, { label: lr, group: g, t: 'res', d0: n + 6, step: 1, note: o.note }) +
      `<div class="cx-legend cx-a" style="--d:${n * .6 + 6}">Rule: same bits → 0,  different bits → 1   (0⊕0=0 · 1⊕1=0 · 0⊕1=1 · 1⊕0=1)</div>`;
  }
  const cell = (n, txt, d, cls, mx) => `<div class="cx-cell ${cls || ''}" style="--d:${d};${mx ? `--dx:${mx[0]}px;--dy:${mx[1]}px` : ''}"><small>${n}</small>${txt}</div>`;
  function matrix(N, o) {   /* N = [N0, N1, N2, N3]; shown as [N0 N2 ; N1 N3] */
    o = o || {};
    const c = i => cell(o.names ? o.names[i] : 'N' + i, N[i], (o.d0 || 0) + [0, 2, 1, 3][i], (o.cls || {})[i], (o.mv || {})[i]);
    return `<div class="cx-mat">${o.title ? `<div class="cx-mt">${o.title}</div>` : ''}<div class="cx-grid">${c(0)}${c(2)}${c(1)}${c(3)}</div></div>`;
  }
  const arrow = (d, s) => `<div class="cx-arrow" style="--d:${d}">${s || '→'}</div>`;
  const lines = (arr, d0) => arr.map((l, i) => `<div class="cx-line ${l.c || ''}" style="--d:${(d0 || 0) + i}">${l.t || l}</div>`).join('');
  const card = (lab, val, cls, d) => `<div class="cx-card ${cls || ''}" style="--d:${d || 0}"><small>${lab}</small><b>${val}</b></div>`;
  function table(head, rows, o) {
    o = o || {};
    return `<table class="cx-tbl"><tr>${head.map(h => `<th>${h}</th>`).join('')}</tr>` +
      rows.map((r, i) => `<tr class="${(o.cls || [])[i] || ''}" style="--d:${(o.d0 || 0) + i}">${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('') + '</table>';
  }
  function ladder(n) {   /* repeated division by 2, remainders on the right */
    let h = '', d = 0, v = n;
    const rows = [];
    while (v > 1) { rows.push([2, v, v % 2]); v = Math.floor(v / 2); }
    rows.forEach(r => { h += `<div class="dv" style="--d:${d}">2</div><div class="vl" style="--d:${d}">${r[1]}</div><div class="rm" style="--d:${d}">${r[2]}</div>`; d++; });
    h += `<div style="--d:${d}"></div><div style="--d:${d}">${v}</div><div class="rm" style="--d:${d}">${v}</div>`;
    return { html: `<div class="cx-ladder">${h}</div>`, n: d + 1 };
  }
  function factorLadder(n) {   /* prime factorisation ladder like the notes */
    const rows = []; let v = n, p = 2;
    while (v > 1) { if (v % p === 0) { rows.push([p, v]); v /= p; } else p++; }
    let h = '';
    rows.forEach((r, i) => { h += `<div class="dv" style="--d:${i}">${r[0]}</div><div class="vl" style="--d:${i}">${r[1]}</div><div style="--d:${i}"></div>`; });
    h += `<div style="--d:${rows.length}"></div><div style="--d:${rows.length}">1</div><div></div>`;
    return { html: `<div class="cx-ladder">${h}</div>`, f: rows.map(r => r[0]) };
  }
  function longDiv(num, n) {   /* num and n as BigInt: shows  n ) num  like the notes */
    const qv = num / n, prod = qv * n, r = num - prod;
    return { html: `<div class="cx-ldiv"><div style="--d:1"></div><div class="top" style="--d:1">${qv}</div>
      <div class="dv" style="--d:0">${n}</div><div style="--d:0">${num}</div>
      <div style="--d:2"></div><div class="sub" style="--d:2">${prod}</div>
      <div style="--d:3"></div><div class="rem" style="--d:3">${r}</div></div>`, r };
  }
  const placeTable = (chars, d0) => table(['char', 'ASCII', '128', '64', '32', '16', '8', '4', '2', '1'],
    chars.map(c => { const b = B8(c.charCodeAt(0)); return [`<b style="color:#fff">${esc2(c)}</b>`, c.charCodeAt(0)].concat(b.split('').map(x => x === '1' ? '<span style="color:#22d3ee">1</span>' : '0')); }), { d0: d0 || 0 });
  const sumOf = b => { const parts = []; b.split('').forEach((x, i) => { if (x === '1') parts.push(2 ** (7 - i)); }); return parts.join(' + ') + ' = ' + parseInt(b, 2); };
  const say = s => s;

  /* ---------------- concepts (press to read) ---------------- */
  const CONCEPT = {
    ascii: ['ASCII code', '<p>Computers store every letter as a number called its <b>ASCII code</b>. Capital letters start at <code>A = 65</code>, so <code>H = 72</code>, <code>I = 73</code>, <code>Y = 89</code>.</p><p>Encryption works on bits, so the first step is always: letter → number → binary.</p>', 'H = 72\nI = 73\nY = 89'],
    div2: ['Decimal to binary (divide by 2)', '<p>Keep dividing the number by 2 and write the <b>remainder</b> (0 or 1) next to each line. When you reach 1, read the remainders from <b>bottom to top</b>. Add 0s on the left to make 8 bits.</p>', '89 ÷ 2 = 44 r 1\n44 ÷ 2 = 22 r 0\n22 ÷ 2 = 11 r 0\n11 ÷ 2 = 5  r 1\n 5 ÷ 2 = 2  r 1\n 2 ÷ 2 = 1  r 0\n 1\nbottom → top: 1011001 → 01011001'],
    place: ['Place values (128 64 32 16 8 4 2 1)', '<p>Each of the 8 bit positions has a value. Put a <b>1</b> under the values that add up to your number and <b>0</b> everywhere else. To go back, just add the values that have a 1.</p>', '72 = 64 + 8\n128 64 32 16 8 4 2 1\n  0  1  0  0 1 0 0 0  → 01001000'],
    split: ['Left half and right half', '<p>The 8-bit block is cut in the middle: the first 4 bits are the <b>Left</b> (L) half and the last 4 bits the <b>Right</b> (R) half. DES always works on the two halves separately.</p>', 'Y = 0101 1001\nL = 0101   R = 1001'],
    xor: ['XOR (⊕)', '<p>XOR compares two bits: <b>same → 0, different → 1</b>. It is the heart of every cipher because doing XOR with the same key <b>twice gives back the original</b>: <code>(A ⊕ K) ⊕ K = A</code>. That is how the key is "added" during encryption and "removed" during decryption.</p>', '  1001\n⊕ 1000\n= 0001\n  0001 ⊕ 1000 = 1001  (key removed)'],
    key: ['Secret key', '<p>The <b>key</b> is the secret shared by sender and receiver. DES and AES are <b>symmetric</b>: the same key encrypts and decrypts. Without the key, the bits look random.</p>', ''],
    swapmid: ['Swap middle bits', '<p>Of the 4 bits <code>b1 b2 b3 b4</code>, the two in the middle trade places: <code>b1 b3 b2 b4</code>. It mixes the bits so the output depends on the input in a less obvious way. Doing it again undoes it.</p>', '0110 → 0 1 1 0 → 0110\n0101 → 0 0 1 1 → 0011'],
    feistel: ['Round (Feistel structure)', '<p>In each DES round: <b>new left = old right</b>, and <b>new right = old left ⊕ f(old right)</b>, where <code>f</code> = XOR with key, then swap middle bits. Decryption runs the same idea backwards, so nothing needs to be "inverted" — the halves just swap back.</p>', 'L₁ = R₀\nR₁ = L₀ ⊕ f(R₀)'],
    bin2dec: ['Binary to decimal', '<p>Multiply each bit by its power of 2 and add: <code>0×2⁷ + 1×2⁶ + 0×2⁵ + 1×2⁴ + 1×2³ + 0×2² + 0×2¹ + 1×2⁰</code>. Then look up the letter for that ASCII code.</p>', '01011001 = 64+16+8+1 = 89 = Y'],
    nibble: ['Nibble', '<p>A <b>nibble</b> is 4 bits (half a byte). Our 16-bit block is broken into 4 nibbles <code>N0 N1 N2 N3</code>. Simplified AES works on nibbles instead of bytes so the numbers stay small.</p>', '0100 1000 0100 1001\nN0   N1   N2   N3'],
    matrix: ['2×2 state matrix', '<p>The 4 nibbles are arranged <b>column by column</b> in a 2×2 matrix called the <b>state</b>: N0 and N1 go in the first column, N2 and N3 in the second.</p>', '[ N0  N2 ]\n[ N1  N3 ]'],
    roundkey: ['Add Round key', '<p>The whole state is XORed with a 16-bit <b>round key</b>. This is the only step that uses the secret key. In decryption we XOR with the same round key again, which <b>removes</b> it (because <code>K ⊕ K = 0</code>).</p>', 'state 0100 1000 0100 1001\nkey   1010 0110 1010 0110\n      1110 1110 1110 1111'],
    swaplast: ['Swap last two bits', '<p>In <b>every</b> nibble the 3rd and 4th bits trade places: <code>b1 b2 b3 b4 → b1 b2 b4 b3</code>. It is its own undo — swapping again restores the nibble.</p>', '1110 → 1101\n1111 → 1111'],
    swapbottom: ['Swap bottom nibbles', '<p>The two nibbles in the <b>bottom row</b> of the matrix (N1 and N3) change places. The top row stays. Doing it again undoes it.</p>', '[1101 1101]      [1101 1101]\n[1110 1111]  →   [1111 1110]'],
    mixcol: ['Mix columns', '<p>In each column, the <b>top nibble becomes top ⊕ bottom</b>, and the bottom nibble stays the same. Because the bottom does not change, doing the same XOR again gives the old top back — that is the "Mix XOR column" step in decryption.</p>', 'column: 1101 / 1111\ntop = 1101 ⊕ 1111 = 0010\nnew column: 0010 / 1111'],
    finalround: ['Final round', '<p>The last round does <b>not</b> use Mix columns ("no step"). It only swaps bits, swaps bottom nibbles and adds the last round key.</p>', ''],
    undo: ['Decryption = undo in reverse order', '<p>Every encryption step can be undone, so decryption simply undoes the steps <b>in reverse order</b>: last step first. XOR steps are undone with the same key, swap steps by swapping again.</p>', ''],
    prime: ['Prime numbers', '<p>A prime number can only be divided by 1 and itself (2, 3, 5, 7, 11, 13 …). RSA needs two <b>secret</b> primes p and q.</p>', '3  → only 1 and 3\n11 → only 1 and 11'],
    n: ['n = p × q', '<p>Multiplying two primes is easy, but going back from n to p and q (<b>factoring</b>) is extremely hard when the primes are huge. That one-way difficulty keeps RSA safe. n is part of both keys.</p>', 'n = 3 × 11 = 33'],
    totient: ["Euler's Totient φ(n)", '<p>φ(n) counts how many numbers below n have no common factor with n. For two primes it is simply <code>φ(n) = (p − 1)(q − 1)</code>. It is kept secret and used to find d.</p>', 'φ(33) = (3−1)(11−1) = 2 × 10 = 20'],
    gcd: ['GCD = 1 (no common factor)', '<p>e must satisfy <code>1 &lt; e &lt; φ(n)</code> and <code>GCD(e, φ(n)) = 1</code>. Break both numbers into prime factors: if they share <b>no common factor</b>, the GCD is 1 and e is allowed.</p>', 'e = 3 = 3 × 1\nφ(n) = 20 = 2 × 2 × 5 × 1\nno common factor → GCD = 1'],
    dkey: ['Private key d', '<p>d is the number that "undoes" e: <code>(e × d) mod φ(n) = 1</code>. We make <code>d = (1 + k·φ(n)) / e</code> and try k = 0, 1, 2 … until the answer is a <b>whole number</b> (not a decimal).</p>', 'k=0: d = 1/3   (decimal ✗)\nk=1: d = 21/3 = 7 ✓'],
    keys: ['Public and private key', '<p><b>Public key (e, n)</b> is shared with everyone — they use it to encrypt. <b>Private key (d, n)</b> is kept secret — only the owner can decrypt. That is why RSA is <b>asymmetric</b>.</p>', 'Public  = (3, 33)\nPrivate = (7, 33)'],
    mod: ['mod (remainder)', '<p><code>a mod n</code> is the <b>remainder</b> when a is divided by n. Do a long division: n × quotient is subtracted, what is left is the answer.</p>', '343 ÷ 33 = 10, 33×10 = 330\n343 − 330 = 13 → 343 mod 33 = 13'],
    rsaenc: ['Encryption C = Mᵉ mod n', '<p>The sender uses the receiver’s <b>public key</b>. M is the plaintext number (smaller than n). C is the cipher-text.</p>', 'C = 7³ mod 33 = 343 mod 33 = 13'],
    rsadec: ['Decryption M = Cᵈ mod n', '<p>The receiver uses the <b>private key</b> d. Because e and d undo each other (mod φ(n)), raising C to d gives back M.</p>', 'M = 13⁷ mod 33 = 62748517 mod 33 = 7'],
    curve: ['Elliptic curve', '<p>ECC uses the curve <code>y² = x³ + ax + b (mod p)</code>. Over a prime p the "curve" is a set of dots: every (x, y) with whole numbers that makes both sides equal mod p.</p>', 'y² = x³ + x + 6 (mod 11)'],
    nonsing: ['Valid curve check', '<p>The curve must not have sharp points or crossings: <code>4a³ + 27b² mod p ≠ 0</code>.</p>', '4·1³ + 27·6² = 976\n976 mod 11 = 8 ≠ 0 ✓'],
    points: ['Finding the points', '<p>For every x from 0 to p−1 compute the right side <code>x³ + ax + b mod p</code>. If that value is a square mod p (some y² gives it), then (x, y) and (x, p−y) are points.</p>', 'x=2: 8+2+6 = 16 mod 11 = 5\n4² = 16 ≡ 5, 7² = 49 ≡ 5  → (2,4), (2,7)'],
    base: ['Base point G', '<p>Everyone agrees on one public point G. Keys are made by "multiplying" G by a number, which really means adding G to itself again and again.</p>', ''],
    double: ['Point doubling (P + P)', '<p>To add a point to itself use the tangent slope:<br><code>λ = (3x₁² + a) / (2y₁) mod p</code><br><code>x₃ = λ² − 2x₁ mod p</code>,  <code>y₃ = λ(x₁ − x₃) − y₁ mod p</code></p>', ''],
    add: ['Point addition (P + Q)', '<p>For two different points use the slope of the line through them:<br><code>λ = (y₂ − y₁) / (x₂ − x₁) mod p</code><br><code>x₃ = λ² − x₁ − x₂ mod p</code>,  <code>y₃ = λ(x₁ − x₃) − y₁ mod p</code><br>If x₁ = x₂ and y₁ = −y₂ the answer is the point at infinity <b>O</b>.</p>', ''],
    inverse: ['Division mod p (inverse)', '<p>There is no normal division mod p. "÷ b" means "× b⁻¹", where b⁻¹ is the number with <code>b × b⁻¹ mod p = 1</code>.</p>', '7⁻¹ mod 11 = 8   because 7 × 8 = 56 = 5·11 + 1'],
    scalar: ['Scalar multiplication n × G', '<p><code>n × G = G + G + … + G</code> (n times). Easy to compute forward, but given only the result it is practically impossible to find n — the <b>elliptic-curve discrete logarithm</b> problem. That is why ECC is secure with small keys.</p>', ''],
    ecenc: ['ECC encryption', '<p>The message is a point Pm. The sender picks a random k and sends two points: <code>C1 = k × G</code> and <code>C2 = Pm + k × PB</code> (PB = receiver’s public key).</p>', ''],
    ecdec: ['ECC decryption', '<p>The receiver multiplies C1 by the private key: <code>nB × C1 = nB·k·G = k × PB</code>. Subtracting it from C2 leaves the message: <code>Pm = C2 − nB × C1</code>. To subtract, add the negative point <code>(x, −y mod p)</code>.</p>', '']
  };

  /* ---------------- ECC maths ---------------- */
  const md = (a, p) => ((a % p) + p) % p;
  const inv = (a, p) => { a = md(a, p); for (let i = 1; i < p; i++) if ((a * i) % p === 1) return i; return null; };
  const isPrime = n => { if (n < 2) return false; for (let i = 2; i * i <= n; i++) if (n % i === 0) return false; return true; };
  const ps = P => (P ? `(${P[0]}, ${P[1]})` : 'O');
  function eAdd(P, Q, c) {
    const p = c.p;
    if (!P) return { R: Q, kind: 'O' }; if (!Q) return { R: P, kind: 'O' };
    if (P[0] === Q[0] && md(P[1] + Q[1], p) === 0) return { R: null, kind: 'inf' };
    let num, den, kind;
    if (P[0] === Q[0] && P[1] === Q[1]) { num = 3 * P[0] * P[0] + c.a; den = 2 * P[1]; kind = 'double'; }
    else { num = Q[1] - P[1]; den = Q[0] - P[0]; kind = 'add'; }
    const di = inv(den, p), lam = md(md(num, p) * di, p);
    const x3 = md(lam * lam - P[0] - Q[0], p), y3 = md(lam * (P[0] - x3) - P[1], p);
    return { R: [x3, y3], kind, num, den, di, lam, P, Q };
  }
  function eMul(k, G, c) { const out = [[1, G, null]]; let R = G; for (let i = 2; i <= k; i++) { const s = eAdd(R, G, c); R = s.R; out.push([i, R, s]); } return { R, rows: out }; }
  function curvePts(c) { const pts = []; for (let x = 0; x < c.p; x++) { const r = md(x * x * x + c.a * x + c.b, c.p); for (let y = 0; y < c.p; y++) if (md(y * y, c.p) === r) pts.push([x, y]); } return pts; }
  function graph(c, marks, path) {   /* marks: [{P, col, lab}] ; path: list of points to connect */
    const S = 300, m = 26, u = (S - m - 10) / (c.p - 1);
    const X0 = x => m + x * u, Y0 = y => S - m - y * u;
    let h = `<svg class="cx-svg" width="${S}" height="${S}" viewBox="0 0 ${S} ${S}"><rect x="0" y="0" width="${S}" height="${S}" rx="16" fill="rgba(255,255,255,.03)"/>`;
    for (let i = 0; i < c.p; i += Math.max(1, Math.round(c.p / 11))) {
      h += `<text x="${X0(i)}" y="${S - 8}" fill="#64748b" font-size="9" text-anchor="middle">${i}</text><text x="10" y="${Y0(i) + 3}" fill="#64748b" font-size="9" text-anchor="middle">${i}</text>`;
    }
    curvePts(c).forEach(P => { h += `<circle class="pt" cx="${X0(P[0])}" cy="${Y0(P[1])}" r="4"/>`; });
    if (path && path.length > 1) {
      let d = ''; path.forEach((P, i) => { if (P) d += (d ? ' L' : 'M') + X0(P[0]) + ' ' + Y0(P[1]); });
      h += `<path class="draw" d="${d}" fill="none" stroke="#fbbf24" stroke-width="2" stroke-dasharray="600" style="--d:2" opacity=".8"/>`;
    }
    (marks || []).forEach((k, i) => {
      if (!k.P) return;
      h += `<g class="pop" style="--d:${k.d != null ? k.d : 3 + i}"><circle cx="${X0(k.P[0])}" cy="${Y0(k.P[1])}" r="8" fill="${k.col}" stroke="#fff" stroke-width="2"/>` +
        `<text class="lab" x="${k.P[0] > c.p * .7 ? X0(k.P[0]) - 11 : X0(k.P[0]) + 11}" text-anchor="${k.P[0] > c.p * .7 ? 'end' : 'start'}" y="${k.P[1] > c.p * .85 ? Y0(k.P[1]) + 20 : Y0(k.P[1]) - 9}" fill="${k.col}">${k.lab}</text></g>`;
    });
    return h + '</svg>';
  }
  function addLines(s, c, nameP, nameQ, d0) {   /* full working of one point addition / doubling */
    const p = c.p, [x1, y1] = s.P, [x2, y2] = s.Q, [x3, y3] = s.R;
    const L = [];
    if (s.kind === 'double') {
      L.push({ t: `λ = (3x₁² + a) / (2y₁) mod ${p}`, c: 'm' });
      L.push(`λ = (3·${x1}² + ${c.a}) / (2·${y1}) = ${s.num} / ${s.den} mod ${p}`);
    } else {
      L.push({ t: `λ = (y₂ − y₁) / (x₂ − x₁) mod ${p}`, c: 'm' });
      L.push(`λ = (${y2} − ${y1}) / (${x2} − ${x1}) = ${s.num} / ${s.den} mod ${p}`);
    }
    L.push(`${md(s.den, p)}⁻¹ mod ${p} = <span class="k">${s.di}</span>   (${md(s.den, p)} × ${s.di} mod ${p} = 1)`);
    L.push(`λ = ${md(s.num, p)} × ${s.di} mod ${p} = <span class="cy">${s.lam}</span>`);
    L.push(`x₃ = λ² − x₁ − x₂ = ${s.lam}² − ${x1} − ${x2} mod ${p} = <span class="g">${x3}</span>`);
    L.push(`y₃ = λ(x₁ − x₃) − y₁ = ${s.lam}(${x1} − ${x3}) − ${y1} mod ${p} = <span class="g">${y3}</span>`);
    L.push(`<span class="cx-box">${nameP} + ${nameQ} = (${x3}, ${y3})</span>`);
    return lines(L, d0 || 0);
  }

  /* ---------------- the four ciphers ---------------- */
  const LIB = {
    des: {
      name: 'DES', icon: '🔒', tag: 'Symmetric cipher on one character (8 bits) with a 4-bit key. The block is split into a Left and a Right half; each round mixes the right half with the key and folds it into the left half.',
      chips: ['ascii', 'div2', 'split', 'xor', 'swapmid', 'feistel', 'bin2dec'],
      fields: [{ k: 'ch', l: 'Plaintext (1 letter or 8 bits)', v: 'Y' }, { k: 'key', l: 'Key (4 bits)', v: '1000' }, { k: 'r', l: 'Rounds (1 or 2)', v: '1' }],
      ops: [['enc', '🔒 Encrypt', 'e'], ['dec', '🔓 Decrypt', 'd']],
      parse(v) {
        const ch = v.ch.trim(), key = v.key.trim(), r = +v.r;
        let bits;
        if (/^[01]{8}$/.test(ch)) bits = ch; else if (ch.length === 1 && ch.charCodeAt(0) < 256) bits = B8(ch.charCodeAt(0)); else return 'Type one letter (e.g. Y) or 8 bits.';
        if (!/^[01]{4}$/.test(key)) return 'The key must be 4 bits, e.g. 1000.';
        if (r !== 1 && r !== 2) return 'Rounds must be 1 or 2.';
        return { bits, key, r, ch: /^[01]{8}$/.test(ch) ? null : ch };
      },
      build(o, op) {
        const f = R => { const t = X(R, o.key); return { t, s: t[0] + t[2] + t[1] + t[3] }; };
        const S = [];
        const head = o.ch ? o.ch : o.bits;
        // ---- encryption (also computes the ciphertext used by decryption)
        let L = o.bits.slice(0, 4), R = o.bits.slice(4);
        const enc = [];
        for (let r = 1; r <= o.r; r++) {
          const F = f(R), nr = X(F.s, L);
          enc.push({ r, L, R, F, nr }); L = R; R = nr;
        }
        const C = L + R;
        const charRows = () => {
          if (!o.ch) return;
          const code = o.ch.charCodeAt(0), ld = ladder(code);
          S.push({ ph: 'Encryption', t: `Letter to number: ${esc2(o.ch)} = ${code}`, c: 'ascii', say: `<b>${esc2(o.ch)}</b> has ASCII code <b>${code}</b>. We turn this number into 8 bits.`,
            h: `<div class="cx-flex">${card('letter', esc2(o.ch), 'key', 0)}${arrow(2)}${card('ASCII code', code, '', 3)}</div>` });
          S.push({ ph: 'Encryption', t: 'Convert to binary (divide by 2)', c: 'div2', say: `Divide ${code} by 2 again and again and keep the <span class="k">remainders</span>. Read them from <b>bottom to top</b> → <b>${o.bits}</b>.`,
            h: `<div class="cx-flex"><div>${ld.html}</div>${arrow(ld.n + 1, '⇢')}<div>${tiles(o.bits, { label: esc2(o.ch) + ' =', group: 4, d0: ld.n * 2.5 + 3 })}</div></div>` });
        };
        if (op === 'enc') {
          charRows();
          S.push({ ph: 'Encryption', t: 'Split into Left and Right', c: 'split', say: `L = <b>${o.bits.slice(0, 4)}</b> and R = <b>${o.bits.slice(4)}</b>. Key = <span class="k">${o.key}</span>.`,
            h: tiles(o.bits, { label: (o.ch ? esc2(o.ch) : 'Plaintext') + ' =', group: 4 }) + `<div class="cx-flex" style="margin-top:14px">${tiles(o.bits.slice(0, 4), { label: 'Left (L)', d0: 8 })}${tiles(o.bits.slice(4), { label: 'Right (R)', d0: 10 })}</div>` + tiles(o.key, { label: 'Key', t: 'key', cls: 'drop', d0: 14 }) });
          enc.forEach(e => {
            const ph = o.r > 1 ? `Encryption · Round ${e.r}` : 'Encryption';
            S.push({ ph, t: 'Take right', c: 'split', say: `Take the right half <b>${e.R}</b>. (The left half <b>${e.L}</b> waits.)`, h: tiles(e.L, { label: 'Left' }) + tiles(e.R, { label: 'Right → take', hl: [0, 1, 2, 3], d0: 3 }) });
            S.push({ ph, t: 'XOR with key', c: 'xor', say: `Right ⊕ key: <b>${e.R}</b> ⊕ <span class="k">${o.key}</span> = <span class="g">${e.F.t}</span>. The key is now mixed in.`, h: xorRows(e.R, o.key, 'right', 'key', 'result') });
            S.push({ ph, t: 'Swap middle bits', c: 'swapmid', say: `The 2nd and 3rd bits trade places: <b>${e.F.t}</b> → <span class="g">${e.F.s}</span>.`,
              h: tiles(e.F.t, { label: 'before', move: { 1: 35, 2: -35 }, hl: [1, 2] }) + tiles(e.F.s, { label: 'after', t: 'res', d0: 18 }) });
            S.push({ ph, t: 'XOR with left', c: 'xor', say: `Now ⊕ with the left half: <b>${e.F.s}</b> ⊕ <b>${e.L}</b> = <span class="g">${e.nr}</span>.`, h: xorRows(e.F.s, e.L, 'swapped', 'left', 'result') });
            S.push({ ph, t: `New left = old right, New right = ${e.nr}`, c: 'feistel', say: `New left = old right = <b>${e.R}</b>.  New right = <span class="g">${e.nr}</span>.`,
              h: `<div class="cx-flex">${tiles(e.L, { label: 'old left' })}${tiles(e.R, { label: 'old right' })}</div>${arrow(8, '⤵')}<div class="cx-flex">${tiles(e.R, { label: 'new left', d0: 10, t: 'res' })}${tiles(e.nr, { label: 'new right', d0: 14, t: 'res' })}</div>` });
          });
          S.push({ ph: 'Result', t: 'Ciphertext', c: 'key', say: `Ciphertext = <b>${C.slice(0, 4)} ${C.slice(4)}</b> (= ${parseInt(C, 2)}). Press <b>🔓 Decrypt</b> to get <b>${esc2(head)}</b> back.`,
            h: tiles(o.bits, { label: 'plaintext' }) + arrow(8, '🔒') + tiles(C, { label: 'ciphertext', t: 'res', group: 4, d0: 10 }) });
        } else {
          let nl = C.slice(0, 4), nr = C.slice(4);
          S.push({ ph: 'DES (Decryption)', t: `Ciphertext: L = ${nl}, R = ${nr}`, c: 'split', say: `Start from the ciphertext <b>${C}</b>: L = <b>${nl}</b>, R = <b>${nr}</b>. Same key <span class="k">${o.key}</span>.`,
            h: tiles(C, { label: 'ciphertext', group: 4 }) + `<div class="cx-flex" style="margin-top:12px">${tiles(nl, { label: 'L', d0: 8 })}${tiles(nr, { label: 'R', d0: 10 })}</div>` });
          for (let i = enc.length - 1; i >= 0; i--) {
            const e = enc[i], ph = o.r > 1 ? `Decryption · Round ${e.r}` : 'DES (Decryption)';
            const oldR = nl, F = f(oldR), oldL = X(F.s, nr);
            S.push({ ph, t: 'Recover right: old right = new left', c: 'feistel', say: `Old right = new left = <span class="g">${oldR}</span>.`, h: tiles(nl, { label: 'new left' }) + arrow(4, '⤵') + tiles(oldR, { label: 'old right', t: 'res', d0: 6 }) });
            S.push({ ph, t: 'Recover left: old right XOR with key', c: 'xor', say: `${oldR} ⊕ <span class="k">${o.key}</span> = <span class="g">${F.t}</span>.`, h: xorRows(oldR, o.key, 'old right', 'key', 'result') });
            S.push({ ph, t: 'Swap middle bits', c: 'swapmid', say: `${F.t} → <span class="g">${F.s}</span>.`, h: tiles(F.t, { label: 'before', move: { 1: 35, 2: -35 }, hl: [1, 2] }) + tiles(F.s, { label: 'after', t: 'res', d0: 18 }) });
            S.push({ ph, t: 'XOR with new right → old left', c: 'xor', say: `${F.s} ⊕ ${nr} = <span class="g">${oldL}</span> → this is the <b>old left</b>.`, h: xorRows(F.s, nr, 'swapped', 'new right', 'old left') });
            nl = oldL; nr = oldR;
          }
          const P = nl + nr, code = parseInt(P, 2), chr = String.fromCharCode(code);
          S.push({ ph: 'DES (Decryption)', t: 'Join old left + old right', c: 'split', say: `Old left ‖ old right = <b>${P}</b>.`, h: `<div class="cx-flex">${tiles(nl, { label: 'old left', t: 'res' })}${tiles(nr, { label: 'old right', t: 'res', d0: 4 })}</div>` + tiles(P, { label: '=', group: 4, d0: 9 }) });
          const terms = P.split('').map((b, i) => `${b}×2<sup>${7 - i}</sup>`).join(' + ');
          S.push({ ph: 'DES (Decryption)', t: `Binary to decimal = ${code} = ${esc2(chr)}`, c: 'bin2dec', say: `${sumOf(P)} → <b>${esc2(chr)}</b>. Recovered ✅`,
            h: lines([terms, sumOf(P).replace(/ \+ /g, ' + '), `<span class="cx-box">${code} = ${esc2(chr)}</span>`]) });
        }
        return S;
      }
    },

    aes: {
      name: 'AES', icon: '🧱', tag: 'Symmetric cipher on two characters (16 bits). The bits are broken into 4 nibbles in a 2×2 matrix, then mixed for 2 rounds with three round keys.',
      chips: ['ascii', 'place', 'nibble', 'matrix', 'roundkey', 'swaplast', 'swapbottom', 'mixcol', 'finalround', 'undo'],
      fields: [{ k: 'tx', l: 'Plaintext (2 letters or 16 bits)', v: 'HI', w: 1 }, { k: 'k0', l: 'Round key 0', v: '1010011010100110', w: 1 }, { k: 'k1', l: 'Round key 1', v: '0110101001101010', w: 1 }, { k: 'k2', l: 'Round key 2', v: '1010011010100110', w: 1 }],
      ops: [['enc', '🔒 Encrypt', 'e'], ['dec', '🔓 Decrypt', 'd']],
      parse(v) {
        const t = v.tx.trim(); let bits, txt = null;
        if (/^[01]{16}$/.test(t.replace(/\s/g, ''))) bits = t.replace(/\s/g, '');
        else if (t.length === 2 && t.charCodeAt(0) < 256 && t.charCodeAt(1) < 256) { bits = B8(t.charCodeAt(0)) + B8(t.charCodeAt(1)); txt = t; }
        else return 'Type two letters (e.g. HI) or 16 bits.';
        const K = [v.k0, v.k1, v.k2].map(x => x.replace(/\s/g, ''));
        if (K.some(k => !/^[01]{16}$/.test(k))) return 'Each round key must be 16 bits.';
        return { bits, txt, K };
      },
      build(o, op) {
        const nib = b => [b.slice(0, 4), b.slice(4, 8), b.slice(8, 12), b.slice(12)];
        const flat = N => N.join('');
        const sw = n => n[0] + n[1] + n[3] + n[2];
        const S = [], W = 102;
        const ark = (N, k, name, ph, und) => {
          const r = nib(X(flat(N), k));
          S.push({ ph, t: (und === true ? 'Undo ' : '') + 'Add Round key ' + name, c: 'roundkey',
            say: und ? `XOR with <span class="k">round key ${name}</span> again — the key is <b>removed</b>.` : `XOR the state with <span class="k">round key ${name}</span>. The key is now <b>added</b>.`,
            h: xorRows(flat(N), k, 'state (N0 N1 N2 N3)', 'round key ' + name, 'result') + `<div style="margin:10px 0 0 182px">${matrix(r, { d0: 26, cls: { 0: 'new', 1: 'new', 2: 'new', 3: 'new' } })}</div>` });
          return r;
        };
        const swapBits = (N, ph, t) => {
          const r = N.map(sw);
          S.push({ ph, t, c: 'swaplast', say: 'In every nibble the <b>last two bits</b> trade places.',
            h: `<div class="cx-flex"><div class="cx-col">${N.map((n, i) => tiles(n, { label: 'N' + i, move: { 2: 35, 3: -35 }, hl: [2, 3], d0: i })).join('')}</div>${arrow(10)}${matrix(r, { d0: 14, cls: { 0: 'new', 1: 'new', 2: 'new', 3: 'new' } })}</div>` });
          return r;
        };
        const swapBottom = (N, ph, t) => {
          const r = [N[0], N[3], N[2], N[1]];
          S.push({ ph, t, c: 'swapbottom', say: `The bottom row (<b>${N[1]}</b> and <b>${N[3]}</b>) changes places. The top row stays.`,
            h: `<div class="cx-flex">${matrix(N, { mv: { 1: [W, 0], 3: [-W, 0] }, cls: { 1: 'mv', 3: 'mv' } })}${arrow(14)}${matrix(r, { d0: 18, cls: { 1: 'new', 3: 'new' } })}</div>` });
          return r;
        };
        const mix = (N, ph, t, und) => {
          const r = [X(N[0], N[1]), N[1], X(N[2], N[3]), N[3]];
          S.push({ ph, t, c: 'mixcol', say: `In each column: <b>top = top ⊕ bottom</b>, bottom stays. ${und ? 'Doing it again gives the old top back.' : ''}`,
            h: `<div class="cx-flex">${matrix(N, { cls: { 0: 'hl', 2: 'hl' } })}<div class="cx-col">` +
              tiles(N[0], { label: 'col 1: top', d0: 6 }) + tiles(N[1], { label: '⊕ bottom', t: 'key', d0: 9 }) + tiles(r[0], { label: '= new top', t: 'res', d0: 13 }) +
              tiles(N[2], { label: 'col 2: top', d0: 18 }) + tiles(N[3], { label: '⊕ bottom', t: 'key', d0: 21 }) + tiles(r[2], { label: '= new top', t: 'res', d0: 25 }) +
              `</div>${matrix(r, { d0: 30, cls: { 0: 'new', 2: 'new' } })}</div>` });
          return r;
        };
        // encryption values (always needed: decryption starts from the ciphertext)
        let N = nib(o.bits);
        const e0 = nib(X(flat(N), o.K[0]));
        const e1 = (() => { let s = e0.map(sw); s = [s[0], s[3], s[2], s[1]]; s = [X(s[0], s[1]), s[1], X(s[2], s[3]), s[3]]; return nib(X(flat(s), o.K[1])); })();
        const C = (() => { let s = e1.map(sw); s = [s[0], s[3], s[2], s[1]]; return X(flat(s), o.K[2]); })();
        const name = o.txt ? esc2(o.txt) : 'Plaintext';
        if (op === 'enc') {
          if (o.txt) {
            S.push({ ph: 'Encryption', t: `${name} → ASCII → binary`, c: 'place', say: `${[...o.txt].map(c => `<b>${esc2(c)}</b> = ${c.charCodeAt(0)} = ${sumOf(B8(c.charCodeAt(0)))}`).join(';  ')}.`,
              h: placeTable([...o.txt]) + tiles(o.bits, { label: name + ' →', group: 8, d0: 10 }) });
          }
          S.push({ ph: 'Encryption', t: 'Break into nibbles', c: 'nibble', say: `16 bits → 4 nibbles of 4 bits: N0 = ${N[0]}, N1 = ${N[1]}, N2 = ${N[2]}, N3 = ${N[3]}.`,
            h: tiles(o.bits, { label: name, group: 4 }) + `<div class="cx-flex" style="margin-top:10px">${N.map((n, i) => `<div>${tiles(n, { label: 'N' + i + ' =', d0: 18 + i * 4 })}</div>`).join('')}</div>` });
          S.push({ ph: 'Encryption', t: 'Arrange in 2×2 Matrix', c: 'matrix', say: 'Column by column: N0, N1 in the first column; N2, N3 in the second.',
            h: `<div class="cx-flex">${matrix(['N0', 'N1', 'N2', 'N3'], { names: ['', '', '', ''], title: 'layout' })}${arrow(5)}${matrix(N, { d0: 7, title: 'state' })}</div>` });
          N = ark(N, o.K[0], '0', 'Encryption');
          N = swapBits(N, 'Round 1', 'Step 1: Swap last two bits');
          N = swapBottom(N, 'Round 1', 'Step 2: Swap bottom nibbles');
          N = mix(N, 'Round 1', 'Step 3: Mix columns');
          N = ark(N, o.K[1], '1', 'Round 1');
          N = swapBits(N, 'Round 2 (final round)', 'Step 1: Swap last two bits');
          N = swapBottom(N, 'Round 2 (final round)', 'Step 2: Swap bottom nibbles');
          S.push({ ph: 'Round 2 (final round)', t: 'Mix columns (no step)', c: 'finalround', say: 'The <b>final round has no Mix columns</b>. Go straight to the last round key.', h: `<div class="cx-flex">${matrix(N)}${arrow(5, '⏭')}${card('Mix columns', 'skipped', 'key', 3)}</div>` });
          N = ark(N, o.K[2], '2', 'Round 2 (final round)');
          S.push({ ph: 'Result', t: 'Ciphertext', c: 'key', say: `Ciphertext = <b>${C.match(/.{4}/g).join(' ')}</b>. Press <b>🔓 Decrypt</b> to get ${name} back.`, h: tiles(o.bits, { label: name, group: 4 }) + arrow(8, '🔒') + tiles(C, { label: 'ciphertext', group: 4, t: 'res', d0: 10 }) });
        } else {
          N = nib(C);
          S.push({ ph: 'Decryption AES', t: 'Ciphertext in the matrix', c: 'undo', say: 'Decryption undoes every step <b>in reverse order</b>, starting with the last round key.', h: tiles(C, { label: 'ciphertext', group: 4 }) + `<div style="margin:10px 0 0 182px">${matrix(N, { d0: 18 })}</div>` });
          N = ark(N, o.K[2], '2', 'Round 2 Decryption', true);
          N = swapBottom(N, 'Round 2 Decryption', 'Undo swap bottom nibbles');
          N = swapBits(N, 'Round 2 Decryption', 'Undo swap last 2 bits');
          N = ark(N, o.K[1], '1', 'Round 1 Decryption', true);
          N = mix(N, 'Round 1 Decryption', 'Mix XOR column', true);
          N = swapBottom(N, 'Round 1 Decryption', 'Swap bottom nibbles');
          N = swapBits(N, 'Round 1 Decryption', 'Swap last two bits');
          N = ark(N, o.K[0], '0', 'Round 1 Decryption', 'last');   /* notes call this step "Add Round key 0" */
          const P = flat(N), a = String.fromCharCode(parseInt(P.slice(0, 8), 2)), b = String.fromCharCode(parseInt(P.slice(8), 2));
          S.push({ ph: 'Decryption AES', t: `${esc2(a + b)} Recovered`, c: 'place', say: `${sumOf(P.slice(0, 8))} = <b>${esc2(a)}</b>,  ${sumOf(P.slice(8))} = <b>${esc2(b)}</b>. <b>${esc2(a + b)}</b> recovered ✅`,
            h: tiles(P, { label: 'plaintext bits', group: 8 }) + lines([`${P.slice(0, 8)} = ${sumOf(P.slice(0, 8))} = <span class="g">${esc2(a)}</span>`, `${P.slice(8)} = ${sumOf(P.slice(8))} = <span class="g">${esc2(b)}</span>`, `<span class="cx-box">${esc2(a + b)} Recovered</span>`], 4) });
        }
        return S;
      }
    },

    rsa: {
      name: 'RSA', icon: '🗝', tag: 'Asymmetric (public-key) cipher: encrypt with the PUBLIC key (e, n), decrypt with the PRIVATE key (d, n). Its safety comes from how hard it is to split n back into p × q.',
      chips: ['prime', 'n', 'totient', 'gcd', 'dkey', 'keys', 'mod', 'rsaenc', 'rsadec'],
      fields: [{ k: 'p', l: 'p (prime)', v: '3' }, { k: 'q', l: 'q (prime)', v: '11' }, { k: 'e', l: 'e', v: '3' }, { k: 'M', l: 'Plaintext M', v: '7' }],
      ops: [['keys', '🔑 Steps #1–#6 (keys)', 'k'], ['enc', '🔒 Encryption', 'e'], ['dec', '🔓 Decryption', 'd'], ['all', '▶ All steps', 'a']],
      parse(v) {
        const [p, q2, e, M] = [v.p, v.q, v.e, v.M].map(x => +x);
        if ([p, q2, e, M].some(x => !Number.isInteger(x) || x < 1)) return 'Use whole numbers.';
        if (!isPrime(p) || !isPrime(q2) || p === q2) return 'p and q must be two different prime numbers.';
        const n = p * q2, ph = (p - 1) * (q2 - 1);
        if (n > 5000) return 'Keep p × q under 5000 so the working fits on screen.';
        if (!(e > 1 && e < ph)) return `e must be between 1 and φ(n) = ${ph}.`;
        const g = (a, b) => (b ? g(b, a % b) : a);
        if (g(e, ph) !== 1) return `GCD(${e}, ${ph}) is not 1 — choose another e.`;
        if (M >= n) return `M must be smaller than n = ${n}.`;
        return { p, q: q2, e, M, n, ph };
      },
      build(o, op) {
        const S = [];
        let k = 0; while ((1 + k * o.ph) % o.e) k++;
        const d = (1 + k * o.ph) / o.e;
        const C = Number(BigInt(o.M) ** BigInt(o.e) % BigInt(o.n));
        const keySteps = () => {
          S.push({ ph: 'Key generation', t: 'Step #1: Choose two prime no.', c: 'prime', say: `p = <b>${o.p}</b> and q = <b>${o.q}</b>. Both are prime (only divisible by 1 and themselves).`,
            h: `<div class="cx-flex">${card('p', o.p, 'key', 0)}${card('q', o.q, 'key', 1)}</div>` + lines([`${o.p} → divisible only by 1 and ${o.p} ✓`, `${o.q} → divisible only by 1 and ${o.q} ✓`], 2) });
          S.push({ ph: 'Key generation', t: 'Step #2: Calculate n', c: 'n', say: `n = p × q = <b>${o.n}</b>.`, h: lines([{ t: 'n = p × q', c: 'big' }, `n = ${o.p} × ${o.q} = ${o.n}`, `<span class="cx-box">n = ${o.n}</span>`]) });
          S.push({ ph: 'Key generation', t: 'Step #3: Calculate Euler Totient function', c: 'totient', say: `φ(n) = (p − 1)(q − 1) = <b>${o.ph}</b>.`,
            h: lines([{ t: 'φ(n) = (p − 1)(q − 1)', c: 'big' }, `φ(n) = (${o.p} − 1)(${o.q} − 1)`, `φ(n) = (${o.p - 1})(${o.q - 1})`, `<span class="cx-box">φ(n) = ${o.ph}</span>`]) });
          const fe = factorLadder(o.e), fp = factorLadder(o.ph);
          S.push({ ph: 'Key generation', t: "Step #4: Choose value of 'e' such that 1 < e < φ(n)", c: 'gcd',
            say: `Note: (i) 1 < e < φ(n) → 1 < ${o.e} < ${o.ph} ✓   (ii) GCD(e, φ(n)) = 1. There is <b>no common factor</b>, so <span class="g">e = ${o.e}</span>.`,
            h: `<div class="cx-flex"><div>${lines([{ t: `e = ${o.e}`, c: 'cy' }])}${fe.html}</div><div>${lines([{ t: `φ(n) = ${o.ph}`, c: 'cy' }])}${fp.html}</div><div>` +
              lines([`e = ${o.e} = ${fe.f.join(' × ') || o.e} × 1`, `φ(n) = ${o.ph} = ${fp.f.join(' × ')} × 1`, 'common factor: none', `GCD = 1 → <span class="cx-box">e = ${o.e}</span>`], 4) + '</div></div>' });
          const rows = [], cls = [];
          for (let i = 0; i <= k; i++) { const top = 1 + i * o.ph, ok = top % o.e === 0; rows.push([i, `1 + ${i}·${o.ph} = ${top}`, `${top} / ${o.e}`, ok ? `${top / o.e} ✓ whole number` : `${(top / o.e).toFixed(2)} ✗ decimal`]); cls.push(ok ? 'ok' : 'no'); }
          S.push({ ph: 'Key generation', t: 'Step #5: Calculate private key (d)', c: 'dkey', say: `(e × d) mod φ(n) = 1. We make d = (1 + k·φ(n)) / e and try k = 0, 1, 2 … → <span class="g">d = ${d}</span>.`,
            h: lines([{ t: '(e × d) mod φ(n) = 1', c: 'big' }, `(${o.e} × d) mod ${o.ph} = 1`, '<span class="m">we have to make  d = (1 + k·φ(n)) / e,  k = 0, 1, 2, …</span>']) + table(['k', '1 + k·φ(n)', '÷ e', 'd'], rows, { d0: 4, cls }) +
              lines([`check: ${o.e} × ${d} mod ${o.ph} = ${o.e * d} mod ${o.ph} = 1 ✓`, `<span class="cx-box">d = ${d}</span>`], 5 + rows.length) });
          S.push({ ph: 'Key generation', t: 'Step #6: Generate both keys', c: 'keys', say: `Public key = (e, n) = <span class="g">(${o.e}, ${o.n})</span>.  Private key = (d, n) = <span class="k">(${d}, ${o.n})</span>.`,
            h: `<div class="cx-flex">${card('🔓 Public key = (e, n)', `(${o.e}, ${o.n})`, 'pub', 0)}${card('🔐 Private key = (d, n)', `(${d}, ${o.n})`, 'prv', 2)}</div>` + lines(['<span class="m">share the public key · keep the private key secret</span>'], 6) });
        };
        const power = (base, ex, name) => {
          const big = BigInt(base) ** BigInt(ex), N = BigInt(o.n);
          if (big.toString().length <= 22) {
            const ld = longDiv(big, N);
            return { h: lines([`${name} = (${base})<sup>${ex}</sup> mod (${o.n})`, `${name} = ${big} mod ${o.n}`]) + `<div style="margin:10px 0 0 40px">${ld.html}</div>`, v: Number(ld.r), note: `${big} mod ${o.n}` };
          }
          let x = 1; const rows = [];
          for (let i = 1; i <= ex; i++) { const nx = (x * base) % o.n; rows.push([i, `${x} × ${base} = ${x * base}`, `mod ${o.n} = ${nx}`]); x = nx; }
          const show = rows.length > 12 ? rows.slice(0, 5).concat([['…', '…', '…']], rows.slice(-5)) : rows;
          return { h: lines([`${name} = (${base})<sup>${ex}</sup> mod (${o.n})`, '<span class="m">the power is too big to write, so multiply one step at a time and take mod each time</span>']) + table(['step', 'multiply', 'mod n'], show, { d0: 2 }), v: x, note: 'step by step' };
        };
        const encSteps = () => {
          const pw = power(o.M, o.e, 'C');
          S.push({ ph: 'Encryption', t: 'C = Mᵉ mod n', c: 'rsaenc', say: `C = cipher-text, e = public key, M = plaintext = <b>${o.M}</b>, n = <b>${o.n}</b>.`,
            h: `<div class="cx-flex">${`<div class="cx-env" style="--d:0">✉ M = ${o.M}</div>`}${arrow(2, '+')}${card('🔓 public key', `(${o.e}, ${o.n})`, 'pub', 3)}</div>` + lines([{ t: 'C = M<sup>e</sup> mod n', c: 'big' }], 5) });
          S.push({ ph: 'Encryption', t: `C = ${pw.note}`, c: 'mod', say: `Long division: the remainder is the cipher-text → <span class="g">C = ${pw.v}</span>.`, h: pw.h + lines([`<span class="cx-box">C = ${pw.v}</span>`], 6) });
        };
        const decSteps = () => {
          const pw = power(C, d, 'M');
          S.push({ ph: 'Decryption', t: 'M = Cᵈ mod n', c: 'rsadec', say: `Only the owner of the private key d = <span class="k">${d}</span> can do this.`,
            h: `<div class="cx-flex"><div class="cx-env" style="--d:0">🔒 C = ${C}</div>${arrow(2, '+')}${card('🔐 private key', `(${d}, ${o.n})`, 'prv', 3)}</div>` + lines([{ t: 'M = C<sup>d</sup> mod n', c: 'big' }], 5) });
          S.push({ ph: 'Decryption', t: `M = ${pw.note}`, c: 'mod', say: `<span class="g">M = ${pw.v}</span> recovered successfully ✅`, h: pw.h + lines([`<span class="cx-box">M = ${pw.v}</span>  recovered successfully`], 6) });
        };
        if (op === 'keys' || op === 'all') keySteps();
        if (op === 'enc' || op === 'all') encSteps();
        if (op === 'dec' || op === 'all') decSteps();
        return S;
      }
    },

    ecc: {
      name: 'ECC (Elliptic Curve)', icon: '〰', tag: 'Asymmetric cipher built on the points of an elliptic curve y² = x³ + ax + b (mod p). Keys are made by adding a base point G to itself many times.',
      chips: ['curve', 'nonsing', 'points', 'base', 'scalar', 'double', 'add', 'inverse', 'ecenc', 'ecdec'],
      fields: [{ k: 'p', l: 'p (prime)', v: '11' }, { k: 'a', l: 'a', v: '1' }, { k: 'b', l: 'b', v: '6' }, { k: 'G', l: 'G (x,y)', v: '2,7' }, { k: 'nB', l: 'Private key nB', v: '7' }, { k: 'k', l: 'Random k', v: '3' }, { k: 'Pm', l: 'Message Pm (x,y)', v: '10,9' }],
      ops: [['keys', '🔑 Key generation', 'k'], ['enc', '🔒 Encryption', 'e'], ['dec', '🔓 Decryption', 'd'], ['all', '▶ All steps', 'a']],
      parse(v) {
        const p = +v.p, a = +v.a, b = +v.b, nB = +v.nB, k = +v.k;
        const pt = s => { const m = String(s).split(/[\s,()]+/).filter(Boolean).map(Number); return m.length === 2 && m.every(Number.isInteger) ? m : null; };
        const G = pt(v.G), Pm = pt(v.Pm);
        if (!isPrime(p) || p < 5 || p > 61) return 'p must be a prime between 5 and 61.';
        if (![a, b].every(Number.isInteger)) return 'a and b must be whole numbers.';
        if (md(4 * a ** 3 + 27 * b * b, p) === 0) return 'This curve is not valid (4a³ + 27b² mod p = 0).';
        const on = P => P && P[0] >= 0 && P[1] >= 0 && P[0] < p && P[1] < p && md(P[1] * P[1], p) === md(P[0] ** 3 + a * P[0] + b, p);
        if (!on(G)) return 'G is not a point on this curve.';
        if (!on(Pm)) return 'Pm is not a point on this curve.';
        if (!(nB >= 2 && nB <= 20 && k >= 2 && k <= 20)) return 'nB and k must be between 2 and 20.';
        return { c: { p, a: md(a, p), b: md(b, p) }, G, Pm, nB, k };
      },
      build(o, op) {
        const S = [], c = o.c, p = c.p;
        const mulStep = (n, P, name, ph, title, cc, sayExtra) => {
          const m = eMul(n, P, c), rows = m.rows.slice(1).map(r => [`${r[0]}${name}`, r[2].kind === 'double' ? `${name} + ${name}` : `${r[0] - 1}${name} + ${name}`, r[2].lam != null ? `λ = ${r[2].lam}` : (r[2].kind === 'inf' ? 'vertical → O' : '—'), ps(r[1])]);
          const path = m.rows.map(r => r[1]);
          S.push({ ph, t: title, c: cc, say: `${n}${name} = ${name} added ${n} times → <span class="g">${ps(m.R)}</span>. ${sayExtra || ''}`,
            h: `<div class="cx-flex"><div>${table(['point', 'how', 'slope', 'result'], rows.length > 9 ? rows.slice(0, 4).concat([['…', '…', '…', '…']], rows.slice(-4)) : rows, { d0: 1, cls: rows.map((_, i) => i === rows.length - 1 ? 'ok' : '') })}</div>` +
              graph(c, [{ P, col: '#22d3ee', lab: name, d: 1 }, { P: m.R, col: '#34d399', lab: `${n}${name}`, d: rows.length + 2 }], path) + '</div>' });
          return m;
        };
        const curveSteps = () => {
          const disc = 4 * c.a ** 3 + 27 * c.b * c.b;
          S.push({ ph: 'Setup', t: 'Choose the elliptic curve', c: 'curve', say: `y² = x³ + ${c.a}x + ${c.b} (mod ${p}). Check: 4a³ + 27b² mod p = <b>${md(disc, p)}</b> ≠ 0, so the curve is valid.`,
            h: `<div class="cx-flex"><div>${lines([{ t: 'y² = x³ + ax + b  (mod p)', c: 'big' }, `y² = x³ + ${c.a}x + ${c.b}  (mod ${p})`, '<span class="m">valid only if 4a³ + 27b² mod p ≠ 0</span>', `4·${c.a}³ + 27·${c.b}² = ${disc}`, `${disc} mod ${p} = ${md(disc, p)} ≠ 0 ✓`])}</div>${graph(c, [])}</div>` });
          const pts = curvePts(c), rows = [];
          for (let x = 0; x < p; x++) { const r = md(x ** 3 + c.a * x + c.b, p), ys = pts.filter(P => P[0] === x).map(P => P[1]); rows.push([x, `${x}³ + ${c.a}·${x} + ${c.b} mod ${p} = ${r}`, ys.length ? 'yes' : 'no', ys.length ? ys.map(y => `(${x},${y})`).join(' ') : '—']); }
          S.push({ ph: 'Setup', t: `Find all points on the curve (${pts.length} + O)`, c: 'points', say: `For each x, if x³ + ax + b mod p is a square, we get two points (x, y) and (x, p − y). There are <b>${pts.length}</b> points plus the point at infinity O.`,
            h: `<div class="cx-flex"><div>${table(['x', 'x³ + ax + b mod p', 'square?', 'points'], rows.length > 13 ? rows.filter(r => r[2] === 'yes').slice(0, 12) : rows, { d0: 0, cls: rows.map(r => r[2] === 'yes' ? 'ok' : 'no') })}</div>${graph(c, pts.map((P, i) => ({ P, col: '#22d3ee', lab: '', d: 2 + i * .4 })))}</div>` });
          S.push({ ph: 'Setup', t: `Choose the base point G = ${ps(o.G)}`, c: 'base', say: `Everyone agrees on the public point <b>G = ${ps(o.G)}</b>.`, h: `<div class="cx-flex"><div>${lines([`G = ${ps(o.G)}`, `check: ${o.G[1]}² mod ${p} = ${md(o.G[1] ** 2, p)}`, `${o.G[0]}³ + ${c.a}·${o.G[0]} + ${c.b} mod ${p} = ${md(o.G[0] ** 3 + c.a * o.G[0] + c.b, p)} ✓ on the curve`])}</div>${graph(c, [{ P: o.G, col: '#fbbf24', lab: 'G' }])}</div>` });
        };
        const keySteps = () => {
          S.push({ ph: 'Key generation', t: `Choose private key nB = ${o.nB}`, c: 'scalar', say: `The receiver keeps <span class="k">nB = ${o.nB}</span> secret. The public key will be PB = nB × G.`, h: `<div class="cx-flex">${card('🔐 private key nB', o.nB, 'prv', 0)}${arrow(2)}${lines([{ t: 'PB = nB × G = G + G + … + G', c: 'big' }], 3)}</div>` });
          const d2 = eAdd(o.G, o.G, c);
          S.push({ ph: 'Key generation', t: `2G = G + G (point doubling)`, c: 'double', say: `Doubling uses the tangent slope λ = (3x₁² + a)/(2y₁). Result <span class="g">2G = ${ps(d2.R)}</span>.`,
            h: `<div class="cx-flex"><div>${addLines(d2, c, 'G', 'G')}</div>${graph(c, [{ P: o.G, col: '#fbbf24', lab: 'G', d: 1 }, { P: d2.R, col: '#34d399', lab: '2G', d: 7 }], [o.G, d2.R])}</div>` });
          if (o.nB >= 3 && d2.R) {
            const a3 = eAdd(d2.R, o.G, c);
            if (a3.kind === 'add') S.push({ ph: 'Key generation', t: '3G = 2G + G (point addition)', c: 'add', say: `Two different points: λ = (y₂ − y₁)/(x₂ − x₁). Result <span class="g">3G = ${ps(a3.R)}</span>.`,
              h: `<div class="cx-flex"><div>${addLines(a3, c, '2G', 'G')}</div>${graph(c, [{ P: d2.R, col: '#22d3ee', lab: '2G', d: 1 }, { P: o.G, col: '#fbbf24', lab: 'G', d: 1 }, { P: a3.R, col: '#34d399', lab: '3G', d: 7 }], [d2.R, o.G, a3.R])}</div>` });
          }
          const m = mulStep(o.nB, o.G, 'G', 'Key generation', `Public key PB = ${o.nB} × G`, 'scalar', 'The same formulas, repeated.');
          S.push({ ph: 'Key generation', t: 'Generate both keys', c: 'scalar', say: `Public key <span class="g">PB = ${ps(m.R)}</span> (share it).  Private key <span class="k">nB = ${o.nB}</span> (keep it secret).`,
            h: `<div class="cx-flex">${card('🔓 Public key PB', ps(m.R), 'pub', 0)}${card('🔐 Private key nB', o.nB, 'prv', 2)}${graph(c, [{ P: o.G, col: '#fbbf24', lab: 'G' }, { P: m.R, col: '#34d399', lab: 'PB' }])}</div>` });
          return m.R;
        };
        const PB = eMul(o.nB, o.G, c).R;
        const C1 = eMul(o.k, o.G, c).R, kPB = eMul(o.k, PB, c).R;
        const C2s = eAdd(o.Pm, kPB, c);
        const encSteps = () => {
          S.push({ ph: 'Encryption', t: 'Message point and random k', c: 'ecenc', say: `The message is the point <b>Pm = ${ps(o.Pm)}</b>. The sender picks a random <span class="k">k = ${o.k}</span> and uses the receiver’s public key PB = ${ps(PB)}.`,
            h: `<div class="cx-flex"><div>${card('✉ message Pm', ps(o.Pm), 'key', 0)}<br>${card('random k', o.k, '', 1)}<br>${card('🔓 PB', ps(PB), 'pub', 2)}</div>${lines([{ t: 'Cm = { C1, C2 }', c: 'big' }, 'C1 = k × G', 'C2 = Pm + k × PB'], 3)}</div>` });
          mulStep(o.k, o.G, 'G', 'Encryption', `C1 = k × G = ${o.k}G`, 'scalar');
          mulStep(o.k, PB, 'PB', 'Encryption', `k × PB = ${o.k}PB`, 'scalar');
          if (C2s.kind === 'add' || C2s.kind === 'double') S.push({ ph: 'Encryption', t: 'C2 = Pm + k × PB', c: 'add', say: `Add the message point and kPB → <span class="g">C2 = ${ps(C2s.R)}</span>.`,
            h: `<div class="cx-flex"><div>${addLines(C2s, c, 'Pm', 'kPB')}</div>${graph(c, [{ P: o.Pm, col: '#fbbf24', lab: 'Pm', d: 1 }, { P: kPB, col: '#22d3ee', lab: 'kPB', d: 1 }, { P: C2s.R, col: '#34d399', lab: 'C2', d: 7 }], [o.Pm, kPB, C2s.R])}</div>` });
          S.push({ ph: 'Encryption', t: 'Ciphertext Cm = { C1, C2 }', c: 'ecenc', say: `Send <b>Cm = { ${ps(C1)}, ${ps(C2s.R)} }</b>.`, h: `<div class="cx-flex">${card('C1', ps(C1), 'pub', 0)}${card('C2', ps(C2s.R), 'pub', 1)}${graph(c, [{ P: C1, col: '#34d399', lab: 'C1' }, { P: C2s.R, col: '#34d399', lab: 'C2' }])}</div>` });
        };
        const decSteps = () => {
          const m = eMul(o.nB, C1, c).R;
          mulStep(o.nB, C1, 'C1', 'Decryption', `nB × C1 = ${o.nB} × C1`, 'ecdec', `It equals k × PB = ${ps(kPB)} ✓`);
          if (!m) { S.push({ ph: 'Decryption', t: 'nB × C1 = O', c: 'ecdec', say: 'nB × C1 is the point at infinity, so Pm = C2.', h: lines([`Pm = C2 = ${ps(C2s.R)}`]) }); return; }
          const neg = [m[0], md(-m[1], p)];
          S.push({ ph: 'Decryption', t: 'Negative point −(nB × C1)', c: 'ecdec', say: `To subtract, add the negative point: −(x, y) = (x, −y mod p) = <span class="k">${ps(neg)}</span>.`,
            h: lines([{ t: 'Pm = C2 − nB × C1', c: 'big' }, `−${ps(m)} = (${m[0]}, −${m[1]} mod ${p}) = ${ps(neg)}`]) });
          const r = eAdd(C2s.R, neg, c);
          if (r.kind === 'add' || r.kind === 'double') S.push({ ph: 'Decryption', t: 'Pm = C2 + (−nB × C1)', c: 'add', say: `<span class="g">Pm = ${ps(r.R)}</span> recovered successfully ✅`,
            h: `<div class="cx-flex"><div>${addLines(r, c, 'C2', '−nB·C1')}</div>${graph(c, [{ P: C2s.R, col: '#22d3ee', lab: 'C2', d: 1 }, { P: neg, col: '#f472b6', lab: '−nB·C1', d: 1 }, { P: r.R, col: '#34d399', lab: 'Pm', d: 7 }], [C2s.R, neg, r.R])}</div>` });
        };
        if (op === 'keys' || op === 'all') { curveSteps(); keySteps(); }
        if (op === 'enc' || op === 'all') encSteps();
        if (op === 'dec' || op === 'all') decSteps();
        return S;
      }
    }
  };

  /* ---------------- UI ---------------- */
  function concept(key) {
    const c = CONCEPT[key]; if (!c) return;
    const box = q('#cxConcept');
    box.innerHTML = `<h4><span>📖 ${c[0]}</span><button title="Close">✕</button></h4>${c[1]}${c[2] ? `<div class="ex">${esc2(c[2])}</div>` : ''}`;
    box.querySelector('button').onclick = () => { box.classList.remove('open'); document.querySelectorAll('.cx-chip').forEach(x => x.classList.remove('on')); setTimeout(autosize, 60); };
    box.classList.remove('open'); void box.offsetWidth; box.classList.add('open');
    document.querySelectorAll('.cx-chip').forEach(x => x.classList.toggle('on', x.dataset.c === key));
    setTimeout(autosize, 60);
  }
  function show(i) {
    if (!steps.length) return;
    si = Math.max(0, Math.min(i, steps.length - 1));
    const s = steps[si], sc = q('#cxScene');
    q('#cxTag').textContent = s.ph;
    q('#cxStepTitle').innerHTML = s.t;
    q('#cxWhy').style.display = s.c ? '' : 'none';
    q('#cxWhy').textContent = s.c ? `ℹ What is “${CONCEPT[s.c][0]}”?` : '';
    q('#cxWhy').onclick = () => concept(s.c);
    sc.style.setProperty('--k', (1 / parseFloat(q('#cxSpd').value)).toFixed(3));
    sc.innerHTML = s.h;
    q('#cxSay').innerHTML = s.say;
    q('#cxProg').style.width = (steps.length > 1 ? si / (steps.length - 1) * 100 : 100) + '%';
    q('#cxCnt').textContent = `${si + 1} / ${steps.length}`;
    document.querySelectorAll('.cx-st').forEach((b, j) => { b.classList.toggle('on', j === si); b.classList.toggle('done', j < si); });
    const on = document.querySelector('.cx-st.on'); if (on) on.scrollIntoView({ block: 'nearest' });
    setTimeout(autosize, 80); setTimeout(autosize, 1800);
  }
  function stopP() { clearInterval(timer); timer = null; q('#cxPlay').textContent = '▶'; }
  function playP() {
    stopP(); if (si >= steps.length - 1) return;
    q('#cxPlay').textContent = '⏸';
    timer = setInterval(() => { if (si >= steps.length - 1) return stopP(); show(si + 1); }, 4200 / parseFloat(q('#cxSpd').value));
  }
  function run(op) {
    const L = LIB[id], vals = {};
    L.fields.forEach(f => { vals[f.k] = q('#cxf_' + f.k).value; });
    const o = L.parse(vals);
    q('#cxErr').textContent = typeof o === 'string' ? o : '';
    if (typeof o === 'string') return;
    steps = L.build(o, op);
    let last = '', h = '';
    steps.forEach((s, j) => { if (s.ph !== last) { h += `<div class="cx-ph">${s.ph}</div>`; last = s.ph; } h += `<button class="cx-st" data-i="${j}"><i>${j + 1}</i><span>${s.t}</span></button>`; });
    q('#cxSteps').innerHTML = h;
    document.querySelectorAll('.cx-st').forEach(b => b.onclick = () => { stopP(); show(+b.dataset.i); });
    show(0); playP();
  }
  function open(key) {
    stopP(); id = key; steps = []; const L = LIB[key];
    q('#cxIc').textContent = L.icon; q('#cxName').textContent = L.name; q('#cxDesc').textContent = L.tag;
    q('#cxChips').innerHTML = '<span style="font:800 11px Plus Jakarta Sans,sans-serif;color:#64748b;align-self:center">CONCEPTS:</span>' + L.chips.map(c => `<button class="cx-chip" data-c="${c}">${CONCEPT[c][0]}</button>`).join('');
    document.querySelectorAll('.cx-chip').forEach(b => b.onclick = () => concept(b.dataset.c));
    q('#cxFields').innerHTML = L.fields.map(f => `<div class="f ${f.w ? 'w' : ''}"><label>${f.l}</label><input id="cxf_${f.k}" value="${esc2(f.v)}"></div>`).join('');
    q('#cxOps').innerHTML = L.ops.map(o => `<button class="cx-b ${o[2]}" data-op="${o[0]}">${o[1]}</button>`).join('') + '<button class="cx-b m" data-op="ex">↺ Example</button>';
    document.querySelectorAll('#cxOps .cx-b').forEach(b => b.onclick = () => {
      if (b.dataset.op === 'ex') { L.fields.forEach(f => { q('#cxf_' + f.k).value = f.v; }); q('#cxErr').textContent = ''; return; }
      run(b.dataset.op);
    });
    q('#cxConcept').classList.remove('open');
    run(L.ops[0][0]);
  }
  function init() {
    q('#cxPlay').onclick = () => { if (timer) stopP(); else { if (si >= steps.length - 1) show(0); playP(); } };
    q('#cxNext').onclick = () => { stopP(); show(si + 1); };
    q('#cxPrev').onclick = () => { stopP(); show(si - 1); };
    q('#cxRe').onclick = () => show(si);
    q('#cxSpd').oninput = () => { if (timer) playP(); };
  }
  return { open, init, stop: stopP, LIB, CONCEPT, _steps: () => steps, show };
})();

/* crypto items open the separate CX engine (see select()) */
[['des', 'DES', '🔒'], ['aes', 'AES', '🧱'], ['rsa', 'RSA', '🗝'], ['ecc', 'ECC', '〰']].forEach(([k, n, ic]) => { S[k] = { name: n, icon: ic, crypto: true }; });
CX.init();

select('array');

</script>
</body></html>
'''


def get_ds_lab_html():
    return DS_LAB_HTML
