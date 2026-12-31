// node tests/test.js   no dependencies beyond node, python3 and unzip
const assert=require('assert'),fs=require('fs'),vm=require('vm'),path=require('path'),os=require('os'),{execFileSync}=require('child_process');
const root=path.join(__dirname,'..'),read=f=>fs.readFileSync(path.join(root,f),'utf8');let failed=0;
const test=(name,fn)=>{try{fn();console.log('ok   ',name)}catch(e){failed++;console.log('FAIL ',name,'-',String(e.message||e).split('\n')[0])}};

// words.py decides what the voice said, kit.js decides what goes on screen. They must agree.
const pyClean=lines=>JSON.parse(execFileSync('python3',['-I','-c',
 `import re,sys,json\nsrc=open(sys.argv[1],encoding='utf8').read();ns={'re':re}\nexec(src[src.index('ONES ='):src.index('# end of helpers')],ns)\nprint(json.dumps([ns['clean'](l).split() for l in json.load(sys.stdin)]))`,
 path.join(root,'reel-maker/scripts/words.py')],{input:JSON.stringify(lines),maxBuffer:1<<26}));
const kit=WORDS=>{const c={window:{WORDS},text:ws=>ws};vm.createContext(c);vm.runInContext(read('reel-maker/engine/kit.js')+'\nglobalThis.api={say,w,L}',c);return c.api};
const LINES=['don’t stop','a blue-purple sky','take 5 minutes','wait 25 seconds, then 2,000 more','the 5th time','stop - just stop','e.g. café','so so good'];
pyClean(LINES).forEach((spoken,i)=>test(`caption matches voice: ${LINES[i]}`,()=>{
 const{say,L}=kit({1:{d:9,w:spoken.map((q,j)=>[q,j])}}),shown=say(1,LINES[i],{});
 assert.deepStrictEqual(Array.from(shown,q=>q[0]),LINES[i].split(' '));
 let j=0;for(const[word,t]of shown){const n=pyClean([word])[0].length;assert.strictEqual(+(t-L[1]).toFixed(3),n?j:Math.max(0,j-1),word);j+=n}}));
test('a comma inside a number is not two numbers',()=>assert.deepStrictEqual(pyClean(['2,000 and 1,250,000'])[0].join(' '),'two thousand and one two five zero zero zero zero'));
test('numbers are spelled the same in both, 0 to 1,000,001',()=>{
 const ns=[...Array(1200).keys(),1999,2000,10001,99999,100000,123456,999999,1000000,1000001].map(String),py=pyClean(ns),{w}=kit({});
 const c={window:{}};vm.createContext(c);vm.runInContext(read('reel-maker/engine/kit.js')+'\nglobalThis.s=spoken',c);
 ns.forEach((n,i)=>assert.deepStrictEqual([...c.s(n)],py[i],n))});
const said={'the 5th time':'the fifth time','1st 2nd 3rd 12th 20th 101st':'first second third twelfth twentieth one hundred first','2.5 times':'two point five times','50% off':'fifty percent off','£5 or $1':'five pounds or one dollar','just £2.50':'just two pounds fifty','only €12.5':'only twelve point five'};
pyClean(Object.keys(said)).forEach((got,i)=>{const line=Object.keys(said)[i];
 test(`reads aloud as: ${line}`,()=>assert.strictEqual(got.join(' '),said[line]));
 test(`screen matches voice: ${line}`,()=>{const{say}=kit({1:{d:9,w:got.map((q,j)=>[q,j])}});say(1,line,{})})});

