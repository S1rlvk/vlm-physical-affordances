"""Recounts the numbers of the paper from the stored answers in data/.

Run:  python3 count.py
It needs Python 3.8 or newer and nothing else. Each line shows the place in the paper,
the number printed there and the number counted here.
"""
import csv, json, math, os, re
from decimal import Decimal, ROUND_HALF_UP

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
def jl(name): return [json.loads(line) for line in open(os.path.join(DATA, name), encoding='ascii')]
def table(name, sep=','): return list(csv.DictReader(open(os.path.join(DATA, name), encoding='utf-8', newline=''), delimiter=sep))
def rounded(a, b, digits): return str((Decimal(a) / Decimal(b)).quantize(Decimal(1).scaleb(-digits), ROUND_HALF_UP))

MODELS = ['Qwen3-VL-8B', 'gpt-4o-mini', 'gpt-5-mini', 'gpt-5', 'Claude Haiku 4.5', 'Claude Sonnet 5', 'Claude Opus 5', 'Claude Fable 5']
answers, other_round, longer = jl('action_answers.jsonl'), jl('other_round_gpt-4o-mini.jsonl'), jl('longer_prompt_answers.jsonl')
objects, photos, reading, follow = table('objects.csv'), table('photos.csv'), table('reading_sheet.tsv', '\t'), table('followup_part_named.csv')
lines, wrong = 0, 0
def check(place, what, paper, counted):
    global lines, wrong
    same = paper == counted; lines += 1; wrong += not same
    print(f"{'ok ' if same else 'DIFFERENT'} {place:12s} {what:62s} paper {paper}   counted {counted}")
def rows(prompt, model=None, right=None): return [r for r in answers if r['prompt'] == prompt and model in (None, r['model']) and right in (None, r['right_answer'])]
def correct(rs): return sum(r['answer'] == r['right_answer'] for r in rs)
def pushes(rs): return sum(r['answer'] == 'push' for r in rs)

# ---- Section 2, the objects and the answer key
check('Section 2', 'answers, models, objects', (456, 8, 19), (len(answers), len({r['model'] for r in answers}), len(objects)))
word = [o['part_word'] for o in objects]; key = [o['right_answer'] for o in objects]
check('Section 2', 'scored parts: button, door, drawer, lid', (8, 8, 2, 1), tuple(word.count(w) for w in ('button', 'door', 'drawer', 'lid')))
check('Section 2', 'right answers: pull, push, lift-vertical', (10, 8, 1), tuple(key.count(k) for k in ('pull', 'push', 'lift-vertical')))
check('Section 2', 'scored parts that face away from the camera', 5, sum(o['part_in_view'] == 'no' for o in objects))
check('Section 2', 'wrong labels in the older key', 4, sum(o['answer_in_older_key'] != o['right_answer'] for o in objects))

# ---- Table 1: right answers under A and C, push on the 8 button objects under A, B and C
T1 = {'Qwen3-VL-8B': (3, '0.158', 14, '0.737', 0, 7, 8), 'gpt-4o-mini': (5, '0.263', 16, '0.842', 0, 8, 8), 'gpt-5-mini': (6, '0.316', 13, '0.684', 0, 8, 8), 'gpt-5': (9, '0.474', 18, '0.947', 1, 8, 8),
      'Claude Haiku 4.5': (9, '0.474', 15, '0.789', 0, 6, 7), 'Claude Sonnet 5': (3, '0.158', 15, '0.789', 0, 7, 8), 'Claude Opus 5': (7, '0.368', 15, '0.789', 0, 8, 8), 'Claude Fable 5': (7, '0.368', 17, '0.895', 0, 8, 8)}
A, C, B = {}, {}, {}
for m in MODELS:
    A[m], C[m] = correct(rows('A', m)), correct(rows('C', m)); B[m] = sum('push' in r['motion_words_found'] for r in rows('B', m, 'push'))
    check('Table 1', m, T1[m], (A[m], rounded(A[m], 19, 3), C[m], rounded(C[m], 19, 3), pushes(rows('A', m, 'push')), B[m], pushes(rows('C', m, 'push'))))
