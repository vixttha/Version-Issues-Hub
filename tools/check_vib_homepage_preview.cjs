// Exact root README homepage preview on GitHub, anonymous browser only.
const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');

const repo='vixttha/Version-Issues-Hub';
const head=process.env.GITHUB_SHA;
const support='1d66db5b3e89a26ad5a90d038618d0d485ae14b3';
const out=process.env.RUNNER_TEMP+'/vib-homepage-preview';
const url='https://github.com/'+repo+'/blob/'+head+'/README.md';
const layouts=[
  {name:'desktop',width:1440,height:1000},
  {name:'mobile',width:390,height:844},
  {name:'small-mobile',width:320,height:800}
];
fs.mkdirSync(out,{recursive:true});

async function gotoWithRetry(page,target){
  let response=null;
  for(let attempt=0;attempt<5;attempt++){
    response=await page.goto(target,{waitUntil:'domcontentloaded',timeout:60000});
    if(response&&response.status()===200)return response;
    const status=response?.status()??0;
    if(![0,429,500,502,503,504].includes(status))break;
    await page.waitForTimeout(1500*(attempt+1));
  }
  assert.ok(response&&response.status()===200,'GitHub page failed after retry: '+target+' status='+(response?.status()??'no response'));
  return response;
}

async function activeFocus(page, article) {
  let first=null;
  for(let i=0;i<100;i++){
    await page.keyboard.press('Tab');
    const state=await page.evaluate(a=>{
      const e=document.activeElement;
      const s=getComputedStyle(e);
      return {
        inside:!!a&&a.contains(e),
        tag:e?.tagName||'',
        href:e?.getAttribute?.('href')||'',
        focusVisible:!!e?.matches?.(':focus-visible'),
        outlineStyle:s.outlineStyle,
        outlineWidth:s.outlineWidth,
        boxShadow:s.boxShadow,
        rect:(()=>{const r=e?.getBoundingClientRect?.();return r?{width:r.width,height:r.height}:null})()
      };
    },await article.elementHandle());
    if(state.inside){first=state;break;}
  }
  assert.ok(first,'keyboard Tab never reached the README content');
  assert.ok(first.focusVisible,'first README keyboard focus is not :focus-visible');
  const hasRing=(first.outlineStyle!=='none'&&parseFloat(first.outlineWidth)>0)||first.boxShadow!=='none';
  assert.ok(hasRing,'first README keyboard focus has no visible outline or shadow');
  assert.ok(first.rect&&first.rect.width>0&&first.rect.height>0,'focused control has no visible geometry');

  const expected=await article.locator('a[href]:not(.anchor):not([aria-hidden="true"])').evaluateAll(as=>as.map(a=>a.getAttribute('href')));
  const visited=[];
  if(first.tag==='A')visited.push(first.href);
  for(let i=0;i<expected.length+40;i++){
    await page.keyboard.press('Tab');
    const state=await page.evaluate(()=>{
      const e=document.activeElement;
      const a=document.querySelector('.markdown-body');
      return {inside:!!a&&a.contains(e),tag:e?.tagName||'',href:e?.getAttribute?.('href')||''};
    });
    if(!state.inside)break;
    if(state.tag==='A')visited.push(state.href);
  }
  const missing=expected.filter(h=>!visited.includes(h));
  assert.deepEqual(missing,[],'one or more README links are missing from keyboard tab order');
  return {first,linksExpected:expected.length,linksVisited:new Set(visited).size};
}

