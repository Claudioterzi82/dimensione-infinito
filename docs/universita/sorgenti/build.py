import pathlib,zipfile,hashlib,json,shutil,html,os,base64
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak
from reportlab.lib.pagesizes import A4
P=pathlib.Path('/mnt/data'); W=P/'Universita_Essere_build'; out=W/'release'; U=out/'universita'; old=out/'biblioteca'; dl=out/'downloads'
for x in [U/'originali',U/'moduli',U/'dati',old,dl]:x.mkdir(parents=True,exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
oldzip=P/'Dimensione_Infinito_Biblioteca_5_Lingue_v2.1.0.zip'
with zipfile.ZipFile(oldzip) as z:
 m=json.loads(z.read('manifest.json')); assert len(m['files'])==42
 for f in m['files']:assert sha(z.read(f['path']))==f['sha256']
 z.extractall(old)
shutil.copy2(oldzip,dl/oldzip.name)
orig=next(P.glob('Dimensione ∞ Umanit*html')); ob=orig.read_bytes(); (U/'originali/Dimensione_Umanita_2.0.0_originale.html').write_bytes(ob)
assert sha(ob)=='0b396a00adbcf448370b5e9c87f8327a65cd17cacc882f8861ff0352bca7c7b7'
# Preserve public original continuity kit separately. Do not copy any private or third-party narrative archive.
publickit=P/'Dimensione_Infinito_KIT_PUBBLICO_AUTONOMO_1.0.0.zip';shutil.copy2(publickit,U/'originali'/publickit.name)
conv=P/'Convergenza_Infinito_Public_v1.1.0.zip';shutil.copy2(conv,U/'originali'/conv.name)
ui=json.loads((W/'ui.json').read_text());data={}; voices={l:{} for l in ui}; rows={l:[] for l in ui}
for line in (W/'consciousness.tsv').read_text().splitlines():
 l,*r=line.split('|');rows[l].append(r)
for line in (W/'voices.tsv').read_text().splitlines():
 l,id,v,q,c=line.split('|');voices[l][id]={'virtue':v,'question':q,'counter':c}
meta={'bruno':{'symbol':'✶','source':'Stanford Encyclopedia of Philosophy — Giordano Bruno','url':'https://plato.stanford.edu/entries/bruno/'},'montagnier':{'symbol':'◇','source':'Nobel Prize — Luc Montagnier, Facts (2008); the award does not validate unrelated hypotheses.','url':'https://www.nobelprize.org/prizes/medicine/2008/montagnier/facts/'},'raffaello':{'symbol':'∞','source':'Claudio Terzi — R³∞, Il Libro Improbabile, cap. 12 (original fictional character)'},'kaos':{'symbol':'⬡','source':'Claudio Terzi — R³∞, Il Libro Improbabile, cap. 12 (original fictional character)'},'lila':{'symbol':'❋','source':'Claudio Terzi — R³∞, Il Libro Improbabile, cap. 12 (original fictional character)'},'architetti':{'symbol':'⌘','source':'Claudio Terzi — R³∞, Il Libro Improbabile, pp. 109–110 (original fictional characters)'}}
extra={'FREE':{'title':'Stanford Encyclopedia of Philosophy — Free Will','url':'https://plato.stanford.edu/entries/freewill/'},'REL':{'title':'Stanford Encyclopedia of Philosophy — Religion and Science','url':'https://plato.stanford.edu/entries/religion-science/'},'MEAN':{'title':'Stanford Encyclopedia of Philosophy — The Meaning of Life','url':'https://plato.stanford.edu/entries/life-meaning/'}}
# Original new readings are invitations to further study, not medical or metaphysical conclusions.
source_sets=[['MIL'],['REL','DU'],['OMS'],['FREE','DU'],['MEAN','DU']]
for lang in ui:
 d=json.loads((old/lang/'curriculum.json').read_text());assert len(d['chapters'])==30 and all(len(w['fields'])==5 for w in d['worksheets'])
 d['sources']['ENV']['url']='https://www.unep.org/topics/finance-and-economic-transformations/scp-and-circularity/sustainable-lifestyles-and-skills'
 d['sources'].update(extra)
 for i,r in enumerate(rows[lang],31):
  title,lesson,example,*qs,caution=r
  assert len(qs)==5
  id=f'UM-{i:02}';d['chapters'].append({'id':id,'area':'VII','title':title,'lesson':[lesson],'example':example,'caution':caution,'sources':source_sets[i-31],'activities':[{'id':id+'-'+level['id'],'level':level['id'],'title':level['name'],'prompt':q} for q,level in zip(qs,d['levels'])]})
 groups=[list(range(1,6)),list(range(6,11)),list(range(11,16)),list(range(16,21)),list(range(21,26)),list(range(31,36)),list(range(26,31))]
 d['territories']=[{'id':str(i+1),'name':ui[lang]['areas'][i],'ids':[f'UM-{n:02}' for n in group]} for i,group in enumerate(groups)]
 d['ui']=ui[lang];d['voiceCards']=voices[lang];d['voiceMeta']=meta;d['voiceNames']=['Giordano Bruno','Luc Montagnier','Raffaello','KAOS','Lila',{'it':'Gli Architetti','en':'The Architects','fr':'Les Architectes','es':'Los Arquitectos','ru':'Архитекторы'}[lang]];d['version']='3.0.0';d['previous_edition']='2.1.0';d['schema']='dimensione-infinito/universita/3'
 d['provenance']={'previous_manifest_sha256':sha((old/'manifest.json').read_bytes()),'uploaded_html_sha256':sha(ob),'original_source':'../originali/Dimensione_Umanita_2.0.0_originale.html','new_chapters':'UM-31–UM-35: original educational texts, AI-assisted multilingual edition, independent linguistic and pedagogical review pending.','voice_basis':'Six perspectives adapted from Stanza delle Voci 0.4.0; no original private manuscript redistributed; scripted prompts, no real-person simulation.'}
 assert len(d['chapters'])==35 and len({a['id'] for c in d['chapters'] for a in c['activities']})==175
 # No unchanged curriculum data removed; v2.1 is preserved separately.
 (U/'dati'/f'{lang}.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');data[lang]=d
# Add download links to the original public continuity packages without changing the historical resources.
app=(W/'app.html').read_text();app=app.replace("[u.history,'CONTINUITA.md']", "[u.history,'CONTINUITA.md'],['Convergenza ∞ v1.1','originali/Convergenza_Infinito_Public_v1.1.0.zip'],['Progetto Umanità · 1.0','originali/Dimensione_Infinito_KIT_PUBBLICO_AUTONOMO_1.0.0.zip']")
(U/'index.html').write_text(app.replace('__BUNDLE__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')),encoding='utf-8')
# New PDF module per language. Original PDFs in biblioteca are not modified.
fontdir=pathlib.Path('/usr/share/fonts/truetype/dejavu');pdfmetrics.registerFont(TTFont('DJ',str(fontdir/'DejaVuSans.ttf')));pdfmetrics.registerFont(TTFont('DJB',str(fontdir/'DejaVuSans-Bold.ttf')))
st={'title':ParagraphStyle('title',fontName='DJB',fontSize=24,leading=30,textColor=colors.HexColor('#17243a'),spaceAfter=18),'h':ParagraphStyle('h',fontName='DJB',fontSize=17,leading=22,textColor=colors.HexColor('#2549a4'),spaceAfter=13),'label':ParagraphStyle('label',fontName='DJB',fontSize=10.5,leading=14,textColor=colors.HexColor('#2549a4'),spaceBefore=7,spaceAfter=3),'p':ParagraphStyle('p',fontName='DJ',fontSize=11,leading=16,spaceAfter=9),'small':ParagraphStyle('small',fontName='DJ',fontSize=8.5,leading=12,textColor=colors.HexColor('#526077'),spaceAfter=5)}
def pp(t,style='p'):return Paragraph(html.escape(str(t)),st[style])
def footer(c,doc):
 c.setStrokeColor(colors.HexColor('#d3d9e3'));c.line(42,43,A4[0]-42,43);c.setFont('DJ',8);c.setFillColor(colors.HexColor('#526077'));c.drawString(42,28,'DIMENSIONE ∞ · Claudio Terzi · CC BY 4.0');c.drawRightString(A4[0]-42,28,str(doc.page))
