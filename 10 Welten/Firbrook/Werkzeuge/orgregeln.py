"""Gemeinsame Regeln: welche Person gehört zu welcher Organisation.

Wird von personen_notizen.py (Feld `organisation` der Personennotiz) und
organisationen_notizen.py (Abschnitt „Personen“ der Organisationsnotiz) genutzt.
"""
import re

# ganzer Band -> Organisation
ORG_BAND = {
    'Personenband_Feuerwehr': 'Freiwillige Feuerwehr der Stadt',
    'Organisationsband_Feuerwehr': 'Freiwillige Feuerwehr der Stadt',
    'Organisationsband_Rettungsdienst': 'Rettungsdienst der Stadt',
    'Organisationsband_Stadtverwaltung': 'Stadtverwaltung Firbrook',
    'Organisationsband_Stadtwerke': 'Stadtwerke',
    'Vereinsbuch_Fussball': 'Firbrook Athletic 1900',
    'Vereinsbuch_Handball': 'Firbrook HK',
    'Vereinsbuch_Eishockey': 'Candlewick HC',
    'Themenband_Nahverkehr': 'Firbrooker Verkehrsbetriebe',
    'Organisationsband_Polizei': 'Polizeiinspektion',
    'Organisationsband_Bergwacht': 'Bergwacht',
    'Organisationsband_Bergbahnen': 'Firbrooker Verkehrsbetriebe',
    'Organisationsband_Rennstrecke': 'Glenhaven Ring GmbH',
}

# Abschnitt eines Bandes (Kapitelüberschrift beginnt mit ...) -> Organisation
ORG_ABSCHNITT = [
    ('Ortsband_Glenhaven', '5 ', 'Freiwillige Feuerwehr Glenhaven'),
    ('Ortsband_Neelville', '5 ', 'Freiwillige Feuerwehr Neelville'),
    ('Ortsband_Candlewick', '5 ', 'Freiwillige Feuerwehr Candlewick'),
]

# Rolle einer Person in den Büchern der Menschen -> Organisation
ROLLE_BAENDE = {'Buch_der_Menschen_Firbrook', 'Buch_der_Menschen_Doerfer'}
ORG_ROLLE = [
    (r'Polizei', 'Polizeiinspektion'),
    (r'Kloster(?!brunn)|Novize|Mönch|\bAbt\b', 'Abtei St. Johannes'),
    (r'Isla-Hochschule|Hochschule|Theologie|Kirchenmusik|Handschriftenkunde', 'Isla-Hochschule'),
    (r'MacCorquodale|Gymnasium|Realschule|Grundschule Fischerwiek', 'Agatha-MacCorquodale-Schulen'),
    (r'Stadtwerk|Bauhof', 'Stadtwerke'),
]


def orgs_von(p):
    """Organisationen einer Person (Eintrag aus personen.json)."""
    out = []
    # Fachberater kommen von außerhalb der Wehr (Organisationsband Feuerwehr Kap. 3)
    if p['band'] == 'Organisationsband_Feuerwehr' and p.get('abschnitt') == 'Fachberater und Fachgruppen' and p.get('art') != 'liste':
        return out
    if p['band'] in ORG_BAND:
        out.append(ORG_BAND[p['band']])
    kap = p['kopf'][1] if len(p.get('kopf', [])) > 1 else ''
    for band, anfang, org in ORG_ABSCHNITT:
        if p['band'] == band and kap.startswith(anfang):
            out.append(org)
    if p['band'] in ROLLE_BAENDE:
        for muster, org in ORG_ROLLE:
            if re.search(muster, p['rolle']) or (org == 'Abtei St. Johannes' and p['name'].startswith('Bruder ')):
                out.append(org)
    # Beruf neben dem Ehrenamt (Personenband Feuerwehr): „… bei den Stadtwerken“
    if p['band'] == 'Personenband_Feuerwehr' and re.search(r'bei den Stadtwerken|der Stadtwerke|im Bauhof', p.get('text', '')):
        out.append('Stadtwerke')
    return out
