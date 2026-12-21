"""Builds the study-book JSON files from Project Gutenberg plain-text files.
Usage: python3 tools/build_books.py <folder with NNNN.txt files> <books folder> [book ids...]
       python3 tools/build_books.py - books --contents   (only refresh the "contents" lists in catalog.json)
The text files are the plain-text Project Gutenberg editions (see "pg" below), fetched from the
GITenberg mirrors on GitHub, e.g. https://raw.githubusercontent.com/GITenberg/The-Iliad_2199/master/2199.txt
All of these works and translations are in the public domain in the United States.
The Martyrdom of Man (not on Gutenberg) comes from the Internet Archive scan of the 1872 first edition
(archive.org/details/martyrdomofman72read), cleaned with tools/clean_ocr.py <djvu.txt> mom.txt 363 23029.
Each entry in BOOKS says where the real text starts, what a chapter heading
looks like, and which sections (notes, indexes) to leave out."""
import re, json, sys
SRC, OUT = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/'
EN = set('the and of to that is in it he his was for with as be not but which by they this you i have are from all we their had or so them will one what who on there were an my me when would your if our him been no do these then'.split())
LA = set('et est in non ad ut quod cum sed qui quae quam se esse enim autem atque etiam ab ex de eius nec si sit nam vel hoc id iam tamen neque quidem ita igitur'.split())

def english(p):
    w = re.findall(r"[a-z]+", p.lower())
    return sum(x in EN for x in w) >= sum(x in LA for x in w)

def clean(p):
    p = re.sub(r'\s*\[FN#\d+\]', '', p.replace('_', ''))
    p = re.sub(r'\s*\[(\d+|[a-z]|\*|Footnote [^\]]*)\]', '', p)
    p = re.sub(r'\*\d+\*\s*', '', p)
    return p.strip()

def is_poem(lines):
    # a block of short, indented lines inside a prose book (e.g. Boethius' Songs)
    ls = [x for x in lines if x.strip()]
    return len(ls) >= 2 and all(x.startswith('  ') and len(x.rstrip()) < 72 for x in ls)

def paras(block, verse, poems=False):
    out, cur = [], []
    for l in block + ['']:
        if l.strip() == '':
            if cur:
                v = verse or (poems and is_poem(cur))
                out.append('\n'.join(x.rstrip() for x in cur) if v else re.sub(r'\s+', ' ', ' '.join(cur)).strip())
                cur = []
        else:
            cur.append(l)
    res = []
    for p in out:
        s = p.strip()
        if not s or re.fullmatch(r'[\*\s\.\-=]+', s): continue
        if re.match(r'\[(Footnote|Illustration|Sidenote|FN#)|^\[\d+\]', s): continue
        if re.fullmatch(r'#.*#', s): continue
        if verse or '\n' in p:
            # keep indentation of verse but drop a shared left margin
            ls = p.split('\n'); m = min(len(x) - len(x.lstrip()) for x in ls if x.strip())
            p = '\n'.join(x[m:] for x in ls)
        if verse or '\n' in p:
            p = '\n'.join(x for x in p.split('\n') if not re.fullmatch(r'[\s*]+', x))
        c = clean(p).replace('\ufffd', '')
        if c: res.append(c)
    return res

def nice(t):
    t = re.sub(r'\s+', ' ', t.replace('_', '')).strip().rstrip('.').strip()
    if t.isupper():
        small = {'of', 'the', 'and', 'on', 'in', 'to', 'a', 'an', 'for', 'or', 'by', 'with', 'at', 'from'}
        w = t.title().split(' ')
        t = ' '.join(x.lower() if i and x.lower() in small else x for i, x in enumerate(w))
    t = re.sub(r"(\w)(['’])S\b", r"\1\2s", t).rstrip(',;:').strip()
    t = re.sub(r'\b[A-Za-z]+\b', lambda m: m.group(0).upper() if ROMAN.fullmatch(m.group(0).upper()) and m.group(0) not in ('I', 'a', 'A', 'mix', 'did', 'Did', 'civil', 'Civil') else m.group(0), t)
    return re.sub(r'([.:] )([a-z])', lambda m: m.group(1) + m.group(2).upper(), t)
ROMAN = re.compile(r'(?=[MDCLXVI])M*(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})')

JUNK = re.compile(r'(?i)^\W*(the end|finis|f i n i s|end of (vol|part|the)\b.*|london: printed by.*|gratias tibi domine|the liberal arts press.*|formerly published by.*|\[[A-Z]\].*|footnotes:?|.*printers to her majesty.*|.*project gutenberg.*|\[FN#\d+\].*)\W*$')

