from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import threading,os
R=Path(__file__).resolve().parents[1]
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(R),**kw)
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROME_HEADLESS'],args=['--no-sandbox'])
 for w in (320,390,1440):
  pg=b.new_page(viewport={'width':w,'height':844});pg.goto(f'http://127.0.0.1:{s.server_port}/')
  for select in ('#start','#end','#scenicModeBtn','[data-mode=fast]','#navlink','#windowPlay','#windowLeft','#windowRight','[data-scene="1"]','[data-season=spring]','[data-season=summer]','[data-season=autumn]','[data-season=winter]','[data-goal=view]','[data-goal=tour]','[data-goal=fast]','#sharePlan'):
   assert pg.locator(select).bounding_box()['height']>=44
  pg.locator('#start').focus();pg.keyboard.press('Tab');assert pg.evaluate('document.activeElement.id')=='end';pg.keyboard.press('Tab');assert pg.evaluate('document.activeElement.id')=='loop';pg.locator('#slack').focus()
  assert pg.locator('#slack').evaluate('(e)=>getComputedStyle(e).outlineStyle')=='solid'
  pg.close();print('keyboard, touch',w,'PASS')
 b.close()
