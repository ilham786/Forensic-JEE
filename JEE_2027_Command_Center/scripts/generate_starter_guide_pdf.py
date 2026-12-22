"""
Generate: Forensic_JEE_2027_Zero_to_Score_Starter_Guide.pdf
A 6-page, publication-grade, zero-orphan A4 Portrait PDF concluding the entire
Zero-to-Score JEE Main 2027 starting plan using exact verified numbers from
2027_V3_MASTER_LOCKED.json — with subtle repeating Ilham Farooque watermarks.
"""
import json, html, re
from pathlib import Path
from playwright.sync_api import sync_playwright

FJ_ROOT = Path(r'c:\Users\Lenovo\Downloads\Forensic-JEE')
JEE_ROOT = Path(r'c:\Users\Lenovo\Downloads\JEE')
M27 = json.loads((FJ_ROOT / 'JEE_2027_Command_Center' / 'data' / '2027_V3_MASTER_LOCKED.json').read_text(encoding='utf-8'))
LH27 = dict(ln.split('=', 1) for ln in (FJ_ROOT / 'JEE_2027_Command_Center' / 'data' / 'LOCK_HASH_2027.txt').read_text(encoding='utf-8').strip().splitlines() if '=' in ln)

def esc(s):
    return html.escape(str(s if s is not None else ''))

def get_unit(subj, needle):
    for u in M27[subj]['study_blueprint']:
        if needle.lower() in u['unit'].lower():
            return u
    raise KeyError(f'Unit not found: {subj} / {needle}')

# Exact curated beginner-first priority orders (ROI + foundation order)
PHY_TOP10_KEYS = [
    ('Physics and Measurement', 'Pure easy marks: errors, dimensions & sig figs'),
    ('Dual Nature', 'Short formula chapter: photoelectric & de Broglie'),
    ('Atoms and Nuclei', 'Bohr scaling + binding energy Q-value (no radioactivity!)'),
    ('Electronic Devices', 'Logic gates (De Morgan) + Zener diode regulator'),
    ('Electromagnetic Waves', 'Tiny 2.5h unit: E/B=c, E×B direction, pressure'),
    ('Kinetic Theory of Gases', 'Short formulas: v_rms, γ_mix, DOF, mean free path'),
    ('Experimental Skills', 'Vernier/screw gauge zero error & meter bridge'),
    ('Properties of Solids and Liquids', 'High-weightage formulas: Y, drops/bubbles, Stokes'),
    ('Current Electricity', 'Cells, galvanometer conversion & Wheatstone'),
    ('Optics', '#1 Physics weightage: Lens Maker, YDSE, Brewster'),
]

CHM_TOP10_KEYS = [
    ('Classification of Elements', 'Fastest Chem ROI: IE, ΔegH & oxide trends'),
    ('Coordination Compounds', '#1 Chem unit: VBT, μ, CFSE & isomerism'),
    ('Chemical Bonding', 'Core base: VSEPR, MOT bond order, dipole & H-bond'),
    ('Solutions', 'Formula goldmine: van ’t Hoff i, ΔTb/ΔTf, Raoult'),
    ('Atomic Structure', 'Overlaps Physics! Bohr, Rydberg, radial/angular nodes'),
    ('d- and f-Block', 'KMnO₄/K₂Cr₂O₇, E° anomalies, lanthanoid contraction'),
    ('Biomolecules', 'Pure NCERT: sugars, DNA/RNA & vitamin table'),
    ('p-Block Elements', 'Trimmed trends only: inert pair, BF₃ vs BBr₃, hydrides'),
    ('Chemical Kinetics', '1st-order Pₜ gas law, half-life & Arrhenius Ea'),
    ('Purification and Characterisation', 'Lassaigne, distillation, Kjeldahl/Dumas'),
]

MTH_TOP9_KEYS = [
    ('Vector Algebra', 'Fastest clean Maths: dot/cross, projection, coplanar'),
    ('Three Dimensional Geometry', 'Guaranteed skew-line SD & foot/image of perp'),
    ('Matrices and Determinants', 'adj(adj(kA)), Cayley-Hamilton & Cramer 3×3'),
    ('Sets, Relations and Functions', 'Equivalence/RST counting & one-one/onto'),
    ('Sequence and Series', 'AP/GP/AM-GM, telescoping partial fractions, AGP'),
    ('Differential Equations', 'Most repeated! dx/dy + P(y)x = Q(y) linear ODE'),
    ('Statistics and Probability', 'Start with Stats: wrong-obs mean & variance formula'),
    ('Binomial Theorem', 'Remainder mod p, independent term & weighted sums'),
    ('Co-ordinate Geometry', '#1 Maths unit: start with Lines + Circles first'),
]

PHY_TOP10 = [(get_unit('physics', k), why) for k, why in PHY_TOP10_KEYS]
CHM_TOP10 = [(get_unit('chemistry', k), why) for k, why in CHM_TOP10_KEYS]
MTH_TOP9  = [(get_unit('maths', k), why) for k, why in MTH_TOP9_KEYS]

def remaining_units(subj, picked):
    picked_names = {u['unit'] for u, _ in picked}
    return sorted([u for u in M27[subj]['study_blueprint'] if u['unit'] not in picked_names], key=lambda x: -x['pred_2027_pct'])

PHY_REST = remaining_units('physics', PHY_TOP10)
CHM_REST = remaining_units('chemistry', CHM_TOP10)
MTH_REST = remaining_units('maths', MTH_TOP9)

# Quick ROI bar SVG (Top 12 across ALL subjects by Q/hr)
def build_top_roi_svg():
    all_u = []
    for subj, col, tag in [('physics', '#1D4ED8', 'PHY'), ('chemistry', '#0F766E', 'CHM'), ('maths', '#B45309', 'MTH')]:
        for u in M27[subj]['study_blueprint']:
            roi = u['exp_q_per_shift'] / max(u['study_hours'], 0.5)
            all_u.append({'name': u['unit'], 'tag': tag, 'col': col, 'roi': roi, 'q': u['exp_q_per_shift'], 'h': u['study_hours'], 'pct': u['pred_2027_pct']})
    top = sorted(all_u, key=lambda x: -x['roi'])[:12]
    max_r = top[0]['roi'] + 0.04
    w, rh, pt, pl, pr = 720, 20.5, 16, 232, 118
    h = pt + len(top) * rh + 8
    pw = w - pl - pr
    svg = [f'<svg viewBox="0 0 {w} {h}" class="svg-c">']
    for i, it in enumerate(top):
        y = pt + i * rh
        lbl = it['name'] if len(it['name']) <= 34 else it['name'][:32] + '…'
        bw = (it['roi'] / max_r) * pw
        svg.append(f'<text x="{pl-8}" y="{y+12.5}" text-anchor="end" font-size="9.2" font-weight="600" fill="#1E293B">{esc(lbl)}</text>')
        svg.append(f'<rect x="{pl}" y="{y+3.5}" width="{pw}" height="11" rx="3" fill="#F1F5F9"/>')
        svg.append(f'<rect x="{pl}" y="{y+3.5}" width="{bw:.1f}" height="11" rx="3" fill="{it["col"]}"/>')
        svg.append(f'<rect x="{pl+pw+6}" y="{y+3}" width="26" height="12" rx="3" fill="{it["col"]}18"/>')
        svg.append(f'<text x="{pl+pw+19}" y="{y+11.7}" text-anchor="middle" font-size="7.5" font-weight="800" fill="{it["col"]}">{it["tag"]}</text>')
        svg.append(f'<text x="{pl+pw+38}" y="{y+12}" font-size="8.4" font-weight="700" fill="#0F172A">{it["roi"]:.2f} <tspan fill="#64748B" font-weight="500">({it["q"]:.2f}Q/{it["h"]}h)</tspan></text>')
    svg.append('</svg>')
    return ''.join(svg)

