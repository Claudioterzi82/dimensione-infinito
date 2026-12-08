import http.server, threading, functools, pathlib, json, hashlib, tempfile, time, urllib.parse, mimetypes
from playwright.sync_api import sync_playwright
root=pathlib.Path('/mnt/data/Universita_Essere_build/release'); handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)); server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler);threading.Thread(target=server.serve_forever,daemon=True).start();base='https://universita-test.invalid'
def route_local(route):
 rel=urllib.parse.unquote(urllib.parse.urlparse(route.request.url).path).lstrip('/')
 f=(root/rel).resolve()
 if f.is_relative_to(root.resolve()) and f.is_file():route.fulfill(status=200,content_type=mimetypes.guess_type(str(f))[0] or 'application/octet-stream',body=f.read_bytes())
 else:route.fulfill(status=404,body='not found')
results=[]
def ok(label,condition):
 assert condition,label
 results.append(label)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);ctx=browser.new_context(viewport={'width':1366,'height':920},accept_downloads=True);ctx.route(base+'/**',route_local);page=ctx.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)));content=(root/'universita/index.html').read_text();mock="""Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>{window.__store[k]=String(v)},removeItem:k=>{delete window.__store[k]}}});window.__store=Object.create(null);""";page.evaluate(mock);page.set_content(content);page.wait_for_selector('.cell');
 ok('175 map cells',page.locator('.cell').count()==175);ok('35 chapters',page.locator('#chapterList button').count()==35);ok('7 territories',page.locator('.territory').count()==7);ok('7 worksheets',page.locator('#sheets details').count()==7)
 page.screenshot(path='/mnt/data/Universita_Essere_build/anteprima_desktop.png',full_page=False)
 for l in ['en','fr','es','ru','it']:
  page.locator('#lang').select_option(l);ok(l+' language',page.locator('html').get_attribute('lang')==l);ok(l+' activities',page.locator('.cell').count()==175);ok(l+' sheets',page.locator('#sheets details').count()==7);ok(l+' 35 chapters',page.locator('#chapterList button').count()==35)
  for a in page.locator('#files a').all():
   href=a.get_attribute('href');f=(root/'universita'/href).resolve();ok(l+' link '+href,f.is_relative_to(root.resolve()) and f.is_file())
 page.locator('.cell[data-id="UM-31-03"]').click();ok('map opens new chapter', 'Coscienza' in page.locator('#article h2').inner_text());ok('level filter',page.locator('#article .activity').count()==1)
 page.locator('#article input[type=checkbox]').check();ok('progress update','1 / 175' in page.locator('#progressText').inner_text());page.locator('#reflection').fill('Riflessione di collaudo');page.locator('#action').fill('Azione di prova');page.locator('#article .notes button').click();ok('save note','Riflessione di collaudo' in page.locator('#entries').inner_text());
 page.locator('#sheets details').first.locator('summary').click();page.locator('#sheet-0-0').fill('Campo di collaudo');page.locator('#question').fill('Come posso scegliere?');page.locator('#compare').click();ok('two voices',page.locator('#dialogue .voice-card').count()==2);page.locator('#synthesis').fill('Sintesi di prova');page.locator('#saveDialogue').click();ok('save synthesis','Sintesi di prova' in page.locator('#entries').inner_text());
 with page.expect_download() as di:page.locator('#prompt').click()
 j=json.loads(pathlib.Path(di.value.path()).read_text());ok('AI brief',j['question']=='Come posso scegliere?' and len(j['voices'])==2 and j['chapter']['id']=='UM-31')
 with page.expect_download() as di:page.locator('#export').click()
 backup=pathlib.Path(di.value.path()).read_bytes();s=json.loads(backup);ok('backup content',s['done']==['UM-31-03'] and len(s['notes'])==2 and s['sheets']['it-0'][0]=='Campo di collaudo')
 saved=page.evaluate('JSON.stringify(window.__store)');page=ctx.new_page();page.on('pageerror',lambda e: errors.append(str(e)));page.evaluate(mock);page.evaluate('(s)=>{window.__store=JSON.parse(s)}',saved);page.set_content(content);page.wait_for_selector('.cell');ok('simulated storage after reopen','1 / 175' in page.locator('#progressText').inner_text());ok('note after reload','Sintesi di prova' in page.locator('#entries').inner_text());page.locator('#sheets details').first.locator('summary').click();ok('sheet after reload',page.locator('#sheet-0-0').input_value()=='Campo di collaudo');
 # Restore on a second empty context
 ctx2=browser.new_context(viewport={'width':390,'height':844});ctx2.route(base+'/**',route_local);q=ctx2.new_page();q.on('pageerror',lambda e:errors.append(str(e)));q.evaluate(mock);q.set_content(content);q.wait_for_selector('.cell');q.locator('#import').set_input_files({'name':'backup.json','mimeType':'application/json','buffer':backup});q.wait_for_function("document.getElementById('journalStatus').textContent.includes('importato')");ok('backup restored','1 / 175' in q.locator('#progressText').inner_text());ok('backup notes','Sintesi di prova' in q.locator('#entries').inner_text());
 q.locator('#import').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{"schema":"invalid"}'});q.wait_for_function("document.getElementById('journalStatus').textContent.includes('non valido')");ok('invalid backup non destructive','Sintesi di prova' in q.locator('#entries').inner_text());
 q.locator('#import').set_input_files({'name':'old.json','mimeType':'application/json','buffer':json.dumps({'schema':'dimensione-infinito/journal/2.1','language':'it','entries':[{'date':'2026-12-01T10:00:00Z','text':'Nota storica di prova'}]}).encode()});q.wait_for_function("document.getElementById('journalStatus').textContent.includes('importato')");ok('previous v2.1 diary import','Nota storica di prova' in q.locator('#entries').inner_text());
 q.locator('#search').fill('nonexistentzzzz');ok('search empty',q.locator('#chapterList button').count()==0);q.locator('#search').fill('');ok('search reset',q.locator('#chapterList button').count()==35);q.locator('#areaFilter').select_option('6');ok('territory filter',q.locator('#chapterList button').count()==5);q.locator('#areaFilter').select_option('');
 for l in ['it','en','fr','es','ru']:
  q.locator('#lang').select_option(l);ok(l+' mobile no overflow',q.evaluate('document.documentElement.scrollWidth <= innerWidth+1'))
 q.locator('#lang').select_option('it');q.evaluate('window.scrollTo(0,0)');q.screenshot(path='/mnt/data/Universita_Essere_build/anteprima_mobile.png');ok('no JS errors',not errors);browser.close()
server.shutdown();print(json.dumps({'passed':len(results),'checks':results,'errors':errors},ensure_ascii=False,indent=2));(root/'VERIFICA_BROWSER.json').write_text(json.dumps({'passed':len(results),'checks':results,'errors':errors},ensure_ascii=False,indent=2)+'\n')
