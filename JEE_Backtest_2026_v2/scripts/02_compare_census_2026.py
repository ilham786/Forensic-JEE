"""
Compare SHA-256-locked v2.0 2026 Blind Prediction vs ACTUAL 2026 ALL-SHIFT CENSUS (1,425 Qs)
AND measure progress against Round 1 (2025) & Naive "Just Copy 2025"!
"""
import json, re, hashlib
import numpy as np
from pathlib import Path

B2 = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_Backtest_2026_v2')
LP = B2 / 'prediction' / '2026_V2_PREDICTION_LOCKED.json'
LH = (B2 / 'prediction' / 'LOCK_HASH_2026.txt').read_text(encoding='utf-8')
sha_now = hashlib.sha256(LP.read_bytes()).hexdigest()
assert f'SHA256={sha_now}' in LH, 'HASH MISMATCH!'
print('2026 LOCK HASH VERIFIED:', sha_now)

LOCKED = json.loads(LP.read_text(encoding='utf-8'))
ACTUAL = json.loads((B2 / 'comparison' / 'edurack_2026_all_shifts.json').read_text(encoding='utf-8'))
DAMPED = json.loads((B2 / 'lessons' / 'damped_statistical_2026.json').read_text(encoding='utf-8'))

def parse_pct(s):
    m = re.search(r'([\d.]+)', str(s))
    return float(m.group(1)) if m else 0.0

def metrics(pred_arr, act_arr):
    mae = float(np.mean(np.abs(pred_arr - act_arr)))
    rmse = float(np.sqrt(np.mean((pred_arr - act_arr)**2)))
    r = float(np.corrcoef(pred_arr, act_arr)[0, 1])
    def rank(arr):
        order = np.argsort(-arr)
        rk = np.empty_like(order, dtype=float)
        rk[order] = np.arange(len(arr))
        return rk
    rho = float(np.corrcoef(rank(pred_arr), rank(act_arr))[0, 1])
    k = 8 if len(act_arr) >= 16 else 6
    ov = len(set(np.argsort(-act_arr)[:k]) & set(np.argsort(-pred_arr)[:k]))
    return {'mae_pts': round(mae, 2), 'rmse_pts': round(rmse, 2), 'pearson_r': round(r, 3), 'spearman_rho': round(rho, 3), f'top_{k}_overlap': f'{ov}/{k}'}

out = {'hash_verified': sha_now, 'subjects': {}}
for subj in ['physics', 'chemistry', 'maths']:
    pred_map = {u['unit']: u['predicted_2026_pct'] for u in LOCKED[subj]['unit_weight_forecast']}
    damp_map = {u['unit']: u['damped_2026_pct'] for u in DAMPED[subj]}
    a26, p26, d26, n25, rows = [], [], [], [], []
    for r in ACTUAL[subj]:
        u = r['chapter']
        av = parse_pct(r['share_2026'])
        v25 = parse_pct(r['share_2025'])
        pv = pred_map.get(u, 0.0)
        dv = damp_map.get(u, 0.0)
        a26.append(av); p26.append(pv); d26.append(dv); n25.append(v25)
        rows.append({
            'unit': u,
            'actual_2026_q': int(r['questions']),
            'actual_2026_pct': av,
            'actual_2025_pct': v25,
            'pred_v2_pct': pv,
            'pred_damped_stat_pct': dv,
            'err_v2_pts': round(pv - av, 2),
            'err_naive_2025_pts': round(v25 - av, 2),
            'swing_25_to_26': round(av - v25, 2),
            'called_direction': (pv - v25) * (av - v25) > 0,
        })
    a = np.array(a26); p = np.array(p26); d = np.array(d26); n = np.array(n25)
    mv2 = metrics(p, a)
    mdm = metrics(d, a)
    mna = metrics(n, a)
    # Direction accuracy on big movers (|25->26 swing| >= 1.0 pt)
    movers = [x for x in rows if abs(x['swing_25_to_26']) >= 1.0]
    dir_ok = sum(1 for x in movers if x['called_direction'])
    out['subjects'][subj] = {
        'v2_pendulum_analyst': mv2,
        'damped_statistical': mdm,
        'naive_repeat_2025': mna,
        'direction_accuracy_big_movers': f'{dir_ok}/{len(movers)} ({round(100*dir_ok/len(movers),1) if movers else 0}%)',
        'units': rows,
    }
    print(f'\n=== {subj.upper()} 2026 ALL-SHIFT CENSUS ({len(rows)} units, 475 real Qs) ===')
    print('  v2.0 Pendulum Analyst :', mv2)
    print('  Damped Stat Baseline  :', mdm)
    print('  Naive "Repeat 2025"   :', mna)
    print(f'  Swing Direction Calls : {dir_ok}/{len(movers)} ({round(100*dir_ok/len(movers),1) if movers else 0}%)')
    print('  Closest Dead-On Calls :', [(x['unit'], x['actual_2026_pct'], x['pred_v2_pct']) for x in sorted(rows, key=lambda x: abs(x['err_v2_pts']))[:4]])
    print('  Biggest Misses        :', [(x['unit'], x['actual_2026_pct'], x['pred_v2_pct'], x['err_v2_pts']) for x in sorted(rows, key=lambda x: -abs(x['err_v2_pts']))[:3]])

(B2 / 'comparison' / 'census_2026_comparison.json').write_text(json.dumps(out, indent=2), encoding='utf-8')
print('\nSaved census_2026_comparison.json')
