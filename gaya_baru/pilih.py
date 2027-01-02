"""From words to pictures. check() says what is wrong with a choice, mend() puts it right without asking anyone, plan() ties each picture to the spoken words.
A choice: beats = [{"line": ..., "pictures": [{"show": id, "from": word, "on": word, "gesture": ...}]}]"""
import re, json
from katalog import *
clean = lambda w: re.sub(r"[^a-z0-9']", '', w.lower().replace('’', "'")).removesuffix("'s")
norm = lambda w: (lambda c: c[:-1] if len(c) > 3 and c[-1] == 's' and c[-2] != 's' else c)(clean(w))      # baskets = basket
for d_ in AKSI.values(): [d_.__setitem__(k_, [norm(w_) for w_ in d_[k_]]) for k_ in ('names', 'also', 'event')]
EST = .37        # seconds for a word, before there is a voice
def find(W, word, lo=0, hi=None):
    """Where a word (or the first word of a phrase) stands in the line; -1 if it does not."""
    q = norm((word or '').split(' ')[0]) if word else ''
    for i in range(lo, len(W) if hi is None else hi):
        if norm(W[i]) == q and q: return i
    return -1
def score(a, W): d = AKSI[a]; n = [norm(w) for w in W]; return 3 * sum(w in d['names'] for w in n) + sum(w in d['also'] for w in n)
def spans(b):
    """[(picture, first word, one past the last)] for one line."""
    W = b['line'].split(); P = b.get('pictures') or []; L = []
    for i, p in enumerate(P):
        at = 0 if i == 0 else find(W, p.get('from'), L[-1][1] + 1); L.append((p, at, None)) if at >= 0 else None
    return W, [(p, a, (L[i + 1][1] if i + 1 < len(L) else len(W))) for i, (p, a, _e) in enumerate(L)]
secs = lambda W, T=None: EST * len(W)
def check(beats):
    """Everything a viewer would notice: a picture that does not show what is said, too long on one picture, too much talking head, one picture over and over."""
    out = []; used = {}; talk = tot = 0; last = None; sets = set()
    for i, b in enumerate(beats):
        W, S = spans(b); n = f'line {i + 1}'
        if not S: out.append(f'{n}: no picture'); continue
        if len(S) < len(b['pictures']): out.append(f'{n}: "from" must be a word of the line, after the one before')
        for j, (p, a, e) in enumerate(S):
            s = p.get('show'); w = W[a:e]; d = AKSI.get(s); tot += secs(w)
            if not d: out.append(f'{n}: "{s}" is not in the list'); last = s; continue
            sets.add(d['set']); used[s] = used.get(s, 0) + 1
            if s in SPEAKS: talk += secs(w)
            elif not score(s, w): out.append(f'{n}: {s} does not show what "{" ".join(w)}" says')
            if secs(w) > d['longest'] + .8: out.append(f'{n}: {s} stays too long, split the line into two pictures')
            if len(w) < 3 and len(S) > 1: out.append(f'{n}: {s} is on screen for under a second')
            if s == last: out.append(f'{n}: {s} twice in a row')
            if p.get('on') and find(W, p['on'], a, e) < 0: out.append(f'{n}: "on" must be a word inside the part of the line that {s} covers')
            last = s
            best = max((k for k in AKSI if k not in SPEAKS), key=lambda k: score(k, w))
            if s in SPEAKS and score(best, w) >= 6: out.append(f'{n}: "{" ".join(w)}" can be shown, for instance with {best}')
    if beats and spans(beats[0])[1] and spans(beats[0])[1][0][0].get('show') in SPEAKS: out.append('line 1: open on the strange thing itself, not on the host')
    if tot and talk > .45 * tot: out.append(f'the host talks for {talk / tot:.0%} of the time, at most 45%')
    for s, k in used.items(): (out.append(f'{s} is used {k} times, at most 2') if k > 2 else None)
    if len(sets) > 2: out.append('at most two places in one episode')
    return out
