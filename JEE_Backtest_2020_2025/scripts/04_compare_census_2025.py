"""
Stage 2B: Full-2025 All-Shift Census Comparison (1,671 actual 2025 Qs across ALL shifts)
vs. our SHA-256-locked Blind 2025 Prediction (trained on 2020-2024 ONLY).

Maps our granular chapters cleanly into NTA's official 20 Physics / 20 Chemistry / 14 Maths units
so it's a strict apples-to-apples comparison against Edurack's 2025 All-Shift Census!
"""
import json, re
import numpy as np
from pathlib import Path

BASE = Path(r'c:\Users\Lenovo\Downloads\JEE\JEE_Backtest_2020_2025')
LOCKED = json.loads((BASE / 'prediction' / '2025_PREDICTION_LOCKED.json').read_text(encoding='utf-8'))
ACTUAL = json.loads((BASE / 'comparison' / 'edurack_2025_all_shifts.json').read_text(encoding='utf-8'))

def parse_pct(s):
    m = re.search(r'([\d.]+)', str(s))
    return float(m.group(1)) if m else 0.0

# Strict mapping from our granular chapters -> NTA official Edurack unit names
MAP_PHY = {
    'ray-optics': 'Optics', 'geometrical-optics': 'Optics', 'wave-optics': 'Optics', 'optics': 'Optics',
    'electrostatics': 'Electrostatics', 'capacitor': 'Electrostatics', 'capacitors': 'Electrostatics',
    'properties-of-matter': 'Properties of Solids and Liquids', 'elasticity': 'Properties of Solids and Liquids', 'fluid-mechanics': 'Properties of Solids and Liquids', 'surface-tension': 'Properties of Solids and Liquids', 'thermal-properties-of-matter': 'Properties of Solids and Liquids', 'heat-transfer': 'Properties of Solids and Liquids',
    'rotational-motion': 'Rotational Motion', 'center-of-mass-momentum-and-collision': 'Rotational Motion', 'center-of-mass': 'Rotational Motion',
    'magnetics': 'Magnetic Effects of Current and Magnetism', 'magnetic-effects-of-current': 'Magnetic Effects of Current and Magnetism', 'magnetic-properties-of-matter': 'Magnetic Effects of Current and Magnetism',
    'units-and-measurements': 'Physics and Measurement',
    'atoms-and-nuclei': 'Atoms and Nuclei', 'nuclear-physics': 'Atoms and Nuclei', 'atomic-physics': 'Atoms and Nuclei',
    'current-electricity': 'Current Electricity',
    'motion-in-one-dimension': 'Kinematics', 'motion-in-two-dimensions': 'Kinematics', 'motion-in-a-straight-line': 'Kinematics', 'motion-in-a-plane': 'Kinematics', 'kinematics': 'Kinematics', 'mathematics-in-physics': 'Physics and Measurement', 'vector-algebra': 'Physics and Measurement', 'circular-motion': 'Laws of Motion',
    'heat-and-thermodynamics': 'Thermodynamics', 'thermodynamics': 'Thermodynamics',
    'simple-harmonic-motion': 'Oscillations and Waves', 'waves-and-sound': 'Oscillations and Waves', 'waves': 'Oscillations and Waves', 'oscillations': 'Oscillations and Waves',
    'dual-nature-of-radiation': 'Dual Nature of Matter and Radiation', 'dual-nature-of-matter-and-radiation': 'Dual Nature of Matter and Radiation',
    'work-power-and-energy': 'Work, Energy and Power',
    'electromagnetic-induction': 'Electromagnetic Induction and Alternating Currents', 'alternating-current': 'Electromagnetic Induction and Alternating Currents',
    'electronic-devices': 'Electronic Devices', 'semiconductors': 'Electronic Devices',
    'gravitation': 'Gravitation',
    'kinetic-theory-of-gases': 'Kinetic Theory of Gases',
    'laws-of-motion': 'Laws of Motion',
    'electromagnetic-waves': 'Electromagnetic Waves',
    'experimental-physics': 'Experimental Skills', 'experimental-skills': 'Experimental Skills',
}