const reel=files=>{const d=fs.mkdtempSync(path.join(os.tmpdir(),'reel-'));fs.mkdirSync(path.join(d,'out'));for(const[f,v]of Object.entries(files))fs.writeFileSync(path.join(d,f),v);return d};
const py=(s,d)=>{try{return{code:0,out:execFileSync('python3',['-I',path.join(root,'reel-maker/scripts',s),d],{encoding:'utf8',stdio:'pipe'})}}catch(e){return{code:e.status,out:e.stdout+e.stderr}}};
const good=['You open one tab and then nine more.','Each one asks for a bit of you.','By noon you have finished none of them.','Your head is not built to juggle that.','Pick one thing and put the rest away.','Then close the lid on everything else.','Start small today.'].join('\n');
test('lint passes a good script',()=>{const r=py('lint.py',reel({'script.txt':good}));assert.strictEqual(r.code,0,r.out)});
test('lint names the line and the problem',()=>{const r=py('lint.py',reel({'script.txt':'In 2026 we did it & more.\none two three four five six seven eight nine ten eleven twelve'}));assert.strictEqual(r.code,1,r.out);for(const x of[/line 1.*2026/,/line 1.*&/,/line 2.*12 words/,/seconds/])assert.match(r.out,x)});
test('captions are written as SubRip with the reel timings',()=>{const d=reel({'script.txt':'Pick one thing.\n\nPut it away, don’t wait.\n','words.js':'window.WORDS={"1":{"d":2.4,"w":[]},"2":{"d":61.5,"w":[]}};\n','out/info.json':JSON.stringify({LINES:[0,.3,3.05]})});
 const r=py('captions.py',d);assert.strictEqual(r.code,0,r.out);assert.strictEqual(fs.readFileSync(path.join(d,'out/captions.srt'),'utf8'),'1\n00:00:00,300 --> 00:00:02,700\nPick one thing.\n\n2\n00:00:03,050 --> 00:01:04,550\nPut it away, don’t wait.\n\n')});
test('a word the voice never said still throws',()=>assert.throws(()=>kit({1:{d:1,w:[['yes',0]]}}).say(1,'no',{})));
test('plugin manifest is present and named after the skill',()=>assert.strictEqual(JSON.parse(read('reel-maker/.claude-plugin/plugin.json')).name,'reel-maker'));
test('downloaded model is checked against a fixed hash',()=>assert.match(read('reel-maker/scripts/cutout.py'),/sha256[\s\S]*[0-9a-f]{64}|[0-9a-f]{64}[\s\S]*sha256/));
test('setup installs only the pinned versions',()=>{const s=read('reel-maker/scripts/setup.sh');assert.match(s,/-r "\$S\/requirements\.txt"/);assert.match(s,/playwright@\d/);
 for(const l of read('reel-maker/scripts/requirements.txt').split('\n').filter(l=>l&&l[0]!=='#'))assert.match(l,/^[\w-]+==[\d.]+(;|$)/,l)});
const colour=code=>JSON.parse(execFileSync('python3',['-I','-c',`import sys,json\nsys.path.insert(0,sys.argv[1])\nfrom palette import *\n${code}`,path.join(root,'reel-maker/scripts')],{encoding:'utf8'}));
test('every ready-made set has readable text on dark and light, and somewhere for the accent',()=>{
 for(const[name,s]of Object.entries(colour('print(json.dumps({k:[dict(x,c=min(contrast(x["ink"],x["g0"]),contrast(x["ink"],x["g1"]))) for x in scenes(p)] for k,p in PALETTES.items()}))'))){
  assert(['dark','light'].every(n=>s.some(x=>x.name===n)),name);assert(s.every(x=>x.c>=4.5),name);assert(s.some(x=>x.accent!==x.ink),name+' never shows its accent')}});
