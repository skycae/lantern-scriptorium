"""Turns pre-written quiz banks (Muse's format, see README-quiz-format.md in the shared Drive folder)
into books/quizzes/<book id>.json, and checks them against the book text.
Usage: python3 tools/quiz_banks.py <bank.json> [bank-slug=book-id ...]
Rules it enforces:
- chapter banks ({"chapters": {title: {...}}}) take "part" from the chapter title; a quote there is optional;
- every non-empty "quote" must appear word for word in the book (quotes are never invented);
- each question gets "part": the chapter index where its quote appears, so the game never asks
  about a part the player hasn't reached yet. Questions with no quote are skipped (add one first).
Edit the bank file itself to fix a question, then rerun."""
import json, re, sys
bank = json.load(open(sys.argv[1]))
rename = dict(a.split('=') for a in sys.argv[2:])
norm = lambda s: re.sub(r'\s+', ' ', s.replace('’', "'").replace('—', '--')).strip().lower()
ok = True
for slug, data in bank.items():
    bid = rename.get(slug, slug)
    try: book = json.load(open(f'books/{bid}.json'))
    except FileNotFoundError: print(f'skip {slug}: no books/{bid}.json'); continue
    chs = [norm(' '.join(c['paras'])) for c in book['chapters']]
    titles = [c['title'] for c in book['chapters']]
    # chapter banks: {"chapters": {"<exact chapter title>": {"intro", "questions"}}}; part comes from the title,
    # a quote is optional there but must still be word for word in that chapter when given
    if 'chapters' in data:
        items = []
        for title, ch in data['chapters'].items():
            if title not in titles: ok = False; print(f'  {bid}: no chapter titled {title!r}, skipped'); continue
            items += [(q, titles.index(title)) for q in ch['questions']]
        intros = {titles.index(t): ch.get('intro', '') for t, ch in data['chapters'].items() if t in titles}
        data = {'intro': '', 'intros': intros, 'questions': [q for q, _ in items]}
        fixed = [p for _, p in items]
    else: fixed = None
    out = []
    for n, q in enumerate(data['questions']):
        quote = q.get('quote', '').strip()
        if fixed is not None:
            part = fixed[n]
            if quote and norm(quote) not in chs[part]:
                ok = False; print(f'  {bid}: quote not in its chapter, skipped: {q["q"][:60]!r}'); continue
        else: part = next((i for i, c in enumerate(chs) if quote and norm(quote) in c), None)
        if part is None:
            ok = False; print(f'  {bid}: quote not found, skipped: {q["q"][:60]!r} quote={quote[:50]!r}'); continue
        assert len(q['choices']) == 4 and 0 <= q['answer'] < 4, q['q']
        out.append({k: q.get(k, '') for k in ('q', 'choices', 'answer', 'explain', 'quote', 'anchor')} | {'part': part})
    json.dump({'intro': data.get('intro', ''), **({'intros': data['intros']} if 'intros' in data else {}), 'questions': out}, open(f'books/quizzes/{bid}.json', 'w'), ensure_ascii=False, indent=1)
    print(f'{bid}: {len(out)} questions, parts {sorted(set(x["part"] for x in out))}')
sys.exit(0 if ok else 1)
