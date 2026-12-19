const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch();
 try{
 const page=await browser.newPage();
 await page.goto('http://localhost:8000/account/');
 await page.locator('#register').click();
 await page.locator('[name=username]').fill('browser_customer_'+Date.now());
 await page.locator('[name=password]').fill('Browser!Demo4827');
 await page.locator('#submit').click();
 await page.locator('#logout').waitFor();
 await page.goto('http://localhost:8000/product.html?id=1');
 await page.locator('#product-page button').click();
 await page.goto('http://localhost:8000/?cart=1');
 await page.locator('#cart[open]').waitFor();
 await page.locator('#checkout').click();
 await page.waitForURL('**/checkout/');
 await page.locator('#body').waitFor();
 for(const [name,value] of Object.entries({label:'Ev',recipient:'Demo Customer',city:'Ankara',district:'Merkez',street:'Demo street',postal_code:'06000'}))await page.locator('[name='+name+']').fill(value);
 await page.locator('#new button').click();
 await page.waitForFunction(()=>!document.getElementById('buy').disabled);
 await page.locator('#buy').click();
 await page.waitForFunction(()=>document.getElementById('status').textContent.includes('oluşturuldu'));
 assert.equal(await page.evaluate(()=>localStorage.getItem('book-cart')),null);
 await page.goto('http://localhost:8000/account/');
 await page.locator('#orders li').first().waitFor();
 await page.screenshot({path:'screenshots/account.png'});
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
