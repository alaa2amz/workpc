import puppeteer from 'puppeteer-core';
// Or import puppeteer from 'puppeteer-core';
//const path = require('path');
import path from 'path'
import { pathToFileURL } from 'url';
// const filePath = path.resolve('./t.mhtml');
//  const fileUrl = pathToFileURL(filePath).href;

// Launch the browser and open a new blank page.
const browser = await puppeteer.launch({channel: 'chrome'});
const page = await browser.newPage();
await page.setViewport({width: 1080, height: 1024});
for (let i of process.argv.slice(2)){
 let filePath = path.resolve(i);
  let fileUrl = pathToFileURL(filePath).href;
// Navigate the page to a URL.
await page.goto(fileUrl);
await page.screenshot({ path: i+'.jpg' });
console.log(i)
}
// Set the screen size.





await browser.close();
