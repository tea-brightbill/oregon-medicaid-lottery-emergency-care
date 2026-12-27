// Offline validation of the local self-contained report only.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),url=require('url'),assert=require('assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking']})
 try{
 for(const width of [1366,390]){
    let page=await browser.newPage({viewport:{width,height:900},offline:true})
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('Remote dependency')})
    await page.goto(url.pathToFileURL(path.resolve('report/Study.html')).href)
    const visible=await page.evaluate(()=>[document.querySelectorAll('section').length,Array.from(document.images).filter(i=>i.complete&&i.naturalWidth>=2300&&i.alt).length,
      [...document.links].every(x=>!!document.getElementById(x.hash.slice(1))),document.body.scrollWidth<=innerWidth+1])
    assert.deepEqual(visible,[15,6,true,true])
    await page.keyboard.press('Tab')
    assert.equal(await page.evaluate(()=>document.activeElement.hash),'#p1')
    await page.locator('nav a[href="#p5"]').click()
    assert.ok(page.url().endsWith('#p5'))
    const des=page.locator('details')
    for(let i=0;i<6;i++){
        let at=des.nth(i)
        await at.locator('summary').click()
        assert.ok(await at.locator('table').isVisible())
        if(i===0)assert.ok((await at.innerText()).includes('40.7'))
    }
    assert.ok(await page.evaluate(()=>document.body.scrollWidth<=innerWidth+1))
    await page.locator('nav a[href="#p12"]').click()
    assert.ok(page.url().endsWith('#p12'))
    const gaps=page.locator('#p12 details table')
    assert.equal(await gaps.locator('tr').count(),13)
    assert.match(await gaps.innerText(),/-8\.42, 53\.38/)
    assert.equal(await gaps.innerText(),await page.locator('#p14 table').innerText())
    await page.locator('#p12 footer a').click()
    assert.ok(page.url().endsWith('#top'))
    assert.equal(errors.length,0)
    console.log(width,'PASS 15 pages, 6 images, anchors, keyboard entry, 6 data tables, viewport, zero remote requests')
    await page.close()
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1})
