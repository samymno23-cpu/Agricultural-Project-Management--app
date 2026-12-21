import os
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv("CHROME") or None)
    p=browser.new_page(viewport={"width":390,"height":840})
    p.set_default_timeout(3000)
    errors=[]
    p.on("pageerror",lambda err:errors.append(str(err)))
    p.on("dialog",lambda d:d.accept())
    p.goto("http://127.0.0.1:3212/field-log/")
    ev=p.evaluate
    def save(fn,**data):
        ev(fn)
        for name,v in data.items():
            el=p.locator("#editor [name="+name+"]")
            if el.evaluate("e=>e.tagName")=="SELECT":el.select_option(v)
            else:el.fill(v)
        p.click("#saveBtn")
        assert not p.is_visible("dialog"),p.inner_text("#error")
    save("addFarm()",name="مزرعة تجريبية")
    save("editZone()",name="حوشة شمالية",area="14")
    save("editLog()",area="14",state="planned",kind="out",party="عميل تجريبي",price="120")
    save("editLog(farm().logs[0].id,true)",area="10",paid="500")
    assert ev("farm().logs[1].area===4 && amount(farm().logs[0])===120000")
    save("editLog()",type="تقليم",area="5",kind="in",party="مقاول تجريبي",basis="worker",crew="4",price="200",paid="100")
    p.reload()
    ev("setTab('accounts')")
    assert p.inner_text("#view").count("700")>=4
    for width in [390,1280]:
        p.set_viewport_size({"width":width,"height":850})
        for tab in ["home","log","report","settings","weather","accounts"]:
            ev("setTab('"+tab+"')")
            assert ev("document.body.scrollWidth<=innerWidth"),tab
    assert ev("utah(18.1)===-1 && dma(7.3)===1 && dma(21)===-.56")
    ev("""() => {let d='2026-12-01';let h={time:Array.from({length:24},(_,i)=>d+'T'+String(i).padStart(2,'0')+':00'),temperature_2m:Array(24).fill(7.3)};if(chillDays(h,d,d)[0].values[0][0]!==24)throw Error('units');h.time[1]=h.time[0];if(chillDays(h,d,d)[0].ok)throw Error('duplicate')}""")
    ev("setTab('settings')")
    p.fill("#token",os.environ["EDITOR_KEY"])
    p.click("[data-action=seed]")
    p.wait_for_function("shared?.rev===1")
    url="http://127.0.0.1:3212/api/notebook"
    assert p.request.get(url).status==401
    for key,status in [("VIEW_KEY",403),("EDITOR_KEY",409)]:
        headers={"Authorization":"Bearer "+os.environ[key]}
        assert p.request.get(url,headers=headers).json()["book"]["farms"][0]["logs"][1]["area"]==4
        assert p.request.put(url,headers=headers,data={"book":ev("db"),"rev":0}).status==status
    assert not errors,errors
    print("Field notebook tests passed")
