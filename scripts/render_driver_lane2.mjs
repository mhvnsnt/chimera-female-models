import http from 'node:http';
import {spawn} from 'node:child_process';
import {readFileSync, writeFileSync, mkdirSync, existsSync, statSync} from 'node:fs';
import {join, resolve, extname} from 'node:path';
const ROOT = resolve('..'), REPO = resolve('../../save-garage-src');
const TYPES={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.glb':'model/gltf-binary','.json':'application/json','.png':'image/png'};
const srv=http.createServer((q,s)=>{
 if(q.method==='POST'&&q.url.startsWith('/save')){let b='';q.on('data',c=>b+=c);q.on('end',()=>{const name=new URL(q.url,'http://x').searchParams.get('name');mkdirSync('../fixed_final',{recursive:true});writeFileSync('../fixed_final/'+name+'.png',Buffer.from(b.split(',')[1],'base64'));s.end('OK');});return;}
 const p=decodeURIComponent(new URL(q.url,'http://x').pathname);
 let f='';
 if(p==='/') f=join(ROOT,'lane2/render_page_lane2.html');
 else if(p.startsWith('/ui/')) f=join(REPO,p);
 else if(p.startsWith('/assets/poses2/')) f=join(ROOT,p.slice(8)); else if(p.startsWith('/assets/')) f=join(ROOT,'assets_local',p.slice(8));
 else if(p.startsWith('/poses2/')) f=join(ROOT,p.slice(1));
 if(!f||p.includes('..')||!existsSync(f)||!statSync(f).isFile()){s.writeHead(404);s.end();return;}
 s.writeHead(200,{'Content-Type':TYPES[extname(f)]||'application/octet-stream'}); s.end(readFileSync(f));
}).listen(8941,'127.0.0.1');
const chrome=spawn(process.env.HOME+'/workspace/.tools/chrome/chrome-headless-shell-linux64/chrome-headless-shell',
 ['--no-sandbox','--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist',
  '--remote-debugging-port=8942','--user-data-dir=/home/hatch/workspace/.tools/chrome-profile-'+Date.now(),'--window-size=680,1020','--no-proxy-server','about:blank'],
 {stdio:'ignore',detached:true});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let url;
for(let i=0;i<100&&!url;i++){try{url=(await(await fetch('http://127.0.0.1:8942/json/list')).json()).find(t=>t.type==='page')?.webSocketDebuggerUrl;}catch{} if(!url)await sleep(200);}
const ws=new WebSocket(url); await new Promise(r=>ws.onopen=r);
let n=0; const pend=new Map();
ws.onmessage=e=>{const d=JSON.parse(e.data); if(d.method==='Runtime.consoleAPICalled')console.log('PAGE',d.params.type,d.params.args.map(a=>a.value||a.description).join(' ')); if(d.method==='Runtime.exceptionThrown')console.log('PAGE-EXC',JSON.stringify(d.params.exceptionDetails).slice(0,500)); if(d.id&&pend.has(d.id)){pend.get(d.id)(d);pend.delete(d.id);}};
const send=(method,params={})=>new Promise(r=>{const i=++n;pend.set(i,r);ws.send(JSON.stringify({id:i,method,params}));});
const js=async x=>(await send('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true})).result?.result?.value;
await send('Runtime.enable'); await send('Page.enable'); await send('Page.navigate',{url:'http://127.0.0.1:8941/'});
for(let i=0;i<120&&(await js('document.title'))!=='READY';i++)await sleep(250); console.log('TITLE',await js('document.title'));
const npc=JSON.parse(readFileSync('../assets/npc-index.json','utf8'));
const L=(id)=>npc.looks.lucia[id];
const MODELS=[
 ['lucia_base','characters/lucia/base.n1.glb',null,'characters/lucia/base_hair.glb',null],
 ['lucia_v2','characters/lucia/base.n1.glb',null,'characters/lucia/base_hair.glb','poses2/lucia_v2.json'],
 ['lucia_max_butt','characters/lucia/base.n1.glb',null,'characters/lucia/base_hair.glb','poses2/lucia_max_butt.json'],
 ['lucia_max_bust','characters/lucia/base.n1.glb',null,'characters/lucia/base_hair.glb','poses2/lucia_max_bust.json'],
];
for(const [name,id] of [['zaria_luckett','zaria_luckett'],['bae_luxe','nastydimez_baelux'],['roxy','nastydimez_roxyrashad'],['mandy','mandy'],['sexyy_red','tal_sr'],['vicki','vicki'],['valentina','valentina'],['stripclub_dancers','s_f_x_pg_stripclubdancers_00'],['dancer_nine1nine','s_f_y_aa_dancernine1nine_00']]){
 const e=L(id);
 MODELS.push([name, e.base.hd?.file||e.base.file, e.skin?.length?'characters/lucia/base.n1.glb':null, e.hair?.file||null,
   ['stripclub_dancers','dancer_nine1nine'].includes(name)?null:'poses2/'+id+'.json', e.base.mesh_layers]);
}
// lucia base/hair paths are in manifest characters; fetch via assets3d local copies instead
mkdirSync('../fixed_final',{recursive:true});
const only=process.argv.slice(2);
for(const [name,base,donor,hair,pose,layers] of MODELS){
 if(only.length&&!only.includes(name))continue;
 for(const view of ['front','back','side']){
  const TINTS={zaria_luckett:[178,168,168],bae_luxe:[178,168,168],roxy:[178,168,168],sexyy_red:[178,168,168],mandy:[237,237,247],vicki:[245,252,255],valentina:[237,237,247]};
  const cfg={name:name+'_'+view,base,donor:process.env.NODONOR?null:donor,hair,pose,view,tint:TINTS[name]||null,layers:layers||{upper:'b4d9d470',lower:'e0622b84',head:'c31870ed',eyes:'c31870ed',teeth:'c31870ed',lashes:'c31870ed'}};
  const d=await js(`renderModel(${JSON.stringify(cfg)}).catch(e=>'ERR '+e.message+' '+e.stack)`);
  if(d!=='OK'){console.error('FAIL',name,view,String(d).slice(0,300));continue;}
  console.log('DONE',name,view);
 }
}
try{process.kill(-chrome.pid,'SIGTERM');}catch{}
srv.close(); process.exit(0);
