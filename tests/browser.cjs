const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
(async () => {
  const browser = await chromium.launch();
  try {
    fs.mkdirSync('screenshots', { recursive: true });
    const page = await browser.newPage({viewport:{width:1440,height:1000}});
    await page.goto('http://localhost:8000');
    await page.locator('.card').first().waitFor();
    await page.screenshot({path:'screenshots/desktop.png',fullPage:true});
    await page.locator('#search').fill('Nutuk');
    assert.equal(await page.locator('.card').count(),1);
    await page.getByRole('button',{name:'Detay',exact:true}).click();
    assert.equal(await page.locator('#detail').isVisible(),true);
    await page.locator('#detail [data-close]').click();
    await page.locator('.card button[aria-pressed]').click();
    await page.locator('#favorites').click();
    assert.equal(await page.locator('.card').count(),1);
    await page.getByRole('button',{name:'Sepete ekle'}).click();
    await page.reload();
    await page.locator('.card').first().waitFor();
    assert.equal(await page.locator('#count').textContent(),'1');
    await page.locator('#cart-open').click();
    await page.screenshot({path:'screenshots/cart.png'});
    await page.locator('#checkout').click();
    assert.equal(await page.locator('#count').textContent(),'0');
    const mobile = await browser.newPage({viewport:{width:390,height:844},isMobile:true,deviceScaleFactor:1});
    await mobile.goto('http://localhost:8000');
    await mobile.locator('.card').first().waitFor();
    assert.equal(await mobile.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
    await mobile.screenshot({path:'screenshots/mobile.png',fullPage:true});
    console.log('Browser smoke tests passed');
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
