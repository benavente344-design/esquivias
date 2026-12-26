// Mirar Google Maps como referencia (locales, calles, sentidos), con las coordenadas ya en las del juego.
//   node google.js buscar "bares esquivias"         → nombre | x,z | dirección, categoría
//   node google.js mapa X Z [zoom=18] [foto.jpg]     → captura del callejero centrada en ese punto del juego
//   node google.js sitio "Nombre Esquivias" foto.jpg → ficha y foto del sitio
// Solo para consultar: pocas búsquedas y seguidas de una pausa. Street View no se ve desde la nube (403). Las imágenes no se incrustan en el juego.
const {chromium}=require('playwright');
const LA=40.103999,LO=-3.7675,G=.494*Math.PI/180,KY=111034*.99965,KX=111320*Math.cos(LA*Math.PI/180)*1.0014*.99965;
const aJ=(la,lo)=>{const a=(lo-LO)*KX,b=(la-LA)*KY;return[a*Math.cos(G)+b*Math.sin(G),-(b*Math.cos(G)-a*Math.sin(G))].map(v=>+v.toFixed(1))};
const aG=(x,z)=>{const n=-z,a=x*Math.cos(G)-n*Math.sin(G),b=n*Math.cos(G)+x*Math.sin(G);return[LA+b/KY,LO+a/KX].map(v=>v.toFixed(6))};
module.exports={aJ,aG};
if(require.main===module)(async()=>{
 const [,,q,...r]=process.argv,b=await chromium.launch();
 const p=await(await b.newContext({viewport:{width:1280,height:900},locale:'es-ES'})).newPage();
 const ir=async u=>{await p.goto(u,{waitUntil:'domcontentloaded',timeout:40000});
  const x=p.getByRole('button',{name:'Rechazar todo'}).first();if(await x.isVisible().catch(()=>0))await x.click();await p.waitForTimeout(7000)};
 const de=u=>{const m=/!3d(-?[\d.]+)!4d(-?[\d.]+)/.exec(u);return m?aJ(+m[1],+m[2]).join(','):'?'};
 try{
 if(q=='mapa'){const z=r[2]||18;await ir(`https://www.google.com/maps/@${aG(+r[0],+r[1])},${z}z?hl=es`);
  const f=r[3]||'mapa.jpg';await p.screenshot({path:f,type:'jpeg',quality:80});console.log(f)}
 else{await ir('https://www.google.com/maps/search/'+encodeURIComponent(r[0])+`/@${LA},${LO},16z?hl=es`);
  if(q=='sitio'){console.log(de(p.url()),(await p.locator('[role=main]').last().innerText()).replace(/\s*\n\s*/g,' | ').slice(0,900));if(r[1])await p.screenshot({path:r[1],type:'jpeg',quality:80})}
  else{const f=p.locator('[role=feed]');for(let i=0;i<6&&await f.count();i++){await f.evaluate(e=>e.scrollBy(0,3000));await p.waitForTimeout(1500)}
   const L=await p.$$eval('a[href*="/maps/place/"]',A=>A.map(a=>[a.getAttribute('aria-label'),a.href,(a.parentElement.innerText||'').replace(/\s*\n\s*/g,' · ').slice(0,170)]));
   if(!L.length)console.log(de(p.url()),(await p.title()));
   for(const [n,u,t] of L)console.log(n,'|',de(u),'|',t)}}
 }catch(e){console.log('fallo',String(e).slice(0,200))}
 await b.close()})();
