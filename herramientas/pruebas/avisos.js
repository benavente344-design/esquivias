// provoca avisos a la vez y hace fotos a tamaño de móvil: av1 misión, av2 pregunta, av3 misión fallida con aviso
module.exports=async p=>{await p.setViewportSize({width:844,height:390});p.on('pageerror',e=>console.log('ERR',e.message));await p.evaluate(()=>{document.documentElement.classList.add('coarse');document.getElementById('ov').style.display='none';document.getElementById('frame').classList.add('playing');document.body.classList.add('playing');__ms.run(true)});
const sh=async n=>{await p.evaluate(()=>{for(let i=0;i<8;i++)__esq.step(1/60);__esq.render(1/60)});await p.screenshot({path:n,timeout:60000})},M=(f,a)=>p.evaluate(f,a);
await M(()=>{const m=__ms;m.lv();m.misStart(m.MISSIONS.find(q=>q.id==='ambu'))});await sh('av1.png');
await M(()=>{const m=__ms;m.habla('Eusebio','¿Has oído lo de la quiniela del domingo en el bar?');m.hisPreg('¿En qué año se casó Cervantes en Esquivias, según el acta de la parroquia?',['1584','1605','1547'],()=>{})});await sh('av2.png');
await M(()=>{const m=__ms;m.GP.qz=null;m.say('Llévalo antes de que se acabe el tiempo y sin golpes',4);m.failMission('se ha acabado el tiempo')});await sh('av3.png')}