for lang,d in data.items():
 u=ui[lang]; story=[pp('DIMENSIONE ∞','label'),pp(u['title'],'title'),pp(u['areas'][5],'h'),pp(u['sub']),pp(u['intro']),pp(u['origin'],'small'),Spacer(1,14)]
 for c in d['chapters'][-5:]:story.append(pp(c['id']+' — '+c['title'],'p'))
 story.extend([Spacer(1,12),pp(u['sources'],'label'),pp('Stanford Encyclopedia of Philosophy · UNESCO · UN · WHO','small'),PageBreak()])
 for i,c in enumerate(d['chapters'][-5:]):
  story.extend([pp(c['id'],'label'),pp(c['title'],'h')]);story.extend(pp(t) for t in c['lesson']);story.extend([pp(u['example'],'label'),pp(c['example']),pp(u['activities'],'label')]);
  for a in c['activities']:story.extend([pp(a['level']+' · '+a['title'],'label'),pp(a['prompt'])])
  story.extend([pp(u['caution']+': '+c['caution'],'small'),pp(u['sources']+': '+', '.join(c['sources']),'small')]);
  for s in c['sources']:story.append(pp(d['sources'][s]['title']+' — '+d['sources'][s]['url'],'small'))
  if i<4:story.append(PageBreak())
 SimpleDocTemplate(str(U/'moduli'/f'{lang}.pdf'),pagesize=A4,leftMargin=42,rightMargin=42,topMargin=42,bottomMargin=58,title=u['title']+' — '+u['areas'][5],author='Claudio Terzi').build(story,onFirstPage=footer,onLaterPages=footer)
