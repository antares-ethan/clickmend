import { chrome, root } from './chrome.mjs';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';

const cases = JSON.parse(await readFile(new URL('scenes.json', import.meta.url)));
const browser = await chrome();
const base = join(root, 'eval');
const inputs = join(base,'inputs');
const tasks = [], key = [];
try {
  const page = await browser.newPage({offline:true, viewport:{width:800,height:480}});
  await page.goto(new URL('scene.html', import.meta.url).href);
  for (const c of cases){
    await mkdir(join(inputs,c.id), {recursive:true});
    for (const type of ['old','current']){
      await page.evaluate(([scene,old])=>window.scene(scene,old),[c,type==='old']);
      if(await page.evaluate(()=>document.body.scrollHeight>480 || document.body.scrollWidth>800))
        throw new Error('Scene overflow '+c.id);
      await page.screenshot({path:join(inputs,c.id,type+'.png')});
    }
    tasks.push({id:c.id,goal:c.goal});
    const entry = {id:c.id,status:c.status,source:c.url};
    if(c.label){
      const control=await page.locator('.row').filter({hasText:c.label}).boundingBox();
      entry.label=c.label;
      entry.bounds=[control.x,control.y,control.x+control.width,control.y+control.height];
    }
    key.push(entry);
  }
  await writeFile(join(inputs,'tasks.json'),JSON.stringify(tasks,null,2)+'\n');
  await writeFile(join(base,'key.json'),JSON.stringify(key,null,2)+'\n');
} finally { await browser.close(); }
