"use strict";
function createPMCore(){
const groups={"Project":["Overview","Current work","Owner decisions"],"Workflow":["Workflow","Work packages","Version roadmap","GitHub issues","PRs & branches"],"Ideas & features":["Ideas","Features","Feature traceability"],"Architecture":["Architecture explorer","Graph archives"],"Debugging":["Bug tracker","Conflict explorer","Dependency map","Root causes & recovery"],"Verification":["Regression center","Acceptance matrix","Historical debt"]};
const views=Object.values(groups).flat(), sections=["metrics","objective","actions","board","journal","sources"], accents={blue:"#78b9ff",teal:"#5eead4",purple:"#c4b5fd",amber:"#ffc477",rose:"#fda4af"}, lightAccents={blue:"#15569d",teal:"#0f766e",purple:"#6d28d9",amber:"#92400e",rose:"#9f1239"};
const fail=m=>{throw Error(m)}, obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x), str=x=>typeof x==="string"&&x.trim().length>0, own=(x,k)=>Object.prototype.hasOwnProperty.call(x,k), clone=x=>JSON.parse(JSON.stringify(x));
const bytes=s=>encodeURIComponent(s).replace(/%[0-9A-F]{2}/g,"x").length;
const safeJSON=x=>JSON.stringify(x).replace(/[<>&\u2028\u2029]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"));
const unique=(rows,key,label)=>{const ids=new Set();for(const x of rows){const k=key(x);if(k===undefined||k===null||k===""||ids.has(k))fail("Invalid or duplicate "+label);ids.add(k)}};
const required=["sources","issues","prs","checkpoints","ideas","features","graphs","findings","history","decisions","work","dependencies","tests","notes","graphViews"], optional=["workPackages","branches","criteria","graphDetails","debt","uniqueRuns"];
function validateSnapshot(d){
 if(!obj(d)||d.schema!==1||!str(d.project)||!str(d.coverage)||!(d.repository===null||/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(d.repository||""))||!(d.observed===null||str(d.observed))||!own(d,"active"))fail("Invalid snapshot identity");
 for(const k of required.concat(optional)){if(!own(d,k)&&optional.includes(k))continue;if(!Array.isArray(d[k]))fail("Invalid collection "+k);for(const v of d[k])if(k==="notes"?typeof v!=="string":!obj(v))fail("Invalid record "+k)}
 if(d.repository===null&&(d.observed!==null||required.concat(optional).some(k=>Array.isArray(d[k])&&d[k].length)||d.active!==null||d.management))fail("Empty template contains adopter data");
 for(const k of ["issues","ideas","features"])unique(d[k],x=>x.id,k+" identifier");
 unique(d.checkpoints,x=>x.version,"checkpoint version");
 if(d.criteria){if(d.criteria.length!==d.checkpoints.reduce((n,c)=>n+(Array.isArray(c.data?.acceptance)?c.data.acceptance.length:0),0))fail("Criterion coverage mismatch");unique(d.criteria,x=>x.id,"criterion identifier");unique(d.criteria,x=>JSON.stringify([x.version,x.ordinal]),"criterion ordinal");const cp=new Map(d.checkpoints.map(c=>[c.version,c]));for(const c of d.criteria){const p=cp.get(c.version);if(!p||!Number.isInteger(c.ordinal)||c.ordinal<1||c.issue!==p.data?.issue||c.text!==p.data?.acceptance?.[c.ordinal-1])fail("Criterion identity mismatch")}}
 if(d.uniqueRuns){unique(d.uniqueRuns,x=>x.url,"run URL");if(d.uniqueRuns.some(x=>!Array.isArray(x.references)))fail("Invalid run associations");const key=(url,archive,title)=>JSON.stringify([url,archive,title]);const counts=new Map();for(const t of d.tests){const k=key(t.url,t.data?.archive,t.title);counts.set(k,(counts.get(k)||0)+1)}for(const g of d.uniqueRuns)for(const v of g.references){const k=key(g.url,v.archive,v.title),n=counts.get(k)||0;if(!n)fail("Run association mismatch");if(n===1)counts.delete(k);else counts.set(k,n-1)}if(counts.size)fail("Missing run association")}
 if(d.graphDetails)for(const g of d.graphDetails){if(!Array.isArray(g.nodes)||!Array.isArray(g.edges))fail("Invalid graph");unique(g.nodes,n=>n.id,"graph node")}
 if(d.management){if(!obj(d.management)||!Array.isArray(d.management.tasks)||!Array.isArray(d.management.classifications)||!Array.isArray(d.management.journal))fail("Invalid management records");unique(d.management.tasks,x=>x.id,"task");unique(d.management.classifications,x=>x.issue,"issue classification");const ids=new Set(d.issues.map(x=>x.id));if(d.management.classifications.some(x=>!ids.has(x.issue)))fail("Unknown classified issue")}
 return d;
}
function defaultProfile(){return {schema:1,title:"Project Manager",subtitle:"",theme:"dark",accent:"blue",density:"comfortable",defaultView:"Overview",visibleViews:views.slice(),homeSections:sections.slice(),viewLabels:{},workflowPhases:["Orient","Collect","Reconcile","Review","Report"]}}
function validateProfile(p){
 if(!obj(p)||Object.keys(p).sort().join("|")!==Object.keys(defaultProfile()).sort().join("|")||p.schema!==1||!str(p.title)||p.title.length>80||typeof p.subtitle!=="string"||p.subtitle.length>160||!["dark","light"].includes(p.theme)||!own(accents,p.accent)||!["comfortable","compact"].includes(p.density)||!Array.isArray(p.visibleViews)||!Array.isArray(p.homeSections)||!obj(p.viewLabels))fail("Invalid dashboard profile");
 for(const [items,allowed,label] of [[p.visibleViews,views,"views"],[p.homeSections,sections,"home sections"]]){if(!items.length||items.some(v=>!allowed.includes(v))||new Set(items).size!==items.length)fail("Invalid "+label)}
 if(!Array.isArray(p.workflowPhases)||p.workflowPhases.length<1||p.workflowPhases.length>12||p.workflowPhases.some(v=>!str(v)||v.length>50)||new Set(p.workflowPhases).size!==p.workflowPhases.length)fail("Invalid workflow phases");
 if(!p.visibleViews.includes("Overview")||!p.visibleViews.includes(p.defaultView))fail("Overview and starting view must be visible");
 for(const [k,v] of Object.entries(p.viewLabels))if(!views.includes(k)||!str(v)||v.length>50)fail("Invalid navigation label");
 return clone(p);
}
const exactGood=new Set(["integrated","verified","implemented","passed","verified (recorded head)","complete","completed"]), exactBad=new Set(["blocked","failed","critical","preparation advanced; native claim blocked"]);
function statusClass(s){const k=String(s||"").trim().toLowerCase();return exactGood.has(k)?"good":exactBad.has(k)?"bad":""}
function coverageLabel(d,k){if(d.repository===null)return "Unconfigured template";if(!Array.isArray(d[k]))return "Not collected";return d[k].length?String(d[k].length):"0 collected (coverage may be partial)"}
function render(template,core,d,p){validateSnapshot(d);p=validateProfile(p);const data=safeJSON(d),profile=safeJSON(p);if(bytes(data)>2*1024*1024)fail("Embedded snapshot exceeds 2 MiB; retain last valid snapshot and plan bounded archive partition");const replacements={__PM_SNAPSHOT__:data,__PM_PROFILE__:profile,__PM_CORE__:core};for(const k of Object.keys(replacements))if(template.split(k).length!==2)fail("Missing or repeated renderer marker: "+k);const html=template.replace(/__PM_(?:SNAPSHOT|PROFILE|CORE)__/g,k=>replacements[k]);if(bytes(html)>25*1024*1024)fail("HTML exceeds 25 MiB");return html}
return {groups,views,sections,accents,lightAccents,bytes,safeJSON,validateSnapshot,defaultProfile,validateProfile,statusClass,coverageLabel,render};
}
if(typeof module!=="undefined"&&module.exports)module.exports=createPMCore();
