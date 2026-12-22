const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),R=__dirname+'/apkt5/assets/juego/';
const T={html:'text/html',js:'text/javascript',css:'text/css',json:'application/json',woff2:'font/woff2'};
const s=http.createServer((q,r)=>{const f=R+(q.url=='/'?'index.html':q.url.slice(1));if(!fs.existsSync(f)){console.log('404',q.url);r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[f.split('.').pop()]});r.end(fs.readFileSync(f))}).listen(0,async()=>{
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});try{
const c=await b.newContext({viewport:{width:791,height:360},deviceScaleFactor:3,hasTouch:true,isMobile:true,userAgent:'Mozilla/5.0 (Linux; Android 15) AppleWebKit/537.36 Chrome/130.0 Mobile Safari/537.36 EsquiviasApp/1'});const p=await c.newPage();p.setDefaultTimeout(80000);
p.on('pageerror',e=>console.log('ERR',e.message));p.on('request',q=>{if(!q.url().startsWith('http://localhost')&&!/^(data|blob)/.test(q.url()))console.log('FUERA',q.url())});await p.addInitScript(()=>{window.__noR=1});
await p.goto('http://localhost:'+s.address().port+'/');await p.waitForFunction(()=>!document.getElementById('play').disabled&&window.__esq);
await p.tap('#play');await p.waitForTimeout(900);
console.log(JSON.stringify(await p.evaluate(()=>{const c=document.getElementById('c'),f=document.getElementById('frame').getBoundingClientRect();return{marco:[f.x,f.y,f.width,f.height],lienzo:[c.width,c.height],btnPantalla:!document.getElementById('full').hidden,fuentes:document.fonts.check('20px "Alfa Slab One"')}})));
await p.evaluate(()=>{for(let i=0;i<30;i++)__esq.step(1/60);__esq.render(.016)});await p.screenshot({path:__dirname+'/apk.png'});
}catch(e){console.log('FAIL',e.message.slice(0,600))}await b.close();s.close()});
