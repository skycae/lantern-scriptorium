"""Cleans an Internet Archive OCR text (the *_djvu.txt file) into a plain text that build_books.py can read.
Usage: python3 tools/clean_ocr.py <in.txt> <out.txt> <first body line> <last body line>
Drops running page headers and page numbers, joins paragraphs split by page breaks,
and mends words hyphenated across lines (keeping the hyphen only where the text uses it elsewhere).
OCR still leaves the odd wrong letter, so a scholar should spot-check the result."""
import re, sys
src, out, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
L = open(src, encoding='utf-8').read().split('\n')[a - 1:b]
body = []
for l in L:
    s = l.strip()
    if re.fullmatch(r'CHAPTER [IVXL1]+\.?', s): body += ['', '', 'CHAPTER ' + s.split()[1].rstrip('.').replace('L', 'I').replace('1', 'I') + '.', '']; continue
    # running heads like "2, THE WATER HARVEST." or "RELIGION AND MORALITY. 173", bare page numbers, OCR specks
    if re.fullmatch(r"[\d,.\s]*[A-Z][A-Z .,;'’&\-]{3,60}[\d\s]*", s) and re.search(r'\d', s): continue
    if re.fullmatch(r'\d+', s) or (s and len(s) <= 4 and not re.search(r'[a-z]{2}', s)): continue
    body.append(re.sub(r'\s+([;:,.!?])', r'\1', re.sub(r'[©|]', '', l)).rstrip())
text = '\n'.join(body)
text = re.sub(r'(\w)-\s*[~—]\s*\n?\s*([a-z])', r'\1\2', text)  # 'trans- ~ form'
for a, b in [('theChinese', 'the Chinese'), (' 1t ', ' it '), (' 1s ', ' is ')]: text = text.replace(a, b)
words = set(re.findall(r'[a-z]+', text.lower())); hyph = set(re.findall(r'[a-z]+-[a-z]+', text.lower()))
def mend(m):
    x, y = m.group(1), m.group(2)
    if (x + '-' + y).lower() in hyph and (x + y).lower() not in words: return x + '-' + y
    return x + y
text = re.sub(r'([A-Za-z]+)-\s*\n\s*(?:\n\s*)*([a-z]+)', mend, text)
paras = [re.sub(r'\s+', ' ', p).strip() for p in re.split(r'\n\s*\n', text)]
merged = []
for p in paras:
    if not p: continue
    if merged and not merged[-1].startswith('CHAPTER') and not p.startswith('CHAPTER') and not re.search(r'[.!?:”"’\')]$', merged[-1]) and p[0].islower():
        merged[-1] += ' ' + p
    elif merged and not merged[-1].startswith('CHAPTER') and not p.startswith('CHAPTER') and not re.search(r'[.!?:”"’\')]$', merged[-1]):
        merged[-1] += ' ' + p
    else: merged.append(p)
open(out, 'w').write('\n\n'.join(merged) + '\n')
print(len(merged), 'paragraphs')
