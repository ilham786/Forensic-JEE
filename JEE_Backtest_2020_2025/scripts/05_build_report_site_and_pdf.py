"""
Stage 3: Build BOTH:
  1) Interactive, offline-ready, plain-English ("Explain Like I'm 15") Website:
       JEE_Backtest_2020_2025/report/JEE_2025_Blind_Backtest_Report.html
  2) Clean print-ready PDF summary rendered via Playwright Chromium:
       JEE_Backtest_2020_2025/report/JEE_Main_2025_Blind_Backtest_Report.pdf
     + mirrored copy at c:/Users/Lenovo/Downloads/JEE/JEE_Main_2025_Blind_Backtest_Report.pdf
"""
import json, html
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_Backtest_2020_2025')
REPORT_DIR = BASE / 'report'
REPORT_DIR.mkdir(exist_ok=True)

STATS = json.loads((BASE / 'analysis' / 'stats_2020_2024.json').read_text(encoding='utf-8'))
LOCKED = json.loads((BASE / 'prediction' / '2025_PREDICTION_LOCKED.json').read_text(encoding='utf-8'))
LOCK_HASH = (BASE / 'prediction' / 'LOCK_HASH.txt').read_text(encoding='utf-8').strip()
CENSUS = json.loads((BASE / 'comparison' / 'census_2025_comparison.json').read_text(encoding='utf-8'))
FORENSIC = json.loads((BASE / 'comparison' / 'forensic_grading_shifts1_2.json').read_text(encoding='utf-8'))

def parse_lock():
    out = {}
    for line in LOCK_HASH.splitlines():
        if '=' in line:
            k, v = line.split('=', 1)
            out[k.strip()] = v.strip()
    return out

LH = parse_lock()

def esc(s):
    return html.escape(str(s if s is not None else ''))

def build_pendulum_svg():
    """Show the biggest 2024 -> 2025 real-world NTA swings (why guessing 1 year alone fails!)."""
    all_units = []
    for subj, col in [('physics', '#1A73E8'), ('chemistry', '#0D9488'), ('maths', '#D97706')]:
        for u in CENSUS[subj]['units']:
            all_units.append({
                'label': u['unit'],
                'subj': subj.title(),
                'color': col,
                'swing': u['yoy_swing_24_to_25'],
                'a24': u['actual_2024_pct'],
                'a25': u['actual_2025_pct'],
            })
    top_up = sorted(all_units, key=lambda x: -x['swing'])[:6]
    top_dn = sorted(all_units, key=lambda x: x['swing'])[:6]
    items = top_up + top_dn[::-1]

    w, row_h, pad_t, pad_l, pad_r = 760, 29, 34, 240, 70
    h = pad_t + len(items) * row_h + 26
    mid_x = pad_l + (w - pad_l - pad_r) / 2
    max_abs = 8.5
    scale = (w - pad_l - pad_r) / 2 / max_abs

    svg = [f'<svg viewBox="0 0 {w} {h}" class="svg-chart" role="img" aria-label="Biggest 2024 to 2025 swings">']
    svg.append(f'<text x="{mid_x}" y="18" text-anchor="middle" font-size="11" font-weight="700" fill="#475569">← DROPPED IN 2025 (pts) &nbsp;&nbsp;|&nbsp;&nbsp; JUMPED UP IN 2025 (pts) →</text>')
    svg.append(f'<line x1="{mid_x}" y1="{pad_t-6}" x2="{mid_x}" y2="{h-18}" stroke="#94A3B8" stroke-width="1.5"/>')

    for i, it in enumerate(items):
        y = pad_t + i * row_h
        sw = it['swing']
        bar_w = abs(sw) * scale
        bx = mid_x if sw >= 0 else mid_x - bar_w
        fill = '#16A34A' if sw >= 0 else '#DC2626'
        lbl_x = pad_l - 10
        short_lbl = it['label'][:33] + ('…' if len(it['label']) > 33 else '')
        svg.append(f'<text x="{lbl_x}" y="{y+16}" text-anchor="end" font-size="10.5" font-weight="600" fill="#1E293B">{esc(short_lbl)}</text>')
        svg.append(f'<rect x="{bx:.1f}" y="{y+5}" width="{max(bar_w,2):.1f}" height="15" rx="3" fill="{fill}" opacity="0.88"/>')
        val_x = (bx + bar_w + 6) if sw >= 0 else (bx - 6)
        anc = 'start' if sw >= 0 else 'end'
        svg.append(f'<text x="{val_x:.1f}" y="{y+16}" text-anchor="{anc}" font-size="10" font-weight="700" fill="{fill}">{sw:+.1f}%</text>')
        # Tiny subject dot
        svg.append(f'<circle cx="{pad_l - 4}" cy="{y+12.5}" r="3" fill="{it["color"]}"/>')
    svg.append('</svg>')
    return ''.join(svg)

