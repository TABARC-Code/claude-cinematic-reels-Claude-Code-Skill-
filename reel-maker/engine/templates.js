// Ready-made scenes. auto([{text:'Pick *one* thing.', layout:'high', img:'line1'}, ...]) builds the whole reel, one scene per voice line.
// layout: high | middle | low. The *starred* word is the huge one. Colours come from PALETTE (scripts/palette.py).
const SPOTS={high:{y:.32},middle:{y:.48,plain:1},low:{y:.68}};
const rows=(toks,max)=>toks.reduce((r,t)=>{const l=r[r.length-1];if(l&&(l.map(x=>x[0]).join(' ')+' '+t[0]).length<=max)l.push(t);else r.push([t]);return r},[]);
function auto(lines){
 if(!window.PALETTE)throw 'No colours saved yet: run palette.py use <reel> <name>';
 const P=window.PALETTE.scenes,n=lines.length,END=lineEnd(n)+1.2;
 lines.forEach((line,i)=>{
  const k=i+1,raw=line.text.split(/\s+/).filter(Boolean),star=raw.findIndex(t=>t.includes('*')),hi=star<0?raw.length-1:star;
  const toks=times(k,raw.map(t=>t.replace(/\*/g,''))),p=P[i%P.length],spot=SPOTS[line.layout]||SPOTS.high;
  const t0=i?L[k]-.2:0,t1=i<n-1?L[k+1]-.4:END+1;
  use(scene(t0,t1,{g0:p.g0,g1:p.g1,cam:[[t0-.3,0,50,1.12,0],[t0+1.3,0,0,1,0],[t1,0,-12,1.04,0]]}));
  const short=Math.min(W,H),fs=Math.round(short*.075),big=Math.round(Math.min(short*.26,(W-160)/(Math.max(3,toks[hi][0].length)*.42)));
  const before=rows(toks.slice(0,hi),18),after=rows(toks.slice(hi+1),18),step=fs*1.3;
  const tall=before.length*step+big*1.05+after.length*step+fs,pad=H*.04;
  let y=Math.max(pad,Math.min(H-pad-tall,H*spot.y-tall/2))+fs;const first=y;
  const row=r=>{text(r,{x:CX,y,fs,col:p.ink});y+=step};
  before.forEach(row);y+=big*.78-fs*.4;
  text([toks[hi]],{x:CX,y,fs:big,cls:'i',col:p.accent,d:.7,ord:4,z:-.3});const under=y+big*.22;y+=big*.27+fs;
  after.forEach(row);
  // the picture or ball goes in the biggest empty band, above or below the words, and only if it fits there
  const tw=toks[hi][1],top=first-fs,bottom=Math.max(y-step+fs*.4,under+big*.1),above=top>H-bottom,room=(above?top:H-bottom)-pad*1.5;
  const d=Math.min(short*(line.img?.6:.46),room),mid=above?top-pad*.5-d/2:bottom+pad*.5+d/2;
  const show=i?t0+.1:-9;                               // there from the first frame, so a reel never opens blank
  if(d>=short*.16){
   if(line.img)img(line.img,{x:CX,y:mid,w:d,t:show,ord:10,z:.1,pop:.85,drift:0,fn:(T,o)=>{o.w=Math.min(o.w,d*o.tx.w/o.tx.h)}});   // tall cut-outs are narrowed to fit
   else if(!spot.plain)disc(window.PALETTE.light,window.PALETTE.accent,{x:CX,y:mid,w:d,t:show,z:.1,ord:10,pop:.85,drift:0});
  }
  if(spot.plain&&!after.length)rule(window.PALETTE.accent,CX,under,W*.46,tw+.2);
  if(i)fx('whoosh',t0);fx('pop',toks[0][1]);fx('click',tw);
 });
 start(END)}
