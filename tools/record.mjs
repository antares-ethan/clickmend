// Record the actual report in Chromium. The only input is the bundled demo.
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { PNG } from 'pngjs';
import gifenc from 'gifenc';
import { chrome, root } from './chrome.mjs';

const { GIFEncoder, quantize, applyPalette } = gifenc;
const browser = await chrome();
try {
  await mkdir(join(root,'docs'),{recursive:true});
  for (const lang of ['en','zh']){
    const page = await browser.newPage({offline:true, viewport:{width:1120,height:740}, reducedMotion:"reduce"});
    const gif = GIFEncoder();
    await page.goto(pathToFileURL(join(root,'artifacts',lang,'index.html')).href);
    async function frame(delay) {
      await page.evaluate(()=>Promise.all([...document.images].filter(i=>i.src).map(i=>i.decode())));
      const {width,height,data}=PNG.sync.read(await page.screenshot());
      const palette=quantize(data,256);
      gif.writeFrame(applyPalette(data,palette),width,height,{delay,palette,repeat:0});
    }
    await page.locator('#past').click();
    await frame(1400);
    await page.locator('#compare').click();
    for (let i=0;i<=16;i++){
      const p=0.5*(1+Math.cos(i*Math.PI/16));
      await page.locator('#scrub').evaluate((el,value)=>{
        el.value=value;
        el.dispatchEvent(new Event("input"));
      },String(Math.round(5+90*p)));
      await frame(80);
    }
    await page.locator('#present').click();
    await frame(2200);
    for(const n of [1,3]){
      await page.locator('#examples button').nth(n).click();
      await frame(1800);
    }
    await page.locator('#examples button').first().click();
    await frame(1440);
    gif.finish();
    const path=join(root,'docs','clickmend-'+lang+'.gif');
    await writeFile(path,gif.bytes());
    console.log(lang,(await readFile(path)).length,'bytes');
    await page.close();
  }
} finally {
  await browser.close();
}