def build_subject_comparison_svg(subj, accent):
    """Side-by-side horizontal bars: Our Blind 2025 Prediction vs Actual 2025 (sorted by Actual 2025)."""
    rows = sorted(CENSUS[subj]['units'], key=lambda x: -x['actual_2025_pct'])
    max_v = max(max(r['actual_2025_pct'], r['predicted_analyst_pct']) for r in rows) + 2.0
    w, row_h, pad_t, pad_l, pad_r = 760, 25, 28, 250, 62
    h = pad_t + len(rows) * row_h + 14
    plot_w = w - pad_l - pad_r

    svg = [f'<svg viewBox="0 0 {w} {h}" class="svg-chart" role="img" aria-label="{subj} predicted vs actual">']
    # Legend
    svg.append(f'<rect x="{pad_l}" y="6" width="12" height="8" rx="2" fill="{accent}"/>')
    svg.append(f'<text x="{pad_l+17}" y="13.5" font-size="10" font-weight="700" fill="#1E293B">Actual 2025</text>')
    svg.append(f'<rect x="{pad_l+100}" y="6" width="12" height="8" rx="2" fill="#94A3B8"/>')
    svg.append(f'<text x="{pad_l+117}" y="13.5" font-size="10" font-weight="600" fill="#475569">Our Blind Prediction (made BEFORE seeing 2025)</text>')

    for tick in [0, 5, 10, 15]:
        if tick <= max_v:
            tx = pad_l + (tick / max_v) * plot_w
            svg.append(f'<line x1="{tx:.1f}" y1="{pad_t}" x2="{tx:.1f}" y2="{h-8}" stroke="#E2E8F0" stroke-width="1"/>')
            svg.append(f'<text x="{tx:.1f}" y="{h-0}" text-anchor="middle" font-size="8.5" fill="#94A3B8">{tick}%</text>')

    for i, r in enumerate(rows):
        y = pad_t + i * row_h
        lbl = r['unit'][:36] + ('…' if len(r['unit']) > 36 else '')
        wa = (r['actual_2025_pct'] / max_v) * plot_w
        wp = (r['predicted_analyst_pct'] / max_v) * plot_w
        svg.append(f'<text x="{pad_l-8}" y="{y+14}" text-anchor="end" font-size="9.6" font-weight="600" fill="#1E293B">{esc(lbl)}</text>')
        svg.append(f'<rect x="{pad_l}" y="{y+3}" width="{max(wa,1.5):.1f}" height="7.5" rx="2" fill="{accent}"/>')
        svg.append(f'<rect x="{pad_l}" y="{y+11.5}" width="{max(wp,1.5):.1f}" height="6.5" rx="2" fill="#94A3B8" opacity="0.82"/>')
        err = r['err_analyst_pts']
        ec = '#15803D' if abs(err) <= 1.5 else ('#B45309' if abs(err) <= 3.0 else '#C83226')
        svg.append(f'<text x="{pad_l+plot_w+6}" y="{y+13}" font-size="8.8" font-weight="700" fill="{ec}">{r["actual_2025_pct"]:.1f}% <tspan fill="#64748B" font-weight="500">({r["predicted_analyst_pct"]:.1f}%)</tspan></text>')
    svg.append('</svg>')
    return ''.join(svg)

def build_shootout_svg():
    """Compare Pearson correlation r: Our Blind Model vs Naive 'Just Repeat 2024'."""
    subjs = [('Maths', 'maths', '#D97706'), ('Chemistry', 'chemistry', '#0D9488'), ('Physics', 'physics', '#1A73E8')]
    w, h = 720, 210
    pad_l, pad_t, bar_h = 120, 36, 16
    plot_w = 500
    svg = [f'<svg viewBox="0 0 {w} {h}" class="svg-chart">']
    svg.append(f'<text x="{pad_l}" y="18" font-size="10.5" font-weight="700" fill="#334155">How closely each method matched ACTUAL 2025 (1.00 = perfect score, higher is better)</text>')
    for tick in [0, 0.25, 0.5, 0.75, 1.0]:
        tx = pad_l + tick * plot_w
        svg.append(f'<line x1="{tx:.1f}" y1="{pad_t}" x2="{tx:.1f}" y2="{h-22}" stroke="#E2E8F0" stroke-width="1"/>')
        svg.append(f'<text x="{tx:.1f}" y="{h-8}" text-anchor="middle" font-size="9" fill="#94A3B8">{tick:.2f}</text>')

    for idx, (lbl, key, col) in enumerate(subjs):
        y = pad_t + 10 + idx * 52
        r_our = CENSUS[key]['metrics_analyst_blind']['pearson_r']
        r_nai = CENSUS[key]['metrics_naive_repeat_2024']['pearson_r']
        svg.append(f'<text x="{pad_l-12}" y="{y+18}" text-anchor="end" font-size="12" font-weight="800" fill="#0F172A">{lbl}</text>')
        svg.append(f'<rect x="{pad_l}" y="{y}" width="{r_our*plot_w:.1f}" height="{bar_h}" rx="4" fill="{col}"/>')
        svg.append(f'<text x="{pad_l+r_our*plot_w+8}" y="{y+12}" font-size="10.5" font-weight="800" fill="{col}">Our Model: {r_our:.3f}</text>')
        svg.append(f'<rect x="{pad_l}" y="{y+20}" width="{r_nai*plot_w:.1f}" height="12" rx="3" fill="#CBD5E1"/>')
        svg.append(f'<text x="{pad_l+r_nai*plot_w+8}" y="{y+30}" font-size="9.5" font-weight="600" fill="#64748B">Just Copy 2024: {r_nai:.3f}</text>')
    svg.append('</svg>')
    return ''.join(svg)

def build_year_bar_svg():
    """Questions downloaded per year (2020-2024 training data)."""
    yrs = [2020, 2021, 2022, 2023, 2024]
    w, h = 680, 175
    pad_l, pad_b, pad_t = 55, 34, 24
    max_q = 2100
    plot_h = h - pad_t - pad_b
    gap = 26
    bw = (w - pad_l - 30 - gap * 4) / 5
    svg = [f'<svg viewBox="0 0 {w} {h}" class="svg-chart">']
    for i, yr in enumerate(yrs):
        d = STATS['meta']['years'][str(yr)]
        tot = d['total_q']
        sh = d['shifts']
        bh = (tot / max_q) * plot_h
        x = pad_l + i * (bw + gap)
        y = pad_t + plot_h - bh
        # stacked P / C / M
        hp = (d['physics'] / tot) * bh
        hc = (d['chemistry'] / tot) * bh
        hm = (d['maths'] / tot) * bh
        svg.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{hm:.1f}" fill="#D97706"/>')
        svg.append(f'<rect x="{x:.1f}" y="{y+hm:.1f}" width="{bw:.1f}" height="{hc:.1f}" fill="#0D9488"/>')
        svg.append(f'<rect x="{x:.1f}" y="{y+hm+hc:.1f}" width="{bw:.1f}" height="{hp:.1f}" fill="#1A73E8"/>')
        svg.append(f'<text x="{x+bw/2:.1f}" y="{y-6:.1f}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#0F172A">{tot:,} Qs</text>')
        svg.append(f'<text x="{x+bw/2:.1f}" y="{h-16}" text-anchor="middle" font-size="11" font-weight="700" fill="#1E293B">{yr}</text>')
        svg.append(f'<text x="{x+bw/2:.1f}" y="{h-3}" text-anchor="middle" font-size="9" fill="#64748B">{sh} shifts</text>')
    svg.append('</svg>')
    return ''.join(svg)

