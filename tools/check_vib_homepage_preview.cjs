const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const repo='vixttha/Version-Issues-Hub';
const head=process.env.GITHUB_SHA;
const out=process.env.RUNNER_TEMP+'/vib-homepage-preview';
const branch=process.env.GITHUB_REF_NAME;
const url='https://github.com/'+repo+'/tree/'+branch;
const layouts=[
 {name:'desktop',width:1440,height:1000},
 {name:'mobile',width:390,height:844},
 {name:'small-mobile',width:320,height:800}
];
fs.mkdirSync(out,{recursive:true});
async function gotoWithRetry(page,target){
 let response=null;
 for(let attempt=0;attempt<8;attempt++){
  response=await page.goto(target,{waitUntil:'domcontentloaded',timeout:60000});
  if(response&&response.status()===200)return response;
  const status=response?.status()??0;
  if(![0,429,500,502,503,504].includes(status))break;
  await page.waitForTimeout(2000*(attempt+1));
 }
 assert.ok(response&&response.status()===200,'GitHub page failed after retry: '+target+' status='+(response?.status()??'no response'));
 return response;
}
async function activeFocus(page,article){
 let first=null;
 for(let i=0;i<100;i++){
  await page.keyboard.press('Tab');
  const state=await page.evaluate(a=>{
   const e=document.activeElement,s=getComputedStyle(e);
   return {inside:!!a&&a.contains(e),tag:e?.tagName||'',href:e?.getAttribute?.('href')||'',
    focusVisible:!!e?.matches?.(':focus-visible'),outlineStyle:s.outlineStyle,
    outlineWidth:s.outlineWidth,boxShadow:s.boxShadow,
    rect:(()=>{const r=e?.getBoundingClientRect?.();return r?{width:r.width,height:r.height}:null})()};
  },await article.elementHandle());
  if(state.inside){first=state;break;}
 }
 assert.ok(first,'keyboard Tab never reached the README content');
 assert.ok(first.focusVisible,'first README keyboard focus is not :focus-visible');
 const ring=(first.outlineStyle!=='none'&&parseFloat(first.outlineWidth)>0)||first.boxShadow!=='none';
 assert.ok(ring,'first README keyboard focus has no visible outline or shadow');
 assert.ok(first.rect&&first.rect.width>0&&first.rect.height>0,'focused control has no visible geometry');
 const expected=await article.locator('a[href]:not(.anchor):not([aria-hidden="true"])').evaluateAll(as=>as.map(a=>a.getAttribute('href')));
 const visited=[];
 if(first.tag==='A')visited.push(first.href);
 for(let i=0;i<expected.length+40;i++){
  await page.keyboard.press('Tab');
  const state=await page.evaluate(a=>{const e=document.activeElement;return {inside:!!a&&a.contains(e),tag:e?.tagName||'',href:e?.getAttribute?.('href')||''}},await article.elementHandle());
  if(!state.inside)break;
  if(state.tag==='A')visited.push(state.href);
 }
 const expectedUnique=[...new Set(expected)];
 const visitedExpected=[...new Set(visited.filter(h=>expectedUnique.includes(h)))];
 const missing=expectedUnique.filter(h=>!visitedExpected.includes(h));
 assert.deepEqual(missing,[],'one or more README links are missing from keyboard tab order');
 return {first,linksExpected:expected.length,linksUnique:expectedUnique.length,linksVisited:visitedExpected.length,duplicateDestinations:expected.length-expectedUnique.length};
}
(async()=>{
 const browser=await chromium.launch({headless:true}),rows=[];
 try{
  for(const layout of layouts)for(const theme of ['light','dark']){
   const context=await browser.newContext({viewport:{width:layout.width,height:layout.height},colorScheme:theme,deviceScaleFactor:1,isMobile:layout.name!=='desktop',hasTouch:layout.name!=='desktop'});
   const page=await context.newPage(),key=layout.name+'-'+theme,row={url,viewport:layout,theme};
   try{
    await gotoWithRetry(page,url);
    const article=page.locator('.markdown-body').filter({has:page.getByRole('heading',{level:1,name:'Version-Issues-Hub-Branch (VIB)',exact:true})}).first();
    await article.waitFor({timeout:20000});
    const metrics=await article.evaluate(a=>{
     const r=a.getBoundingClientRect();
     const imgs=[...a.querySelectorAll('img')].map(e=>({alt:e.alt,naturalWidth:e.naturalWidth,currentSrc:e.currentSrc,width:e.getBoundingClientRect().width}));
     const headings=[...a.querySelectorAll('h1,h2,h3,h4,h5,h6')].map(e=>({level:Number(e.tagName.slice(1)),text:e.textContent.trim()}));
     const anchors=[...a.querySelectorAll('a[href]:not(.anchor):not([aria-hidden="true"])')].map(e=>({
      href:e.getAttribute('href'),name:(e.innerText||'').trim()||e.getAttribute('aria-label')||e.title||e.querySelector('img')?.alt||''
     }));
     const missingAnchors=anchors.filter(x=>{
      if(!x.href.startsWith('#'))return false;
      const slug=decodeURIComponent(x.href.slice(1));
      return !document.getElementById(slug)&&!document.getElementById('user-content-'+slug);
     }).map(x=>x.href);
     const emptyLinks=anchors.filter(x=>!x.name).map(x=>x.href);
     const badHeadings=[];
     for(let i=1;i<headings.length;i++)if(headings[i].level-headings[i-1].level>1)badHeadings.push(headings[i]);
     const overflow=[...a.querySelectorAll('h1,h2,h3,p,ul,ol,table,picture,img')].filter(e=>{
      const q=e.getBoundingClientRect();return q.right>r.right+2||q.left<r.left-2;
     }).map(e=>({tag:e.tagName,text:e.textContent.slice(0,60)}));
     return {heading:a.querySelector('h1')?.textContent.trim(),headingCount:a.querySelectorAll('h1').length,
      headings,width:{scroll:a.scrollWidth,client:a.clientWidth,viewport:innerWidth},images:imgs,anchors,
      missingAnchors,emptyLinks,badHeadings,overflow,quickstart:[...a.querySelectorAll('h2')].some(e=>e.textContent.trim()==='Quickstart')};
    });
    assert.equal(metrics.headingCount,1,'exactly one H1');
    assert.equal(metrics.heading,'Version-Issues-Hub-Branch (VIB)');
    assert.ok(metrics.width.scroll<=metrics.width.client+2,'root README article horizontally overflows');
    assert.deepEqual(metrics.overflow,[],'README content overflows article width');
    assert.deepEqual(metrics.missingAnchors,[],'local heading target missing');
    assert.deepEqual(metrics.emptyLinks,[],'README contains an unnamed link');
    assert.deepEqual(metrics.badHeadings,[],'README heading levels skip a level');
    assert.ok(metrics.quickstart,'Quickstart section missing');
    assert.ok(metrics.images.length>=1&&metrics.images.every(x=>x.alt.trim()&&x.naturalWidth>0),'image missing alt or failed to load');
    assert.ok(metrics.images.every(x=>x.currentSrc.includes(theme==='dark'?'vib-logo.svg':'vib-logo-light.svg')),'wrong brand theme asset');
    assert.ok(metrics.anchors.length>0&&metrics.anchors.every(x=>x.name.trim()),'README contains inaccessible link text');

    if(layout.name==='desktop'&&theme==='light'){
     const localPaths=[...new Set(metrics.anchors.filter(x=>!/^https?:|^#|^mailto:/.test(x.href)).map(x=>x.href.split('#')[0]))];
     const checked=[];
     for(const p of localPaths){
      const target='https://raw.githubusercontent.com/'+repo+'/'+head+'/'+p;
      const res=await page.request.get(target,{timeout:30000,maxRedirects:5});
      checked.push({path:p,status:res.status()});
      assert.equal(res.status(),200,'relative README target missing: '+p);
     }
     const anchors=[...new Set(metrics.anchors.filter(x=>x.href.startsWith('#')).map(x=>x.href))];
     const navResults=[];
     for(const href of anchors.filter(x=>/start-here|quickstart|authority-and-terms/.test(x)).slice(0,3)){
      const navPage=await context.newPage();
      await gotoWithRetry(navPage,url);
      const navArticle=navPage.locator('.markdown-body').filter({has:navPage.getByRole('heading',{level:1,name:'Version-Issues-Hub-Branch (VIB)',exact:true})}).first();
      await navArticle.waitFor({timeout:20000});
      const slug=decodeURIComponent(href.slice(1));
      const targetId=await navPage.evaluate(slug=>document.getElementById(slug)?slug:'user-content-'+slug,slug);
      const targetBefore=await navPage.evaluate(id=>document.getElementById(id)?.getBoundingClientRect().top??null,targetId);
      assert.ok(targetBefore!==null,'navigation target not rendered: '+href);
      await navArticle.locator('a[href="'+href+'"]').first().evaluate(el=>el.click());
      await navPage.waitForFunction(id=>{
       const t=document.getElementById(id),r=t?.getBoundingClientRect();
       return !!r&&r.bottom>0&&r.top<innerHeight-40;
      },targetId,{timeout:7000});
      const state=await navPage.evaluate(id=>({hash:location.hash,target:document.getElementById(id)?.id||null,top:document.getElementById(id)?.getBoundingClientRect().top??null}),targetId);
      navResults.push({href,targetBefore,...state});
      await navPage.close();
     }
     row.relativeTargets=checked;row.navigation=navResults;
     console.log('NAVIGATION '+JSON.stringify(navResults));
    }
    const keyboard=await activeFocus(page,article);
    row.metrics=metrics;row.keyboard=keyboard;row.status='pass';
    await page.screenshot({path:path.join(out,key+'-viewport.png'),animations:'disabled',fullPage:true});
    await article.screenshot({path:path.join(out,key+'-article.png'),animations:'disabled',fullPage:true});
   }catch(error){
    row.status='fail';row.error=String(error);
    await page.screenshot({path:path.join(out,key+'-failure.png'),fullPage:true}).catch(()=>{});
   }
   rows.push(row);
   console.log(JSON.stringify({viewport:layout.name,theme,status:row.status,error:row.error,keyboard:row.keyboard,links:row.metrics?.anchors?.length}));
   await context.close();
  }
 }finally{
  await browser.close();
  fs.writeFileSync(path.join(out,'results.json'),JSON.stringify(rows,null,2));
 }
 assert.equal(rows.length,6);
 assert.equal(rows.filter(x=>x.status==='pass').length,6,'all six exact PR #112 root homepage renders must pass');
})().catch(e=>{console.error(e);process.exitCode=1;});
