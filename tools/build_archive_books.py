"""Builds the books that come from Internet Archive scans (OCR text), and adds them to books/catalog.json.
1) books/quintilian.json from the Internet Archive OCR text of the Loeb edition of
Quintilian's Institutio Oratoria, translated by H. E. Butler (1920-22, public domain in the US).
2) books/dionysius.json: The Celestial and Ecclesiastical Hierarchy of Dionysius the Areopagite, translated by
John Parker (1894, public domain), from https://archive.org/stream/celestialandecc00parkgoog/celestialandecc00parkgoog_djvu.txt
saved as dionysius.txt.
Usage: python3 tools/build_archive_books.py <folder with 1.txt..4.txt and dionysius.txt> <books folder>
The source pages are https://archive.org/stream/<id>/<id>_djvu.txt for
institutioorator0001quin_x7w8, institutioorator0002quin_n9w4, institutioorator0003quin_i5u8, institutioorator04quinuoft.
The Loeb prints Latin and English on facing pages: only the English paragraphs are kept, and each
paragraph is put in the book named by the nearest running head ("BOOK V. xi. 1-5")."""
import re, json, sys
SRC, OUT = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/'
EN = set('the and of to that is in it he his was for with as be not but which by they this you i have are from all we their had or so them will one what who on there were an my me when would your if our him been no do these then should may'.split())
LA = set('et est in non ad ut quod cum sed qui quae quam se esse enim autem atque etiam ab ex de eius nec si sit nam vel hoc id iam tamen neque quidem ita igitur quoque sunt aut nisi'.split())
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII']
def lang(p):
    w = re.findall(r"[a-z]+", p.lower()); return sum(x in EN for x in w) - sum(x in LA for x in w)
books = {r: [] for r in ROMAN}
for v in '1234':
    t = open(SRC + v + '.txt', encoding='utf-8', errors='replace').read().replace('\r', '')
    t = re.sub(r'[ \t]+', ' ', t)
    cut = [m.start() for m in re.finditer(r'\n ?INDEX', t) if m.start() > len(t) * 0.8]
    if cut: t = t[:cut[0]]
    cur = None; buf = []
    for blk in re.split(r'\n\s*\n', t):
        lines = []
        for l in blk.split('\n'):
            s = l.strip()
            m = re.match(r'^BOOK ([IVX]+)\b', s)
            if m and len(s) < 40:
                if m.group(1) in books: cur = m.group(1)
                continue
            if re.fullmatch(r'[\dIVXLlxvi]{1,4}\.?|[\d\s\-–]*', s): continue  # page numbers and margin numbers
            lines.append(s)
        if not lines or cur is None: continue
        p = ' '.join(lines)
        p = re.sub(r'(\w)- (\w)', r'\1\2', p)            # hyphen at line end
        p = re.sub(r'\s+\d{1,3}\s+(?=[a-z])', ' ', p)     # section numbers in the margin
        p = re.sub(r'(?<=[a-z,;.])\d\b', '', p)           # footnote markers
        p = p.replace('^', '').replace('®', '').replace(' ] ', ' I ')
        p = re.sub(r'([a-z])\d{1,3} ([a-z])', r'\1\2', p)  # margin number inside a hyphenated word
        p = re.sub(r'(?<=\w)[?!](?=[;,.:)])|(?<=[,;])[?!]|\s[!?](?=\s[a-z])', '', p)  # footnote marks read as ? or !
        p = re.sub(r'\s+', ' ', p).strip()
        if re.match(r'^[•}{*†‡§]', p): continue  # translator's footnotes
        if len(p) < 40 or lang(p) < 2: continue
        if re.match(r'^[\d*?†]\s', p) and len(p) < 600: continue  # footnotes
        if re.search(r'\b(MSS|cod\.|Edd\.|Halm|Meister|Spalding)\b', p) and len(p) < 400: continue
        # join a paragraph broken by a page turn
        if buf and buf[-1][0] == cur and not re.search(r'[.?!:"”’)]$', buf[-1][1]):
            buf[-1] = (cur, buf[-1][1] + ' ' + p)
        else:
            buf.append((cur, p))
    for b, p in buf: books[b].append(p)
