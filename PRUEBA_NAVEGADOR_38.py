import sys,os,subprocess,tempfile,time,urllib.request
from playwright.sync_api import sync_playwright
with tempfile.TemporaryDirectory() as d:
 env={**os.environ,'RITMO_DB':d+'/test.sqlite3'}
 p=subprocess.Popen([sys.executable,'-c','import servidor_ritmo as r;r.serve(8875,False)'],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 try:
  for i in range(50):
   try: urllib.request.urlopen('http://127.0.0.1:8875/api/health',timeout=.3);break
   except:time.sleep(.1)
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'],timeout=8000)
   context=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
   page=context.new_page(); errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
   page.goto('http://127.0.0.1:8875/ABRIR_RITMO.html',timeout=8000,wait_until='domcontentloaded');page.wait_for_selector('#pwa35-panel',timeout=5000)
   page.evaluate('navigator.serviceWorker.ready.then(()=>true)');page.wait_for_function('!!navigator.serviceWorker.controller',timeout=8000)
   page.click('[data-action=dismiss]');page.evaluate("go('catalogo')");page.wait_for_selector('.rep-thumb img',timeout=5000);page.wait_for_function("document.querySelector('.rep-thumb img').naturalWidth>0",timeout=5000)
   image_url=page.locator('.rep-thumb img').first.get_attribute('src');print('IMAGE',image_url)
   page.evaluate("go('perfil')");page.screenshot(path=os.path.join(d,'ritmo-mobile.png'));print('PAGE ERRORS',errors)
   context.set_offline(True);page.reload(wait_until='domcontentloaded',timeout=8000);page.wait_for_selector('#pwa35-panel',timeout=5000);print('OFFLINE',page.title(),page.locator('#pwa35-connection').text_content());assert 'RITMO 3.8' in page.title();browser.close()
 finally:p.terminate();p.wait(timeout=5)