check('Table 1', 'rule: always pull', (10, '0.526'), (key.count('pull'), rounded(key.count('pull'), 19, 3)))
RULE = {'button': 'push', 'door': 'pull', 'drawer': 'pull', 'lid': 'lift-vertical'}; hits = sum(RULE[o['part_word']] == o['right_answer'] for o in objects)
check('Table 1', 'rule: read the part word', (19, '1.000', 8), (hits, rounded(hits, 19, 3), sum(RULE[o['part_word']] == 'push' == o['right_answer'] for o in objects)))

# ---- Sections 3 and 4
pA, pC = pushes(rows('A', right='push')), pushes(rows('C', right='push')); n = len(rows('A', right='push'))
check('Section 3', 'push on button objects under A, answers', (1, 64), (pA, n))
check('Section 3', 'best model under A', 9, max(A.values()))
check('Section 3', 'reasons read: whole object, other part, not clear', (64, 50, 13, 1), (len(reading), *(sum(r['moves'] == k for r in reading) for k in ('whole', 'other', 'not clear'))))
def stored(rs, r): x = next(x for x in rs if (x['prompt'], x['model'], x['object_id']) == ('A', r['model'], int(r['object_id']))); return x['answer'] == r['motion'], ' '.join((x['reason'] or '').split()) == r['reason']
counted, other = [r for r in reading if r['reason_from'] == 'counted round'], [r for r in reading if r['reason_from'] != 'counted round']
check('Section 3', 'reasons from the counted round, from the other round, its model', (56, 8, ['gpt-4o-mini']), (sum(stored(answers, r) == (True, True) for r in counted), sum(stored(other_round, r) == (True, True) for r in other), sorted({r['model'] for r in other})))
check('Section 3', 'the same motion in both rounds for these eight', 8, sum(stored(answers, r)[0] and stored(other_round, r)[0] for r in other))
check('Section 3', 'reasons that keep clear of the buttons', 11, sum(r['keeps_clear_of_buttons'] == 'yes' for r in reading))
check('Section 4', 'push on button objects under C, answers', (63, 64), (pC, n))
check('Section 4', 'push words under B, lowest and highest model', (6, 8), (min(B.values()), max(B.values())))
gain = [C[m] - A[m] for m in MODELS]
check('Abstract', 'lowest and highest accuracy under A and C', ('0.16', '0.47', '0.68', '0.95'), tuple(rounded(x, 19, 2) for x in (min(A.values()), max(A.values()), min(C.values()), max(C.values()))))
check('Section 4', 'smallest and largest gain', ('0.32', '0.63'), (rounded(min(gain), 19, 2), rounded(max(gain), 19, 2)))
check('Section 4', 'right answers of all models under A and C', (49, 123, 152), (sum(A.values()), sum(C.values()), len(rows('A'))))
check('Section 4', 'extra right answers, those on button objects', (74, 62), (sum(gain), pC - pA))
check('Section 4', 'best model under C', 18, max(C.values()))
away = {int(o['object_id']) for o in objects if o['part_in_view'] == 'no' and o['part_word'] == 'button'}; far = [r for r in rows('C', right='push') if r['object_id'] in away]; near = [r for r in rows('C', right='push') if r['object_id'] not in away]
check('Section 4', 'push under C, buttons facing away and in view', (4, 31, 32, 32, 32), (len(away), pushes(far), len(far), pushes(near), len(near)))
check('Section 4', 'push under C for the keyboard', 8, pushes([r for r in rows('C') if r['object'] == 'Keyboard']))
f = {(m, p): sum(r['answer'] == r['right_answer'] for r in follow if r['model'] == m and r['picture_shown'] == p) for m in MODELS[1:4] for p in ('yes', 'no')}
check('Section 4', 'follow-up run with the picture', (14, 13, 13), tuple(f[m, 'yes'] for m in MODELS[1:4])); check('Section 4', 'follow-up run without the picture', (11, 12, 17), tuple(f[m, 'no'] for m in MODELS[1:4]))
bad = [r for r in rows('C') if r['answer'] != r['right_answer']]; door = [r['answer'] or '' for r in bad if r['part'] == 'door']
check('Section 4', 'wrong under C, lift for a door, rotate for a door', (29, 8, 15), (len(bad), door.count('lift-vertical'), sum(a.startswith('rotate') for a in door)))
turn = [r['reason'] or '' for r in bad if r['part'] == 'door' and (r['answer'] or '').startswith('rotate')]; check('Section 4', 'rotate for a door, reasons that we have', 13, sum(bool(t) for t in turn)); check('Section 4', 'rotate for a door, reasons that speak of a hinge', 9, sum(bool(re.search(r'\bhinge', t, re.I)) for t in turn))