def build(b):
    raw = open(SRC + b['file'], encoding='utf-8', errors='replace').read().replace('\r', '')
    for x, y in b.get('fixes', {}).items(): raw = raw.replace(x, y)   # small typing fixes in the source text
    for x, y in b.get('subs', []): raw = re.sub(x, y, raw)            # pattern fixes in the source text
    L = raw.split('\n')
    for i, l in enumerate(L):
        if re.search(r'(?i)END OF (THE|THIS) PROJECT GUTENBERG|^End of (the )?Project Gutenberg', l): L = L[:i]; break
    L = L[b['start'] - 1:]
    for key in ('stop', 'stop2'):
        if b.get(key):
            for i, l in enumerate(L):
                if re.search(b[key], l): L = L[:i]; break
    head = b.get('head'); drop = b.get('drop'); verse = b.get('verse', False)
    secs = []; cur = {'title': b.get('first', b['title']), 'lines': [], 'drop': False}
    secs.append(cur)
    marks = b.get('marks', {})
    for n, l in enumerate(L, b['start']):
        if n in marks:
            cur = {'title': marks[n], 'lines': [l] if b.get('keep_mark_line') else [], 'drop': marks[n] is None}; secs.append(cur)
        elif drop and re.search(drop, l):
            cur = {'title': '', 'lines': [], 'drop': True}; secs.append(cur)
        elif head and re.search(head, l):
            t = l.strip()
            t = b['tf'](t) if b.get('tf') else nice(t)
            cur = {'title': t, 'lines': [l] if b.get('keep_head') else [], 'drop': False}; secs.append(cur)
        else:
            cur['lines'].append(l)
    chapters = []
    for s in secs:
        if s['drop']: continue
        p = paras(s['lines'], verse, b.get('poems', False))
        if b.get('english'): p = [x for x in p if english(x)]
        if b.get('strip'): p = [re.sub(r'\s+', ' ', re.sub(b['strip'], '', x)).strip() if not b.get('verse') else re.sub(b['strip'], '', x) for x in p]
        if b.get('fnum'): p = [re.sub(r"(?<=[A-Za-z!?.,;:'\"])\d+\b", '', x) for x in p]
        if b.get('colon_speakers'): p = [re.sub(r"^([A-Z][a-z]+):\n", r"\1\n", x) for x in p]
        if b.get('linenums'): p = [re.sub(r'(?m)^\s*\d+ ', '', x) for x in p]
        if b.get('speakers'):
            # plays: show "OEDIPUS" as "Oedipus" on its own first line, which the reader turns into a speaker label
            p = [(lambda ls: '\n'.join([ls[0].title()] + ls[1:]) if re.fullmatch(r"[A-Z][A-Z' ]{1,22}\.?", ls[0]) else x)(x.split('\n')) for x in p]
            p = [x for x in p if '\n' in x or not re.fullmatch(r"[A-Z][A-Za-z' ]{1,22}", x)]
        p = [x for x in p if not JUNK.match(x) and not (b.get('skip') and re.search(b['skip'], x))]
        norm = lambda x: re.sub(r'[^a-z]', '', x.lower())
        while p and s['title'] and len(p[0]) < 120 and p[0].upper() == p[0] and (norm(p[0]) in norm(s['title']) or norm(s['title'].split(' · ')[0]) in norm(p[0])): p = p[1:]
        if b.get('drop_title_para') and p and len(p[0]) < 300:
            t0, p0 = norm(s['title'].split(' · ')[-1]), norm(p[0])
            if t0 and p0 and (t0 in p0 or p0 in t0): p = p[1:]
            if ' · ' in s['title']: a_, b_ = s['title'].split(' · ', 1); s['title'] = a_ + ' · ' + re.split(r'(?<=[a-z])\. ', b_)[0]
        if sum(len(x) for x in p) < b.get('min', 200): continue
        chapters.append({'title': s['title'], 'paras': p})
    joined = []
    for c in chapters:
        if joined and joined[-1]['title'] == c['title']: joined[-1]['paras'] += c['paras']
        else: joined.append(c)
    chapters = joined
    gm = b.get('groupmerge')
    if gm:
        merged = []
        for c in chapters:
            key, n = c['title'].rsplit(' ', 1)
            m = merged[-1] if merged else None
            if m and m['key'] == key and sum(len(x) for x in m['paras']) < gm:
                m['paras'] += c['paras']; m['last'] = n
            else:
                merged.append({'key': key, 'first': n, 'last': n, 'paras': list(c['paras'])})
        chapters = [{'title': m['key'] if m['first'] == '1' and m is merged[-1] and False else (f"{m['key']} {m['first']}" + (f"–{m['last']}" if m['last'] != m['first'] else '')), 'paras': m['paras']} for m in merged]
    # merge runs of very short sections (e.g. 291 short laisses) into readable sittings
    mg = b.get('merge')
    if mg:
        merged = []
        for c in chapters:
            if merged and sum(len(x) for x in merged[-1]['paras']) < mg:
                m = merged[-1]; m['last'] = c['title']; m['paras'] += ([c['title']] if b.get('keep_sub') else []) + c['paras']
            else:
                merged.append({'title': c['title'], 'paras': ([c['title']] if b.get('keep_sub') else []) + c['paras']})
        for m in merged:
            u = b.get('unit', '')
            if 'last' in m: m['title'] = f"{u}{m['title']} – {m.pop('last')}".strip()
            elif u: m['title'] = (u[:-2] + ' ' if u.endswith('s ') else u) + m['title']
        chapters = merged
    # split very long sections so one sitting stays a sensible length
    cap = b.get('cap', 60000); out = []
    for c in chapters:
        n = sum(len(x) for x in c['paras'])
        if n <= cap: out.append(c); continue
        k = -(-n // cap); size = n / k; part = []; acc = 0; idx = 1
        for x in c['paras']:
            part.append(x); acc += len(x)
            if acc >= size * idx and idx < k:
                out.append({'title': f"{c['title']} · part {idx}", 'paras': part}); part = []; idx += 1
        if part: out.append({'title': f"{c['title']} · part {idx}" if idx > 1 else c['title'], 'paras': part})
    if b.get('note') and out: out[0]['paras'].insert(0, "Scholar's note: " + b['note'])
    book = {'id': b['id'], 'title': b['title'], 'author': b['author'], 'year': b['year'], 'blurb': b['blurb'], 'verse': verse,
            **({'poems': True} if b.get('poems') else {}),
            'source': 'Public domain' + (f"; translated by {b['tr']}" if b.get('tr') else ''), 'chapters': out}
    s = json.dumps(book, ensure_ascii=False, separators=(',', ':'))
    open(OUT + b['id'] + '.json', 'w').write(s)
    meta = {k: book[k] for k in ['id', 'title', 'author', 'year', 'blurb']}
    if b.get('tr'): meta['translator'] = b['tr']
    if b.get('tags'): meta['tags'] = b['tags']
    meta.update({'shelf': b['shelf'], 'chapters': len(out), 'chars': sum(len(x) for c in out for x in c['paras'])})
    return meta, s


# ---------------- The books ----------------
R = r'[IVXLC]+'
def tusc():
    works = ['Tusculan Disputations', 'On the Nature of the Gods', 'On the Commonwealth']; st = [-1]
    def f(t):
        if re.match(r'BOOK I\.?$', t.strip()): st[0] += 1
        return works[st[0]] + ' · ' + nice(t)
    return f
def caesar():
    st = [-1]
    def f(t):
        if re.match(r'BOOK I\s*$', t.strip()): st[0] += 1
        return ['Gallic War', 'Civil War'][st[0]] + ' · ' + nice(t)
    return f
def tale():
    st = ['']
    def f(t):
        return nice(t)
    return f
def bookch(fmt):
    st = ['']
    def f(t):
        m = re.match(r'BOOK ([IVXL]+)', t.strip())
        if m: st[0] = m.group(1); return 'Book ' + st[0]
        n = re.match(r'CHAPTER ([IVXL]+)', t.strip()).group(1)
        return fmt.format(b=st[0], c=n)
    return f
def booktitled():
    # "BOOK I. ON THE NATURE OF WAR" / "CHAPTER III. THE GENIUS FOR WAR" -> "Book I · The Genius for War"
    st = ['']
    def f(t):
        m = re.match(r'BOOK ([IVXL]+)', t.strip())
        if m: st[0] = m.group(1); return 'Book ' + st[0]
        return 'Book ' + st[0] + ' · ' + nice(re.sub(r'^CHAPTER [IVXL]+\.\s*', '', t.strip()))
    return f
KJV = ['Genesis','Exodus','Leviticus','Numbers','Deuteronomy','Joshua','Judges','Ruth','1 Samuel','2 Samuel','1 Kings','2 Kings',
 '1 Chronicles','2 Chronicles','Ezra','Nehemiah','Esther','Job','Psalms','Proverbs','Ecclesiastes','Song of Solomon','Isaiah','Jeremiah',
 'Lamentations','Ezekiel','Daniel','Hosea','Joel','Amos','Obadiah','Jonah','Micah','Nahum','Habakkuk','Zephaniah','Haggai','Zechariah',
 'Malachi','Matthew','Mark','Luke','John','Acts','Romans','1 Corinthians','2 Corinthians','Galatians','Ephesians','Philippians',
 'Colossians','1 Thessalonians','2 Thessalonians','1 Timothy','2 Timothy','Titus','Philemon','Hebrews','James','1 Peter','2 Peter',
 '1 John','2 John','3 John','Jude','Revelation']
def kjv_marks(f):
    """One section per Bible chapter, named like "Ephesians 6". A book's title line is left out."""
    L = open(SRC + f, encoding='utf-8', errors='replace').read().replace('\r', '').split('\n')
    marks = {}; bk = -1
    for i, l in enumerate(L):
        m = re.match(r'(\d+):1 ', l)
        if not m: continue
        if m.group(1) == '1':
            bk += 1; j = i - 1
            while not L[j].strip(): j -= 1
            marks[j + 1] = None
        marks[i + 1] = f"{KJV[bk]} {m.group(1)}"
    return marks
KJV_MARKS = kjv_marks('10.txt') if __import__('os').path.exists(SRC + '10.txt') else {}
def imit():
    st = ['']
    def f(t):
        m = re.match(r'THE ([A-Z]+) BOOK', t)
        if m: st[0] = {'FIRST': '1', 'SECOND': '2', 'THIRD': '3', 'FOURTH': '4'}[m.group(1)]; return 'Book ' + st[0]
        return f"Book {st[0]}, Ch. {t.split()[1]}"
    return f
def sura(t):
    m = re.match(r'SURA\d*\s+([IVXLC]+)\.?\d*\s*-?\s*\d*\s*-?\s*(.*?)\s*(\[.*)?$', t)
    if not m: return nice(t)
    return f"Sura {m.group(1)} · " + (nice(re.sub(r'\d+', '', m.group(2)).strip(' .-')) or 'The Opening')
def shk_start(f):
    """First line of the play itself: "THE PROLOGUE" or "ACT I" just before the first "SCENE I." (the contents list uses "Scene I.")."""
    if not __import__('os').path.exists(SRC + f): return 1
    L = open(SRC + f, encoding='utf-8', errors='replace').read().replace('\r', '').split('\n')
    sc = next(i for i, l in enumerate(L) if re.match(r'SCENE I\.', l))
    act = max(i for i in range(sc) if re.match(r'ACT I\.?\s*$', L[i]))
    pro = [i for i in range(act) if re.match(r'(THE )?PROLOGUE\.?\s*$', L[i])]
    return (pro[-1] if pro and act - pro[-1] < 60 else act) + 1
def shk_tf():
    st = ['']
    def f(t):
        t = t.strip()
        m = re.match(r'ACT ([IVX]+)', t)
        if m: st[0] = m.group(1); return 'Act ' + st[0]
        m = re.match(r'SCENE ([IVX]+)\.\s*(.*)', t)
        if m: return f"Act {st[0]}, Scene {m.group(1)}" + (f" · {m.group(2).rstrip('.')}" if m.group(2) else '')
        return t.title().replace('The ', '').rstrip('.')
    return f
SHK = dict(author='William Shakespeare', shelf='Epics & Plays', verse=True, speakers=True, head=r'^(ACT [IVX]+\.?\s*$|SCENE [IVX]+\.|EPILOGUE\.?\s*$|THE PROLOGUE\.?\s*$)')
def toc_marks(f, toc, body):
    """Chapter titles from a contents list whose chapters are a Roman numeral line, then the title (and a page number);
    each body line that is only that Roman numeral starts the chapter. Long titles keep their first part and the dates."""
    import os
    if not os.path.exists(SRC + f): return {}
    L = open(SRC + f, encoding='utf-8', errors='replace').read().replace('\r', '').split('\n')
    titles = {}; i = toc
    while i < body:
        m = re.fullmatch(r'([IVXL]+)\.?\s*', L[i])
        if m:
            j = i + 1; t = []
            while not L[j].strip(): j += 1
            while L[j].strip(): t.append(L[j].strip()); j += 1
            t = re.sub(r'[ .]*\d+$', '', ' '.join(t)); t = re.sub(r'(\s*\.)+\s*$', '', t)
            date = re.search(r'\(\d{4}[^)]*\)\s*$', t)
            t = nice(t.split('--')[0].split('(')[0]) + (' ' + date.group(0).strip() if date and '(' not in t.split('--')[0] else '')
            titles[m.group(1)] = t; i = j
        else: i += 1
    out = {}
    for n in range(body, len(L)):
        m = re.fullmatch(r'([IVXL]+)\.?\s*', L[n])
        if m and m.group(1) in titles: out[n + 1] = f"{m.group(1)}. {titles[m.group(1)]}"
    return out
def chapter_marks(f, a, b, head=r'CHAPTER ([IVXLC]+)\.', label='Chapter', prefix=''):
    """"CHAPTER IV." followed by its title in capitals on the next lines -> {line: "Chapter IV · Title"}."""
    import os
    if not os.path.exists(SRC + f): return {}
    L = open(SRC + f, encoding='utf-8', errors='replace').read().replace('\r', '').split('\n')
    out = {}
    for n in range(a - 1, min(b, len(L))):
        m = re.fullmatch(head, L[n].strip())
        if not m: continue
        t = []; j = n + 1
        while j < len(L) and not L[j].strip() and j < n + 3: j += 1
        while j < len(L) and L[j].strip() and not re.search(r'[a-z]', L[j]): t.append(L[j].strip()); j += 1
        out_t = f"{prefix}{label} {m.group(1)}" + (f" · {nice(' '.join(t))}" if t else '')
        out[n + 1] = out_t
    return out
def nexttitle_marks(f, a, b, head=r'Chapter ([IVXLC]+)\.', books=r'^Book ([IVXLC]+)\.', label='Chapter', join=False):
    """Karamazov style: "Book I. Name", then "Chapter I." with its title on the next line -> mark on the title line."""
    import os
    if not os.path.exists(SRC + f): return {}
    L = open(SRC + f, encoding='utf-8', errors='replace').read().replace('\r', '').split('\n')
    out = {}; bk = ''
    for n in range(a - 1, b):
        s = L[n].strip()
        mb = re.match(books, s)
        if mb: bk = f"Book {mb.group(1)}, "; continue
        if s == 'EPILOGUE': bk = 'Epilogue, '; continue
        m = re.fullmatch(head, s)
        if not m: continue
        j = n + 1
        while j < len(L) and not L[j].strip(): j += 1
        t = L[j].strip(); k = j + 1
        while join and k < len(L) and L[k].strip(): t += ' ' + L[k].strip(); k += 1
        out[j + 1] = f"{bk}{label} {m.group(1)} · {re.sub(r'\s+', ' ', t.replace('_', '')).strip().rstrip('.')}"
    return out
def wp_marks(a, b):
    """War and Peace: "BOOK ONE: 1805" then "CHAPTER I" (no titles) -> {line: "Book One (1805), Chapter I"}."""
    import os
    if not os.path.exists(SRC + '2600.txt'): return {}
    L = open(SRC + '2600.txt', encoding='utf-8', errors='replace').read().replace('\r', '').split('\n')
    out = {}; bk = ''
    for n in range(a - 1, b):
        s = L[n].strip()
        m = re.fullmatch(r'BOOK ([A-Z]+): (.+)', s)
        if m: bk = f"Book {m.group(1).title()} ({m.group(2).replace(' - ', '–')}), "; continue
        if re.fullmatch(r'(FIRST|SECOND) EPILOGUE(: .+)?', s): bk = s.split(':')[0].title() + ', '; continue
        m = re.fullmatch(r'CHAPTER ([IVXLC]+)', s)
        if m: out[n + 1] = f"{bk}Chapter {m.group(1)}"
    return out
def faust_scene(m):
    """Faust: blank the scene's name and cast-list lines after its number, keeping line numbers, so the first speaker stays."""
    ls = m[2].split('\n')[:-1]; out = list(ls)
    k = next((i for i, l in enumerate(ls) if l.strip()), len(ls))
    while k < len(ls) and ls[k].strip() and not re.search(r'[a-z]', ls[k]): out[k] = ''; k += 1   # the scene's name
    for i, l in enumerate(ls):
        if re.search(r'[a-z]', l): break
        nxt = next((x for x in ls[i + 1:] if x.strip()), 'x')
        if l.strip() and not re.search(r'[a-z]', nxt) and not nxt.startswith('('): out[i] = ''
    return f'\n{m[1]}\n' + ''.join(x + '\n' for x in out)
def partch_marks(f, a, b, part=r'PART ([IVX]+)', ch=r'CHAPTER ([IVXL]+)'):
    """Novels in parts whose chapters restart each part -> {line: "Part I, Chapter III"}."""
    import os
    if not os.path.exists(SRC + f): return {}
    L = open(SRC + f, encoding='utf-8', errors='replace').read().replace('\r', '').split('\n')
    out = {}; pt = ''
    for n in range(a - 1, min(b, len(L))):
        s = L[n].strip()
        m = re.fullmatch(part, s)
        if m: pt = f"Part {m.group(1)}, "; continue
        if s == 'EPILOGUE': pt = ''; out[n + 1] = 'Epilogue'; continue
        m = re.fullmatch(ch, s)
        if m: out[n + 1] = f"{pt}Chapter {m.group(1)}"
    return out
def toc_head(f, a, b):
    """A heading regex made from the chapter titles in a contents list ("XII. THE MINISTER'S VIGIL")."""
    import os
    if not os.path.exists(SRC + f): return r'^$x'
    L = open(SRC + f, encoding='utf-8', errors='replace').read().replace('\r', '').split('\n')
    ts = [re.sub(r'^\s*[IVXL]+\.\s*', '', l).strip() for l in L[a - 1:b] if l.strip()]
    return r'^(' + '|'.join(re.escape(t) for t in ts) + r')\s*$'
SCI = ("This is a historical science book. Some of its ideas have since been corrected or replaced, "
       "so read it to see how science grew, not as today's textbook.")
def joined_marks(f, a, b, head, prefix=''):
    """Headings that run onto the next lines ("Chapter I. The Connection Between ... / Of Ourselves.") -> one title. Use with drop_title_para."""
    import os
    if not os.path.exists(SRC + f): return {}
    L = open(SRC + f, encoding='utf-8', errors='replace').read().replace('\r', '').split('\n')
    out = {}
    for n in range(a - 1, min(b, len(L))):
        m = re.match(head, L[n].strip())
        if not m: continue
        t = [L[n].strip()]; j = n + 1
        while j < len(L) and L[j].strip(): t.append(L[j].strip()); j += 1
        t = re.sub(r'\s+', ' ', ' '.join(t)).rstrip('.')
        out[n + 1] = prefix + re.sub(r'^Chapter ([IVXL]+)\. ', r'Chapter \1 · ', t)
    return out
def chaucer_tf():
    """Tale headings: the named tale, then its "THE PROLOGUE." and "THE TALE." parts."""
    st = ['']
    def f(t):
        t = re.sub(r'\s*<\w+>\s*', '', t).strip().rstrip('.')
        if re.match(r'THE (PROLOGUE|TALE)$', t): return st[0] + (' · Prologue' if 'PROLOGUE' in t else '')
        st[0] = nice(t); return st[0]
    return f
def play(id, pg, title, year, blurb):
    return dict(SHK, id=id, pg=pg, file=f's{pg}.txt', title=title, year=year, blurb=blurb, start=shk_start(f's{pg}.txt'), tf=shk_tf(), skip=r'^heard\.$')
CAES = r'^(CAIUS JULIUS CAESAR|CAIUS JULIUS CASAR|D\. OCTAVIUS CAESAR AUGUSTUS|TIBERIUS NERO CAESAR|CAIUS CAESAR CALIGULA|TIBERIUS CLAUDIUS DRUSUS CAESAR|NERO CLAUDIUS CAESAR|SERGIUS SULPICIUS GALBA|A\.  SALVIUS OTHO|AULUS VITELLIUS|T\. FLAVIUS VESPASIANUS AUGUSTUS|TITUS FLAVIUS VESPASIANUS AUGUSTUS|TITUS FLAVIUS DOMITIANUS)\.'
BOOKS = [
# ---- Epics & plays
dict(id='iliad', pg=2199, file='2199.txt', title='The Iliad', author='Homer', year='c. 750 BC', tr='Samuel Butler', shelf='Epics & Plays',
     blurb='The anger of Achilles and the last weeks of the Trojan War.', start=56, head=r'^BOOK '+R+r'\s*$'),
dict(id='odyssey', pg=1727, file='1727.txt', title='The Odyssey', author='Homer', year='c. 725 BC', tr='Samuel Butler', shelf='Epics & Plays',
     blurb='Odysseus spends ten years trying to sail home from Troy.', start=346, head=r'^Book '+R+r'\s*$', stop=r'^\s*FOOTNOTES\s*$'),
dict(id='aeneid', pg=228, file='228.txt', title='The Aeneid', author='Virgil', year='19 BC', tr='John Dryden', shelf='Epics & Plays', verse=True,
     blurb="A Trojan refugee's journey to Italy and the founding of Rome.", start=40, head=r'^\s*BOOK '+R+r'\s*$'),
dict(id='sophocles', speakers=True, pg=31, file='31.txt', title='The Oedipus Plays', author='Sophocles', year='c. 429 BC', tr='F. Storr', shelf='Epics & Plays', verse=True,
     blurb='Oedipus the King, Oedipus at Colonus and Antigone: fate, pride and duty.', start=33, first='Oedipus the King', marks={2593:'Oedipus at Colonus', 5640:'Antigone'}, cap=45000, skip=r'Translation by F\. Storr|^First published in|^ARGUMENT$|^DRAMATIS PERSONAE'),
dict(id='metamorphoses', pg=21765, file='21765.txt', title='Metamorphoses (Books I–VII)', author='Ovid', year='8 AD', tr='Henry T. Riley', shelf='Epics & Plays',
     blurb='The great book of Greek and Roman myths, from Creation to Medea.', start=488, head=r'^BOOK THE [A-Z]+\.\s*$', stop=r'^\s*(INDEX|FOOTNOTES)\s*$', stop2=r"^The Hamilton, Locke and Clark"),
dict(id='inferno', pg=1001, file='1001.txt', title='Inferno', author='Dante Alighieri', year='c. 1320', tr='Henry Wadsworth Longfellow', shelf='Epics & Plays', verse=True,
     blurb="Dante's guided descent through the nine circles of Hell.", start=192, head=r'^Inferno: Canto', tf=lambda t: t.replace('Inferno: ', ''), merge=9000),
dict(id='oresteia', speakers=True, pg=8604, file='8604.txt', title='The Oresteia', author='Aeschylus', year='458 BC', tr='E. D. A. Morshead', shelf='Epics & Plays', verse=True,
     blurb="Agamemnon comes home from Troy to his wife's revenge, his son avenges him, and the Furies hunt the son until Athena sets up a court.",
     start=106, first='Agamemnon', marks={2639: 'The Libation-Bearers', 4336: 'The Furies'}, cap=45000, skip=r'^DRAMATIS PERSONAE|^AGAMEMNON$|^[A-Z][^\n]*\n(?:[A-Z][A-Z ]+\n){3,}',   # cast lists
     subs=[(r'(?m)^([B-HJ-NP-Z]) ([a-z]+)', r'\1\2'), (r'(?m)^_([A-Z][a-z-]+)_ ([A-Z][A-Z ,]+)$', r'[\1 \2.]')]),   # split drop capitals: "L ord"
dict(id='purgatorio', pg=1002, file='1002.txt', title='Purgatorio', author='Dante Alighieri', year='c. 1320', tr='Henry Wadsworth Longfellow', shelf='Epics & Plays', verse=True,
     blurb='Dante and Virgil climb the mountain of Purgatory, where souls are made clean, and Dante meets Beatrice at the top.', start=80, head=r'^Purgatorio: Canto', tf=lambda t: t.replace('Purgatorio: ', ''), merge=9000),
dict(id='paradiso', pg=1003, file='1003.txt', title='Paradiso', author='Dante Alighieri', year='c. 1320', tr='Henry Wadsworth Longfellow', shelf='Epics & Plays', verse=True,
     blurb='Beatrice leads Dante up through the heavens to the vision of God, the end of the Divine Comedy.', start=81, head=r'^Paradiso: Canto', tf=lambda t: t.replace('Paradiso: ', ''), merge=9000),
dict(id='canterbury', pg=2383, file='2383.txt', title='The Canterbury Tales', author='Geoffrey Chaucer', year='c. 1400', tr='modernised spelling by D. Laing Purves', shelf='Epics & Plays', verse=True,
     blurb='Thirty pilgrims riding to Canterbury tell each other stories: knights, millers, a wife of Bath and a pardoner, funny, rude and holy.',
     start=1348, first='The General Prologue', head=r"^(THE [A-Z’ ]+ TALE|CHAUCER’S TALE OF [A-ZŒ ]+|THE PROLOGUE|THE TALE)\.?\s*(<\w>)?\s*$", tf=chaucer_tf(), stop=r'^THE END OF THE CANTERBURY TALES', drop=r'^ *Notes? to ',
     subs=[(r'(?m)^(.*?\S) {3,}\S.*$', r'\1'), (r' ?<\w+>', ''), (r'\*', '')], cap=45000),
dict(id='euripides', speakers=True, pg=15081, file='15081.txt', title='Medea, Hippolytus and The Bacchae', author='Euripides', year='431–405 BC', tr='Theodore Alois Buckley', shelf='Epics & Plays',
     blurb="Three great tragedies: Medea's revenge on Jason, Phaedra's fatal love for her stepson, and the god Dionysus punishing Thebes.",
     start=6175, first='Medea', marks={7536: None, 7750: 'Hippolytus', 9217: None, 10896: 'The Bacchae'}, stop=r'^NOTES ON THE BACCH', cap=45000,
     skip=r'^Persons Represented|^The Argument|^PERSONS REPRESENTED|^(?:[A-Z][A-Z ]+\. ){3,}|^THE ARGUMENT|^(MEDEA|HIPPOLYTUS|THE BACCHÆ)\.$|^\*[ *]+$|^[A-Z][^\n]*\n(?:[A-Z][A-Z .,Æ]+\n){3,}'),
dict(id='phaedra', speakers=True, pg=1977, file='1977.txt', title='Phaedra', author='Jean Racine', year='1677', tr='Robert Bruce Boswell', shelf='Epics & Plays', verse=True,
     blurb="Queen Phaedra is consumed by a forbidden love for her stepson Hippolytus, France's greatest tragedy.", start=117, head=r'^(ACT [IVX]+|SCENE [IVX]+\.?)\s*$', tf=shk_tf(), subs=[(r'(?m)^ {10}', ''), (r'(?m)^SCENE ([IVX]+)\s*$', r'SCENE \1.')]),
dict(id='beowulf', linenums=True, pg=16328, file='16328.txt', title='Beowulf', author='Anonymous', year='c. 1000', tr='J. Lesslie Hall', shelf='Epics & Plays', verse=True,
     blurb='A hero fights the monster Grendel, its mother, and at last a dragon.', start=940, head=r'^'+R+r'\.\s*$', merge=7000, unit='Fitts ', stop=r'^ADDENDA'),
dict(id='roland', pg=391, file='391.txt', title='The Song of Roland', author='Anonymous', year='c. 1100', tr='Charles Scott Moncrieff', shelf='Epics & Plays', verse=True,
     blurb="Charlemagne's rear guard makes its last stand in the Pyrenees.", start=48, head=r'^\s*'+R+r'\s*$', merge=9000, unit='Laisses '),
dict(play('henry-v', 1521, 'Henry V', '1599', 'Young King Henry leads a small, sick English army against France, ending at the battle of Agincourt.'), head=SHK['head'].replace('|THE PROLOGUE', '|(THE )?PROLOGUE')),   # its Chorus opens with "PROLOGUE."
play('cymbeline', 1538, 'Cymbeline', '1610', 'A British princess, a banished husband, a wicked queen and a wager on her faithfulness, in a tale of disguise and reunion.'),
play('tempest', 1540, 'The Tempest', '1611', 'A magician on an island raises a storm to bring his old enemies to him; spirits, a monster and young love follow.'),
play('midsummer', 1514, "A Midsummer Night's Dream", '1595', 'Lovers lost in an enchanted wood, quarrelling fairies, and some very bad actors.'),
play('much-ado', 1519, 'Much Ado About Nothing', '1599', 'Beatrice and Benedick swear they will never marry; their friends trick them into love.'),
play('twelfth-night', 1526, 'Twelfth Night', '1601', 'A shipwrecked girl disguises herself as a boy, and everyone falls for the wrong person.'),
play('as-you-like-it', 1523, 'As You Like It', '1599', 'Exiles, disguises and love letters on trees in the Forest of Arden.'),
play('romeo-and-juliet', 1513, 'Romeo and Juliet', '1597', "Two young lovers from feuding families in Verona."),
play('macbeth', 1533, 'Macbeth', '1606', 'Three witches, a prophecy, and a Scottish lord who murders his way to the crown.'),
play('othello', 1531, 'Othello', '1604', 'A great general is poisoned with jealousy by the man he trusts most.'),
play('king-lear', 1532, 'King Lear', '1606', 'An old king divides his kingdom by flattery and loses everything.'),
play('julius-caesar', 1522, 'Julius Caesar', '1599', "The plot to kill Caesar, Brutus's doubts, and Mark Antony's famous speech."),
play('merchant-of-venice', 1515, 'The Merchant of Venice', '1596', 'Antonio borrows from the moneylender Shylock with a pound of flesh as the bond, and Portia disguises herself as a lawyer. Its treatment of Shylock as a Jew is part of what readers still argue about.'),
play('richard-ii', 1512, 'Richard II', '1595', 'A poetic, unwise king is pushed off his throne by his cousin Bolingbroke, starting the Wars of the Roses story.'),
play('henry-iv-1', 1516, 'Henry IV, Part 1', '1597', 'Prince Hal drinks with Falstaff in the taverns, then must face the rebel Hotspur in battle.'),
dict(play('henry-iv-2', 1518, 'Henry IV, Part 2', '1598', 'The old king is dying, the rebels rise again, and Hal must decide what to do about Falstaff.'), start=126, first='Induction'),
play('coriolanus', 1535, 'Coriolanus', '1608', "Rome's greatest soldier despises the common people, and their hatred drives him to join his enemies."),
# ---- Philosophy
dict(id='apology', pg=1656, file='1656.txt', title='Apology', author='Plato', year='c. 399 BC', tr='Benjamin Jowett', shelf='Philosophy',
     blurb='Socrates defends his life and his questioning at his trial in Athens.', start=470, first='The Defence of Socrates', cap=25000),
dict(id='meno', pg=1643, file='1643.txt', title='Meno', author='Plato', year='c. 385 BC', tr='Benjamin Jowett', shelf='Philosophy',
     blurb="Can virtue be taught? Socrates helps a slave boy discover geometry and argues that learning is remembering.", start=897, first='Meno', cap=25000),
dict(id='crito', pg=1657, file='1657.txt', title='Crito', author='Plato', year='c. 399 BC', tr='Benjamin Jowett', shelf='Philosophy',
     blurb="In prison before his death, Socrates explains to his friend Crito why he will not escape.", start=167, first='Crito', cap=25000),
dict(id='phaedo', pg=1658, file='1658.txt', title='Phaedo', author='Plato', year='c. 375 BC', tr='Benjamin Jowett', shelf='Philosophy',
     blurb="Socrates' last day: his arguments that the soul is immortal, and his calm death.", start=1381, first='Phaedo', cap=25000),
dict(id='montaigne-1', pg=3600, file='3600.txt', title="Montaigne's Essays, Book I", author='Michel de Montaigne', year='1580', tr='Charles Cotton, edited by W. C. Hazlitt', shelf='Philosophy',
     blurb='Book One: on fear, friendship, cannibals, the education of children, and how to philosophise is to learn to die.', start=2109, marks=chapter_marks('3600.txt', 2109, 16395, r'CHAPTER ([IVXLC]+)'), stop=r'^ESSAYS OF MONTAIGNE$|^\*\*\* END', drop=r'ETEXT EDITOR’S BOOKMARKS', skip=r"^[A-Z0-9][A-Z0-9 ,.;:’'“”!?()—-]+$", merge=9000),
dict(id='montaigne-2', pg=3600, file='3600.txt', title="Montaigne's Essays, Book II", author='Michel de Montaigne', year='1580', tr='Charles Cotton, edited by W. C. Hazlitt', shelf='Philosophy',
     blurb='Book Two, with the long Apology for Raymond Sebond: what can we really know?', start=16400, marks=chapter_marks('3600.txt', 16400, 36156, r'CHAPTER ([IVXLC]+)'), stop=r'^ESSAYS OF MONTAIGNE$|^\*\*\* END', drop=r'ETEXT EDITOR’S BOOKMARKS', skip=r"^[A-Z0-9][A-Z0-9 ,.;:’'“”!?()—-]+$", merge=9000),
dict(id='montaigne-3', pg=3600, file='3600.txt', title="Montaigne's Essays, Book III", author='Michel de Montaigne', year='1588', tr='Charles Cotton, edited by W. C. Hazlitt', shelf='Philosophy',
     blurb='Book Three, his last and most personal essays: on repentance, vanity, experience and living well.', start=36163, marks=chapter_marks('3600.txt', 36163, 52200, r'CHAPTER ([IVXLC]+)'), stop=r'^ESSAYS OF MONTAIGNE$|^\*\*\* END', drop=r'ETEXT EDITOR’S BOOKMARKS', skip=r"^[A-Z0-9][A-Z0-9 ,.;:’'“”!?()—-]+$", merge=9000),
dict(id='descartes-method', pg=59, file='59.txt', title='Discourse on the Method', author='René Descartes', year='1637', tr='John Veitch', shelf='Philosophy',
     blurb='"I think, therefore I am": Descartes doubts everything he can, to find one thing he cannot doubt, and a method for the sciences.', start=54, head=r'^(PART [IVX]+|PREFATORY NOTE BY THE AUTHOR)$'),
dict(id='rousseau-inequality', pg=11136, file='11136.txt', title='Discourse on Inequality', author='Jean-Jacques Rousseau', year='1755', shelf='Philosophy',
     blurb='Where does inequality among people come from? Rousseau imagines humans in a state of nature, and how property changed everything.', start=88, first='The Question of the Academy of Dijon', head=r'^(DISCOURSE FIRST PART|SECOND PART|A DISCOURSE UPON THE ORIGIN)', tf=lambda t: 'Dedication and Preface' if t.startswith('A DISCOURSE') else nice(t.replace('DISCOURSE ', '')), skip=r'^MANKIND$|^\[?Transcriber|Indented lines indicate'),
dict(id='kant-groundwork', pg=5682, file='5682.txt', title='Groundwork of the Metaphysics of Morals', author='Immanuel Kant', year='1785', tr='Thomas Kingsmill Abbott', shelf='Philosophy',
     blurb='The categorical imperative: act only on a rule you could will to be a law for everyone, and treat people as ends, never merely as means.', start=275, first='First Section', head=r'^\s+(SECOND|THIRD) SECTION\s*$', skip=r"^[A-Z0-9][A-Z0-9 ,.;:’'“”!?()—-]+$"),
dict(id='epictetus-discourses', pg=10661, file='10661.txt', title='Discourses of Epictetus', author='Epictetus', year='c. 108', tr='George Long', shelf='Philosophy',
     blurb="A freed slave's Stoic lessons, taken down by his student: what is in our power, and what is not.", start=148, head=r'^(A SELECTION FROM THE DISCOURSES|THE ENCHEIRIDION)', tf=lambda t: 'Selected Discourses' if 'SELECTION' in t else 'The Encheiridion, or Manual', cap=40000),
dict(id='pascal-pensees', pg=46921, file='46921.txt', title='Pensées', author='Blaise Pascal', year='1670', tr='C. Kegan Paul', shelf='Philosophy',
     blurb='Notes for an unfinished defence of Christianity: the wager, the thinking reed, and "the heart has its reasons which reason knows nothing of."', start=409, head=r"^_((?!FOR )[A-Z][A-Z ,.’'-]{5,})_\.?\s*$", tf=lambda t: nice(t.strip('_. ')), drop=r'^_NOTES', stop=r'^\s*(_INDEX|INDEX:|\[?Transcriber|TRANSCRIBER)', skip=r'WHITTINGHAM|CHISWICK PRESS', merge=12000),
dict(id='aquinas-god', pg=17611, file='17611.txt', title='Summa Theologica: On God', author='Thomas Aquinas', year='1274', tr='Fathers of the English Dominican Province', shelf='Religion',
     blurb='The first 26 questions of the Summa: what theology is, the five ways to prove God exists, and what can be known about God.', start=309,
     marks=chapter_marks('17611.txt', 309, 13739, head=r'QUESTION (\d+)', label='Question'), stop=r'^QUESTION 27\s*$', skip=r'^\((?i:in) \w+ Articles?\)$|'+r"^[A-Z0-9][A-Z0-9 ,.;:’'“”!?()—-]+$", merge=12000),
dict(id='novum-organum', pg=45988, file='45988.txt', title='Novum Organum', author='Francis Bacon', year='1620', tr='edited by Joseph Devey', shelf='Philosophy',
     blurb="Bacon's new method for science: test nature with careful experiments, and beware the four 'idols' that trick the mind.", start=120, head=r'^(PREFACE|APHORISMS--BOOK [I]+)\s*$', tf=lambda t: nice(t.replace('--', ' · ')), subs=[(r'=([^=\n]+)=', r'\1')], stop=r'^\[Transcriber’s Notes', cap=40000),
dict(id='plotinus-1', pg=42930, file='42930.txt', title='The Enneads of Plotinus, Vol. 1', author='Plotinus', year='c. 270', tr='Kenneth Sylvan Guthrie', shelf='Philosophy',
     blurb="The great work of Neoplatonism: the One, Intelligence and the Soul, and how the soul climbs back to its source. Guthrie arranges the treatises in the order Plotinus wrote them.", start=1440, head=r'^[A-Z]+ ENNEAD, BOOK [A-Z]+\.$', stop=r'^(Transcriber|CONCORDANCE)', skip=r"^[A-Z0-9][A-Z0-9 ,.;:’'“”!?()—-]+$", cap=45000),
dict(id='plotinus-2', pg=42931, file='42931.txt', title='The Enneads of Plotinus, Vol. 2', author='Plotinus', year='c. 270', tr='Kenneth Sylvan Guthrie', shelf='Philosophy',
     blurb='Volume 2 of the Enneads, in the order Plotinus wrote them.', start=79, head=r'^[A-Z]+ ENNEAD, BOOK [A-Z]+\.$', stop=r'^(Transcriber|CONCORDANCE)', skip=r"^[A-Z0-9][A-Z0-9 ,.;:’'“”!?()—-]+$", cap=45000),
dict(id='plotinus-3', pg=42932, file='42932.txt', title='The Enneads of Plotinus, Vol. 3', author='Plotinus', year='c. 270', tr='Kenneth Sylvan Guthrie', shelf='Philosophy',
     blurb='Volume 3 of the Enneads, in the order Plotinus wrote them.', start=79, head=r'^[A-Z]+ ENNEAD, BOOK [A-Z]+\.$', stop=r'^(Transcriber|CONCORDANCE)', skip=r"^[A-Z0-9][A-Z0-9 ,.;:’'“”!?()—-]+$", cap=45000),
dict(id='plotinus-4', pg=42933, file='42933.txt', title='The Enneads of Plotinus, Vol. 4', author='Plotinus', year='c. 270', tr='Kenneth Sylvan Guthrie', shelf='Philosophy',
     blurb='Volume 4 of the Enneads, in the order Plotinus wrote them.', start=81, head=r'^[A-Z]+ ENNEAD, BOOK [A-Z]+\.$', stop=r'^CONCORDANCE', skip=r"^[A-Z0-9][A-Z0-9 ,.;:’'“”!?()—-]+$", cap=45000),
dict(id='symposium', pg=1600, file='1600.txt', title='Symposium', author='Plato', year='c. 385 BC', tr='Benjamin Jowett', shelf='Philosophy',
     blurb='A dinner party where friends take turns praising love.', start=970, first='Symposium', cap=25000),
dict(id='ethics', pg=8438, file='8438.txt', title='Nicomachean Ethics', author='Aristotle', year='c. 340 BC', tr='D. P. Chase', shelf='Philosophy',
     blurb='What a good life is, and how good character is built by habit.', start=850, head=r'^BOOK '+R+r'\s*$', stop=r'^NOTES\s*$'),
dict(id='politics', pg=6762, file='6762.txt', title='Politics', author='Aristotle', year='c. 350 BC', tr='William Ellis', shelf='Philosophy',
     blurb='How cities are formed and which constitutions work best.', start=517, head=r'^BOOK '+R+r'\s*$', stop=r'^INDEX\s*$'),
dict(id='poetics', pg=1974, file='1974.txt', title='Poetics', author='Aristotle', year='c. 335 BC', tr='S. H. Butcher', shelf='Oratory & Rhetoric',
     blurb='The first great study of how stories, plot and tragedy work.', start=98, head=r'^'+R+r'\s*$', tf=lambda t: 'Section '+t, merge=8000),
dict(id='enchiridion', pg=45109, file='45109.txt', title='The Enchiridion', author='Epictetus', year='c. 125', tr='Thomas W. Higginson', shelf='Philosophy',
     blurb='A pocket handbook of Stoic advice: control what you can, accept the rest.', start=410, head=r'^\s*'+R+r'\s*$', merge=6000, unit='Sayings ', stop=r"The Library of Liberal Arts"),
dict(id='lucretius', pg=785, file='785.txt', title='On the Nature of Things', author='Lucretius', year='c. 55 BC', tr='William Ellery Leonard', shelf='Philosophy', verse=True,
     blurb='A Roman poem explaining atoms, the soul, and why we need not fear death.', start=47, head=r'^BOOK '+R+r'\s*$'),
dict(id='boethius', pg=14328, file='14328.txt', title='The Consolation of Philosophy', author='Boethius', year='524', tr='H. R. James', shelf='Philosophy', poems=True,
     blurb='Awaiting execution, a Roman statesman is visited by Lady Philosophy.', start=279, head=r'^BOOK '+R+r'\.\s*$', stop=r'^EPILOGUE\.'),
dict(id='confessions', pg=3296, file='3296.txt', title='Confessions', author='Augustine of Hippo', year='c. 400', tr='E. B. Pusey', shelf='Philosophy',
     blurb='The first great autobiography: a restless young man searches for truth.', start=52, head=r'^BOOK '+R+r'\s*$'),
dict(id='leviathan', pg=3207, file='3207.txt', title='Leviathan', author='Thomas Hobbes', year='1651', shelf='Philosophy',
     blurb='Why people give up some freedom to a strong state, to escape a war of all against all.', start=396, head=r'^CHAPTER '+R+r'\.', merge=20000),
# ---- Oratory & rhetoric
dict(id='cicero-orator', pg=9776, file='9776.txt', title='Brutus and Orator', author='Cicero', year='46 BC', tr='E. Jones', shelf='Oratory & Rhetoric',
     blurb="Cicero's history of Rome's great speakers, and his portrait of the perfect orator.", start=108, first='Brutus, or the History of Eloquence', marks={3720:'The Orator'}, cap=40000),
dict(id='cicero-duties', pg=47001, file='47001.txt', title='On Duties', author='Cicero', year='44 BC', tr='Walter Miller', shelf='Oratory & Rhetoric',
     blurb='A letter to his son on honour, usefulness, and what to do when they clash.', start=344, head=r'^LIBER .*/ BOOK', tf=lambda t: nice(t.split('/')[1]), english=True, stop=r'^INDEX\s*$'),
dict(id='cicero-friendship', pg=2808, file='2808.txt', title='On Friendship and On Old Age', author='Cicero', year='44 BC', tr='E. S. Shuckburgh', shelf='Oratory & Rhetoric',
     blurb='Two short, warm dialogues on true friendship and on growing old well.', start=168, head=r'^\s*(ON FRIENDSHIP|ON OLD AGE)\s*$', cap=30000),
dict(id='cicero-tusculan', pg=14988, file='14988.txt', title='Tusculan Disputations', author='Cicero', year='45 BC', tr='C. D. Yonge', shelf='Oratory & Rhetoric',
     blurb='Talks on death, pain and grief, plus On the Nature of the Gods and On the Commonwealth.', start=181, head=r'^BOOK '+R+r'\.?\s*$', tf=tusc()),
dict(id='cicero-letters', pg=2812, file='2812.txt', title='Letters of Cicero', author='Cicero', year='68–43 BC', tr='E. S. Shuckburgh', shelf='Oratory & Rhetoric',
     blurb="Cicero's private letters to friends and family as the Roman Republic falls.", start=395, head=r'^'+R+r'\s*$', tf=lambda t: 'Letter '+t, merge=12000),
dict(id='demosthenes-1', pg=9060, file='9060.txt', title='Speeches of Demosthenes, Vol. 1', author='Demosthenes', year='c. 350 BC', tr='A. W. Pickard-Cambridge', shelf='Oratory & Rhetoric',
     blurb="The Philippics, the Olynthiacs and On the Embassy: Athens' greatest speaker warns against Philip of Macedon.",
     start=805, head=r'^(ON THE |FOR THE |THE (FIRST|SECOND|THIRD) (PHILIPPIC|OLYNTHIAC)|THE OLYNTHIAC ORATIONS)', drop=r'^\s*FOOTNOTES\s*$', tf=lambda t: nice(re.sub(r'\s*\((OR|Or)\..*\)', '', t))),
dict(id='demosthenes-2', pg=9061, file='9061.txt', title='Speeches of Demosthenes, Vol. 2', author='Demosthenes', year='c. 340 BC', tr='A. W. Pickard-Cambridge', shelf='Oratory & Rhetoric',
     blurb='Includes On the Crown, often called the greatest speech of the ancient world.',
     start=50, stop=r'^ON THE NAVAL BOARDS\s*$', head=r'^(ON THE |THE THIRD PHILIPPIC)', drop=r'^\s*FOOTNOTES\s*$', tf=lambda t: nice(re.sub(r'\s*\((OR|Or)\..*\)', '', t))),
dict(id='tacitus-oratory', pg=15017, file='15017.txt', title='A Dialogue on Oratory', author='Tacitus', year='c. 102', tr='Arthur Murphy', shelf='Oratory & Rhetoric',
     blurb='Romans debate why great public speaking has gone into decline.', start=229, first='A Dialogue Concerning Oratory', stop=r'^END OF THE DIALOGUE', cap=25000),
# ---- History
dict(id='herodotus', pg=2707, file='2707.txt', title='The Histories, Books I–IV', author='Herodotus', year='c. 430 BC', tr='G. C. Macaulay', shelf='History',
     blurb='The "father of history" on Persia, Egypt and the road to the Persian Wars.', start=186, head=r'^BOOK '+R+r'\. ', drop=r'^NOTES TO BOOK', tf=lambda t: nice(t.split('.')[0])+' · '+nice(t.split('CALLED')[-1])),
dict(id='thucydides', pg=7142, file='7142.txt', title='History of the Peloponnesian War', author='Thucydides', year='c. 400 BC', tr='Richard Crawley', shelf='History',
     blurb='Athens and Sparta fight a long war, told by an Athenian general who lived it.', start=208, head=r'^CHAPTER '+R+r'\s*$', tf=lambda t: t.split()[1], merge=30000, unit='Chapters '),
dict(id='caesar', pg=10657, file='10657.txt', title='The Gallic and Civil Wars', author='Julius Caesar', year='c. 50 BC', tr='W. A. McDevitte', shelf='History',
     blurb="Caesar's own account of conquering Gaul and fighting Pompey.", start=693, head=r'^BOOK '+R+r'\s*$', tf=caesar(), stop=r'^INDEX\s*$'),
dict(id='plutarch', pg=14033, file='14033.txt', title="Plutarch's Lives, Vol. 1", author='Plutarch', year='c. 100', tr='Aubrey Stewart and George Long', shelf='History',
     blurb='Paired lives of famous Greeks and Romans, from Theseus to Pericles.', start=827, head=r'^(LIFE OF|COMPARISON OF)'),
dict(id='plutarch-2', pg=14114, file='14114.txt', title="Plutarch's Lives, Vol. 2", author='Plutarch', year='c. 100', tr='Aubrey Stewart and George Long', shelf='History',
     blurb='Paired lives of famous Greeks and Romans, from Pelopidas to Lucullus, including Cato the Elder, Pyrrhus, Marius and Sulla.', start=93, head=r'^(LIFE OF|COMPARISON OF)', drop=r'^FOOTNOTES:'),
dict(id='plutarch-3', pg=14140, file='14140.txt', fixes={'he died.[621] FOOTNOTES:': 'he died.[621]\nFOOTNOTES:'}, title="Plutarch's Lives, Vol. 3", author='Plutarch', year='c. 100', tr='Aubrey Stewart and George Long', shelf='History',
     blurb='Paired lives of famous Greeks and Romans: Crassus, Pompey, Alexander the Great, Julius Caesar and Cato the Younger.', start=94, head=r'^(LIFE OF|COMPARISON OF)', drop=r'^FOOTNOTES:'),
dict(id='plutarch-4', pg=44315, file='44315.txt', title="Plutarch's Lives, Vol. 4", author='Plutarch', year='c. 100', tr='Aubrey Stewart and George Long', shelf='History',
     blurb='Paired lives of famous Greeks and Romans: the Gracchi, Demosthenes and Cicero, Mark Antony, Brutus and more.', start=125, head=r'^(LIFE OF|COMPARISON OF)', drop=r'^FOOTNOTES:'),
dict(id='bourinot-canada', pg=22557, file='22557.txt', title='The Story of Canada', author='John George Bourinot', year='1897', shelf='History',
     blurb='Canada from the first European voyages through New France, the British conquest and Confederation to the 1920s.',
     start=731, marks=toc_marks('22557.txt', 203, 728), stop=r'^INDEX\.', strip=r'\{\d+\}', skip=r"^\s*$|^[A-Z][A-Z .,:;'’()0-9-]+\.?$"),
dict(id='suetonius', pg=6400, file='6400.txt', title='The Twelve Caesars', author='Suetonius', year='121', tr='Alexander Thomson, revised by T. Forester', shelf='History',
     blurb='Gossipy, vivid lives of the first Roman emperors, from Julius Caesar to Domitian.', start=159, head=CAES, stop=r'^THE END OF THE TWELVE CAESARS', tf=lambda t: nice(t.replace('CASAR','CAESAR').split('[')[0])),
dict(id='tacitus-annals', pg=7959, file='7959.txt', title='The Annals: The Reign of Tiberius', author='Tacitus', year='c. 116', tr='Thomas Gordon', shelf='History',
     blurb='The first six books of the Annals: the dark, suspicious reign of Tiberius, Germanicus, and the rise and fall of Sejanus.', start=1011, head=r'^BOOK [IVX]+\s*$'),
dict(id='tacitus-germany', pg=7524, file='7524.txt', title='Germany and Agricola', author='Tacitus', year='98', tr='Oxford translation', shelf='History',
     blurb="Rome's view of the German tribes, and the life of the general who conquered Britain.", start=194, first='Germany', marks={1088:'The Life of Agricola', 2266:None}),
dict(id='gibbon', pg=731, file='731.txt', title='Decline and Fall of the Roman Empire, Vol. 1', author='Edward Gibbon', year='1776', shelf='History',
     blurb='The great history of how Rome fell, starting with the age of the Antonines.', start=829, head=r'^Chapter '+R+r':', tf=lambda t: nice(re.sub(r'\.?--Part', ' · Part', re.sub(r'\s+', ' ', t)))),
dict(id='bede', pg=38326, file='38326.txt', title='Ecclesiastical History of England', author='Bede', year='731', tr='A. M. Sellar', shelf='History',
     blurb='The first history of the English people, from Roman Britain to the 700s.', start=1349, head=r'^BOOK '+R+r'\s*$', stop=r'^\s*(INDEX|FOOTNOTES)\s*$'),
dict(id='magna-carta', pg=10000, file='10000.txt', title='Magna Carta', author='King John and the Barons', year='1215', shelf='History',
     blurb="The 1215 charter that first put England's king under the law.", start=1027, first='The Great Charter', cap=30000),
dict(id='douglass', pg=23, file='23.txt', title='Narrative of the Life of Frederick Douglass', author='Frederick Douglass', year='1845', shelf='History',
     blurb='A man born into slavery tells how he learned to read and escaped to freedom.', start=538, head=r'^\s*CHAPTER '+R+r'\s*$'),
# ---- Great books batch 4
dict(id='faust-1', pg=14591, file='14591.txt', title='Faust, Part One', author='Johann Wolfgang von Goethe', year='1808', tr='Bayard Taylor', shelf='Epics & Plays',
     blurb='A restless scholar bets his soul with the devil Mephistopheles for one moment of true happiness, and wrecks the life of Margaret.',
     start=528, verse=True, speakers=True, marks={528: 'Dedication', 569: 'Prelude at the Theatre', 824: 'Prologue in Heaven', **chapter_marks('14591.txt', 1030, 9054, head=r'([IVXL]+)', label='Scene')},
     subs=[(r'\n([IVXL]+)\n((?:[^\n]*\n){1,14})', faust_scene), (r'\n\n([A-Z][A-Z’-]+(?: [A-Z’-]+)*)\n\n(?=\S)', '\n\n\n\\1\n'), (r'\n([A-Z][A-Z’-]+(?: [A-Z’-]+)*) (\(_[^\n]*\))\n\n(?=\S)', '\n\\1\n\\2\n')],
     skip=r'^\[(?i:illustration)|^FIRST PART OF THE TRAGEDY$'),
dict(id='emma', pg=158, file='158.txt', title='Emma', author='Jane Austen', year='1815', shelf='Novels',
     blurb='Handsome, clever and rich Emma Woodhouse plays matchmaker in her village, and gets almost everything wrong.', start=108,
     marks={**chapter_marks('158.txt', 103, 5172, head=r'CHAPTER ([IVXL]+)', prefix='Volume I, '), **chapter_marks('158.txt', 5173, 10697, head=r'CHAPTER ([IVXL]+)', prefix='Volume II, '), **chapter_marks('158.txt', 10698, 17000, head=r'CHAPTER ([IVXL]+)', prefix='Volume III, ')},
     skip=r'^VOLUME [IVX]+$'),
dict(id='communist-manifesto', pg=61, file='61.txt', title='The Communist Manifesto', author='Karl Marx and Friedrich Engels', year='1848', tr='Samuel Moore (1888 edition)', shelf='Politics',
     blurb='The short, fiery 1848 pamphlet that argued all history is class struggle; read it to understand the 20th century, for good and ill.',
     start=53, first='Preamble', marks={81: 'I. Bourgeois and Proletarians', 564: 'II. Proletarians and Communists', 970: 'III. Socialist and Communist Literature', 1374: 'IV. Position of the Communists'},
     skip=r'^(BOURGEOIS AND|PROLETARIANS AND|SOCIALIST AND|POSITION OF THE|OPPOSITION PARTIES)', merge=0),
dict(id='war-and-peace-1', pg=2600, file='2600.txt', title='War and Peace, Books 1–4', author='Leo Tolstoy', year='1869', tr='Louise and Aylmer Maude', shelf='Novels',
     blurb='1805–1807: Pierre, Andrew and Natasha in the salons of St. Petersburg and Moscow, and the battle of Austerlitz.', start=832, marks=wp_marks(832, 19432), stop=r'^BOOK FIVE: '),
dict(id='war-and-peace-2', pg=2600, file='2600.txt', title='War and Peace, Books 5–8', author='Leo Tolstoy', year='1869', tr='Louise and Aylmer Maude', shelf='Novels',
     blurb="1806–1811: Pierre joins the Freemasons, Andrew finds hope again, and Natasha falls into Anatole's trap.", start=19433, marks=wp_marks(19433, 33403), stop=r'^BOOK NINE: '),
dict(id='war-and-peace-3', pg=2600, file='2600.txt', title='War and Peace, Books 9–12', author='Leo Tolstoy', year='1869', tr='Louise and Aylmer Maude', shelf='Novels',
     blurb='1812: Napoleon invades Russia, the battle of Borodino, and Moscow burns.', start=33404, marks=wp_marks(33404, 53561), stop=r'^BOOK THIRTEEN: '),
dict(id='war-and-peace-4', pg=2600, file='2600.txt', title='War and Peace, Books 13–15 and Epilogues', author='Leo Tolstoy', year='1869', tr='Louise and Aylmer Maude', shelf='Novels',
     blurb="1812–1820: the French retreat, Pierre as a prisoner, and how the survivors rebuild their lives; then Tolstoy's own essay on history.", start=53562, marks=wp_marks(53562, 65691)),
dict(id='karamazov-1', pg=28054, file='28054.txt', title='The Brothers Karamazov, Parts I–II', author='Fyodor Dostoevsky', year='1880', tr='Constance Garnett', shelf='Novels',
     blurb='Three brothers and their monstrous father: faith, doubt and freedom, including "The Grand Inquisitor" and the life of Father Zossima.', start=175,
     marks=nexttitle_marks('28054.txt', 170, 15144), stop=r'^PART III$', skip=r'^Chapter [IVXLC]+\.$|^Book [IVXLC]+\. |^PART [IV]+$'),
dict(id='karamazov-2', pg=28054, file='28054.txt', title='The Brothers Karamazov, Parts III–IV', author='Fyodor Dostoevsky', year='1880', tr='Constance Garnett', shelf='Novels',
     blurb="Old Karamazov is murdered. Who did it? Mitya's arrest and trial, the schoolboys of Book X, and Ivan's nightmare.", start=15150,
     marks=nexttitle_marks('28054.txt', 15145, 37286), skip=r'^Chapter [IVXLC]+\.$|^Book [IVXLC]+\. |^PART [IV]+$|^EPILOGUE$'),
dict(id='huck-finn', pg=76, file='76.txt', title='Adventures of Huckleberry Finn', author='Mark Twain', year='1884', shelf='Novels',
     blurb='Huck runs away down the Mississippi on a raft with Jim, a man escaping slavery. Strong period language about race, as Twain wrote it.',
     start=418, head=r'^CHAPTER ([IVXL]+\.|THE LAST)\s*$', tf=lambda t: nice(t.rstrip('.')), stop=r'^THE END\. YOURS TRULY'),
# ---- Great books, second tier
dict(id='clouds', pg=2562, file='2562.txt', title='The Clouds', author='Aristophanes', year='423 BC', tr='W. J. Hickie', shelf='Epics & Plays',
     blurb="A comedy that mocks Socrates as a fraud who teaches sons to cheat their fathers' creditors; Plato says it helped turn Athens against him.", start=71, first='The Clouds'),
dict(id='tartuffe', pg=2027, file='2027.txt', title='Tartuffe', author='Molière', year='1664', tr='Curtis Hidden Page', shelf='Epics & Plays', verse=True, speakers=True,
     blurb='A religious fraud worms his way into a rich family, and only the sharp-tongued maid sees through him.', start=128,
     head=r'^\s*(ACT [IVX]+|SCENE [IVX]+)\s*$', tf=lambda t, st=['']: (st.__setitem__(0, t.split()[1]) or 'Act ' + st[0]) if t.startswith('ACT') else f"Act {st[0]}, Scene {t.split()[1]}"),
dict(id='candide', pg=19942, file='19942.txt', title='Candide', author='Voltaire', year='1759', tr='anonymous (Modern Library, 1918)', shelf='Novels',
     blurb='A cheerful young man is told this is "the best of all possible worlds", then meets war, earthquakes, pirates and the Inquisition.', start=313,
     marks=chapter_marks('19942.txt', 313, 4152, head=r'([IVXL]+)'), stop=r'^FOOTNOTES:'),
dict(id='praise-of-folly', pg=9371, file='9371.txt', title='The Praise of Folly', author='Desiderius Erasmus', year='1511', tr='John Wilson (1668)', shelf='Religion',
     blurb='Folly herself gives a speech in her own praise, and along the way mocks kings, monks, scholars and the foolishness of the church.', start=157, first='Folly Speaks', cap=25000, stop=r'^End of Project Gutenberg'),
dict(id='hume-enquiry', pg=9662, file='9662.txt', title='An Enquiry Concerning Human Understanding', author='David Hume', year='1748', shelf='Philosophy',
     blurb='Where do our ideas come from, and can we ever know that one thing causes another? The book that woke Kant from his "dogmatic slumber".', start=92,
     marks=chapter_marks('9662.txt', 92, 5294, head=r'SECTION ([IVXL]+)\.', label='Section'), stop=r'^INDEX\s*$', skip=r'^PART [IVX]+\.$'),
dict(id='mill-utilitarianism', pg=11224, file='11224.txt', title='Utilitarianism', author='John Stuart Mill', year='1861', shelf='Philosophy',
     blurb='The case that right actions are the ones that bring the greatest happiness, and why some pleasures are higher than others.', start=76,
     marks=chapter_marks('11224.txt', 76, 2567, head=r'CHAPTER ([IVX]+)\.'), drop=r'^FOOTNOTES:'),
dict(id='wollstonecraft', pg=3420, file='3420.txt', title='A Vindication of the Rights of Woman', author='Mary Wollstonecraft', year='1792', shelf='Politics',
     blurb="An early, fierce argument that women are reasoning beings who deserve the same education as men.", start=464,
     marks={464: 'Introduction', **chapter_marks('3420.txt', 672, 9149, head=r'CHAPTER (\d+)\.')}),
dict(id='souls-of-black-folk', pg=408, file='408.txt', fixes={'be not indeed\n\nTHE END': 'be not indeed\nTHE END.'}, title='The Souls of Black Folk', author='W. E. B. Du Bois', year='1903', shelf='History',
     blurb='Essays on Black life in America after slavery, "double consciousness", and the "problem of the color-line".', start=60,
     marks={60: 'The Forethought', 6732: 'The Afterthought', **nexttitle_marks('408.txt', 100, 6731, head=r'([IVX]+)\.')}, skip=r'^\[Illustration\]$|^[IVX]+\.$'),
dict(id='scarlet-letter', pg=33, file='33.txt', title='The Scarlet Letter', author='Nathaniel Hawthorne', year='1850', shelf='Novels',
     blurb='In Puritan Boston, Hester Prynne must wear a scarlet A, while the father of her child hides his sin.', start=69, head=toc_head('33.txt', 39, 64)),
dict(id='heart-of-darkness', pg=219, file='219.txt', title='Heart of Darkness', author='Joseph Conrad', year='1899', shelf='Novels',
     blurb="Marlow travels up the Congo River to find Kurtz, an ivory trader gone mad; a dark look at colonial greed, with that era's racist language.", start=46, marks={46: 'Part I', 1293: 'Part II', 2322: 'Part III'}),
dict(id='crime-and-punishment-1', pg=2554, file='2554.txt', title='Crime and Punishment, Parts I–III', author='Fyodor Dostoevsky', year='1866', tr='Constance Garnett', shelf='Novels',
     blurb='A poor student, Raskolnikov, talks himself into murder for a "higher" cause, then is torn apart by guilt.', start=203, marks=partch_marks('2554.txt', 203, 11595), stop=r'^PART IV$', skip=r'^PART [IVX]+$'),
dict(id='crime-and-punishment-2', pg=2554, file='2554.txt', title='Crime and Punishment, Parts IV–VI', author='Fyodor Dostoevsky', year='1866', tr='Constance Garnett', shelf='Novels',
     blurb='The detective Porfiry closes in, Sonia reads him the raising of Lazarus, and Raskolnikov finally confesses.', start=11596, marks=partch_marks('2554.txt', 11596, 22400), skip=r'^PART [IVX]+$'),
dict(id='beyond-good-and-evil', pg=4363, file='4363.txt', title='Beyond Good and Evil', author='Friedrich Nietzsche', year='1886', tr='Helen Zimmern', shelf='Philosophy',
     blurb="Nietzsche attacks the hidden assumptions of philosophers and of Christian morality, in short numbered aphorisms.", start=79, first='Preface', head=r'^CHAPTER [IVX]+\.', tf=lambda t: re.sub(r'^CHAPTER ([IVX]+)\. (.*)', lambda m: f'Chapter {m[1]} · {nice(m[2])}', t)),
dict(id='genealogy-of-morals', pg=52319, file='52319.txt', title='The Genealogy of Morals', author='Friedrich Nietzsche', year='1887', tr='Horace B. Samuel', shelf='Philosophy',
     blurb='Three essays on where our ideas of good and evil, guilt and self-denial came from.', start=91, first='Preface',
     marks={393: 'First Essay: "Good and Evil," "Good and Bad"', 1446: 'Second Essay: "Guilt," "Bad Conscience," and the Like', 2859: 'Third Essay: What Is the Meaning of Ascetic Ideals?'}, stop=r'^PEOPLES AND COUNTRIES\. Translated'),
dict(id='sonnets', pg=1041, file='1041.txt', title="Shakespeare's Sonnets", author='William Shakespeare', year='1609', shelf='Epics & Plays', verse=True, poems=True,
     blurb='154 sonnets on love, beauty, time and death, to a fair youth and a mysterious dark lady.', start=35, head=r'^\s*[IVXLC]+\s*$', tf=lambda t: str(sum({'I':1,'V':5,'X':10,'L':50,'C':100}[c] * (-1 if i + 1 < len(t.strip()) and {'I':1,'V':5,'X':10,'L':50,'C':100}[c] < {'I':1,'V':5,'X':10,'L':50,'C':100}[t.strip()[i + 1]] else 1) for i, c in enumerate(t.strip()))), merge=5000, unit='Sonnets ', keep_sub=True, min=50),
# ---- Great books, the rest of the list
dict(id='moby-dick-1', pg=2701, file='2701.txt', title='Moby-Dick, Chapters 1–59', author='Herman Melville', year='1851', shelf='Novels',
     blurb='"Call me Ishmael." A young sailor signs on with Captain Ahab, who wants revenge on the white whale that took his leg.', start=861,
     head=r'^CHAPTER \d+\. ', tf=lambda t: re.sub(r'^CHAPTER (\d+)\. ', r'Chapter \1 · ', t).rstrip('.'), stop=r'^CHAPTER 60\. '),
dict(id='moby-dick-2', pg=2701, file='2701.txt', title='Moby-Dick, Chapters 60–135', author='Herman Melville', year='1851', shelf='Novels',
     blurb='The hunt: whales chased and cut up, strange meetings with other ships, and the three-day chase of Moby Dick.', start=11139,
     head=r'^(CHAPTER \d+\. |Epilogue$)', tf=lambda t: re.sub(r'^CHAPTER (\d+)\. ', r'Chapter \1 · ', t).rstrip('.')),
dict(id='middlemarch-1', pg=145, file='145.txt', title='Middlemarch, Books I–IV', author='George Eliot', year='1871', shelf='Novels',
     blurb="Life in a small English town: idealistic Dorothea marries the dry scholar Casaubon, and young Doctor Lydgate arrives with big plans.", start=152,
     head=r'^\s*(PRELUDE|CHAPTER [IVXLC]+)\.\s*$', stop=r'^\s*BOOK V\.\s*$', skip=r'^BOOK [IVX]+\.$|^[A-Z][A-Z .’\'-]+\.$'),
dict(id='middlemarch-2', pg=145, file='145.txt', title='Middlemarch, Books V–VIII', author='George Eliot', year='1871', shelf='Novels',
     blurb="Secrets come out: Casaubon's will, the banker Bulstrode's past, and Dorothea's choice. One of the greatest English novels.", start=17161,
     head=r'^\s*(FINALE|CHAPTER [IVXLC]+)\.\s*$', stop=r'^THE END\s*$', skip=r'^BOOK [IVX]+\.$|^[A-Z][A-Z .’\'-]+\.$'),
dict(id='livy-1', pg=19725, file='19725.txt', title='The History of Rome, Books I–IV', author='Livy', year='c. 25 BC', tr='D. Spillan', shelf='History',
     blurb="Rome's founding legends: Romulus and Remus, the kings, Lucretia, Brutus and the birth of the Republic, and its early wars.", start=112,
     head=r'^BOOK [IVX]+\.?\s*$', stop=r'^BOOK V\.\s*$', skip=r'^CHAPTER I\.$'),
dict(id='livy-2', pg=19725, file='19725.txt', title='The History of Rome, Books V–VIII', author='Livy', year='c. 25 BC', tr='D. Spillan', shelf='History',
     blurb='Camillus, the siege of Veii, the Gauls sack Rome, and the wars with the Samnites.', start=11859, head=r'^BOOK [IVX]+\.?\s*$', skip=r'BUNGAY\.$'),
# spinoza.txt = PG 919, 920, 948, 971, 975 joined (text between the START/END lines, minus the "End of Project Gutenberg's" lines)
dict(id='spinoza-ethics', pg=919, file='spinoza.txt', title='Ethics', author='Benedict de Spinoza', year='1677', tr='R. H. M. Elwes', shelf='Philosophy',
     blurb='God, mind and emotions worked out like geometry, with definitions, proofs and notes, ending in the freedom that comes from understanding.', start=1,
     head=r'^(?i:part) [IVX]+:', tf=lambda t: re.sub(r'^\w+ ([IVX]+):\s+(.*)', lambda m: f'Part {m[1]} · {nice(m[2].upper())}', t),
     skip=r'^End of (Part|Project Gutenberg)|^Produced by|^Benedict de Spinoza, THE ETHICS|^\(Ethica Ordine|^Translated by R'),
dict(id='teresa-life', pg=8120, file='8120.txt', title='The Life of St. Teresa of Jesus', author='Teresa of Ávila', year='1565', tr='David Lewis', shelf='Religion',
     blurb="The great Spanish mystic tells her own story: a worldly girlhood, years of struggle in prayer, visions, and founding a reformed convent.", start=2264,
     marks=nexttitle_marks('8120.txt', 2264, 20072, head=r'Chapter ([IVXL]+)\.', join=True), skip=r'^Chapter [IVXL]+\.$', stop=r'^Index\.$', drop_title_para=True),
dict(id='faraday-candle', pg=14474, file='14474.txt', title='The Chemical History of a Candle', author='Michael Faraday', year='1861', shelf='Science',
     blurb='Six Christmas lectures for young people: everything about how a candle burns, from the flame to the air we breathe.', start=145, note=SCI,
     marks={**chapter_marks('14474.txt', 145, 2935, head=r'LECTURE ([IVX]+)\.', label='Lecture'), 2936: 'Lecture on Platinum'}, stop=r'^Poster’s note', drop=r'^NOTES\.$'),
dict(id='huygens-light', pg=14725, file='14725.txt', title='Treatise on Light', author='Christiaan Huygens', year='1690', tr='Silvanus P. Thompson', shelf='Science',
     blurb='Light as a wave: Huygens explains reflection, refraction and the strange double image in Iceland crystal.', start=378, note=SCI,
     marks=chapter_marks('14725.txt', 378, 4100, head=r'CHAPTER ([IVX]+)\.?'), drop=r'^FOOTNOTES:', stop=r'^INDEX\s*$'),
dict(id='sidereal-messenger', pg=46036, file='46036.txt', title='The Sidereal Messenger', author='Galileo Galilei', year='1610', tr='Edward Stafford Carlos', shelf='Science',
     blurb="Galileo turns his new telescope on the sky and finds mountains on the Moon, countless stars, and four moons circling Jupiter.", start=406, note=SCI,
     first='The Sidereal Messenger', marks={2120: "Kepler's Preface to the Dioptrics"}, skip=r'^FIG\.|^\s*\||Edinburgh University Press'),
dict(id='opticks', pg=33504, file='33504.txt', title='Opticks', author='Isaac Newton', year='1704', shelf='Science',
     blurb='Newton splits white light with prisms into colours, explains the rainbow, and ends with famous open "Queries" about nature.', start=147, note=SCI,
     marks={147: 'Book I, Part I', 2580: 'Book I, Part II', 4270: 'Book II, Part I', 5031: 'Book II, Part II', 5507: 'Book II, Part III', 6569: 'Book II, Part IV', 7203: 'Book III'}, drop=r'^FOOTNOTES:'),
dict(id='descent-of-man-1', pg=2300, file='2300.txt', title='The Descent of Man, Part I', author='Charles Darwin', year='1871', shelf='Science',
     blurb='Darwin argues that humans evolved from earlier animals, comparing bodies, minds and morals with other creatures.', start=488,
     note=SCI + " Darwin also shares the Victorian prejudices of his time about race and about women, which science has since rejected.",
     marks=chapter_marks('2300.txt', 488, 9188, head=r'CHAPTER ([IVXL]+)\.'), stop=r'^PART II\.$', skip=r'^PART I\.$'),
dict(id='descent-of-man-2', pg=2300, file='2300.txt', title='The Descent of Man, Parts II–III', author='Charles Darwin', year='1871', shelf='Science',
     blurb='Sexual selection: why peacocks have tails, why birds sing, and how Darwin thought choice of mates shaped animals and people.', start=9189,
     note=SCI + " Darwin also shares the Victorian prejudices of his time about race and about women, which science has since rejected.",
     marks=chapter_marks('2300.txt', 9189, 25862, head=r'CHAPTER ([IVXL]+)\.'), stop=r'^INDEX\.', skip=r'^PART I+\.$'),
dict(id='hesiod', pg=348, file='348.txt', title='Hesiod and the Homeric Hymns', author='Hesiod and others', year='c. 700 BC', tr='Hugh G. Evelyn-White', shelf='Epics & Plays',
     blurb="Works and Days (a farmer's year and advice to a lazy brother), the Theogony (how the gods were born), the Shield of Heracles, and the Homeric hymns to the gods.",
     start=1520, marks={1520: 'Works and Days', 2324: None, 2453: 'Theogony', 4314: 'The Shield of Heracles', 4754: None, 5149: 'Homeric Hymn I · To Dionysus'},
     head=r'^[IVX]+\. TO [A-Z]', tf=lambda t: 'Homeric Hymn ' + nice(re.sub(r'\s*\d+$', '', t)).replace('. ', ' · ', 1), stop=r'^FRAGMENTS OF THE EPIC CYCLE',
     strip=r'\(ll?\. [\d, -]+\)\s*|(?<=[a-z,.;:!?’”])\s?\d{3,4}\b', skip=r'^\*[\s*]+$|^I\. TO DIONYSUS', merge=6000),
dict(id='locke-essay-1', pg=10615, file='10615.txt', title='An Essay Concerning Human Understanding, Books I–II', author='John Locke', year='1690', shelf='Philosophy',
     blurb='The mind starts as "white paper": Locke argues all our ideas come from experience, and maps simple and complex ideas, identity and the self.', start=655,
     marks={**chapter_marks('10615.txt', 655, 3008, prefix='Book I, '), **chapter_marks('10615.txt', 3009, 15000, prefix='Book II, ')}, skip=r'^BOOK I+$|^END OF VOLUME I$'),
dict(id='locke-essay-2', pg=10616, file='10616.txt', title='An Essay Concerning Human Understanding, Books III–IV', author='John Locke', year='1690', shelf='Philosophy',
     blurb='How words can mislead us, and what we can truly know, from certain knowledge to faith, reason and probability.', start=84,
     marks={**chapter_marks('10616.txt', 84, 5126, prefix='Book III, '), **chapter_marks('10616.txt', 5127, 13000, prefix='Book IV, ')}, skip=r'^BOOK I[IV]+$'),
dict(id='lyell-geology-1', pg=33224, file='33224.txt', title='Principles of Geology, Book I', author='Charles Lyell', year='1830', shelf='Science',
     blurb="The book that taught Darwin to think in deep time: the history of geology, and Lyell's case that slow, everyday forces shaped the Earth.", start=444, note=SCI,
     marks=chapter_marks('33224.txt', 444, 9501, prefix='Book I, '), stop=r'^BOOK II\.$', skip=r'^BOOK I\.$'),
dict(id='lyell-geology-2', pg=33224, file='33224.txt', title='Principles of Geology, Book II', author='Charles Lyell', year='1830', shelf='Science',
     blurb='Rivers, seas, volcanoes and earthquakes at work today, and how they change the land.', start=9502, note=SCI,
     marks=chapter_marks('33224.txt', 9502, 26128, prefix='Book II, '), stop=r'^BOOK III\.$', skip=r'^BOOK II\.$'),
dict(id='lyell-geology-3', pg=33224, file='33224.txt', title='Principles of Geology, Book III', author='Charles Lyell', year='1830', shelf='Science',
     blurb='How plants and animals spread, change and die out, and how their remains are buried in rock.', start=26129, note=SCI,
     marks=chapter_marks('33224.txt', 26129, 47000, prefix='Book III, '), skip=r'^BOOK III\.$'),
dict(id='calvin-institutes-1', pg=45001, file='45001.txt', title='Institutes of the Christian Religion, Book I', author='John Calvin', year='1559', tr='John Allen', shelf='Religion',
     blurb='The great handbook of Reformed theology begins: knowing God and knowing ourselves, Scripture, the Trinity, creation and providence.', start=1435, first='Argument of Book I',
     marks=joined_marks('45001.txt', 1435, 8292, r'Chapter [IVXL]+\. ', prefix='Book I, '), stop=r'^BOOK II\. ', strip=r'\(\d+\)', drop_title_para=True, skip=r'^BOOK I\. '),
dict(id='calvin-institutes-2', pg=45001, file='45001.txt', title='Institutes of the Christian Religion, Book II', author='John Calvin', year='1559', tr='John Allen', shelf='Religion',
     blurb='Sin and the fall, the bondage of the will, the Law and the Ten Commandments, and Christ as prophet, king and priest.', start=8293, first='Argument of Book II',
     marks=joined_marks('45001.txt', 8293, 18661, r'Chapter [IVXL]+\. ', prefix='Book II, '), stop=r'^BOOK III\. ', strip=r'\(\d+\)', drop_title_para=True, skip=r'^BOOK II\. |^ON THE KNOWLEDGE OF GOD|^WHICH WAS|^PATRIARCHS'),
dict(id='lavoisier-chemistry', pg=30775, file='30775.txt', title='Elements of Chemistry, Part I', author='Antoine Lavoisier', year='1789', tr='Robert Kerr', shelf='Science',
     blurb='The book that founded modern chemistry: oxygen, the new names for chemical substances, and the rule that nothing is lost in a reaction.', start=250, note=SCI,
     first="The Author's Preface", marks={702: None, **nexttitle_marks('30775.txt', 1196, 5014, head=r'CHAP\. ([IVX]+)\.', join=True), 5015: None}, skip=r'^CHAP\. [IVX]+\.$', drop_title_para=True),
# ---- Politics & founding texts
dict(id='wealth-of-nations-1', pg=3300, file='3300.txt', title='The Wealth of Nations, Books I–III', author='Adam Smith', year='1776', shelf='Politics',
     blurb='The founding book of economics: the division of labour, the "invisible hand", prices, wages, rent and capital.', start=222,
     marks={**chapter_marks('3300.txt', 222, 9659, prefix='Book I, '), **chapter_marks('3300.txt', 9746, 13442, prefix='Book II, '), **chapter_marks('3300.txt', 13449, 14929, prefix='Book III, ')}, stop=r'^BOOK IV\.$', skip=r"^[A-Z0-9][A-Z0-9 ,.;:’'“”!?()—-]+$", merge=9000),
dict(id='wealth-of-nations-2', pg=3300, file='3300.txt', title='The Wealth of Nations, Books IV–V', author='Adam Smith', year='1776', shelf='Politics',
     blurb="Smith takes apart the mercantile system of trade rules, then asks what a government should pay for and how to tax fairly.", start=14952,
     marks={**chapter_marks('3300.txt', 14952, 24793, prefix='Book IV, '), **chapter_marks('3300.txt', 24799, 34580, prefix='Book V, '), 24680: 'Appendix to Book IV'}, skip=r"^[A-Z0-9][A-Z0-9 ,.;:’'“”!?()—-]+$", merge=9000),
dict(id='utopia', pg=2130, file='2130.txt', title='Utopia', author='Thomas More', year='1516', tr='Gilbert Burnet', shelf='Politics',
     blurb='A traveller describes an island with no money, no private property, and strange laws.', start=169, first="Hythloday's Discourse", head=r'^OF (THE|THEIR) [A-Z ,]+$'),
dict(id='locke', pg=7370, file='7370.txt', title='Second Treatise of Government', author='John Locke', year='1689', shelf='Politics',
     blurb='Natural rights, consent of the governed, and when people may resist a ruler.', start=161, head=r'^CHAPTER\. '+R+r'\.', tf=lambda t: nice(t.replace('CHAPTER.', 'CHAPTER')), merge=15000),
dict(id='social-contract', pg=46333, file='46333.txt', title='The Social Contract', author='Jean-Jacques Rousseau', year='1762', tr='G. D. H. Cole', shelf='Politics',
     blurb='"Man is born free, and everywhere he is in chains": the case for popular sovereignty.', start=1694, head=r'^BOOK '+R+r'\s*$', stop=r'^A DISCOURSE ON THE ARTS AND SCIENCES\s*$|^\s*DISCOURSE ON THE ARTS'),
dict(id='machiavelli-discourses', pg=10827, file='10827.txt', title='Discourses on Livy', author='Niccolò Machiavelli', year='1531', tr='Ninian Hill Thomson', shelf='Politics',
     blurb="Machiavelli's longer, republican book: what Rome's history teaches about keeping a state free.", start=569, head=r'^(BOOK [IVX]+\.\s*$|CHAPTER [IVXL]+\.(--|\s*$))', tf=bookch('Book {b}, Ch. {c}'), merge=25000),
dict(id='machiavelli-florence', pg=2464, file='2464.txt', title='History of Florence', author='Niccolò Machiavelli', year='1532', shelf='History',
     blurb='Florence from its founding to the death of Lorenzo de\' Medici, told by its most famous civil servant.', start=217, head=r'^(BOOK [IVX]+\s*$|CHAPTER [IVXL]+\s*$)', tf=bookch('Book {b}, Ch. {c}'), merge=25000),
dict(id='common-sense', pg=147, file='147.txt', title='Common Sense', author='Thomas Paine', year='1776', shelf='Politics',
     blurb='The pamphlet that persuaded Americans to break from Britain.', start=63, head=r'^(INTRODUCTION|OF THE ORIGIN|OF MONARCHY|THOUGHTS ON THE PRESENT|OF THE PRESENT|APPENDIX)'),
dict(id='rights-of-man', pg=3742, file='3742.txt', title='Rights of Man', author='Thomas Paine', year='1791', shelf='Politics',
     blurb="Paine defends the French Revolution and argues for rights and representative government.", start=471, head=r'^(RIGHTS OF MAN\. PART|CHAPTER '+R+r'\.)', tf=lambda t: nice(t.split(' BEING')[0].split(', COMBINING')[0])),
dict(id='burke', pg=15679, file='15679.txt', title='Reflections on the Revolution in France', author='Edmund Burke', year='1790', shelf='Politics',
     blurb='The founding text of conservatism: a warning against tearing down old institutions.', start=6534, first='Reflections', cap=40000),
dict(id='federalist', pg=1404, file='1404.txt', title='The Federalist Papers', author='Hamilton, Madison and Jay', year='1788', shelf='Politics',
     blurb='85 essays arguing for the new United States Constitution.', start=39, head=r'^FEDERALIST No\. \d+', tf=lambda t: 'No. '+t.split('No.')[1].strip(), merge=25000, unit='Federalist '),
dict(id='tocqueville', pg=815, file='815.txt', title='Democracy in America, Vol. 1', author='Alexis de Tocqueville', year='1835', tr='Henry Reeve', shelf='Politics',
     blurb='A young Frenchman visits the United States and studies how democracy really works.', start=902, head=r'^Chapter '+R+r':', tf=lambda t: nice(re.sub(r'\.?--Part', ' · Part', re.sub(r'\s+', ' ', t)))),
dict(id='on-liberty', pg=34901, file='34901.txt', title='On Liberty', author='John Stuart Mill', year='1859', shelf='Politics',
     blurb='Why free speech and personal freedom matter, and where they stop.', start=490, head=r'^CHAPTER '+R+r'\.'),
# ---- Novels
dict(id='gulliver', pg=829, file='829.txt', title="Gulliver's Travels", author='Jonathan Swift', year='1726', shelf='Novels',
     blurb='A ship\'s surgeon is shipwrecked among the tiny Lilliputians, the giant Brobdingnagians, the flying island of Laputa and the wise horses: a sharp satire of humankind.', start=253,
     marks={**chapter_marks('829.txt', 253, 2385, prefix='Lilliput: '), **chapter_marks('829.txt', 2386, 4689, prefix='Brobdingnag: '), **chapter_marks('829.txt', 4690, 6920, prefix='Laputa: '), **chapter_marks('829.txt', 6921, 9573, prefix='Houyhnhnms: ')}, skip=r'^PART [IVX]+\. A VOYAGE|^AND JAPAN\.$', stop=r'^FOOTNOTES:'),
dict(id='quixote-1', pg=996, file='996.txt', title='Don Quixote, Part One', author='Miguel de Cervantes', year='1605', tr='John Ormsby', shelf='Novels',
     blurb='A Spanish gentleman reads so many tales of knights that he becomes one, and rides out with his squire Sancho Panza.',
     start=2666, marks=chapter_marks('996.txt', 2666, 21694), stop=r'^Volume II$', skip=r"^[A-Z0-9][A-Z0-9 ,.;:’'“”!?()—-]+$"+r'|\.jpg \(|^Full Size$', merge=9000),
dict(id='quixote-2', pg=996, file='996.txt', title='Don Quixote, Part Two', author='Miguel de Cervantes', year='1615', tr='John Ormsby', shelf='Novels',
     blurb="Don Quixote and Sancho ride out again, now famous from Part One, meeting dukes, enchanters and the Knight of the White Moon.",
     start=21894, marks=chapter_marks('996.txt', 21894, 42939), skip=r"^[A-Z0-9][A-Z0-9 ,.;:’'“”!?()—-]+$"+r'|\.jpg \(|^Full Size$', merge=9000),
dict(id='monte-cristo', pg=1184, file='1184.txt', title='The Count of Monte Cristo', author='Alexandre Dumas', year='1844', shelf='Novels',
     blurb='Betrayed and locked away for years, Edmond Dantès escapes, finds a fortune and plans a patient revenge.', start=39, head=r'^Chapter \d+\. ', tf=lambda t: t.split('.')[0].split()[1], merge=30000, unit='Chapters '),
dict(id='tale-of-two-cities', pg=98, file='98.txt', title='A Tale of Two Cities', author='Charles Dickens', year='1859', shelf='Novels',
     blurb='London and Paris before and during the French Revolution.', start=107, head=r'^('+R+r'\. [A-Z]|Book the )', merge=20000),
# ---- Religion
dict(id='bible-ot', pg=10, file='10.txt', title='The Bible: Old Testament', author='King James Version', year='1611', shelf='Religion',
     blurb='Genesis to Malachi: creation, the patriarchs, the law, the prophets, the Psalms and Daniel.', start=39, stop=r'^The New Testament of the King James', marks=KJV_MARKS, keep_mark_line=True, groupmerge=40000),
dict(id='bible-nt', pg=10, file='10.txt', title='The Bible: New Testament', author='King James Version', year='1611', shelf='Religion',
     blurb="The Gospels, Acts, Paul's letters (Romans, Ephesians, Colossians on 'principalities and powers') and Revelation.", start=76644, marks=KJV_MARKS, keep_mark_line=True, groupmerge=30000),
dict(id='city-of-god-1', pg=45304, file='45304.txt', title='The City of God, Vol. 1', author='Augustine of Hippo', year='426', tr='Marcus Dods', shelf='Religion',
     blurb='Books I–XIII: after Rome is sacked, Augustine answers those who blame Christianity, and contrasts the city of man with the city of God.', start=605, head=r'^\s*BOOK [A-Z-]+(ST|ND|RD|TH)\.', drop=r'^FOOTNOTES:', tf=lambda t: nice(t.split('[')[0])),
dict(id='city-of-god-2', pg=45305, file='45305.txt', title='The City of God, Vol. 2', author='Augustine of Hippo', year='426', tr='Marcus Dods', shelf='Religion',
     blurb='Books XIV–XXII: the two cities through history, the last judgement, and the end of time.', start=236, head=r'^\s*BOOK [A-Z-]+(ST|ND|RD|TH)\.', drop=r'^FOOTNOTES:', tf=lambda t: nice(t.split('[')[0])),
dict(id='imitation', pg=1653, file='1653.txt', title='The Imitation of Christ', author='Thomas à Kempis', year='c. 1420', tr='William Benham', shelf='Religion',
     blurb='Short chapters of quiet advice on humility, prayer and the inner life; one of the most read Christian books.', start=319, head=r'^(THE [A-Z]+ BOOK|CHAPTER [IVXL]+)\s*$', tf=imit(), merge=15000, skip=r'^\(\d+\) '),
dict(id='pilgrims-progress', pg=131, file='131.txt', title="The Pilgrim's Progress", author='John Bunyan', year='1678', shelf='Religion',
     blurb='Christian leaves the City of Destruction for the Celestial City, an allegory told as a dream.', start=346, first="The Pilgrim's Progress", cap=30000),
dict(id='saints-beasts', pg=28990, file='28990.txt', title='The Book of Saints and Friendly Beasts', author='Abbie Farwell Brown', year='1900', shelf='Religion', poems=True,
     blurb='Gentle legends of saints and their animal friends: Saint Bridget and the wolf, Saint Gerasimus and his lion, Saint Francis and the birds.',
     start=190, head=r"^(SAINT|THE|A CALENDAR)[A-Z ,'’&-]*$", stop=r'^\s*Transcriber', skip=r'^\s*$|Riverside Press',
     subs=[(r"(?m)^(\s*)((?:[A-Z][A-Z']+ )*[A-Z][A-Z']+)(?= [a-z])", lambda m: m.group(1) + ' '.join(w.capitalize() for w in m.group(2).split(' ')))]),   # small capitals at the start of each story
dict(id='gita', colon_speakers=True, pg=2388, file='2388.txt', title='The Bhagavad Gita', author='Anonymous', year='c. 200 BC', tr='Edwin Arnold', shelf='Religion', verse=True,
     blurb='On a battlefield, the prince Arjuna asks the god Krishna about duty, action and the self.', start=168, head=r'^\s*CHAPTER [IVXL]+\s*$', merge=9000),
dict(id='dhammapada', pg=2017, file='2017.txt', title='The Dhammapada', author='Attributed to the Buddha', year='c. 250 BC', tr='F. Max Müller', shelf='Religion',
     blurb='Short sayings of the Buddha on the mind, desire and the path to peace.', start=93, head=r'^Chapter [IVXL]+\.', merge=9000),
dict(id='tao-te-ching', pg=216, file='216.txt', title='Tao Te Ching', author='Laozi', year='c. 400 BC', tr='James Legge', shelf='Religion',
     blurb='Eighty-one short chapters on the Way, softness and doing by not-doing.', start=45, head=r'^PART', tf=lambda t: 'Chapters 1–37' if '1' in t else 'Chapters 38–81', cap=20000),
dict(id='koran', pg=2800, file='2800.txt', title="The Qur'an", author='Muhammad (revealed text)', year='c. 632', tr='J. M. Rodwell', shelf='Religion',
     blurb="Islam's holy book. This translation arranges the suras in the order scholars of the 1800s thought they were revealed.", start=1278, head=r'^SURA', drop=r'^_{5,}', fnum=True,
     tf=sura),
# ---- Added 2026-12-13 for Muse's quiz bank (batch 1)
dict(id='gorgias', pg=1672, file='1672.txt', title='Gorgias', author='Plato', year='c. 380 BC', tr='Benjamin Jowett', shelf='Oratory & Rhetoric',
     blurb='Socrates asks what rhetoric really is, and whether it is better to suffer wrong than to do it.', start=2130, first='Gorgias', cap=25000),
dict(id='new-atlantis', pg=2434, file='2434.txt', title='New Atlantis', author='Francis Bacon', year='1627', shelf='Philosophy',
     blurb="Sailors land on a hidden island run by a college of scientists, Salomon's House.", start=86, first='New Atlantis', cap=25000),
dict(id='analects', pg=3330, file='3330.txt', title='The Analects', author='Confucius', year='c. 475 BC', tr='James Legge', shelf='Philosophy',
     blurb='Short sayings of the Master on goodness, ritual, learning and government.', start=398, head=r'^BOOK [IVXL]+\.', tf=lambda t: t.split('.')[0].split()[1], merge=12000, unit='Books '),
dict(id='on-war', pg=1946, file='1946.txt', title='On War, Books I–IV', author='Carl von Clausewitz', year='1832', tr='J. J. Graham', shelf='Politics',
     blurb='A Prussian general asks what war is: friction, genius, and war as policy by other means.', start=938, head=r'^(BOOK [IVX]+[ .]|CHAPTER [IVXL]+\. )', tf=booktitled(), merge=15000),
dict(id='origin-of-species', pg=1228, file='1228.txt', title='On the Origin of Species', author='Charles Darwin', year='1859', shelf='Philosophy',
     blurb="Darwin's 'one long argument' for evolution by natural selection.", start=306, head=r'^(INTRODUCTION\.|\d+\. [A-Z])', tf=lambda t: nice(re.sub(r'^\d+\.\s*', '', t)), stop=r'^INDEX\.'),
dict(id='martyrdom-of-man', pg=None, file='mom.txt', title='The Martyrdom of Man', author='Winwood Reade', year='1872', shelf='History',
     blurb='A sweeping history of civilisation told in four chapters: War, Religion, Liberty and Intellect.', start=1, head=r'^CHAPTER [IVX]+\.$',
     tf=lambda t: {'I':'War','II':'Religion','III':'Liberty','IV':'Intellect'}[t.split()[1].rstrip('.')], cap=40000),
dict(id='herodotus-2', pg=2456, file='2456.txt', title='The Histories, Books V–IX', author='Herodotus', year='c. 430 BC', tr='G. C. Macaulay', shelf='History',
     blurb='The Ionian Revolt, Marathon, Thermopylae, Salamis and Plataea.', start=68, head=r'^BOOK '+R+r'\. ', drop=r'^NOTES TO BOOK', tf=lambda t: nice(t.split('.')[0])+' · '+nice(t.split('CALLED')[-1])),
dict(id='enoch', pg=77935, file='77935.txt', title='The Book of Enoch', author='Anonymous (ancient Jewish text)', year='c. 200 BC', tr='R. H. Charles', shelf='Religion',
     blurb='The Watchers, fallen angels who teach forbidden arts, and Enoch\'s journeys through heaven, with the names of the archangels.',
     start=952, head=r'^[IVXLC]+\. ', tf=lambda t: t.split('.')[0], merge=15000, unit='Chapters ', stop=r'^PRINTED IN GREAT BRITAIN', strip=r'[〚〛⌜⌝=]', keep_head=True),
]

ORIGINAL_SHELVES = {'republic': 'Philosophy', 'meditations': 'Philosophy', 'art-of-war': 'Politics', 'prince': 'Politics',
    'frankenstein': 'Novels', 'pride-and-prejudice': 'Novels', 'walden': 'Philosophy', 'hamlet': 'Epics & Plays',
    'alice': 'Novels', 'paradise-lost': 'Epics & Plays'}
# Extra groupings shown as tabs in the Library next to the subject shelves.
# Red Rising's Roots: books Pierce Brown names as inspirations (Goodreads interview): Antigone, Plato's Republic, Homer, Dumas.
RR = "Red Rising's Roots"
TAGS = {'sophocles': [RR], 'republic': [RR], 'iliad': [RR], 'odyssey': [RR], 'monte-cristo': [RR], 'metamorphoses': [RR]}

GENERIC = re.compile(r'(?i)^(book|chapter|part|canto|letter|section|act|scene|song|essay|lecture|volume|vol|preface|introduction|contents|index|notes?|appendix|prologue|epilogue|psalm|sura|tablet)\b[\s\w.,:;()\-]{0,12}$')
def contents(bid):
    """Named works inside a book (e.g. Antigone inside The Oedipus Plays), with the part each starts at, so Library search can find them."""
    try: chs = json.load(open(OUT + bid + '.json'))['chapters']
    except Exception: return None
    out, seen = [], set()
    for i, c in enumerate(chs):
        t = re.sub(r'\s*·\s*part \d+$', '', c['title']).strip()
        if t in seen or GENERIC.match(t) or re.fullmatch(r'[\dIVXLC .]+', t): continue
        seen.add(t); out.append([t, i])
    return out[:60] if len(out) >= 2 else None

if __name__ == '__main__':
    only = sys.argv[3:]; metas = {}
    if only == ['--contents']: only = []; BOOKS_RUN = False
    else: BOOKS_RUN = True
    for b in (BOOKS if BOOKS_RUN else []):
        if only and b['id'] not in only: continue
        m, s = build(b); metas[m['id']] = m
        ts = [c['title'] for c in json.loads(s)['chapters']]
        print(f"{b['id']:22} {m['chapters']:3} ch {len(s)//1024:5} KB | {ts[:4]} ... {ts[-2:]}")

    # Update catalog.json: keep the books already there and add or refresh the ones just built.
    if metas or not BOOKS_RUN:
        cat = json.load(open(OUT + 'catalog.json'))
        old = {c['id']: c for c in cat}
        for c in cat: c.setdefault('shelf', ORIGINAL_SHELVES.get(c['id'], 'Other'))
        old.update(metas)
        order = ['Epics & Plays', 'Philosophy', 'Religion', 'Oratory & Rhetoric', 'History', 'Politics', 'Science', 'Novels', 'Other']
        allb = sorted(old.values(), key=lambda c: order.index(c['shelf']))
        for c in allb:
            if c['id'] in TAGS: c['tags'] = TAGS[c['id']]
            ct = contents(c['id'])
            if ct: c['contents'] = ct
            else: c.pop('contents', None)
        open(OUT + 'catalog.json', 'w').write(json.dumps(allb, ensure_ascii=False, indent=0))
        print(len(allb), 'books in catalog')
