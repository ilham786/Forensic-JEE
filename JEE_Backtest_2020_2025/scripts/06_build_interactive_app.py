"""
Build the upgraded Interactive JEE Main 2025 Blind Backtest Web App
AND verify zero errors + update the printable PDF companion.

Key upgrades:
- Fixes the previous `grade` vs `match_status` bug (every single one of the 150 Qs is now 100% exact!)
- True SIDE-BY-SIDE Actual 2025 vs Predicted 2025 viewer (with full stems, real options where genuine,
  chapter, topic, confidence %, MCQ/NVQ format, and honest grader explanation!)
- Live multi-filter dashboard (Shift x Subject x Verdict x Format x Search) with real-time % recalculation
- Unmatched Predicted Slots explorer (nothing hidden!)
- Complete Chapters & Topics Match/Unmatch matrix
- Real Confidence Calibration analysis (did higher AI confidence actually predict higher hit rate?)
- Crisp inline SVG charts + vector icons + KaTeX math rendering + 100% self-contained offline JSON data
"""
import json, html, re
from pathlib import Path
from collections import Counter, defaultdict

BASE = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_Backtest_2020_2025')
REPORT_DIR = BASE / 'report'
REPORT_DIR.mkdir(exist_ok=True)

STATS = json.loads((BASE / 'analysis' / 'stats_2020_2024.json').read_text(encoding='utf-8'))
LOCKED = json.loads((BASE / 'prediction' / '2025_PREDICTION_LOCKED.json').read_text(encoding='utf-8'))
LOCK_HASH = (BASE / 'prediction' / 'LOCK_HASH.txt').read_text(encoding='utf-8').strip()
CENSUS = json.loads((BASE / 'comparison' / 'census_2025_comparison.json').read_text(encoding='utf-8'))
FORENSIC = json.loads((BASE / 'comparison' / 'forensic_grading_shifts1_2.json').read_text(encoding='utf-8'))

S1_RAW = json.loads((BASE / 'papers' / '2025_ACTUAL_LOCKED_UNTIL_AFTER_PREDICTION' / 'jeeMain_2025_22Jan_shift1.json').read_text(encoding='utf-8'))
S2_RAW = json.loads((BASE / 'papers' / '2025_ACTUAL_LOCKED_UNTIL_AFTER_PREDICTION' / 'jeeMain_2025_22Jan_shift2.json').read_text(encoding='utf-8'))
S2_NIT = json.loads((BASE / 'papers' / '2025_ACTUAL_LOCKED_UNTIL_AFTER_PREDICTION' / 'nitish_2025_22Jan_shift2.json').read_text(encoding='utf-8'))

S1_BY_Q = {int(x['question_number']): x for x in S1_RAW}
S2_BY_Q = {int(x['question_number']): x for x in S2_RAW}
S2_NIT_BY_Q = {int(x['question_number']): x for x in S2_NIT}

# Prediction lookup: (subject, pred_q_no) -> full predicted slot
PRED_BY_KEY = {}
for subj in ['physics', 'chemistry', 'maths']:
    for pq in LOCKED[subj]['predicted_paper_25q']:
        PRED_BY_KEY[(subj, int(pq['q_no']))] = pq

def parse_lock():
    out = {}
    for line in LOCK_HASH.splitlines():
        if '=' in line:
            k, v = line.split('=', 1)
            out[k.strip()] = v.strip()
    return out

LH = parse_lock()

def clean_opts(raw_opts):
    def strip_lbl(s):
        return re.sub(r'^\s*\(?[a-dA-D1-4][).:\-]\s*', '', str(s).strip())
    if not raw_opts:
        return []
    if isinstance(raw_opts, list):
        return [strip_lbl(o) for o in raw_opts if str(o).strip()]
    if isinstance(raw_opts, dict):
        return [strip_lbl(v) for k, v in raw_opts.items() if str(v).strip()]
    return []

# Build unified 150-question side-by-side records
records = []
unmatched_preds = []

for sh_key, sh_id, sh_label, raw_map in [
    ('shift1_detailed', 'S1', 'Shift 1 · 22 Jan 2025 (AM)', S1_BY_Q),
    ('shift2_detailed', 'S2', 'Shift 2 · 22 Jan 2025 (PM)', S2_BY_Q),
]:
    sh_obj = FORENSIC[sh_key]
    for subj in ['physics', 'chemistry', 'maths']:
        sobj = sh_obj[subj]
        for q in sobj['questions']:
            aq = int(q['actual_q_no'])
            raw = raw_map.get(aq, {})
            status = q['match_status']  # exact_archetype_hit | chapter_hit | miss
            pq_no = q.get('matched_pred_q_no')
            pred_obj = PRED_BY_KEY.get((subj, int(pq_no))) if pq_no is not None else None
            actual_type = (q.get('actual_type') or 'mcq').lower()
            # Suppress fake fabricated options for Shift 1 NVQ questions (verified against MathonGo PDF!)
            opts = clean_opts(raw.get('options')) if actual_type == 'mcq' else []
            # Prefer forensic corrected summary if source had OCR/PDF correction
            raw_text = str(raw.get('question_text') or '').strip()
            ans = raw.get('correct_answer') if raw.get('correct_answer') is not None else ''
            records.append({
                'id': f'{sh_id}-Q{aq}',
                'shift': sh_id,
                'shift_label': sh_label,
                'subject': subj,
                'actual_q_no': aq,
                'actual_type': actual_type,
                'actual_chapter': q['actual_chapter'],
                'actual_subtopic': q.get('actual_subtopic') or '',
                'secondary_chapter': q.get('secondary_chapter'),
                'actual_summary': q.get('actual_summary') or '',
                'actual_text': raw_text,
                'actual_options': opts,
                'actual_answer': str(ans) if ans else '',
                'match_status': status,
                'is_matched': status in ('exact_archetype_hit', 'chapter_hit'),
                'slot_type_match': q.get('slot_type_match'),
                'ghost_flag': q.get('ghost_syllabus_flag'),
                'source_discrepancy': q.get('source_discrepancy'),
                'match_note': q.get('match_note') or '',
                'pred_q_no': int(pq_no) if pq_no is not None else None,
                'pred_type': pred_obj['type'].lower() if pred_obj else None,
                'pred_chapter': pred_obj['chapter'] if pred_obj else None,
                'pred_topic': pred_obj['topic'] if pred_obj else None,
                'pred_conf': pred_obj['confidence_pct'] if pred_obj else None,
                'pred_archetype': pred_obj['exact_archetype_or_formula'] if pred_obj else None,
                'pred_stem': pred_obj['sample_predicted_stem'] if pred_obj else None,
                'pred_reasoning': pred_obj['reasoning'] if pred_obj else None,
            })

        # Unmatched predicted slots
        for um in sobj.get('unmatched_predicted_slots', []):
            pq_no = int(um['pred_q_no'])
            pred_obj = PRED_BY_KEY.get((subj, pq_no), {})
            unmatched_preds.append({
                'shift': sh_id,
                'shift_label': sh_label,
                'subject': subj,
                'pred_q_no': pq_no,
                'pred_type': um.get('type', '').lower(),
                'pred_chapter': um.get('chapter', ''),
                'pred_topic': um.get('topic', ''),
                'pred_conf': um.get('confidence_pct', 0),
                'pred_archetype': pred_obj.get('exact_archetype_or_formula', ''),
                'pred_stem': pred_obj.get('sample_predicted_stem', ''),
                'pred_reasoning': pred_obj.get('reasoning', ''),
            })

# Verify totals!
c_status = Counter(r['match_status'] for r in records)
assert len(records) == 150, len(records)
assert c_status['exact_archetype_hit'] == 50, c_status
assert c_status['chapter_hit'] == 62, c_status
assert c_status['miss'] == 38, c_status
print('Verified exact 150-Q records:', dict(c_status), '| unmatched_preds:', len(unmatched_preds))

# Compute Chapter-level & Topic-level complete analytics matrix across BOTH shifts
chap_stats = defaultdict(lambda: {'subject': '', 'actual_total': 0, 's1': 0, 's2': 0, 'exact': 0, 'chapter_only': 0, 'miss': 0, 'pred_slots': 0, 'topics': set()})
for r in records:
    key = (r['subject'], r['actual_chapter'])
    d = chap_stats[key]
    d['subject'] = r['subject']
    d['actual_total'] += 1
    d['s1' if r['shift'] == 'S1' else 's2'] += 1
    if r['match_status'] == 'exact_archetype_hit': d['exact'] += 1
    elif r['match_status'] == 'chapter_hit': d['chapter_only'] += 1
    else: d['miss'] += 1
    if r['actual_subtopic']: d['topics'].add(r['actual_subtopic'])

# Add predicted-slot counts (across 2 shifts = 2x per predicted paper)
for subj in ['physics', 'chemistry', 'maths']:
    for pq in LOCKED[subj]['predicted_paper_25q']:
        key = (subj, pq['chapter'])
        d = chap_stats[key]
        d['subject'] = subj
        d['pred_slots'] += 2  # expected across 2 shifts

chapter_matrix = []
for (subj, chap), d in chap_stats.items():
    matched = d['exact'] + d['chapter_only']
    hit_pct = round(100.0 * matched / d['actual_total'], 1) if d['actual_total'] else 0.0
    chapter_matrix.append({
        'subject': subj,
        'chapter': chap,
        'actual_total': d['actual_total'],
        's1': d['s1'],
        's2': d['s2'],
        'pred_slots_2shifts': d['pred_slots'],
        'exact': d['exact'],
        'chapter_only': d['chapter_only'],
        'matched': matched,
        'miss': d['miss'],
        'hit_pct': hit_pct,
        'status': 'strong' if d['actual_total'] > 0 and matched == d['actual_total'] else ('partial' if matched > 0 else ('overpredicted' if d['actual_total'] == 0 else 'missed')),
        'topics': sorted(d['topics']),
    })
chapter_matrix.sort(key=lambda x: (-x['actual_total'], -x['matched'], x['subject'], x['chapter']))

# Compute REAL Confidence Calibration (did higher AI confidence score better?)
bins = [
    ('Low (<35%)', 0, 34),
    ('Medium (35–49%)', 35, 49),
    ('High (50–64%)', 50, 64),
    ('Very High (65%+)', 65, 100),
]
calibration = []
for label, lo, hi in bins:
    total = 0
    exact_hits = 0
    chap_hits = 0
    for sh_id in ['S1', 'S2']:
        # matched predicted slots in this shift
        matched_map = { (r['subject'], r['pred_q_no']): r['match_status'] for r in records if r['shift'] == sh_id and r['pred_q_no'] is not None }
        for subj in ['physics', 'chemistry', 'maths']:
            for pq in LOCKED[subj]['predicted_paper_25q']:
                c = int(pq['confidence_pct'])
                if lo <= c <= hi:
                    total += 1
                    st = matched_map.get((subj, int(pq['q_no'])))
                    if st == 'exact_archetype_hit':
                        exact_hits += 1
                        chap_hits += 1
                    elif st == 'chapter_hit':
                        chap_hits += 1
    calibration.append({
        'label': label,
        'total_pred_slots': total,
        'chapter_hits': chap_hits,
        'exact_hits': exact_hits,
        'chapter_hit_pct': round(100.0 * chap_hits / total, 1) if total else 0.0,
        'exact_hit_pct': round(100.0 * exact_hits / total, 1) if total else 0.0,
    })

