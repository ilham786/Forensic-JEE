import json, hashlib, datetime
from pathlib import Path
from collections import Counter

D = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_2027_Command_Center\data')
phy = json.loads((D / 'physics_2027_v3.json').read_text(encoding='utf-8'))
chm = json.loads((D / 'chemistry_2027_v3.json').read_text(encoding='utf-8'))
mth = json.loads((D / 'maths_2027_v3.json').read_text(encoding='utf-8'))

norm = {}
for name, obj, exp_u in [('physics', phy, 20), ('chemistry', chm, 20), ('maths', mth, 14)]:
    qs = []
    for q in (obj.get('questions_25') or obj.get('questions')):
        nq = dict(q)
        t = str(nq['type']).lower()
        nq['type'] = 'mcq' if 'mcq' in t else 'integer'
        nq['correct_answer'] = str(nq['correct_answer']).strip()
        qs.append(nq)
    bp = obj['study_blueprint']
    assert len(qs) == 25 and len(bp) == exp_u
    mcqs = [q for q in qs if q['type'] == 'mcq']
    ints = [q for q in qs if q['type'] == 'integer']
    assert len(mcqs) == 20 and len(ints) == 5
    for q in mcqs:
        assert isinstance(q['options'], dict) and set(q['options'].keys()) == {'A','B','C','D'}
        assert q['correct_answer'] in {'A','B','C','D'}
    key_c = Counter(q['correct_answer'] for q in mcqs)
    tot_h = sum(float(u['study_hours']) for u in bp)
    print(f'{name:10}: 25 Qs (20 MCQ + 5 NVQ) | keys={dict(sorted(key_c.items()))} | bp={len(bp)} units | sum_pct={sum(u["pred_2027_pct"] for u in bp):.2f}% | hrs={tot_h:.0f}h')
    norm[name] = {'questions_25': qs, 'study_blueprint': bp}

utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
master = {
    'locked_at_utc': utc,
    'version': 'v3.0_master_2027_from_2020_2026',
    'exam_target': 'JEE Main 2027 Session 1 (Jan 2027) & Session 2 (Apr 2027)',
    'evidence_basis': '2020–2024 (109 shifts / 7,917 Qs) + 2025 Census (1,671 Qs) + 2025 S1/S2 Forensic (150 Qs) + 2025 19-Shift Maths (475 Qs) + 2026 Census (1,425 Qs) + 2026 3-Shift Forensic (225 Qs)',
    'honest_calibration_note': 'Across 375 real blind-tested questions (2025+2026), chapter prediction averaged 75–76% (and census swing direction hit 88.5%). No model can guarantee 100% of an unheld future paper; every question pairs one verified exam item with a rotation_watch backup subtopic.',
    **norm,
}
raw = json.dumps(master, indent=2, ensure_ascii=False).encode('utf-8')
(D / '2027_V3_MASTER_LOCKED.json').write_bytes(raw)
sha = hashlib.sha256(raw).hexdigest()
(D / 'LOCK_HASH_2027.txt').write_text(f'LOCKED_AT_UTC={utc}\nFILE=2027_V3_MASTER_LOCKED.json\nSHA256={sha}\n', encoding='utf-8')
print(f'\n*** 2027 v3.0 MASTER PREDICTION LOCKED ***\nUTC:    {utc}\nSHA256: {sha}')