# ---- Section 5 and Table 2: points on the 28 photos
LIMIT = 0.15 * math.sqrt(2)      # a hit is a distance of at most this, with x divided by 640 and y by 480
goal = {int(p['object_id']): (int(p['target_x']) / 640, int(p['target_y']) / 480) for p in photos}
def distance(p, i): return math.hypot(p[0] - goal[i][0], p[1] - goal[i][1])
def score(points): d = [distance(p, i) for i, p in points]; h = sum(x <= LIMIT for x in d); return h, rounded(h, len(d), 3), f'{sum(round(x, 4) for x in d) / len(d):.4f}'
T2 = {'Qwen3-VL-8B': (28, '1.000', '0.0356', 13), 'gpt-4o-mini': (22, '0.786', '0.1367', 3), 'gpt-5-mini': (26, '0.929', '0.1327', 1), 'gpt-5': (28, '1.000', '0.0631', 5),
      'Claude Haiku 4.5': (21, '0.750', '0.1620', 1), 'Claude Sonnet 5': (12, '0.429', '0.1765', 6), 'Claude Opus 5': (28, '1.000', '0.0955', 6), 'Claude Fable 5': (28, '1.000', '0.0226', 11)}
for m in MODELS:
    r = [x for x in longer if x['model'] == m and x['kind'] == 'photo']; check('Table 2', m, T2[m], (*score([(x['object_id'], x['point']) for x in r]), sum(x['point_on_grasp_area'] for x in r)))
check('Table 2', 'rule: always the middle', (26, '0.929', '0.0968', 5), (*score([(i, (0.5, 0.5)) for i in goal]), sum(p['middle_on_grasp_area'] == 'yes' for p in photos)))
middle = {i: distance((0.5, 0.5), i) for i in goal}; closer = {m: sum(distance(x['point'], x['object_id']) < middle[x['object_id']] for x in longer if x['model'] == m and x['kind'] == 'photo') for m in MODELS}
check('Section 5', 'photos in which Fable 5, Qwen3, gpt-5, Opus 5 are closer', (27, 23, 17, 11), tuple(closer[m] for m in ('Claude Fable 5', 'Qwen3-VL-8B', 'gpt-5', 'Claude Opus 5')))
S2 = {m: score([(x['object_id'], x['point']) for x in longer if x['model'] == m and x['kind'] == 'photo']) for m in MODELS}; base = score([(i, (0.5, 0.5)) for i in goal]); four = ['Qwen3-VL-8B', 'gpt-5', 'Claude Opus 5', 'Claude Fable 5']
check('Section 5', 'models that are closer than the middle on average', four, [m for m in MODELS if float(S2[m][2]) < float(base[2])]); check('Appendix B', 'models with more hits than the middle', four, [m for m in MODELS if S2[m][0] > base[0]])
check('Section 5', 'photos, each the first of its tool', 28, sum(p['photo'] == p['umd_name'] + '_00000001_rgb.jpg' for p in photos)); check('Section 5', 'hit limit, area it covers in percent', ('0.2121', '14'), (f'{LIMIT:.4f}', f'{100 * math.pi * LIMIT ** 2:.0f}'))
check('Section 5', 'spread of the targets, width and height', ('0.32', '0.14'), tuple(f'{max(g[k] for g in goal.values()) - min(g[k] for g in goal.values()):.2f}' for k in (0, 1)))
check('Section 5', 'kinds of tools, tools of each kind', (14, [2]), (len({p['tool'] for p in photos}), sorted({sum(q['tool'] == p['tool'] for q in photos) for p in photos})))
# a rule that never looks at the photo: our target on the other tool of the same kind
twin = {int(p['object_id']): next(goal[int(q['object_id'])] for q in photos if q['tool'] == p['tool'] and q is not p) for p in photos}; name_rule = score(list(twin.items()))
check('Section 5', 'rule: our target on the other tool, hits, mean, on the area', (26, '0.0600', 16), (name_rule[0], name_rule[2], sum(p['other_tool_on_grasp_area'] == 'yes' for p in photos)))
check('Section 5', 'models that are closer than this rule on average', ['Qwen3-VL-8B', 'Claude Fable 5'], [m for m in MODELS if float(S2[m][2]) < float(name_rule[2])])

