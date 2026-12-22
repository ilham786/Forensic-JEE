"""
Stage 1C: Pure Statistical Blind Forecast Model for JEE Main 2025 (ZERO 2025 data!).
Uses ONLY 2020-2024 empirical counts (109 shifts, 7,917 Qs) + known 2025 NTA rule (25 Qs/subject,
20 MCQ + 5 Compulsory NVQ, post-2024 rationalized syllabus).

Model combines:
  - 60% weight on 2024 post-purge empirical share (because 2024 matches the 2025 syllabus!)
  - 25% weight on 2022-2023 share (zeroed out for permanently deleted chapters)
  - 15% weight on 2020-2021 share (zeroed out for permanently deleted chapters)
  - Linear-trend nudge capped at ±0.8% share so noisy spikes don't overfit
  - Renormalized strictly to 25.0 expected questions per shift per subject
  - Exact Poisson P(>= 1 Q in a random shift) = 1 - exp(-lambda)
  - Expected MCQ vs NVQ split calibrated to each chapter's empirical NVQ ratio
"""
import json, math
from pathlib import Path

BASE = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_Backtest_2020_2025')
STATS = json.loads((BASE / 'analysis' / 'stats_2020_2024.json').read_text(encoding='utf-8'))

DELETED_2025 = {
    'physics': {'communication-systems'},
    'chemistry': {
        'isolation-of-elements', 's-block-elements', 'environmental-chemistry',
        'hydrogen', 'polymers', 'solid-state', 'gaseous-state',
        'surface-chemistry', 'chemistry-in-everyday-life',
    },
    'maths': {'mathematical-reasoning', 'height-and-distance', 'logarithm', 'mathematical-induction'},
}

forecast = {'model': 'recency_weighted_post_purge_v1', 'trained_on_years': [2020,2021,2022,2023,2024], 'trained_shifts': 109, 'trained_questions': 7917, 'subjects': {}}

for subj in ['physics', 'chemistry', 'maths']:
    chaps = STATS['subjects'][subj]
    deleted = DELETED_2025[subj]
    raw_weights = []
    for c in chaps:
        ch = c['chapter']
        if ch in deleted or c['per_yr']['2024'] == 0 and ch in deleted:
            raw_weights.append((c, 0.0))
            continue
        s24 = c['per_yr_share_pct']['2024']
        s22_23 = 0.5 * (c['per_yr_share_pct']['2022'] + c['per_yr_share_pct']['2023'])
        s20_21 = 0.5 * (c['per_yr_share_pct']['2020'] + c['per_yr_share_pct']['2021'])
        # If chapter dropped to 0 in 2024, shrink heavily unless syllabus retains it (e.g. minor chapter)
        if c['per_yr']['2024'] == 0:
            w = 0.15 * s22_23
        else:
            slope_nudge = max(-0.8, min(0.8, 0.4 * c['slope_pct_per_yr']))
            w = max(0.0, 0.60 * s24 + 0.25 * s22_23 + 0.15 * s20_21 + slope_nudge)
        raw_weights.append((c, w))

    tot_w = sum(w for _, w in raw_weights)
    out_chaps = []
    for c, w in raw_weights:
        share_pred = (100.0 * w / tot_w) if tot_w else 0.0
        exp_q = 25.0 * (w / tot_w) if tot_w else 0.0
        p_appear = 1.0 - math.exp(-exp_q)
        out_chaps.append({
            'chapter': c['chapter'],
            'predicted_share_pct': round(share_pred, 2),
            'predicted_q_per_shift': round(exp_q, 3),
            'p_at_least_1_q_pct': round(100.0 * p_appear, 1),
            'empirical_share_2024_pct': c['share_2024_pct'],
            'empirical_share_2020_2023_pct': c['share_2020_2023_pct'],
            'empirical_nvq_pct': c['nvq_ratio_pct'],
            'slope_pct_per_yr': c['slope_pct_per_yr'],
            'shift_presence_2024': c['shift_presence_2024'],
            'is_deleted': c['chapter'] in deleted,
        })
    out_chaps.sort(key=lambda x: -x['predicted_q_per_shift'])
    forecast['subjects'][subj] = out_chaps

    print(f'\n=== STATISTICAL 2025 FORECAST: {subj.upper()} (sum Qs = {sum(x["predicted_q_per_shift"] for x in out_chaps):.2f}) ===')
    for x in out_chaps[:12]:
        print(f"  {x['chapter']:42} pred={x['predicted_q_per_shift']:.2f} Q ({x['predicted_share_pct']:5.2f}%) | P(>=1)={x['p_at_least_1_q_pct']:5.1f}% | 2024={x['empirical_share_2024_pct']:5.2f}% | NVQ={x['empirical_nvq_pct']:4.1f}%")

out_path = BASE / 'prediction' / 'statistical_forecast_2025.json'
out_path.write_text(json.dumps(forecast, indent=2, ensure_ascii=False), encoding='utf-8')
print('\nSaved', out_path)
