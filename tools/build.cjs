"use strict";
const fs=require("node:fs"),path=require("node:path"),C=require("./core.cjs");
const root=path.resolve(process.argv.slice(2).find(x=>x!=="--check")||path.join(__dirname,"..")),read=p=>fs.readFileSync(path.join(root,p),"utf8");
const d=JSON.parse(read("state/current.json")),p=JSON.parse(read("dashboard-profile.json")),template=read("templates/dashboard.html"),core=read("tools/core.cjs");
const html=C.render(template,core,d,p);
if(process.argv.includes("--check")){if(read("dashboard.html")!==html)throw Error("dashboard.html does not match deterministic render");console.log("Dashboard matches snapshot, renderer and profile")}else{fs.writeFileSync(path.join(root,"dashboard.html.tmp"),html,{flag:"wx"});fs.renameSync(path.join(root,"dashboard.html.tmp"),path.join(root,"dashboard.html"));console.log("Rendered "+C.bytes(html)+" bytes")}