def build_subj_tbl(items, accent):
    trs = []
    for idx, (u, why) in enumerate(items, 1):
        roi = u['exp_q_per_shift'] / max(u['study_hours'], 0.5)
        topics = ' · '.join(u['predicted_topics'][:3])
        trap = u['key_trap']
        trs.append(f'''<tr>
          <td class="tc"><span class="rank-b" style="background:{accent};">{idx}</span></td>
          <td><div class="un">{esc(u['unit'])}</div><div class="uwhy">{esc(why)}</div></td>
          <td class="tc"><b>{u['pred_2027_pct']:.2f}%</b><div class="um">{u['exp_q_per_shift']:.2f} Q</div></td>
          <td class="tc"><b>{u['study_hours']}h</b><div class="um">{roi:.2f} Q/h</div></td>
          <td><div class="utop">{esc(topics)}</div></td>
          <td class="utrap">{esc(trap)}</td>
        </tr>''')
    return ''.join(trs)

def rest_chips(units, cls):
    return ' '.join(f'<span class="rchip {cls}"><b>{esc(u["unit"])}</b> ({u["pred_2027_pct"]:.1f}% · {u["study_hours"]}h)</span>' for u in units)

def build_tracker_rows(items, tag, col):
    rows = []
    for i, (u, _) in enumerate(items, 1):
        rows.append(f'<tr><td class="tc"><span class="chk-sq"></span></td><td><b style="color:{col};">{tag}{i}</b></td><td>{esc(u["unit"])}</td><td class="tc">{u["pred_2027_pct"]:.1f}%</td><td class="tc">{u["study_hours"]}h</td><td class="tc">☐ 1-Pg Notes</td><td class="tc">☐ 25 PYQs</td><td class="tc">___ / 25</td></tr>')
    return ''.join(rows)

def sum_stats(items):
    tot_p = sum(u['pred_2027_pct'] for u, _ in items)
    tot_q = sum(u['exp_q_per_shift'] for u, _ in items)
    tot_h = sum(u['study_hours'] for u, _ in items)
    return tot_p, tot_q, tot_h

phy_p, phy_q, phy_h = sum_stats(PHY_TOP10)
chm_p, chm_q, chm_h = sum_stats(CHM_TOP10)
mth_p, mth_q, mth_h = sum_stats(MTH_TOP9)

WATERMARK_CSS = '''
  .wm-layer {
    position: fixed; inset: 0; pointer-events: none; z-index: 9999;
    overflow: hidden; opacity: 0.052; mix-blend-mode: multiply;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='320' height='220' viewBox='0 0 320 220'%3E%3Cg transform='rotate(-26 160 110)'%3E%3Ctext x='160' y='108' text-anchor='middle' font-family='Inter,Arial,sans-serif' font-size='21' font-weight='700' letter-spacing='2.5' fill='%23334155'%3EIlham Farooque%3C/text%3E%3Ctext x='160' y='128' text-anchor='middle' font-family='Inter,Arial,sans-serif' font-size='8.5' font-weight='600' letter-spacing='3.2' fill='%2364748B'%3EFORENSIC JEE %C2%B7 2027 GUIDE%3C/text%3E%3C/g%3E%3C/svg%3E");
    background-repeat: repeat; background-size: 320px 220px;
  }
  @media screen { .wm-layer { display: none; } }
'''
WATERMARK_DIV = '<div class="wm-layer" aria-hidden="true"></div>'