(U/'CONTINUITA.md').write_text(f'''# DIMENSIONE ∞ — Università dell’Essere v3.0.0\nClaudio Terzi, 8 dicembre 2026.\n\n## Conservazione\n- File fornito da Claudio: `originali/Dimensione_Umanita_2.0.0_originale.html`, byte per byte, SHA-256 `{sha(ob)}`. La grafica e le funzioni originali non sono state modificate. I font esterni opzionali e le voci di sistema possono richiedere rete.\n- Biblioteca 2.1.0: 42 file del manifesto verificati, conservati sotto `biblioteca/` e nello ZIP storico. Il curricolo italiano dei primi 30 capitoli è quello dell'edizione precedente; l'HTML originale è disponibile separatamente. Le quattro edizioni estere restano adattamenti didattici, non traduzioni integrali.\n- Kit pubblico 1.0 e Convergenza 1.1, originali ZIP conservati; non si eseguono automaticamente gli script di pubblicazione.\n- La Soglia 0.4, Santuario 3D, opere narrative private e Fillory sono conservati nei loro archivi precedenti, non pubblicati qui. Nessuna licenza privata viene estesa automaticamente.\n\n## Nuova struttura\nSette territori, 35 capitoli, 175 attività per lingua, 875 istanze di esercizio multilingue. Nuovi capitoli UM-31–35: coscienza, spiritualità plurale, attenzione, libero arbitrio, mortalità. Gli ID precedenti restano identici. Le 7 schede sono presenti in tutte e cinque le lingue. Le sei Voci offrono confronto guidato e un brief scaricabile per un assistente esterno; non simulano persone reali come autentiche, non includono un modello generativo. I cinque moduli PDF nuovi contengono le lezioni 31–35.\n\n## Uso\nEstrarre lo ZIP; aprire INIZIA_QUI.html, poi entrare nell'Università. Per il diario si consiglia un server HTTP locale, ad esempio `python -m http.server 8765 --bind 127.0.0.1` dalla cartella estratta. Aprire http://127.0.0.1:8765/universita/. La memoria è locale non cifrata, non sincronizzata; backup JSON esportabile. I vecchi quaderni restano indipendenti; la nuova pagina legge i segni completati e le schede italiane del quaderno originale se accessibili nello stesso origin e non ancora presenti nella nuova memoria. I diari v2.1 possono essere importati esplicitamente tramite il loro backup JSON. Non sovrascrive i dati dei quaderni precedenti. Nessun dato personale è incluso. Le schede importate dallo stesso backup sostituiscono le corrispondenti schede locali; note e progressi vengono uniti, conflitti tra note bloccati.\n\n## Licenza e revisione\nNuovi materiali educativi: CC BY 4.0; codice nuovo MIT. Fonti esterne sono riferimenti, non licenze su opere altrui. Revisione linguistica, pedagogica e accessibilità assistiva indipendente ancora da svolgere. Università è una denominazione culturale: progetto educativo indipendente, non ateneo accreditato, nessun titolo riconosciuto. Nessuna prova di coscienza artificiale o efficacia clinica.\n''',encoding='utf-8')
(out/'INIZIA_QUI.html').write_text('''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Dimensione ∞</title><style>body{font:18px/1.6 system-ui;max-width:760px;padding:24px;margin:auto;color:#17243a;background:#faf9f5}h1{font:3em Georgia}a{display:block;color:#2549a4;padding:12px 0}</style><h1>Dimensione ∞</h1><p>Università dell’Essere · v3.0.0 · Claudio Terzi</p><a href="universita/index.html">Entra nell’Università · Enter the University</a><a href="biblioteca/index.html">Biblioteca v2.1 · Library</a><a href="universita/originali/Dimensione_Umanita_2.0.0_originale.html">Quaderno originale integrale</a><a href="universita/CONTINUITA.md">Registro di continuità</a><p>Apri localmente dopo aver estratto l’intera cartella. Per il diario, esporta un backup. Tutti i nuovi testi sono presenti in cinque lingue.</p></html>''',encoding='utf-8')
manifest={'schema':'dimensione-universita/manifest/3','version':'3.0.0','author':'Claudio Terzi','date':'2026-12-08','original_html_sha256':sha(ob),'previous_zip_sha256':sha(oldzip.read_bytes()),'files':[]}
for p in sorted(out.rglob('*')):
 if p.is_file() and p.name!='MANIFEST_MASTER.json':manifest['files'].append({'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())})
(out/'MANIFEST_MASTER.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print('Built',len(manifest['files']),'files; HTML', (U/'index.html').stat().st_size)
