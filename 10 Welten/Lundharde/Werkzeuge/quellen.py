"""Welche Bände, Orte und Organisationen es in der Lundharde gibt. Alle Erzeuger und Prüfungen lesen das hier.

Kommt ein Band, ein Ort oder eine Organisation dazu, wird nur diese Datei ergänzt.
"""
import os, re

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
VAULT = os.path.dirname(os.path.dirname(WELT))
BAND = os.path.join(WELT, 'Bände')
ERZ = os.path.join(WELT, 'Erzählgrundlagen')
STICH = os.path.join(WELT, 'Stichworte')
WELTJAHR = 2026

STAEDTE = {'Reetum': ['Marktviertel', 'Kaiviertel', 'Speicherviertel', 'Mühlenviertel', 'Nordhörn'],
           'Nesborg': ['Domhalbinsel', 'Marktviertel', 'Sandviertel', 'Sülzviertel', 'Kurpark und Landzunge']}
DOERFER = {'Frederikskoog': 'Dorfbuch_Frederikskoog', 'Langby': 'Dorfbuch_Langby', 'Sandhörn': 'Dorfbuch_Sandhoern',
           'Holtum': 'Dorfbuch_Holtum', 'Osterlund': 'Dorfbuch_Osterlund', 'Bakendorp': 'Inselbuch_Bakenoog',
           'Norderhavn': 'Hafenbuch_Norderhavn'}
ORTE = list(STAEDTE) + list(DOERFER)
DOPPELT = {v for v in STAEDTE['Reetum'] if v in STAEDTE['Nesborg']}   # Marktviertel gibt es zweimal

# Bände, die Personen nur nennen, nicht führen
OHNE_PERSONEN = {'Ausnahmenregister_Lundharde', 'Namensregister_der_Lundharde', 'Zahlenregister_der_Lundharde',
                 'Fuhrparkdokument_Feuerwehr', 'Fuhrparkdokument_Rettungsdienst', 'Fuhrparkdokument_Katastrophenschutz', 'Fuhrparkdokument_Polizei', 'Fuhrparkdokument_OEPNV', 'Rahmenfestlegung_Lundharde', 'Fachleitfaden_Feuerwehr_Lundharde'}
MENSCHEN = {'Buch_der_Menschen_Reetum': 'Reetum', 'Buch_der_Menschen_Nesborg': 'Nesborg'}
TERMINE = ['Jahrbuch_Reetum', 'Jahrbuch_Nesborg', 'Kreisterminkalender_der_Lundharde']


def viertel(stadt, name):
    """Notizname eines Viertels: „Marktviertel (Reetum)“, sonst der Name selbst."""
    return f'{name} ({stadt})' if name in DOPPELT else name


# Organisation: Notizname → (Band, Überschrift des führenden Abschnitts oder None für den ganzen Band)
ORGANISATIONEN = {
    'Feuerwehr Reetum': ('Feuerwehrbuch_Reetum', None), 'Feuerwehr Nesborg': ('Feuerwehrbuch_Nesborg', None),
    'Feuerwehr Frederikskoog': ('Buch_der_Kreiswehren', 'Frederikskoog'), 'Feuerwehr Langby': ('Buch_der_Kreiswehren', 'Langby'),
    'Feuerwehr Sandhörn': ('Buch_der_Kreiswehren', 'Sandhörn'), 'Feuerwehr Bakendorp': ('Buch_der_Kreiswehren', 'Bakendorp'),
    'Feuerwehr Holtum': ('Buch_der_Kreiswehren', 'Holtum'), 'Feuerwehr Osterlund': ('Buch_der_Kreiswehren', 'Osterlund'),
    'THW-Kreisverband Lundharde': ('Katastrophenschutzbuch_der_Lundharde', None),
    'Rettungswache Reetum': ('Rettungsdienst_der_Lundharde', 'Rettungswache Reetum'), 'Rettungswache Nesborg': ('Rettungsdienst_der_Lundharde', 'Rettungswache Nesborg'),
    'DRK-Wasserrettung Lundharde': ('Rettungsdienst_der_Lundharde', 'DRK-Wasserrettung'),
    'Polizeidirektion Reetum': ('Polizeibuch_der_Lundharde', 'Polizeidirektion Reetum'), 'Polizeiwache Nesborg': ('Polizeibuch_der_Lundharde', 'Polizeiwache Nesborg'),
    'Polizeiposten Frederikskoog': ('Polizeibuch_der_Lundharde', 'Polizeiposten Frederikskoog'),
    'Bundespolizei Norderhavn und Reetum': ('Polizeibuch_der_Lundharde', 'Bundespolizei Norderhavn und Reetum'),
    'Landratsamt Lundharde': ('Kreisbuch_der_Lundharde', 'V · Das Landratsamt'), 'Kreistag Lundharde': ('Kreisbuch_der_Lundharde', 'IV · Der Kreistag'),
    'Bistum Nesborg': ('Gemeindebuch_der_Lundharde', '02 · Bistum Nesborg'),
    'Kreissparkasse Lundharde': ('Wirtschaft_der_Lundharde', '8 ·'), 'Handwerkskammer Lundharde': ('Wirtschaft_der_Lundharde', '6 ·'),
    'Wohnungsbaugesellschaft Lundharde': ('Wirtschaft_der_Lundharde', '9 ·'),
    'Klinikum Reetum': ('Gesundheits_und_Sozialwesen_der_Lundharde', '2 ·'), 'MVZ Nesborg': ('Gesundheits_und_Sozialwesen_der_Lundharde', '3 ·'),
    'Lundharder Bote': ('Lokalmedien_der_Lundharde', '2 ·'), 'Welle Lundharde': ('Lokalmedien_der_Lundharde', '3 ·'),
    'Lundharde TV': ('Lokalmedien_der_Lundharde', 'Lundharde TV'), 'Walls of Seven': ('Walls_of_Seven', None),
    'Verkehrsverbund Lundharde': ('OEPNV_der_Lundharde', 'Der Verkehrsverbund Lundharde'),
}


