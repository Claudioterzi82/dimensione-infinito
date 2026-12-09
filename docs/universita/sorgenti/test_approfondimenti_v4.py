from pathlib import Path
import json, hashlib, subprocess, threading, functools, urllib.parse
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
u=Path(__file__).resolve().parents[1]; root=u.parents[1]
langs=("it","en","fr","es","ru")
archive=u/"versioni/ZZ_SUPERATO_2026-12-09_v3.0.0"
manifest=json.loads((u/"MANIFEST.json").read_text(encoding="utf-8"))
oldm=json.loads((archive/"MANIFEST.json").read_text(encoding="utf-8"))
assert manifest["version"]=="4.0.0"
def sha(b):return hashlib.sha256(b).hexdigest()
for e in oldm["files"]:
    n=e["path"]
    p=u/"ZZ_SUPERATO_2026-12-09_index_v3.0.0.html" if n=="index.html" else archive/n if n.startswith("dati/") or n=="CONTINUITA.md" else u/n
    assert sha(p.read_bytes())==e["sha256"],n
for e in manifest["files"]:assert sha((u/e["path"]).read_bytes())==e["sha256"],e["path"]
ds={}
for l in langs:
    old=json.loads((archive/"dati"/(l+".json")).read_text(encoding="utf-8"))
    data=json.loads((u/"dati"/(l+".json")).read_text(encoding="utf-8"))
    assert len(data["chapters"])==35
    for a,b in zip(old["chapters"],data["chapters"]):
        assert a["id"]==b["id"] and a["lesson"]==b["lesson"] and a["activities"]==b["activities"]
        assert all(a[k]==b[k] for k in a if k!="sources")
        assert set(a["sources"])<=set(b["sources"])
        st=b["study4"]
        assert st["reading"]["id"] in data["sources"]
        assert len(st["rubric"])==4 and len(st["concept"].split())>=10 and len(st["case"].split())>=10
    assert len({c["study4"]["concept"] for c in data["chapters"]})==35
    assert len({c["study4"]["case"] for c in data["chapters"]})==35
    assert data["worksheets"]==old["worksheets"] and data["voiceCards"]==old["voiceCards"]
    ds[l]=data
    print("DATA",l,"35 original lessons + studies and cases; 175 original activities unchanged",flush=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(root/"docs")))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/universita/"
