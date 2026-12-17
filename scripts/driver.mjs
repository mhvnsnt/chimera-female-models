import http from 'node:http';
import {spawn} from 'node:child_process';
import {readFileSync, writeFileSync, mkdirSync, existsSync, statSync} from 'node:fs';
import {join, resolve, extname} from 'node:path';
const ROOT=resolve('..'), REPO=resolve('../../save-garage-src');
const TYPES={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.glb':'model/gltf-binary','.json':'application/json','.png':'image/png'};
const srv=http.createServer((q,s)=>{
 const p=decodeURIComponent(new URL(q.url,'http://x').pathname); let f='';
 if(p==='/') f=join(ROOT,'source_true/page.html');
 else if(p.startsWith('/ui/')) f=join(REPO,p);
 else if(p.startsWith('/assets/')) f=join(ROOT,'assets_local',p.slice(8));
 if(!f||p.includes('..')||!existsSync(f)||!statSync(f).isFile()){s.writeHead(404);s.end();return;}
 s.writeHead(200,{'Content-Type':TYPES[extname(f)]||'application/octet-stream'}); s.end(readFileSync(f));
}).listen(8971,'127.0.0.1');
const chrome=spawn(process.env.HOME+'/workspace/.tools/chrome/chrome-headless-shell-linux64/chrome-headless-shell',
 ['--no-sandbox','--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist','--remote-debugging-port=8972',
  '--user-data-dir=/home/hatch/workspace/.tools/chrome-profile-st-'+Date.now(),'--window-size=740,1120','--no-proxy-server','about:blank'],
 {stdio:'ignore',detached:true});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let url;
for(let i=0;i<100&&!url;i++){try{url=(await(await fetch('http://127.0.0.1:8972/json/list')).json()).find(t=>t.type==='page')?.webSocketDebuggerUrl;}catch{} if(!url)await sleep(200);}
const ws=new WebSocket(url); await new Promise(r=>ws.onopen=r);
let n=0; const pend=new Map();
ws.onmessage=e=>{const d=JSON.parse(e.data); if(d.method==='Runtime.exceptionThrown')console.log('PAGE-EXC',JSON.stringify(d.params.exceptionDetails).slice(0,400)); if(d.id&&pend.has(d.id)){pend.get(d.id)(d);pend.delete(d.id);}};
const send=(m,params={})=>new Promise(r=>{const i=++n;pend.set(i,r);ws.send(JSON.stringify({id:i,method:m,params}));});
const js=async x=>{const r=await Promise.race([send('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true}),sleep(120000).then(()=>null)]);return r?.result?.result?.value;};
await send('Runtime.enable'); await send('Page.enable'); await send('Page.navigate',{url:'http://127.0.0.1:8971/'});
for(let i=0;i<120&&(await js('document.title'))!=='READY';i++)await sleep(250);
console.log('TITLE',await js('document.title'));
const npc=JSON.parse(readFileSync(join(ROOT,'assets/npc-index.json'),'utf8'));
const L=id=>npc.looks.lucia[id];
const MODELS=[['lucia_base','characters/lucia/base.n1.glb','characters/lucia/base_hair.glb',{}]];
for(const [name,id] of [['zaria_luckett','zaria_luckett'],['bae_luxe','nastydimez_baelux'],['roxy','nastydimez_roxyrashad'],['mandy','mandy'],['sexyy_red','tal_sr'],['vicki','vicki'],['valentina','valentina'],['stripclub_dancers','s_f_x_pg_stripclubdancers_00'],['dancer_nine1nine','s_f_y_aa_dancernine1nine_00']]){
 const e=L(id); MODELS.push([name,e.base.file,e.hair?.file||null,e.base.mesh_layers||{}]);
}
// extra models from argv json file
const extraFile=process.argv.find(a=>a.startsWith('--extra='));
if(extraFile){ for(const m of JSON.parse(readFileSync(extraFile.slice(8),'utf8'))) MODELS.push(m); }
mkdirSync(join(ROOT,'source_true/hq'),{recursive:true});
const only=process.argv.slice(2).filter(a=>!a.startsWith('--'));
const viewsArg=process.argv.find(a=>a.startsWith('--views='));
const VIEWS=viewsArg?viewsArg.slice(8).split(','):['front','back','side','face','chest','hips'];
const inv={};
for(const [name,base,hair,layers,xtint] of MODELS){
 if(only.length&&!only.includes(name))continue;
 let first=true;
 for(const view of VIEWS){
  const TINTS={zaria_luckett:[130,109,97],bae_luxe:[130,109,97],roxy:[130,109,97],sexyy_red:[130,109,97],mandy:[255,248,242],valentina:[255,248,242],vicki:[255,255,255]};
  const cfg={base,hair,layers,view,donor:(TINTS[name]||xtint)?'characters/lucia/base.n1.glb':null,tint:TINTS[name]||xtint||null};
  const expr=first?`renderModel(${JSON.stringify(cfg)}).catch(e=>'ERR '+e.message)`:`_shot(${JSON.stringify(cfg)}).catch(e=>'ERR '+e.message)`;
  const d=await js(expr);
  if(d!=='OK'){console.error('FAIL',name,view,String(d).slice(0,300));continue;}
  if(first){ inv[name]=await js('inventory()'); first=false; }
  const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:0,y:0,width:600,height:900,scale:2},captureBeyondViewport:false});
  writeFileSync(join(ROOT,`source_true/hq/${name}_${view}.png`),Buffer.from(shot.result.data,'base64'));
  console.log('DONE',name,view);
 }
}
writeFileSync(join(ROOT,'source_true/inventory.json'),JSON.stringify(inv,null,1));
try{process.kill(-chrome.pid,'SIGTERM');}catch{}
srv.close(); process.exit(0);