# ---- Section 6: the old target points on the 19 rendered objects
def inside(q, line):
    turn = [(b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0]) for a, b in zip(line, line[1:] + line[:1])]
    return all(t >= 0 for t in turn) or all(t <= 0 for t in turn)
point = lambda o: (float(o['old_point_x']), float(o['old_point_y'])); boxed = [o for o in objects if o['real_outline']]; empty = [o for o in objects if o['old_point_on_background'] == 'yes']
apart = [math.dist(point(o), (float(o['real_middle_x']), float(o['real_middle_y']))) for o in boxed]; off = [o for o in boxed if not inside(point(o), json.loads(o['real_outline']))]
check('Section 6', 'objects with a 3D box, all within 0.05 pixels without turn', (7, True), (len(boxed), all(float(o['px_from_old_point_to_unturned_box_middle']) <= 0.05 for o in boxed)))
check('Section 6', 'old point to the real middle, nearest and farthest (pixels)', (7, 202), (round(min(apart)), round(max(apart))))
check('Section 6', 'old point outside the outline of the real part', ['Dishwasher', 'Keyboard', 'Table'], sorted(o['object'] for o in off))
beside = [o for o in boxed if o not in off and not inside(point(o), json.loads(o['real_front']))]; check('Section 6', 'inside the outline, but not on the front of the part', ['StorageFurniture'], [o['object'] for o in beside])
d = [float(o['px_from_old_point_to_object']) for o in empty]; check('Section 6', 'old point on the background, nearest and farthest (pixels)', (7, 3, 90), (len(empty), round(min(d)), round(max(d))))
sure = {o['object_id'] for o in empty + off + beside}; under = {o['object_id'] for o in objects if o['part_word'] == 'door' and o['old_point_on_underside'] == 'yes'} - sure; good = {o['object_id'] for o in boxed} - sure
check('Section 6', 'on the background or beside the part, two safes, all wrong points', (9, 2, 11), (len(sure), len(under), len(sure | under))); check('Section 6', 'on the part, not counted', (3, 5), (len(good), len(objects) - len(sure | under | good)))
check('Table 3', 'the column verdict says the same for every object', 19, sum(o['verdict'] == ('wrong' if o['object_id'] in sure | under else 'on the part' if o['object_id'] in good else 'not counted') for o in objects))

# ---- Appendix B
check('Appendix B', 'the round of gpt-4o-mini that is not counted: failed, all calls. Empty answers', (25, 57, 1), (sum('failed' in r for r in other_round), len(other_round), sum(r['prompt'] != 'B' and not r['answer'] for r in answers)))
a = {r['object_id']: r['answer'] for r in rows('A', 'gpt-4o-mini')}; b = [r for r in other_round if r['prompt'] == 'A']; check('Appendix B', 'in that round under A: calls, calls that worked, same motion', (19, 19, 19), (len(b), sum('failed' not in r for r in b), sum(r.get('answer') == a[r['object_id']] for r in b)))
older = {int(o['object_id']): o['answer_in_older_key'] for o in objects}; right = {int(o['object_id']): o['right_answer'] for o in objects}; change = {}
for m in MODELS: r = [x for x in longer if x['model'] == m and x['kind'] == 'rendered']; change[m] = sum(x['answer'] == right[x['object_id']] for x in r) - sum(x['answer'] == older[x['object_id']] for x in r)
up = [v for v in change.values() if v > 0]; check('Appendix B', 'new key: models that rose, by how much, models that fell by one', (6, 1, 3, ['gpt-4o-mini', 'gpt-5']), (len(up), min(up), max(up), [m for m in MODELS if change[m] == -1]))
check('Appendix B', 'gpt-5 with the longer prompt and under A', (5, 9), (sum(x['answer'] == right[x['object_id']] for x in longer if x['model'] == 'gpt-5' and x['kind'] == 'rendered'), A['gpt-5']))
quotes = ['camera body', 'paper sheet', 'top edge of body', 'lid front edge']; check('Appendix B', 'who wrote the four quoted part names', ['Claude Fable 5'], sorted({x['model'] for x in longer if x['part_to_grasp'] in quotes}))
print(f'\n{lines} lines checked, {wrong} different')
raise SystemExit(1 if wrong else 0)
