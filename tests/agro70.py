from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import os
from pathlib import Path
folder=Path(__file__).resolve().parent
os.chdir(folder if folder.name=='account' else folder.parent/'account')
class Local(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Local)
Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME') or None)
 context=b.new_context(viewport={'width':375,'height':812})
 p=context.new_page()
 p.set_default_timeout(3500)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on("dialog",lambda d:d.accept())
 ev=p.evaluate
 root=f'http://127.0.0.1:{server.server_port}/index.html?guest=1'
 p.goto(root)
 def fill(**v):
  for k,value in v.items():
   a=p.locator('#editor [name='+k+']')
   if a.evaluate('e=>e.tagName')=='SELECT': a.select_option(value)
   else: a.fill(value)
 def save(**v):
  fill(**v)
  p.click('#saveBtn')
  assert not p.is_visible('#modal'),p.inner_text('#error')
 def click(a):p.locator('[data-action='+a+']').first.click()
 def tab(a):p.click('[data-tab='+a+']')
 click('addFarm');save(name='زيتون النطرون',place='وادي النطرون')
 tab('zones');click('zone');save(name='حوشة 15',trees='1960',area='14',variety='منزانيلو',year='2020')
 tab('stock');click('entry');save(name='بوتاسيوم',qty='100',limit='70')
 tab('workers');click('entry');save(name='عامل تجريبي',rate='300',days='0.5',paid='100')
 click('entry');fill(name='عامل تجريبي',rate='300');p.click('#saveBtn')
 assert 'مسجل' in p.inner_text('#error')
 p.click('#close')
 tab('cash');click('entry');save(name='توريد',value='10000')
 tab('tools');click('entry');save(name='جرار',qty='1')
 tab('home');click('addLog')
 fill(type='تسميد',state='planned',zone=ev('farm().zones[0].id'),issue='stock')
 click('addMix');p.fill('.material input[aria-label=الخامة]','بوتاسيوم');p.fill('.material input[aria-label=الكمية]','3')
 p.select_option('.material select[aria-label="أساس الكمية"]','area')
 save(kind='out',party='عميل تجريبي',price='120')
 assert ev('inventory(farm())[0].count===100000')
 click('finish');save(area='10',paid='500')
 assert ev("inventory(farm())[0].count===70000 && farm().logs[1].area===4")
 ev('editLog(farm().logs[0].id)');p.fill('.material input[aria-label=الكمية]','12')
 p.click('#saveBtn');assert 'العجز' in p.inner_text('#error')
 p.fill('.material input[aria-label=الكمية]','4');save()
 assert ev("inventory(farm())[0].count===60000")
 assert ev("sumBy(cashRows(farm()),a=>a.amount)===1040000")
 tab('log');click('addLog');save(type='حصاد',area='14',harvest='750',loss='25')
 ev("moveLog(farm().logs.find(x=>x.harvest).id,true)")
 assert ev('!completed(farm()).some(x=>x.harvest)')
 ev("moveLog(farm().logs.find(x=>x.harvest).id,false)")
 tab('home');assert '725' in p.inner_text('body')
 p.reload()
 assert ev('farm().logs.length===3')
 for w in (360,1280):
  p.set_viewport_size({'width':w,'height':844})
  for t in ['home','zones','stock','workers','cash','accounts','season','tools','report','weather','log','settings']:
   tab(t)
   assert ev('document.body.scrollWidth<=innerWidth'),(t,w)
   if t=='season':assert '725' in p.inner_text('#view')
   if t=='home' and w==360 and os.getenv('SCREENSHOT'):p.screenshot(path=os.getenv('SCREENSHOT'))
 tab('workers')
 with p.expect_download() as dl:click('officeCSV')
 assert 'عامل تجريبي' in dl.value.path().read_text()
 ev("""() => {const l=readBackup({cur:'a',farms:{a:{name:'V68',kg:40,logs:[{m:'old'}],stock:{K:31},fin:[{a:100}]}}}).farms[0];if(l.stock[0].qty!==31||l.cash[0].value!==10000||!l.history.logs.length)throw Error('legacy')}""")
 tab('settings')
 with p.expect_download() as dl:click('backup')
 p.set_input_files('#import',dl.value.path())
 p.wait_for_function("db.farms.length===2")
 assert ev('db.farms[0].id!==db.farms[1].id')
 assert not errors,errors
 if ev("'serviceWorker' in navigator"):
  ev("navigator.serviceWorker.ready.then(()=>true)")
  context.set_offline(True)
  p.reload()
  p.wait_for_selector('[data-action=addLog]')
  assert ev('farm().logs.length===3')
  tab('cash');click('entry');save(name='نثريات',kind='منصرف',value='200')
  p.reload()
  assert ev("sumBy(cashRows(farm()),a=>a.amount)===1020000")
  print('Offline verified')
 print('Passed')
server.shutdown()