def mend(beats):
    """The same rules, applied. A wrong or missing picture is replaced by the one whose words fit the line best, else by the host speaking."""
    home = {}
    for b in beats:
        for p in b.get('pictures') or []:
            if p.get('show') in AKSI: home[AKSI[p['show']]['set']] = home.get(AKSI[p['show']]['set'], 0) + 1
    if not home:
        for s in TALK: home[s] = sum(score(k, b['line'].split()) for b in beats for k in AKSI if AKSI[k]['set'] == s)
    sets = sorted(home, key=home.get, reverse=True)[:2]; sets = [q for q in sets if q == sets[0] or home[q] >= .34 * home[sets[0]]]; used = {}; last = None; every = [q for b in beats for q in b['line'].split()]; main = {k: score(k, every) for k in AKSI}      # what the whole episode is about breaks a tie
    def best(w, strong=3, avoid=()):
        c = [k for k in AKSI if k not in SPEAKS and AKSI[k]['set'] in sets and k != last and used.get(k, 0) < 2 and k not in avoid and score(k, w) >= strong]; return max(c, key=lambda k: (score(k, w) - 2 * used.get(k, 0), AKSI[k]['set'] == sets[0], main[k])) if c else None
    for i, b in enumerate(beats):
        W, S = spans(b); N = []; S = S or [({}, 0, len(W))]
        k = 0
        while k < len(S):                            # a picture of one or two words is swallowed by its neighbour
            p, a, e = S[k]
            if e - a < 3 and len(S) > 1: (S.__setitem__(k - 1, (S[k - 1][0], S[k - 1][1], e)) if k else S.__setitem__(1, (S[1][0], a, S[1][2]))); S.pop(k); continue
            k += 1
        if i == 0 and len(S) > 1 and secs(W) <= 5 and main.get(S[1][0].get('show'), 0) > main.get(S[0][0].get('show'), 0): S = [(S[1][0], 0, len(W))]      # the hook is the strange thing itself, at once
        for p, a, e in S:
            w = W[a:e]; s = p.get('show'); ok = s in AKSI and AKSI[s]['set'] in sets and s != last and used.get(s, 0) < 2 and (s in SPEAKS or score(s, w) > 0)
            if s in SPEAKS and i == 0 and a == 0: ok = False
            if not ok and i == len(beats) - 1 and W[-1][-1] == '?' and last not in SPEAKS: s, ok, p = TALK[sets[0]], True, dict(gesture='shrug')      # he asks the last question himself
            if not ok: s = best(w) or best(w, 1 if i == 0 else 2) or (max((q for q in AKSI if q not in SPEAKS and AKSI[q]['set'] in sets), key=main.get) if i == 0 else WIDE[sets[0]] if last in SPEAKS and used.get(WIDE[sets[0]], 0) < 2 else 'host_strolls' if sets[0] == 'street' and i < len(beats) - 1 else TALK[sets[0]]); p = dict(gesture='shrug' if '?' in b['line'] else 'open')
            if s == last: s = next((q for q in SPEAKS + (WIDE[sets[0]],) if AKSI[q]['set'] in sets and q != last), s)
            if secs(w) > AKSI[s]['longest'] + .8 and len(w) >= 8:      # too long on one picture: change at the comma, or in the middle
                c = [q for q in range(3, len(w) - 2) if w[q - 1][-1] in ',;:.?!']; c = min(c, key=lambda q: abs(q - len(w) / 2)) if c else len(w) // 2; used[s] = used.get(s, 0) + 1; N.append((s, p, a, a + c)); last = s; w2 = w[c:]; s2 = best(w2) or (TALK[AKSI[s]['set']] if s not in SPEAKS else next((q for q in SPEAKS if AKSI[q]['set'] in sets and q != s), s)); used[s2] = used.get(s2, 0) + 1; N.append((s2, dict(gesture='open'), a + c, e)); last = s2; continue
            used[s] = used.get(s, 0) + 1; N.append((s, p, a, e)); last = s
        b['pictures'] = []
        for j, (s, p, a, e) in enumerate(N):
            on = find(W, p.get('on'), a, e); v = [q for q in range(a, e) if norm(W[q]) in AKSI[s]['event']]; on = v[0] if v and on not in v else on      # 'lit' is the moment, not 'lamp'
            if on < 0:
                d = AKSI[s]; c = [q for q in range(a, e) if norm(W[q]) in d['event']] or [q for q in range(a, e) if norm(W[q]) in d['names']] or [q for q in range(a, e) if norm(W[q]) in d['also']]; on = c[0] if c else max(range(a, e), key=lambda q: (len(norm(W[q])) > 3, q > a + 1, len(norm(W[q]))))
            b['pictures'].append(dict(show=s, from_word=a, on_word=on, gesture=p.get('gesture') if p.get('gesture') in GEST else 'you' if norm(W[on]) == 'you' else 'open'))
    return beats
def plan(beats, segs, dur):
    """-> [{show, a, b, ev, gesture, set}] in seconds, without a gap. segs come from the voice, with a time for every word."""
    L = []
    for i, (b, s) in enumerate(zip(beats, segs)):
        for j, p in enumerate(b['pictures']):
            a = 0.0 if not L else (segs[i - 1]['end'] + s['start']) / 2 if j == 0 else s['words'][p['from_word']][1] - .08; L.append(dict(show=p['show'], a=a, hit=s['words'][p['on_word']][1], word=s['words'][p['on_word']][0], gesture=p['gesture'], line=i + 1))
    for p, q in zip(L, L[1:] + [dict(a=dur)]): p['b'] = q['a']
    k = 0
    while k < len(L):
        if L[k]['b'] - L[k]['a'] < .85 and len(L) > 1: (L[k - 1].update(b=L[k]['b']) if k else L[1].update(a=L[0]['a'])); L.pop(k); continue
        k += 1
    seen = {}
    for p in L: p['rep'] = seen.get(p['show'], 0); seen[p['show']] = p['rep'] + 1
    for p in L: p['ev'] = min(max(.30, p['hit'] + .06 - p['a']), max(.30, p['b'] - p['a'] - .25)); p['ev'] = p['ev'] if norm(p['word']) in AKSI[p['show']]['event'] or p['show'] in SPEAKS else min(p['ev'], 3.2); p['set'] = AKSI[p['show']]['set']
    return L