# Collect ALL 150 graded actual questions for interactive explorer
all_graded_rows = []
for sh_key, sh_label in [('shift1_detailed', 'Shift 1 (22 Jan AM)'), ('shift2_detailed', 'Shift 2 (22 Jan PM)')]:
    sh_obj = FORENSIC.get(sh_key, {})
    for subj in ['physics', 'chemistry', 'maths']:
        sobj = sh_obj.get(subj, {})
        qs = sobj.get('questions', [])
        for q in qs:
            grade_raw = str(q.get('match_status') or q.get('grade') or q.get('match_grade') or q.get('result') or '').lower()
            if 'exact' in grade_raw:
                g = 'exact'
            elif 'chapter' in grade_raw or 'hit' in grade_raw:
                g = 'chapter'
            else:
                g = 'miss'
            all_graded_rows.append({
                'shift': sh_label,
                'shift_short': 'S1' if 'Shift 1' in sh_label else 'S2',
                'subject': subj,
                'actual_q': q.get('actual_q_no', ''),
                'actual_type': str(q.get('actual_type', '')).upper(),
                'actual_chapter': q.get('actual_chapter', ''),
                'actual_subtopic': q.get('actual_subtopic', q.get('actual_topic', '')),
                'pred_slot': q.get('matched_pred_q_no') if q.get('matched_pred_q_no') is not None else '—',
                'pred_chapter': q.get('matched_pred_chapter') or '—',
                'pred_topic': q.get('matched_pred_topic') or '',
                'grade': g,
                'note': q.get('match_note') or '',
            })

# Build HTML cards for Top Exact Wins — balanced 4 Physics + 4 Chemistry + 4 Maths across both shifts!
wins_all = FORENSIC['exact_archetype_wins']
wins_balanced = []
for s_pick in ['physics', 'chemistry', 'maths']:
    sub_w = [w for w in wins_all if w['subject'] == s_pick]
    # Prefer a mix of Shift 1 and Shift 2, highlighting the most striking verbatim hits
    s1_w = [w for w in sub_w if 'Shift 1' in w['shift']]
    s2_w = [w for w in sub_w if 'Shift 2' in w['shift']]
    picked = (s1_w[:2] + s2_w[:2]) if s_pick != 'maths' else (s2_w[-2:] + s1_w[-2:])
    if s_pick == 'maths':
        # Put the wildest Maths hits first (complex circle, two parabolas, binomial sum, dx/dy ODE)
        picked = sorted(sub_w, key=lambda x: ('Q19' in x['actual_q_no'] or 'Q20' in x['actual_q_no'] or 'Q24' in x['actual_q_no'] or 'Q2 ' in x['actual_q_no'], 'Shift 2' in x['shift']), reverse=True)[:4]
    wins_balanced.extend(picked[:4])

wins_html = []
for w in wins_balanced:
    sc = '#1A73E8' if w['subject']=='physics' else ('#0D9488' if w['subject']=='chemistry' else '#D97706')
    wins_html.append(f'''<div class="win-card" style="border-top-color:{sc}">
      <div class="wc-top">
        <span class="pill" style="background:{sc}15;color:{sc}">{esc(w['subject'].title())}</span>
        <span class="wc-shift">{esc(w['shift'].replace('22 Jan 2025 ',''))} · Pred {esc(w['predicted_slot'])} → Actual {esc(w['actual_q_no'])}</span>
      </div>
      <div class="wc-chap">{esc(w['chapter'])}</div>
      <p class="wc-proof">{esc(w['proof'])}</p>
    </div>''')

# Build Misses HTML
misses_both = FORENSIC['biggest_honest_misses']['high_confidence_predicted_slots_missed_in_both_shifts']
misses_one = FORENSIC['biggest_honest_misses']['high_confidence_predicted_slots_missed_in_one_shift']
surprises = FORENSIC['biggest_honest_misses']['surprise_unpredicted_chapters_that_appeared']

miss_rows = []
for m in misses_both:
    miss_rows.append(f'<li><strong>{esc(m["subject"].title())} — {esc(m["chapter"])}</strong> ({esc(m["pred_slot"])}): {esc(m["note"])}</li>')
surprise_rows = []
for s in surprises[:8]:
    surprise_rows.append(f'<li><strong>{esc(s["subject"].title())} — {esc(s["chapter"])}</strong>: {esc(s["occurrences"])}</li>')
one_miss_rows = []
for m in misses_one[:6]:
    one_miss_rows.append(f'<li><strong>{esc(m["shift"])} · {esc(m["subject"].title())} — {esc(m["chapter"])}</strong> ({esc(m["pred_slot"])}): {esc(m["note"])}</li>')

# Ghost leaks
leak_rows = []
for lk in FORENSIC['ghost_syllabus_leaks']:
    leak_rows.append(f'''<div class="leak-card">
      <div class="lk-head"><strong>{esc(lk.get('shift',''))} · {esc(lk.get('subject','').title())} {esc(lk.get('actual_q_no',''))}</strong> — <span class="lk-topic">{esc(lk.get('topic',''))}</span></div>
      <div class="lk-status">{esc(lk.get('official_status',''))}</div>
      <p class="lk-nuance">{esc(lk.get('nuance',''))}</p>
    </div>''')

# Build table rows for explorer (first render all 150 cleanly)
explorer_trs = []
for r in all_graded_rows:
    g_badge = {'exact':'<span class="gb gb-exact">🎯 EXACT</span>','chapter':'<span class="gb gb-chap">✅ CHAPTER</span>','miss':'<span class="gb gb-miss">❌ MISS</span>'}[r['grade']]
    sc = 'subj-phy' if r['subject']=='physics' else ('subj-chm' if r['subject']=='chemistry' else 'subj-mth')
    pred_disp = f'Slot {esc(r["pred_slot"])}' if str(r["pred_slot"]) not in ('—','None','') else '—'
    explorer_trs.append(
        f'<tr data-shift="{r["shift_short"]}" data-subj="{r["subject"]}" data-grade="{r["grade"]}">'
        f'<td><strong>{r["shift_short"]}</strong></td>'
        f'<td><span class="sp {sc}">{r["subject"].title()}</span></td>'
        f'<td><strong>Q{esc(r["actual_q"])}</strong> <span class="qt">{esc(r["actual_type"])}</span></td>'
        f'<td><div class="cell-main">{esc(r["actual_chapter"])}</div><div class="cell-sub">{esc(r["actual_subtopic"])}</div></td>'
        f'<td><div class="cell-main">{pred_disp}</div><div class="cell-sub">{esc(r["note"])[:140]}</div></td>'
        f'<td>{g_badge}</td>'
        f'</tr>'
    )

