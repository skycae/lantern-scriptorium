"""Builds books/pilgrims-progress-2.json: The Pilgrim's Progress, Part Two (Christiana's journey), by John Bunyan (1684, public domain),
from the Standard Ebooks edition (CC0 public domain dedication):
https://raw.githubusercontent.com/standardebooks/john-bunyan_the-pilgrims-progress/master/src/epub/text/preface-2.xhtml and part-2.xhtml
Usage: python3 -I tools/build_pilgrim2.py <folder with preface-2.xhtml and part-2.xhtml> <books folder>
Bible-reference note numbers are dropped, songs keep their line breaks, and each speech starts with the
speaker's full name on its own line so the reader shows it as a speaker label."""
import re, json, sys, html
SRC, OUT = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/'
NAMES = {'Christ': 'Christiana', 'Hon': 'Honest', 'Prud': 'Prudence', 'Matt': 'Matthew', 'Inter': 'Interpreter', 'Tim': 'Timorous',
         'Sag': 'Sagacity', 'Feeble': 'Feeble-mind', 'Skill': 'Skill', 'Sam': 'Samuel', 'Grim': 'Giant Grim', 'Rel': 'Reliever',
         'Slay': 'Slay-good', 'Ready': 'Ready-to-halt', 'Keep': 'Keeper', 'Ill-fav': 'Ill-favoured', 'Char': 'Charity'}
SPEAKER = re.compile(r"^[A-Z][A-Za-z' -]{0,22}\.?\n")   # the same test the reader uses

def text(x):
    x = re.sub(r'<a [^>]*epub:type="noteref"[^>]*>.*?</a>', '', x)
    x = re.sub(r'<br/>', '\n', x)
    x = html.unescape(re.sub(r'<[^>]+>', '', x)).replace('⁠', '')
    return '\n'.join(l.strip() for l in x.split('\n') if l.strip())

def paras(src):
    h = open(SRC + src, encoding='utf-8').read()
    h = h[h.index('</h2>') + 5:]
    h = re.sub(r'<header>.*?</header>', '', h, flags=re.S)
    out = []
    for m in re.finditer(r'<blockquote[^>]*>(.*?)</blockquote>|<p>(.*?)</p>', h, re.S):
        if m.group(1) is not None:
            for st in re.findall(r'<p>(.*?)</p>', m.group(1), re.S): out.append(text(st))     # a song: one paragraph per stanza
            continue
        p = m.group(2)
        bits = re.split(r'<b>(?:<abbr[^>]*>)?([^<]+?)(?:</abbr>)?</b>', p)   # speeches start with the speaker in bold
        lead = text(bits[0]).replace('\n', ' ')
        if lead: out.append(lead)
        for who, said in zip(bits[1::2], bits[2::2]):
            who = who.strip().rstrip('.'); who = NAMES.get(who, who)
            if who == 'Adieu': out[-1] += ' Adieu.'; continue      # the last word of the book, printed in bold
            said = text(said).replace('\n', ' ')
            out.append(who + '\n' + said if said else who)
    return out

pre = paras('preface-2.xhtml')
body = paras('part-2.xhtml')
if body[0] == 'Courteous Companions,': body[1] = 'Courteous Companions, ' + body[1]; body = body[1:]
chapters = [{'title': "The Author's Way of Sending Forth His Second Part", 'paras': pre}]
CAP = 30000; n = sum(map(len, body)); k = -(-n // CAP); size = n / k; part = []; acc = 0; j = 1
for p in body:
    part.append(p); acc += len(p)
    if acc >= size * j and j < k:
        chapters.append({'title': f"Christiana's Journey · part {j}", 'paras': part}); part = []; j += 1
if part: chapters.append({'title': f"Christiana's Journey · part {j}", 'paras': part})

book = {'id': 'pilgrims-progress-2', 'title': "The Pilgrim's Progress, Part Two", 'author': 'John Bunyan', 'year': '1684', 'verse': False, 'poems': True,
        'blurb': "Christian's wife Christiana and their four sons follow his road to the Celestial City, guarded by Mr. Great-heart.",
        'source': 'Public domain; text from Standard Ebooks (CC0)', 'chapters': chapters}
open(OUT + book['id'] + '.json', 'w').write(json.dumps(book, ensure_ascii=False, separators=(',', ':')))
cat = json.load(open(OUT + 'catalog.json')); cat = [c for c in cat if c['id'] != book['id']]
meta = {k: book[k] for k in ['id', 'title', 'author', 'year', 'blurb']}
meta.update({'shelf': 'Religion', 'chapters': len(chapters), 'chars': sum(len(p) for c in chapters for p in c['paras'])})
at = next(j for j, c in enumerate(cat) if c['id'] == 'pilgrims-progress'); cat.insert(at + 1, meta)
open(OUT + 'catalog.json', 'w').write(json.dumps(cat, ensure_ascii=False, indent=0))
ps = [p for c in chapters for p in c['paras']]
print(book['id'], len(chapters), 'chapters', meta['chars'], 'chars;', sum(bool(SPEAKER.match(p)) for p in ps), 'speeches,',
      sum('\n' in p and not SPEAKER.match(p) for p in ps), 'song verses')
