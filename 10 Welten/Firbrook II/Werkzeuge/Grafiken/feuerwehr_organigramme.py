#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Firbrook – reproduzierbare Organigramme. Nur Python-Standardbibliothek.
Aufruf: python Firbrook_Feuerwehr_Organigramme.py [Ausgabeordner]
Erzeugt eine HTML-Gesamtansicht mit eingebetteten SVGs und einzelne SVG-Dateien.
"""
from pathlib import Path
from html import escape
import sys

GRAY='#8492a6'; PURPLE='#783B9D'; GOLD='#BA8010'; RED='#C52D39'; BLUE='#2165AD'; GREEN='#27834D'; SLATE='#64748B'; DARK='#475569'

def node(x,y,w,h,c,lines, sizes=None, bold=(0,), fg='white', radius=5, offsets=None):
    sizes=sizes or [12]+[10]*(len(lines)-1)
    offsets=offsets or ([17,32] if len(lines)==2 else [19,35,49] if len(lines)==3 else [17,32,46,59])
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{c}"/>'+''.join(f'<text x="{x+w/2}" y="{y+off}" fill="{fg}" text-anchor="middle" font-size="{sz}" font-weight="{"bold" if i in bold else "normal"}">{escape(t)}</text>' for i,(t,sz,off) in enumerate(zip(lines,sizes,offsets)))

def path(d, both=False, color=GRAY, dashed=False, arrow=True):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.7"'+(' stroke-dasharray="5 3"' if dashed else '')+(' marker-end="url(#'+('green' if color==GREEN else 'arrow')+')"' if arrow else '')+(' marker-start="url(#arrow)"' if both else '')+'/>'

def svg(w,h,content):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Arial, sans-serif"><defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto-start-reverse"><path d="M0 0 L6 3 L0 6Z" fill="{GRAY}"/></marker><marker id="green" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="{GREEN}"/></marker></defs>{content}</svg>'

def communication():
    s=''.join(path(d,True) for d in ['M180 64 V107','M180 171 V281','M180 337 V361 H59 V389','M180 337 V389','M180 361 H301 V389','M59 444 V471','M180 444 V471','M301 444 V471','M180 521 V549','M48 139 H14 V225 H22','M312 139 H346 V225 H338'])
    s+=node(48,12,264,52,PURPLE,['Integrierte Leitstelle','Außerhalb des Firbrooker Tals'],[13,10],offsets=[20,37],radius=6)
    s+=node(119,76,122,20,PURPLE,['TMO · Netzbetrieb'],[10],bold=(),offsets=[14],radius=4)
    s+=node(48,107,264,64,GOLD,['Einsatzleitung / ELW 1','C-, B- oder A-Dienst','2 Führungsassistenten'],[13,10,10],offsets=[18,34,48],radius=6)
    s+=node(22,198,139,62,SLATE,['FEZ Hauptwache','ab B 5 / Großschaden','Rückwärtige Führung'],[10,10,10],offsets=[16,31,45])
    s+=node(199,198,139,62,SLATE,['Fachberater','Anforderung über','die Leitstelle'],[10,10,10],offsets=[16,31,45])
    s+=node(48,281,264,56,RED,['Einsatzstellenfunk · DMO','Gruppen durch Einsatzleitung festgelegt'],offsets=[20,37])
    for i,x in enumerate([59,180,301],1):
        s+=node(x-54,389,108,55,RED,[f'Abschnitt {i}','Abschnittsleitung','eigene DMO-Gruppe'],[11,10,9],offsets=[19,34,46])
        s+=node(x-54,471,108,50,BLUE,['Fahrzeug- /','Gruppenführer'],[10,10],bold=(0,1),offsets=[20,34])
    s+=path('M59 521 V535 H301 V521 M180 535 V549',arrow=False)
    s+=node(25,549,310,66,GREEN,['Trupps · Maschinisten · Melder','Auftragsdurchführung und Rückmeldungen','Funk innerhalb der jeweiligen Einheit'],offsets=[20,38,53],radius=6)
    return svg(360,630,s)

def alarm():
    s=''.join(path(d) for d in ['M180 50 V72','M180 119 V141','M180 194 V218','M180 267 V283 H61 V306','M180 267 V306','M180 283 H299 V306','M61 367 V398','M180 367 V398','M299 367 V398','M61 455 V483 H120 V505','M180 455 V483 H120 V505','M299 455 V505','M120 562 V584 H180 V600','M299 562 V584 H180 V600'])
    for y,h,t,b,c in [(8,42,'Notruf / Brandmeldeanlage','Ereignis wird gemeldet',SLATE),(72,47,'Integrierte Leitstelle','Notrufannahme und Lagebewertung',PURPLE),(141,53,'Einsatzstichwort und AAO','Kräfte, Fahrzeuge und Führungsdienst',PURPLE),(218,49,'Digitale Alarmierung','Meldeempfänger / gegebenenfalls Sirene',PURPLE)]: s+=node(45,y,270,h,c,[t,b],radius=6)
    for x,t,a,b,c in [(61,'Hauptwache','Stufe 1','30 Aktive',BLUE),(180,'Hauptwache','Stufe 2','69 Aktive',BLUE),(299,'Führungsdienste','C / B / A','nach Stichwort',GOLD)]: s+=node(x-55,306,110,61,c,[t,a,b],[11,11,10],offsets=[17,34,48])
    for x,a,b,c in [(61,'Max. 2 Minuten','zur Wache','Erster Abmarsch'),(180,'Schnellstmöglich','zur Wache','Zweiter Abmarsch'),(299,'Direkte Anfahrt','mit KdoW','A-Dienst: Abholung')]: s+=node(x-55,398,110,57,DARK,[a,b,c],[10,10,10],bold=(),offsets=[16,30,44])
    s+=node(6,505,228,57,GREEN,['Hauptwache','Umkleiden · Fahrzeuge besetzen','Funktionsgerechte Besetzung'],[11,10,10],offsets=[17,33,46])
    s+=node(244,505,110,57,GOLD,['Führungskraft','fährt direkt zur','Einsatzstelle'],[10,10,10],offsets=[18,33,46])
    s+=node(45,600,270,40,GREEN,['Einsatzstelle','Zusammenführung der Einsatzkräfte'],offsets=[16,30])
    return svg(360,650,s)

def northwest():
    s=''.join(path(d) for d in ['M170 49 V75','M170 121 V147','M170 190 V205'])
    for y,h,t,b,c in [(5,44,'Leitstelle','Alarmierung nach Nähe und Kräftebedarf',PURPLE),(75,46,'Wache Nordwest','18 Aktive · keine Stufe 1 oder 2',BLUE),(147,43,'Fahrzeugbesetzung','LF 16 / TLF-WB',GREEN),(205,38,'Einsatzstelle im Westen','Erstangriff',GREEN)]: s+=node(40,y,260,h,c,[t,b],offsets=[16,30])
    return svg(340,248,s)

def aao():
    s=''.join(path(d) for d in ['M180 51 V75','M180 123 V140 H88 V158','M180 140 H272 V158','M88 206 V235','M272 206 V235','M88 300 V316 H180 V332','M272 300 V316 H180 V332','M180 388 V406 H88 V426','M180 406 H272 V426','M88 478 V491 H180 V510','M272 478 V491 H180 V510'])
    s+=node(40,5,280,46,PURPLE,['Einsatzstichwort','Brand · Technische Hilfe · Sonderlage'],offsets=[18,33])
    s+=node(40,75,280,48,DARK,['Auswahl nach Einsatzort','Objektplan und örtliche Sonderregelungen'],offsets=[19,34])
    for x,t,b,a,c in [(88,'Stadt','Bebautes Gebiet','HLF 20','LF 10 Ziegler'),(272,'Land','Unbefestigte Wege','LF 20 KatS','LF 10 Allrad')]:
        s+=node(x-82,158,164,48,BLUE,[t,b],offsets=[19,34])
        s+=node(x-82,235,164,65,RED,['Erster Abmarsch',a,'TLF 20/40 bei Brand'],[10,13,10],bold=(1,),offsets=[17,35,51])
        s+=node(x-82,426,164,52,BLUE,['Zweiter Abmarsch',c],[10,12],bold=(1,),offsets=[18,37])
    s+=node(40,332,280,56,GOLD,['Ergänzung nach Einsatzstichwort','ELW 1 · DLK · RW-K · GW-Boot','und weitere Sonderfahrzeuge'],offsets=[17,33,46])
    s+=node(40,510,280,43,GREEN,['Weitere Kräfte bei Bedarf','Nachforderung ausschließlich über Leitstelle'],offsets=[17,31])
    return svg(360,560,s)

def command():
    s=''.join(path(d) for d in ['M180 81 V112','M180 178 V209','M180 275 V306','M180 372 V403','M180 463 V488 H59 V514','M180 488 V514','M180 488 H301 V514'])
    s+=''.join(path(d,color=GREEN,dashed=True) for d in ['M305 403 H342 V242 H305','M305 209 H342 V145 H305','M305 112 H342 V48 H305'])
    for y,c,t,n,b in [(15,'#9A6710','A-Dienst','Kofi Lindqvist','Übergeordnete Einsatzleitung bei Großschaden'),(112,'#D99C16','B-Dienst · Wehrleitung','Ivy Cormier / Rhys Okafor','Größere Brände und Schadenslagen'),(209,RED,'C-Dienst · Zugführung','Fünf Zugführer im Wochenwechsel','Führung mehrerer Einheiten'),(306,SLATE,'Einsatzabschnittsleitung','Nach Bedarf durch Einsatzleitung eingesetzt','Führt zugewiesenen Einsatzabschnitt'),(403,BLUE,'Fahrzeug- / Gruppenführung','Führt die taktische Einheit','Verantwortung für die Mannschaft')]: s+=node(35,y,270,60 if y==403 else 66,c,[t,n,b],[13,10,9.5],fg='#181818' if y==112 else 'white',radius=6)
    for x,t,a,b in [(59,'Trupps','Angriffs-, Wasser-','und Schlauchtrupp'),(180,'Maschinist','Fahrzeug, Pumpe','und Aggregate'),(301,'Melder','Meldungen und','Einzelaufträge')]: s+=node(x-54,514,108,70,GREEN,[t,a,b],offsets=[20,37,51])
    s+=node(35,609,290,44,DARK,['Grundsatz: Führungsebene nicht überspringen','Nur tatsächlich eingesetzte Ebenen durchlaufen'],[11,10],offsets=[18,33])
    return svg(360,665,s)

def transfer():
    s=''.join(path(d) for d in ['M170 51 V88','M170 131 V168','M170 211 V248'])
    for y,c,t,b in [(8,BLUE,'Gruppenführer des ersten Fahrzeugs','Führt zunächst die Einsatzstelle'),(88,RED,'C-Dienst','Übernimmt nach Eintreffen'),(168,'#D99C16','B-Dienst','Übernimmt bei größeren Schadenslagen'),(248,'#9A6710','A-Dienst','Übernimmt bei Großschadenslagen')]: s+=node(25,y,290,43,c,[t,b],fg='#181818' if y==168 else 'white')
    for y in [70,150,230]: s+=node(99,y-10,142,19,SLATE,['Lageeinweisung / Übergabe'],[9],bold=(),offsets=[13],radius=4)
    return svg(340,305,s)

def rear():
    s=''.join(path(d,True) for d in ['M180 55 V96','M180 153 V175 H90 V201','M180 175 H270 V201'])
    s+=node(45,5,270,50,GOLD,['Einsatzleitung am ELW 1','Technisch-taktische Gesamtverantwortung'],[13,10],offsets=[19,36])
    s+=node(45,96,270,57,SLATE,['Feuerwehreinsatzzentrale','Kräfteübersicht · Lagebild · Einsatztagebuch','Nachforderungen und Verbindungen'],offsets=[18,34,47])
    s+=node(5,201,170,63,PURPLE,['Leitstelle','Alarmierung','Disposition'],offsets=[18,36,50])
    s+=node(185,201,170,63,DARK,['Verwaltungsstab','Unter der Bürgermeisterin','Einberufung durch Amt 37'],offsets=[18,36,50])
    return svg(360,270,s)

AAO=[
('Brand','B 1','LF, TLF 20/40','–','GF'),('Brand','B 2','ELW 1, LF, TLF 20/40','2. LF','C'),('Brand','B 3','ELW 1, LF, TLF 20/40, DLK','2. LF','C'),('Brand','B BMA','ELW 1, LF, TLF 20/40, DLK','–','C'),('Brand','B 4','wie B 3','2. LF, anderes Paar','B'),('Brand','B 5','wie B 3','wie B 4, AB Atemschutz, AB Hygiene, GW-L','B + A'),('Brand','B Wald','ELW 1, LF 20 KatS, TLF 20/40; im Westen TLF-WB','LF 10 Allrad, AB Wasser, AB Waldbrand, AB Schlauch','C'),
('Techn. Hilfe','TH 1','LF oder HLF 20','RW-K / WLF-Kran, GW-L nach Bedarf','GF'),('Techn. Hilfe','TH 2','ELW 1, LF, TLF 20/40','–','C'),('Techn. Hilfe','TH 3','ein LF','–','GF'),('Techn. Hilfe','TH 4','ELW 1, LF, TLF 20/40, RW-K','2. LF','C'),('Techn. Hilfe','TH 5 / 6','wie TH 4','2. LF, WLF-Kran, GW-L','B'),
('Sonderlagen','TH Person im Wasser','ELW 1, GW-Boot, HLF 20','Rettungsdienst, Bergwachttaucher','C'),('Sonderlagen','TH Unwetter','ELW 1 bei Flächenlage, Fahrzeuge nach Lage, AB Bau/Unwetter','RW-K, Notstromanhänger, GW-L','B bei Flächenlage'),('Sonderlagen','TH Hochwasser','ELW 1, LF 20 KatS, GW-Boot, AB Hochwasser','WLF mit weiteren AB, GW-L','B'),('Sonderlagen','TH U Chemie','ELW 1, HLF 20, AB Gefahrgut/Umwelt, AB Dekon','AB Atemschutz/Strahlenschutz, Messkräfte des Landes','B'),('Sonderlagen','S MANV','ELW 1, HLF 20, AB MANV/BHP 50, GW-L','Rettungsdienst, Hilfsorganisationen','B mit Rettungsdienst')]

DIAGRAMS={'01_Einsatzstellenkommunikation':communication,'02_Alarmierungskette':alarm,'02a_Wache_Nordwest':northwest,'03_Ausrueckordnung':aao,'04_Befehlskette':command,'04a_Uebernahme_Einsatzleitung':transfer,'05_Rueckwaertige_Fuehrung':rear}

def build_html(graphics):
    def g(key): return '<div class="diagram">'+graphics[key]+'</div>'
    def p(t): return '<p>'+escape(t)+'</p>'
    def h(t): return '<h2>'+escape(t)+'</h2>'
    out=['<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Freiwillige Feuerwehr Firbrook</title><style>body{font-family:Arial,sans-serif;line-height:1.55;max-width:780px;margin:32px auto;padding:0 20px;color:#18212d;background:#fff}h1,h2,h3{line-height:1.2}h2{margin-top:42px;border-bottom:1px solid #ccd3db;padding-bottom:10px}.diagram{max-width:540px;margin:20px auto}.diagram svg{width:100%;height:auto;display:block}table{border-collapse:collapse;width:100%}td,th{padding:9px;text-align:left;border-bottom:1px solid #ddd}.entry{padding:12px 0;border-bottom:1px solid #ddd}.tag{color:white;border-radius:4px;padding:4px 8px;float:right;font-size:.8em}.first,.second{border-left:5px solid #C52D39;padding-left:9px;margin:8px 0}.second{border-color:#2165AD}small{color:#536174}button{padding:8px 12px;border:1px solid #aaa;background:white;border-radius:5px;cursor:pointer}button.active{background:#2165AD;color:white}.legend{display:flex;flex-wrap:wrap;gap:12px;font-size:.85em}.swatch{display:inline-block;width:12px;height:12px;border-radius:2px;margin-right:5px}a{color:#2165AD}@media print{button{display:none}.aao-group{display:block!important}.diagram{break-inside:avoid}h2,h3{break-after:avoid}.entry{break-inside:avoid}}</style><body><h1>Freiwillige Feuerwehr Firbrook</h1><h2>Alarmierung, Ausrückordnung, Einsatzführung und Kommunikation</h2>']
    out.append(p('Die folgenden Organigramme bilden die örtlichen Festlegungen Firbrooks ab, nicht das allgemeine Muster einer deutschen Feuerwehr.'))
    out.append('<div class="legend">'+''.join(f'<span><i class="swatch" style="background:{c}"></i>{t}</span>' for c,t in [(PURPLE,'Leitstelle und Alarmierung'),('#D99C16','Übergeordnete Führung'),(RED,'Zugführung'),(BLUE,'Einheitsführung'),(GREEN,'Einsatzkräfte'),(SLATE,'Unterstützung')])+'</div>')
    out.extend([h('1. Einsatzstellenkommunikation'),g('01_Einsatzstellenkommunikation'),'<h3>Handfunkgeräte am Fahrzeug</h3><table><tr><th>Endung</th><th>Funktion</th></tr>'+''.join(f'<tr><td>.{i}</td><td>{t}</td></tr>' for i,t in enumerate(['Fahrzeugführer','Maschinist','Erster Trupp','Zweiter Trupp'],1))+'</table>',p('Status vor Sprache · Mayday hat absoluten Vorrang · Meldungen unverzüglich, sachlich und vollständig · Keine Klarnamen am Funk.'),p('Die Einsatzabschnitte sind beispielhaft dargestellt. Ihre tatsächliche Anzahl und Funkgruppenzuteilung bestimmt die Einsatzleitung. Bei kleinen Einsätzen entfallen nicht benötigte Führungsebenen.'),h('2. Alarmierungskette der Wehrmitglieder'),g('02_Alarmierungskette'),'<h3>Parallele Alarmierung der Wache Nordwest</h3>',g('02a_Wache_Nordwest'),p('Bei größerem Kräftebedarf unterstützt die Hauptwache mit einem Löschfahrzeug. Die Führungsdienste sind für beide Wachen zuständig. Es gibt keine dauerhaft besetzte Feuerwache und keine feste Fahrzeugzuordnung einzelner Wehrmitglieder.'),h('3. Alarm- und Ausrückordnung (AAO)'),g('03_Ausrueckordnung'),'<h3>Stichwortbezogene Ausrückordnung</h3><div id="tabs">'+''.join(f'<button onclick="showAAO({i})" class="{"active" if i==0 else ""}">{cat}</button>' for i,cat in enumerate(['Brand','Techn. Hilfe','Sonderlagen']))+'</div>'])
    for i,cat in enumerate(['Brand','Techn. Hilfe','Sonderlagen']):
        out.append(f'<div class="aao-group" id="aao{i}" style="display:{"block" if i==0 else "none"}">')
        for _,name,first,second,lead in (r for r in AAO if r[0]==cat):
            c=BLUE if lead=='GF' else RED if lead=='C' else GOLD
            out.append(f'<div class="entry"><span class="tag" style="background:{c}">Führung: {escape(lead)}</span><strong>{escape(name)}</strong><div class="first"><small>Erster Abmarsch</small><br>{escape(first)}</div><div class="second"><small>Zweiter Abmarsch / Ergänzung</small><br>{escape(second)}</div></div>')
        out.append('</div>')
    out.extend([p('LF = Löschfahrzeug entsprechend Stadt- oder Landregelung. GF = Gruppenführer.'),p('Die Ausrückordnung bezeichnet den Kräfteansatz der jeweiligen Abmärsche, nicht zwingend die minutengenaue Abfahrtsreihenfolge einzelner Fahrzeuge.'),h('4. Befehlskette und Einsatzhierarchie'),g('04_Befehlskette'),'<div class="legend"><span>→ Befehlsweg</span><span style="color:#27834D">⇢ Meldeweg (gestrichelt)</span></div>','<h3>Übernahme der Einsatzleitung</h3>',g('04a_Uebernahme_Einsatzleitung'),p('Die Übernahme erfolgt ausdrücklich und nach vollständiger Lageeinweisung. Fehlt der A-Dienst, bleibt der B-Dienst übergeordneter Einsatzleiter. Nicht jede Einsatzlage durchläuft alle vier Stufen.'),h('5. Rückwärtige Führung bei Großschadenslagen'),p('Als Ergänzung ist diese Struktur wichtig, weil Firbrook weder einen ELW 2 noch einen klassischen Kreisführungsstab besitzt.'),g('05_Rueckwaertige_Fuehrung'),p('Der Verwaltungsstab und die FEZ unterstützen die Bewältigung der Großschadenslage. Die technisch-taktische Einsatzleitung verbleibt bei der Feuerwehr an der Einsatzstelle.'),'<h2>Kanonische Grundlagen</h2><p><a href="https://github.com/simonbartel6199-bot/obsidian-vault/blob/main/10%20Welten/Firbrook/B%C3%A4nde/Fachleitfaden_Feuerwehr_Firbrook.md">Fachleitfaden Feuerwehr Firbrook</a> – Kapitel 2–7 und 13.<br><a href="https://github.com/simonbartel6199-bot/obsidian-vault/blob/main/10%20Welten/Firbrook/B%C3%A4nde/Organisationsband_Feuerwehr.md">Organisationsband Feuerwehr</a> – Kapitel 3, 9 und 12.</p>',p('Darstellungsentscheidungen: Die Farben orientieren sich teilweise an Firbrooks tatsächlichen Funktionskennzeichnungen. Violett und Grau dienen der grafischen Unterscheidung. Die Organigramme sind schematisch; insbesondere die Zahl der Einsatzabschnitte ist nicht fest vorgegeben. Die genaue Zuordnung einzelner Alarmierungsschleifen zu den Wehrmitgliedern ist in den ausgewerteten Abschnitten nicht vollständig spezifiziert und wurde deshalb nicht erfunden.'),'<script>function showAAO(i){document.querySelectorAll(".aao-group").forEach((e,j)=>e.style.display=i===j?"block":"none");document.querySelectorAll("#tabs button").forEach((e,j)=>e.classList.toggle("active",i===j));}</script></body></html>'])
    return '\n'.join(out)

def main():
    dest=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2]/'Grafiken'/'Feuerwehr'
    dest.mkdir(parents=True,exist_ok=True)
    graphics={name:fn() for name,fn in DIAGRAMS.items()}
    for name,content in graphics.items(): (dest/(name+'.svg')).write_text(content,encoding='utf-8')
    # Separate marker IDs in the combined HTML to avoid duplicate IDs.
    html_graphics={}
    for i,(name,content) in enumerate(graphics.items()):
        for ident in ('arrow','green'):
            content=content.replace(f'id="{ident}"',f'id="{ident}{i}"').replace(f'url(#{ident})',f'url(#{ident}{i})')
        html_graphics[name]=content
    (dest/'Firbrook_Feuerwehr_Organigramme.html').write_text(build_html(html_graphics),encoding='utf-8')
    lf=['# Lesefassung · Feuerwehr: Ausrückordnung','','Erzeugt von `Werkzeuge/Grafiken/feuerwehr_organigramme.py` (fester Stand, Quelle Fachleitfaden Feuerwehr Firbrook Kap. 2–7 und 13, Organisationsband Feuerwehr Kap. 3, 9 und 12). Kein Kanon. Organigramme in `Grafiken/Feuerwehr/`.','','| Art | Stichwort | Erster Abmarsch | Zweiter Abmarsch / Ergänzung | Führung |','|---|---|---|---|---|']+[f'| {a} | {b} | {c} | {d} | {e} |' for a,b,c,d,e in AAO]+['','LF = Löschfahrzeug nach Stadt- oder Landregelung (Stadt: HLF 20, zweiter Abmarsch LF 10 Ziegler; Land: LF 20 KatS, zweiter Abmarsch LF 10 Allrad). GF = Gruppenführer. Wache Nordwest: 18 Aktive, LF 16 / TLF-WB, Erstangriff im Westen.']
    (dest.parent/'Lesefassung_Feuerwehr.md').write_text('---\ndokumentart: abgeleitet\n---\n' + '\n'.join(lf),encoding='utf-8')
    print('Feuerwehr: 7 SVG, fest.')

if __name__=='__main__': main()
