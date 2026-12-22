"""
Stage 1A: Complete empirical audit of all 109 downloaded JEE Main shift papers (2020-2024).
ZERO 2025 data touched. Produces clean JSON + readable CSV/MD summaries in analysis/.
"""
import json, re
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np

BASE = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_Backtest_2020_2025')
PAPERS = BASE / 'papers'
OUT = BASE / 'analysis'
OUT.mkdir(exist_ok=True)

YEARS = [2020, 2021, 2022, 2023, 2024]

all_qs = []
shift_meta = []

for yr in YEARS:
    files = sorted((PAPERS / str(yr)).glob('*.json'))
    for fp in files:
        rows = json.loads(fp.read_text(encoding='utf-8'))
        subj_c = Counter(r['subject'].strip().lower() for r in rows)
        qtype_c = Counter((r.get('question_type') or 'unknown').strip().lower() for r in rows)
        shift_meta.append({
            'year': yr,
            'paper_id': fp.stem,
            'total_q': len(rows),
            'physics': subj_c.get('physics', 0),
            'chemistry': subj_c.get('chemistry', 0),
            'maths': subj_c.get('maths', 0),
            'qtypes': dict(qtype_c),
        })
        for r in rows:
            all_qs.append({
                'year': yr,
                'paper_id': fp.stem,
                'question_id': r.get('question_id', ''),
                'subject': (r.get('subject') or '').strip().lower(),
                'chapter': (r.get('chapter') or 'unknown').strip().lower(),
                'topic': (r.get('topic') or 'unknown').strip().lower(),
                'question_type': (r.get('question_type') or 'unknown').strip().lower(),
                'question': r.get('question') or '',
                'options': r.get('options') or '',
                'answer': r.get('answer') or '',
                'correct_option': r.get('correct_option') or '',
                'explanation': r.get('explanation') or '',
            })

print(f'Total shifts (2020-2024): {len(shift_meta)}')
print(f'Total questions (2020-2024): {len(all_qs)}')

# Year summary
yr_shifts = Counter(s['year'] for s in shift_meta)
yr_summary = {}
for yr in YEARS:
    qs = [q for q in all_qs if q['year'] == yr]
    sc = Counter(q['subject'] for q in qs)
    qc = Counter(q['question_type'] for q in qs)
    yr_summary[yr] = {
        'shifts': yr_shifts[yr],
        'total_q': len(qs),
        'avg_q_per_shift': round(len(qs) / yr_shifts[yr], 2),
        'physics': sc.get('physics', 0),
        'chemistry': sc.get('chemistry', 0),
        'maths': sc.get('maths', 0),
        'avg_phy': round(sc.get('physics', 0) / yr_shifts[yr], 2),
        'avg_chm': round(sc.get('chemistry', 0) / yr_shifts[yr], 2),
        'avg_mth': round(sc.get('maths', 0) / yr_shifts[yr], 2),
        'qtypes': dict(qc),
    }
    print(f"  {yr}: {yr_shifts[yr]:2} shifts | {len(qs):4} Qs ({len(qs)/yr_shifts[yr]:.1f}/shift) | P={sc['physics']/yr_shifts[yr]:.1f} C={sc['chemistry']/yr_shifts[yr]:.1f} M={sc['maths']/yr_shifts[yr]:.1f} | types={dict(qc)}")

# Detailed Chapter & Topic stats per subject across years + shift presence
def analyze_subject(subj):
    sq = [q for q in all_qs if q['subject'] == subj]
    chapters = sorted(set(q['chapter'] for q in sq))
    chap_stats = []
    for ch in chapters:
        cq = [q for q in sq if q['chapter'] == ch]
        per_yr = {}
        per_yr_share = {}
        per_yr_per_shift = {}
        for yr in YEARS:
            yc = sum(1 for q in cq if q['year'] == yr)
            ys_tot = yr_summary[yr][subj]
            per_yr[str(yr)] = yc
            per_yr_share[str(yr)] = round(100.0 * yc / ys_tot, 2) if ys_tot else 0.0
            per_yr_per_shift[str(yr)] = round(yc / yr_summary[yr]['shifts'], 3)
        # Shift presence in 2024 vs 2020-2024
        sh_all = len(set(q['paper_id'] for q in cq))
        sh_2024 = len(set(q['paper_id'] for q in cq if q['year'] == 2024))
        # Per-shift distribution in 2024 and all years
        sh_counts_2024 = Counter(q['paper_id'] for q in cq if q['year'] == 2024)
        vals_2024 = [sh_counts_2024.get(s['paper_id'], 0) for s in shift_meta if s['year'] == 2024]
        # Question type mix
        qt = Counter(q['question_type'] for q in cq)
        # Linear slope on share % (2020-2024)
        xs = np.array([2020, 2021, 2022, 2023, 2024], dtype=float)
        ys = np.array([per_yr_share[str(y)] for y in YEARS], dtype=float)
        slope = float(np.polyfit(xs, ys, 1)[0])
        # Topic breakdown inside chapter
        top_c = Counter(q['topic'] for q in cq)
        top_2024 = Counter(q['topic'] for q in cq if q['year'] == 2024)
        topics_list = []
        for t, cnt in top_c.most_common():
            t_sh = len(set(q['paper_id'] for q in cq if q['topic'] == t))
            t_sh24 = len(set(q['paper_id'] for q in cq if q['topic'] == t and q['year'] == 2024))
            t_yr = {str(y): sum(1 for q in cq if q['topic'] == t and q['year'] == y) for y in YEARS}
            topics_list.append({
                'topic': t,
                'total': cnt,
                'y2024': top_2024.get(t, 0),
                'per_yr': t_yr,
                'shift_presence_all': t_sh,
                'shift_presence_2024': t_sh24,
            })
        chap_stats.append({
            'subject': subj,
            'chapter': ch,
            'total_2020_2024': len(cq),
            'share_2020_2024_pct': round(100.0 * len(cq) / len(sq), 2),
            'share_2020_2023_pct': round(100.0 * sum(per_yr[str(y)] for y in [2020,2021,2022,2023]) / sum(yr_summary[y][subj] for y in [2020,2021,2022,2023]), 2),
            'share_2024_pct': per_yr_share['2024'],
            'avg_q_per_shift_2020_2023': round(sum(per_yr[str(y)] for y in [2020,2021,2022,2023]) / sum(yr_summary[y]['shifts'] for y in [2020,2021,2022,2023]), 3),
            'avg_q_per_shift_2024': per_yr_per_shift['2024'],
            'std_2024': round(float(np.std(vals_2024)), 3),
            'per_yr': per_yr,
            'per_yr_share_pct': per_yr_share,
            'per_yr_per_shift': per_yr_per_shift,
            'shift_presence_all': f'{sh_all}/{len(shift_meta)}',
            'shift_presence_all_pct': round(100.0 * sh_all / len(shift_meta), 1),
            'shift_presence_2024': f'{sh_2024}/{yr_summary[2024]["shifts"]}',
            'shift_presence_2024_pct': round(100.0 * sh_2024 / yr_summary[2024]['shifts'], 1),
            'slope_pct_per_yr': round(slope, 3),
            'qtypes': dict(qt),
            'nvq_ratio_pct': round(100.0 * sum(v for k, v in qt.items() if 'num' in k or 'int' in k) / max(len(cq), 1), 1),
            'topics': topics_list,
        })
    chap_stats.sort(key=lambda x: (-x['share_2024_pct'], -x['total_2020_2024']))
    return chap_stats