sprint_28 = [
    ('Day 1', 'Dec 23', 'Wave 1 · Easy Floor', 'PHY: Units/Errors + Dual Nature · CHM: Periodicity (all 3 = 13h total)', 'MVD: Units/Errors formulas + 12 PYQs'),
    ('Day 2', 'Dec 24', 'Wave 1 · Easy Floor', 'PHY: Atoms & Nuclei (Bohr + Q-val) · MTH: Vector Algebra Pt 1 (Dot/Cross)', 'MVD: Bohr formulas + 10 Vector PYQs'),
    ('Day 3', 'Dec 25', 'Wave 1 · Easy Floor', 'PHY: Logic Gates + Zener · CHM: Biomolecules (NCERT table) · MTH: Vectors Pt 2', 'MVD: De Morgan + Zener + 10 Bio PYQs'),
    ('Day 4', 'Dec 26', 'Wave 1 · Easy Floor', 'PHY: EM Waves + KTG + Exp Skills (Vernier/Screw) · MTH: 3D Skew Lines Pt 1', 'MVD: Vernier zero-error + EM wave ratio'),
    ('Day 5', 'Dec 27', 'CBT MOCK 1 + AUDIT', 'Sit 3-hr 2025/2026 paper (9–12 AM) · 90m 4-Bucket Error Log · MTH: 3D Pt 2', 'MVD: Only Error Log + 10 3D PYQs'),
    ('Day 6–7', 'Dec 28–29', 'Wave 2 · Inorganic Kings', 'CHM: Coordination Compounds (VBT, CFT, CFSE, μ) · MTH: Matrices & Determinants', 'MVD: CFSE table + adj(adj(kA)) drill'),
    ('Day 8–9', 'Dec 30–31', 'Wave 2 · Admin + Core', 'ADMIN: City Intimation Slip (Dec 30)! CHM: Chemical Bonding + MOT · Solutions', 'MVD: VSEPR + van ’t Hoff i 12 PYQs'),
    ('Day 10–11', 'Jan 1–2', 'Wave 2 · High-Weightage', 'PHY: Solids & Liquids (Y, Drops, Stokes) · MTH: Sets, Relations & Functions', 'MVD: Drop/bubble + RST counting drill'),
    ('Day 12', 'Jan 3', 'CBT MOCK 2 + AUDIT', 'Full 3-hr Mock 2 (Shift 1 sync) · Redo every wrong NVQ + CHM: Atomic Structure', 'MVD: Review Mock 2 traps only'),
    ('Day 13–14', 'Jan 4–5', 'Wave 3 · S2 Reg + Core', 'ADMIN: Session 2 Reg opens Jan 5 (closes Feb 3!) · CHM: d/f-Block + p-Block trends', 'MVD: KMnO₄/K₂Cr₂O₇ + inert pair'),
    ('Day 15–16', 'Jan 6–7', 'Wave 3 · Repeat Engines', 'PHY: Current Electricity · MTH: Sequence & Series + Diff Eq (dx/dy linear ODE)', 'MVD: Galvanometer + ODE IF drill'),
    ('Day 17–18', 'Jan 8–9', 'Wave 3 · Quick Snipes', 'CHM: Chemical Kinetics + Practical/Purification · MTH: Statistics (Variance) + Binomial', 'MVD: 1st-order Pₜ + wrong-obs variance'),
    ('Day 19', 'Jan 10', 'CBT MOCK 3 + AUDIT', 'Full 3-hr Mock 3 (Shift 2 sync) · Audit Time Sinks · CHM: GOC Foundations Pt 1', 'MVD: Error-Log NVQ redo only'),
    ('Day 20–22', 'Jan 11–13', 'Wave 4 · Heavyweights', 'ADMIN: Admit Card Jan 13! PHY: Optics (Lens Maker, YDSE, Brewster) · MTH: Lines+Circles', 'MVD: Silvered lens + YDSE slab shift'),
    ('Day 23–24', 'Jan 14–15', 'Wave 4 · Bonus Stack', 'CHM: GOC Pt 2 + Hydrocarbons essentials · PHY: Electrostatics/Capacitors overview', 'MVD: Acid/base order + Gauss cube flux'),
    ('Day 25', 'Jan 16', 'MOCK 4 (OUR 2027 PAPER)', 'Run Forensic JEE 2027 Predicted Paper PDF as Dress Rehearsal + Full Solutions Audit', 'MVD: Read Red-Box Traps & Rotation Watch'),
    ('Day 26–27', 'Jan 17–18', 'Trap & NVQ Zero-Out', 'Zero new chapters! Redo ALL Error-Log NVQs · Salt colours · Unit 20 lab formulas', 'MVD: Top-20 trap cards only'),
    ('Day 28', 'Jan 19', 'Peak Calm & Taper', '1-page formula scan, exam kit packed (ID, 2 photos, pen), sleep 8+ hrs. Exam Jan 20!', 'MVD: Calm walk + light formula skim'),
]
sp_trs = ''.join(f'<tr><td><b>{d}</b><div class="um">{dt}</div></td><td><span class="ph-b">{esc(ph)}</span></td><td>{esc(f)}</td><td class="um-d">{esc(m)}</td></tr>' for d,dt,ph,f,m in sprint_28)

