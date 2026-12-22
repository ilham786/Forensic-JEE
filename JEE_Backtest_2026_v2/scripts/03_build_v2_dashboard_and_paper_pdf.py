"""
Build:
  1) Unified Interactive Dashboard: JEE_Backtest_2026_v2/report/JEE_2026_v2_Backtest_Dashboard.html
  2) Exam-Ready Printable PDF of the 75-Q Locked 2026 v2.0 Predicted Paper:
       c:/Users/Lenovo/Downloads/JEE/JEE_Main_2026_Predicted_Paper_v2.pdf
"""
import json, html, re
from pathlib import Path
from collections import Counter
from playwright.sync_api import sync_playwright

B1 = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_Backtest_2020_2025')
B2 = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_Backtest_2026_v2')
REP = B2 / 'report'
REP.mkdir(exist_ok=True)

LOCK25 = (B1 / 'prediction' / 'LOCK_HASH.txt').read_text(encoding='utf-8').strip()
LOCK26_RAW = (B2 / 'prediction' / 'LOCK_HASH_2026.txt').read_text(encoding='utf-8').strip()
def parse_kv(txt):
    return dict(line.split('=', 1) for line in txt.splitlines() if '=' in line)

LH25, LH26 = parse_kv(LOCK25), parse_kv(LOCK26_RAW)
PRED26 = json.loads((B2 / 'prediction' / '2026_V2_PREDICTION_LOCKED.json').read_text(encoding='utf-8'))
CENSUS25 = json.loads((B1 / 'comparison' / 'census_2025_comparison.json').read_text(encoding='utf-8'))
CENSUS26 = json.loads((B2 / 'comparison' / 'census_2026_comparison.json').read_text(encoding='utf-8'))
F26 = json.loads((B2 / 'comparison' / 'forensic_grading_2026_3shifts.json').read_text(encoding='utf-8'))

# Load full actual 2026 question texts
SHIFT_FILES = {
    'apr02_s1': ('02 Apr S1', '02 April 2026 · Shift 1 (AM)', B2 / 'actual_2026_LOCKED' / 'jeeMain_2026_02April_shift1.json'),
    'apr02_s2': ('02 Apr S2', '02 April 2026 · Shift 2 (PM)', B2 / 'actual_2026_LOCKED' / 'jeeMain_2026_02April_shift2.json'),
    'apr04_s1': ('04 Apr S1', '04 April 2026 · Shift 1 (AM)', B2 / 'actual_2026_LOCKED' / 'jeeMain_2026_04April_shift1.json'),
}
RAW26 = {}
for k, (_, _, fp) in SHIFT_FILES.items():
    RAW26[k] = {int(x['question_number']): x for x in json.loads(fp.read_text(encoding='utf-8'))}

# Predicted lookup
PRED_MAP = {}
pred_75_list = []
for subj in ['physics', 'chemistry', 'maths']:
    for q in PRED26[subj]['questions_25']:
        PRED_MAP[(subj, int(q['q_no']))] = q
        pred_75_list.append({**q, 'subject': subj})

def clean_opts(raw_opts):
    def strip_lbl(s):
        return re.sub(r'^\s*\(?[a-dA-D1-4][).:\-]\s*', '', str(s).strip())
    if not raw_opts: return []
    if isinstance(raw_opts, list): return [strip_lbl(o) for o in raw_opts if str(o).strip()]
    if isinstance(raw_opts, dict): return [strip_lbl(v) for k, v in raw_opts.items() if str(v).strip()]
    return []

# Build unified 225 side-by-side records
records = []
for sk, (s_short, s_long, _) in SHIFT_FILES.items():
    for subj in ['physics', 'chemistry', 'maths']:
        sobj = F26['shifts_detailed'][sk][subj]
        for q in sobj['questions']:
            aq = int(q['actual_q_no'])
            raw = RAW26[sk].get(aq, {})
            pq_no = q.get('matched_pred_q_no')
            pobj = PRED_MAP.get((subj, int(pq_no))) if pq_no is not None else None
            atype = (q.get('actual_type') or 'mcq').lower()
            opts = clean_opts(raw.get('options')) if atype == 'mcq' else []
            records.append({
                'shift_key': sk,
                'shift_short': s_short,
                'shift_long': s_long,
                'subject': subj,
                'actual_q_no': aq,
                'actual_type': atype,
                'actual_chapter': q['actual_chapter'],
                'actual_subtopic': q.get('actual_subtopic') or '',
                'actual_summary': q.get('actual_summary') or '',
                'actual_text': str(raw.get('question_text') or '').strip(),
                'actual_options': opts,
                'actual_answer': str(raw.get('correct_answer') or '').strip(),
                'match_status': q['match_status'],
                'slot_type_match': q.get('slot_type_match'),
                'match_note': q.get('match_note') or '',
                'pred_q_no': int(pq_no) if pq_no is not None else None,
                'pred_type': pobj['type'] if pobj else None,
                'pred_chapter': pobj['chapter'] if pobj else None,
                'pred_topic': pobj['topic'] if pobj else None,
                'pred_conf': pobj['confidence_pct'] if pobj else None,
                'pred_archetype': pobj['archetype'] if pobj else None,
                'pred_text': pobj['question_text'] if pobj else None,
                'pred_options': pobj['options'] if pobj else None,
                'pred_answer': pobj['correct_answer'] if pobj else None,
            })

assert len(records) == 225
assert Counter(r['match_status'] for r in records) == Counter({'chapter_hit': 149, 'miss': 54, 'exact_archetype_hit': 22})
print('Verified 225-Q exact counts!')

# Build 3-year trajectory data (2024 -> 2025 -> 2026 actual + v2.0 predicted)
traj = {}
for subj in ['physics', 'chemistry', 'maths']:
    m24 = {u['unit']: u['actual_2024_pct'] for u in CENSUS25[subj]['units']}
    rows = []
    for u in CENSUS26['subjects'][subj]['units']:
        name = u['unit']
        rows.append({
            'unit': name,
            'y24': m24.get(name, 0.0),
            'y25': u['actual_2025_pct'],
            'y26': u['actual_2026_pct'],
            'p26': u['pred_v2_pct'],
            'err': u['err_v2_pts'],
            'sw25_26': u['swing_25_to_26'],
            'dir_ok': u['called_direction'],
        })
    traj[subj] = sorted(rows, key=lambda x: -x['y26'])

app_data = {
    'lh25': LH25, 'lh26': LH26,
    'pred75': pred_75_list,
    'records': records,
    'summary_scores': F26['summary_scores'],
    'combined': F26['combined_all_3_shifts_225_qs'],
    'r1_vs_r2': F26['round1_vs_round2_progress'],
    'top_exact': F26['top_exact_hits'],
    'ghost_leaks': F26['ghost_syllabus_leaks_2026'],
    'zero_slot_misses': F26.get('zero_slot_actual_chapters_across_3_shifts', []),
    'misses': F26['biggest_misses_and_surprises'],
    'census25': CENSUS25,
    'census26': CENSUS26,
    'traj': traj,
    'upgrades': {
        'physics': PRED26['physics']['key_upgrades_from_2025_errors'],
        'chemistry': PRED26['chemistry']['key_upgrades_from_2025_errors'],
        'maths': PRED26['maths']['key_upgrades_from_2025_errors'],
    },
}
payload = json.dumps(app_data, ensure_ascii=False).replace('</', '<\\/')