test('any one to four colours still give readable scenes',()=>assert.strictEqual(colour(`import random,itertools\nr=random.Random(1);bad=0\nfor _ in range(3000):\n s=scenes(from_colours(['#%06X'%r.randrange(1<<24) for _ in range(r.randint(1,4))]))\n bad+=len([x for x in s if min(contrast(x['ink'],x['g0']),contrast(x['ink'],x['g1']))<4.5 or (x['accent']!=x['ink'] and min(contrast(x['accent'],x['g0']),contrast(x['accent'],x['g1']))<3)])+(len(s)<2)\nprint(bad)`),0));
test('the topic steers the suggestion',()=>assert.strictEqual(colour("print(json.dumps(suggest(['fresh','coffee'])[0]))"),'espresso-tangerine'));
test('saving colours keeps the other settings and does not pile up',()=>{const d=reel({'settings.js':'window.SIZE={W:1080,H:1920};\n'}),run=(...a)=>execFileSync('python3',['-I',path.join(root,'reel-maker/scripts/palette.py'),'use',d,...a],{stdio:'pipe'});
 run('ink-signal');run('#FC75B4');const s=fs.readFileSync(path.join(d,'settings.js'),'utf8');assert.match(s,/window\.SIZE/);assert.strictEqual(s.match(/PALETTE/g).length,1);assert.match(s,/"accent": "#FC75B4"/);assert.throws(()=>run('pink'));assert.throws(()=>run('#12'))});
const run=(script,d,...a)=>{try{return{code:0,out:execFileSync('python3',['-I',path.join(root,'reel-maker/scripts',script),d,...a],{encoding:'utf8',stdio:'pipe'})}}catch(e){return{code:e.status,out:e.stdout+e.stderr}}};
const lintOf=(line,sources)=>run('lint.py',reel(Object.assign({'script.txt':line},sources?{'sources.txt':sources}:{}))).out;
test('lint catches writing that sounds like a machine',()=>{for(const l of['It is not just a list, it is a habit.','Your inbox — the thief.','Let us delve into focus.',"Let's dive in.",'Here’s the thing about sleep.'])assert.match(lintOf(l),/sounds machine-written/,l);assert.doesNotMatch(lintOf('Close the laptop and go outside.'),/machine/)});
test('lint wants a source for a factual claim',()=>{for(const l of['Studies show breaks help.','You lose 40% of your day.','Most people never finish.'])assert.match(lintOf(l),/line 1: .*source/,l);
 assert.doesNotMatch(lintOf('Studies show breaks help.','1 | Breaks help | Jane Doe, Journal | https://example.org/x | 2026-12-31\n'),/source/);assert.doesNotMatch(lintOf('Most people never finish.','1 | own view\n'),/source/);
 assert.match(lintOf('Studies show breaks help.','1 | Breaks help | a blog\n'),/source/)});
const post={'script.txt':'Single tasking beats a busy day.','post.txt':'search: single tasking\ntitle: Single tasking for a calmer day\ncaption: Single tasking, the simple way. Pick one job and shut the rest.\nhashtags: #focus #productivity #deepwork\nalt: Words and a marble ball on a yellow background.\n'};
test('a complete post kit passes',()=>{const r=run('post.py',reel(post));assert.strictEqual(r.code,0,r.out)});
test('post check names every gap',()=>{const r=run('post.py',reel({'script.txt':'Do one job.','post.txt':'search: single tasking\ntitle: Focus\ncaption: Let us delve in.\nhashtags: #a\n'}));assert.strictEqual(r.code,1,r.out);for(const x of[/script/,/title/,/caption/,/hashtags/,/alt/,/machine/])assert.match(r.out,x)});
test('draft writes one scene per line, stars a word, and never clobbers real work',()=>{const d=reel({'script.txt':'Open one tab.\nThen *close* the rest.\n','settings.js':'window.SIZE={W:1080,H:1920};\n'});
 let r=run('draft.py',d);assert.strictEqual(r.code,0,r.out);const js=fs.readFileSync(path.join(d,'reel.js'),'utf8');assert.strictEqual((js.match(/"text"/g)||[]).length,2);assert.match(js,/\*close\*/);assert.match(js,/Open one \*tab\.\*|\*Open\*/);
 assert.match(fs.readFileSync(path.join(d,'words.js'),'utf8'),/^\/\/ estimated/);assert.match(fs.readFileSync(path.join(d,'settings.js'),'utf8'),/PALETTE/);
 fs.writeFileSync(path.join(d,'words.js'),'window.WORDS={"1":{}};\n');r=run('draft.py',d);assert.strictEqual(r.code,1);assert.match(r.out,/left it/);assert.strictEqual(run('draft.py',d,'--force').code,0);assert.strictEqual(fs.readFileSync(path.join(d,'words.js'),'utf8'),'window.WORDS={"1":{}};\n')});