MAP_CHM = {
    'basics-of-organic-chemistry': 'Some Basic Principles of Organic Chemistry',
    'aldehydes-ketones-and-carboxylic-acids': 'Organic Compounds Containing Oxygen',
    'alcohols-phenols-and-ethers': 'Organic Compounds Containing Oxygen',
    'carboxylic-acid-derivatives': 'Organic Compounds Containing Oxygen',
    'electrochemistry': 'Redox Reactions and Electrochemistry',
    'redox-reactions': 'Redox Reactions and Electrochemistry',
    'chemical-bonding-and-molecular-structure': 'Chemical Bonding and Molecular Structure',
    'hydrocarbons': 'Hydrocarbons',
    'coordination-compounds': 'Coordination Compounds',
    'structure-of-atom': 'Atomic Structure',
    'p-block-elements': 'p-Block Elements',
    'p-block-elements-(group-13-&-14)': 'p-Block Elements',
    'p-block-elements-(group-15,-16,-17-&-18)': 'p-Block Elements',
    'd-and-f-block-elements': 'd- and f-Block Elements',
    'solutions': 'Solutions',
    'some-basic-concepts-of-chemistry': 'Some Basic Concepts in Chemistry',
    'chemical-equilibrium': 'Equilibrium', 'ionic-equilibrium': 'Equilibrium',
    'thermodynamics': 'Chemical Thermodynamics', 'thermodynamics-(c)': 'Chemical Thermodynamics',
    'periodic-table-and-periodicity': 'Classification of Elements and Periodicity',
    'practical-organic-chemistry': 'Purification and Characterisation of Organic Compounds',
    'purification-and-characterisation-of-organic-compounds': 'Purification and Characterisation of Organic Compounds',
    'chemical-kinetics-and-nuclear-chemistry': 'Chemical Kinetics', 'chemical-kinetics': 'Chemical Kinetics',
    'haloalkanes-and-haloarenes': 'Organic Compounds Containing Halogens',
    'biomolecules': 'Biomolecules',
    'practical-chemistry': 'Principles Related to Practical Chemistry', 'salt-analysis': 'Principles Related to Practical Chemistry', 'principles-related-to-practical-chemistry': 'Principles Related to Practical Chemistry',
    'amines': 'Organic Compounds Containing Nitrogen', 'compounds-containing-nitrogen': 'Organic Compounds Containing Nitrogen',
}

MAP_MTH = {
    'straight-lines': 'Co-ordinate Geometry', 'straight-lines-and-pair-of-straight-lines': 'Co-ordinate Geometry', 'circle': 'Co-ordinate Geometry', 'parabola': 'Co-ordinate Geometry', 'ellipse': 'Co-ordinate Geometry', 'hyperbola': 'Co-ordinate Geometry', 'pair-of-lines': 'Co-ordinate Geometry', 'pair-of-straight-lines': 'Co-ordinate Geometry', 'conic-sections': 'Co-ordinate Geometry',
    'limits-continuity-and-differentiability': 'Limit, Continuity and Differentiability', 'application-of-derivatives': 'Limit, Continuity and Differentiability', 'differentiation': 'Limit, Continuity and Differentiability', 'limits': 'Limit, Continuity and Differentiability', 'continuity-and-differentiability': 'Limit, Continuity and Differentiability',
    'definite-integration': 'Integral Calculus', 'indefinite-integration': 'Integral Calculus', 'indefinite-integrals': 'Integral Calculus', 'area-under-the-curves': 'Integral Calculus', 'area-under-curves': 'Integral Calculus',
    'complex-numbers': 'Complex Numbers and Quadratic Equations', 'quadratic-equation': 'Complex Numbers and Quadratic Equations', 'quadratic-equations': 'Complex Numbers and Quadratic Equations', 'quadratic-equation-and-inequalities': 'Complex Numbers and Quadratic Equations',
    'sets-and-relations': 'Sets, Relations and Functions', 'functions': 'Sets, Relations and Functions',
    'matrices-and-determinants': 'Matrices and Determinants', 'matrices': 'Matrices and Determinants', 'determinants': 'Matrices and Determinants',
    'sequences-and-series': 'Sequence and Series',
    'statistics': 'Statistics and Probability', 'probability': 'Statistics and Probability',
    'vector-algebra': 'Vector Algebra',
    'differential-equations': 'Differential Equations',
    '3d-geometry': 'Three Dimensional Geometry', 'three-dimensional-geometry': 'Three Dimensional Geometry',
    'trigonometric-ratios-&-identities': 'Trigonometry', 'trigonometric-ratio-and-identites': 'Trigonometry', 'trigonometric-equations': 'Trigonometry', 'trigonometric-functions-and-equations': 'Trigonometry', 'inverse-trigonometric-functions': 'Trigonometry', 'properties-of-triangles': 'Trigonometry', 'properties-of-triangle': 'Trigonometry', 'trigonometry': 'Trigonometry',
    'permutations-and-combinations': 'Permutations and Combinations',
    'binomial-theorem': 'Binomial Theorem and Its Simple Applications',
}

MAPS = {'physics': MAP_PHY, 'chemistry': MAP_CHM, 'maths': MAP_MTH}

