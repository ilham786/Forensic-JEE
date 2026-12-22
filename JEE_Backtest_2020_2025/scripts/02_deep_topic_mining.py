"""
Stage 1B: Deep topic-level + MCQ vs NVQ + archetype forensic breakdown (2020-2024 ONLY).
"""
import json, re
from pathlib import Path
from collections import Counter, defaultdict

OUT = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_Backtest_2020_2025\analysis')
qs = json.loads((OUT / 'all_questions_2020_2024.json').read_text(encoding='utf-8'))
stats = json.loads((OUT / 'stats_2020_2024.json').read_text(encoding='utf-8'))

# 1. Generate full top-topics table per subject (including exact 2024 share and NVQ%)
for subj in ['physics', 'chemistry', 'maths']:
    sq = [q for q in qs if q['subject'] == subj]
    sq24 = [q for q in sq if q['year'] == 2024]
    by_topic = defaultdict(list)
    for q in sq:
        by_topic[(q['chapter'], q['topic'])].append(q)
    rows = []
    for (ch, tp), items in by_topic.items():
        y20 = sum(1 for x in items if x['year'] == 2020)
        y21 = sum(1 for x in items if x['year'] == 2021)
        y22 = sum(1 for x in items if x['year'] == 2022)
        y23 = sum(1 for x in items if x['year'] == 2023)
        y24 = sum(1 for x in items if x['year'] == 2024)
        sh24 = len(set(x['paper_id'] for x in items if x['year'] == 2024))
        sh_all = len(set(x['paper_id'] for x in items))
        nvq = sum(1 for x in items if x['question_type'] == 'integer')
        nvq24 = sum(1 for x in items if x['year'] == 2024 and x['question_type'] == 'integer')
        rows.append({
            'chapter': ch, 'topic': tp, 'total': len(items),
            'y2020': y20, 'y2021': y21, 'y2022': y22, 'y2023': y23, 'y2024': y24,
            'shifts_all': sh_all, 'shifts_2024': sh24,
            'nvq_pct_all': round(100*nvq/len(items), 1),
            'nvq_pct_2024': round(100*nvq24/y24, 1) if y24 else 0.0,
        })
    rows.sort(key=lambda r: (-r['y2024'], -r['total']))
    lines = [f'# {subj.upper()} Top 60 Exact Topics (2020–2024, ordered by 2024 frequency)\n']
    lines.append('| Chapter | Topic | Total | 20 | 21 | 22 | 23 | 24 | Pres(24/20) | NVQ%(All) | NVQ%(24) |')
    lines.append('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for r in rows[:60]:
        lines.append(f"| {r['chapter']} | {r['topic']} | {r['total']} | {r['y2020']} | {r['y2021']} | {r['y2022']} | {r['y2023']} | {r['y2024']} | {r['shifts_2024']}/20 | {r['nvq_pct_all']}% | {r['nvq_pct_2024']}% |")
    (OUT / f'topics_{subj}_2020_2024.md').write_text('\n'.join(lines), encoding='utf-8')
    (OUT / f'topics_{subj}_2020_2024.json').write_text(json.dumps(rows, indent=2), encoding='utf-8')

# 2. Check sample question stems for top 15 topics in 2024 per subject (pure 2020-2024!)
for subj in ['physics', 'chemistry', 'maths']:
    sq24 = [q for q in qs if q['subject'] == subj and q['year'] == 2024]
    c_top = Counter((q['chapter'], q['topic']) for q in sq24)
    lines = [f'# {subj.upper()} 2024 Recurring Question Stem Patterns (Top 25 Topics)\n']
    for (ch, tp), cnt in c_top.most_common(25):
        samples = [q for q in sq24 if q['chapter'] == ch and q['topic'] == tp][:2]
        lines.append(f'\n### `{ch}` → `{tp}` ({cnt} Qs in 2024)')
        for s in samples:
            txt = ' '.join((s['question'] or '').split())[:220]
            lines.append(f"- [{s['question_type']}] {txt}")
    (OUT / f'stems_{subj}_2024.md').write_text('\n'.join(lines), encoding='utf-8')

# 3. Also check 2024 deleted-syllabus check & pre-2024 vs 2024 shift changes
check_lines = ['# 2024 Syllabus Purge Empirical Check (2020-2023 vs 2024)\n']
for subj in ['physics', 'chemistry', 'maths']:
    check_lines.append(f'\n## {subj.upper()} — Biggest Drops & Surges (2020-23 Share vs 2024 Share)')
    cs = stats['subjects'][subj]
    deltas = sorted(cs, key=lambda c: c['share_2024_pct'] - c['share_2020_2023_pct'])
    check_lines.append('**Biggest Drops:**')
    for c in deltas[:8]:
        check_lines.append(f"- `{c['chapter']}`: {c['share_2020_2023_pct']}% → {c['share_2024_pct']}% (Δ = {c['share_2024_pct']-c['share_2020_2023_pct']:+.2f}%, 2024 Qs={c['per_yr']['2024']})")
    check_lines.append('**Biggest Surges:**')
    for c in deltas[-8:][::-1]:
        check_lines.append(f"- `{c['chapter']}`: {c['share_2020_2023_pct']}% → {c['share_2024_pct']}% (Δ = {c['share_2024_pct']-c['share_2020_2023_pct']:+.2f}%, 2024 Qs={c['per_yr']['2024']})")
(OUT / 'syllabus_purge_check.md').write_text('\n'.join(check_lines), encoding='utf-8')
print('Saved topic tables, stem samples, and syllabus purge check for all 3 subjects.')
