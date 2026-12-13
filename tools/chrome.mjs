import { chromium } from 'playwright-core';
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';

export const root = fileURLToPath(new URL('../', import.meta.url));
export const assets = join(root, 'skills/clickmend/assets');
export const chrome = () => {
  const local = process.env.CLICKMEND_CHROME || [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome', '/usr/bin/chromium'
  ].find(existsSync);
  return chromium.launch({headless:true, executablePath: local});
};
