# Re-skin the kit's inflation demo into a Money Psychology reel: brand colours, euro data, own captions, time warp.
import json, re, sys
src, dst, srt = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(src, encoding='utf-8').read()
# captions from the narration's SRT
cues = []
for blk in open(srt).read().strip().split('\n\n'):
    l = blk.split('\n'); a, b = l[1].split(' --> ')
    ts = lambda x: int(x[:2])*3600 + int(x[3:5])*60 + float(x[6:].replace(',', '.'))
    cues.append([round(ts(a), 2), round(ts(b), 2), ' '.join(l[2:])])
L = cues[-1][1] + 1.2
e = [c[1] for c in cues]
# demo-time knots: basket | empties | coin | (skip shrinkflation) | chart
knots = [[0, 0], [e[0] + .1, 3.4], [e[1] + .1, 7.4], [e[2] + .1, 10.79], [e[2] + .11, 18.8], [L, 24]]
def rep(a, b, count=1):
    global s
    assert a in s, a[:60]
    s = s.replace(a, b, count)
# 1. data: hypothetical 3 % a year for 10 years, index 100 -> 134.4
s = re.sub(r'const CPI = \[[^\]]*\];', 'const CPI = Array.from({ length: 11 }, (_, i) => 100 * 1.03 ** i);  // prices +3 % a year (illustrative)', s, flags=re.S)
# 2. brand palette and type: navy/cream/gold, serif headlines (not the reference's black + yellow condensed)
rep('const black = "#101116", yellow = "#ffcf36", cream = "#fff6de", red = "#c42021";',
    'const black = "#1f2a44", yellow = "#e2a33a", cream = "#f6efe0", red = "#c8452d";')
rep("""const display = '"DIN Condensed", Impact, "Arial Narrow", "DejaVu Sans", sans-serif';""",
    """const display = 'Georgia, "DejaVu Serif", serif';""")
# 3. words and numbers
rep('[["THE $100",549,116],["INFLATION TEST",867,207]]', '[["CASH IN A DRAWER",745,116],["€1,000",630,207]]')
rep('later?"JANUARY 2026":"JANUARY 1995"', 'later?"YEAR 10":"YEAR 0"')
rep('["$100",p?630:627,p?205:257]', '["€1,000",p?630:627,p?205:257]')
rep('label("U.S. CPI-U   /   "+(later?CPI.at(-1):CPI[0]),cx,cy,541,p?44:40,cream);',
    'label("PRICE INDEX   /   "+(later?CPI.at(-1):CPI[0]).toFixed(1),cx,cy,541,p?44:40,cream);')
rep('[["IN 1995 DOLLARS",p?745:689,111],["$"+value.toFixed(2),p?804:734,p?214:244]]',
    '[["IN TODAY\'S MONEY",p?745:689,111],["€"+Math.round(value*10),p?804:734,p?214:244]]')
rep('label("$100  ×  150.3  ÷  325.252",cx,cy,578,p?45:41,cream);', 'label("€1,000  ÷  1.03^10",cx,cy,578,p?45:41,cream);')
rep('label("U.S. CPI-U   /   JAN 1995 = 100",', 'label("WHAT €100 BUYS   /   PRICES +3% A YEAR",')
rep('for(const i of [0,15,31]) {', 'for(const i of [0,5,10]) {')
rep('label(String(1995+i),X(i)', 'label("Y"+i,X(i)')
rep('label(String(1995+jan),endX', 'label("Y"+jan,endX')
rep('[[top,"CPI HEDGE","100",black],[cashY,"CASH",real[jan].toFixed(2),red]]', '[[top,"KEEPS PACE","100",black],[cashY,"CASH",real[jan].toFixed(1),red]]')
# 4. a euro on the coin in place of the dollar
i0 = s.index('const die = new THREE.Shape();'); i1 = s.index('die.closePath();') + len('die.closePath();')
s = s[:i0] + '''const die = new THREE.Shape();                       // a euro sign: an open C and two bars
die.absarc(.08, 0, .92, .72, TAU - .72, false);
die.absarc(.08, 0, .6, TAU - .78, .78, true);
die.closePath();
const bar = (y) => { const b = new THREE.Shape(); b.moveTo(-1.02, y); b.lineTo(.36, y); b.lineTo(.30, y + .17); b.lineTo(-.96, y + .17); b.closePath(); return b; };''' + s[i1:]
rep('mesh(coin,new THREE.ExtrudeGeometry(die,', 'mesh(coin,new THREE.ExtrudeGeometry([die, bar(.1), bar(-.27)],')
rep('box(coin,bright,0,0,.2,.138,2.74,.095);', '')   # the dollar's vertical stroke
# 5. captions: ours, real time, cream chip with navy text, inside the Reel safe zone
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chunks import chunks
cap = chunks(cues, 40)
s = re.sub(r'const captions = \[.*?\]\.map\(\(\[start, end, text\]\) => \(\{ start, end, text \}\)\);',
           'const captions = ' + json.dumps(cap) + '.map(([start, end, text]) => ({ start, end, text }));', s, flags=re.S)
rep('id: "inflation-basket-shrink", title: shots[0][1], duration: 24,', 'id: "money-inflation-drawer", title: "Cash in a drawer", duration: ' + str(round(L, 2)) + ',')
s = re.sub(r'captions, events: \[.*?\]\.map\(\(\[t, sfx\]\) => \(\{ t, sfx \}\)\)', 'captions, events: []', s, flags=re.S)
rep('st.meta.bgm = "docu_drone";', '')
rep('torn((W-w)/2,y-39,w,78,"#0a0909f5",89,.41);\n    label(cue.text,W/2,y,w-52,size,cream,"center","caption");',
    'torn((W-w)/2,y-39,w,78,"#f6efe0f2",89,.41);\n    label(cue.text,W/2,y,w-52,size,black,"center","caption");')
rep('const size=p?43:42, y=safe.bottom-(p?49:41);', 'const size=p?43:42, y=p?(warp(t)>=18.8?562:1400):safe.bottom-41;')
# long captions wrap: split at the middle word when too wide
rep("const cue=captions.find(c=>t>=c.start && t<c.end);", "const cue=captions.find(c=>t>=c.start && t<c.end);  // real time")
# 6. time warp: real narration time -> the demo's shot clock (the shrinkflation shots are skipped)
rep('st.start(t=>{', 'const KNOTS = ' + json.dumps(knots) + ''';
const warp = (r) => { for (let i = 1; i < KNOTS.length; i++) { const [a, A] = KNOTS[i - 1], [b, B] = KNOTS[i]; if (r <= b) return A + (B - A) * clamp((r - a) / Math.max(1e-6, b - a)); } return 24; };
st.start(real=>{
  const t = warp(real);''')
rep('const u=age/((shots[shot+1]?.[0] ?? st.meta.duration)-shots[shot][0]);', 'const u=age/((shots[shot+1]?.[0] ?? 24)-shots[shot][0]);')
rep('  finish(t);\n});', '  finish(real);\n});')
open(dst, 'w', encoding='utf-8').write(s)
print('duration', round(L, 2), 'knots', knots)
