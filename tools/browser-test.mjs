import assert from 'node:assert/strict';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { chrome, root } from './chrome.mjs';
import { readFile } from 'node:fs/promises';

const browser = await chrome();
const requests = [], errors = [];
try {
  for (const lang of ['en', 'zh']) {
    const page = await browser.newPage({offline: true, reducedMotion:'reduce'});
    const file = join(root, 'artifacts', lang, 'index.html');
    page.on('request', r => { if (!r.url().startsWith('data:')) requests.push(r.url()); });
    page.on('pageerror', e => errors.push(e.message));
    page.on('console', m => { if (m.type()==='error') errors.push(m.text().slice(0,240)); });
    await page.goto(pathToFileURL(file).href);
    assert.equal(await page.locator('#examples button').count(), 4);
    const state = () => page.locator('body').getAttribute('data-state');
    for (const [width,height] of [[1440,900],[1024,768],[820,1180],[768,1024],[390,844],[320,760]]) {
      await page.setViewportSize({width,height});
      for(const [idx,status] of ['moved','restricted','removed','unknown'].entries()){
        await page.locator('#examples button').nth(idx).click();
        assert.equal(await state(),status);
        assert.equal(await page.locator('#download').isVisible(),idx===0);
        assert.equal(await page.locator('#source').isVisible(),status==='removed');
        assert.equal(await page.locator('#advice').innerText().then(s=>s.length>0),true);
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),
                  'overflow at '+lang+' '+status+' '+width);
        await page.locator('#past').click();
        await page.locator('#now').evaluate(i => i.decode());
        assert.ok(await page.locator('#now').evaluate(i=>i.naturalWidth===960));
        await page.locator('#compare').click();
        const slider=page.locator('#scrub');
        await slider.press('End');
        assert.equal(await page.locator('#handle').evaluate(el=>el.style.left),'100%');
        await slider.press('Home');
        assert.equal(await page.locator('#handle').evaluate(el=>el.style.left),'0%');
        await page.locator('#present').click();
        await page.locator('#expand').click();
        await page.locator('#large').evaluate(i=>i.decode());
        await page.locator('#size').click();
        assert.equal(await page.locator('dialog.zoom').isVisible(),true);
        await page.keyboard.press('Escape');
        assert.equal(await page.locator('dialog').isVisible(),false);
      }
    }
    await page.locator('#examples button').first().click();
    const downloadEvent=page.waitForEvent('download');
    await page.locator('#download').click();
    const download=await downloadEvent;
    assert.equal(download.suggestedFilename(),'clickmend.png');
    assert.deepEqual(await readFile(await download.path()),await readFile(join(root,'artifacts',lang,'marked.png')));
    await page.evaluate(()=>Object.defineProperty(navigator,'clipboard',{value:undefined,configurable:true}));
    await page.locator('#copy').click();
    const copy=await page.locator('#fallback textarea').inputValue();
    assert.equal(copy.trim(),(await readFile(join(root,'artifacts',lang,'step.md'),'utf8')).trim());
    await page.close();
    console.log(lang+': 4 cases at 6 sizes, compare, zoom, export and clipboard fallback OK');
  }
  assert.deepEqual(errors,[]);
  assert.equal(requests.length,2);
  assert.ok(requests.every(url=>url.startsWith('file:')));
  console.log('Only the two local HTML documents were requested.');
} finally {
  await browser.close();
}
