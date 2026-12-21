import openpyxl, json, sys, re, time, random, warnings
warnings.filterwarnings('ignore')
src, out = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(src, data_only=False)
ws = wb.worksheets
s1 = ws[0]
def v(sh, c):
    x = sh[c].value
    if x is None: return ''
    if isinstance(x, str) and x.startswith('='): return ''
    if isinstance(x, bool): return x
    if isinstance(x, float):
        t = ('%.6g' % x)
        return t.replace('.', ',')
    if hasattr(x, 'strftime'): return x.strftime('%d.%m.%Y')
    return str(x).strip()
def b(sh, c): return sh[c].value is True
def iso(d):
    m = re.match(r'^(\d{1,2})\.(\d{1,2})\.(\d{4})$', d or '')
    return '%s-%02d-%02d' % (m.group(3), int(m.group(2)), int(m.group(1))) if m else ''
def io(sh, a, n):
    return 'io' if b(sh, a) else ('nio' if b(sh, n) else '')
COLS = [('nr','A'),('ziel','D'),('typ','AC'),('leiter','AK'),('char','AX'),('in','BI'),('zs','BM'),('x2','BR'),
        ('rohne','BW'),('rmit','CA'),('inar','CE'),('idn','CI'),('imess','CM'),('ausl','CR'),('ul','CZ'),('code','DE')]
def rows(sh, start, n):
    r = []
    for i in range(n):
        row = start + 3*i
        r.append({k: (lambda x: '' if isinstance(x, bool) else x)(v(sh, col+str(row))) for k, col in COLS})
    return r
netz = v(s1, 'A51'); netz = re.sub(r'^Netz\s*', '', netz) or '230 / 400V'
erd = ''
for c in ['CN84']:
    if v(s1, c) not in ('', True, False): erd = v(s1, c); break
nach = {'vde600': b(s1,'AF39'), 'vde105': b(s1,'AY39'), 'dguv3': b(s1,'BN39'), 'betrsichv': b(s1,'CS39'), 'echeck': b(s1,'DF39')}
art = {'neu': b(s1,'I42'), 'erw': b(s1,'W42'), 'aend': b(s1,'AJ42'), 'inst': b(s1,'BA42'), 'wdh': b(s1,'BX42')}
nf = ''
for name, c in [('TN-C','AY51'),('TN-S','BH51'),('TN-C-S','BS51'),('TT','CA51'),('IT','CI51')]:
    if b(s1, c): nf = name
bes = {}
for k, r, cA, cN in [('b_auswahl',60,'AA','AF'),('b_trenn',63,'AA','AF'),('b_brand',66,'AA','AF'),('b_gst',69,'AA','AF'),('b_kabel',72,'AA','AF'),
    ('b_kennz',60,'BT','BY'),('b_npe',63,'BT','BY'),('b_leiter',66,'BT','BY'),('b_schutz',69,'BT','BY'),('b_basis',72,'BT','BY'),
    ('b_zug',60,'CY','DD'),('b_spa',63,'CY','DD'),('b_zpa',66,'CY','DD'),('b_doku',69,'CY','DD')]:
    bes[k] = io(s1, cA+str(r), cN+str(r))
erp = {}
for k, r, cA, cN in [('e_funk',78,'AA','AF'),('e_fi',81,'AA','AF'),('e_schutz',78,'BT','BY'),('e_dreh',81,'BT','BY'),
    ('e_rdf',75,'CY','DD'),('e_sf',78,'CY','DD'),('e_gst',81,'CY','DD')]:
    erp[k] = io(s1, cA+str(r), cN+str(r))
pa = {}
for k, c in [('fund','AA90'),('hwl','AU90'),('hzg','BM90'),('edv','CF90'),('ant','DA90'),('hes','AA93'),('hsl','AU93'),('klima','BM93'),
    ('tel','CF93'),('geb','DA93'),('wzz','AA96'),('gas','AU96'),('aufz','BM96'),('blitz','CF96')]:
    pa[k] = b(s1, c)
ger = [{'fab': v(s1, c+'99') or '', 'typ': v(s1, c+'102') or ''} for c in ['AK','BM','CO']]
# Maengeltext: erste Textzelle rechts von "Mängel festgestellt" in Zeile 144
mtext = ''
for c in ['AP','AR','AU','AX','BA']:
    x = v(s1, c+'144')
    if isinstance(x, str) and x: mtext = x; break
erg = 'keine' if b(s1,'AK141') else ('maengel' if b(s1,'AK144') else '')
plak = 'ja' if b(s1,'BQ141') else ('nein' if b(s1,'BQ144') else '')
st = {
  'id': 'p%x%04x' % (int(time.time()*1000), random.randint(0, 65535)), 'updated': int(time.time()*1000),
  'kunde': {'protNr': v(s1,'A18').replace('Nr.', 'Nr. ').replace('  ', ' ').strip() or 'Nr. 1', 'kundenNr': v(s1,'CB18'), 'auftragNr': v(s1,'AJ21') or '',
            'name': v(s1,'A27'), 'zusatz': v(s1,'A24'), 'strasse': v(s1,'A30'), 'ort': v(s1,'A33'), 'anlage': v(s1,'I36')},
  's1': {'nach': nach, 'art': art, 'beginn': iso(v(s1,'P45')), 'ende': iso(v(s1,'P48')), 'beauftragter': v(s1,'AL48'), 'pruefer': v(s1,'CA48'),
         'netz': netz, 'netzform': nf, 'netzbetreiber': v(s1,'L54'), 'bes': bes, 'ergBl': b(s1,'CV72'), 'erp': erp,
         'spf': b(s1,'AA84'), 'schutzl': b(s1,'BR84'), 'erdung': erd, 'pa': b(s1,'AA87'), 'paItems': pa, 'geraete': ger,
         'verteiler': v(s1,'AU105'), 'rows': rows(s1, 120, 7), 'ergebnis': erg, 'maengelText': mtext, 'plakette': plak, 'naechste': v(s1,'CM141')},
  'pages': [],
  'footer': {'uebergabe': b(s1,'AZ153'), 'zustand': b(s1,'AZ156'), 'urteil': 'ja' if b(s1,'DD153') else ('nein' if b(s1,'DD156') else ''),
             'odAG': '', 'odP': '', 'sigAG': '', 'sigP': ''}
}
for sh in ws[1:]:
    an = v(sh, 'I36')
    st['pages'].append({'anlage': an if an and an != st['kunde']['anlage'] else '', 'verteiler': v(sh,'AU39'), 'rows': rows(sh, 54, 29)})
json.dump(st, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
n = sum(1 for p in st['pages'] for r in p['rows'] if r['nr'] or r['ziel'])
print('Kunde:', st['kunde']['name'], '| Anlage:', st['kunde']['anlage'], '| Seiten:', 1+len(st['pages']), '| Stromkreise:', n)
print('Geraete:', ger, '| Erdung:', erd, '| Pruefer:', st['s1']['pruefer'])
