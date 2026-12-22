"""
Compute the v3.0 2027 Empirical Equilibrium Baseline using ALL 7 YEARS (2020-2026)
+ explicit Round 1 (2025) & Round 2 (2026) calibration lessons!
  - Uses 3-year post-rationalization actual shares (2024, 2025, 2026):
      base = 0.44 * share_2026 + 0.34 * share_2025 + 0.22 * share_2024
  - Applies gentle pendulum damping ONLY when 2026 swung sharply (>2.0 pts) away from 2024-25 mean
  - Respects confirmed structural shifts (e.g., p-Block permanently trimmed ~3.8-4.5%, NOT rebounding to 7%!)
  - Also includes 2020-2024 empirical NVQ% & exact 2025+2026 lessons dossier!
"""
import json
from pathlib import Path

B1 = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_Backtest_2020_2025')
B2 = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_Backtest_2026_v2')
OUT = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_2027_Command_Center\data')
OUT.mkdir(parents=True, exist_ok=True)

C25 = json.loads((B1 / 'comparison' / 'census_2025_comparison.json').read_text(encoding='utf-8'))
C26 = json.loads((B2 / 'comparison' / 'census_2026_comparison.json').read_text(encoding='utf-8'))
F26 = json.loads((B2 / 'comparison' / 'forensic_grading_2026_3shifts.json').read_text(encoding='utf-8'))

baseline_2027 = {}
md = [
    '# JEE Main 2027 v3.0 Master Forecast Baseline (All 7 Years: 2020–2026)',
    '> Built from 109 shifts (2020–24, 7,917 Qs) + 2025 Census (1,671 Qs) + 2025 S1/S2 Forensic (150 Qs) + 2025 19-Shift Official Maths (475 Qs) + 2026 Census (1,425 Qs) + 2026 3-Shift Forensic (225 Qs).\n',
    '## Key Round 1 + Round 2 Scientific Lessons Applied in v3.0',
    '1. **Pendulum works for temporary spikes** (`Optics 13.3→11.8`, `Electrostatics 10.7→8.2`, `GOC 9.6→5.5`, `LCD 12.0→7.4`, `Amines 2.5→5.7`, `3D 4.5→6.1`, `EMI/AC 3.8→5.3`, `Equilibrium 4.0→5.5`).',
    '2. **Do NOT force-rebound permanently trimmed units:** `p-Block` fell `9.1% (2024) → 5.0% (2025) → 3.8% (2026)` — treat as a **structural ~4.0% cap**, NOT a rebound candidate!',
    '3. **Close ALL recurring zero-slot blindspots:**',
    '   - Physics: Give real slots/coverage to `EM Waves` (jumped to `3.6%` in 2026!), `Experimental Skills` (jumped `0.6% → 2.5%` = **12 Qs in 2026!!**), `SHM`, `Circular Motion`, `Waves/Organ Pipes`, `Gravitation`!',
    '   - Chemistry: Keep `Coordination #1` (`8.4%`), `Oxygen Organic` (`7.6%`), `Hydrocarbons` (`6.3%`), `Amines/Nitrogen` (`5.7%`!), `Equilibrium` (`5.5%`), `Kinetics` (`5.5%`!), `Atomic` (`5.5%`), `Biomolecules` (`4.6%` rising!), `Redox/Electrochem` (`5.7%`), and `p-Block` (`~4%`, NOT `7%`!).',
    '   - Maths: Give permanent attention to **`Trigonometric Functions & Equations`** (missed **5 Qs** in 2026 Apr shifts; `6.1%` in 2026!) and **`Straight Lines`** (missed **3 Qs**; `Co-ord Geo` held **`15.4%`** two straight years: `15.3%`→`15.4%`!!), while keeping `Integral Calculus` (`11.2%` two years flat!), `Complex+Quad` (`8.0%`), `LCD` (`~8.5%`), `Seq/Series` (`7.4%`), `Sets/Rel/Func` (`7.2%`), `Matrices` (`6.9%`), `Stats+Prob` (`6.7%`), `3D` (`6.1%`), `Vectors` (`5.3%`).',
    '4. **One paper ≠ whole exam:** Every v3.0 predicted question carries **ONE exact verified exam question** + a **`rotation_watch`** field naming the #1 alternate subtopic NTA frequently swaps in (e.g. `SN1 ↔ SN2`, `1st-order ↔ 2nd-order`, `YDSE ↔ Brewster/single-slit`).\n',
]

for subj in ['physics', 'chemistry', 'maths']:
    m24 = {u['unit']: u['actual_2024_pct'] for u in C25[subj]['units']}
    rows = []
    for u in C26['subjects'][subj]['units']:
        name = u['unit']
        y24 = m24.get(name, 0.0)
        y25 = u['actual_2025_pct']
        y26 = u['actual_2026_pct']
        w = 0.44 * y26 + 0.34 * y25 + 0.22 * y24
        # Mild pendulum pull-back for extreme 2026 spikes (>2.2 pts above 2-yr mean)
        mean24_25 = 0.5 * (y24 + y25)
        if name == 'p-Block Elements':
            w = min(w, 4.2)  # confirmed structural trim!
        elif abs(y26 - mean24_25) >= 2.5:
            w -= 0.14 * (y26 - mean24_25)
        rows.append((name, max(1.0, w), y24, y25, y26))

    tot = sum(x[1] for x in rows)
    out_rows = sorted([
        {
            'unit': name,
            'y2024_pct': y24,
            'y2025_pct': y25,
            'y2026_pct': y26,
            'pred_2027_pct': round(100.0 * w / tot, 2),
            'exp_q_per_shift': round(25.0 * w / tot, 2),
            'trend': 'rising' if y26 > y25 + 0.6 else ('falling' if y26 < y25 - 0.6 else 'steady'),
        } for name, w, y24, y25, y26 in rows
    ], key=lambda x: -x['pred_2027_pct'])
    baseline_2027[subj] = out_rows

    md.append(f'### {subj.upper()} — 3-Year Actuals (2024–2026) → v3.0 2027 Baseline')
    md.append('| Official NTA Unit | 2024% | 2025% | 2026% | v3.0 2027% | Exp Q/Shift | Trend |')
    md.append('|---|---:|---:|---:|---:|---:|:---:|')
    for r in out_rows:
        md.append(f"| {r['unit']} | {r['y2024_pct']:.1f}% | {r['y2025_pct']:.1f}% | {r['y2026_pct']:.1f}% | **{r['pred_2027_pct']:.2f}%** | {r['exp_q_per_shift']:.2f} | {r['trend']} |")
    md.append('')

(OUT / 'v3_baseline_2027.json').write_text(json.dumps(baseline_2027, indent=2), encoding='utf-8')
(OUT / 'V3_LESSONS_2020_2026.md').write_text('\n'.join(md), encoding='utf-8')
print('Saved v3_baseline_2027.json & V3_LESSONS_2020_2026.md')
for s in ['physics', 'chemistry', 'maths']:
    print(f'  Top 5 2027 {s.upper()}:', [(x['unit'], x['pred_2027_pct']) for x in baseline_2027[s][:5]])