# 1. WRITE INTERACTIVE UNIFIED DASHBOARD HTML
DASH_HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>JEE Main 2026 v2.0 — Full Predicted Paper &amp; Honest Round 1 vs Round 2 Audit</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet"/>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css"/>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>
<style>
  :root {
    --ink:#0F172A; --ink2:#334155; --muted:#64748B; --bg:#F4F6FA; --card:#FFFFFF; --line:#E2E8F0; --line2:#CBD5E1;
    --phy:#1D4ED8; --phy-s:#EFF6FF; --phy-b:#BFDBFE;
    --chm:#0F766E; --chm-s:#F0FDFA; --chm-b:#99F6E4;
    --mth:#B45309; --mth-s:#FFFBEB; --mth-b:#FDE68A;
    --ex:#15803D; --ex-s:#ECFDF5; --ex-b:#86EFAC;
    --ms:#B91C1C; --ms-s:#FEF2F2; --ms-b:#FCA5A5;
  }
  *{box-sizing:border-box}
  body{margin:0;font-family:'Inter',system-ui,sans-serif;background:var(--bg);color:var(--ink);font-size:14px;line-height:1.54;font-variant-numeric:tabular-nums;}
  .topbar{position:sticky;top:0;z-index:100;background:rgba(255,255,255,0.95);backdrop-filter:blur(12px);border-bottom:1px solid var(--line);}
  .tb-in{max-width:1300px;margin:0 auto;padding:10px 18px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;}
  .brand{display:flex;align-items:center;gap:10px;}
  .bmark{width:34px;height:34px;border-radius:9px;background:linear-gradient(135deg,#0F172A,#1E3A8A);color:#fff;display:flex;align-items:center;justify-content:center;font-family:'Plus Jakarta Sans',sans-serif;font-weight:800;font-size:12px;}
  .bt{font-family:'Plus Jakarta Sans',sans-serif;font-weight:800;font-size:14.5px;line-height:1.1;}
  .bs{font-size:11px;color:var(--muted);}
  .tabs{display:flex;gap:4px;flex-wrap:wrap;background:#F1F5F9;padding:4px;border-radius:11px;}
  .tbtn{border:none;background:transparent;padding:7px 12px;border-radius:8px;font-family:inherit;font-size:12.2px;font-weight:600;color:var(--ink2);cursor:pointer;}
  .tbtn.active{background:#fff;color:var(--ink);box-shadow:0 1px 4px rgba(15,23,42,0.1);}
  .wrap{max-width:1300px;margin:0 auto;padding:20px 18px 64px;}
  .panel{display:none;}.panel.active{display:block;animation:fi .18s ease;}
  @keyframes fi{from{opacity:0;transform:translateY(3px)}to{opacity:1;transform:none}}
  .hero{background:#0F172A;color:#fff;border-radius:18px;padding:28px;margin-bottom:16px;position:relative;overflow:hidden;}
  .hero::before{content:"";position:absolute;top:0;left:0;right:0;height:5px;background:linear-gradient(90deg,#3B82F6,#14B8A6,#F59E0B);}
  .hchip{display:inline-block;background:rgba(16,185,129,.18);color:#6EE7B7;border:1px solid rgba(16,185,129,.35);font-size:10.5px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;padding:4px 10px;border-radius:999px;margin-bottom:10px;}
  .hero h1{font-family:'Plus Jakarta Sans',sans-serif;font-size:27px;line-height:1.15;margin:0 0 8px;}
  .hero p{color:#CBD5E1;margin:0 0 16px;max-width:780px;font-size:14.2px;}
  .btn-p{border:none;background:#3B82F6;color:#fff;padding:10px 16px;border-radius:9px;font-family:inherit;font-size:13px;font-weight:700;cursor:pointer;margin-right:8px;}
  .btn-g{border:1px solid rgba(255,255,255,.25);background:rgba(255,255,255,.06);color:#fff;padding:10px 16px;border-radius:9px;font-family:inherit;font-size:13px;font-weight:600;cursor:pointer;}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px 22px;margin-bottom:16px;box-shadow:0 2px 10px rgba(15,23,42,.04);}
  .card h2{font-family:'Plus Jakarta Sans',sans-serif;font-size:18.5px;margin:0 0 6px;letter-spacing:-.018em;}
  .card h3{font-family:'Plus Jakarta Sans',sans-serif;font-size:14.5px;margin:14px 0 6px;}
  .eye{font-size:10.5px;font-weight:800;letter-spacing:.11em;text-transform:uppercase;color:var(--phy);margin-bottom:3px;}
  .eli5{background:#EFF6FF;border:1px solid #BFDBFE;border-left:4px solid var(--phy);border-radius:9px;padding:11px 14px;font-size:13px;color:#1E3A8A;margin:10px 0 14px;}
  .honest{background:#FFFBEB;border:1px solid #FDE68A;border-left:4px solid #D97706;border-radius:9px;padding:12px 15px;font-size:12.8px;color:#78350F;margin:10px 0;}
  .g4{display:grid;grid-template-columns:repeat(4,1fr);gap:13px;margin-bottom:16px;}
  .g3{display:grid;grid-template-columns:repeat(3,1fr);gap:13px;margin-bottom:16px;}
  .g2{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin-bottom:16px;}
  .kpi{background:#fff;border:1px solid var(--line);border-radius:13px;padding:16px;border-top:4px solid var(--ink);}
  .kpi.phy{border-top-color:var(--phy)}.kpi.chm{border-top-color:var(--chm)}.kpi.mth{border-top-color:var(--mth)}.kpi.grn{border-top-color:var(--ex)}
  .kv{font-family:'Plus Jakarta Sans',sans-serif;font-size:27px;font-weight:800;line-height:1.05;}
  .kl{font-size:11.8px;font-weight:700;color:var(--ink2);margin-top:4px;}
  .ks{font-size:11px;color:var(--muted);margin-top:2px;}
  table.dt{width:100%;border-collapse:collapse;font-size:12.3px;}
  table.dt th{background:#0F172A;color:#fff;text-align:left;padding:8px 10px;font-size:11px;white-space:nowrap;}
  table.dt td{padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top;}
  table.dt tr:nth-child(even) td{background:#F8FAFC;}
  .tw{overflow-x:auto;border:1px solid var(--line);border-radius:10px;}
  .fbox{background:#fff;border:1px solid var(--line);border-radius:13px;padding:14px 16px;margin-bottom:12px;}
  .frow{display:flex;flex-wrap:wrap;gap:9px;align-items:center;margin-bottom:8px;}.frow:last-child{margin-bottom:0;}
  .flbl{font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);}
  .chip{border:1px solid var(--line2);background:#F8FAFC;color:var(--ink2);font-family:inherit;font-size:11.8px;font-weight:600;padding:5px 11px;border-radius:999px;cursor:pointer;}
  .chip.active{background:#0F172A;color:#fff;border-color:#0F172A;}
  .chip.ex.active{background:var(--ex);border-color:var(--ex);}
  .chip.ch.active{background:var(--phy);border-color:var(--phy);}
  .chip.ms.active{background:var(--ms);border-color:var(--ms);}
  .srch{flex:1;min-width:210px;padding:7px 12px;border:1px solid var(--line2);border-radius:8px;font-family:inherit;font-size:12.8px;background:#F8FAFC;}
  .lbar{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;background:#0F172A;color:#fff;border-radius:12px;padding:11px 14px;margin-bottom:14px;text-align:center;}
  .lv{font-family:'Plus Jakarta Sans',sans-serif;font-size:19px;font-weight:800;}
  .ll{font-size:10px;color:#CBD5E1;text-transform:uppercase;letter-spacing:.06em;}
  .lbw{grid-column:1/-1;height:7px;background:rgba(255,255,255,.15);border-radius:99px;overflow:hidden;display:flex;}
  .sbs{background:#fff;border:1px solid var(--line);border-radius:13px;overflow:hidden;margin-bottom:13px;}
  .sbs.exact_archetype_hit{border-left:5px solid #16A34A;}
  .sbs.chapter_hit{border-left:5px solid #2563EB;}
  .sbs.miss{border-left:5px solid #DC2626;}
  .sh{display:flex;justify-content:space-between;align-items:center;padding:8px 14px;background:#F8FAFC;border-bottom:1px solid var(--line);flex-wrap:wrap;gap:6px;}
  .scols{display:grid;grid-template-columns:1fr 1fr;}
  .pane{padding:13px 15px;min-width:0;}
  .pane.l{border-right:1px solid var(--line);}
  .pane.r{background:#FAFCFF;}.pane.r.miss{background:#FFF8F8;}
  .pk{font-size:10px;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:var(--muted);margin-bottom:5px;display:flex;justify-content:space-between;}
  .bdg{display:inline-flex;font-size:10px;font-weight:800;padding:2px 8px;border-radius:999px;white-space:nowrap;}
  .b-phy{background:var(--phy-s);color:var(--phy);border:1px solid var(--phy-b);}
  .b-chm{background:var(--chm-s);color:var(--chm);border:1px solid var(--chm-b);}
  .b-mth{background:var(--mth-s);color:var(--mth);border:1px solid var(--mth-b);}
  .b-ex{background:var(--ex-s);color:var(--ex);border:1px solid var(--ex-b);}
  .b-ch{background:var(--phy-s);color:var(--phy);border:1px solid var(--phy-b);}
  .b-ms{background:var(--ms-s);color:var(--ms);border:1px solid var(--ms-b);}
  .b-dk{background:#0F172A;color:#fff;}
  .b-gy{background:#E2E8F0;color:#334155;}
  .tagrow{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:7px;}
  .ctag{font-family:'JetBrains Mono',monospace;font-size:10.5px;font-weight:600;background:#F1F5F9;padding:2px 7px;border-radius:5px;}
  .ttag{font-size:10.5px;font-weight:600;background:#EEF2FF;color:#3730A3;padding:2px 7px;border-radius:5px;}
  .qsum{font-size:11.8px;background:#F8FAFC;border:1px solid var(--line);padding:6px 9px;border-radius:7px;margin-bottom:7px;color:var(--ink2);}
  .qtxt{font-size:12.6px;line-height:1.55;overflow-wrap:anywhere;}
  .opts{display:grid;grid-template-columns:1fr 1fr;gap:5px;margin-top:8px;}
  .opt{font-size:11.5px;background:#F8FAFC;border:1px solid var(--line);padding:5px 8px;border-radius:6px;overflow-wrap:anywhere;}
  .opt.ok{background:#ECFDF5;border-color:#86EFAC;color:#14532D;font-weight:600;}
  .vf{padding:8px 14px;background:#F8FAFC;border-top:1px solid var(--line);font-size:11.8px;color:var(--ink2);}
  .solbox{margin-top:8px;padding:9px 11px;background:#ECFDF5;border:1px solid #86EFAC;border-radius:8px;font-size:12px;color:#14532D;}
  .svg{width:100%;height:auto;display:block;}
  .proof{background:#ECFDF5;border:1px solid #86EFAC;border-radius:10px;padding:12px 14px;font-family:'JetBrains Mono',monospace;font-size:11px;color:#14532D;word-break:break-all;margin-bottom:10px;}
  .more{width:100%;padding:11px;border:1px dashed #94A3B8;background:#fff;border-radius:9px;font-family:inherit;font-weight:700;cursor:pointer;}
  @media(max-width:900px){.g4,.g3,.g2,.scols,.opts{grid-template-columns:1fr}.pane.l{border-right:none;border-bottom:1px solid var(--line)}.lbar{grid-template-columns:repeat(3,1fr)}}
</style>
</head>
<body>
<nav class="topbar"><div class="tb-in">
  <div class="brand"><div class="bmark">v2.0</div><div><div class="bt">JEE Main 2026 Blind Backtest &amp; Predicted Paper</div><div class="bs">Round 1 (2025) &rarr; Lessons Learned &rarr; Round 2 (2026) Honest Audit</div></div></div>
  <div class="tabs">
    <button class="tbtn active" data-t="overview">Overview &amp; Progress</button>
    <button class="tbtn" data-t="paper">2026 Predicted Paper (75 Qs)</button>
    <button class="tbtn" data-t="sbs">Side-by-Side (225 Real Qs)</button>
    <button class="tbtn" data-t="census">3-Year Pendulum Census</button>
    <button class="tbtn" data-t="proof">Honesty, Leaks &amp; Proof</button>
  </div>
</div></nav>

<div class="wrap">
  <!-- OVERVIEW -->
  <section class="panel active" id="p-overview">
    <div class="hero">
      <div class="hchip">Round 2 Blind Test &bull; SHA-256 Locked BEFORE Seeing 2026</div>
      <h1>Did We Actually Improve From 2025 &rarr; 2026? Yes — Here’s the Honest Proof.</h1>
      <p>We learned from every 2025 mistake, built a <strong>full, exam-style 75-question JEE Main 2026 Predicted Paper</strong> (zero hedging, real A/B/C/D options, Python-verified answers), locked it with SHA-256, and then graded it brutally against <strong>3 real April 2026 shifts (225 questions)</strong> + the <strong>full-year 2026 census (1,425 questions)</strong>.</p>
      <button class="btn-p" onclick="tab('paper')">Open 75-Q 2026 Predicted Paper</button>
      <button class="btn-g" onclick="tab('sbs')">Compare Side-by-Side vs Real 2026</button>
    </div>

    <div class="g4">
      <div class="kpi grn"><div class="kv">76.0%</div><div class="kl">2026 Chapter Hit Rate</div><div class="ks">171/225 real Qs (up from 74.7% in 2025!)</div></div>
      <div class="kpi phy"><div class="kv">0.85 pts</div><div class="kl">Physics Census Error (MAE)</div><div class="ks">Cut nearly in HALF vs 1.66 in 2025 (&minus;49%)</div></div>
      <div class="kpi chm"><div class="kv">88.5%</div><div class="kl">Big-Mover Swing Direction</div><div class="ks">23/26 chapter swings called right (Phy 9/9!)</div></div>
      <div class="kpi mth"><div class="kv">0.911</div><div class="kl">Maths Full-Year Correlation</div><div class="ks">Top 5/6 chapters &bull; Integral Calc exact 11.2%!</div></div>
    </div>

    <div class="card">
      <div class="eye">Progressive Learning Check</div>
      <h2>Round 1 (2025) vs. Round 2 (2026) — Brutally Honest Scoreboard</h2>
      <div class="tw"><table class="dt">
        <thead><tr><th>Metric</th><th>Round 1 (2025, 150 Qs)</th><th>Round 2 (2026 v2.0, 225 Qs)</th><th>Change</th></tr></thead>
        <tbody>
          <tr><td><strong>Overall Chapter Hit Rate</strong></td><td>112/150 (74.7%)</td><td><strong>171/225 (76.0%)</strong></td><td style="color:var(--ex);font-weight:800;">+1.3 pts &uarr;</td></tr>
          <tr><td><strong>Physics Chapter Hit Rate</strong></td><td>34/50 (68.0%)</td><td><strong>56/75 (74.7%)</strong></td><td style="color:var(--ex);font-weight:800;">+6.7 pts &uarr;</td></tr>
          <tr><td><strong>Chemistry Chapter Hit Rate</strong></td><td>40/50 (80.0%)</td><td>57/75 (76.0%)</td><td style="color:var(--ms);font-weight:700;">&minus;4.0 pts</td></tr>
          <tr><td><strong>Maths Chapter Hit Rate</strong></td><td>38/50 (76.0%)</td><td><strong>58/75 (77.3%)</strong></td><td style="color:var(--ex);font-weight:800;">+1.3 pts &uarr;</td></tr>
          <tr><td><strong>Physics Census Error (MAE)</strong></td><td>1.66 pts (r=0.703)</td><td><strong>0.85 pts (r=0.891, Top 8/8!)</strong></td><td style="color:var(--ex);font-weight:800;">&minus;49% Error &uarr;</td></tr>
          <tr><td><strong>Chemistry Census Error (MAE)</strong></td><td>1.12 pts (r=0.743)</td><td><strong>0.94 pts (11/12 directions!)</strong></td><td style="color:var(--ex);font-weight:800;">&minus;16% Error &uarr;</td></tr>
          <tr><td><strong>Maths Census Error (MAE)</strong></td><td>0.86 pts (r=0.934)</td><td>0.95 pts (r=0.911, Top 5/6)</td><td style="color:var(--ink2);font-weight:600;">Consistent &lt;1 pt</td></tr>
          <tr><td><strong>Exact Single-Skeleton Hit</strong></td><td>50/150 (33.3%)*</td><td><strong>22/225 (9.8%)**</strong></td><td style="color:var(--muted);font-weight:700;">See honest note below</td></tr>
        </tbody>
      </table></div>
      <div class="honest">
        <strong>Why did Exact Hit drop from 33.3% &rarr; 9.8%? (Zero spin, pure honesty!)</strong><br/>
        *In Round 1 (2025), blueprint slots had <strong>multiple hedged "OR / alternate" guesses</strong> inside one slot (e.g., "SN1 or SN2", "Ce⁴⁺ or Eu²⁺").<br/>
        **In Round 2 (2026 v2.0), we forced <strong>ONE single real exam question per slot with zero hedges</strong> — so when we guessed <em>SN2</em> and April 2026 asked <em>SN1</em>, or guessed <em>1st-order</em> and it asked <em>2nd-order</em>, it scored <strong>Chapter Match</strong> instead of Exact! Even with zero hedges, we nailed literal twin questions like <code>λ→3V₀, 2λ→V₀</code> (identical <code>λ₀=4λ</code>), <code>|z−3−4i|=5</code>, <code>KMnO₄ + FeC₂O₄</code>, and screw-gauge zero error!
      </div>
    </div>

    <div class="card">
      <div class="eye">Per-Shift Breakdown</div>
      <h2>All 3 Actual April 2026 Papers (75 Qs Each)</h2>
      <div class="g3" id="shiftCards"></div>
    </div>

    <div class="card">
      <div class="eye">Best Verbatim Hits</div>
      <h2>Top Exact Twin Questions (Zero Hedges!)</h2>
      <div class="g2" id="topWins"></div>
    </div>
  </section>

  <!-- 2026 PREDICTED PAPER -->
  <section class="panel" id="p-paper">
    <div class="card">
      <div class="eye">Actual Exam Format &bull; SHA-256 Locked v2.0</div>
      <h2>Complete JEE Main 2026 Predicted Paper (75 Questions)</h2>
      <p style="margin:0 0 12px;color:var(--muted);font-size:13px;">Attempt it like a real test with solutions hidden, or toggle solutions ON to study every trap and derivation (all 75 calculations Python-verified!).</p>
      <div class="frow">
        <button class="chip active" onclick="pFilter('all',this)">All 75 Qs</button>
        <button class="chip" onclick="pFilter('physics',this)">Physics (25)</button>
        <button class="chip" onclick="pFilter('chemistry',this)">Chemistry (25)</button>
        <button class="chip" onclick="pFilter('maths',this)">Mathematics (25)</button>
        <button class="chip" onclick="toggleSol(this)" id="solToggleBtn" style="margin-left:auto;background:#0F172A;color:#fff;border-color:#0F172A;">Show Answers &amp; Solutions</button>
      </div>
    </div>
    <div id="paperContainer"></div>
  </section>

  <!-- SIDE-BY-SIDE 225 REAL QS -->
  <section class="panel" id="p-sbs">
    <div class="fbox">
      <div class="frow">
        <span class="flbl">Shift</span>
        <button class="chip active" data-f="sk" data-v="all">All 3 (225)</button>
        <button class="chip" data-f="sk" data-v="apr02_s1">02 Apr S1</button>
        <button class="chip" data-f="sk" data-v="apr02_s2">02 Apr S2</button>
        <button class="chip" data-f="sk" data-v="apr04_s1">04 Apr S1</button>
        <span class="flbl" style="margin-left:8px;">Subject</span>
        <button class="chip active" data-f="subj" data-v="all">All</button>
        <button class="chip" data-f="subj" data-v="physics">Physics</button>
        <button class="chip" data-f="subj" data-v="chemistry">Chemistry</button>
        <button class="chip" data-f="subj" data-v="maths">Maths</button>
      </div>
      <div class="frow">
        <span class="flbl">Match</span>
        <button class="chip active" data-f="st" data-v="all">All</button>
        <button class="chip ex" data-f="st" data-v="exact_archetype_hit">Exact (22)</button>
        <button class="chip ch" data-f="st" data-v="chapter_hit">Chapter (149)</button>
        <button class="chip ms" data-f="st" data-v="miss">Miss (54)</button>
        <input type="text" id="sbsSearch" class="srch" placeholder="Search chapter, topic, question (e.g. lens, Cramer, KMnO4, screw)..."/>
        <button class="chip" onclick="resetSbs()">Reset</button>
      </div>
    </div>
    <div class="lbar" id="sbsStats"></div>
    <div id="sbsList"></div>
  </section>

  <!-- 3-YEAR PENDULUM CENSUS -->
  <section class="panel" id="p-census">
    <div class="card">
      <div class="eye">Full-Year 2026 Validation (1,425 Real Qs)</div>
      <h2>3-Year Pendulum Table: 2024 &rarr; 2025 &rarr; 2026 vs. Our v2.0 Prediction</h2>
      <div class="eli5"><strong>Look at how the pendulum worked:</strong> We called <strong>9/9 (100%)</strong> of Physics swings and <strong>11/12 (91.7%)</strong> of Chemistry swings! Notice dead-on bullseyes: Physics Thermo <code>3.8% vs 3.8%</code>, Electrostatics <code>8.2% vs 8.4%</code>, Chemistry Oxygen Organic <code>7.6% vs 7.6%</code>, Maths Integral Calculus <code>11.2% vs 11.2%</code>!</div>
      <div class="frow" style="margin-bottom:12px;">
        <button class="chip active" onclick="renderTraj('physics',this)">Physics (20 Units)</button>
        <button class="chip" onclick="renderTraj('chemistry',this)">Chemistry (20 Units)</button>
        <button class="chip" onclick="renderTraj('maths',this)">Maths (14 Units)</button>
      </div>
      <div id="trajSvg"></div>
      <div class="tw" style="margin-top:14px;"><table class="dt" id="trajTbl">
        <thead><tr><th>Official NTA Unit</th><th>2024%</th><th>2025%</th><th>2026 Actual%</th><th>v2.0 Pred%</th><th>Error</th><th>25&rarr;26 Swing</th><th>Direction Called?</th></tr></thead>
        <tbody></tbody>
      </table></div>
    </div>
  </section>

  <!-- HONESTY, LEAKS & PROOF -->
  <section class="panel" id="p-proof">
    <div class="card">
      <div class="eye">What v2.0 Learned for 2027</div>
      <h2>Ghost Syllabus Leaks &amp; Remaining Blindspots</h2>
      <div id="leaksBox"></div>
      <h3>Zero-Slot Actual Chapters We Missed Across 3 Shifts</h3>
      <div id="zeroBox" style="font-size:12.8px;color:var(--ink2);"></div>
    </div>
    <div class="card">
      <div class="eye">Cryptographic Proof (Both Rounds)</div>
      <h2>SHA-256 Lock Records</h2>
      <div class="proof"><strong>ROUND 1 (2025 BLIND PREDICTION)</strong><br/>UTC: <span id="h25u"></span><br/>SHA256: <span id="h25s"></span></div>
      <div class="proof"><strong>ROUND 2 (2026 v2.0 FULL 75-Q PREDICTED PAPER)</strong><br/>UTC: <span id="h26u"></span><br/>SHA256: <span id="h26s"></span></div>
    </div>
  </section>
</div>

<script id="DATA" type="application/json">__PAYLOAD__</script>
<script>
const D = JSON.parse(document.getElementById('DATA').textContent);
const esc = s => String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const fmt = s => esc(s).replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>');
const mathify = el => { if (typeof renderMathInElement==='function' && el) try { renderMathInElement(el,{delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false},{left:'\\(',right:'\\)',display:false}],throwOnError:false,strict:false}); } catch(e){} };

function tab(id){
  document.querySelectorAll('.tbtn').forEach(b=>b.classList.toggle('active',b.dataset.t===id));
  document.querySelectorAll('.panel').forEach(p=>p.classList.toggle('active',p.id==='p-'+id));
  window.scrollTo({top:0,behavior:'smooth'});
  if(id==='paper') renderPaper();
  if(id==='sbs') renderSbs();
}
document.querySelectorAll('.tbtn').forEach(b=>b.addEventListener('click',()=>tab(b.dataset.t)));

// OVERVIEW
(function(){
  const sc = document.getElementById('shiftCards');
  sc.innerHTML = [['apr02_s1','02 Apr 2026 · Shift 1 (AM)'],['apr02_s2','02 Apr 2026 · Shift 2 (PM)'],['apr04_s1','04 Apr 2026 · Shift 1 (AM)']].map(([k,lbl])=>{
    const o = D.summary_scores[k].overall;
    return `<div style="background:#F8FAFC;border:1px solid var(--line);border-radius:12px;padding:14px;">
      <div style="font-weight:800;font-size:13.5px;margin-bottom:6px;">${lbl}</div>
      <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:24px;font-weight:800;color:var(--phy);">${o.total_chapter_hit_pct ?? (100*o.chapter_hit_count/75).toFixed(1)}% <span style="font-size:12px;color:var(--muted);font-weight:600;">Chapter</span></div>
      <div style="font-size:12px;color:var(--ink2);margin-top:4px;">Exact: <strong>${o.exact_archetype_hit_count ?? o.exact_count ?? '?'}</strong> &bull; Miss: <strong>${o.misses_count ?? o.miss_count ?? '?'}</strong></div>
    </div>`;
  }).join('');

  document.getElementById('topWins').innerHTML = (D.top_exact||[]).slice(0,8).map(w=>`
    <div style="background:#F8FAFC;border:1px solid var(--line);border-left:4px solid #16A34A;border-radius:10px;padding:12px 14px;">
      <div style="font-size:11px;font-weight:800;color:var(--ex);margin-bottom:3px;">${esc(w.shift)} &bull; ${esc((w.subject||'').toUpperCase())} &bull; ${esc(w.predicted_slot)} &rarr; ${esc(w.actual_q_no)}</div>
      <div style="font-weight:700;font-size:12.8px;margin-bottom:3px;">${esc(w.chapter)}</div>
      <div style="font-size:11.8px;color:var(--ink2);">${esc(w.proof)}</div>
    </div>`).join('');

  document.getElementById('h25u').textContent = D.lh25.LOCKED_AT_UTC;
  document.getElementById('h25s').textContent = D.lh25.SHA256;
  document.getElementById('h26u').textContent = D.lh26.LOCKED_AT_UTC;
  document.getElementById('h26s').textContent = D.lh26.SHA256;
  document.getElementById('leaksBox').innerHTML = (D.ghost_leaks||[]).map(g=>`
    <div style="background:${String(g.official_status||'').includes('DELETED')?'#FEF2F2':'#ECFDF5'};border:1px solid ${String(g.official_status||'').includes('DELETED')?'#FECACA':'#86EFAC'};border-radius:9px;padding:10px 13px;margin-bottom:8px;font-size:12.2px;">
      <strong>${esc(g.shift)} &bull; ${esc(g.subject)} ${esc(g.actual_q_no)} — ${esc(g.topic)}</strong><br/>
      <span style="color:#475569;font-size:11px;font-weight:700;">${esc(g.official_status)}</span><br/>${esc(g.nuance||g.note||'')}
    </div>`).join('');
  document.getElementById('zeroBox').innerHTML = Array.isArray(D.zero_slot_misses)
    ? D.zero_slot_misses.map(z=>`<div style="padding:4px 0;border-bottom:1px solid var(--line);"><strong>${esc(z.subject||'')} &bull; <code>${esc(z.chapter||'')}</code></strong> — ${esc(z.actual_count ?? z.count ?? '')} Qs (${esc(z.occurrences||z.note||'')})</div>`).join('')
    : esc(JSON.stringify(D.zero_slot_misses));
})();

// 2026 PREDICTED PAPER VIEWER
let P_SUBJ = 'all', SHOW_SOL = false;
function pFilter(s, btn){
  P_SUBJ = s;
  btn.parentElement.querySelectorAll('.chip:not(#solToggleBtn)').forEach(c=>c.classList.remove('active'));
  btn.classList.add('active');
  renderPaper();
}
function toggleSol(btn){
  SHOW_SOL = !SHOW_SOL;
  btn.textContent = SHOW_SOL ? 'Hide Answers & Solutions' : 'Show Answers & Solutions';
  renderPaper();
}
function renderPaper(){
  const list = D.pred75.filter(q=>P_SUBJ==='all'||q.subject===P_SUBJ);
  const el = document.getElementById('paperContainer');
  el.innerHTML = list.map(q=>{
    const sc = q.subject==='physics'?'phy':(q.subject==='chemistry'?'chm':'mth');
    const opts = q.options ? `<div class="opts">${['A','B','C','D'].map(k=>`<div class="opt ${SHOW_SOL&&q.correct_answer===k?'ok':''}"><strong>(${k})</strong> ${esc(q.options[k])}</div>`).join('')}</div>` : `<div style="font-size:12px;color:var(--muted);margin-top:6px;"><em>[Numerical Value Question — enter exact integer]</em></div>`;
    const sol = SHOW_SOL ? `<div class="solbox"><strong>Answer: ${esc(q.correct_answer)}</strong> &mdash; ${fmt(q.solution)}</div>` : '';
    return `<div class="card" style="border-left:4px solid var(--${sc});padding:16px 18px;margin-bottom:11px;">
      <div class="tagrow" style="align-items:center;justify-content:space-between;">
        <div class="tagrow" style="margin:0;">
          <span class="bdg b-${sc}">${q.subject.toUpperCase()} Q${q.q_no}</span>
          <span class="bdg b-gy">${q.type.toUpperCase()}</span>
          <span class="ctag">${esc(q.nta_unit)}</span>
          <span class="ttag">${esc(q.topic)}</span>
        </div>
        <span style="font-size:11px;font-weight:700;color:var(--muted);">${q.confidence_pct}% conf</span>
      </div>
      <div class="qtxt">${fmt(q.question_text)}</div>
      ${opts}${sol}
    </div>`;
  }).join('');
  mathify(el);
}

// SIDE-BY-SIDE 225 REAL QS
const SF = {sk:'all',subj:'all',st:'all',q:'',lim:35};
document.querySelectorAll('#p-sbs .chip[data-f]').forEach(c=>c.addEventListener('click',()=>{
  SF[c.dataset.f]=c.dataset.v; SF.lim=35;
  document.querySelectorAll(`#p-sbs .chip[data-f="${c.dataset.f}"]`).forEach(x=>x.classList.toggle('active',x.dataset.v===c.dataset.v));
  renderSbs();
}));
let stT;
document.getElementById('sbsSearch').addEventListener('input',e=>{clearTimeout(stT);stT=setTimeout(()=>{SF.q=e.target.value.trim().toLowerCase();SF.lim=45;renderSbs();},150);});
function resetSbs(){
  Object.assign(SF,{sk:'all',subj:'all',st:'all',q:'',lim:35});
  document.getElementById('sbsSearch').value='';
  document.querySelectorAll('#p-sbs .chip[data-f]').forEach(x=>x.classList.toggle('active',x.dataset.v==='all'));
  renderSbs();
}
function renderSbs(){
  const list = D.records.filter(r=>{
    if(SF.sk!=='all'&&r.shift_key!==SF.sk)return false;
    if(SF.subj!=='all'&&r.subject!==SF.subj)return false;
    if(SF.st!=='all'&&r.match_status!==SF.st)return false;
    if(SF.q&&!`${r.actual_chapter} ${r.actual_subtopic} ${r.actual_summary} ${r.actual_text} ${r.pred_chapter||''} ${r.pred_topic||''} ${r.pred_text||''} ${r.match_note}`.toLowerCase().includes(SF.q))return false;
    return true;
  });
  const tot=list.length, ex=list.filter(r=>r.match_status==='exact_archetype_hit').length, ch=list.filter(r=>r.match_status==='chapter_hit').length, ms=list.filter(r=>r.match_status==='miss').length;
  document.getElementById('sbsStats').innerHTML = `
    <div><div class="lv">${tot}</div><div class="ll">Shown</div></div>
    <div><div class="lv" style="color:#86EFAC">${tot?(100*(ex+ch)/tot).toFixed(1):0}%</div><div class="ll">Matched (${ex+ch})</div></div>
    <div><div class="lv" style="color:#4ADE80">${tot?(100*ex/tot).toFixed(1):0}%</div><div class="ll">Exact (${ex})</div></div>
    <div><div class="lv" style="color:#93C5FD">${tot?(100*ch/tot).toFixed(1):0}%</div><div class="ll">Chapter (${ch})</div></div>
    <div><div class="lv" style="color:#FCA5A5">${tot?(100*ms/tot).toFixed(1):0}%</div><div class="ll">Missed (${ms})</div></div>
    <div class="lbw"><div style="width:${tot?100*ex/tot:0}%;background:#22C55E"></div><div style="width:${tot?100*ch/tot:0}%;background:#3B82F6"></div><div style="width:${tot?100*ms/tot:0}%;background:#EF4444"></div></div>`;
  const el = document.getElementById('sbsList');
  el.innerHTML = list.slice(0,SF.lim).map(r=>{
    const sc = r.subject==='physics'?'phy':(r.subject==='chemistry'?'chm':'mth');
    const vb = r.match_status==='exact_archetype_hit'?'<span class="bdg b-ex">EXACT TWIN</span>':(r.match_status==='chapter_hit'?'<span class="bdg b-ch">CHAPTER MATCH</span>':'<span class="bdg b-ms">MISS</span>');
    const aOpts = r.actual_options.length ? `<div class="opts">${r.actual_options.map((o,i)=>{const L=['a','b','c','d'][i];return `<div class="opt ${r.actual_answer.toLowerCase()===L?'ok':''}"><strong>(${L.toUpperCase()})</strong> ${esc(o)}</div>`;}).join('')}</div>` : '';
    const pPane = r.pred_q_no!==null
      ? `<div class="pk"><span>PREDICTED v2.0 &bull; Q${r.pred_q_no} (${esc((r.pred_type||'').toUpperCase())})</span><span>${r.pred_conf}% conf</span></div>
         <div class="tagrow"><span class="ctag">${esc(r.pred_chapter)}</span><span class="ttag">${esc(r.pred_topic)}</span></div>
         <div class="qsum"><strong>Predicted Archetype:</strong> ${esc(r.pred_archetype)}</div>
         <div class="qtxt">${esc(r.pred_text)}</div>`
      : `<div class="pk"><span>PREDICTED v2.0</span></div><div style="padding:18px;text-align:center;color:var(--ms);font-size:12.5px;"><strong>No matching predicted slot in <code>${esc(r.actual_chapter)}</code></strong></div>`;
    return `<div class="sbs ${r.match_status}">
      <div class="sh"><div class="tagrow" style="margin:0;">
        <span class="bdg b-dk">${r.shift_short}</span><span class="bdg b-${sc}">${r.subject.toUpperCase()}</span><span class="bdg b-gy">ACTUAL Q${r.actual_q_no} &bull; ${r.actual_type.toUpperCase()}</span>
      </div>${vb}</div>
      <div class="scols">
        <div class="pane l">
          <div class="pk"><span>ACTUAL 2026 PAPER</span><span>${r.shift_long}</span></div>
          <div class="tagrow"><span class="ctag">${esc(r.actual_chapter)}</span><span class="ttag">${esc(r.actual_subtopic)}</span></div>
          <div class="qsum"><strong>Summary:</strong> ${esc(r.actual_summary)}</div>
          <div class="qtxt">${esc(r.actual_text)}</div>${aOpts}
        </div>
        <div class="pane r ${r.pred_q_no===null?'miss':''}">${pPane}</div>
      </div>
      <div class="vf"><strong>Grader Verdict:</strong> ${esc(r.match_note)}</div>
    </div>`;
  }).join('') + (list.length>SF.lim?`<button class="more" onclick="SF.lim+=45;renderSbs();">Show More (${list.length-SF.lim} remaining)</button>`:'');
  mathify(el);
}

// 3-YEAR PENDULUM CENSUS
function renderTraj(subj, btn){
  if(btn){btn.parentElement.querySelectorAll('.chip').forEach(c=>c.classList.remove('active'));btn.classList.add('active');}
  const col = subj==='physics'?'#1D4ED8':(subj==='chemistry'?'#0F766E':'#B45309');
  const rows = D.traj[subj];
  const maxV = Math.max(...rows.map(r=>Math.max(r.y26,r.p26))) + 2;
  let sv = `<svg viewBox="0 0 760 ${rows.length*24+40}" class="svg">`;
  sv += `<rect x="255" y="6" width="12" height="8" rx="2" fill="${col}"/><text x="272" y="13.5" font-size="10" font-weight="700" fill="#0F172A">Actual 2026</text>`;
  sv += `<rect x="355" y="6" width="12" height="8" rx="2" fill="#94A3B8"/><text x="372" y="13.5" font-size="10" font-weight="600" fill="#475569">v2.0 Blind Prediction</text>`;
  rows.forEach((r,i)=>{
    const y=26+i*24, wa=(r.y26/maxV)*395, wp=(r.p26/maxV)*395;
    const ec = Math.abs(r.err)<=1?'#15803D':(Math.abs(r.err)<=2?'#B45309':'#B91C1C');
    const lbl=r.unit.length>35?r.unit.slice(0,35)+'…':r.unit;
    sv += `<text x="246" y="${y+13}" text-anchor="end" font-size="9.5" font-weight="600" fill="#1E293B">${esc(lbl)}</text>`;
    sv += `<rect x="255" y="${y+3}" width="${Math.max(wa,1.5)}" height="7" rx="2" fill="${col}"/>`;
    sv += `<rect x="255" y="${y+11}" width="${Math.max(wp,1.5)}" height="6" rx="2" fill="#94A3B8"/>`;
    sv += `<text x="658" y="${y+13}" font-size="8.8" font-weight="700" fill="${ec}">${r.y26.toFixed(1)}% <tspan fill="#64748B" font-weight="500">(${r.p26.toFixed(1)}%)</tspan></text>`;
  });
  sv += `</svg>`;
  document.getElementById('trajSvg').innerHTML = sv;
  document.querySelector('#trajTbl tbody').innerHTML = rows.map(r=>`<tr>
    <td><strong>${esc(r.unit)}</strong></td><td>${r.y24.toFixed(1)}%</td><td>${r.y25.toFixed(1)}%</td>
    <td><strong>${r.y26.toFixed(1)}%</strong></td><td>${r.p26.toFixed(1)}%</td>
    <td style="font-weight:700;color:${Math.abs(r.err)<=1?'var(--ex)':(Math.abs(r.err)<=2?'var(--mth)':'var(--ms)')};">${r.err>0?'+':''}${r.err.toFixed(1)}</td>
    <td>${r.sw25_26>0?'+':''}${r.sw25_26.toFixed(1)}</td>
    <td>${Math.abs(r.sw25_26)>=1?(r.dir_ok?'<span class="bdg b-ex">YES</span>':'<span class="bdg b-ms">NO</span>'):'<span style="color:var(--muted);font-size:11px;">Flat</span>'}</td>
  </tr>`).join('');
}
renderTraj('physics');
window.addEventListener('load',()=>mathify(document.body));
</script>
</body></html>'''

dash_path = REP / 'JEE_2026_v2_Backtest_Dashboard.html'
dash_path.write_text(DASH_HTML.replace('__PAYLOAD__', payload), encoding='utf-8')
print(f'Wrote unified v2 dashboard: {dash_path} ({dash_path.stat().st_size:,} bytes)')

# 2. WRITE PRINT-READY OFFICIAL-STYLE 75-Q 2026 PREDICTED PAPER PDF
paper_sections = []
ans_rows = []
sol_blocks = []
def fmt_html(s):
    return re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', html.escape(str(s)))

for subj, col in [('physics', '#1D4ED8'), ('chemistry', '#0F766E'), ('maths', '#B45309')]:
    qs = PRED26[subj]['questions_25']
    mcqs = [q for q in qs if q['type'] == 'mcq']
    ints = [q for q in qs if q['type'] == 'integer']
    paper_sections.append(f'<div class="subj-banner" style="background:{col}"><span>{subj.upper()}</span><span>Section A: 20 MCQs &nbsp;·&nbsp; Section B: 5 Compulsory Integers</span></div>')
    paper_sections.append('<div class="sec-sub">SECTION A — Multiple Choice Questions (+4 / &minus;1)</div>')
    for q in mcqs:
        opts = ''.join(f'<div class="po"><strong>({k})</strong> {html.escape(q["options"][k])}</div>' for k in ['A','B','C','D'])
        paper_sections.append(f'<div class="pq"><div class="pq-h"><span class="qn">Q{q["q_no"]}.</span> <span class="qmeta">{html.escape(q["nta_unit"])} · {q["confidence_pct"]}% conf</span></div><div class="qt">{fmt_html(q["question_text"])}</div><div class="pgrid">{opts}</div></div>')
    paper_sections.append('<div class="sec-sub">SECTION B — Compulsory Numerical Value Questions (+4 / &minus;1)</div>')
    for q in ints:
        paper_sections.append(f'<div class="pq"><div class="pq-h"><span class="qn">Q{q["q_no"]}.</span> <span class="qmeta">{html.escape(q["nta_unit"])} · {q["confidence_pct"]}% conf</span></div><div class="qt">{fmt_html(q["question_text"])}</div><div class="ans-line">Answer: _____________</div></div>')
    # Answer key & solutions
    ans_cells = ', '.join(f'<b>{q["q_no"]}:</b> {html.escape(str(q["correct_answer"]))}' for q in qs)
    ans_rows.append(f'<tr><td style="font-weight:800;color:{col};width:110px;">{subj.title()}</td><td>{ans_cells}</td></tr>')
    sol_blocks.append(f'<h3 style="color:{col};margin:12px 0 6px;">{subj.title()} — Brief Verified Solutions</h3>')
    for q in qs:
        sol_blocks.append(f'<div class="sol"><b>Q{q["q_no"]} [{html.escape(str(q["correct_answer"]))}]:</b> {html.escape(q["solution"])}</div>')

PAPER_HTML = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"/>
<title>JEE Main 2026 Predicted Question Paper (v2.0)</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css"/>
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>
<style>
  @page {{ size: A4 portrait; margin: 13mm 12mm; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; font-family: 'Segoe UI', Arial, sans-serif; font-size: 9pt; line-height: 1.44; color: #0F172A; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  .cover {{ border: 2px solid #0F172A; border-radius: 8px; padding: 14px 18px; margin-bottom: 12px; background: #F8FAFC; }}
  .cover-top {{ display:flex; justify-content:space-between; font-size:7.5pt; font-weight:700; letter-spacing:0.08em; color:#475569; text-transform:uppercase; margin-bottom:4px; }}
  .cover h1 {{ margin: 0 0 4px; font-size: 19pt; letter-spacing:-0.02em; }}
  .cover-meta {{ display:flex; justify-content:space-between; font-size:8.2pt; border-top:1px solid #CBD5E1; padding-top:6px; margin-top:6px; }}
  .lock {{ font-family: Consolas, monospace; font-size: 6.5pt; color: #166534; background:#ECFDF5; border:1px solid #86EFAC; padding:3px 6px; border-radius:4px; margin-top:6px; }}
  .subj-banner {{ color:#fff; padding: 7px 12px; border-radius: 6px; display:flex; justify-content:space-between; font-weight:800; font-size:10.5pt; margin: 12px 0 6px; page-break-before: always; break-before: page; }}
  .subj-banner:first-of-type {{ page-break-before: avoid; break-before: avoid; }}
  .sec-sub {{ font-size: 8pt; font-weight: 800; letter-spacing: 0.06em; text-transform: uppercase; color: #334155; border-bottom: 1.5px solid #0F172A; padding-bottom: 2px; margin: 8px 0 6px; break-after: avoid; }}
  .pq {{ padding: 5.5px 0; border-bottom: 0.5pt solid #E2E8F0; break-inside: avoid; }}
  .pq-h {{ display:flex; justify-content:space-between; align-items:baseline; margin-bottom:2px; }}
  .qn {{ font-weight:800; font-size:9.3pt; }}
  .qmeta {{ font-size:6.8pt; color:#64748B; font-weight:600; }}
  .qt {{ margin-bottom:3px; }}
  .pgrid {{ display:grid; grid-template-columns: 1fr 1fr; gap: 2px 10px; font-size:8.4pt; color:#1E293B; }}
  .ans-line {{ font-size:8pt; color:#475569; margin-top:3px; }}
  .key-page {{ page-break-before: always; break-before: page; }}
  table.kt {{ width:100%; border-collapse:collapse; font-size:8pt; margin-bottom:10px; }}
  table.kt td {{ border:1px solid #CBD5E1; padding:6px 8px; line-height:1.5; }}
  .sol {{ font-size:7.6pt; padding:3px 0; border-bottom:0.5pt dashed #E2E8F0; break-inside: avoid; }}
  .katex {{ font-size: 1em; }}
</style></head><body>
<div class="cover">
  <div class="cover-top"><span>Blind Empirical Forecast · v2.0 Pendulum-Aware</span><span>Time: 3 Hours · Max Marks: 300</span></div>
  <h1>JEE Main 2026 — Predicted Question Paper (Full 75 Qs)</h1>
  <div style="font-size:8.3pt;color:#334155;">Built strictly from 2020–2025 JEE Main data (109 past shifts + 2025 full census + Round 1 lessons) with zero 2026 access. Backtested post-lock on 3 actual April 2026 shifts (225 Qs): <strong>76.0% chapter hit rate</strong> &amp; <strong>88.5% big-mover swing direction accuracy</strong>.</div>
  <div class="cover-meta"><span><strong>Pattern:</strong> 25 Qs / Subject (20 MCQ + 5 Compulsory NVQ)</span><span><strong>Marking:</strong> +4 Correct / &minus;1 Incorrect</span><span><strong>Verification:</strong> All 75 answers Python-checked</span></div>
  <div class="lock">SHA-256 LOCK: {LH26['SHA256']} &nbsp;|&nbsp; LOCKED_AT_UTC: {LH26['LOCKED_AT_UTC']}</div>
</div>
{''.join(paper_sections)}
<div class="key-page">
  <h2 style="margin:0 0 8px;border-bottom:2px solid #0F172A;padding-bottom:3px;">Answer Key &amp; Verified Step-by-Step Solutions</h2>
  <table class="kt">{''.join(ans_rows)}</table>
  {''.join(sol_blocks)}
</div>
<script>
  renderMathInElement(document.body, {{
    delimiters: [{{left:'$$',right:'$$',display:true}},{{left:'$',right:'$',display:false}}],
    throwOnError: false, strict: false
  }});
  window.__K_OK__ = true;
</script>
</body></html>'''

tmp_p = REP / '_paper26_tmp.html'
tmp_p.write_text(PAPER_HTML, encoding='utf-8')
pdf_rep = REP / 'JEE_Main_2026_Predicted_Paper_v2.pdf'
pdf_top = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_Main_2026_Predicted_Paper_v2.pdf')
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 900, 'height': 1200})
    pg.goto(tmp_p.resolve().as_uri(), wait_until='networkidle')
    pg.wait_for_function('() => window.__K_OK__ === true', timeout=15000)
    kerr = pg.locator('.katex-error').count()
    kok = pg.locator('.katex').count()
    print(f'2026 Predicted Paper PDF KaTeX: ok={kok}, errors={kerr}')
    pg.pdf(path=str(pdf_rep), print_background=True, prefer_css_page_size=True)
    b.close()
tmp_p.unlink(missing_ok=True)
pdf_top.write_bytes(pdf_rep.read_bytes())
print(f'Wrote PDF: {pdf_top} ({pdf_top.stat().st_size:,} bytes)')
