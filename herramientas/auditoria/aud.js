module.exports=async(p,{fs})=>{fs.writeFileSync(process.env.OUT,JSON.stringify(await p.evaluate(()=>__AUD)))}