stats = {
    'meta': {
        'total_shifts': len(shift_meta),
        'total_questions': len(all_qs),
        'years': yr_summary,
        'shifts': shift_meta,
    },
    'subjects': {
        s: analyze_subject(s) for s in ['physics', 'chemistry', 'maths']
    }
}

# Save master stats JSON
(OUT / 'stats_2020_2024.json').write_text(json.dumps(stats, indent=2, ensure_ascii=False), encoding='utf-8')
# Save compact question index (for fast pattern/keyword analysis)
(OUT / 'all_questions_2020_2024.json').write_text(json.dumps(all_qs, ensure_ascii=False), encoding='utf-8')

# Write readable Markdown digests per subject for deep inspection & subagents
for s in ['physics', 'chemistry', 'maths']:
    lines = [f'# {s.upper()} Chapter & Topic Forensic Table (2020–2024, {len(shift_meta)} shifts)\n']
    lines.append('| Chapter | Total | 2020 | 2021 | 2022 | 2023 | 2024 | Sh%20-23 | Sh%24 | AvgQ/S(24) | Pres(24) | NVQ% | Slope/yr | Top Topics (all / 2024) |')
    lines.append('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|')
    for c in stats['subjects'][s]:
        tt = '; '.join(f"{t['topic']} ({t['total']}/{t['y2024']})" for t in c['topics'][:4])
        lines.append(
            f"| {c['chapter']} | {c['total_2020_2024']} | {c['per_yr']['2020']} | {c['per_yr']['2021']} | "
            f"{c['per_yr']['2022']} | {c['per_yr']['2023']} | {c['per_yr']['2024']} | "
            f"{c['share_2020_2023_pct']}% | {c['share_2024_pct']}% | {c['avg_q_per_shift_2024']} | "
            f"{c['shift_presence_2024']} | {c['nvq_ratio_pct']}% | {c['slope_pct_per_yr']:+.2f} | {tt} |"
        )
    (OUT / f'table_{s}_2020_2024.md').write_text('\n'.join(lines), encoding='utf-8')

# List ALL 2020-2024 shifts neatly
slines = ['# All 109 Downloaded Shift Papers (2020–2024)\n', '| Year | Paper ID | Total | Phy | Chm | Mth | Question Types |', '|---:|---|---:|---:|---:|---:|---|']
for s in shift_meta:
    slines.append(f"| {s['year']} | {s['paper_id']} | {s['total_q']} | {s['physics']} | {s['chemistry']} | {s['maths']} | {s['qtypes']} |")
(OUT / 'shift_inventory_2020_2024.md').write_text('\n'.join(slines), encoding='utf-8')

print('\nSaved stats_2020_2024.json, table_*_2020_2024.md, shift_inventory_2020_2024.md')
for s in ['physics', 'chemistry', 'maths']:
    print(f'\n=== TOP 10 {s.upper()} CHAPTERS (by 2024 share) ===')
    for c in stats['subjects'][s][:10]:
        print(f"  {c['chapter']:42} tot={c['total_2020_2024']:3} | 20-23={c['share_2020_2023_pct']:5.2f}% -> 24={c['share_2024_pct']:5.2f}% | Q/s24={c['avg_q_per_shift_2024']:.2f} | pres24={c['shift_presence_2024']:5} | slope={c['slope_pct_per_yr']:+.2f}")
    zero24 = [c['chapter'] for c in stats['subjects'][s] if c['per_yr']['2024'] == 0]
    print(f'  DROPPED TO 0 IN 2024 ({len(zero24)}):', zero24)
