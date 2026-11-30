// Anonymous GitHub blob-page checks for the frozen draft and exact root publication preview.
const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const repo='vixttha/Version-Issues-Hub';
const head=process.env.GITHUB_SHA;
const lock=JSON.parse(fs.readFileSync(path.join(__dirname,'../workspace/v0.0.2/source-lock.json'),'utf8'));
const homepageSha=lock.publication_preview_sha;
assert.match(homepageSha,/^[0-9a-f]{40}$/);
assert.equal(lock.publication_target,'main:README.md');
assert.equal(lock.publication_preview_branch,'review/readme-v0.0.2-publication-preview');
const output=process.env.RUNNER_TEMP+'/vib-readme-visual';
const layouts=[{name:'desktop',width:1440,height:1000},{name:'mobile',width:390,height:844},{name:'small-mobile',width:320,height:800}];
const revisions=[
 {label:'after',sha:head,path:'workspace/v0.0.2/DRAFT.md'},
 {label:'homepage',sha:homepageSha,path:'README.md'}
];
async function openWithRetry(page,url,maxAttempts=4){
 let last=null;
 for(let attempt=1;attempt<=maxAttempts;attempt++){
  try{
   const response=await page.goto(url,{waitUntil:'domcontentloaded',timeout:45000});
   if(response&&response.status()===200)return {response,attempts:attempt};
   last=new Error('GitHub HTTP '+(response?.status()??'no response'));
  }catch(error){last=error;}
  if(attempt<maxAttempts)await page.waitForTimeout(1500*attempt);
 }
 throw new Error('GitHub page unavailable after '+maxAttempts+' attempts: '+url+' ('+String(last)+')');
}
fs.mkdirSync(output,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true});
 const rows=[];
 try{
  // Fail fast on a transient GitHub outage before issuing the full visual matrix.
  const probeContext=await browser.newContext({viewport:{width:1440,height:1000},colorScheme:'light'});
  const probePage=await probeContext.newPage();
  await openWithRetry(probePage,'https://github.com/'+repo+'/blob/'+homepageSha+'/README.md');
  await probeContext.close();
  for(const revision of revisions){
   for(const layout of layouts){
    for(const theme of ['light','dark']){
     const context=await browser.newContext({viewport:{width:layout.width,height:layout.height},colorScheme:theme,deviceScaleFactor:1,isMobile:layout.name!=='desktop',hasTouch:layout.name!=='desktop'});
     const page=await context.newPage();
     const key=revision.label+'-'+layout.name+'-'+theme;
     const url='https://github.com/'+repo+'/blob/'+revision.sha+'/'+revision.path;
     let result={revision:revision.sha,label:revision.label,path:revision.path,viewport:layout,theme,url};
     try{
      const opened=await openWithRetry(page,url,3);
      result.requestAttempts=opened.attempts;
      const article=page.locator('.markdown-body').filter({has:page.getByRole('heading',{level:1,name:'Version-Issues-Hub-Branch (VIB)',exact:true})}).first();
      await article.waitFor({timeout:20000});
      const img=article.locator('picture img').first();
      await img.waitFor({timeout:10000});
      await page.evaluate(()=>document.fonts.ready);
      await img.evaluate(e=>e.decode());
      await article.scrollIntoViewIfNeeded();
      result={...result,...await article.evaluate(a=>{
       const img=a.querySelector('picture img'),r=a.getBoundingClientRect();
       const rect=e=>({x:Math.round(e.getBoundingClientRect().x),y:Math.round(e.getBoundingClientRect().y),width:Math.round(e.getBoundingClientRect().width),height:Math.round(e.getBoundingClientRect().height)});
       const overflow=[...a.querySelectorAll('h1,h2,p,ul,ol,table,picture,img')].filter(e=>e.getBoundingClientRect().right>r.right+2||e.getBoundingClientRect().left<r.left-2||e.scrollWidth>e.clientWidth+2&&e.clientWidth>0).map(e=>({tag:e.tagName,text:e.textContent.slice(0,65),scroll:e.scrollWidth,client:e.clientWidth}));
       const links=[...a.querySelectorAll('a[href]')],images=[...a.querySelectorAll('img')];
       const levels=[...a.querySelectorAll('h1,h2,h3,h4,h5,h6')].map(e=>Number(e.tagName.slice(1)));
       const headingSkip=levels.some((level,i)=>i>0&&level>levels[i-1]+1);
       const unnamedLinks=links.filter(e=>!e.textContent.trim()&&!e.getAttribute('aria-label')&&![...e.querySelectorAll('img')].some(i=>i.alt.trim())).length;
       const missingImageAlt=images.filter(e=>!e.getAttribute('alt')?.trim()).length;
       return {article:rect(a),articleScroll:a.scrollWidth,articleClient:a.clientWidth,viewportWidth:innerWidth,heading:a.querySelector('h1').textContent,headingCount:a.querySelectorAll('h1').length,logo:{...rect(img),src:img.currentSrc,alt:img.alt,naturalWidth:img.naturalWidth},tables:a.querySelectorAll('table').length,overflow,codeBlocks:[...a.querySelectorAll('pre')].map(e=>({scroll:e.scrollWidth,client:e.clientWidth,overflowX:getComputedStyle(e).overflowX})),startHere:[...a.querySelectorAll('h2')].find(e=>e.textContent.trim()==='Start here')?.getBoundingClientRect().top-r.top,quickstart:[...a.querySelectorAll('h2')].find(e=>['Quickstart','First useful action'].includes(e.textContent.trim()))?.getBoundingClientRect().top-r.top,bodyBackground:getComputedStyle(document.body).backgroundColor,accessibility:{linkCount:links.length,unnamedLinks,missingImageAlt,headingSkip}};
      })};
      if(revision.label!=='before'){
       assert.equal(result.headingCount,1);
       assert.equal(result.tables,0);
       assert.ok(result.logo.naturalWidth>0&&result.logo.alt.length>0);
       assert.ok(result.logo.src.includes(theme==='dark'?'vib-logo.svg':'vib-logo-light.svg'),'wrong theme asset: '+result.logo.src);
       assert.ok(result.logo.width<=result.article.width+2,'logo too wide');
       assert.ok(result.articleScroll<=result.articleClient+2,'article horizontal overflow');
       assert.deepEqual(result.overflow,[],'content overflow');
       assert.ok(result.viewportWidth<=layout.width+2,'viewport not responsive');
       assert.ok(result.quickstart>0&&result.startHere>0);
       assert.equal(result.accessibility.unnamedLinks,0,'unnamed links');
       assert.equal(result.accessibility.missingImageAlt,0,'missing image alt');
       assert.equal(result.accessibility.headingSkip,false,'heading hierarchy skips a level');
       const links=article.locator('a[href]:visible');
       assert.ok(await links.count()>=2,'not enough visible article links for keyboard test');
       await links.first().focus();
       await page.keyboard.press('Tab');
       const keyboard=await page.evaluate(()=>{
        const article=document.querySelector('.markdown-body'),e=document.activeElement,s=getComputedStyle(e);
        const width=parseFloat(s.outlineWidth)||0;
        const transparent=s.outlineColor==='transparent'||s.outlineColor==='rgba(0, 0, 0, 0)';
        const outlineVisible=width>0&&s.outlineStyle!=='none'&&!transparent;
        const shadowVisible=s.boxShadow!=='none';
        return {insideArticle:article?.contains(e),tag:e.tagName,focusVisible:e.matches(':focus-visible'),outlineStyle:s.outlineStyle,outlineWidth:s.outlineWidth,outlineColor:s.outlineColor,boxShadow:s.boxShadow,visible: outlineVisible||shadowVisible,accessibleName:e.textContent.trim()||e.getAttribute('aria-label')||''};
       });
       result.keyboard=keyboard;
       assert.ok(keyboard.insideArticle&&keyboard.tag==='A'&&keyboard.focusVisible,'keyboard Tab did not reach a visible article link');
       assert.ok(keyboard.visible,'keyboard focus indicator is not visibly rendered');
       await page.screenshot({path:path.join(output,key+'-keyboard-focus.png'),animations:'disabled'});
      }
      await page.screenshot({path:path.join(output,key+'-viewport.png'),animations:'disabled'});
      await article.screenshot({path:path.join(output,key+'-article.png'),animations:'disabled'});
      result.status='pass';
     }catch(error){
      result.status='fail';result.error=String(error);
      await page.screenshot({path:path.join(output,key+'-failure.png')}).catch(()=>{});
     }
     rows.push(result);console.log(JSON.stringify(result));await context.close();await new Promise(resolve=>setTimeout(resolve,500));
    }
   }
  }
 }finally{
  await browser.close();
  fs.writeFileSync(path.join(output,'results.json'),JSON.stringify(rows,null,2));
 }
 assert.equal(rows.length,12);
 assert.equal(rows.filter(x=>x.label==='after'&&x.status==='pass').length,6,'workspace candidate render/accessibility checks');
 assert.equal(rows.filter(x=>x.label==='homepage'&&x.status==='pass').length,6,'exact root homepage preview render/accessibility checks');
})().catch(e=>{console.error(e);process.exitCode=1;});
