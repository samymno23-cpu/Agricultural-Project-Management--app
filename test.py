from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True)
 p=b.new_page(viewport={'width':390,'height':844})
 p.set_default_timeout(5000)
 p.on("pageerror",lambda e:print("ERROR",e))
 p.on("dialog",lambda d:d.accept())
 p.goto('http://127.0.0.1:3000')
 ev=p.evaluate
 def submit(fn,**values):
  ev(fn)
  for k,v in values.items():
   a=p.locator('#form [name='+k+']')
   if a.evaluate('e=>e.tagName')=='SELECT':a.select_option(label=v)
   else:a.fill(str(v))
  p.click('#form .primary')
  assert not p.is_visible('dialog'),p.inner_text('dialog')
 submit('farmForm()',name='مزرعة تجريبية',place='وادي النطرون')
 submit('zone()',n='حوشة 15',ty='منزانيلو',area=14,t=1960)
 submit('stock()',n='بوتاسيوم',q=100,limit=20)
 submit('finance()',a=12000,type='إيراد',d='وارد')
 submit('worker()',n='عامل تجريبي',s='نصف يوم',r=300)
 submit('operation()',t='ري',hours=4,flow=70,zone='حوشة 15')
 submit('operation()',t='حصاد',qty=320)
 submit('operation(1)',qty=325.5)
 assert ev('f.kg')==325.5
 submit('operation()',t='تقليم',state='مخطط',m='مراجعة الأشجار بعد التقليم',zone='حوشة 15')
 p.reload()
 print(p.inner_text('body')[:450])
 for i in range(9):
  ev(f'go({i})')
  assert ev('document.body.scrollWidth<=innerWidth'),i
 ev('go(1);operation()')
 p.select_option('#form [name=t]',label='تسميد')
 p.select_option('#form [name=zone]',label='حوشة 15')
 p.select_option('[name=state]',label='مخطط')
 p.select_option('[name=basis]',label='لكل فدان')
 ev('mix()')
 p.fill('.mix input','3')
 p.click('#form .primary')
 assert ev("f.stock['بوتاسيوم']")==100
 submit('operation(3,true)')
 assert ev("f.stock['بوتاسيوم']")==58
 ev('operation(3)')
 p.fill('.mix input','10')
 p.click('#form .primary')
 assert p.is_visible('dialog') and ev("f.stock['بوتاسيوم']")==58
 p.fill('.mix input','2')
 p.click('#form .primary')
 assert ev("f.stock['بوتاسيوم']")==72
 ev("removeRow('logs',3)")
 assert ev("f.stock['بوتاسيوم']")==100
 print('OK')
 ev('go(7)')
 assert '280' in p.inner_text('#body')
 assert ev('wage(f.staff[0])')==150
 with p.expect_download() as data:ev('csv()')
 assert 'تقليم' in data.value.path().read_text()
 with p.expect_download() as data:ev('backup()')
 ev('go(8)')
 p.set_input_files('#body [type=file]',data.value.path())
 p.wait_for_function('Object.keys(db.farms).length===2')
 assert ev('f.kg')==325.5
 p.set_viewport_size({'width':1280,'height':840})
 for i in range(9):
  ev(f'go({i})')
  assert ev('document.body.scrollWidth<=innerWidth'),i
 ev("""localStorage.setItem(key,JSON.stringify({cur:'a',farms:{a:{name:'قديمة',kg:12,stock:{K:22},logs:[{t:'حصاد',m:'حصاد 12 كجم',d:'١٨/١٢/٢٠٢٦'}]}}}))""")
 p.reload()
 assert ev("dateOf(f.logs[0])")=='2026-12-18'
 submit('operation(0)',note='مراجعة')
 assert ev('f.kg===12 && f.stock.K===22')
 assert p.request.get('http://127.0.0.1:3000/farm/default').ok
 assert p.request.get('http://127.0.0.1:3000/script.js').ok
 print('REPORTS RESTORE LEGACY DESKTOP OK')
