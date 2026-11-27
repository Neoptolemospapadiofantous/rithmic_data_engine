const L=require("./flags.js"),Ssn=require("./session.js"),fs=require("fs");
for(const fn of fs.readdirSync("days").filter(x=>x.endsWith(".json")&&!x.includes("flags"))){
  const d=JSON.parse(fs.readFileSync("days/"+fn)); const c=Ssn.clockFor(d.date);
  const m1=(d.m1||[]).filter(b=>b.time>=c.t930&&b.time<c.t1600), pre=(d.pre||[]).filter(b=>b.time>=c.start&&b.time<c.t930);
  if(m1.length<60){console.log(d.date,"too few bars",m1.length);continue}
  const now=Math.min(Math.floor(Date.now()/1000),c.t1600);
  const F=L.findFlags(m1,c.t930,now,d.cx||{},[15,270],true,false,pre,true).filter(f=>f.tf===1&&f.regTime+60<=c.t1030);
  fs.writeFileSync("days/"+d.date+".flags.json",JSON.stringify(F.map(f=>({reg:f.regTime+60,side:f.side,tier:f.tier||"main",entry:f.entry==null?null:f.side*f.entry,entryTime:f.entryTime}))));
  console.log(d.date,m1.length,"bars",F.length,"1m flags",F.filter(f=>f.entry!=null).length,"broke");
}