try:
    with sync_playwright() as pw:
        browser=None
        for channel in ("msedge","chrome",None):
            try:browser=pw.chromium.launch(headless=True,**({"channel":channel} if channel else {}));break
            except Exception as e:print("launch",channel,str(e).splitlines()[0])
        assert browser
        ctx=browser.new_context(viewport={"width":390,"height":844},accept_downloads=True)
        page=ctx.new_page();errors=[];page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto(url+"index.html");page.wait_for_selector(".study4")
        for l,data in ds.items():
            page.locator("#lang").select_option(l)
            report=page.evaluate("""(data)=>{
            const a=(ok,m)=>{if(!ok)throw Error(m)};const list=document.querySelector('#chapterList'), article=document.querySelector('#article'),f=document.querySelector('#levelFilter');
            f.value='';f.dispatchEvent(new Event('change'));
            a(document.documentElement.lang===data.lang,'lang');
            let labs=0,acts=0,maps=0,rubrics=0;
            for(const c of data.chapters){
              const b=[...list.querySelectorAll('button')].find(x=>x.querySelector('span')?.textContent===c.id);a(b,c.id);b.click();
              a(article.querySelector('h2').textContent===c.title,'title');
              const ps=[...article.querySelectorAll(':scope > p')].map(e=>e.textContent);a(c.lesson.every(t=>ps.includes(t)),'old lesson');
              a(article.querySelector('.study-concept').textContent===c.study4.concept,'new concept');
              a(article.querySelector('.study-case').textContent===c.study4.case,'case');
              const selects=[...article.querySelectorAll('.study4 select')];a(selects.length===4,'rubric');
              selects.forEach(s=>{s.value='2';s.dispatchEvent(new Event('change'))});a(article.querySelector('.study4 output').textContent.startsWith('8/8'),'score 8');
              selects[0].value='0';selects[0].dispatchEvent(new Event('change'));a(article.querySelector('.study4 output').textContent.startsWith('6/8'),'score 6');rubrics+=2;
              const ac=[...article.querySelectorAll('.activity')];a(ac.length===5,'activities');
              for(const x of c.activities){const e=ac.find(y=>y.id===x.id);a(e&&e.textContent.includes(x.prompt),'activity prompt');acts++}
              labs++;
            }
            for(const c of data.chapters)for(const x of c.activities){const b=document.querySelector('.cell[data-id="'+x.id+'"]');a(b,'map button');b.click();a(article.querySelector('h2').textContent===c.title,'map chapter');a(article.querySelectorAll('.activity').length===1&&article.querySelector('.activity').id===x.id,'map activity');maps++}
            f.value='';f.dispatchEvent(new Event('change'));a(article.querySelectorAll('.activity').length===5,'clear filter');
            return {labs,acts,maps,rubrics,mobile:document.documentElement.scrollWidth<=innerWidth+1};
            }""",{"lang":l,"chapters":data["chapters"]})
            assert report["mobile"],l
            page.set_viewport_size({"width":1440,"height":1000});assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
            page.set_viewport_size({"width":390,"height":844})
            for a in page.locator("#files a").all():
                href=a.get_attribute("href");target=(u/urllib.parse.unquote(href)).resolve();assert target.is_file(),href
            print("BROWSER",l,report,flush=True)
        page.locator("#lang").select_option("it")
        page.locator('.cell[data-id="UM-31-03"]').click()
        page.locator("#article .activity input").check()
        page.locator("#reflection").fill("Nota fittizia di collaudo")
        page.locator("#action").fill("Azione fittizia")
        page.locator("#article .notes button").click()
        assert "Nota fittizia di collaudo" in page.locator("#entries").inner_text()
        page.locator("#sheets details").first.locator("summary").click()
        page.locator("#sheet-0-0").fill("Campo fittizio")
        page.locator("#question").fill("Domanda fittizia")
        page.locator("#compare").click()
        assert page.locator("#dialogue .voice-card").count()==2
        with page.expect_download() as di:page.locator("#prompt").click()
        brief=json.loads(Path(di.value.path()).read_bytes());assert len(brief["chapter"]["lesson"])==len(ds["it"]["chapters"][30]["lesson"])+2
        with page.expect_download() as di:page.locator("#export").click()
        b=Path(di.value.path()).read_bytes();j=json.loads(b);assert "UM-31-03" in j["done"] and j["sheets"]["it-0"][0]=="Campo fittizio"
        page.reload();assert "Nota fittizia di collaudo" in page.locator("#entries").inner_text()
        page.locator("#search").fill("nonexistentzzzz");assert page.locator("#chapterList button").count()==0
        page.locator("#search").fill("");assert page.locator("#chapterList button").count()==35
        q=browser.new_context(viewport={"width":390,"height":844}).new_page()
        q.on("pageerror",lambda e: errors.append(str(e)));q.goto(url+"index.html")
        q.locator("#import").set_input_files({"name":"backup.json","mimeType":"application/json","buffer":b})
        q.wait_for_function("document.getElementById('journalStatus').textContent.includes('importato')")
        assert "Nota fittizia di collaudo" in q.locator("#entries").inner_text()
        q.locator("#import").set_input_files({"name":"bad.json","mimeType":"application/json","buffer":b'{"schema":"invalid"}'})
        q.wait_for_function("document.getElementById('journalStatus').textContent.includes('non valido')")
        assert "Nota fittizia di collaudo" in q.locator("#entries").inner_text()
        assert not errors,errors
        browser.close()
finally:server.shutdown();server.server_close()
print("PASS: 175 study blocks, 175 applied cases, 875 activities, 875 map routes, 350 rubric updates; diary, export/restore, worksheets, dialogue, search, responsive layout, historical hashes.",flush=True)