chapters = []
CAP = 45000
for r in ROMAN:
    ps = books[r]; n = sum(map(len, ps)); k = max(1, -(-n // CAP)); size = n / k; part = []; acc = 0; i = 1
    for p in ps:
        part.append(p); acc += len(p)
        if acc >= size * i and i < k:
            chapters.append({'title': f'Book {r} · part {i}', 'paras': part}); part = []; i += 1
    if part: chapters.append({'title': f'Book {r}' + (f' · part {i}' if k > 1 else ''), 'paras': part})
book = {'id': 'quintilian', 'title': 'Institutes of Oratory', 'author': 'Quintilian', 'year': 'c. 95', 'verse': False,
        'blurb': "Rome's great textbook on how to train a speaker, from a child's first lessons to the perfect orator.",
        'source': 'Public domain; translated by H. E. Butler', 'chapters': chapters}
def save(book, translator, shelf):
    open(OUT + book['id'] + '.json', 'w').write(json.dumps(book, ensure_ascii=False, separators=(',', ':')))
    cat = json.load(open(OUT + 'catalog.json')); cat = [c for c in cat if c['id'] != book['id']]
    meta = {k: book[k] for k in ['id', 'title', 'author', 'year', 'blurb']}
    meta.update({'translator': translator, 'shelf': shelf, 'chapters': len(book['chapters']), 'chars': sum(len(p) for c in book['chapters'] for p in c['paras'])})
    i = max(j for j, c in enumerate(cat) if c.get('shelf') == shelf); cat.insert(i + 1, meta)
    open(OUT + 'catalog.json', 'w').write(json.dumps(cat, ensure_ascii=False, indent=0))
    print(book['id'], len(book['chapters']), 'parts', meta['chars'], 'chars')
save(book, 'H. E. Butler', 'Oratory & Rhetoric')

# ---- Dionysius
OCR_FIX = {'Isatak': 'Isaiah', 'Hiterarchs': 'Hierarchs', 'celestial Bangs': 'celestial Beings', ' tn ': ' in ', 'inittatory': 'initiatory',
    'What ἐς meant': 'What is meant', 'tlluminated': 'illuminated', 'the Jeery': 'the fiery', '“ ': '“', ' ”': '”', '‘Concerning': 'Concerning', '‘TIMOTHY': 'TIMOTHY'}
t = open(SRC + 'dionysius.txt', encoding='utf-8', errors='replace').read().replace('\r', '')
t = t[t.index('CAPUT I.'):t.index('THE END.')]
chapters = []; part = 'Celestial Hierarchy'; pend = None
for blk in re.split(r'\n\s*\n', t):
    s = re.sub(r'[ \t]+', ' ', blk).strip()
    if not s: continue
    s = re.sub(r'^(CELESTIAL|ECCLESIASTICAL) HIERARCHY\.? ?[\d‘]*\s*', '', s).strip()   # running heads
    if not s: continue
    m = re.match(r'CAPUT ([IVXLTl1]+)\.?\s*(.*)', s, re.S)
    if m:
        if m.group(1) == 'I' and chapters: part = 'Ecclesiastical Hierarchy'
        n = len(chapters) + 1 if part == 'Celestial Hierarchy' else len([c for c in chapters if c['title'].startswith('Eccl')]) + 1
        chapters.append({'title': f"{'Celestial' if part.startswith('Cel') else 'Ecclesiastical'} Hierarchy · Ch. {ROMAN[n-1] if n <= 12 else ['XIII','XIV','XV'][n-13]}", 'paras': []})
        s = m.group(2).strip()
        if not s: continue
    if not chapters: continue
    if re.fullmatch(r'[\d\W]*', s) or re.match(r'^\d+ [A-Z][a-z]*\.? [ivxl]+\.', s) or re.match(r'^[\d*]\s', s) and len(s) < 400: continue  # page numbers, footnotes
    p = re.sub(r'(\w)- ?\n(\w)', r'\1\2', s).replace('\n', ' ')
    p = re.sub(r'(?<=\w)[?!](?=[\s,;.])(?=\s[a-z])', '', p)
    for a, b2 in OCR_FIX.items(): p = p.replace(a, b2)
    p = re.sub(r'\s+', ' ', p).strip()
    ps = chapters[-1]['paras']
    if ps and not re.search(r'[.?!:"”’)]$', ps[-1]): ps[-1] += ' ' + p
    else: ps.append(p)
if part != 'Ecclesiastical Hierarchy': raise SystemExit('Ecclesiastical part not found')
book = {'id': 'dionysius', 'title': 'The Celestial and Ecclesiastical Hierarchy', 'author': 'Pseudo-Dionysius the Areopagite', 'year': 'c. 500', 'verse': False,
        'blurb': 'The classic Christian account of the nine orders of angels: seraphim, cherubim, thrones, dominions, powers, principalities and more.',
        'source': 'Public domain; translated by John Parker', 'chapters': chapters}
save(book, 'John Parker', 'Religion')
