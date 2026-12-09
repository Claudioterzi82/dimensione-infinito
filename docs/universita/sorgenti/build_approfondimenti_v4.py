from pathlib import Path
import json,re,hashlib,shutil
U=Path(__file__).resolve().parents[1]
src=U/"sorgenti"
langs=("it","en","fr","es","ru")
oldref="d558d6d484367c5ca015e6cbe4101842bb6b946a"
archive=U/"versioni"/"ZZ_SUPERATO_2026-12-09_v3.0.0"
def sha(b):return hashlib.sha256(b).hexdigest()
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(b if isinstance(b,bytes) else b.encode("utf-8"))
def dump(p,d):write(p,json.dumps(d,ensure_ascii=False,indent=2)+"\n")
# Preserve exact old HTML in same directory so old relative links still work.
legacy=U/"ZZ_SUPERATO_2026-12-09_index_v3.0.0.html"
if not legacy.exists():
    manifest=json.loads((U/"MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["version"]=="3.0.0"
    for entry in manifest["files"]:
        f=U/entry["path"]
        assert sha(f.read_bytes())==entry["sha256"],entry["path"]
    write(legacy,(U/"index.html").read_bytes())
    for name in ("MANIFEST.json","CONTINUITA.md",*("dati/"+l+".json" for l in langs)):
        write(archive/name,(U/name).read_bytes())
    write(archive/"README.md","# Edizione 3.0.0 — archivio storico\n\nVersione intatta, precedente al 09/12/2026. L'HTML originale è disponibile due livelli sopra questa cartella: ZZ_SUPERATO_2026-12-09_index_v3.0.0.html. L'intero albero è conservato al commit "+oldref+". Il manifesto storico descrive i percorsi originali, non quelli di questa cartella.\n")
base=legacy.read_text(encoding="utf-8")
rows={}
for name in ("approfondimenti-v4.tsv","approfondimenti-v4b.tsv"):
    for line in (src/name).read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():continue
        n,*texts=line.split("\t")
        assert int(n) not in rows and len(texts)==5,(n,len(texts))
        rows[int(n)]=[t.split(" || ") for t in texts]
assert set(rows)==set(range(1,36))
assert all(len(p)==2 and all(x.strip() for x in p) for r in rows.values() for p in r)
# Sources: reference pages checked 2026-12-09; not a claim-level peer review.
new_sources={
"IDENT":{"title":"Stanford Encyclopedia of Philosophy — Personal Identity","url":"https://plato.stanford.edu/entries/identity-personal/"},
"EMO":{"title":"OpenStax Psychology 2e — 10.4 Emotion","url":"https://openstax.org/books/psychology-2e/pages/10-4-emotion"},
"METHOD":{"title":"Stanford Encyclopedia of Philosophy — Scientific Method","url":"https://plato.stanford.edu/entries/scientific-method/"},
"LOVE":{"title":"Stanford Encyclopedia of Philosophy — Love","url":"https://plato.stanford.edu/entries/love/"},
"MEM":{"title":"OpenStax Psychology 2e — 8.1 How Memory Functions","url":"https://openstax.org/books/psychology-2e/pages/8-1-how-memory-functions"},
"GRIEF":{"title":"American Psychological Association — Grief: coping with loss","url":"https://www.apa.org/helpcenter/grief"},
"CULT":{"title":"UNESCO — Cultural rights","url":"https://www.unesco.org/en/mondiacult/cultural-rights"},
"OER":{"title":"UNESCO — Open Educational Resources","url":"https://www.unesco.org/en/open-educational-resources"},
"HOUSE":{"title":"OHCHR — Right to adequate housing","url":"https://innovation.ohchr.org/ghro/right-to-housing.html"},
"CONSC":{"title":"Stanford Encyclopedia of Philosophy — Consciousness","url":"https://plato.stanford.edu/entries/consciousness/"},
"MEMPHIL":{"title":"Stanford Encyclopedia of Philosophy — Memory","url":"https://plato.stanford.edu/entries/memory/"}
}
# Specific guided readings (source id, exact article or topic). Original source IDs kept.
reading=[
("DU","Art. 1–2"),("DU","Art. 25"),("EMO","§ 10.4 · appraisal / physiological responses"),("OMS","Grounding / acting on values"),("IDENT","Personal identity: characterization and persistence"),
("FIN","Money and transactions / planning and managing finances"),("FIN","Planning and managing finances"),("FIN","Credit and debt"),("DU","Art. 23–24"),("ENV","Sustainable lifestyles and skills"),
("DU","Art. 18–19"),("MIL","Media and Information Literacy · access / evaluate"),("MIL","Advertising / misinformation"),("METHOD","Observation, experiment, hypothesis"),("AI","Transparency / human oversight"),
("DU","Art. 1 · normative context"),("LOVE","Union / concern / valuing"),("AI","Privacy and data protection"),("DU","Art. 8 · normative analogy, not a legal prescription"),("DU","Art. 20 / 27"),
("MEM","§ 8.1 · episodic / semantic memory"),("GRIEF","Coping with loss / no universal sequence"),("CULT","Participation in cultural life"),("OER","Access and quality of learning materials"),("HOUSE","Adequate housing / indicators"),
("DU","Art. 12 / 19"),("DU","Art. 21 / 25"),("ENV","Sustainable consumption / lifestyles"),("AI","Accountability / human oversight"),("MEMPHIL","Memory and personal identity · contrast with digital preservation"),
("CONSC","Science of consciousness / theoretical approaches"),("REL","Conflict / independence / dialogue"),("OMS","Grounding · practical context, not a cognitive experiment"),("FREE","Compatibilism / moral responsibility"),("MEAN","Subjective / objective theories of meaning")]
ui={
"it":{"edition":"Edizione 4.0 · approfondimento critico · 9 dicembre 2026","position":"Progetto culturale indipendente, non ateneo accreditato. Le lezioni sono materiali introduttivi e di approfondimento; revisione disciplinare, pedagogica e linguistica indipendente ancora necessaria.","aim":"Obiettivo verificabile","study":"Approfondimento critico","case":"Laboratorio di applicazione","read":"Lettura guidata","note":"Le fonti sono punti di partenza verificati come riferimenti pertinenti: distinguere norme, spiegazioni, evidenze e ipotesi. La lettura non certifica ogni affermazione della lezione.","rubric":"Autovalutazione · 0–2 per criterio","criteria":["Concetti definiti correttamente","Applicazione concreta e motivata","Fonte o evidenza identificabile","Alternativa, limite o possibile errore esplicitato"],"scores":["0 · manca","1 · parziale","2 · completo"],"feedback":"Punteggio orientativo, non certificazione. Se un criterio è inferiore a 2, rivedi quella parte.","counter":"Controprova: cerca un caso in cui il criterio o la spiegazione non basti; indica che cosa cambierebbe la conclusione.","legacy":"Edizione 3.0.0 integrale (archivio)","tac":"TAC ∞ · Accademia delle Possibilità","culture":"Terzo Sguardo","report":"Registro della revisione","goal":"Applicare al caso il concetto della lezione e motivare una conclusione controllabile."},
"en":{"edition":"Edition 4.0 · critical studies · 9 December 2026","position":"Independent cultural project, not an accredited university. Introductory and advanced reading materials; independent disciplinary, pedagogical and linguistic review still needed.","aim":"Observable learning objective","study":"Critical study","case":"Applied workshop","read":"Guided reading","note":"References were checked for relevance as starting points. Distinguish norms, explanations, evidence and hypotheses. A reading does not certify every claim in the lesson.","rubric":"Self-assessment · 0–2 per criterion","criteria":["Concepts accurately defined","Concrete, reasoned application","Identifiable source or evidence","Alternative, limitation or possible error stated"],"scores":["0 · missing","1 · partial","2 · complete"],"feedback":"Indicative score, not certification. Revise any criterion below 2.","counter":"Counterexample: seek a case where the criterion or explanation is insufficient; state what would change your conclusion.","legacy":"Complete edition 3.0.0 (archive)","tac":"TAC ∞ · Academy of Possibilities","culture":"Terzo Sguardo","report":"Revision record","goal":"Apply the lesson concept to the case and justify a checkable conclusion."},
"fr":{"edition":"Édition 4.0 · approfondissement critique · 9 décembre 2026","position":"Projet culturel indépendant, non établissement accrédité. Lectures d’initiation et d’approfondissement ; révision disciplinaire, pédagogique et linguistique indépendante encore nécessaire.","aim":"Objectif observable","study":"Approfondissement critique","case":"Atelier d’application","read":"Lecture guidée","note":"Les références ont été vérifiées comme points de départ pertinents. Distinguez normes, explications, preuves et hypothèses. Une lecture ne certifie pas chaque affirmation.","rubric":"Autoévaluation · 0–2 par critère","criteria":["Concepts correctement définis","Application concrète et motivée","Source ou preuve identifiable","Alternative, limite ou erreur possible explicitée"],"scores":["0 · absent","1 · partiel","2 · complet"],"feedback":"Score indicatif, non certification. Révisez tout critère inférieur à 2.","counter":"Contre-exemple : cherchez un cas où le critère ou l’explication ne suffit pas ; indiquez ce qui modifierait la conclusion.","legacy":"Édition 3.0.0 intégrale (archive)","tac":"TAC ∞ · Académie des Possibles","culture":"Terzo Sguardo","report":"Registre de révision","goal":"Appliquer le concept au cas et justifier une conclusion vérifiable."},
"es":{"edition":"Edición 4.0 · estudio crítico · 9 de diciembre de 2026","position":"Proyecto cultural independiente, no universidad acreditada. Materiales introductorios y de profundización; revisión disciplinaria, pedagógica y lingüística independiente aún necesaria.","aim":"Objetivo observable","study":"Estudio crítico","case":"Taller de aplicación","read":"Lectura guiada","note":"Referencias comprobadas como puntos de partida pertinentes. Distingue normas, explicaciones, pruebas e hipótesis. Una lectura no certifica todas las afirmaciones.","rubric":"Autoevaluación · 0–2 por criterio","criteria":["Conceptos definidos correctamente","Aplicación concreta y razonada","Fuente o prueba identificable","Alternativa, límite o error posible explícito"],"scores":["0 · ausente","1 · parcial","2 · completo"],"feedback":"Puntuación orientativa, no certificación. Revisa los criterios inferiores a 2.","counter":"Contraejemplo: busca un caso donde el criterio o explicación no baste; indica qué cambiaría la conclusión.","legacy":"Edición 3.0.0 íntegra (archivo)","tac":"TAC ∞ · Academia de las Posibilidades","culture":"Terzo Sguardo","report":"Registro de revisión","goal":"Aplicar el concepto al caso y justificar una conclusión comprobable."},
"ru":{"edition":"Издание 4.0 · критическое изучение · 9 декабря 2026 года","position":"Независимый культурный проект, не аккредитованный вуз. Вводные и углублённые материалы; необходима независимая предметная, педагогическая и языковая проверка.","aim":"Проверяемая учебная цель","study":"Критическое изучение","case":"Практикум","read":"Чтение с ориентиром","note":"Источники проверены как подходящие отправные точки. Различайте нормы, объяснения, доказательства и гипотезы. Ссылка не подтверждает каждое утверждение урока.","rubric":"Самооценка · 0–2 по критерию","criteria":["Понятия определены правильно","Конкретное обоснованное применение","Указан проверяемый источник или факт","Указана альтернатива, ограничение или ошибка"],"scores":["0 · отсутствует","1 · частично","2 · полностью"],"feedback":"Ориентировочная оценка, не сертификат. Пересмотрите критерий ниже 2.","counter":"Контрпример: найдите случай, где критерий или объяснение недостаточны; укажите, что изменит вывод.","legacy":"Полное издание 3.0.0 (архив)","tac":"TAC ∞ · Академия возможностей","culture":"Terzo Sguardo","report":"Журнал изменений","goal":"Применить понятие к случаю и обосновать проверяемый вывод."}
}
data={}
for j,l in enumerate(langs):
    old=json.loads((archive/"dati"/(l+".json")).read_text(encoding="utf-8"))
    assert len(old["chapters"])==35
    old["version"]="4.0.0"
    old["previous_edition"]="3.0.0"
    old["sources"].update(new_sources)
    old["sources"]["ENV"]["url"]="https://www.unep.org/en/what-we-do/finance-and-economic-transformations/scp-and-circularity/sustainable-lifestyles-and"
    old["studyUI"]=ui[l]
    for c in old["chapters"]:
        n=int(c["id"][-2:])
        a,b=rows[n][j];sid,topic=reading[n-1]
        assert sid in old["sources"]
        if sid not in c["sources"]:c["sources"].append(sid)
        c["study4"]={"concept":a,"case":b,"reading":{"id":sid,"topic":topic},"objective":ui[l]["goal"],"counterexample":ui[l]["counter"],"rubric":ui[l]["criteria"],"status":"editorial_review_pending"}
    old["provenance"]["v4"]={"date":"2026-12-09","baseline_commit":oldref,"status":"AI-assisted editorial extension; no independent academic or linguistic certification","scope":"35 concept extensions, 35 distinct applied cases and guided readings per language; former lessons and activities preserved; older adaptations remain shorter","source_review":"reference relevance checked, not exhaustive claim-level verification"}
    dump(U/"dati"/(l+".json"),old);data[l]=old
# Exact previous app + additive UI. Keep old activity IDs, storage schema and existing functions.
bundle=json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
s,n=re.subn(r'(<script type="application/json" id="bundle">).*?(</script>)',lambda m:m.group(1)+bundle+m.group(2),base,count=1,flags=re.S);assert n==1
style='''<style>.study4{margin:20px 0;padding:16px;border:1px solid var(--line);border-radius:14px;background:var(--card)}.study4 h3{margin-top:20px}.study4 h3:first-child{margin-top:0}.study4 fieldset{border:1px solid var(--line);border-radius:10px;padding:12px;min-width:0}.study4 label{display:block;margin:10px 0}.study4 select{max-width:100%;margin-top:4px}.study4 output{display:block;padding:10px 0;font-weight:650}.edition4{padding:10px 0}.edition4 a{margin-right:15px;display:inline-block} @media print{.study4 select{display:none}.study4{break-inside:auto}}</style>'''
s=s.replace("</head>",style+"</head>",1)
# Draw study block via safe text nodes, not HTML injection.
fn=r"""function drawStudy4(c,p){const a=c.study4,t=d().studyUI;if(!a||!t)return;const box=node('div',undefined,'study4');box.append(node('h3',t.aim),node('p',a.objective),node('h3',t.study),node('p',a.concept,'study-concept'),node('h3',t.case),node('p',a.case,'study-case'),node('p',a.counterexample));const ref=d().sources[a.reading.id];const r=node('p');r.append(node('b',t.read+': '),link(ref.title,ref.url),document.createTextNode(' — '+a.reading.topic));box.append(r,node('p',t.note,'small'));const f=node('fieldset');f.append(node('legend',t.rubric));const selects=[];for(let i=0;i<a.rubric.length;i++){const lab=node('label',a.rubric[i]);const sel=node('select');sel.id='rubric4-'+c.id+'-'+i;lab.htmlFor=sel.id;t.scores.forEach((v,j)=>sel.append(option(String(j),v)));lab.append(sel);f.append(lab);selects.push(sel)}const out=node('output');out.setAttribute('aria-live','polite');const update=()=>{out.textContent=selects.reduce((sum,x)=>sum+Number(x.value),0)+'/8 · '+t.feedback};selects.forEach(x=>x.onchange=update);update();f.append(out);box.append(f);p.append(box)}"""
needle="function drawArticle(){"
assert s.count(needle)==1
s=s.replace(needle,fn+"\n"+needle,1)
needle="c.lesson.forEach(x=>p.append(node('p',x)));"
assert s.count(needle)==1
s=s.replace(needle,needle+"drawStudy4(c,p);",1)
needle="function render(){"
assert s.count(needle)==1
fn2=r"""function drawEdition4(){const t=d().studyUI;if(!t)return;let el=$('edition4');if(!el){el=node('div',undefined,'edition4');el.id='edition4';$('intro').after(el)}el.replaceChildren(node('p',t.edition,'tag'),node('p',t.position,'small'),link(t.legacy,'ZZ_SUPERATO_2026-12-09_index_v3.0.0.html'),link(t.tac,'https://claudioterzi82.github.io/TAC-Infinity/academy/'+lang+'/'),link(t.culture,'https://terzosguardo.com/'+(lang==='it'?'':lang+'/')),link(t.report,'REVISIONE_2026-12-09_v4.md'));}"""
s=s.replace(needle,fn2+"\n"+needle,1)
needle="txt('intro',u.intro);";assert s.count(needle)==1
s=s.replace(needle,needle+"drawEdition4();",1)
# Include extended text in existing speech and dialogue export; no external model connected.
s=s.replace("[c.title,...c.lesson,c.example||''","[c.title,...c.lesson,c.study4?.concept||'',c.study4?.case||'',c.example||''",1)
s=s.replace("lesson:c.lesson,sources:c.sources.map","lesson:[...c.lesson,c.study4?.concept,c.study4?.case].filter(Boolean),sources:c.sources.map",1)
write(U/"index.html",s)
report="""# Università dell'Essere — revisione 4.0.0 · 2026-12-09

Ideazione e direzione: Claudio Terzi. Revisione editoriale assistita da ChatGPT.
Base immutabile: commit """+oldref+""".

## Motivazione
La risposta TypeSafe JEV-1.14.0 del 9 dicembre ha valutato le 35 lezioni italiane e le differenze quantitative fra lingue; ha suggerito mantenere la pubblicazione con revisione. Qualità educativa 2,84/4, profondità 2,01/4, fonti 1,66/4. Queste valutazioni sono consultive. La seconda richiesta di priorità non ha restituito un verdetto; non si attribuiscono a JEV valutazioni non ricevute.

## Modifiche
- 35 approfondimenti specifici e 35 casi applicativi per ciascuna delle cinque lingue (175 + 175). Il testo precedente e le 875 attività non sono cancellati né riscritti.
- Lettura guidata per capitolo, nuovi riferimenti disciplinari, aggiornamento URL UNEP, distinzione fra riferimenti normativi, spiegazioni e prova empirica.
- Obiettivo osservabile, ricerca di un controesempio e autovalutazione interattiva a quattro criteri (0–8) in ciascuna lezione. Non è un voto assegnato da un docente.
- Posizionamento esplicito, accesso all'edizione precedente, collegamenti TAC / Accademia e Terzo Sguardo nelle cinque lingue.
- Diario, ID, mappa, filtri, voce sintetica, schede, esportazione e importazione preesistenti restano nel codice; rubriche nuove non inviano dati né salvano punteggi.

## Fonti e limiti
Riferimenti controllati come pertinenti il 09/12/2026: ONU, OMS, OCSE/UE, UNESCO, UNEP, Stanford Encyclopedia of Philosophy, OpenStax, APA, OHCHR. La verifica di pertinenza non è una revisione sistematica di ogni frase. Le indicazioni tematiche delle letture possono essere in inglese. La parte nuova ha la stessa struttura nelle cinque lingue; le quattro edizioni precedenti sono adattamenti più brevi e non sono diventate traduzioni integrali. I PDF storici non sono modificati né presentati come PDF aggiornati. Non è un corso accreditato e non esistono prove di efficacia pedagogica. Revisione indipendente disciplinare, linguistica, accessibilità assistiva e valutazione dei risultati di apprendimento rimangono aperte. Non sono stati coinvolti altri revisori in questa revisione.

## Ripresa e conservazione
L'HTML 3.0.0 è copiato byte per byte accanto a index.html; dati e manifesto storici sono in versioni/ZZ_SUPERATO_2026-12-09_v3.0.0. Originali, PDF e ZIP non alterati. Il generatore può essere rieseguito dalle fonti archiviate. Modifiche future devono essere datate; non riscrivere gli originali.

Prossimo passo: controllo cieco per materia e lingua, correzioni documentate, nuove dispense stampabili integrali, valutazione su lettori volontari con consenso distinto.
"""
write(U/"REVISIONE_2026-12-09_v4.md",report)
manifest={"schema":"dimensione-universita/public/4","version":"4.0.0","author":"Claudio Terzi","date":"2026-12-09","previous_commit":oldref,"files":[]}
for f in sorted(U.rglob("*")):
    if f.is_file() and f.name!="MANIFEST.json" or f.is_file() and f!=U/"MANIFEST.json":
        if "__pycache__" in f.parts:continue
        b=f.read_bytes();manifest["files"].append({"path":f.relative_to(U).as_posix(),"bytes":len(b),"sha256":sha(b)})
dump(U/"MANIFEST.json",manifest)
print("BUILT",len(rows),"chapters x",len(langs),"languages; manifest",len(manifest["files"]),"files")