html_doc = f'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"/>
<title>Forensic JEE — 2027 Zero-to-Score Starter Guide</title>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet"/>
<style>
  @page {{
    size: A4 portrait;
    margin: 9mm 9.5mm 10mm 9.5mm;
    @bottom-left {{ content: "Forensic JEE · 2027 Zero-to-Score Starter Guide · Developed by Ilham Farooque"; font-family:'Inter',sans-serif; font-size:6.3pt; color:#94A3B8; }}
    @bottom-right {{ content: "Page " counter(page) " of " counter(pages); font-family:'Inter',sans-serif; font-size:6.6pt; font-weight:700; color:#64748B; }}
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:'Inter','Segoe UI',Arial,sans-serif; font-size:7.6pt; line-height:1.34; color:#0F172A; -webkit-print-color-adjust:exact; print-color-adjust:exact; }}
  .pb {{ page-break-before:always; break-before:page; }}

  /* HERO PAGE 1 */
  .hero {{ background:linear-gradient(135deg,#0C1220 0%,#14233F 65%,#0F2429 100%); color:#fff; border-radius:11px; padding:16px 20px; margin-bottom:10px; position:relative; overflow:hidden; }}
  .hero::before {{ content:""; position:absolute; top:0; left:0; right:0; height:4px; background:linear-gradient(90deg,#3B82F6,#14B8A6,#F59E0B); }}
  .h-top {{ display:flex; justify-content:space-between; align-items:center; font-size:6.8pt; font-weight:700; letter-spacing:.09em; text-transform:uppercase; color:#93C5FD; margin-bottom:6px; }}
  .h-stamp {{ background:rgba(240,194,88,.18); border:1px solid rgba(240,194,88,.45); color:#FCD34D; padding:2.5px 8px; border-radius:99px; font-size:6.4pt; }}
  .hero h1 {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:21pt; line-height:1.08; margin:0 0 6px; letter-spacing:-.025em; }}
  .hero h1 em {{ font-family:'Instrument Serif',Georgia,serif; font-style:italic; font-weight:400; color:#F5C86B; }}
  .hero p {{ margin:0; font-size:8.2pt; color:#CBD5E1; line-height:1.45; }}

  .kpi-row {{ display:grid; grid-template-columns:repeat(4,1fr); gap:8px; margin-bottom:10px; }}
  .kpi {{ border:1px solid #CBD5E1; border-top:3.5px solid #1D4ED8; border-radius:8px; padding:8px 10px; background:#fff; }}
  .kpi.k2 {{ border-top-color:#0F766E; }} .kpi.k3 {{ border-top-color:#B45309; }} .kpi.k4 {{ border-top-color:#15803D; }}
  .kv {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:15pt; font-weight:800; line-height:1.05; }}
  .kl {{ font-size:6.9pt; font-weight:700; color:#1E293B; margin-top:2px; }}
  .ks {{ font-size:6.1pt; color:#64748B; }}

  .box {{ border:1px solid #CBD5E1; border-radius:9px; padding:7.5px 10px; margin-bottom:6.5px; background:#fff; break-inside:avoid; }}
  .box-soft {{ background:#F8FAFC; }}
  .sec-title {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:9.8pt; font-weight:800; color:#0F172A; margin:0 0 3px; display:flex; justify-content:space-between; align-items:center; }}
  .sec-sub {{ font-size:6.9pt; color:#475569; margin:0 0 6px; }}
  .svg-c {{ width:100%; height:auto; display:block; }}

  .two-stage {{ display:grid; grid-template-columns:1.15fr 1fr; gap:8px; margin-top:4px; }}
  .st-box {{ border-radius:8px; padding:8px 10px; border:1px solid #BFDBFE; background:#EFF6FF; font-size:7pt; }}
  .st-box.s2 {{ border-color:#86EFAC; background:#ECFDF5; }}
  .st-box > b:first-child {{ display:block; font-size:7.6pt; color:#0F172A; margin-bottom:2px; }}

  .dates-row {{ display:grid; grid-template-columns:repeat(4,1fr); gap:7px; margin-bottom:9px; }}
  .dt {{ border:1px solid #CBD5E1; border-left:3.5px solid #1D4ED8; border-radius:6px; padding:6px 8px; background:#F8FAFC; font-size:6.5pt; }}
  .dt.warn {{ border-left-color:#D97706; background:#FFFBEB; border-color:#FDE68A; }}
  .dt.ok {{ border-left-color:#15803D; background:#ECFDF5; border-color:#86EFAC; }}
  .dt > b:first-child {{ display:block; font-size:7.4pt; color:#0F172A; }}

  .rule-bar {{ background:#FFFBEB; border:1px solid #FDE68A; border-left:4px solid #D97706; border-radius:8px; padding:8px 11px; font-size:7.05pt; color:#78350F; line-height:1.42; }}
  .rule-bar b {{ color:#92400E; }}

  /* SUBJECT HEADERS & TABLES */
  .s-bar {{ color:#fff; border-radius:8px; padding:8px 12px; margin-bottom:7px; display:flex; justify-content:space-between; align-items:center; }}
  .s-bar h2 {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:12.5pt; margin:0; letter-spacing:-.015em; }}
  .s-bar span {{ font-size:6.9pt; font-weight:600; opacity:.92; text-align:right; }}

  .stat-pill-row {{ display:grid; grid-template-columns:repeat(3,1fr); gap:7px; margin-bottom:8px; }}
  .sp-card {{ background:#F8FAFC; border:1px solid #CBD5E1; border-radius:7px; padding:6px 9px; text-align:center; }}
  .sp-card > b:first-child {{ display:block; font-family:'Plus Jakarta Sans',sans-serif; font-size:11.5pt; color:#0F172A; }}
  .sp-card span {{ font-size:6.2pt; color:#64748B; font-weight:600; }}

  table.pt {{ width:100%; border-collapse:collapse; table-layout:fixed; margin-bottom:6px; }}
  table.pt th {{ background:#1E293B; color:#fff; padding:3.8px 4.5px; font-size:6.35pt; text-align:left; }}
  table.pt td {{ border-bottom:0.5pt solid #CBD5E1; padding:2.45px 4.5px; vertical-align:top; word-wrap:break-word; line-height:1.19; }}
  table.pt tr:nth-child(even) td {{ background:#F8FAFC; }}
  table.pt tr {{ break-inside:avoid; }}
  .tc {{ text-align:center; }}
  .rank-b {{ display:inline-flex; width:16px; height:16px; align-items:center; justify-content:center; border-radius:50%; color:#fff; font-weight:800; font-size:6.5pt; }}
  .un {{ font-weight:800; font-size:6.85pt; color:#0F172A; line-height:1.18; }}
  .uwhy {{ font-size:5.85pt; color:#475569; margin-top:1px; line-height:1.18; }}
  .um {{ font-size:5.75pt; color:#64748B; margin-top:1px; }}
  .utop {{ font-size:6.1pt; color:#1E293B; line-height:1.2; }}
  .utrap {{ font-size:5.85pt; color:#991B1B; line-height:1.19; }}

  .rchip {{ display:inline-block; padding:2.5px 6px; border-radius:5px; font-size:6.2pt; margin:2px 3px 2px 0; border:0.6pt solid #CBD5E1; background:#F8FAFC; color:#1E293B; }}
  .rchip.cp {{ border-color:#BFDBFE; background:#EFF6FF; }}
  .rchip.cc {{ border-color:#99F6E4; background:#F0FDFA; }}
  .rchip.cm {{ border-color:#FDE68A; background:#FFFBEB; }}

  .chain-row {{ display:grid; grid-template-columns:1fr auto 1fr auto 1fr auto 1fr auto 1fr; gap:4px; align-items:center; margin-top:5px; }}
  .ch-box {{ background:#F0FDFA; border:1px solid #5EEAD4; border-radius:6px; padding:5px 4px; text-align:center; font-size:6.3pt; }}
  .ch-box b {{ display:block; color:#0F766E; font-size:6.8pt; }}
  .ch-arr {{ font-weight:800; color:#0F766E; font-size:10pt; }}

  .tpl-grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:6px; margin-top:5px; }}
  .tpl {{ background:#FFFBEB; border:1px solid #FDE68A; border-radius:6px; padding:4.5px 7px; font-size:6.15pt; }}
  .tpl > b:first-child {{ display:block; font-family:'JetBrains Mono',monospace; font-size:6.4pt; color:#92400E; margin-bottom:2px; }}

  /* PAGE 5 CALENDAR */
  .loop-row {{ display:grid; grid-template-columns:repeat(3,1fr); gap:7px; margin-bottom:8px; }}
  .loop-c {{ border:1px solid #CBD5E1; border-top:3px solid #0F172A; border-radius:7px; padding:7px 9px; background:#F8FAFC; font-size:6.6pt; }}
  .loop-c > b:first-child {{ display:block; font-size:7.3pt; color:#0F172A; margin-bottom:2px; }}
  table.cal {{ width:100%; border-collapse:collapse; font-size:6.35pt; }}
  table.cal th {{ background:#0F172A; color:#fff; padding:4px 5px; text-align:left; font-size:6.3pt; }}
  table.cal td {{ border-bottom:0.5pt solid #CBD5E1; padding:3.5px 5px; vertical-align:top; }}
  table.cal tr:nth-child(even) td {{ background:#F8FAFC; }}
  .ph-b {{ display:inline-block; padding:1.5px 5px; border-radius:4px; background:#EFF6FF; color:#1D4ED8; font-weight:700; font-size:5.9pt; white-space:nowrap; }}
  .um-d {{ font-size:6pt; color:#475569; }}

  /* PAGE 6 EXAM KIT + TRACKER */
  .pass-row {{ display:grid; grid-template-columns:repeat(4,1fr); gap:6px; margin-bottom:8px; }}
  .pc {{ border:1px solid #CBD5E1; border-top:3px solid #1D4ED8; border-radius:7px; padding:6px 8px; font-size:6.25pt; background:#fff; }}
  .pc > b:first-child {{ display:block; font-size:6.8pt; margin-bottom:1.5px; color:#0F172A; }}
  .del-box {{ background:#FEF2F2; border:1px solid #FECACA; border-left:4px solid #DC2626; border-radius:7px; padding:7px 10px; font-size:6.5pt; color:#7F1D1D; margin-bottom:8px; line-height:1.38; }}
  .del-box b {{ color:#991B1B; }}
  table.trk {{ width:100%; border-collapse:collapse; font-size:6.05pt; }}
  table.trk th {{ background:#1E293B; color:#fff; padding:3px 4px; font-size:5.9pt; text-align:left; }}
  table.trk td {{ border-bottom:0.45pt solid #CBD5E1; padding:2.2px 4px; vertical-align:middle; }}
  table.trk tr:nth-child(even) td {{ background:#F8FAFC; }}
  .chk-sq {{ display:inline-block; width:8.5px; height:8.5px; border:1pt solid #475569; border-radius:2px; background:#fff; }}

  .foot-cta {{ margin-top:7px; background:#0F172A; color:#fff; border-radius:7px; padding:7px 11px; font-size:6.55pt; display:flex; justify-content:space-between; align-items:center; }}
  .foot-cta b {{ color:#FCD34D; }}
  {WATERMARK_CSS}
</style></head><body>
{WATERMARK_DIV}

<!-- ==================== PAGE 1: EXECUTIVE STARTER BLUEPRINT ==================== -->
<div class="hero">
  <div class="h-top">
    <span>Forensic JEE · v3.0 Zero-to-Score Edition · Dec 23, 2026</span>
    <span class="h-stamp">Created by Ilham Farooque</span>
  </div>
  <h1>Starting From Zero? Here Is Your Exact <em>High-ROI</em> Plan for JEE Main 2027.</h1>
  <p>Built from <strong>7 years of real JEE Main data (11,013 questions)</strong> and verified through <strong>two SHA-256-locked blind backtests</strong> (74.7% → 76.0% chapter hit rate · 88.5% swing direction accuracy). Don’t start from Chapter 1 — start with the <strong>29 highest-return chapters</strong> ranked inside this guide.</p>
</div>

<div class="kpi-row">
  <div class="kpi"><div class="kv">28 Days</div><div class="kl">To Session 1 (Jan 20)</div><div class="ks">Rehearsal + High-ROI Floor</div></div>
  <div class="kpi k2"><div class="kv">29 Units</div><div class="kl">Priority Starter List</div><div class="ks">10 Phy · 10 Chem · 9 Maths</div></div>
  <div class="kpi k3"><div class="kv">76.0%</div><div class="kl">Proven Blind Hit Rate</div><div class="ks">171 / 225 real 2026 Qs</div></div>
  <div class="kpi k4"><div class="kv">~100 Days</div><div class="kl">To Session 2 (April 2–7)</div><div class="ks">Add heavyweights after Jan 28</div></div>
</div>

<div class="box box-soft">
  <div class="sec-title"><span>The Honest Two-Stage Strategy (Zero Fake Hype)</span><span style="font-size:6.8pt;color:#15803D;font-weight:700;">Best Realistic Path from Zero</span></div>
  <p class="sec-sub">Trying to finish 100% of the syllabus in 28 days leads to burnout and zero retention. Split your prep cleanly into two winning stages:</p>
  <div class="two-stage">
    <div class="st-box">
      <b>STAGE 1 · SESSION 1 (Dec 23 → Jan 20 · 28 Days)</b>
      Lock down the <strong>highest-ROI easy &amp; repeat-template chapters</strong> first (Modern Physics, Logic/Zener, Units, Periodicity, Coordination, Bonding, Vectors, 3D, Matrices, Stats, ODE). Target: <strong>90–130+ clean marks</strong> with zero negative-marking panic.
    </div>
    <div class="st-box s2">
      <b>STAGE 2 · SESSION 2 (Jan 29 → April 2 · 60+ Days)</b>
      Once your base is rock solid, add the remaining heavyweight chapters (<strong>Electrostatics, Magnetism, Rotation, Integral Calculus, Oxygen Organic, Equilibrium</strong>) and run full 3-hr mocks weekly to push sharply higher!
    </div>
  </div>
</div>

<div class="box">
  <div class="sec-title"><span>Top 12 Fastest-Return Chapters Across ALL Subjects (Q / Study Hour)</span><span style="font-size:6.6pt;color:#64748B;">Empirical 2027 v3.0 Engine</span></div>
  <p class="sec-sub">Exact expected questions per shift divided by estimated first-pass hours. Start with the longest bars first to build unstoppable momentum in Week 1!</p>
  {build_top_roi_svg()}
</div>

<div class="dates-row">
  <div class="dt"><b>Dec 30, 2026</b>Advance City Intimation Slip — download &amp; check centre city.</div>
  <div class="dt warn"><b>Jan 5 – Feb 3, 2027</b>Session 2 Registration — <strong>closes BEFORE S1 results!</strong></div>
  <div class="dt"><b>Jan 13, 2027</b>Session 1 Admit Card — confirm Shift 1 (AM) or Shift 2 (PM).</div>
  <div class="dt ok"><b>Jan 20 – 28, 2027</b>Session 1 Exam Window. Session 2 runs April 2–7, 2027.</div>
</div>

<div class="box box-soft" style="margin-bottom:8px;">
  <div class="sec-title"><span>What’s Inside This 6-Page Starter Guide</span></div>
  <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;font-size:6.75pt;color:#334155;">
    <div><b>Page 2 · Physics Top 10:</b> Exact order from <i>Units &amp; Errors</i> to <i>Optics</i> (~{phy_p:.1f}% / {phy_q:.1f} Qs in {phy_h:.0f}h).</div>
    <div><b>Page 3 · Chemistry Top 10:</b> Exact order + Organic chain rule (~{chm_p:.1f}% / {chm_q:.1f} Qs in {chm_h:.0f}h).</div>
    <div><b>Page 4 · Maths Sniper 9:</b> Repeat templates (~{mth_p:.1f}% / {mth_q:.1f} Qs) + 6 copy-paste formulas.</div>
    <div><b>Page 5 · 28-Day Calendar:</b> Daily beginner routine + Full Focus vs Low-Energy MVD failsafe.</div>
    <div><b>Page 6 · Exam Kit &amp; Tracker:</b> 4-Pass CBT order, Deleted Quarantine &amp; 29-box printable wall sheet.</div>
    <div><b>Interactive Companion:</b> Tick checkboxes live inside <i>Forensic JEE 2027 Command Center</i>.</div>
  </div>
</div>

<div class="rule-bar">
  <b>3 GOLDEN RULES BEFORE OPENING PAGE 2:</b> &nbsp;<b>(1) Stop passive binge-watching</b> — 45–90 min concepts, then jump straight into 2022–2026 PYQs. &nbsp;<b>(2) Respect Section B (+4 / −1)</b> — all 5 numericals are compulsory, so run the 3-second <b>S-U-R check</b> (Sign, Units, Rounding/×10ⁿ). &nbsp;<b>(3) Never skip a bad day</b> — switch to the <b>MVD failsafe column</b> on Page 5 so one tired day never breaks your streak.
</div>

<!-- ==================== PAGE 2: PHYSICS PRIORITY ORDER ==================== -->
<div class="pb">
  <div class="s-bar" style="background:linear-gradient(135deg,#1E3A8A,#1D4ED8);">
    <div><h2>1. Physics — Exact Starting Order (Top 10 First)</h2></div>
    <span>20 Official NTA Units · Optics #1 (11.1%)<br/>Start with short formula chapters for instant marks</span>
  </div>
  <div class="stat-pill-row">
    <div class="sp-card"><b>{phy_p:.1f}%</b><span>Share Covered by These 10 Units</span></div>
    <div class="sp-card"><b>{phy_q:.1f} Qs / shift</b><span>≈ {phy_q*4:.0f} Gross Marks Potential</span></div>
    <div class="sp-card"><b>{phy_h:.0f} hrs total</b><span>Short 1–7 take only 27.5 hrs!</span></div>
  </div>
  <table class="pt">
    <colgroup><col style="width:4.5%"/><col style="width:22%"/><col style="width:9%"/><col style="width:8.5%"/><col style="width:34%"/><col style="width:22%"/></colgroup>
    <thead><tr><th class="tc">#</th><th>Chapter &amp; Why Start Here</th><th class="tc">2027%</th><th class="tc">Time / ROI</th><th>Exact High-Probability Topics</th><th>Red-Box NTA Trap</th></tr></thead>
    <tbody>{build_subj_tbl(PHY_TOP10, '#1D4ED8')}</tbody>
  </table>

  <div class="box box-soft">
    <div class="sec-title"><span>Physics Wave 2 — Add These After Top 10 (Session 2 Bridge)</span><span style="font-size:6.5pt;color:#1D4ED8;">Remaining 10 Units</span></div>
    <p class="sec-sub">Don’t touch these in Week 1. Add <b>Electrostatics</b> &amp; <b>Thermodynamics</b> right after Optics — Thermodynamics overlaps directly with Chemistry!</p>
    <div>{rest_chips(PHY_REST, 'cp')}</div>
  </div>

  <div class="box" style="border-left:4px solid #1D4ED8;background:#EFF6FF;">
    <div class="sec-title" style="color:#1E3A8A;"><span>Beginner Physics Fast-Track Tip (First 27.5 Hours)</span></div>
    <p style="margin:0;font-size:7.1pt;color:#1E3A8A;line-height:1.45;">
      Complete <b>#1 to #7 first</b> (<i>Units &amp; Measurement → Dual Nature → Atoms &amp; Nuclei → Electronic Devices → EM Waves → KTG → Experimental Skills</i>). Together they take only <b>27.5 hours</b> and unlock <b>~6.4 questions (~25 marks)</b> almost purely from direct substitution! Notice the killer overlap: <b>Atoms &amp; Nuclei + Dual Nature</b> double-count straight into Chemistry’s <b>Atomic Structure</b>. Never waste a minute on deleted <i>Radioactivity decay law</i>, <i>Transistors</i>, <i>Potentiometer</i>, or <i>Communication Systems</i>.
    </p>
  </div>
</div>

<!-- ==================== PAGE 3: CHEMISTRY PRIORITY ORDER ==================== -->
<div class="pb">
  <div class="s-bar" style="background:linear-gradient(135deg,#115E59,#0F766E);">
    <div><h2>2. Chemistry — Exact Starting Order (Top 10 First)</h2></div>
    <span>20 Official NTA Units · Coordination #1 (8.0%)<br/>Fastest marks per minute in the exam hall</span>
  </div>
  <div class="stat-pill-row">
    <div class="sp-card"><b>{chm_p:.1f}%</b><span>Share Covered by These 10 Units</span></div>
    <div class="sp-card"><b>{chm_q:.1f} Qs / shift</b><span>≈ {chm_q*4:.0f} Gross Marks Potential</span></div>
    <div class="sp-card"><b>{chm_h:.0f} hrs total</b><span>Inorganic + NCERT first!</span></div>
  </div>
  <table class="pt">
    <colgroup><col style="width:4.5%"/><col style="width:22%"/><col style="width:9%"/><col style="width:8.5%"/><col style="width:34%"/><col style="width:22%"/></colgroup>
    <thead><tr><th class="tc">#</th><th>Chapter &amp; Why Start Here</th><th class="tc">2027%</th><th class="tc">Time / ROI</th><th>Exact High-Probability Topics</th><th>Red-Box NTA Trap</th></tr></thead>
    <tbody>{build_subj_tbl(CHM_TOP10, '#0F766E')}</tbody>
  </table>

  <div class="box">
    <div class="sec-title"><span>The Strict Organic Chemistry Order (Never Jump Straight to Named Reactions!)</span></div>
    <p class="sec-sub">If you skip GOC, every Organic reaction feels like random memorization. Follow this exact 5-step sequence after your Inorganic + Physical base:</p>
    <div class="chain-row">
      <div class="ch-box"><b>1. GOC</b>6.14% · 16h<br/>Effects, Acid/Base</div><div class="ch-arr">→</div>
      <div class="ch-box"><b>2. Hydrocarbons</b>6.07% · 14h<br/>Alkenes &amp; EAS</div><div class="ch-arr">→</div>
      <div class="ch-box"><b>3. Haloalkanes</b>2.46% · 7h<br/>SN1/SN2 &amp; E2</div><div class="ch-arr">→</div>
      <div class="ch-box"><b>4. Oxygen Org</b>7.61% · 18h<br/>Aldol, Phenol, Tests</div><div class="ch-arr">→</div>
      <div class="ch-box"><b>5. Amines (N)</b>4.46% · 11h<br/>Diazonium, Basicity</div>
    </div>
  </div>

  <div class="box box-soft">
    <div class="sec-title"><span>Chemistry Wave 2 — Add After Top 10 (Session 2 Bridge)</span><span style="font-size:6.5pt;color:#0F766E;">Remaining 10 Units</span></div>
    <p class="sec-sub">Prioritize <b>GOC → Hydrocarbons → Oxygen Organic → Electrochemistry/Redox</b> next; keep <b>Equilibrium</b> focused on Ksp &amp; pH basics first.</p>
    <div>{rest_chips(CHM_REST, 'cc')}</div>
  </div>

  <div class="box" style="border-left:4px solid #0F766E;background:#F0FDFA;">
    <div class="sec-title" style="color:#115E59;"><span>Exam-Hall Secret: Chemistry Gives You Your Confidence Floor</span></div>
    <p style="margin:0;font-size:7.1pt;color:#115E59;line-height:1.45;">
      In JEE Main, <b>Pass 1 (Minutes 0–40)</b> belongs exclusively to Chemistry. Bank every direct Inorganic, Biomolecules, Periodicity, and Coordination mark in <b>&lt;45 seconds per question</b>. Save messy Physical Chemistry numericals (Solutions, Kinetics, Redox Faraday calculations) for <b>Pass 4</b> so calculation fatigue never steals easy theory marks!
    </p>
  </div>
</div>

<!-- ==================== PAGE 4: MATHS SNIPER PLAYBOOK ==================== -->
<div class="pb">
  <div class="s-bar" style="background:linear-gradient(135deg,#92400E,#B45309);">
    <div><h2>3. Mathematics — The Smart Sniper Playbook (Top 9)</h2></div>
    <span>14 Official NTA Units · Co-ord #1 (14.0%)<br/>~43–48 marks secures ~99%ile in Maths!</span>
  </div>
  <div class="stat-pill-row">
    <div class="sp-card"><b>{mth_p:.1f}%</b><span>Share Covered by These 9 Units</span></div>
    <div class="sp-card"><b>{mth_q:.1f} Qs / shift</b><span>≈ {mth_q*4:.0f} Gross Marks Potential</span></div>
    <div class="sp-card"><b>{mth_h:.0f} hrs total</b><span>Snipe 7–10 clean Qs in exam!</span></div>
  </div>
  <table class="pt">
    <colgroup><col style="width:4.5%"/><col style="width:22%"/><col style="width:9%"/><col style="width:8.5%"/><col style="width:34%"/><col style="width:22%"/></colgroup>
    <thead><tr><th class="tc">#</th><th>Chapter &amp; Why Start Here</th><th class="tc">2027%</th><th class="tc">Time / ROI</th><th>Exact Repeat Template</th><th>Red-Box NTA Trap</th></tr></thead>
    <tbody>{build_subj_tbl(MTH_TOP9, '#B45309')}</tbody>
  </table>

  <div class="box">
    <div class="sec-title"><span>6 Copy-Paste JEE Main Repeat Templates (Master These Literally!)</span></div>
    <p class="sec-sub">Our 2025 &amp; 2026 blind backtests proved NTA recycles these exact mathematical skeletons shift after shift with fresh numbers:</p>
    <div class="tpl-grid">
      <div class="tpl"><b>dx/dy + P(y)x = Q(y)</b>Flipped linear ODE in <i>x</i> as a function of <i>y</i>. Always test flipping before giving up!</div>
      <div class="tpl"><b>|k·adj(adj(mA))|</b>Nested determinant scaling. Apply inner scalar <code>m^(n−1)</code> and sign <code>(−1)^n</code> step-by-step!</div>
      <div class="tpl"><b>Skew-Line SD = |(a₂−a₁)·(b₁×b₂)|/|b₁×b₂|</b>Watch non-standard signs like <code>(2−x)/3</code> and don’t miss both ± roots of λ!</div>
      <div class="tpl"><b>Wrong-Obs Variance</b>Rebuild <i>both</i> Σx and Σx² before applying <code>σ² = Σx²/n − x̄²</code>. Pure 4-mark gift!</div>
      <div class="tpl"><b>King’s Property (a+b−x)</b>Combine <code>I + I = 2I</code> on <code>[0, π]</code> or symmetric intervals — never forget dividing by 2!</div>
      <div class="tpl"><b>Two-Parabola / |x| Area</b>Find intersections, check even symmetry, and integrate <code>(Upper − Lower)</code> carefully.</div>
    </div>
  </div>

  <div class="box box-soft">
    <div class="sec-title"><span>Maths Wave 2 — Remaining 5 Units (Session 2 Expansion)</span><span style="font-size:6.5pt;color:#B45309;">Add After Your Base Is Solid</span></div>
    <p class="sec-sub"><b>Integral Calculus (11.2%)</b> is huge — attack <i>Definite King’s Property + Area Under Curves</i> first in Stage 2; skip long messy Indefinite drills.</p>
    <div>{rest_chips(MTH_REST, 'cm')}</div>
  </div>

  <div class="box" style="border-left:4px solid #B45309;background:#FFFBEB;">
    <div class="sec-title" style="color:#92400E;"><span>The 30-Second Bailout Rule (How Toppers Beat Maths Panic)</span></div>
    <p style="margin:0;font-size:7.1pt;color:#78350F;line-height:1.45;">
      In JEE Main 2026 shifts, just <b>11–12 clean solves (~43–48 marks)</b> reached ~99%ile in Maths! Never burn 12 minutes fighting one ego question. In the exam hall, spend <b>35 min hunting 7–10 familiar templates</b> (bail out at 30–45 sec if no opening appears), then use <b>20 min Wave 2</b> to finish 2–3 half-solved problems.
    </p>
  </div>
</div>

<!-- ==================== PAGE 5: 28-DAY CALENDAR & ROUTINE ==================== -->
<div class="pb">
  <div class="s-bar" style="background:linear-gradient(135deg,#0F172A,#1E293B);">
    <div><h2>4. Exact 28-Day Action Calendar (Dec 23 → Jan 19)</h2></div>
    <span>Designed for a Complete Beginner<br/>Includes Low-Energy MVD Failsafe Every Day</span>
  </div>

  <div class="loop-row">
    <div class="loop-c" style="border-top-color:#1D4ED8;"><b>STEP 1 · 45–90m Core Concept</b>One-shot or NCERT only. No textbook novels! Write ONLY formulas, exceptions &amp; conditions onto <b>1 single A4 sheet</b>.</div>
    <div class="loop-c" style="border-top-color:#0F766E;"><b>STEP 2 · 20–25 Recent PYQs</b>Solve strictly <b>2022–2026 PYQs</b> with a timer. Switch gears: <b>15/3</b> when stuck · <b>25/5</b> normal · <b>45/10</b> hyperfocus cap.</div>
    <div class="loop-c" style="border-top-color:#DC2626;"><b>STEP 3 · 4-Bucket Error Log</b>Tag every miss as <b>Concept</b>, <b>Trap</b>, <b>Sign/Unit</b>, or <b>Time</b>. Redo missed NVQs BEFORE opening any new chapter.</div>
  </div>

  <table class="cal">
    <colgroup><col style="width:11%"/><col style="width:19%"/><col style="width:45%"/><col style="width:25%"/></colgroup>
    <thead><tr><th>Day / Date</th><th>Phase</th><th>Full Focus Day Plan (~7–8 hrs)</th><th>Low-Energy MVD Failsafe (~2–3h)</th></tr></thead>
    <tbody>{sp_trs}</tbody>
  </table>

  <div class="box box-soft" style="margin-top:8px;">
    <div class="sec-title"><span>What Happens Right After Jan 28? (Session 2 April Expansion Bridge)</span><span style="font-size:6.5pt;color:#15803D;font-weight:700;">60+ Days Available</span></div>
    <p style="margin:0;font-size:6.85pt;color:#334155;line-height:1.45;">
      Take 2 days off after Session 1, review your provisional response sheet, and make sure your <b>Session 2 form is submitted before Feb 3</b>. Then spend <b>February</b> adding the next 4 big pillars (<i>Electrostatics/Magnetism, Integral Calculus + Area, Oxygen Organic, Thermodynamics</i>) + <b>March</b> doing 2 full CBT mocks every week + pure Error-Log &amp; Trap revision.
    </p>
  </div>
</div>

<!-- ==================== PAGE 6: EXAM KIT, QUARANTINE & WALL TRACKER ==================== -->
<div class="pb">
  <div class="s-bar" style="background:linear-gradient(135deg,#0F172A,#0F766E);">
    <div><h2>5. Exam-Hall Kit, Deleted List &amp; Printable Wall Tracker</h2></div>
    <span>Print this single page &amp; stick it on your wall<br/>Tick every chapter live as you conquer it!</span>
  </div>

  <div class="pass-row">
    <div class="pc" style="border-top-color:#0F766E;"><b>PASS 1 · 0–40 min (CHEM)</b>Sweep all 25 Qs fast. Bank Inorganic, Bio &amp; direct Organic first (&lt;45s each). Flag messy Physical NVQs for Pass 4.</div>
    <div class="pc" style="border-top-color:#1D4ED8;"><b>PASS 2 · 40–100 min (PHY)</b>Execute Modern Phy, Logic/Zener, Units, EM Waves, KTG, Optics &amp; Solids. Run <b>S-U-R check</b> on every NVQ.</div>
    <div class="pc" style="border-top-color:#B45309;"><b>PASS 3 · 100–160 min (MTH)</b>35m Wave 1 template hunt (<b>30-sec bailout!</b>) + 20m Wave 2 to finish 2–3 partially cracked items.</div>
    <div class="pc" style="border-top-color:#DC2626;"><b>PASS 4 · 160–180 min (AUDIT)</b>Solve flagged NVQs. Double-check units (K, m, S cm⁻¹), ×10⁻² factors, saved answers — <b>zero blind guesses!</b></div>
  </div>

  <div class="del-box">
    <b>PERMANENTLY DELETED SYLLABUS — SKIP 100% (SAVE 30+ WASTED HOURS!):</b><br/>
    <b>Physics:</b> Communication Systems · Transistors · Radioactivity decay law · Potentiometer · Carnot efficiency · Doppler effect · Cyclotron · Earth’s magnetism · Davisson–Germer · Quality factor · Resolving power.<br/>
    <b>Chemistry:</b> s-Block · Hydrogen · Metallurgy · States of Matter · Solid State · Surface Chemistry · Polymers · Environmental Chemistry · Chemistry in Everyday Life.<br/>
    <b>Maths:</b> Mathematical Reasoning · Induction · 3D Planes · Scalar/Vector Triple Products · Rolle &amp; LMVT · Heights &amp; Distances · Bernoulli/Binomial Distribution.
  </div>

  <div class="box" style="padding:7px 9px;margin-bottom:6px;">
    <div class="sec-title" style="margin-bottom:4px;"><span>Printable 29-Chapter High-ROI Wall Tracker (Tick With a Pen!)</span><span style="font-size:6.2pt;color:#64748B;">Target: Finish P1–P7, C1–C7, M1–M7 First</span></div>
    <table class="trk">
      <colgroup><col style="width:4%"/><col style="width:6%"/><col style="width:36%"/><col style="width:8%"/><col style="width:7%"/><col style="width:14%"/><col style="width:13%"/><col style="width:12%"/></colgroup>
      <thead><tr><th class="tc">✓</th><th>ID</th><th>Priority Chapter</th><th class="tc">2027%</th><th class="tc">Time</th><th class="tc">1-Pg Notes</th><th class="tc">PYQs</th><th class="tc">Score</th></tr></thead>
      <tbody>
        {build_tracker_rows(PHY_TOP10, 'P', '#1D4ED8')}
        {build_tracker_rows(CHM_TOP10, 'C', '#0F766E')}
        {build_tracker_rows(MTH_TOP9,  'M', '#B45309')}
      </tbody>
    </table>
  </div>

  <div style="display:grid;grid-template-columns:1fr 1fr;gap:7px;">
    <div class="box box-soft" style="margin:0;padding:7px 9px;font-size:6.4pt;">
      <b style="color:#0F172A;display:block;margin-bottom:2px;">S-U-R CHECK (Mandatory on Every Section B Numerical)</b>
      <b>S — Sign:</b> Plus/minus convention (lens/mirror, work done, ΔH, zero error).<br/>
      <b>U — Units:</b> Kelvin vs °C, metres vs cm, S cm⁻¹ vs S m⁻¹, mg vs g.<br/>
      <b>R — Rounding:</b> Watch <code>× 10⁻²</code> or <code>× 10⁻³</code> asked in the stem before typing!
    </div>
    <div class="box box-soft" style="margin:0;padding:7px 9px;font-size:6.4pt;">
      <b style="color:#0F172A;display:block;margin-bottom:2px;">SHA-256 INTEGRITY &amp; COMPANION PORTAL</b>
      GitHub: <b>github.com/ilham786/Forensic-JEE</b><br/>
      2027 v3.0 Lock: <code style="font-size:5.3pt;color:#15803D;">{LH27["SHA256"][:42]}…</code><br/>
      Open <b>Forensic JEE → 2027 Command Center</b> for interactive CBT Mock &amp; live ticking.
    </div>
  </div>

  <div class="foot-cta">
    <span><b>Forensic JEE</b> · Dissecting Exams Honestly · Conceived, Researched &amp; Developed by <b>Ilham Farooque</b></span>
    <span>Start Today · Dec 23, 2026</span>
  </div>
</div>

</body></html>'''

fname = 'Forensic_JEE_2027_Zero_to_Score_Starter_Guide.pdf'
tmp = FJ_ROOT / 'JEE_2027_Command_Center' / 'downloads' / f'_tmp_{fname}.html'
tmp.write_text(html_doc, encoding='utf-8')

dests = [
    FJ_ROOT / fname,
    FJ_ROOT / 'JEE_2027_Command_Center' / 'downloads' / fname,
    JEE_ROOT / fname,
    JEE_ROOT / 'JEE_2027_Command_Center' / 'downloads' / fname,
]

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1100, 'height': 1400})
    pg.goto(tmp.resolve().as_uri(), wait_until='networkidle', timeout=60000)
    pg.evaluate('''async () => {
        await document.fonts.ready;
        await Promise.all([...document.fonts].map(f => f.load().catch(() => null)));
        await document.fonts.ready;
    }''')
    pg.wait_for_timeout(350)
    pg.pdf(path=str(dests[0]), format='A4', print_background=True, prefer_css_page_size=True)
    b.close()

tmp.unlink(missing_ok=True)
data = dests[0].read_bytes()
for d in dests[1:]:
    d.write_bytes(data)

pg_cnt = len(re.findall(rb'/Type\s*/Page\b', data))
print(f'CREATED {fname}: {len(data):,} B | {pg_cnt} pages | mirrored to {len(dests)} paths')