test('decoration and pictures never sit on the words, in any shape',()=>{
 for(const[W,H]of[[1080,1920],[1920,1080],[1080,1080],[1080,1350]])for(const layout of['high','middle','low'])for(const img of[undefined,'pic'])for(const text of['Go.','Open one *tab* and then nine more of them today.','Extraordinarily, uncompromisingly, *disproportionately* and unbelievably so, every single day.']){
  const texts=[],art=[];let say=text.replace(/\*/g,'').split(' ').flatMap(q=>q.toLowerCase().replace(/[^a-z' ]+/g,' ').split(' ').filter(Boolean));
  const c={W,H,CX:W/2,window:{WORDS:{1:{d:9,w:say.map((q,j)=>[q,j*.3])}},PALETTE:{light:'#fff',accent:'#f00',scenes:[{g0:'#000',g1:'#000',ink:'#fff',accent:'#f00'}]}},
   scene:()=>({}),use(){},start(){},text:(ws,o)=>texts.push(o),img:(n,o)=>art.push({o,tall:1.6}),late:[],items:[]};vm.createContext(c);
  c.disc=(a,b,o)=>art.push({o,tall:1});c.rule=()=>{};
  vm.runInContext(read('reel-maker/engine/kit.js').replace('const disc=','const kitDisc=').replace('const rule=','const kitRule=')+read('reel-maker/engine/templates.js'),c);
  c.args=[{text,layout,img}];vm.runInContext('auto(args)',c);
  for(const{o,tall}of art){const q={...o,tx:{w:100,h:100*tall}};if(o.fn)o.fn(0,q);const h=q.w*tall,top=q.y-h/2,bot=q.y+h/2;
   assert(top>=0&&bot<=H,`${W}x${H} ${layout}: picture off screen`);
   for(const t of texts)assert(bot<=t.y-t.fs*.8||top>=t.y+t.fs*.25,`${W}x${H} ${layout} ${img||'ball'}: covers text "${text}"`)}}});
test('google fonts are saved locally, fall back sensibly and undo cleanly',()=>{const d=reel({'index.html':'<style></style>'});
 const out=execFileSync('python3',['-I','-c',`import sys,urllib.error,re\nsys.path.insert(0,sys.argv[1]);import fonts\ndef fake(u):\n if 'css2' not in u: return b'ttf'\n if 'Nope' in u or '@1,' in u or ',900' in u: raise urllib.error.HTTPError(u,400,'no',None,None)\n return ('src: url(https://fonts.gstatic.com/s/x/'+u[-3:]+'.ttf)').encode()\nfonts.get=fake;d=sys.argv[2]\nfonts.use(d,['Lora','DM Sans']);css=open(d+'/fonts.css').read();assert css.count('@font-face')==4 and 'googleapis' not in css,css\nfor bad in (['Nope'],['x");}'],):\n try: fonts.use(d,bad);raise AssertionError(bad)\n except SystemExit: pass\nfonts.use(d,['default']);assert not open(d+'/fonts.css').read().strip()\nfonts.use(d,['default']);print(open(d+'/index.html').read().count('fonts.css'))`,path.join(root,'reel-maker/scripts'),d],{encoding:'utf8'});assert.strictEqual(out.trim().split('\n').pop(),'1')});
test('reel-maker.zip matches the source folder',()=>{const d=fs.mkdtempSync(path.join(os.tmpdir(),'zip-'));execFileSync('unzip',['-q',path.join(root,'reel-maker.zip'),'-d',d]);
 execFileSync('diff',['-r','-x','__pycache__',path.join(d,'reel-maker'),path.join(root,'reel-maker')]);fs.rmSync(d,{recursive:true})});
process.exit(failed?1:0);