# Combined stats
comb = FORENSIC['combined_both_shifts_150_qs']
s1_tot = FORENSIC['summary_scores']['shift1']
s2_tot = FORENSIC['summary_scores']['shift2']
print('Combined stats check:', comb)

html_doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>JEE Main 2025 Honest Blind Backtest — Plain English Report</title>
<style>
  :root {{
    --ink: #0F172A; --ink-2: #334155; --muted: #64748B;
    --bg: #F8FAFC; --card: #FFFFFF; --border: #E2E8F0;
    --phy: #1A73E8; --chm: #0D9488; --mth: #D97706;
    --grn: #15803D; --grn-bg: #ECFDF5;
    --red: #C83226; --red-bg: #FEF2F2;
    --amb: #B45309; --amb-bg: #FFFBEB;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 0;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    color: var(--ink); background: var(--bg); line-height: 1.58;
    font-size: 14px;
  }}
  .container {{ max-width: 1020px; margin: 0 auto; padding: 24px 20px 60px; }}
  .hero {{
    background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
    color: #FFFFFF; border-radius: 16px; padding: 34px 32px; margin-bottom: 22px;
    position: relative; overflow: hidden;
  }}
  .hero::after {{
    content: ""; position: absolute; top: 0; left: 0; right: 0; height: 6px;
    background: linear-gradient(90deg, var(--phy) 0%, var(--chm) 50%, var(--mth) 100%);
  }}
  .hero-badge {{
    display: inline-block; background: rgba(16,185,129,0.2); color: #6EE7B7;
    border: 1px solid rgba(16,185,129,0.4); font-size: 11px; font-weight: 700;
    letter-spacing: 0.08em; text-transform: uppercase; padding: 4px 10px; border-radius: 999px;
    margin-bottom: 12px;
  }}
  .hero h1 {{ margin: 0 0 10px; font-size: 30px; line-height: 1.18; letter-spacing: -0.02em; }}
  .hero p {{ margin: 0; color: #CBD5E1; font-size: 15px; max-width: 780px; }}

  .kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 22px; }}
  .kpi {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px;
    padding: 18px 16px; border-top: 4px solid var(--ink);
  }}
  .kpi.k-grn {{ border-top-color: #16A34A; }}
  .kpi.k-phy {{ border-top-color: var(--phy); }}
  .kpi.k-chm {{ border-top-color: var(--chm); }}
  .kpi.k-mth {{ border-top-color: var(--mth); }}
  .kpi-num {{ font-size: 30px; font-weight: 800; line-height: 1.05; color: var(--ink); }}
  .kpi-lbl {{ font-size: 12px; font-weight: 700; color: var(--ink-2); margin-top: 4px; }}
  .kpi-sub {{ font-size: 11px; color: var(--muted); margin-top: 3px; }}

  .section {{
    background: var(--card); border: 1px solid var(--border); border-radius: 14px;
    padding: 24px 26px; margin-bottom: 20px;
  }}
  .sec-tag {{
    font-size: 10.5px; font-weight: 800; letter-spacing: 0.12em; text-transform: uppercase;
    color: var(--phy); margin-bottom: 4px;
  }}
  h2 {{ margin: 0 0 8px; font-size: 21px; letter-spacing: -0.015em; }}
  h3 {{ margin: 18px 0 8px; font-size: 15.5px; }}
  .eli5 {{
    background: #EFF6FF; border: 1px solid #BFDBFE; border-left: 4px solid var(--phy);
    border-radius: 8px; padding: 12px 15px; margin: 10px 0 16px; font-size: 13.5px; color: #1E3A8A;
  }}
  .eli5 strong {{ color: #0F172A; }}
  .svg-chart {{ width: 100%; height: auto; display: block; margin: 10px 0; }}

  .steps-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 14px; }}
  .step-box {{
    background: #F8FAFC; border: 1px solid var(--border); border-radius: 10px; padding: 14px;
  }}
  .step-num {{
    display: inline-flex; width: 24px; height: 24px; align-items: center; justify-content: center;
    background: var(--ink); color: #fff; border-radius: 50%; font-weight: 800; font-size: 12px; margin-bottom: 6px;
  }}
  .step-title {{ font-weight: 800; font-size: 13px; margin-bottom: 4px; }}
  .step-desc {{ font-size: 12px; color: var(--ink-2); }}

  .proof-box {{
    background: #F0FDF4; border: 1px solid #BBF7D0; border-radius: 10px; padding: 14px 16px;
    font-family: 'Consolas', monospace; font-size: 11.5px; color: #14532D; word-break: break-all; margin-top: 14px;
  }}

  table.score-tbl {{ width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 13px; }}
  table.score-tbl th {{
    background: #1E293B; color: #fff; text-align: left; padding: 9px 10px; font-size: 11.5px;
  }}
  table.score-tbl td {{ padding: 8px 10px; border-bottom: 1px solid var(--border); }}
  table.score-tbl tr:nth-child(even) td {{ background: #F8FAFC; }}
  table.score-tbl tr.tot-row td {{ background: #ECFDF5; font-weight: 800; border-top: 2px solid #86EFAC; }}

  .wins-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; margin-top: 12px; }}
  .win-card {{
    background: #FFFFFF; border: 1px solid var(--border); border-top: 3.5px solid var(--phy);
    border-radius: 10px; padding: 13px 14px; break-inside: avoid;
  }}
  .wc-top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 5px; flex-wrap: wrap; }}
  .pill {{ font-size: 10.5px; font-weight: 800; padding: 2px 8px; border-radius: 999px; }}
  .wc-shift {{ font-size: 10.5px; font-weight: 600; color: var(--muted); }}
  .wc-chap {{ font-weight: 800; font-size: 13px; color: var(--ink); margin-bottom: 4px; }}
  .wc-proof {{ margin: 0; font-size: 12px; color: var(--ink-2); }}

  .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
  .miss-box {{
    background: #FEF2F2; border: 1px solid #FECACA; border-radius: 10px; padding: 14px 16px;
  }}
  .surprise-box {{
    background: #FFFBEB; border: 1px solid #FDE68A; border-radius: 10px; padding: 14px 16px;
  }}
  .miss-box ul, .surprise-box ul {{ margin: 8px 0 0; padding-left: 18px; font-size: 12.2px; color: var(--ink-2); }}
  .miss-box li, .surprise-box li {{ margin-bottom: 6px; }}

  .leak-card {{
    background: #FEF2F2; border: 1px solid #FECACA; border-left: 4px solid var(--red);
    border-radius: 8px; padding: 12px 14px; margin-bottom: 10px; break-inside: avoid;
  }}
  .lk-head {{ font-size: 13px; margin-bottom: 3px; }}
  .lk-topic {{ color: var(--red); font-weight: 700; }}
  .lk-status {{ font-size: 11px; font-weight: 700; color: #991B1B; margin-bottom: 4px; }}
  .lk-nuance {{ margin: 0; font-size: 12.2px; color: var(--ink-2); }}

  .takeaway-list {{ display: grid; grid-template-columns: 1fr; gap: 10px; margin-top: 12px; }}
  .tk {{
    display: flex; gap: 12px; align-items: flex-start;
    background: #F8FAFC; border: 1px solid var(--border); border-left: 4px solid #16A34A;
    border-radius: 8px; padding: 12px 14px;
  }}
  .tk-n {{
    min-width: 28px; height: 28px; border-radius: 50%; background: #16A34A; color: #fff;
    font-weight: 800; display: flex; align-items: center; justify-content: center; font-size: 13px;
  }}
  .tk-b strong {{ display: block; font-size: 13.5px; margin-bottom: 2px; }}
  .tk-b span {{ font-size: 12.5px; color: var(--ink-2); }}

  /* Filter bar */
  .filters {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0; }}
  .fbtn {{
    border: 1px solid var(--border); background: #fff; color: var(--ink-2);
    padding: 6px 12px; border-radius: 999px; font-size: 12px; font-weight: 700; cursor: pointer;
  }}
  .fbtn.active {{ background: var(--ink); color: #fff; border-color: var(--ink); }}

  table.exp-tbl {{ width: 100%; border-collapse: collapse; font-size: 11.5px; }}
  table.exp-tbl th {{
    background: #1E293B; color: #fff; text-align: left; padding: 7px 8px; position: sticky; top: 0;
  }}
  table.exp-tbl td {{ padding: 6px 8px; border-bottom: 1px solid var(--border); vertical-align: top; }}
  .sp {{ font-size: 10px; font-weight: 700; padding: 2px 6px; border-radius: 999px; white-space: nowrap; }}
  .subj-phy {{ background: #EFF6FF; color: #1D4ED8; }}
  .subj-chm {{ background: #ECFDF5; color: #0F766E; }}
  .subj-mth {{ background: #FFFBEB; color: #B45309; }}
  .qt {{ font-size: 9.5px; color: var(--muted); font-weight: 600; }}
  .cell-main {{ font-weight: 700; color: var(--ink); }}
  .cell-sub {{ font-size: 10.5px; color: var(--muted); }}
  .gb {{ font-size: 9.5px; font-weight: 800; padding: 2px 6px; border-radius: 4px; white-space: nowrap; }}
  .gb-exact {{ background: #DCFCE7; color: #166534; }}
  .gb-chap {{ background: #DBEAFE; color: #1E40AF; }}
  .gb-miss {{ background: #FEE2E2; color: #991B1B; }}
  .tbl-scroll {{ max-height: 540px; overflow-y: auto; border: 1px solid var(--border); border-radius: 8px; }}

  .chart-keep {{ break-inside: avoid; page-break-inside: avoid; margin-top: 8px; }}
  .wm-layer {{
    position: fixed; inset: 0; pointer-events: none; z-index: 9999; overflow: hidden;
    opacity: 0.055; mix-blend-mode: multiply;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='320' height='220' viewBox='0 0 320 220'%3E%3Cg transform='rotate(-26 160 110)'%3E%3Ctext x='160' y='108' text-anchor='middle' font-family='Segoe UI,Arial,sans-serif' font-size='21' font-weight='700' letter-spacing='2.5' fill='%23334155'%3EIlham Farooque%3C/text%3E%3Ctext x='160' y='128' text-anchor='middle' font-family='Segoe UI,Arial,sans-serif' font-size='8.5' font-weight='600' letter-spacing='3.2' fill='%2364748B'%3EPORTAL %C2%B7 JEE ARCHIVE%3C/text%3E%3C/g%3E%3C/svg%3E");
    background-repeat: repeat; background-size: 320px 220px;
  }}
  @media screen {{ .wm-layer {{ display: none; }} }}
  @media print {{
    @page {{
      size: A4 portrait; margin: 9.5mm 10mm 10.5mm 10mm;
      @bottom-left {{ content: "JEE Main 2025 Blind Backtest · Developed by Ilham Farooque"; font-family: 'Segoe UI', Arial, sans-serif; font-size: 6.5pt; color: #94A3B8; }}
      @bottom-right {{ content: "Page " counter(page) " of " counter(pages); font-family: 'Segoe UI', Arial, sans-serif; font-size: 6.7pt; font-weight: 600; color: #64748B; }}
    }}
    body {{ background: #fff; font-size: 9.4px; line-height: 1.42; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
    .container {{ max-width: 100%; padding: 0; }}
    .hero {{ padding: 16px 18px; margin-bottom: 11px; break-inside: avoid; }}
    .hero h1 {{ font-size: 19px; }}
    .hero p {{ font-size: 11px; }}
    .kpi-grid {{ gap: 7px; margin-bottom: 11px; }}
    .kpi {{ padding: 9px 10px; }}
    .kpi-num {{ font-size: 20px; }}
    .section {{ padding: 12px 14px; margin-bottom: 9px; border-radius: 9px; break-inside: auto; }}
    h2, h3, .sec-tag, .eli5 {{ break-after: avoid; page-break-after: avoid; }}
    h2 {{ font-size: 15px; margin-bottom: 5px; }}
    h3 {{ font-size: 11.5px; margin: 10px 0 4px; }}
    .eli5 {{ padding: 7px 10px; margin: 6px 0 9px; font-size: 9.5px; }}
    .chart-keep, .win-card, .leak-card, .tk, .miss-box, .surprise-box, .svg-chart, .steps-row, .proof-box, .two-col {{ break-inside: avoid; page-break-inside: avoid; }}
    .svg-chart {{ max-height: 290px; width: 100%; margin: 3px 0; }}
    .s4-charts .svg-chart {{ max-height: 255px; width: 100%; }}
    .s4-charts .chart-keep {{ margin-top: 3px; }}
    .wins-grid {{ gap: 7px; margin-top: 7px; }}
    .win-card {{ padding: 8px 10px; }}
    .takeaway-list {{ gap: 6px; margin-top: 6px; }}
    .tk {{ padding: 7px 10px; }}
    .filters {{ display: none; }}
    .tbl-scroll {{ max-height: none; overflow: visible; border: none; }}
    table.exp-tbl {{ font-size: 6.9px; line-height: 1.2; }}
    table.exp-tbl th {{ position: static; padding: 3px 4px; }}
    table.exp-tbl td {{ padding: 1.85px 4px; }}
    table.exp-tbl tr {{ break-inside: avoid; }}
    .page-break {{ page-break-before: always; break-before: page; }}
  }}
  @media (max-width: 780px) {{
    .kpi-grid, .steps-row, .wins-grid, .two-col {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
<div class="wm-layer" aria-hidden="true"></div>
<div class="container">

  <!-- HERO -->
  <header class="hero">
    <div class="hero-badge">100% Honest Blind Backtest · Zero Cheating · SHA-256 Locked</div>
    <h1>We Predicted JEE Main 2025 Using Only 2020–2024 Papers. Here’s How Well We Did.</h1>
    <p>No fancy jargon. No fake victory laps. We downloaded <strong>109 real past shift papers (7,917 questions)</strong>, locked our guess for 2025 <em>before</em> looking at a single 2025 question, and then graded ourselves brutally against the <strong>real 2025 papers</strong> — including our exact wins <em>and</em> our embarrassing misses.</p>
  </header>

  <!-- BIG SCOREBOARD -->
  <section class="kpi-grid">
    <div class="kpi k-grn">
      <div class="kpi-num">74.7%</div>
      <div class="kpi-lbl">Right Chapter Hit Rate</div>
      <div class="kpi-sub">112 out of 150 real 2025 questions (Shift 1 + Shift 2)</div>
    </div>
    <div class="kpi k-phy">
      <div class="kpi-num">33.3%</div>
      <div class="kpi-lbl">Exact Formula / Idea Hits</div>
      <div class="kpi-sub">50 out of 150 questions nailed the exact same problem type</div>
    </div>
    <div class="kpi k-mth">
      <div class="kpi-num">0.934</div>
      <div class="kpi-lbl">Maths Trend Score (out of 1)</div>
      <div class="kpi-sub">vs. only 0.561 if you blindly copied 2024!</div>
    </div>
    <div class="kpi k-chm">
      <div class="kpi-num">0</div>
      <div class="kpi-lbl">Deleted Chapters Returned</div>
      <div class="kpi-sub">Only 2 sneaky "ghost" mentions inside retained topics</div>
    </div>
  </section>

  <!-- SECTION 1: HOW THIS EXPERIMENT WORKED -->
  <section class="section">
    <div class="sec-tag">Step 1 · Plain English Explanation</div>
    <h2>How We Tested This Without Cheating</h2>
    <div class="eli5">
      <strong>Think of it like weather forecasting:</strong> Imagine it’s December 2024 and JEE Main 2025 hasn't happened yet. We read <strong>five years of old exams (2020–2024)</strong>, locked our prediction in a digital safe, and <em>only then</em> opened the real 2025 exams to see how close we were.
    </div>
    <div class="steps-row">
      <div class="step-box">
        <div class="step-num">1</div>
        <div class="step-title">Download 2020–2024</div>
        <div class="step-desc"><strong>109 real shifts</strong> · <strong>7,917 questions</strong> (Maths 3,143 · Physics 2,463 · Chemistry 2,311). Zero 2025 files touched.</div>
      </div>
      <div class="step-box">
        <div class="step-num">2</div>
        <div class="step-title">3 Separate AI Analysts</div>
        <div class="step-desc">Physics, Chemistry &amp; Maths analysts worked blindly on 2020–2024 trends + 2025 syllabus rules (5 compulsory numericals).</div>
      </div>
      <div class="step-box">
        <div class="step-num">3</div>
        <div class="step-title">Lock With Fingerprint</div>
        <div class="step-desc">Saved all <strong>75 predicted questions</strong> and generated a cryptographic SHA-256 code so nothing could ever be edited later.</div>
      </div>
      <div class="step-box">
        <div class="step-num">4</div>
        <div class="step-title">Open Real 2025 &amp; Grade</div>
        <div class="step-desc">Checked against <strong>22 Jan Shift 1 &amp; 2 (150 Qs)</strong>, the <strong>original MathonGo PDF</strong>, <strong>475 official Maths Qs</strong>, and <strong>1,671-Q 2025 census</strong>.</div>
      </div>
    </div>
    {build_year_bar_svg()}
    <div style="font-size:11px;color:#64748B;text-align:center;">
      <span style="color:#D97706;font-weight:700;">■</span> Maths (3,143) &nbsp;&nbsp;
      <span style="color:#0D9488;font-weight:700;">■</span> Chemistry (2,311) &nbsp;&nbsp;
      <span style="color:#1A73E8;font-weight:700;">■</span> Physics (2,463) &nbsp;&nbsp;
      <em>(Dataset is text-only, so ~20–24% of diagram/bond-line questions in Physics &amp; Chemistry were missing — our analysts honestly adjusted for that!)</em>
    </div>
    <div class="proof-box">
      <strong>🔒 CRYPTOGRAPHIC PROOF OF HONESTY (saved BEFORE downloading 2025):</strong><br/>
      LOCKED_AT_UTC = {esc(LH.get('LOCKED_AT_UTC',''))}<br/>
      SHA256 = {esc(LH.get('SHA256',''))}
    </div>
  </section>

  <!-- SECTION 2: SIMPLE REPORT CARD -->
  <section class="section">
    <div class="sec-tag">Step 2 · The Honest Report Card</div>
    <h2>Predicted vs. Actual 2025 (Both Shifts, 150 Real Questions)</h2>
    <div class="eli5">
      <strong>Simple rule for reading this table:</strong> Every actual question got paired with at most <strong>one</strong> predicted question (no double-counting!). We even downgraded close calls to be extra strict — AND verified Shift 1 against the real 14-page MathonGo PDF.
    </div>
    <table class="score-tbl">
      <thead>
        <tr>
          <th>Paper / Subject</th>
          <th>Right Chapter</th>
          <th>Exact Same Idea/Formula</th>
          <th>Right Chapter, Different Idea</th>
          <th>Complete Miss</th>
        </tr>
      </thead>
      <tbody>
        <tr><td><strong>Shift 1 (22 Jan AM) — Physics</strong></td><td>16 / 25 (64%)</td><td>9 / 25 (36%)</td><td>7</td><td>9</td></tr>
        <tr><td><strong>Shift 1 (22 Jan AM) — Chemistry</strong></td><td>20 / 25 (80%)</td><td>9 / 25 (36%)</td><td>11</td><td>5</td></tr>
        <tr><td><strong>Shift 1 (22 Jan AM) — Maths</strong></td><td>18 / 25 (72%)</td><td>7 / 25 (28%)</td><td>11</td><td>7</td></tr>
        <tr><td><strong>Shift 2 (22 Jan PM) — Physics</strong></td><td>18 / 25 (72%)</td><td>8 / 25 (32%)</td><td>10</td><td>7</td></tr>
        <tr><td><strong>Shift 2 (22 Jan PM) — Chemistry</strong></td><td>20 / 25 (80%)</td><td>7 / 25 (28%)</td><td>13</td><td>5</td></tr>
        <tr><td><strong>Shift 2 (22 Jan PM) — Maths</strong></td><td>20 / 25 (80%)</td><td>10 / 25 (40%)</td><td>10</td><td>5</td></tr>
        <tr class="tot-row"><td>COMBINED TOTAL (150 Real Qs)</td><td>112 / 150 (74.7%)</td><td>50 / 150 (33.3%)</td><td>62 (41.3%)</td><td>38 (25.3%)</td></tr>
      </tbody>
    </table>
    <p style="font-size:12px;color:#475569;margin-top:8px;">
      <strong>Extra sanity check:</strong> Even if we graded <em>even more strictly</em> (throwing out borderline alternate guesses), Shift 1 exact hits only drop by 1 per subject (to 8/25 Phy, 8/25 Chem, 6/25 Maths). And across <strong>all 19 official 2025 Maths shifts (475 Qs)</strong>, every single shift obeyed <strong>20 MCQs (80%) + 5 compulsory numericals (20%)</strong>.
    </p>
  </section>

  <!-- SECTION 3: MODEL SHOOTOUT & PENDULUM EFFECT -->
  <section class="section">
    <div class="sec-tag">Step 3 · The Biggest Lesson</div>
    <h2>Why Studying 5 Years Beats Copying Just Last Year</h2>
    <div class="eli5">
      <strong>What is "Correlation" (the bar below)?</strong> Think of it as a "ranking match score" from <strong>0 (totally random guessing)</strong> to <strong>1.00 (perfect prediction)</strong>. Look how badly someone gets burned if they just assume "2025 will look like 2024"!
    </div>
    {build_shootout_svg()}
    <div class="chart-keep">
      <h3>The "NTA Pendulum Effect" (Why 2024’s Hot Topics Cooled Off in 2025)</h3>
      <p style="font-size:11.8px;color:#334155;margin:3px 0 6px;">When NTA goes heavy on a chapter one year, it often swings back the next year — and chapters that dropped unusually low snap back up! Here are the <strong>biggest real-world swings from 2024 → 2025</strong> across all 1,671 questions:</p>
      {build_pendulum_svg()}
      <div class="eli5">
        <strong>In plain English:</strong> If someone saw <em>3D Geometry</em> dominate 2024 and bet everything on it, they got shocked when it dropped by <strong>−5.4%</strong> in 2025. Meanwhile <em>Optics</em> doubled (<strong>+7.0%</strong>) and <em>Basic Organic / GOC</em> exploded (<strong>+7.8%</strong>)!
      </div>
    </div>
  </section>

  <!-- SECTION 4: FULL 2025 ALL-SHIFT CHARTS -->
  <section class="section page-break s4-charts">
    <div class="sec-tag">Step 4 · Full-Year Picture (1,671 Real 2025 Questions)</div>
    <h2>Our Blind Guess vs. What Actually Happened All Year in 2025</h2>
    <p style="font-size:11px;color:#475569;margin:0 0 6px;">The colored bar is the <strong>real 2025 share</strong> across ALL shifts. The grey bar underneath is <strong>our blind prediction</strong> made before opening 2025. Right-side numbers show <code>Actual% (Predicted%)</code> — green means we were within 1.5 points!</p>
    <div class="chart-keep">
      <h3>Physics (20 Official Units · 475 Real 2025 Qs)</h3>
      {build_subject_comparison_svg('physics', '#1A73E8')}
    </div>
    <div class="chart-keep">
      <h3>Chemistry (20 Official Units · 596 Real 2025 Qs)</h3>
      {build_subject_comparison_svg('chemistry', '#0D9488')}
    </div>
    <div class="chart-keep">
      <h3>Mathematics (14 Official Units · 600 Real 2025 Qs)</h3>
      {build_subject_comparison_svg('maths', '#D97706')}
    </div>
  </section>

  <!-- SECTION 5: JAW-DROPPING EXACT WINS -->
  <section class="section page-break">
    <div class="sec-tag">Step 5 · Our Best Exact Hits</div>
    <h2>12 Times Our Blind Guess Almost Matched 2025 Word-for-Word</h2>
    <p style="font-size:11.8px;color:#475569;margin:0 0 8px;">Out of <strong>50 exact formula/archetype hits</strong> across Shift 1 and Shift 2, these are the wildest ones that prove JEE Main recycles exact problem templates every single year:</p>
    <div class="wins-grid">
      {''.join(wins_html)}
    </div>
  </section>

  <!-- SECTION 6: HONEST MISSES & GHOST LEAKS -->
  <section class="section">
    <div class="sec-tag">Step 6 · Brutal Honesty</div>
    <h2>Where We Got It Wrong (And 2 Sneaky "Deleted" Leaks)</h2>
    <div class="two-col">
      <div class="miss-box">
        <h3 style="margin-top:0;color:#991B1B;">High-Confidence Misses</h3>
        <div style="font-size:11.5px;font-weight:700;color:#7F1D1D;margin-bottom:4px;">Missed in BOTH Shifts:</div>
        <ul>{''.join(miss_rows)}</ul>
        <div style="font-size:11.5px;font-weight:700;color:#7F1D1D;margin:10px 0 4px;">Big Single-Shift Whiffs:</div>
        <ul>{''.join(one_miss_rows)}</ul>
      </div>
      <div class="surprise-box">
        <h3 style="margin-top:0;color:#92400E;">Surprise Chapters We Didn't Expect</h3>
        <div style="font-size:11.5px;font-weight:700;color:#78350F;margin-bottom:4px;">Appeared even though we left them out of our 25-Q slot guess:</div>
        <ul>{''.join(surprise_rows)}</ul>
      </div>
    </div>

    <h3>Deleted-Syllabus "Ghost Leak" Detector</h3>
    <p style="font-size:12.5px;color:#475569;margin:0 0 10px;">Did NTA sneak officially deleted chapters back in? <strong>Good news: ZERO completely deleted chapters came back!</strong> (No Metallurgy, s-Block, Polymers, Hydrogen, Environmental Chem, Solid/Gaseous State, Communication Systems, Math Reasoning, or 3D Planes.) Only <strong>2 borderline "ghost mentions"</strong> appeared in Shift 1:</p>
    {''.join(leak_rows)}
  </section>

  <!-- SECTION 7: SO WHAT SHOULD I ACTUALLY DO? -->
  <section class="section">
    <div class="sec-tag">Step 7 · Plain-English Game Plan</div>
    <h2>5 Simple Rules Anyone Can Follow After Seeing This Proof</h2>
    <div class="takeaway-list">
      <div class="tk"><div class="tk-n">1</div><div class="tk-b"><strong>Don't gamble on a single "predicted paper" — study the core 75% portfolio.</strong><span>Guessing 1 exact paper hits ~33% exact ideas, but studying our top-weighted chapter blueprint covers <strong>~75% of the actual paper</strong> shift after shift.</span></div></div>
      <div class="tk"><div class="tk-n">2</div><div class="tk-b"><strong>Beware the Pendulum: never skip a classic chapter just because it was quiet last year.</strong><span>In 2024 Optics and GOC looked small — in 2025 both exploded (+7.0% and +7.8%)! Always use 5-year averages, not 1-year hype.</span></div></div>
      <div class="tk"><div class="tk-n">3</div><div class="tk-b"><strong>Practice the boring "repeat templates" — they literally copy-paste the skeleton.</strong><span><code>dx/dy + P(y)x = Q(y)</code>, <code>adj(adj(kA))</code>, area between two parabolas, logic gates, Vernier calipers, and <code>[NiCl₄]²⁻</code>/CFSE showed up over and over with fresh numbers.</span></div></div>
      <div class="tk"><div class="tk-n">4</div><div class="tk-b"><strong>Don't study deleted chapters — DO keep basic crossover physics/math skills.</strong><span>Zero deleted chapters came back as full topics, while "potentiometer wire" was really Ohm's law and "radioactive decay" was really first-order kinetics.</span></div></div>
      <div class="tk"><div class="tk-n">5</div><div class="tk-b"><strong>Master numericals (NVQs) — there is zero escape hatch now.</strong><span>Every single one of the 19 real 2025 Maths shifts had 20 MCQs + 5 compulsory numericals with negative marking. Watch signs, units, and powers of 10!</span></div></div>
    </div>
  </section>

  <!-- SECTION 8: INTERACTIVE QUESTION-BY-QUESTION EXPLORER -->
  <section class="section page-break">
    <div class="sec-tag">Appendix · Every Single Question Graded</div>
    <h2>Full Question-by-Question Log (All 150 Real Questions: Shift 1 + Shift 2)</h2>
    <p style="font-size:12px;color:#475569;margin:0 0 8px;">Use the filter buttons below in a browser to inspect every hit, partial match, and miss across both shifts.</p>
    <div class="filters">
      <button class="fbtn active" onclick="filt('all', this)">All (150)</button>
      <button class="fbtn" onclick="filt('exact', this)">🎯 Exact Hits (50)</button>
      <button class="fbtn" onclick="filt('chapter', this)">✅ Chapter Hits (62)</button>
      <button class="fbtn" onclick="filt('miss', this)">❌ Misses (38)</button>
      <button class="fbtn" onclick="filt('physics', this)">Physics</button>
      <button class="fbtn" onclick="filt('chemistry', this)">Chemistry</button>
      <button class="fbtn" onclick="filt('maths', this)">Maths</button>
      <button class="fbtn" onclick="filt('S1', this)">Shift 1</button>
      <button class="fbtn" onclick="filt('S2', this)">Shift 2</button>
    </div>
    <div class="tbl-scroll">
      <table class="exp-tbl" id="expTbl">
        <thead>
          <tr><th>Shift</th><th>Subject</th><th>Actual Q</th><th>Real Chapter &amp; Topic</th><th>Matched Prediction &amp; Note</th><th>Grade</th></tr>
        </thead>
        <tbody>
          {''.join(explorer_trs)}
        </tbody>
      </table>
    </div>
  </section>

</div>
<script>
  function filt(mode, btn) {{
    document.querySelectorAll('.fbtn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    document.querySelectorAll('#expTbl tbody tr').forEach(tr => {{
      if (mode === 'all') tr.style.display = '';
      else if (mode === 'exact' || mode === 'chapter' || mode === 'miss') tr.style.display = tr.dataset.grade === mode ? '' : 'none';
      else if (mode === 'S1' || mode === 'S2') tr.style.display = tr.dataset.shift === mode ? '' : 'none';
      else tr.style.display = tr.dataset.subj === mode ? '' : 'none';
    }});
  }}
</script>
</body>
</html>
'''

# Render clean PDF ONLY (preserving interactive app HTML separately!)
pdf_html_tmp = REPORT_DIR / '_pdf_source.html'
pdf_html_tmp.write_text(html_doc, encoding='utf-8')
out_pdf = REPORT_DIR / 'JEE_Main_2025_Blind_Backtest_Report.pdf'
top_pdf = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_Main_2025_Blind_Backtest_Report.pdf')
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1100, 'height': 1400})
    pg.goto(pdf_html_tmp.resolve().as_uri(), wait_until='networkidle')
    pg.evaluate('() => document.fonts.ready')
    pg.wait_for_timeout(200)
    pg.pdf(path=str(out_pdf), format='A4', print_background=True, prefer_css_page_size=True)
    b.close()
pdf_html_tmp.unlink(missing_ok=True)
top_pdf.write_bytes(out_pdf.read_bytes())
print(f'Wrote PDF: {out_pdf} ({out_pdf.stat().st_size:,} bytes) + mirrored to {top_pdf}')