(async()=>{
  const browser=await chromium.launch({headless:true});
  const rows=[];
  try{
    for(const layout of layouts){
      for(const theme of ['light','dark']){
        const context=await browser.newContext({
          viewport:{width:layout.width,height:layout.height},
          colorScheme:theme,
          deviceScaleFactor:1,
          isMobile:layout.name!=='desktop',
          hasTouch:layout.name!=='desktop'
        });
        const page=await context.newPage();
        const key=layout.name+'-'+theme;
        const row={url,viewport:layout,theme};
        try{
          const response=await gotoWithRetry(page,url);
          assert.equal(response.status(),200,'exact root README GitHub page must load');
          const article=page.locator('.markdown-body').filter({
            has:page.getByRole('heading',{level:1,name:'Version-Issues-Hub-Branch (VIB)',exact:true})
          }).first();
          await article.waitFor({timeout:20000});
          const image=article.locator('picture img').first();
          await image.waitFor({timeout:15000});
          await page.evaluate(()=>document.fonts.ready);
          await image.evaluate(e=>e.decode());
          const metrics=await article.evaluate(a=>{
            const r=a.getBoundingClientRect();
            const imgs=[...a.querySelectorAll('img')].map(e=>({
              alt:e.alt,naturalWidth:e.naturalWidth,currentSrc:e.currentSrc,
              width:e.getBoundingClientRect().width
            }));
            const headings=[...a.querySelectorAll('h1,h2,h3,h4,h5,h6')].map(e=>({
              level:Number(e.tagName.slice(1)),text:e.textContent.trim()
            }));
            const anchors=[...a.querySelectorAll('a[href]:not(.anchor):not([aria-hidden="true"])')].map(e=>({
              href:e.getAttribute('href'),
              name:(e.innerText||'').trim()||e.getAttribute('aria-label')||e.title||e.querySelector('img')?.alt||''
            }));
            const articleIds=[...a.querySelectorAll('[id]')].map(e=>e.id);
            const globalIds=[...document.querySelectorAll('[id]')].map(e=>e.id);
            const missingAnchors=anchors.filter(x=>{
              if(!x.href.startsWith('#'))return false;
              const slug=decodeURIComponent(x.href.slice(1));
              return !document.getElementById(slug)&&!document.getElementById('user-content-'+slug);
            }).map(x=>x.href);
            const anchorTargets=anchors.filter(x=>x.href.startsWith('#')).map(x=>{
              const slug=decodeURIComponent(x.href.slice(1));
              return {href:x.href,target:document.getElementById(slug)?.id||document.getElementById('user-content-'+slug)?.id||null};
            });
            const emptyLinks=anchors.filter(x=>!x.name).map(x=>x.href);
            const badHeadings=[];
            for(let i=1;i<headings.length;i++)if(headings[i].level-headings[i-1].level>1)badHeadings.push(headings[i]);
            const overflow=[...a.querySelectorAll('h1,h2,h3,p,ul,ol,table,picture,img')].filter(e=>{
              const q=e.getBoundingClientRect();
              return q.right>r.right+2||q.left<r.left-2;
            }).map(e=>({tag:e.tagName,text:e.textContent.slice(0,60)}));
            const quickstart=[...a.querySelectorAll('h2')].find(e=>e.textContent.trim()==='Quickstart');
            return {
              heading:a.querySelector('h1')?.textContent.trim(),
              headingCount:a.querySelectorAll('h1').length,
              headings,
              width:{scroll:a.scrollWidth,client:a.clientWidth,viewport:innerWidth},
              images:imgs,anchors,missingAnchors,anchorTargets,articleIds,globalIds,emptyLinks,badHeadings,overflow,
              quickstart:!!quickstart,
              bodyBackground:getComputedStyle(document.body).backgroundColor
            };
          });
          row.debug={anchors:metrics.anchors.filter(x=>x.href.startsWith('#')).map(x=>x.href),missingAnchors:metrics.missingAnchors,articleIds:metrics.articleIds,globalIds:metrics.globalIds.filter(x=>x.includes('start-here')||x.includes('quickstart')||x.includes('version-issues'))};
          console.log('ANCHOR_DEBUG '+JSON.stringify(row.debug));
          row.metrics=metrics;
          assert.equal(metrics.headingCount,1,'exactly one H1');
          assert.equal(metrics.heading,'Version-Issues-Hub-Branch (VIB)');
          assert.ok(metrics.width.scroll<=metrics.width.client+2,'root README article horizontally overflows');
          assert.deepEqual(metrics.overflow,[],'README content overflows article width');
          assert.deepEqual(metrics.missingAnchors,[],'local heading navigation target missing');
          if(layout.name==='desktop'&&theme==='light'){
            const navResults=[];
            for(const href of ['#user-content-start-here','#user-content-quickstart','#user-content-authority-and-terms']){
              const navPage=await context.newPage();
              await gotoWithRetry(navPage,url);
              const navArticle=navPage.locator('.markdown-body').filter({
                has:navPage.getByRole('heading',{level:1,name:'Version-Issues-Hub-Branch (VIB)',exact:true})
              }).first();
              await navArticle.waitFor({timeout:20000});
              const targetId=href.slice(1);
              const beforeTop=await navPage.evaluate(id=>document.getElementById(id)?.getBoundingClientRect().top??null,targetId);
              assert.ok(beforeTop!==null,'navigation target not rendered: '+href);
              await navArticle.locator('a[href="'+href+'"]').first().evaluate(el=>el.click());
              await navPage.waitForTimeout(600);
              const afterClick=await navPage.evaluate(id=>{
                const target=document.getElementById(id);
                const link=[...document.querySelectorAll('.markdown-body a[href]')].find(a=>a.getAttribute('href')==='#'+id);
                const ancestors=[];
                for(let e=target?.parentElement;e;e=e.parentElement){
                  const cs=getComputedStyle(e);
                  if(e.scrollHeight>e.clientHeight+1||/(auto|scroll)/.test(cs.overflowY)){
                    ancestors.push({tag:e.tagName,id:e.id,cls:String(e.className).slice(0,100),overflowY:cs.overflowY,scrollTop:e.scrollTop,clientHeight:e.clientHeight,scrollHeight:e.scrollHeight});
                  }
                }
                return {
                  hash:location.hash,target:target?.id||null,top:target?.getBoundingClientRect().top??null,
                  scroll:document.scrollingElement.scrollTop,windowY:window.scrollY,
                  link:link?.outerHTML?.slice(0,500),targetHtml:target?.outerHTML?.slice(0,500),
                  scrollBehavior:getComputedStyle(document.documentElement).scrollBehavior,ancestors
                };
              },targetId);
              await navPage.evaluate(id=>document.getElementById(id)?.scrollIntoView({behavior:'instant',block:'start'}),targetId);
              const afterManual=await navPage.evaluate(id=>({top:document.getElementById(id)?.getBoundingClientRect().top??null,scroll:document.scrollingElement.scrollTop,windowY:window.scrollY}),targetId);
              navResults.push({href,beforeTop,afterClick,afterManual});
              await navPage.close();
            }
            row.navigation=navResults;
            console.log('NAVIGATION_DEBUG '+JSON.stringify(navResults));
          }
          assert.deepEqual(metrics.emptyLinks,[],'README contains an unnamed link');
          assert.deepEqual(metrics.badHeadings,[],'README heading levels skip a level');
          assert.ok(metrics.quickstart,'Quickstart section missing');
          assert.ok(metrics.images.length>=1&&metrics.images.every(x=>x.alt.trim()&&x.naturalWidth>0),'README image missing alt text or failed to load');
          assert.ok(metrics.images.every(x=>x.currentSrc.includes(theme==='dark'?'vib-logo.svg':'vib-logo-light.svg')),'wrong brand theme asset');
          assert.ok(metrics.anchors.length>0,'README has no navigable links');
          assert.ok(metrics.anchors.every(x=>x.name.trim()),'README contains inaccessible link text');
          const supportUrls=[
            'https://raw.githubusercontent.com/'+repo+'/'+support+'/workspace/v0.0.2/GUIDE.md',
            'https://raw.githubusercontent.com/'+repo+'/'+support+'/workspace/v0.0.2/EVIDENCE.md',
            'https://raw.githubusercontent.com/'+repo+'/'+support+'/workspace/v0.0.2/assets/vib-logo.svg',
            'https://raw.githubusercontent.com/'+repo+'/'+support+'/workspace/v0.0.2/assets/vib-logo-light.svg'
          ];
          const supportStatuses=[];
          if(layout.name==='desktop'&&theme==='light'){
            for(const target of supportUrls){
              const res=await page.request.get(target,{timeout:30000,maxRedirects:5});
              supportStatuses.push({url:target,status:res.status()});
              assert.equal(res.status(),200,'pinned support target failed: '+target);
            }
          }
          const keyboard=await activeFocus(page,article);
          row.metrics=metrics;
          row.supportStatuses=supportStatuses;
          row.keyboard=keyboard;
          await page.screenshot({path:path.join(out,key+'-viewport.png'),animations:'disabled',fullPage:true});
          await article.screenshot({path:path.join(out,key+'-article.png'),animations:'disabled',fullPage:true});
          row.status='pass';
        }catch(error){
          row.status='fail';row.error=String(error);
          await page.screenshot({path:path.join(out,key+'-failure.png'),fullPage:true}).catch(()=>{});
        }
        rows.push(row);
        console.log(JSON.stringify({viewport:layout.name,theme,status:row.status,error:row.error,keyboard:row.keyboard,links:row.metrics?.anchors?.length}));
        await context.close();
      }
    }
  }finally{
    await browser.close();
    fs.writeFileSync(path.join(out,'results.json'),JSON.stringify(rows,null,2));
  }
  assert.equal(rows.length,6);
  assert.equal(rows.filter(x=>x.status==='pass').length,6,'all six exact root homepage renders must pass');
})().catch(e=>{console.error(e);process.exitCode=1;});
