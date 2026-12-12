// Adapted from the html-motion-explainer capture driver. Run next to anim.html.
const puppeteer = require('puppeteer-core');
const path = require('node:path');
const fs = require('node:fs');
const {pathToFileURL} = require('node:url');

const chrome = process.env.CHROME || (process.platform === 'darwin'
  ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' : '/usr/bin/google-chrome');

(async () => {
  const [variant, w, h, fps, dir, times] = process.argv.slice(2);
  const speed = Number(process.env.SPEED || 1);
  if (!dir || ![w,h,fps,speed].every(n => Number.isFinite(+n) && +n>0)) {
    console.error('node capture.js social|readme WIDTH HEIGHT FPS OUTDIR [t1,t2,...]');
    process.exitCode = 2;
    return;
  }
  fs.mkdirSync(dir, {recursive:true});
  if (!times && fs.readdirSync(dir).some(f=>/^f\d+\.png$/.test(f))) throw Error('Use a fresh frame directory');
  const browser = await puppeteer.launch({executablePath:chrome, headless:true,
    args:['--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--force-color-profile=srgb']});
  const timer = setTimeout(()=>{ process.exitCode=3; void browser.close(); }, 1200000);
  try {
    const page = await browser.newPage();
    await page.setViewport({width:+w,height:+h,deviceScaleFactor:1});
    let failure;
    page.on('pageerror', e=>{failure=e;process.exitCode=4;});
    page.on('requestfailed', r=>{failure=Error('Asset failed: '+r.url());process.exitCode=4;});
    const url=pathToFileURL(path.resolve(__dirname,process.env.ANIM || 'anim.html'));
    url.searchParams.set('v',variant);
    await page.goto(url.href);
    if (failure) throw failure;
    const duration = await page.evaluate(async ()=>{
      await Promise.all([document.fonts.load('800 70px Manrope'),document.fonts.load('500 30px Plex')]);
      await document.fonts.ready;
      return DURATION();
    });
    const list = times ? times.split(',').map(Number)
      : Array.from({length: Math.round(duration*fps/speed)}, (_,i)=>i*speed/fps);
    let last;
    for (const [i,t] of list.entries()) {
      if (!Number.isFinite(t) || t<0 || t>duration) throw Error('Time outside timeline: '+t);
      const changed = await page.evaluate(t=>{
        const stage=document.querySelector('#stage'), before=stage.innerHTML;
        render(t);
        return stage.innerHTML!==before;
      }, t);
      if (failure) throw failure;
      const name = times ? 'key-'+String(t).replace('.','_')+'.png' : 'f'+String(i).padStart(5,'0')+'.png';
      const file=path.join(dir,name);
      if (last && !changed) fs.copyFileSync(last,file);
      else await page.screenshot({path:file});
      last=file;
      if (failure) throw failure;
    }
    console.log('T.total='+duration+'s, SPEED='+speed+', '+list.length+' frames in '+dir);
  } finally {
    clearTimeout(timer);
    await browser.close();
  }
})().catch(e=>{console.error(e);process.exitCode ||= 1;});