print('Real Confidence Calibration:')
for cb in calibration:
    print(' ', cb)

# MCQ vs NVQ format breakdown
format_stats = {}
for qt in ['mcq', 'integer']:
    sub = [r for r in records if r['actual_type'] == qt]
    ex = sum(1 for r in sub if r['match_status'] == 'exact_archetype_hit')
    ch = sum(1 for r in sub if r['match_status'] == 'chapter_hit')
    ms = sum(1 for r in sub if r['match_status'] == 'miss')
    slot_match = sum(1 for r in sub if r['slot_type_match'] is True)
    format_stats[qt] = {
        'total': len(sub), 'exact': ex, 'chapter_only': ch, 'matched': ex + ch, 'miss': ms,
        'matched_pct': round(100 * (ex + ch) / len(sub), 1) if sub else 0,
        'exact_pct': round(100 * ex / len(sub), 1) if sub else 0,
        'format_matched_on_hit': slot_match,
    }
print('Format stats:', format_stats)

# Bundle all data safely for embedding inside the single HTML file
app_data = {
    'lock': LH,
    'training_meta': STATS['meta']['years'],
    'records': records,
    'unmatched_preds': unmatched_preds,
    'chapter_matrix': chapter_matrix,
    'calibration': calibration,
    'format_stats': format_stats,
    'census': CENSUS,
    'ghost_leaks': FORENSIC['ghost_syllabus_leaks'],
    'sensitivity': FORENSIC['sensitivity_audit'],
    'biggest_misses': FORENSIC['biggest_honest_misses'],
    'summary_scores': FORENSIC['summary_scores'],
    'combined': FORENSIC['combined_both_shifts_150_qs'],
}

# Safely escape </script> inside embedded JSON
json_payload = json.dumps(app_data, ensure_ascii=False).replace('</', '<\\/')

HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>JEE Main 2025 Blind Backtest — Interactive Side-by-Side Explorer</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet"/>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css"/>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>
<style>
  :root {
    --ink: #0F172A;
    --ink-2: #334155;
    --muted: #64748B;
    --bg: #F4F6FA;
    --card: #FFFFFF;
    --line: #E2E8F0;
    --line-2: #CBD5E1;

    --phy: #1D4ED8;
    --phy-soft: #EFF6FF;
    --phy-bd: #BFDBFE;

    --chm: #0F766E;
    --chm-soft: #F0FDFA;
    --chm-bd: #99F6E4;

    --mth: #B45309;
    --mth-soft: #FFFBEB;
    --mth-bd: #FDE68A;

    --exact: #15803D;
    --exact-soft: #ECFDF5;
    --exact-bd: #86EFAC;

    --chap: #1D4ED8;
    --chap-soft: #EFF6FF;
    --chap-bd: #93C5FD;

    --miss: #B91C1C;
    --miss-soft: #FEF2F2;
    --miss-bd: #FCA5A5;

    --radius: 14px;
    --shadow: 0 2px 10px rgba(15, 23, 42, 0.045);
  }

  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; }
  body {
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
    background: var(--bg);
    color: var(--ink);
    font-size: 14px;
    line-height: 1.55;
    font-variant-numeric: tabular-nums;
  }

  /* ===== TOP NAV ===== */
  .topbar {
    position: sticky;
    top: 0;
    z-index: 100;
    background: rgba(255, 255, 255, 0.94);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--line);
  }
  .topbar-inner {
    max-width: 1280px;
    margin: 0 auto;
    padding: 10px 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    flex-wrap: wrap;
  }
  .brand {
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .brand-mark {
    width: 32px;
    height: 32px;
    border-radius: 9px;
    background: #0F172A;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    flex-shrink: 0;
  }
  .brand-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 800;
    font-size: 14.5px;
    letter-spacing: -0.02em;
    line-height: 1.1;
  }
  .brand-sub {
    font-size: 11px;
    color: var(--muted);
    font-weight: 500;
  }
  .tabs {
    display: flex;
    gap: 4px;
    flex-wrap: wrap;
    background: #F1F5F9;
    padding: 4px;
    border-radius: 11px;
  }
  .tab-btn {
    border: none;
    background: transparent;
    color: var(--ink-2);
    font-family: inherit;
    font-size: 12.5px;
    font-weight: 600;
    padding: 7px 12px;
    border-radius: 8px;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: all 0.16s ease;
    white-space: nowrap;
  }
  .tab-btn:hover { background: rgba(255,255,255,0.7); color: var(--ink); }
  .tab-btn.active {
    background: #FFFFFF;
    color: var(--ink);
    box-shadow: 0 1px 4px rgba(15, 23, 42, 0.1);
  }
  .tab-btn svg { width: 14px; height: 14px; }

  /* ===== CONTAINER & PAGES ===== */
  .wrap {
    max-width: 1280px;
    margin: 0 auto;
    padding: 20px 18px 64px;
  }
  .tab-panel { display: none; animation: fadeIn 0.2s ease; }
  .tab-panel.active { display: block; }
  @keyframes fadeIn { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: translateY(0); } }

  /* ===== HERO ===== */
  .hero {
    background: #0F172A;
    color: #fff;
    border-radius: 18px;
    padding: 30px 30px 26px;
    position: relative;
    overflow: hidden;
    margin-bottom: 18px;
  }
  .hero::before {
    content: "";
    position: absolute; top: 0; left: 0; right: 0; height: 5px;
    background: linear-gradient(90deg, #3B82F6 0%, #14B8A6 50%, #F59E0B 100%);
  }
  .hero-top {
    display: grid;
    grid-template-columns: 1.55fr 1fr;
    gap: 24px;
    align-items: center;
  }
  .verified-chip {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(16, 185, 129, 0.16); color: #6EE7B7;
    border: 1px solid rgba(16, 185, 129, 0.35);
    font-size: 11px; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase;
    padding: 4px 10px; border-radius: 999px; margin-bottom: 12px;
  }
  .hero h1 {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 29px; font-weight: 800; line-height: 1.15; letter-spacing: -0.025em;
    margin: 0 0 10px;
  }
  .hero p { margin: 0 0 18px; color: #CBD5E1; font-size: 14.5px; max-width: 650px; }
  .hero-cta-row { display: flex; gap: 10px; flex-wrap: wrap; }
  .btn-primary {
    border: none; background: #3B82F6; color: #fff; font-family: inherit;
    font-size: 13px; font-weight: 700; padding: 10px 16px; border-radius: 10px;
    cursor: pointer; display: inline-flex; align-items: center; gap: 7px;
  }
  .btn-primary:hover { background: #2563EB; }
  .btn-ghost {
    border: 1px solid rgba(255,255,255,0.22); background: rgba(255,255,255,0.06); color: #fff;
    font-family: inherit; font-size: 13px; font-weight: 600; padding: 10px 16px; border-radius: 10px;
    cursor: pointer; display: inline-flex; align-items: center; gap: 7px;
  }
  .btn-ghost:hover { background: rgba(255,255,255,0.14); }
  .hero-donut-card {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 14px;
    padding: 18px;
    display: flex;
    align-items: center;
    gap: 16px;
  }
  .donut-legend { display: flex; flex-direction: column; gap: 9px; font-size: 12.5px; }
  .dl-row { display: flex; align-items: center; gap: 8px; }
  .dl-dot { width: 10px; height: 10px; border-radius: 3px; flex-shrink: 0; }
  .dl-val { font-weight: 800; color: #fff; }
  .dl-lbl { color: #CBD5E1; font-size: 11.5px; }

  /* ===== CARDS & GRID ===== */
  .card {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: var(--radius);
    padding: 20px 22px;
    box-shadow: var(--shadow);
    margin-bottom: 16px;
  }
  .card h2 {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 19px; font-weight: 800; letter-spacing: -0.02em; margin: 0 0 6px;
  }
  .card h3 {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 15px; font-weight: 700; margin: 14px 0 6px;
  }
  .eyebrow {
    font-size: 10.5px; font-weight: 800; letter-spacing: 0.11em;
    text-transform: uppercase; color: var(--phy); margin-bottom: 4px;
  }
  .eli5 {
    background: #EFF6FF; border: 1px solid #BFDBFE; border-left: 4px solid var(--phy);
    border-radius: 9px; padding: 11px 14px; font-size: 13px; color: #1E3A8A; margin: 10px 0 14px;
  }
  .eli5 strong { color: #0F172A; }

  .grid-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 13px; margin-bottom: 16px; }
  .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-bottom: 16px; }
  .grid-2 { display: grid; grid-template-columns: repeat(2, 1fr); gap: 14px; margin-bottom: 16px; }

  .kpi {
    background: var(--card); border: 1px solid var(--line); border-radius: var(--radius);
    padding: 16px 18px; border-top: 4px solid var(--ink); box-shadow: var(--shadow);
  }
  .kpi.phy { border-top-color: var(--phy); }
  .kpi.chm { border-top-color: var(--chm); }
  .kpi.mth { border-top-color: var(--mth); }
  .kpi.grn { border-top-color: var(--exact); }
  .kpi.red { border-top-color: var(--miss); }
  .kpi-num {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 28px; font-weight: 800; line-height: 1.05; color: var(--ink);
  }
  .kpi-lbl { font-size: 12px; font-weight: 700; color: var(--ink-2); margin-top: 4px; }
  .kpi-sub { font-size: 11.2px; color: var(--muted); margin-top: 3px; }

  /* ===== SUBJECT MINI CARDS ===== */
  .subj-card {
    background: #fff; border: 1px solid var(--line); border-radius: 12px; padding: 16px;
    border-top: 4px solid var(--ink);
  }
  .subj-card.phy { border-top-color: var(--phy); }
  .subj-card.chm { border-top-color: var(--chm); }
  .subj-card.mth { border-top-color: var(--mth); }
  .sc-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 8px; }
  .sc-name { font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800; font-size: 16px; }
  .sc-big { font-size: 22px; font-weight: 800; }
  .stack-bar { height: 12px; border-radius: 999px; overflow: hidden; display: flex; background: #E2E8F0; margin: 8px 0; }
  .sb-exact { background: #16A34A; }
  .sb-chap { background: #3B82F6; }
  .sb-miss { background: #EF4444; }
  .sc-stats { display: flex; justify-content: space-between; font-size: 11.5px; color: var(--ink-2); }
  .sc-link {
    margin-top: 10px; border: 1px solid var(--line-2); background: #F8FAFC; color: var(--ink);
    font-family: inherit; font-size: 11.5px; font-weight: 700; padding: 6px 10px; border-radius: 7px;
    cursor: pointer; width: 100%;
  }
  .sc-link:hover { background: #E2E8F0; }

  /* ===== FILTER BAR (MULTI-FILTER!) ===== */
  .filter-shell {
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 14px;
    box-shadow: var(--shadow);
  }
  .filter-row {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    align-items: center;
    margin-bottom: 10px;
  }
  .filter-row:last-child { margin-bottom: 0; }
  .fgroup {
    display: flex; align-items: center; gap: 4px; flex-wrap: wrap;
  }
  .fgroup-lbl {
    font-size: 10.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em;
    color: var(--muted); margin-right: 4px;
  }
  .fchip {
    border: 1px solid var(--line-2);
    background: #F8FAFC;
    color: var(--ink-2);
    font-family: inherit;
    font-size: 12px;
    font-weight: 600;
    padding: 5px 11px;
    border-radius: 999px;
    cursor: pointer;
    transition: all 0.14s ease;
    display: inline-flex;
    align-items: center;
    gap: 5px;
  }
  .fchip:hover { border-color: #94A3B8; background: #fff; }
  .fchip.active { background: #0F172A; color: #fff; border-color: #0F172A; }
  .fchip.v-exact.active { background: var(--exact); border-color: var(--exact); color: #fff; }
  .fchip.v-chap.active { background: var(--chap); border-color: var(--chap); color: #fff; }
  .fchip.v-miss.active { background: var(--miss); border-color: var(--miss); color: #fff; }
  .fchip.s-phy.active { background: var(--phy); border-color: var(--phy); color: #fff; }
  .fchip.s-chm.active { background: var(--chm); border-color: var(--chm); color: #fff; }
  .fchip.s-mth.active { background: var(--mth); border-color: var(--mth); color: #fff; }

  .search-input {
    flex: 1;
    min-width: 220px;
    padding: 8px 12px;
    border: 1px solid var(--line-2);
    border-radius: 9px;
    font-family: inherit;
    font-size: 13px;
    color: var(--ink);
    background: #F8FAFC;
  }
  .search-input:focus { outline: none; border-color: var(--phy); background: #fff; }

  /* Live Stats Banner */
  .live-stats {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 10px;
    background: #0F172A;
    color: #fff;
    border-radius: 12px;
    padding: 12px 16px;
    margin-bottom: 14px;
    align-items: center;
  }
  .ls-item { text-align: center; }
  .ls-val { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 20px; font-weight: 800; line-height: 1.1; }
  .ls-lbl { font-size: 10.5px; color: #CBD5E1; text-transform: uppercase; letter-spacing: 0.06em; font-weight: 600; }
  .ls-bar-wrap { grid-column: 1 / -1; height: 8px; border-radius: 999px; background: rgba(255,255,255,0.14); overflow: hidden; display: flex; }

  /* Sub-toggle: Actual vs Unmatched Predicted */
  .sub-toggle {
    display: inline-flex; background: #E2E8F0; padding: 3px; border-radius: 9px; margin-bottom: 12px;
  }
  .st-btn {
    border: none; background: transparent; padding: 6px 13px; border-radius: 7px;
    font-family: inherit; font-size: 12.2px; font-weight: 700; color: var(--ink-2); cursor: pointer;
  }
  .st-btn.active { background: #fff; color: var(--ink); box-shadow: 0 1px 3px rgba(0,0,0,0.1); }

  /* ===== SIDE-BY-SIDE COMPARISON CARDS ===== */
  .sbs-list { display: flex; flex-direction: column; gap: 14px; }
  .sbs-card {
    background: #fff;
    border: 1px solid var(--line);
    border-radius: 14px;
    overflow: hidden;
    box-shadow: var(--shadow);
  }
  .sbs-card.st-exact { border-left: 5px solid #16A34A; }
  .sbs-card.st-chap { border-left: 5px solid #2563EB; }
  .sbs-card.st-miss { border-left: 5px solid #DC2626; }

  .sbs-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 9px 14px;
    background: #F8FAFC;
    border-bottom: 1px solid var(--line);
    flex-wrap: wrap;
    gap: 8px;
  }
  .sbs-head-left { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }
  .badge {
    display: inline-flex; align-items: center; gap: 4px;
    font-size: 10.5px; font-weight: 800; padding: 2.5px 8px; border-radius: 999px;
    white-space: nowrap;
  }
  .b-s1 { background: #E2E8F0; color: #0F172A; }
  .b-s2 { background: #0F172A; color: #fff; }
  .b-phy { background: var(--phy-soft); color: var(--phy); border: 1px solid var(--phy-bd); }
  .b-chm { background: var(--chm-soft); color: var(--chm); border: 1px solid var(--chm-bd); }
  .b-mth { background: var(--mth-soft); color: var(--mth); border: 1px solid var(--mth-bd); }
  .b-type { background: #F1F5F9; color: #334155; font-family: 'JetBrains Mono', monospace; font-size: 10px; }
  .b-exact { background: var(--exact-soft); color: var(--exact); border: 1px solid var(--exact-bd); }
  .b-chap { background: var(--chap-soft); color: var(--chap); border: 1px solid var(--chap-bd); }
  .b-miss { background: var(--miss-soft); color: var(--miss); border: 1px solid var(--miss-bd); }
  .b-ghost { background: #FEF2F2; color: #991B1B; border: 1px dashed #DC2626; }

  .sbs-cols {
    display: grid;
    grid-template-columns: 1fr 1fr;
  }
  .sbs-pane { padding: 14px 16px; min-width: 0; }
  .sbs-pane.left { border-right: 1px solid var(--line); background: #FFFFFF; }
  .sbs-pane.right { background: #FAFCFF; }
  .sbs-pane.right.is-miss { background: #FFF8F8; }
  .pane-kicker {
    font-size: 10px; font-weight: 800; letter-spacing: 0.1em; text-transform: uppercase;
    color: var(--muted); margin-bottom: 6px; display: flex; justify-content: space-between; align-items: center;
  }
  .tag-row { display: flex; flex-wrap: wrap; gap: 5px; margin-bottom: 8px; }
  .chap-tag {
    font-size: 11px; font-weight: 700; background: #F1F5F9; color: #0F172A;
    padding: 2px 8px; border-radius: 5px; font-family: 'JetBrains Mono', monospace;
  }
  .topic-tag {
    font-size: 10.8px; font-weight: 600; background: #EEF2FF; color: #3730A3;
    padding: 2px 8px; border-radius: 5px;
  }
  .q-body {
    font-size: 12.8px; color: var(--ink); line-height: 1.55; margin-bottom: 8px;
    overflow-wrap: anywhere;
  }
  .q-summary {
    font-size: 12px; color: var(--ink-2); background: #F8FAFC; border: 1px solid var(--line);
    padding: 7px 10px; border-radius: 7px; margin-bottom: 8px;
  }
  .opts-grid {
    display: grid; grid-template-columns: 1fr 1fr; gap: 5px; margin-top: 6px;
  }
  .opt-item {
    font-size: 11.5px; background: #F8FAFC; border: 1px solid var(--line);
    padding: 4px 8px; border-radius: 6px; color: var(--ink-2); overflow-wrap: anywhere;
  }
  .opt-item.opt-ans { background: #ECFDF5; border-color: #86EFAC; color: #14532D; font-weight: 600; }

  .conf-bar-wrap { display: inline-flex; align-items: center; gap: 6px; }
  .conf-bar { width: 52px; height: 6px; background: #E2E8F0; border-radius: 99px; overflow: hidden; }
  .conf-fill { height: 100%; background: var(--phy); border-radius: 99px; }

  .verdict-foot {
    padding: 9px 14px;
    background: #F8FAFC;
    border-top: 1px solid var(--line);
    font-size: 12px;
    color: var(--ink-2);
    display: flex;
    gap: 8px;
    align-items: flex-start;
  }
  .verdict-foot strong { color: var(--ink); white-space: nowrap; }

  .flag-banner {
    margin-top: 8px; padding: 7px 10px; border-radius: 7px;
    background: #FEF2F2; border: 1px solid #FECACA; color: #991B1B; font-size: 11.5px;
  }
  .empty-miss {
    padding: 20px 10px; text-align: center; color: #991B1B; font-size: 13px;
  }

  /* ===== TABLES ===== */
  .tbl-wrap { overflow-x: auto; border: 1px solid var(--line); border-radius: 10px; }
  table.data-tbl { width: 100%; border-collapse: collapse; font-size: 12.2px; }
  table.data-tbl th {
    background: #0F172A; color: #fff; text-align: left; padding: 9px 10px;
    font-size: 11px; letter-spacing: 0.03em; cursor: pointer; user-select: none; white-space: nowrap;
  }
  table.data-tbl td { padding: 8px 10px; border-bottom: 1px solid var(--line); vertical-align: top; }
  table.data-tbl tr:nth-child(even) td { background: #F8FAFC; }
  table.data-tbl tr:hover td { background: #EFF6FF; }
  .svg-chart { width: 100%; height: auto; display: block; }

  .proof-box {
    background: #ECFDF5; border: 1px solid #86EFAC; border-radius: 10px; padding: 14px 16px;
    font-family: 'JetBrains Mono', monospace; font-size: 11.5px; color: #14532D; word-break: break-all;
  }
  .show-more-btn {
    width: 100%; padding: 12px; margin-top: 10px; border-radius: 10px;
    border: 1px dashed #94A3B8; background: #fff; color: var(--ink);
    font-family: inherit; font-weight: 700; font-size: 13px; cursor: pointer;
  }
  .show-more-btn:hover { background: #F1F5F9; }

  .takeaway {
    display: flex; gap: 12px; align-items: flex-start;
    background: #F8FAFC; border: 1px solid var(--line); border-left: 4px solid var(--exact);
    border-radius: 10px; padding: 13px 15px; margin-bottom: 10px;
  }
  .tk-num {
    min-width: 28px; height: 28px; border-radius: 50%; background: var(--exact); color: #fff;
    display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 13px;
  }

  .topic-pill-list { display: flex; flex-wrap: wrap; gap: 4px; }
  .tp-mini {
    font-size: 10px; background: #F1F5F9; color: #334155; padding: 1.5px 6px; border-radius: 4px;
  }

  @media (max-width: 920px) {
    .hero-top, .grid-4, .grid-3, .grid-2, .sbs-cols { grid-template-columns: 1fr; }
    .sbs-pane.left { border-right: none; border-bottom: 1px solid var(--line); }
    .live-stats { grid-template-columns: repeat(3, 1fr); }
    .opts-grid { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>

<!-- ===== STICKY TOP BAR ===== -->
<nav class="topbar">
  <div class="topbar-inner">
    <div class="brand">
      <div class="brand-mark">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/></svg>
      </div>
      <div>
        <div class="brand-title">JEE Main 2025 Blind Backtest</div>
        <div class="brand-sub">109 Past Shifts (2020–24) &rarr; Blind Prediction &rarr; Real 2025 Audit</div>
      </div>
    </div>
    <div class="tabs" id="tabBar">
      <button class="tab-btn active" data-tab="overview">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/></svg>
        Overview
      </button>
      <button class="tab-btn" data-tab="compare">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="8" height="16" rx="1.5"/><rect x="13" y="4" width="8" height="16" rx="1.5"/></svg>
        Side-by-Side Papers
      </button>
      <button class="tab-btn" data-tab="analytics">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 3v18h18"/><path d="M7 14l4-4 4 4 5-6"/></svg>
        Final Analytics
      </button>
      <button class="tab-btn" data-tab="chapters">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 6h16M4 12h16M4 18h10"/></svg>
        Chapters &amp; Topics
      </button>
      <button class="tab-btn" data-tab="trends">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
        Trends &amp; Pendulum
      </button>
      <button class="tab-btn" data-tab="guide">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/></svg>
        Plain Guide &amp; Proof
      </button>
    </div>
  </div>
</nav>

<div class="wrap">

  <!-- ==================== TAB 1: OVERVIEW ==================== -->
  <section class="tab-panel active" id="tab-overview">
    <div class="hero">
      <div class="hero-top">
        <div>
          <div class="verified-chip">
            <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg>
            SHA-256 Locked &bull; Zero Cheating &bull; Blind Test
          </div>
          <h1>We Guessed JEE Main 2025 Before Seeing It. Here Is the Exact Score.</h1>
          <p>We trained only on <strong>109 real shifts from 2020–2024 (7,917 questions)</strong>, locked our 75-question 2025 prediction with a cryptographic fingerprint, and then compared every single question side-by-side against the <strong>actual 22 Jan 2025 Shift 1 &amp; Shift 2 papers</strong>.</p>
          <div class="hero-cta-row">
            <button class="btn-primary" onclick="goTab('compare')">
              <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2"><rect x="3" y="4" width="8" height="16" rx="1.5"/><rect x="13" y="4" width="8" height="16" rx="1.5"/></svg>
              Compare Both Papers Side-by-Side
            </button>
            <button class="btn-ghost" onclick="goTab('analytics')">See Full Analytics &amp; Misses</button>
          </div>
        </div>
        <div class="hero-donut-card" id="heroDonut"></div>
      </div>
    </div>

    <div class="grid-4">
      <div class="kpi grn">
        <div class="kpi-num">74.7%</div>
        <div class="kpi-lbl">Matched Actual Paper (Chapter)</div>
        <div class="kpi-sub">112 out of 150 real 2025 questions matched</div>
      </div>
      <div class="kpi phy">
        <div class="kpi-num">33.3%</div>
        <div class="kpi-lbl">Exact Formula / Idea Match</div>
        <div class="kpi-sub">50 out of 150 nailed the exact problem type</div>
      </div>
      <div class="kpi red">
        <div class="kpi-num">25.3%</div>
        <div class="kpi-lbl">Not Matched (Honest Miss)</div>
        <div class="kpi-sub">38 out of 150 came from unpredicted slots</div>
      </div>
      <div class="kpi mth">
        <div class="kpi-num">0.934</div>
        <div class="kpi-lbl">Maths Full-Year Score</div>
        <div class="kpi-sub">vs 0.561 if you blindly copied 2024</div>
      </div>
    </div>

    <div class="card">
      <div class="eyebrow">Instant Breakdown</div>
      <h2>How Each Subject Performed (Shift 1 + Shift 2 Combined = 150 Qs)</h2>
      <div class="eli5">
        <strong>How to read this in 5 seconds:</strong> <span style="color:#15803D;font-weight:700;">Green</span> = nailed the exact same formula/question model. <span style="color:#1D4ED8;font-weight:700;">Blue</span> = right chapter, slightly different subtopic. <span style="color:#B91C1C;font-weight:700;">Red</span> = missed completely. Click any button to jump straight into those questions side-by-side!
      </div>
      <div class="grid-3" id="overviewSubjCards"></div>
    </div>

    <div class="card">
      <div class="eyebrow">Shift-by-Shift Summary</div>
      <h2>22 Jan 2025 Shift 1 (AM) vs. Shift 2 (PM)</h2>
      <div class="grid-2" id="overviewShiftCards"></div>
    </div>

    <div class="card">
      <div class="eyebrow">Highlight Reel</div>
      <h2>Jump Straight Into the Wildest Real Matches</h2>
      <div class="grid-3" id="highlightCards"></div>
    </div>
  </section>

  <!-- ==================== TAB 2: SIDE-BY-SIDE PAPERS ==================== -->
  <section class="tab-panel" id="tab-compare">
    <div class="card" style="padding-bottom:14px;">
      <div class="eyebrow">Interactive Comparison Studio</div>
      <h2>Both Papers Side-by-Side: Actual 2025 vs. Our Blind Prediction</h2>
      <p style="margin:0 0 12px;color:var(--muted);font-size:13px;">Every single question shows the <strong>real chapter &amp; topic</strong>, <strong>real question text</strong>, <strong>matched predicted question</strong>, and the <strong>honest grading explanation</strong>. Combine any filters below — stats recalculate live!</p>
      <div class="sub-toggle">
        <button class="st-btn active" id="modeActualBtn" onclick="setCompareMode('actual')">Actual 2025 Papers (150 Qs)</button>
        <button class="st-btn" id="modeUnmatchedBtn" onclick="setCompareMode('unmatched')">Unmatched Predicted Slots (<span id="umCountBadge">38</span>)</button>
      </div>
    </div>

    <div class="filter-shell">
      <div class="filter-row">
        <div class="fgroup">
          <span class="fgroup-lbl">Shift</span>
          <button class="fchip active" data-f="shift" data-v="all">Both (150)</button>
          <button class="fchip" data-f="shift" data-v="S1">Shift 1 · AM</button>
          <button class="fchip" data-f="shift" data-v="S2">Shift 2 · PM</button>
        </div>
        <div class="fgroup">
          <span class="fgroup-lbl">Subject</span>
          <button class="fchip active" data-f="subject" data-v="all">All</button>
          <button class="fchip s-phy" data-f="subject" data-v="physics">Physics</button>
          <button class="fchip s-chm" data-f="subject" data-v="chemistry">Chemistry</button>
          <button class="fchip s-mth" data-f="subject" data-v="maths">Maths</button>
        </div>
        <div class="fgroup">
          <span class="fgroup-lbl">Format</span>
          <button class="fchip active" data-f="qtype" data-v="all">All</button>
          <button class="fchip" data-f="qtype" data-v="mcq">MCQ</button>
          <button class="fchip" data-f="qtype" data-v="integer">NVQ</button>
        </div>
      </div>
      <div class="filter-row">
        <div class="fgroup" id="verdictFilterGroup">
          <span class="fgroup-lbl">Match</span>
          <button class="fchip active" data-f="verdict" data-v="all">All</button>
          <button class="fchip v-exact" data-f="verdict" data-v="exact_archetype_hit">Exact Match</button>
          <button class="fchip v-chap" data-f="verdict" data-v="chapter_hit">Chapter Match</button>
          <button class="fchip v-miss" data-f="verdict" data-v="miss">Not Matched</button>
        </div>
        <input type="text" id="searchBox" class="search-input" placeholder="Search chapter, topic, formula, word (e.g. Bohr, lens, parabola, diode)..."/>
        <button class="fchip" onclick="resetFilters()">Reset</button>
      </div>
    </div>

    <div class="live-stats" id="liveStats"></div>

    <div class="sbs-list" id="sbsContainer"></div>
  </section>

  <!-- ==================== TAB 3: FINAL ANALYTICS ==================== -->
  <section class="tab-panel" id="tab-analytics">
    <div class="card">
      <div class="eyebrow">Final Scorecard</div>
      <h2>Exact % Matched vs. % Not Matched</h2>
      <div class="eli5">
        <strong>Two ways to measure accuracy:</strong> Strict <strong>Chapter Match</strong> counts right chapter (<strong>74.7%</strong> = 112/150). Ultra-strict <strong>Exact Archetype Match</strong> counts only when we nailed the <em>exact same formula or concept inside that chapter</em> (<strong>33.3%</strong> = 50/150). Zero double-counting: 1-to-1 Hungarian optimal matching!
      </div>
      <div class="tbl-wrap">
        <table class="data-tbl" id="finalScoreTable">
          <thead>
            <tr>
              <th>Shift &amp; Subject</th>
              <th>Total Qs</th>
              <th>Matched (Chapter + Exact)</th>
              <th>Exact Idea Hit</th>
              <th>Chapter Only</th>
              <th>Not Matched (Miss)</th>
              <th>MCQ/NVQ Match (on Exact)</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <div class="eyebrow">Trust Check</div>
        <h2>Confidence Calibration: Was Higher Confidence Actually Better?</h2>
        <p style="font-size:12.5px;color:var(--muted);margin:0 0 10px;">A great prediction model should be <strong>right more often</strong> when it says "65%+ confident" than when it says "30% confident." Let's check our real data:</p>
        <div id="calibrationChart"></div>
      </div>
      <div class="card">
        <div class="eyebrow">Question Format Accuracy</div>
        <h2>MCQs vs. Compulsory Numericals (NVQs)</h2>
        <p style="font-size:12.5px;color:var(--muted);margin:0 0 10px;">Since 2025 removed optional Section B choice, all 5 NVQs per subject are mandatory (+4/−1). Here's how we did on each format:</p>
        <div id="formatChart"></div>
        <div class="eli5" style="margin-bottom:0;">
          <strong>19-Shift Official Maths Check (475 Qs):</strong> Every single Jan (10 shifts) and Apr (9 shifts) paper had <strong>20 MCQs (80.0%) + 5 compulsory NVQs (20.0%)</strong>.
        </div>
      </div>
    </div>

    <div class="card">
      <div class="eyebrow">Brutal Honesty Audit</div>
      <h2>Biggest Missed Predictions &amp; Surprise Chapters</h2>
      <div class="grid-2">
        <div style="background:#FEF2F2;border:1px solid #FECACA;border-radius:10px;padding:14px 16px;">
          <h3 style="margin-top:0;color:#991B1B;">High-Confidence Slots We Missed</h3>
          <ul id="missedBothList" style="margin:6px 0 0;padding-left:18px;font-size:12.3px;color:var(--ink-2);"></ul>
          <h3 style="color:#991B1B;margin-top:12px;">Big Single-Shift Whiffs</h3>
          <ul id="missedOneList" style="margin:6px 0 0;padding-left:18px;font-size:12.3px;color:var(--ink-2);"></ul>
        </div>
        <div style="background:#FFFBEB;border:1px solid #FDE68A;border-radius:10px;padding:14px 16px;">
          <h3 style="margin-top:0;color:#92400E;">Surprise Chapters That Showed Up Anyway</h3>
          <ul id="surpriseList" style="margin:6px 0 0;padding-left:18px;font-size:12.3px;color:var(--ink-2);"></ul>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="eyebrow">Deleted-Syllabus Audit</div>
      <h2>Did NTA Sneak Deleted Chapters Back In?</h2>
      <p style="font-size:12.8px;color:var(--ink-2);margin:0 0 12px;"><strong>Zero completely deleted chapters returned</strong> (no Communication Systems, s-Block, Metallurgy, Polymers, Hydrogen, Environmental Chem, Solid/Gaseous State, Mathematical Reasoning, Heights &amp; Distances, or 3D Planes). Only these borderline "ghost" items appeared:</p>
      <div id="ghostLeakList"></div>
    </div>
  </section>

  <!-- ==================== TAB 4: CHAPTERS & TOPICS ==================== -->
  <section class="tab-panel" id="tab-chapters">
    <div class="card">
      <div class="eyebrow">Complete Topic Inventory</div>
      <h2>Every Chapter &amp; Topic: Matched vs. Unmatched (Shift 1 + Shift 2)</h2>
      <div class="filter-row" style="margin:12px 0;">
        <div class="fgroup">
          <span class="fgroup-lbl">Subject</span>
          <button class="fchip active" onclick="filterChap('subject','all',this)">All</button>
          <button class="fchip s-phy" onclick="filterChap('subject','physics',this)">Physics</button>
          <button class="fchip s-chm" onclick="filterChap('subject','chemistry',this)">Chemistry</button>
          <button class="fchip s-mth" onclick="filterChap('subject','maths',this)">Maths</button>
        </div>
        <div class="fgroup">
          <span class="fgroup-lbl">Status</span>
          <button class="fchip active" onclick="filterChap('status','all',this)">All</button>
          <button class="fchip v-exact" onclick="filterChap('status','strong',this)">100% Matched</button>
          <button class="fchip v-chap" onclick="filterChap('status','partial',this)">Partially Matched</button>
          <button class="fchip v-miss" onclick="filterChap('status','missed',this)">0% Matched (Missed)</button>
          <button class="fchip" onclick="filterChap('status','overpredicted',this)">Predicted, Didn't Appear</button>
        </div>
        <input type="text" id="chapSearch" class="search-input" placeholder="Filter chapter or topic name..." oninput="renderChapterTable()"/>
      </div>
      <div class="tbl-wrap">
        <table class="data-tbl" id="chapterTable">
          <thead>
            <tr>
              <th>Subject</th>
              <th>Chapter</th>
              <th>Actual Qs (S1 / S2)</th>
              <th>Pred Slots (2×S)</th>
              <th>Matched</th>
              <th>Exact</th>
              <th>Missed</th>
              <th>Hit %</th>
              <th>Actual Topics Asked in 2025</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- ==================== TAB 5: TRENDS & PENDULUM ==================== -->
  <section class="tab-panel" id="tab-trends">
    <div class="card">
      <div class="eyebrow">Full-Year Validation (1,671 Real 2025 Qs)</div>
      <h2>Our 5-Year Blind Model vs. "Just Copy Last Year (2024)"</h2>
      <div class="eli5">
        <strong>Correlation score (0 to 1.00):</strong> Think of this as how well our rankings matched the real 2025 exam across the <em>entire year</em>. Blindly copying 2024 crashed hard in Chemistry (<strong>0.212</strong>) — our 5-year + syllabus-aware model jumped it to <strong>0.743</strong> and hit <strong>0.934 in Maths!</strong>
      </div>
      <div id="shootoutChart"></div>
    </div>

    <div class="card">
      <div class="eyebrow">The NTA Pendulum Effect</div>
      <h2>Biggest Surprises From 2024 &rarr; 2025</h2>
      <p style="font-size:12.8px;color:var(--ink-2);margin:0 0 8px;">Chapters that spiked high in 2024 often cooled down in 2025 — while quiet 2024 chapters exploded back up! That's why you never bet everything on a single year's weightage.</p>
      <div id="pendulumChart"></div>
    </div>

    <div class="card">
      <div class="eyebrow">All 54 Official Units</div>
      <h2>Full-Year Actual 2025 vs. Our Blind Prediction</h2>
      <div class="sub-toggle" style="margin-bottom:12px;">
        <button class="st-btn active" onclick="renderCensus('physics',this)">Physics (20 Units)</button>
        <button class="st-btn" onclick="renderCensus('chemistry',this)">Chemistry (20 Units)</button>
        <button class="st-btn" onclick="renderCensus('maths',this)">Maths (14 Units)</button>
      </div>
      <div id="censusChart"></div>
    </div>
  </section>

  <!-- ==================== TAB 6: PLAIN GUIDE & PROOF ==================== -->
  <section class="tab-panel" id="tab-guide">
    <div class="card">
      <div class="eyebrow">Zero-Jargon Summary</div>
      <h2>5 Simple Takeaways After Seeing All the Evidence</h2>
      <div class="takeaway"><div class="tk-num">1</div><div><strong>Study the 75% core portfolio — don't gamble on one "magic paper."</strong><br/><span style="color:var(--ink-2);font-size:13px;">Predicting one single paper hits ~33% exact ideas, while our top-weighted chapter blueprint covers <strong>74.7%</strong> of real questions across both shifts.</span></div></div>
      <div class="takeaway"><div class="tk-num">2</div><div><strong>Use 5-year averages, NOT last year's hype.</strong><br/><span style="color:var(--ink-2);font-size:13px;">Copying 2024 alone gave terrible Chemistry accuracy (r = 0.212) because Optics (+7.0%) and GOC (+7.8%) exploded while 3D Geometry (−5.4%) and p-Block (−4.1%) cooled down.</span></div></div>
      <div class="takeaway"><div class="tk-num">3</div><div><strong>Master the copy-paste "repeat skeletons."</strong><br/><span style="color:var(--ink-2);font-size:13px;">Linear ODE <code>dx/dy + P(y)x = Q(y)</code>, <code>adj(adj(kA))</code>, area between two parabolas, logic gates, Vernier calipers, and CFSE/magnetic moment keep returning with fresh numbers.</span></div></div>
      <div class="takeaway"><div class="tk-num">4</div><div><strong>Skip deleted chapters — keep core crossover formulas.</strong><br/><span style="color:var(--ink-2);font-size:13px;">Zero deleted chapters came back as real topics. The two "ghost mentions" (potentiometer wire &amp; radioactive decay) were really Ohm's law and first-order kinetics in disguise.</span></div></div>
      <div class="takeaway"><div class="tk-num">5</div><div><strong>Train Section B numericals like your score depends on it (it does).</strong><br/><span style="color:var(--ink-2);font-size:13px;">Every single one of the 19 official 2025 Maths shifts enforced 20 MCQs + 5 compulsory NVQs with negative marking. Watch signs, units, and powers of 10!</span></div></div>
    </div>

    <div class="card">
      <div class="eyebrow">Audit &amp; Integrity</div>
      <h2>Cryptographic Proof We Never Peeked at 2025</h2>
      <p style="font-size:13px;color:var(--ink-2);margin:0 0 10px;">Our 75-question prediction JSON was written, locked, and SHA-256 hashed <strong>before</strong> downloading or opening any 2025 file. Plus, during grading we cross-checked Shift 1 against the real 14-page <strong>MathonGo PDF</strong> and caught fabricated fake MCQ options inside one scraped public JSON (fixing Q21–25, Q46–50, Q71–75 to true NVQs!).</p>
      <div class="proof-box" id="proofBox"></div>
      <h3>Training Data Used (2020–2024 Only: 109 Shifts, 7,917 Questions)</h3>
      <div id="trainingChart"></div>
      <h3>Strictness Sensitivity Check</h3>
      <p id="sensitivityNote" style="font-size:12.5px;color:var(--ink-2);"></p>
    </div>
  </section>

</div>

<script id="APP_DATA" type="application/json">__JSON_PAYLOAD__</script>
<script>
const D = JSON.parse(document.getElementById('APP_DATA').textContent);

function esc(s) {
  return String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

function renderMathSafe(el) {
  if (typeof renderMathInElement === 'function' && el) {
    try {
      renderMathInElement(el, {
        delimiters: [
          {left: '$$', right: '$$', display: true},
          {left: '$', right: '$', display: false},
          {left: '\\(', right: '\\)', display: false},
          {left: '\\[', right: '\\]', display: true}
        ],
        throwOnError: false,
        strict: false
      });
    } catch (e) {}
  }
}

// ===== TAB NAVIGATION =====
function goTab(id) {
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.toggle('active', b.dataset.tab === id));
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.toggle('active', p.id === 'tab-' + id));
  window.scrollTo({top: 0, behavior: 'smooth'});
  if (id === 'compare') renderCompare();
}
document.querySelectorAll('.tab-btn').forEach(btn => btn.addEventListener('click', () => goTab(btn.dataset.tab)));

// ===== SVG DONUT HELPER =====
function makeDonut(exact, chap, miss, size=128) {
  const tot = exact + chap + miss || 1;
  const r = 46, cx = size/2, cy = size/2, circ = 2 * Math.PI * r;
  const lE = (exact/tot)*circ, lC = (chap/tot)*circ, lM = (miss/tot)*circ;
  const matchedPct = (100*(exact+chap)/tot).toFixed(1);
  return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">
    <circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="15"/>
    <circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="#22C55E" stroke-width="15" stroke-dasharray="${lE} ${circ}" transform="rotate(-90 ${cx} ${cy})"/>
    <circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="#3B82F6" stroke-width="15" stroke-dasharray="${lC} ${circ}" stroke-dashoffset="${-lE}" transform="rotate(-90 ${cx} ${cy})"/>
    <circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="#EF4444" stroke-width="15" stroke-dasharray="${lM} ${circ}" stroke-dashoffset="${-(lE+lC)}" transform="rotate(-90 ${cx} ${cy})"/>
    <text x="${cx}" y="${cy-2}" text-anchor="middle" fill="#fff" font-size="19" font-weight="800" font-family="Plus Jakarta Sans,sans-serif">${matchedPct}%</text>
    <text x="${cx}" y="${cy+14}" text-anchor="middle" fill="#CBD5E1" font-size="9" font-weight="700">MATCHED</text>
  </svg>`;
}

// ===== RENDER OVERVIEW =====
function initOverview() {
  document.getElementById('heroDonut').innerHTML = `
    ${makeDonut(50, 62, 38, 128)}
    <div class="donut-legend">
      <div class="dl-row"><span class="dl-dot" style="background:#22C55E"></span><div><span class="dl-val">50 Qs (33.3%)</span><div class="dl-lbl">Exact Formula / Idea</div></div></div>
      <div class="dl-row"><span class="dl-dot" style="background:#3B82F6"></span><div><span class="dl-val">62 Qs (41.3%)</span><div class="dl-lbl">Chapter Match Only</div></div></div>
      <div class="dl-row"><span class="dl-dot" style="background:#EF4444"></span><div><span class="dl-val">38 Qs (25.3%)</span><div class="dl-lbl">Not Matched (Miss)</div></div></div>
    </div>`;

  // Subject cards combined (50 Qs each across 2 shifts)
  const subMeta = [
    {k:'physics', name:'Physics', cls:'phy', col:'#1D4ED8'},
    {k:'chemistry', name:'Chemistry', cls:'chm', col:'#0F766E'},
    {k:'maths', name:'Mathematics', cls:'mth', col:'#B45309'},
  ];
  document.getElementById('overviewSubjCards').innerHTML = subMeta.map(s => {
    const qs = D.records.filter(r => r.subject === s.k);
    const ex = qs.filter(r => r.match_status === 'exact_archetype_hit').length;
    const ch = qs.filter(r => r.match_status === 'chapter_hit').length;
    const ms = qs.filter(r => r.match_status === 'miss').length;
    const pct = (100*(ex+ch)/qs.length).toFixed(1);
    return `<div class="subj-card ${s.cls}">
      <div class="sc-head"><span class="sc-name">${s.name}</span><span class="sc-big" style="color:${s.col}">${pct}%</span></div>
      <div class="stack-bar">
        <div class="sb-exact" style="width:${100*ex/qs.length}%"></div>
        <div class="sb-chap" style="width:${100*ch/qs.length}%"></div>
        <div class="sb-miss" style="width:${100*ms/qs.length}%"></div>
      </div>
      <div class="sc-stats"><span><strong>${ex}</strong> Exact</span><span><strong>${ch}</strong> Chapter</span><span><strong>${ms}</strong> Miss</span></div>
      <button class="sc-link" onclick="jumpCompare({shift:'all',subject:'${s.k}',verdict:'all',qtype:'all'})">Inspect All ${qs.length} ${s.name} Qs &rarr;</button>
    </div>`;
  }).join('');

  // Shift cards
  document.getElementById('overviewShiftCards').innerHTML = ['S1','S2'].map(sh => {
    const qs = D.records.filter(r => r.shift === sh);
    const ex = qs.filter(r => r.match_status === 'exact_archetype_hit').length;
    const ch = qs.filter(r => r.match_status === 'chapter_hit').length;
    const ms = qs.filter(r => r.match_status === 'miss').length;
    const label = sh === 'S1' ? 'Shift 1 · 22 Jan 2025 (Morning)' : 'Shift 2 · 22 Jan 2025 (Evening)';
    const pct = (100*(ex+ch)/75).toFixed(1);
    return `<div class="subj-card" style="border-top-color:${sh==='S1'?'#334155':'#0F172A'}">
      <div class="sc-head"><span class="sc-name">${label}</span><span class="sc-big">${pct}%</span></div>
      <div class="stack-bar">
        <div class="sb-exact" style="width:${100*ex/75}%"></div>
        <div class="sb-chap" style="width:${100*ch/75}%"></div>
        <div class="sb-miss" style="width:${100*ms/75}%"></div>
      </div>
      <div class="sc-stats"><span><strong>${ex}/75</strong> Exact (${(100*ex/75).toFixed(1)}%)</span><span><strong>${ch}/75</strong> Chapter</span><span><strong>${ms}/75</strong> Miss</span></div>
      <button class="sc-link" onclick="jumpCompare({shift:'${sh}',subject:'all',verdict:'all',qtype:'all'})">Open Full 75-Q ${sh==='S1'?'Shift 1':'Shift 2'} Comparison &rarr;</button>
    </div>`;
  }).join('');

  // Highlights: pick 6 iconic exact matches across all 3 subjects
  const picks = [
    D.records.find(r => r.id === 'S2-Q20'),
    D.records.find(r => r.id === 'S2-Q19'),
    D.records.find(r => r.id === 'S2-Q26'),
    D.records.find(r => r.id === 'S2-Q38'),
    D.records.find(r => r.id === 'S1-Q66'),
    D.records.find(r => r.id === 'S1-Q39'),
  ].filter(Boolean);
  document.getElementById('highlightCards').innerHTML = picks.map(r => {
    const cls = r.subject==='physics'?'phy':(r.subject==='chemistry'?'chm':'mth');
    return `<div class="subj-card ${cls}" style="padding:13px;">
      <div class="tag-row"><span class="badge b-${cls}">${r.subject}</span><span class="badge b-exact">${r.shift} Q${r.actual_q_no}</span></div>
      <div style="font-weight:700;font-size:12.8px;margin-bottom:4px;">${esc(r.actual_chapter)}</div>
      <div style="font-size:11.6px;color:var(--ink-2);line-height:1.45;">${esc(r.match_note).slice(0,140)}${r.match_note.length>140?'…':''}</div>
    </div>`;
  }).join('');
}

// ===== COMPARE STUDIO =====
const FSTATE = { mode: 'actual', shift: 'all', subject: 'all', qtype: 'all', verdict: 'all', q: '', limit: 40 };

function jumpCompare(opts) {
  Object.assign(FSTATE, { mode: 'actual', q: '', limit: 40 }, opts);
  document.getElementById('searchBox').value = '';
  syncFilterChips();
  goTab('compare');
}

function setCompareMode(m) {
  FSTATE.mode = m;
  FSTATE.limit = 40;
  document.getElementById('modeActualBtn').classList.toggle('active', m === 'actual');
  document.getElementById('modeUnmatchedBtn').classList.toggle('active', m === 'unmatched');
  document.getElementById('verdictFilterGroup').style.opacity = m === 'actual' ? '1' : '0.35';
  document.getElementById('verdictFilterGroup').style.pointerEvents = m === 'actual' ? 'auto' : 'none';
  renderCompare();
}

function syncFilterChips() {
  document.querySelectorAll('.filter-shell .fchip[data-f]').forEach(btn => {
    btn.classList.toggle('active', FSTATE[btn.dataset.f] === btn.dataset.v);
  });
}

document.querySelectorAll('.filter-shell .fchip[data-f]').forEach(btn => {
  btn.addEventListener('click', () => {
    FSTATE[btn.dataset.f] = btn.dataset.v;
    FSTATE.limit = 40;
    syncFilterChips();
    renderCompare();
  });
});

let searchTimer;
document.getElementById('searchBox').addEventListener('input', e => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => { FSTATE.q = e.target.value.trim().toLowerCase(); FSTATE.limit = 50; renderCompare(); }, 160);
});

function resetFilters() {
  Object.assign(FSTATE, { shift:'all', subject:'all', qtype:'all', verdict:'all', q:'', limit:40 });
  document.getElementById('searchBox').value = '';
  syncFilterChips();
  renderCompare();
}

function renderCompare() {
  document.getElementById('umCountBadge').textContent = D.unmatched_preds.length;
  const cont = document.getElementById('sbsContainer');
  const ls = document.getElementById('liveStats');

  if (FSTATE.mode === 'unmatched') {
    let list = D.unmatched_preds.filter(u => {
      if (FSTATE.shift !== 'all' && u.shift !== FSTATE.shift) return false;
      if (FSTATE.subject !== 'all' && u.subject !== FSTATE.subject) return false;
      if (FSTATE.qtype !== 'all' && u.pred_type !== FSTATE.qtype) return false;
      if (FSTATE.q) {
        const hay = `${u.pred_chapter} ${u.pred_topic} ${u.pred_archetype} ${u.pred_stem}`.toLowerCase();
        if (!hay.includes(FSTATE.q)) return false;
      }
      return true;
    });
    ls.innerHTML = `
      <div class="ls-item"><div class="ls-val">${list.length}</div><div class="ls-lbl">Unmatched Predicted</div></div>
      <div class="ls-item"><div class="ls-val">${list.filter(x=>x.shift==='S1').length}</div><div class="ls-lbl">In Shift 1</div></div>
      <div class="ls-item"><div class="ls-val">${list.filter(x=>x.shift==='S2').length}</div><div class="ls-lbl">In Shift 2</div></div>
      <div class="ls-item"><div class="ls-val">${list.filter(x=>x.pred_conf>=55).length}</div><div class="ls-lbl">High Conf (&ge;55%)</div></div>
      <div class="ls-item"><div class="ls-val">100%</div><div class="ls-lbl">Full Honesty</div></div>`;
    cont.innerHTML = list.length ? list.map(u => {
      const scls = u.subject==='physics'?'phy':(u.subject==='chemistry'?'chm':'mth');
      return `<div class="sbs-card st-miss">
        <div class="sbs-head">
          <div class="sbs-head-left">
            <span class="badge ${u.shift==='S1'?'b-s1':'b-s2'}">${u.shift==='S1'?'Shift 1 · AM':'Shift 2 · PM'}</span>
            <span class="badge b-${scls}">${u.subject.toUpperCase()}</span>
            <span class="badge b-type">PRED Q${u.pred_q_no} · ${u.pred_type.toUpperCase()}</span>
          </div>
          <span class="badge b-miss">DID NOT APPEAR IN ${u.shift}</span>
        </div>
        <div class="sbs-pane">
          <div class="pane-kicker"><span>Predicted Slot We Guessed (${u.pred_conf}% confidence)</span></div>
          <div class="tag-row"><span class="chap-tag">${esc(u.pred_chapter)}</span><span class="topic-tag">${esc(u.pred_topic)}</span></div>
          <div class="q-summary"><strong>Predicted Template:</strong> ${esc(u.pred_archetype)}</div>
          <div class="q-body"><strong>Sample Predicted Question:</strong> ${esc(u.pred_stem)}</div>
          <div style="font-size:11.6px;color:var(--muted);"><strong>Why we guessed it:</strong> ${esc(u.pred_reasoning)}</div>
        </div>
      </div>`;
    }).join('') : `<div class="card" style="text-align:center;color:var(--muted);">No unmatched predicted slots match those filters.</div>`;
    renderMathSafe(cont);
    return;
  }

  let list = D.records.filter(r => {
    if (FSTATE.shift !== 'all' && r.shift !== FSTATE.shift) return false;
    if (FSTATE.subject !== 'all' && r.subject !== FSTATE.subject) return false;
    if (FSTATE.qtype !== 'all' && r.actual_type !== FSTATE.qtype) return false;
    if (FSTATE.verdict !== 'all' && r.match_status !== FSTATE.verdict) return false;
    if (FSTATE.q) {
      const hay = `${r.actual_chapter} ${r.actual_subtopic} ${r.actual_summary} ${r.actual_text} ${r.pred_chapter||''} ${r.pred_topic||''} ${r.pred_archetype||''} ${r.match_note}`.toLowerCase();
      if (!hay.includes(FSTATE.q)) return false;
    }
    return true;
  });

  const tot = list.length;
  const ex = list.filter(r => r.match_status === 'exact_archetype_hit').length;
  const ch = list.filter(r => r.match_status === 'chapter_hit').length;
  const ms = list.filter(r => r.match_status === 'miss').length;
  const mp = tot ? (100*(ex+ch)/tot).toFixed(1) : '0.0';
  const ep = tot ? (100*ex/tot).toFixed(1) : '0.0';
  const msp = tot ? (100*ms/tot).toFixed(1) : '0.0';

  ls.innerHTML = `
    <div class="ls-item"><div class="ls-val">${tot}</div><div class="ls-lbl">Questions Shown</div></div>
    <div class="ls-item"><div class="ls-val" style="color:#86EFAC">${mp}%</div><div class="ls-lbl">Matched (${ex+ch})</div></div>
    <div class="ls-item"><div class="ls-val" style="color:#4ADE80">${ep}%</div><div class="ls-lbl">Exact Hits (${ex})</div></div>
    <div class="ls-item"><div class="ls-val" style="color:#93C5FD">${tot?((100*ch/tot).toFixed(1)):'0.0'}%</div><div class="ls-lbl">Chapter Only (${ch})</div></div>
    <div class="ls-item"><div class="ls-val" style="color:#FCA5A5">${msp}%</div><div class="ls-lbl">Unmatched (${ms})</div></div>
    <div class="ls-bar-wrap">
      <div style="width:${tot?100*ex/tot:0}%;background:#22C55E"></div>
      <div style="width:${tot?100*ch/tot:0}%;background:#3B82F6"></div>
      <div style="width:${tot?100*ms/tot:0}%;background:#EF4444"></div>
    </div>`;

  const shown = list.slice(0, FSTATE.limit);
  cont.innerHTML = shown.length ? shown.map(r => {
    const scls = r.subject==='physics'?'phy':(r.subject==='chemistry'?'chm':'mth');
    const stCls = r.match_status==='exact_archetype_hit'?'st-exact':(r.match_status==='chapter_hit'?'st-chap':'st-miss');
    const vBadge = r.match_status==='exact_archetype_hit'
      ? '<span class="badge b-exact">EXACT MATCH</span>'
      : (r.match_status==='chapter_hit'
        ? '<span class="badge b-chap">CHAPTER MATCH</span>'
        : '<span class="badge b-miss">NOT MATCHED</span>');
    const ghostBadge = r.ghost_flag ? '<span class="badge b-ghost">DELETED-TOPIC GHOST</span>' : '';
    const typeMatchTxt = r.slot_type_match === true ? 'Format Matched' : (r.slot_type_match === false ? 'Format Swapped' : '');

    // Left pane (Actual 2025)
    const optsHtml = r.actual_options.length ? `<div class="opts-grid">${r.actual_options.map((o,i) => {
      const letter = ['a','b','c','d'][i];
      const isAns = r.actual_answer && r.actual_answer.toLowerCase().trim() === letter;
      return `<div class="opt-item ${isAns?'opt-ans':''}"><strong>(${letter.toUpperCase()})</strong> ${esc(o)}</div>`;
    }).join('')}</div>` : '';

    const flagHtml = r.ghost_flag
      ? `<div class="flag-banner"><strong>Syllabus Leak Note:</strong> ${esc(r.ghost_flag)}</div>`
      : (r.source_discrepancy ? `<div class="flag-banner" style="background:#FFFBEB;border-color:#FDE68A;color:#92400E;"><strong>Source Audit Note:</strong> ${esc(r.source_discrepancy)}</div>` : '');

    // Right pane (Predicted 2025)
    const rightHtml = r.pred_q_no !== null
      ? `<div class="pane-kicker">
           <span>OUR BLIND PREDICTION &bull; SLOT Q${r.pred_q_no} (${esc((r.pred_type||'').toUpperCase())})</span>
           <span class="conf-bar-wrap"><span>${r.pred_conf}% conf</span><span class="conf-bar"><span class="conf-fill" style="width:${r.pred_conf}%"></span></span></span>
         </div>
         <div class="tag-row"><span class="chap-tag">${esc(r.pred_chapter)}</span><span class="topic-tag">${esc(r.pred_topic)}</span></div>
         <div class="q-summary"><strong>Predicted Archetype:</strong> ${esc(r.pred_archetype)}</div>
         <div class="q-body"><strong>Sample Question We Predicted:</strong><br/>${esc(r.pred_stem)}</div>`
      : `<div class="pane-kicker"><span>OUR BLIND PREDICTION</span></div>
         <div class="empty-miss"><strong>No matching predicted slot in <code>${esc(r.actual_chapter)}</code></strong><br/><span style="color:var(--muted);font-size:12px;">Our blind 25-question slot allocation didn't include an available slot for this chapter in ${r.shift}.</span></div>`;

    return `<article class="sbs-card ${stCls}">
      <div class="sbs-head">
        <div class="sbs-head-left">
          <span class="badge ${r.shift==='S1'?'b-s1':'b-s2'}">${r.shift==='S1'?'Shift 1 · AM':'Shift 2 · PM'}</span>
          <span class="badge b-${scls}">${r.subject.toUpperCase()}</span>
          <span class="badge b-type">ACTUAL Q${r.actual_q_no} · ${r.actual_type.toUpperCase()}</span>
          ${typeMatchTxt ? `<span class="badge b-type">${typeMatchTxt}</span>` : ''}
          ${ghostBadge}
        </div>
        ${vBadge}
      </div>
      <div class="sbs-cols">
        <div class="sbs-pane left">
          <div class="pane-kicker"><span>ACTUAL 2025 EXAM QUESTION</span><span>${r.shift_label.replace(' · 22 Jan 2025','')}</span></div>
          <div class="tag-row">
            <span class="chap-tag">${esc(r.actual_chapter)}</span>
            <span class="topic-tag">${esc(r.actual_subtopic)}</span>
            ${r.secondary_chapter ? `<span class="topic-tag" style="background:#F1F5F9;color:#475569;">+${esc(r.secondary_chapter)}</span>` : ''}
          </div>
          <div class="q-summary"><strong>Quick Summary (PDF-Verified):</strong> ${esc(r.actual_summary)}</div>
          <div class="q-body">${esc(r.actual_text)}</div>
          ${optsHtml}
          ${flagHtml}
        </div>
        <div class="sbs-pane right ${r.pred_q_no===null?'is-miss':''}">
          ${rightHtml}
        </div>
      </div>
      <div class="verdict-foot"><strong>Grader Verdict:</strong><span>${esc(r.match_note)}</span></div>
    </article>`;
  }).join('') : `<div class="card" style="text-align:center;color:var(--muted);">No questions match those filters. Try clearing your search or changing filters.</div>`;

  if (list.length > FSTATE.limit) {
    cont.innerHTML += `<button class="show-more-btn" onclick="FSTATE.limit += 50; renderCompare();">Show More (${list.length - FSTATE.limit} remaining)</button>`;
  }
  renderMathSafe(cont);
}

// ===== FINAL ANALYTICS =====
function initAnalytics() {
  const tbody = document.querySelector('#finalScoreTable tbody');
  const rows = [];
  for (const [shKey, lbl] of [['shift1','Shift 1 · 22 Jan AM'], ['shift2','Shift 2 · 22 Jan PM']]) {
    for (const subj of ['physics','chemistry','maths']) {
      const s = D.summary_scores[shKey].by_subject[subj];
      rows.push(`<tr>
        <td><strong>${lbl}</strong> &mdash; ${subj.charAt(0).toUpperCase()+subj.slice(1)}</td>
        <td>25</td>
        <td><strong>${s.chapter_hit_count}/25 (${s.chapter_hit_pct}%)</strong></td>
        <td style="color:var(--exact);font-weight:700;">${s.exact_archetype_hit_count}/25 (${s.exact_archetype_hit_pct}%)</td>
        <td style="color:var(--chap);font-weight:600;">${s.chapter_only_different_subtopic_count}</td>
        <td style="color:var(--miss);font-weight:700;">${s.misses_count} (${s.misses_pct}%)</td>
        <td>${s.slot_type_match_on_exact_hits}</td>
      </tr>`);
    }
  }
  const c = D.combined;
  rows.push(`<tr style="background:#ECFDF5;font-weight:800;border-top:2px solid #86EFAC;">
    <td>COMBINED TOTAL (Both Shifts)</td><td>150</td>
    <td>${c.chapter_hit_count}/150 (${c.chapter_hit_pct}%)</td>
    <td style="color:var(--exact);">${c.exact_archetype_hit_count}/150 (${c.exact_archetype_hit_pct}%)</td>
    <td style="color:var(--chap);">62 (41.3%)</td>
    <td style="color:var(--miss);">${c.misses_count}/150 (${c.misses_pct}%)</td>
    <td>38/50 (76.0%)</td>
  </tr>`);
  tbody.innerHTML = rows.join('');

  // Confidence calibration SVG
  const w = 520, h = 210, padL = 115, plotW = 350;
  let calSvg = `<svg viewBox="0 0 ${w} ${h}" class="svg-chart">`;
  [0,25,50,75,100].forEach(t => {
    const x = padL + (t/100)*plotW;
    calSvg += `<line x1="${x}" y1="22" x2="${x}" y2="178" stroke="#E2E8F0"/><text x="${x}" y="196" text-anchor="middle" font-size="9.5" fill="#94A3B8">${t}%</text>`;
  });
  D.calibration.forEach((b, i) => {
    const y = 28 + i * 38;
    calSvg += `<text x="${padL-8}" y="${y+16}" text-anchor="end" font-size="10.5" font-weight="700" fill="#1E293B">${b.label}</text>`;
    calSvg += `<rect x="${padL}" y="${y+2}" width="${(b.chapter_hit_pct/100)*plotW}" height="11" rx="3" fill="#3B82F6"/>`;
    calSvg += `<text x="${padL+(b.chapter_hit_pct/100)*plotW+6}" y="${y+11}" font-size="9.5" font-weight="700" fill="#1D4ED8">${b.chapter_hit_pct}% chap (n=${b.total_pred_slots})</text>`;
    calSvg += `<rect x="${padL}" y="${y+15}" width="${(b.exact_hit_pct/100)*plotW}" height="9" rx="2" fill="#16A34A"/>`;
    calSvg += `<text x="${padL+(b.exact_hit_pct/100)*plotW+6}" y="${y+23}" font-size="9" font-weight="700" fill="#15803D">${b.exact_hit_pct}% exact</text>`;
  });
  calSvg += `</svg>`;
  document.getElementById('calibrationChart').innerHTML = calSvg;

  // Format chart (MCQ vs NVQ)
  const fm = D.format_stats;
  document.getElementById('formatChart').innerHTML = ['mcq','integer'].map(qt => {
    const d = fm[qt];
    const lbl = qt==='mcq'?'Multiple Choice (MCQ)':'Numerical / Integer (NVQ)';
    return `<div style="margin-bottom:14px;">
      <div style="display:flex;justify-content:space-between;font-size:12.5px;font-weight:700;margin-bottom:4px;">
        <span>${lbl} (${d.total} Qs)</span>
        <span>${d.matched_pct}% Matched &bull; ${d.exact_pct}% Exact</span>
      </div>
      <div class="stack-bar" style="height:14px;">
        <div class="sb-exact" style="width:${100*d.exact/d.total}%"></div>
        <div class="sb-chap" style="width:${100*d.chapter_only/d.total}%"></div>
        <div class="sb-miss" style="width:${100*d.miss/d.total}%"></div>
      </div>
      <div style="font-size:11px;color:var(--muted);">${d.exact} exact &bull; ${d.chapter_only} chapter-only &bull; ${d.miss} missed &bull; Format matched on ${d.format_matched_on_hit}/${d.matched} hits</div>
    </div>`;
  }).join('');

  // Misses & Surprises
  document.getElementById('missedBothList').innerHTML = D.biggest_misses.high_confidence_predicted_slots_missed_in_both_shifts.map(m =>
    `<li style="margin-bottom:6px;"><strong>${esc(m.subject.toUpperCase())} — ${esc(m.chapter)}</strong> (${esc(m.pred_slot)}): ${esc(m.note)}</li>`).join('');
  document.getElementById('missedOneList').innerHTML = D.biggest_misses.high_confidence_predicted_slots_missed_in_one_shift.slice(0,7).map(m =>
    `<li style="margin-bottom:6px;"><strong>${esc(m.shift)} · ${esc(m.subject.toUpperCase())} — ${esc(m.chapter)}</strong> (${esc(m.pred_slot)}): ${esc(m.note)}</li>`).join('');
  document.getElementById('surpriseList').innerHTML = D.biggest_misses.surprise_unpredicted_chapters_that_appeared.map(s =>
    `<li style="margin-bottom:6px;"><strong>${esc(s.subject.toUpperCase())} — ${esc(s.chapter)}</strong>: ${esc(s.occurrences)}</li>`).join('');

  // Ghost leaks
  document.getElementById('ghostLeakList').innerHTML = D.ghost_leaks.map(g => `
    <div style="background:${String(g.official_status).includes('NOT')?'#F0FDF4':'#FEF2F2'};border:1px solid ${String(g.official_status).includes('NOT')?'#86EFAC':'#FECACA'};border-left:4px solid ${String(g.official_status).includes('NOT')?'#16A34A':'#DC2626'};border-radius:9px;padding:11px 14px;margin-bottom:9px;">
      <div style="font-size:12.8px;font-weight:700;">${esc(g.shift)} · ${esc((g.subject||'').toUpperCase())} ${esc(g.actual_q_no)} — ${esc(g.topic)}</div>
      <div style="font-size:10.8px;font-weight:700;color:#475569;margin:2px 0 4px;">${esc(g.official_status)}</div>
      <div style="font-size:12px;color:var(--ink-2);">${esc(g.nuance)}</div>
    </div>`).join('');
}

// ===== CHAPTERS & TOPICS MATRIX =====
const CSTATE = { subject:'all', status:'all' };
function filterChap(k, v, btn) {
  CSTATE[k] = v;
  btn.parentElement.querySelectorAll('.fchip').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  renderChapterTable();
}
function renderChapterTable() {
  const q = (document.getElementById('chapSearch').value || '').trim().toLowerCase();
  const rows = D.chapter_matrix.filter(c => {
    if (CSTATE.subject !== 'all' && c.subject !== CSTATE.subject) return false;
    if (CSTATE.status !== 'all' && c.status !== CSTATE.status) return false;
    if (q && !(c.chapter + ' ' + c.topics.join(' ')).toLowerCase().includes(q)) return false;
    return true;
  });
  document.querySelector('#chapterTable tbody').innerHTML = rows.map(c => {
    const scls = c.subject==='physics'?'phy':(c.subject==='chemistry'?'chm':'mth');
    const hpColor = c.actual_total===0?'#64748B':(c.hit_pct===100?'#15803D':(c.hit_pct>0?'#1D4ED8':'#B91C1C'));
    return `<tr>
      <td><span class="badge b-${scls}">${c.subject.toUpperCase()}</span></td>
      <td><code style="font-size:11px;font-weight:600;">${esc(c.chapter)}</code></td>
      <td><strong>${c.actual_total}</strong> <span style="color:var(--muted);font-size:11px;">(${c.s1}/${c.s2})</span></td>
      <td>${c.pred_slots_2shifts}</td>
      <td style="font-weight:700;color:var(--chap);">${c.matched}</td>
      <td style="font-weight:700;color:var(--exact);">${c.exact}</td>
      <td style="font-weight:700;color:${c.miss>0?'var(--miss)':'var(--muted)'};">${c.miss}</td>
      <td style="font-weight:800;color:${hpColor};">${c.actual_total>0?c.hit_pct+'%':'—'}</td>
      <td><div class="topic-pill-list">${c.topics.length?c.topics.map(t=>`<span class="tp-mini">${esc(t)}</span>`).join(''):'<span style="color:var(--muted);font-size:11px;">Did not appear in S1/S2</span>'}</div></td>
    </tr>`;
  }).join('');
}

// ===== TRENDS & PENDULUM =====
function initTrends() {
  // Shootout
  const subjs = [['Maths','maths','#D97706'],['Chemistry','chemistry','#0D9488'],['Physics','physics','#1A73E8']];
  let sv = `<svg viewBox="0 0 740 205" class="svg-chart">`;
  [0,0.25,0.5,0.75,1].forEach(t => {
    const x = 120 + t*500;
    sv += `<line x1="${x}" y1="26" x2="${x}" y2="178" stroke="#E2E8F0"/><text x="${x}" y="194" text-anchor="middle" font-size="9.5" fill="#94A3B8">${t.toFixed(2)}</text>`;
  });
  subjs.forEach(([lbl,k,col], i) => {
    const y = 34 + i*49;
    const rO = D.census[k].metrics_analyst_blind.pearson_r;
    const rN = D.census[k].metrics_naive_repeat_2024.pearson_r;
    sv += `<text x="108" y="${y+18}" text-anchor="end" font-size="12" font-weight="800" fill="#0F172A">${lbl}</text>`;
    sv += `<rect x="120" y="${y}" width="${rO*500}" height="16" rx="4" fill="${col}"/>`;
    sv += `<text x="${128+rO*500}" y="${y+12}" font-size="10.5" font-weight="800" fill="${col}">Our 5-Yr Model: ${rO.toFixed(3)}</text>`;
    sv += `<rect x="120" y="${y+20}" width="${rN*500}" height="11" rx="3" fill="#CBD5E1"/>`;
    sv += `<text x="${128+rN*500}" y="${y+29}" font-size="9.5" font-weight="600" fill="#64748B">Just Copy 2024: ${rN.toFixed(3)}</text>`;
  });
  sv += `</svg>`;
  document.getElementById('shootoutChart').innerHTML = sv;

  // Pendulum
  const all = [];
  for (const [k,col] of [['physics','#1A73E8'],['chemistry','#0D9488'],['maths','#D97706']]) {
    D.census[k].units.forEach(u => all.push({label:u.unit, swing:u.yoy_swing_24_to_25, col}));
  }
  const items = all.slice().sort((a,b)=>b.swing-a.swing).slice(0,6).concat(all.slice().sort((a,b)=>a.swing-b.swing).slice(0,6).reverse());
  const midX = 460, sc = 220/8.5;
  let pv = `<svg viewBox="0 0 760 ${items.length*27+48}" class="svg-chart">`;
  pv += `<text x="${midX}" y="16" text-anchor="middle" font-size="10.5" font-weight="700" fill="#475569">← DROPPED IN 2025 &nbsp;|&nbsp; JUMPED UP IN 2025 →</text>`;
  pv += `<line x1="${midX}" y1="24" x2="${midX}" y2="${items.length*27+36}" stroke="#94A3B8" stroke-width="1.5"/>`;
  items.forEach((it,i)=>{
    const y = 30 + i*27, bw = Math.abs(it.swing)*sc, bx = it.swing>=0?midX:midX-bw, fc = it.swing>=0?'#16A34A':'#DC2626';
    const lbl = it.label.length>32?it.label.slice(0,32)+'…':it.label;
    pv += `<text x="220" y="${y+15}" text-anchor="end" font-size="10.2" font-weight="600" fill="#1E293B">${esc(lbl)}</text>`;
    pv += `<circle cx="228" cy="${y+11.5}" r="3.2" fill="${it.col}"/>`;
    pv += `<rect x="${bx}" y="${y+5}" width="${Math.max(bw,2)}" height="14" rx="3" fill="${fc}" opacity="0.88"/>`;
    pv += `<text x="${it.swing>=0?bx+bw+6:bx-6}" y="${y+15}" text-anchor="${it.swing>=0?'start':'end'}" font-size="10" font-weight="700" fill="${fc}">${it.swing>0?'+':''}${it.swing.toFixed(1)}%</text>`;
  });
  pv += `</svg>`;
  document.getElementById('pendulumChart').innerHTML = pv;

  renderCensus('physics');
}

function renderCensus(subj, btn) {
  if (btn) {
    btn.parentElement.querySelectorAll('.st-btn').forEach(b=>b.classList.remove('active'));
    btn.classList.add('active');
  }
  const col = subj==='physics'?'#1A73E8':(subj==='chemistry'?'#0D9488':'#D97706');
  const rows = D.census[subj].units.slice().sort((a,b)=>b.actual_2025_pct-a.actual_2025_pct);
  const maxV = Math.max(...rows.map(r=>Math.max(r.actual_2025_pct, r.predicted_analyst_pct))) + 2;
  const padL = 250, plotW = 415;
  let cv = `<svg viewBox="0 0 760 ${rows.length*24+44}" class="svg-chart">`;
  cv += `<rect x="${padL}" y="6" width="12" height="8" rx="2" fill="${col}"/><text x="${padL+17}" y="13.5" font-size="10" font-weight="700" fill="#1E293B">Actual 2025</text>`;
  cv += `<rect x="${padL+98}" y="6" width="12" height="8" rx="2" fill="#94A3B8"/><text x="${padL+115}" y="13.5" font-size="10" font-weight="600" fill="#475569">Our Blind Prediction</text>`;
  [0,5,10,15].filter(t=>t<=maxV).forEach(t=>{
    const x = padL + (t/maxV)*plotW;
    cv += `<line x1="${x}" y1="26" x2="${x}" y2="${rows.length*24+28}" stroke="#E2E8F0"/><text x="${x}" y="${rows.length*24+40}" text-anchor="middle" font-size="8.5" fill="#94A3B8">${t}%</text>`;
  });
  rows.forEach((r,i)=>{
    const y = 28 + i*24, wa=(r.actual_2025_pct/maxV)*plotW, wp=(r.predicted_analyst_pct/maxV)*plotW;
    const ec = Math.abs(r.err_analyst_pts)<=1.5?'#15803D':(Math.abs(r.err_analyst_pts)<=3?'#B45309':'#C83226');
    const lbl = r.unit.length>35?r.unit.slice(0,35)+'…':r.unit;
    cv += `<text x="${padL-8}" y="${y+13}" text-anchor="end" font-size="9.5" font-weight="600" fill="#1E293B">${esc(lbl)}</text>`;
    cv += `<rect x="${padL}" y="${y+3}" width="${Math.max(wa,1.5)}" height="7" rx="2" fill="${col}"/>`;
    cv += `<rect x="${padL}" y="${y+11}" width="${Math.max(wp,1.5)}" height="6" rx="2" fill="#94A3B8" opacity="0.82"/>`;
    cv += `<text x="${padL+plotW+8}" y="${y+13}" font-size="8.9" font-weight="700" fill="${ec}">${r.actual_2025_pct.toFixed(1)}% <tspan fill="#64748B" font-weight="500">(${r.predicted_analyst_pct.toFixed(1)}%)</tspan></text>`;
  });
  cv += `</svg>`;
  document.getElementById('censusChart').innerHTML = cv;
}

// ===== GUIDE & PROOF =====
function initGuide() {
  document.getElementById('proofBox').innerHTML =
    `LOCKED_AT_UTC = ${esc(D.lock.LOCKED_AT_UTC)}<br/>FILE          = ${esc(D.lock.FILE)}<br/>SHA256        = ${esc(D.lock.SHA256)}`;
  document.getElementById('sensitivityNote').textContent =
    typeof D.sensitivity === 'string' ? D.sensitivity : JSON.stringify(D.sensitivity, null, 0).replace(/[{}\"]/g,' ').slice(0, 600);

  const yrs = [2020,2021,2022,2023,2024];
  let tv = `<svg viewBox="0 0 680 175" class="svg-chart">`;
  yrs.forEach((yr,i)=>{
    const d = D.training_meta[String(yr)], tot = d.total_q, bh = (tot/2100)*118, x = 50 + i*122, y = 140-bh;
    const hp=(d.physics/tot)*bh, hc=(d.chemistry/tot)*bh, hm=(d.maths/tot)*bh;
    tv += `<rect x="${x}" y="${y}" width="84" height="${hm}" fill="#D97706"/>`;
    tv += `<rect x="${x}" y="${y+hm}" width="84" height="${hc}" fill="#0D9488"/>`;
    tv += `<rect x="${x}" y="${y+hm+hc}" width="84" height="${hp}" fill="#1A73E8"/>`;
    tv += `<text x="${x+42}" y="${y-6}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#0F172A">${tot.toLocaleString()} Qs</text>`;
    tv += `<text x="${x+42}" y="156" text-anchor="middle" font-size="11" font-weight="700" fill="#1E293B">${yr}</text>`;
    tv += `<text x="${x+42}" y="170" text-anchor="middle" font-size="9" fill="#64748B">${d.shifts} shifts</text>`;
  });
  tv += `</svg>`;
  document.getElementById('trainingChart').innerHTML = tv;
}

// BOOT
initOverview();
initAnalytics();
renderChapterTable();
initTrends();
initGuide();
renderCompare();
window.addEventListener('load', () => renderMathSafe(document.body));
</script>
</body>
</html>
'''

out_html = REPORT_DIR / 'JEE_2025_Blind_Backtest_Report.html'
final_html = HTML.replace('__JSON_PAYLOAD__', json_payload)
out_html.write_text(final_html, encoding='utf-8')
print(f'Wrote upgraded interactive app: {out_html} ({len(final_html):,} bytes)')
