const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),R=__dirname+'/apkt5/assets/juego/';
const T={html:'text/html',js:'text/javascript',css:'text/css',json:'application/json',woff2:'font/woff2'};
const s=http.createServer((q,r)=>{const f=R+(q.url=='/'?'index.html':q.url.slice(1));if(!fs.existsSync(f)){console.log('404',q.url);r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[f.split('.').pop()]});r.end(fs.readFileSync(f))}).listen(0,async()=>{
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});try{
const c=await b.newContext({viewport:{width:791,height:360},deviceScaleFactor:1,hasTouch:true,isMobile:true,userAgent:'Mozilla/5.0 (Linux; Android 15) AppleWebKit/537.36 Chrome/130.0 Mobile Safari/537.36 EsquiviasApp/1'});const p=await c.newPage();p.setDefaultTimeout(80000);
0&&p.on('console',m=>{if(/warn|error/.test(m.type()))console.log(m.text().slice(0,300))});p.on('pageerror',e=>console.log('ERR',e.message));p.on('request',q=>{if(!q.url().startsWith('http://localhost')&&!/^(data|blob)/.test(q.url()))console.log('FUERA',q.url())});
await p.goto('http://localhost:'+s.address().port+'/');await p.waitForFunction(()=>!document.getElementById('play').disabled&&window.__esq);
await p.evaluate(()=>{const r=window.requestAnimationFrame;window.requestAnimationFrame=()=>0});await p.waitForTimeout(500);await p.tap('#play');
console.log(JSON.stringify(await p.evaluate(()=>{const c=document.getElementById('c'),f=document.getElementById('frame').getBoundingClientRect();return{marco:[f.x,f.y,f.width,f.height],lienzo:[c.width,c.height],btnPantalla:!document.getElementById('full').hidden,fuentes:document.fonts.check('20px "Alfa Slab One"')}})));

const R2=await p.evaluate(async()=>{const c=document.getElementById('c'),g=c.getContext('webgl2'),L=[];const px=()=>{const b=new Uint8Array(4);let t=0;for(let i=1;i<9;i++){g.readPixels(c.width*i/9|0,c.height*.7|0,1,1,g.RGBA,g.UNSIGNED_BYTE,b);t+=b[0]+b[1]+b[2]}return t};
const go=(n,k)=>{let bad=0,mn=1e9;for(let i=0;i<k;i++){__esq.step(1/60);__esq.render(.016);const v=px();mn=Math.min(mn,v);if(v<30)bad++}L.push(n+' min '+mn+' negros '+bad+' err '+g.getError())};
go('inicio',4);for(const h of [6.5,13,19.5,23]){__esq.setHour(h);go('hora '+h,3)}__esq.setHour(12);const b=document.getElementById('gfx')||[...document.querySelectorAll('button')].find(b=>/gr[aá]fic/i.test(b.textContent));for(let i=0;i<4&&b;i++){b.click();go('graf '+b.textContent.slice(0,30),3)}return L.join('\n')});console.log(R2);
}catch(e){console.log('FAIL',e.message.slice(0,600))}await b.close();s.close()});
