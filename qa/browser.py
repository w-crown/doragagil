from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright,expect
import threading,os,json
R=Path(__file__).resolve().parents[1]
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(R),**kw)
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{s.server_port}/'
results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROME_HEADLESS'],args=['--no-sandbox'])
 for w,h in [(320,740),(390,844),(1440,900)]:
  c=b.new_context(viewport={'width':w,'height':h},is_mobile=w<700,has_touch=w<700);pg=c.new_page();errors=[];requests=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda e:requests.append(e.url));pg.goto(url)
  expect(pg.locator('#answer')).to_contain_text('바다를 끼고')
  pg.screenshot(path=str(R/'qa'/f'budget_home_{w}.png'))
  pg.locator('[data-budget="51"]').click();assert pg.locator('[data-choice=scenic]').is_disabled();expect(pg.locator('#decisionExplain')).to_contain_text('1분 부족');expect(pg.locator('#answer')).to_contain_text('1개의 쉼표');assert 'v1name=' in pg.locator('#navlink').get_attribute('href');pg.screenshot(path=str(R/'qa'/f'budget51_{w}.png'))
  pg.locator('[data-budget="52"]').click();assert not pg.locator('[data-choice=scenic]').is_disabled();expect(pg.locator('#answer')).to_contain_text('바다를 끼고');assert 'v3lat=' in pg.locator('#navlink').get_attribute('href');pg.screenshot(path=str(R/'qa'/f'budget52_{w}.png'))
  pg.locator('[data-goal=tour]').click();expect(pg.locator('#goalExplain')).to_contain_text('AI 2/6');expect(pg.locator('#answer')).to_contain_text('1개의 쉼표');assert 'v1lat=' in pg.locator('#navlink').get_attribute('href') and 'v2lat=' not in pg.locator('#navlink').get_attribute('href');pg.screenshot(path=str(R/'qa'/f'goal_tour_{w}.png'))
  pg.locator('[data-goal=fast]').click();expect(pg.locator('#answer')).to_contain_text('그대로 도착');assert 'v1lat=' not in pg.locator('#navlink').get_attribute('href');pg.screenshot(path=str(R/'qa'/f'goal_fast_{w}.png'))
  pg.locator('[data-goal=view]').click();expect(pg.locator('#answer')).to_contain_text('바다를 끼고');assert 'v3lat=' in pg.locator('#navlink').get_attribute('href');pg.screenshot(path=str(R/'qa'/f'goal_view_{w}.png'))
  
  pg.locator('[data-budget="70"]').click();pg.locator('[data-choice=both]').click();expect(pg.locator('#answer')).to_contain_text('2개의 쉼표');assert 'v2lat=' in pg.locator('#navlink').get_attribute('href')
  pg.locator('[data-budget="0"]').click();expect(pg.locator('#answer')).to_contain_text('그대로 도착');assert 'v1lat=' not in pg.locator('#navlink').get_attribute('href')
  pg.locator('[data-goal=view]').click();pg.locator('#slack').evaluate('(e)=>{e.value=90;e.dispatchEvent(new Event("input"))}');expect(pg.locator('#answer')).to_contain_text('바다를 끼고');
  expect(pg.locator('#art')).to_contain_text('주황색: 확인된 헌화로 1.84km');assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
  expect(pg.locator('#windowImg')).to_have_js_property('complete', True);assert pg.locator('#windowImg').evaluate('(e)=>e.naturalWidth>0');pg.locator('[data-scene="1"]').click();expect(pg.locator('#windowPlace')).to_have_text('헌화로');pg.locator('#windowRight').click();assert 'translateX' in pg.locator('#windowImg').get_attribute('style');pg.locator('#windowPlay').click();pg.wait_for_timeout(400);pg.locator('#windowPlay').click();expect(pg.locator('#windowPlay')).to_have_text('▶ 미리 재생');pg.locator('[data-scene="2"]').click();expect(pg.locator('#windowPlace')).to_have_text('심곡항');pg.locator('[data-scene="1"]').click();pg.screenshot(path=str(R/'qa'/f'window_{w}.png'));pg.evaluate('scrollTo(0,0)');pg.screenshot(path=str(R/'qa'/f'scenic_{w}.png'));assert 'v3lat=' in pg.locator('#navlink').get_attribute('href');
  for season in ('spring','summer','autumn','winter'):
   before=pg.locator('#windowScrub').input_value()
   pg.locator(f'[data-season="{season}"]').click()
   assert pg.locator('#windowScrub').input_value()==before
   assert pg.locator(f'[data-season="{season}"]').get_attribute('aria-pressed')=='true'
   for scene in range(3):
    pg.locator(f'[data-scene="{scene}"]').click()
    expected=f'assets/window-{scene}.jpg' if season=='winter' else f'assets/window-{season}-{scene}.jpg'
    expect(pg.locator('#windowImg')).to_have_attribute('src',expected)
    pg.locator('#windowImg').evaluate('(e)=>e.decode()')
    assert pg.locator('#windowImg').evaluate('(e)=>e.naturalWidth>0')
    if scene==1:
     pg.locator('.window-preview').scroll_into_view_if_needed()
     pg.screenshot(path=str(R/'qa'/f'{season}_{w}.png'))
   assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
  pg.locator('[data-scene="1"]').click();pg.locator('[data-season="spring"]').click();pg.evaluate('scrollTo(0,0)');pg.screenshot(path=str(R/'qa'/f'scenic_{w}.png'))
  pg.locator('[data-provider=kakaomap]').click();assert 'vp3=' in pg.locator('#navlink').get_attribute('href');pg.locator('[data-provider=tmap]').click();expect(pg.locator('#handoff')).to_contain_text('정차하지 않도록');pg.locator('[data-provider=naver]').click();pg.locator('[data-mode=view]').click();assert pg.locator('#windowPlay').is_disabled();expect(pg.locator('#answer')).to_contain_text('1개의 쉼표');expect(pg.locator('#art')).to_contain_text('모식도');pg.locator('[data-remove=anmok]').click();pg.locator('[data-add=gyeongpo]').click();pg.locator('[data-add=anmok]').click();expect(pg.locator('#answer')).to_contain_text('2개의 쉼표');expect(pg.locator('#art')).to_contain_text('실제 OSRM')
  pg.screenshot(path=str(R/'qa'/f'home_{w}.png'));assert 'v1lat=' in pg.locator('#navlink').get_attribute('href')
  pg.locator('[data-provider=kakaomap]').click();assert 'vp2=' in pg.locator('#navlink').get_attribute('href')
  pg.locator('[data-provider=tmap]').click();expect(pg.locator('#handoff')).to_contain_text('1/3');pg.locator('#next').click();expect(pg.locator('#handoff')).to_contain_text('2/3')
  pg.screenshot(path=str(R/'qa'/f'handoff_{w}.png'))
  pg.locator('[data-mode=fast]').click();expect(pg.locator('#answer')).to_contain_text('그대로 도착')
  pg.locator('[data-mode=view]').click();pg.locator('[data-remove=anmok]').click();expect(pg.locator('#answer')).to_contain_text('그대로 도착');pg.locator('[data-add=anmok]').click();expect(pg.locator('#answer')).to_contain_text('1개의 쉼표')
  pg.locator('[data-mode=tour]').click();expect(pg.locator('#handoff')).to_contain_text('링크 제공 보류')
  pg.locator('#end').select_option('wonju');expect(pg.locator('#status')).to_contain_text('서로 다른')
  pg.locator('#loop').check();assert pg.locator('#end').is_disabled();expect(pg.locator('#status')).to_contain_text('순환 경유지')
  assert not errors,errors;assert all(u.startswith(url) for u in requests),requests
  pg.goto(url+'?goal=tour&budget=52');expect(pg.locator('#goalExplain')).to_contain_text('AI 2/6');expect(pg.locator('#answer')).to_contain_text('1개의 쉼표');assert pg.locator('#slack').input_value()=='52';pg.locator('#sharePlan').click();expect(pg.locator('#shareStatus')).not_to_have_text('');assert all(u.startswith(url) for u in requests);c.close()
  n=b.new_context(viewport={'width':w,'height':h},java_script_enabled=False);q=n.new_page();q.goto(url);expect(q.locator('#answer')).to_contain_text('헌화로');n.close()
  results.append({'width':w,'pass':True,'errors':0,'external_requests':0,'no_js':True})
 b.close()
(R/'qa/browser-results.json').write_text(json.dumps(results,indent=2));print(results)
