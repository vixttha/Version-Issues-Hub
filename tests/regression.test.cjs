"use strict";
const test=require("node:test"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),C=require("../tools/core.cjs");
const root=path.join(__dirname,".."),read=p=>fs.readFileSync(path.join(root,p),"utf8"),d=JSON.parse(read("state/current.json")),p=JSON.parse(read("dashboard-profile.json")),template=read("templates/dashboard.html"),core=read("tools/core.cjs");
test("snapshot and profile validate; deterministic exact render",()=>{C.validateSnapshot(d);C.validateProfile(p);assert.equal(C.render(template,core,d,p),read("dashboard.html"))});
test("twenty stable views and project-agnostic labels",()=>{assert.equal(C.views.length,20);for(const n of C.views)assert.ok(template.includes('case "'+n+'"'));assert.doesNotMatch(template,/#120|\.43 has recorded|Two node-level/)});
test("evidence negation never green",()=>{for(const s of ["Not implemented","Unverified","Not integrated","Recorded reference — not freshly executed or verified","Unknown","Pending"])assert.notEqual(C.statusClass(s),"good");assert.equal(C.statusClass("Verified (recorded Head)"),"good");assert.equal(C.statusClass("Blocked"),"bad")});
test("safe embedded JSON and no HTML injection sinks",()=>{const x={title:"</script><img src=x onerror=alert(1)>&\u2028"};assert.doesNotMatch(C.safeJSON(x),/[<>&]/);assert.deepEqual(JSON.parse(C.safeJSON(x)),x);assert.doesNotMatch(template,/\binnerHTML\b|insertAdjacentHTML|document\.write/)});
test("profile customization and validation",()=>{const q={...C.defaultProfile(),title:"My project",theme:"light",accent:"purple",density:"compact",defaultView:"Ideas",visibleViews:["Overview","Ideas"],homeSections:["board","objective"],viewLabels:{Ideas:"Concepts"}};assert.deepEqual(C.validateProfile(q),q);for(const bad of [{...q,theme:"url()"}, {...q,defaultView:"Workflow"},{...q,visibleViews:["Ideas"]},{...q,homeSections:["bad"]},{...q,viewLabels:{missing:"x"}},{...q,extra:true}])assert.throws(()=>C.validateProfile(bad))});
test("snapshot rejects duplicate identifiers and malformed collections",()=>{const x={...d,repository:"example/project",observed:"2026-12-02",issues:[{id:1},{id:1}]};assert.throws(()=>C.validateSnapshot(x));assert.throws(()=>C.validateSnapshot({...d,issues:{}}))});
test("render rejects oversized snapshot and repeated markers",()=>{const x={...d,repository:"example/project",observed:"2026-12-02",notes:["x".repeat(2*1024*1024)]};assert.throws(()=>C.render(template,core,x,p),/exceeds/);assert.throws(()=>C.render(template+"__PM_PROFILE__",core,d,p),/marker/)});
test("scripts parse without dependencies",()=>{const html=read("dashboard.html");for(const m of html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)){if(!m[0].includes('type="application/json"'))assert.doesNotThrow(()=>new Function(m[1]))}});

function exercise(rendered,expectedTitle){
 const scripts=[...rendered.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)],nodes={};let downloads=0;
 class N{constructor(tag){this.tagName=tag;this.children=[];this.dataset={};this.attributes={};this.value="";this.style={setProperty(){}};this.classList={toggle(){}};this._text=""}set textContent(v){this._text=String(v);this.children=[]}get textContent(){return this._text+this.children.map(x=>x.textContent??String(x)).join("")}append(...xs){this.children.push(...xs)}replaceChildren(...xs){this.children=xs;this._text=""}setAttribute(k,v){this.attributes[k]=String(v)}querySelectorAll(tag){return this.children.flatMap(x=>x instanceof N?[...(x.tagName===tag?[x]:[]),...x.querySelectorAll(tag)]:[])}click(){if(this.onclick)this.onclick();if(this.download)downloads++}focus(){}remove(){}}
 const document={body:new N("body"),title:"",createElement:t=>new N(t),createElementNS:(_,t)=>new N(t),getElementById:k=>nodes[k]??(nodes[k]=new N("div"))};
 for(const id of ["snapshot","profile"]){const m=rendered.match(new RegExp('<script id="'+id+'" type="application/json">([\\s\\S]*?)</script>'));document.getElementById(id).textContent=m[1]}
 class U{constructor(u){if(typeof u!=="string")throw Error("URL");const m=u.match(/^(https?):\/\/([^/]+)(\/.*)?$/);if(!m)throw Error("URL");this.protocol=m[1]+":";this.hostname=m[2];this.href=u;this.username="";this.password=""}static createObjectURL(){return "blob:pm-test"}static revokeObjectURL(){}}
 const code=scripts.filter(m=>!m[0].includes('type="application/json"')).map(m=>m[1]).join("\n");
 Function("document","URL","Blob","setTimeout",code)(document,U,class{},fn=>fn());
 const nav=document.getElementById("nav"),main=document.getElementById("main");
 if(document.getElementById("brand").textContent!==expectedTitle)throw Error("brand mismatch");
 const buttons=nav.querySelectorAll("button");if(buttons.length!==20)throw Error("view count");
 for(const b of buttons){b.click();if(!main.textContent.includes(b.textContent))throw Error("failed view "+b.textContent)}
 document.getElementById("customize").click();if(!main.textContent.includes("Customize dashboard"))throw Error("customization missing");
 const fields=main.querySelectorAll("input");fields[0].value="Custom Project";fields[0].oninput();
 main.querySelectorAll("button").find(b=>b.textContent==="Apply preview").click();if(document.getElementById("brand").textContent!=="Custom Project")throw Error("profile apply failed");
 document.getElementById("customize").click();main.querySelectorAll("button").find(b=>b.textContent==="Export profile").click();if(downloads!==1)throw Error("export handler failed");
 document.getElementById("global").value="issue";document.getElementById("global").oninput();if(!main.textContent.includes("Global search"))throw Error("search failed");
 return {views:buttons.length,downloads};
}
test("all views and profile controls execute in synthetic DOM",()=>{assert.deepEqual(exercise(read("dashboard.html"),p.title),{views:20,downloads:1})});
test("placeholder tokens in data survive deterministic render",()=>{const x={...d,repository:"example/project",observed:"2026-12-02",notes:["__PM_PROFILE__ __PM_CORE__ </script>"]},h=C.render(template,core,x,p);assert.deepEqual(JSON.parse(h.match(/<script id="snapshot" type="application\/json">([\s\S]*?)<\/script>/)[1]).notes,x.notes)});
test("workflow phases are configurable",()=>{assert.equal(C.validateProfile({...p,workflowPhases:["Plan","Build","Check"]}).workflowPhases.length,3);assert.throws(()=>C.validateProfile({...p,workflowPhases:[]}))});
test("criterion and run association tampering rejected when present",()=>{if(d.criteria?.length)assert.throws(()=>C.validateSnapshot({...d,criteria:d.criteria.slice(1)}));if(d.uniqueRuns?.length){const x=JSON.parse(JSON.stringify(d));x.uniqueRuns[0].references[0].archive=999;assert.throws(()=>C.validateSnapshot(x))}});