# Also check Physics heat-and-thermodynamics split note (Edurack splits Thermo vs KTG)
results = {}
for subj in ['physics', 'chemistry', 'maths']:
    act_rows = ACTUAL[subj]
    pred_chaps = LOCKED[subj]['chapter_weight_forecast']
    stat_chaps = LOCKED['statistical_baseline']['subjects'][subj]
    cmap = MAPS[subj]

    # Map analyst predictions -> Edurack units (sum Qs)
    pred_by_u = {}
    stat_by_u = {}
    unmapped = set()
    for c in pred_chaps:
        u = cmap.get(c['chapter'])
        if not u:
            unmapped.add(c['chapter'])
            continue
        pred_by_u[u] = pred_by_u.get(u, 0.0) + c['expected_q_per_shift']
    for c in stat_chaps:
        if c['is_deleted']: continue
        u = cmap.get(c['chapter'])
        if not u: continue
        stat_by_u[u] = stat_by_u.get(u, 0.0) + c['predicted_q_per_shift']

    if unmapped:
        print(f'[{subj}] Unmapped chapters:', unmapped)

    # Special clean split for Physics 'heat-and-thermodynamics' -> 65% Thermo / 35% KTG matching Edurack's historical split
    if subj == 'physics' and 'Kinetic Theory of Gases' not in pred_by_u:
        ht = pred_by_u.get('Thermodynamics', 0.0)
        pred_by_u['Thermodynamics'] = round(ht * 0.62, 3)
        pred_by_u['Kinetic Theory of Gases'] = round(ht * 0.38, 3)
        ht_s = stat_by_u.get('Thermodynamics', 0.0)
        stat_by_u['Thermodynamics'] = round(ht_s * 0.62, 3)
        stat_by_u['Kinetic Theory of Gases'] = round(ht_s * 0.38, 3)

    # Normalize predicted shares to 100% across the official units
    tot_p = sum(pred_by_u.values())
    tot_s = sum(stat_by_u.values())

    rows_cmp = []
    act_vals, pred_vals, stat_vals, y24_vals = [], [], [], []
    for r in act_rows:
        u = r['chapter']
        a25 = parse_pct(r['share_2025'])
        a24 = parse_pct(r['share_2024'])
        p25 = round(100.0 * pred_by_u.get(u, 0.0) / tot_p, 2) if tot_p else 0.0
        s25 = round(100.0 * stat_by_u.get(u, 0.0) / tot_s, 2) if tot_s else 0.0
        act_vals.append(a25); pred_vals.append(p25); stat_vals.append(s25); y24_vals.append(a24)
        rows_cmp.append({
            'unit': u,
            'actual_2025_q': int(r['questions']),
            'actual_2025_pct': a25,
            'actual_2024_pct': a24,
            'predicted_analyst_pct': p25,
            'predicted_stat_pct': s25,
            'err_analyst_pts': round(p25 - a25, 2),
            'err_naive_2024_pts': round(a24 - a25, 2),
            'yoy_swing_24_to_25': round(a25 - a24, 2),
        })

    a = np.array(act_vals); p = np.array(pred_vals); st = np.array(stat_vals); n24 = np.array(y24_vals)
    def metrics(pred_arr):
        mae = float(np.mean(np.abs(pred_arr - a)))
        rmse = float(np.sqrt(np.mean((pred_arr - a)**2)))
        corr = float(np.corrcoef(pred_arr, a)[0, 1])
        # Spearman rank corr
        def rank(arr):
            order = np.argsort(-arr)
            r = np.empty_like(order, dtype=float)
            r[order] = np.arange(len(arr))
            return r
        rho = float(np.corrcoef(rank(pred_arr), rank(a))[0, 1])
        # Top-K overlap
        k = 8 if len(a) >= 16 else 6
        top_act = set(np.argsort(-a)[:k])
        top_prd = set(np.argsort(-pred_arr)[:k])
        return {'mae_pts': round(mae, 2), 'rmse_pts': round(rmse, 2), 'pearson_r': round(corr, 3), 'spearman_rho': round(rho, 3), f'top_{k}_overlap': f'{len(top_act & top_prd)}/{k}'}

    m_analyst = metrics(p)
    m_stat = metrics(st)
    m_naive = metrics(n24)
    results[subj] = {
        'metrics_analyst_blind': m_analyst,
        'metrics_statistical_model': m_stat,
        'metrics_naive_repeat_2024': m_naive,
        'units': rows_cmp,
    }
    print(f'\n=== {subj.upper()} ALL-SHIFT 2025 CENSUS COMPARISON ({len(rows_cmp)} units) ===')
    print(f'  Analyst Blind Model : {m_analyst}')
    print(f'  Statistical Model   : {m_stat}')
    print(f'  Naive "Repeat 2024" : {m_naive}')
    print('  BIGGEST SURPRISES (|pred - actual|):')
    for rc in sorted(rows_cmp, key=lambda x: -abs(x['err_analyst_pts']))[:5]:
        print(f"    {rc['unit']:42} Pred={rc['predicted_analyst_pct']:5.2f}% vs Act25={rc['actual_2025_pct']:5.2f}% (err={rc['err_analyst_pts']:+5.2f} pts | 24->25 swing={rc['yoy_swing_24_to_25']:+5.2f})")

(BASE / 'comparison' / 'census_2025_comparison.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
print('\nSaved census_2025_comparison.json')
