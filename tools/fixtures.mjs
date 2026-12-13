import { chrome, assets } from './chrome.mjs';
import { join } from 'node:path';
import { mkdir } from 'node:fs/promises';

const browser = await chrome();
try {
  const page = await browser.newPage({viewport: {width:960,height:570}, offline:true});
  const folder = join(assets, 'demo');
  await mkdir(folder,{recursive:true});
  for (const view of ['now','before','gone','oldgone','locked','crop']) {
    await page.goto(new URL('studio.html#'+view, import.meta.url).href);
    await page.locator('[data-view="'+view+'"]').waitFor();
    await page.screenshot({path:join(folder,view+'.png')});
    if(view==='now')console.log('Demo target', await page.locator('#primary').boundingBox());
  }
} finally {
  await browser.close();
}
