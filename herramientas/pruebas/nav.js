// uso: node h.js DIR script.js   script: module.exports=async(p,{shot})=>{...}  p = playwright page ya cargada, bucle en pausa (window.__noR=1; usar __esq.step(dt))
if(!require('fs').existsSync(__dirname+'/three.min.js'))require('child_process').execSync('npm pack three@0.128.0 --silent && tar xzf three-0.128.0.tgz package/build/three.min.js && mv package/build/three.min.js .',{cwd:__dirname});
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http');const dir=path.resolve(process.argv[2]),SP=__dirname;
const mob=process.env.MOB!=='0';
const s=http.createServer((q,r)=>{const f={'/':'index.html','/data.json':'data.json'}[q.url];if(!f){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f=='data.json'?'application/json':'text/html'});r.end(fs.readFileSync(dir+'/'+f))}).listen(0,async()=>{
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});let code=0;
try{const c=await b.newContext({viewport:{width:844,height:390},hasTouch:mob,isMobile:mob});const p=await c.newPage();p.setDefaultTimeout(110000);
p.on('pageerror',e=>{code=1;console.log('PAGEERR',e.message,e.stack)});p.on('console',m=>{const t=m.text();if(m.type()=='error'&&!/ERR_FAILED|404/.test(t)||/THREE|shader/i.test(t))console.log(m.type(),t.slice(0,1500))});
await p.route('**/three.min.js',r=>r.fulfill({path:SP+'/three.min.js',contentType:'text/javascript'}));await p.route('**fonts.g**',r=>r.abort());
await p.addInitScript(()=>{window.__noR=1});const t0=Date.now();await p.goto('http://localhost:'+s.address().port+'/');
await p.waitForFunction(()=>!document.getElementById('play').disabled&&window.__esq);console.log('carga ms',Date.now()-t0);
await p.evaluate(()=>__esq.start());
// shot(nombre,[camx,camy,camz,mirax,miraz]) ; y relativas al suelo
const shot=async(n,L)=>{const u=await p.evaluate(L=>{window.__camLock=L||null;for(let i=0;i<3;i++)__esq.render(.016);return document.getElementById('c').toDataURL('image/jpeg',.9)},L);fs.writeFileSync(n,Buffer.from(u.split(',')[1],'base64'))};
await require(path.resolve(process.argv[3]))(p,{shot,fs})}catch(e){code=1;console.log('FAIL',e.message.slice(0,1500))}
await b.close();s.close();process.exit(code)});
