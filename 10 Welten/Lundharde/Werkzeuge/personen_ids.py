"""Personen-IDs für Lundharde: feste, nie wiederverwendete IDs (LU-P-00001 …) im Register personen_ids.json.

Wird von personen_notizen.py und geschichte_notizen.py beim Schreiben benutzt:
    from personen_ids import Register
    REG = Register()
    pid = REG.id_fuer(name, zielpfad, geburtsjahr=…, zeit=…)
    …
    REG.speichern()

Zuordnung: zuerst über den Pfad der Notiz, sonst über Name + Geburtsjahr/Zeit (umbenannte oder verschobene
Notizen behalten ihre ID), sonst neue ID. Eine ID wird nie geändert, nie gelöscht, nie neu vergeben.

Abschluss nach allen Generatoren (in alle_notizen.sh):
    python3 personen_ids.py abschluss
markiert Personen ohne Notiz als „verwaist“ und meldet gleichnamige Personen.
"""
import os, re, sys, json, glob, datetime, unicodedata, collections

HIER = os.path.dirname(os.path.abspath(__file__))
VAULT = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
WELT = os.path.abspath(os.path.join(HIER, '..'))
PFAD = os.path.join(HIER, 'personen_ids.json')
KUERZEL = 'LU'
WELTJAHR = 2026


def _norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    return re.sub(r'\s+', ' ', ''.join(c for c in s if not unicodedata.combining(c))).strip().lower()


class Register:
    def __init__(self, pfad=PFAD):
        self.pfad = pfad
        if os.path.exists(pfad):
            with open(pfad, encoding='utf-8') as f:
                self.d = json.load(f)
        else:
            self.d = {'kuerzel': KUERZEL, 'naechste': 1, 'weltjahr': WELTJAHR, 'personen': []}
        self.nach_notiz = {p['notiz']: p for p in self.d['personen']}
        self.vergeben = set()

    def id_fuer(self, name, ziel, geburtsjahr=None, zeit=None, rolle=None):
        notiz = os.path.relpath(os.path.abspath(ziel), VAULT)
        p = self.nach_notiz.get(notiz)
        if p is None:
            kand = [x for x in self.d['personen'] if x['id'] not in self.vergeben
                    and _norm(x['name']) == _norm(name) and x.get('geburtsjahr') == geburtsjahr
                    and (x.get('zeit') or None) == (zeit or None)
                    and not os.path.exists(os.path.join(VAULT, x['notiz']))]
            p = kand[0] if len(kand) == 1 else None
            if p:
                self.nach_notiz.pop(p['notiz'], None)
        if p is None:
            p = {'id': f"{self.d['kuerzel']}-P-{self.d['naechste']:05d}", 'seit': datetime.date.today().isoformat()}
            self.d['naechste'] += 1
            self.d['personen'].append(p)
        p.update({'name': name, 'notiz': notiz, 'geburtsjahr': geburtsjahr, 'zeit': zeit or None, 'status': 'aktiv'})
        if rolle:
            p['rolle'] = rolle[:120]
        p.pop('verwaist_seit', None)
        self.nach_notiz[notiz] = p
        self.vergeben.add(p['id'])
        return p['id']

    def speichern(self):
        self.d['stand'] = datetime.date.today().isoformat()
        with open(self.pfad, 'w', encoding='utf-8') as f:
            json.dump(self.d, f, ensure_ascii=False, indent=1)
            f.write('\n')


def abschluss():
    reg = Register()
    da = set()
    for f in sorted(glob.glob(os.path.join(WELT, 'Stichworte', '**', '*.md'), recursive=True)):
        with open(f, encoding='utf-8') as fh:
            kopf = fh.read(600)
        if re.search(r'^typ:\s*person\b', kopf, re.M):
            da.add(os.path.relpath(f, VAULT))
    heute = datetime.date.today().isoformat()
    verwaist, ohne_id = [], []
    for p in reg.d['personen']:
        if p['notiz'] not in da and p.get('status') != 'verwaist':
            p['status'] = 'verwaist'; p['verwaist_seit'] = heute; verwaist.append(f"{p['id']} {p['name']}")
    bekannte = {p['notiz'] for p in reg.d['personen']}
    ohne_id = sorted(n for n in da if n not in bekannte)
    reg.speichern()
    namen = collections.Counter(_norm(p['name']) for p in reg.d['personen'] if p.get('status') == 'aktiv')
    aktiv = sum(p.get('status') == 'aktiv' for p in reg.d['personen'])
    print(f"{aktiv} Personen mit ID, nächste Nummer {reg.d['naechste']}")
    if verwaist:
        print('Verwaist (Notiz fehlt):', '; '.join(verwaist))
    if ohne_id:
        print('Personennotizen ohne ID (handgepflegt? neu von Hand?):', '; '.join(os.path.basename(n)[:-3] for n in ohne_id))
    gleich = [n for n, c in namen.items() if c > 1]
    if gleich:
        print('Gleichnamige Personen (über die ID unterscheiden):', '; '.join(gleich))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'abschluss':
        abschluss()
    else:
        print(__doc__)