# Personenband einer Organisation (Leitfaden Personen, Teil P) → Organisation
PERSONENBAENDE = {'Personenband_THW': 'THW-Kreisverband Lundharde', 'Personenband_Feuerwehr_Reetum': 'Feuerwehr Reetum',
                  'Personenband_Feuerwehr_Nesborg': 'Feuerwehr Nesborg'}
# Personenband mehrerer Organisationen: Kapitel „1 · Frederikskoog“ → „Feuerwehr Frederikskoog“
PERSONENKAPITEL = {'Personenband_Kreiswehren': 'Feuerwehr '}


def organisation_von(band, kopf):
    """Organisationen, zu deren führendem Abschnitt eine Stelle gehört."""
    out = []
    for o, (b, k) in ORGANISATIONEN.items():
        if b == band and (k is None or any(h and sauber(h).startswith(k) for h in kopf)): out.append(o)
    if band in PERSONENBAENDE: out.append(PERSONENBAENDE[band])
    if band in PERSONENKAPITEL: out += [o for o in ORGANISATIONEN for h in kopf if h and PERSONENKAPITEL[band] + re.sub(r'^\d+ · ', '', sauber(h)) == o]
    if band == 'Katastrophenschutzbuch_der_Lundharde' and any(h and h.startswith('5a ·') for h in kopf): out = []   # Zivilschutz: Leute der Dorfwehren
    return out


def sauber(h):
    return re.sub(r'\s*\*\((?:Entwurf|offen)\)\*', '', h).replace('**', '').replace('*', '').strip()


def lies(p):
    with open(p, encoding='utf-8') as f: return f.read()


def baende():
    """{Bandname: Text}, alphabetisch; Bände und Erzählgrundlagen."""
    return {f[:-3]: lies(os.path.join(d, f)) for d in (BAND, ERZ) if os.path.isdir(d) for f in sorted(os.listdir(d)) if f.endswith('.md')}


def ort_im_kopf(band, kopf):
    """Ort, von dem ein Abschnitt handelt: aus dem Band (Dorfbuch) oder aus der nächsten Überschrift, die genau einen Ort nennt."""
    for o, b in DOERFER.items():
        if b == band: return o
    if band in MENSCHEN: return MENSCHEN[band]
    for h in reversed([sauber(x) for x in kopf if x]):
        da = [o for o in ORTE if re.search(r'(?<!\w)' + o + r'(?!\w)', h)]
        if len(da) == 1: return da[0]
    return None


_FREMD = None


def eindeutig(name):
    """Dateinamen sind im ganzen Vault einmalig: Heißt in einer anderen Welt schon eine Notiz so, bekommt die hiesige „ (Lundharde)“."""
    global _FREMD
    if _FREMD is None:
        _FREMD = set()
        for w, ds, fs in os.walk(VAULT):
            ds[:] = [d for d in ds if not d.startswith('.') and d != 'Backup' and os.path.join(w, d) != WELT]
            _FREMD |= {f[:-3].lower() for f in fs if f.endswith('.md')}
    return f'{name} (Lundharde)' if name.lower() in _FREMD else name


def hauptfiguren():
    """Volle Namen der Hauptfiguren aus dem Projektblatt Storytelling, Kapitel 2 (Tabelle, erste Spalte). Solange dort niemand steht: leer."""
    p = os.path.join(ERZ, 'Projektblatt_Storytelling_Lundharde.md')
    if not os.path.exists(p): return []
    m = re.search(r'^## 2 · Hauptfiguren\n(.*?)(?=^## |\Z)', lies(p), re.S | re.M); out = []
    for l in (m[1].split('\n') if m else []):
        c = [x.strip() for x in re.split(r'(?<!\\)\|', l.strip().strip('|'))]
        if l.startswith('|') and c[0] and c[0] != 'Figur' and not set(l) <= set('|-: ') and '*(offen)*' not in c[0]:
            out.append(re.sub(r'\[\[(?:[^\]|]*\\?\|)?([^\]]*)\]\]', r'\1', c[0]).strip())
    return out
