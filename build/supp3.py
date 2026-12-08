"""Supplementary Material for the Frontiers in Education submission (two files).
Supplementary Material 1: Tables S1-S17 and Figures S1-S2 for the analyses of the article (from output/trust_caution.json
and output/trust_caution_extra.json).
Supplementary Material 2: full report of the pre-registered person-centred analysis (Tables S18-S40, Figures S3-S5); its
text and tables are those of analysis version 2 (results/lpa_text_v2.json, results/lpa_tables_v2.json), renumbered."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docxlib import *
from v3 import *
import refs3, json, re
from docx.shared import Cm, Pt
OUTD = str(ROOT) + '/submission'; FIGD = str(ROOT) + '/figures'
TXT = json.load(open(f'{RES}/lpa_text_v2.json')); MS = TXT['manuscript']; SP = TXT['supplement']
OSF = 'https://osf.io/yugr3/'
ALLTEXT = []; D = None

def Hd(t, lvl=1): heading(D, t, lvl)
def P(t, indent=False, after=6):
    ALLTEXT.append(t); return para(D, t, indent=indent, space_after=after)
def Tb(title, header, rows, note=None, widths=None, size=8, **kw):
    ALLTEXT.extend([title, note or ''] + [' '.join(map(str, r)) for r in rows])
    return table(D, title, header, rows, note=note, widths=widths, size=size, **kw)
def fig(path, caption, width=15.5):
    D.add_picture(path, width=Cm(width)); P(caption, after=10)
def cb(m, k): return f"{n2(m[k]['b'])} [{n2(m[k]['lo'])}, {n2(m[k]['hi'])}]" if k in m else '—'
def co(m, k): return f"{m[k]['OR']:.2f} [{m[k]['lo']:.2f}, {m[k]['hi']:.2f}]"
def pb(m): return f"{n1(m['b'])} [{n1(m['lo'])}, {n1(m['hi'])}]"
def d100(d): return f"{n1(100 * d['diff'])} [{n1(100 * d['lo'])}, {n1(100 * d['hi'])}]"
def dsd(d): return f"{n2(d['diff'])} [{n2(d['lo'])}, {n2(d['hi'])}]"
def dpp(d): return f"{n1(d['diff'])} [{n1(d['lo'])}, {n1(d['hi'])}]"
WV = ['w1', 'w2', 'pooled']

# ===================================================================================================================
#                                              SUPPLEMENTARY MATERIAL 1
# ===================================================================================================================
D = new_doc(double=False)
para(D, '**Supplementary Material 1**', indent=False, size=14, space_after=8)
P("**Contents.** Supplementary Tables S1 to S17 and Supplementary Figures S1 and S2 for the analyses reported in the article. Supplementary Material 2 contains the full report of the "
  "pre-registered person-centred analysis (Tables S18 to S40, Figures S3 to S5). In all tables, the high-reliability group consists of students who agreed or strongly agreed both that "
  "ChatGPT can provide reliable information and that they were satisfied with the accuracy of its information; the low-reliability group disagreed or strongly disagreed with at least one "
  "of the two statements; all others are intermediate. Sharing the concern means agreeing or strongly agreeing, and rejecting it disagreeing or strongly disagreeing, that ChatGPT might "
  "mislead with inaccurate information. Wave 1 is the survey of 2023–2024 and Wave 2 the survey of 2024–2025.")

# ------------------------------------------------------------------ S1 measures
rel = R['reliability']; cd = R['composite_desc']
def al(k): return f"{p0(rel[k]['alpha_w1'])} / {p0(rel[k]['alpha_w2'])}"
def om(k): return f"{p0(rel[k]['omega_w1'])} / {p0(rel[k]['omega_w2'])}" if rel[k]['omega_w1'] else '—'
def ms(k): return f"{cd[k]['1']['mean']:.2f} ({cd[k]['1']['sd']:.2f}) / {cd[k]['2']['mean']:.2f} ({cd[k]['2']['sd']:.2f})"
rows = [
 ['Concern about misleading information', 'Q22e. Block stem: “How much do you agree with ethical and other concerns related to ChatGPT in the following situations? ChatGPT might …” Item: “mislead with inaccurate information.” (1 strongly disagree … 5 strongly agree)', '—', '—', ms('Q22e')],
 ['Other concerns', 'The other nine items of the same block. “ChatGPT might …” Q22a encourage unethical behaviour; Q22b encourage students to cheat; Q22c encourage students to plagiarize; Q22d threaten the ethics of the study; Q22f invade privacy; Q22g reduce human interaction; Q22h replace formal education; Q22i increase social isolation; Q22j hinder learning by doing the work for students', al('con_o'), om('con_o'), ms('con_o')],
 ['Perceived reliability of information', 'Q19e “ChatGPT can … provide reliable information.” Q24f “I am satisfied with the quality of information provided by ChatGPT.” Q24g “I am satisfied with the accuracy of the information provided by ChatGPT.” High-reliability group: Q19e ≥ 4 and Q24g ≥ 4; low-reliability group: Q19e ≤ 2 or Q24g ≤ 2', al('pr'), om('pr'), ms('pr')],
 ['Other perceived capabilities', '“ChatGPT can …” Q19a understand indications given in human language; Q19b respond in human language; Q19c hold a pleasant conversation; Q19d provide information efficiently; Q19f summarize extensive information; Q19g simplify complex information; Q19h facilitate traditional learning (in a classroom); Q19i facilitate online learning (using digital technologies); Q19j facilitate blended (hybrid) learning', al('cap_o'), om('cap_o'), ms('cap_o')],
 ['General satisfaction', 'Q24a “I find ChatGPT more useful than Google or other web search engines.” Q24d “The information I get from ChatGPT is clearer than the one provided by my professors.” Q24e “I am satisfied with the level of assistance provided by ChatGPT.”', al('sat_g'), om('sat_g'), ms('sat_g')],
 ['Use intensity (registered composite)', 'Q15 “To what extent do you use ChatGPT in general?” (rarely … extensively). Q18a–l “How often do you use ChatGPT for the following tasks?” (never … always): academic writing, professional writing, creative writing, proofreading, brainstorming, translating, summarizing, calculating help, study assistance, personal assistance, research assistance, coding assistance', al('use'), om('use'), ms('use')],
 ['Agreement index', 'Mean agreement with twelve statements of the general study section that do not mention ChatGPT (Q35b–d, f–n; e.g., attending classes regularly, sufficiency of financial aid, taxes on young workers, skills and networks for employment); at least 8 of 12 answered', '.78 (pooled)', '—', ms('ars')],
 ['Extreme and midpoint responding', f'Proportion of answers at the end-points (1 or 5) and at the midpoint (3) among {STY["n_items"]} agreement items that do not mention ChatGPT: Q35a–n (“How much do you agree with the following statements related to the study and other information?”) and Q40a–o (15 personality self-descriptions, e.g., “is outgoing, sociable”); at least 20 of 29 answered ({n1(STY["valid"])}% of the analytic sample)', '—', '—',
  f"extreme: {STY['ers_mean']['1']:.2f} / {STY['ers_mean']['2']:.2f}; midpoint: {STY['mrs_mean']['1']:.2f} / {STY['mrs_mean']['2']:.2f}"],
 ['Reported institutional policy', 'Q20 “Does your institution (university/faculty) have policies or a code of ethics regarding the use of ChatGPT for students?” (yes; no; I don’t know)', '—', '—', '—'],
 ['Version of ChatGPT', 'Q14 “Which version of ChatGPT do you use?” (free version; with a subscription; both). Coded as paid version (subscription or both) versus free version only', '—', '—', '—'],
 ['Language version; institution', 'Language version of the questionnaire as recorded in the datasets (variable “source”: English, Spanish, Arabic, Italian, Turkish, Japanese, Hebrew). Institution: name typed by the respondent (Q5), converted to lower case with punctuation and repeated spaces removed', '—', '—', '—'],
]
Tb('**Table S1.** Measures used in the analyses of the article: item wording, internal consistency and descriptive statistics (Wave 1 / Wave 2).', ['Measure', 'Items', 'α', 'ω', 'M (SD)'], rows,
   note='α = Cronbach’s alpha; ω = McDonald’s omega from a one-factor model of the standardised items. M (SD) on the original 1–5 metric (composites are item means); for extreme and midpoint responding, mean '
        'proportions. Items Q24b and Q24c (ease of interaction compared with professors and colleagues) belong to no composite and appear only in Table S4. The registered composites and the held-out '
        'outcomes of the person-centred analysis are described in Table S19 (Supplementary Material 2).',
   widths=[3.0, 8.6, 1.5, 1.5, 2.6], size=8, align_num=False)

# ------------------------------------------------------------------ S2 full cross-tabulations
rows = []; RL = ['Strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree']
for q, ttl in [('Q19e', '“ChatGPT can … provide reliable information.”'), ('Q24g', '“I am satisfied with the accuracy of the information provided by ChatGPT.”'), ('Q24f', '“I am satisfied with the quality of information provided by ChatGPT.”')]:
    for w in W:
        t = X['tab5'][w][q]; pq = POLY[w][q]
        rows.append([f'§{ttl} Wave {w}; polychoric correlation with the concern item = {p0(pq["rho"])}'])
        for i in range(5): rows.append(['   ' + RL[i], comma(t['n'][i])] + [n1(v) for v in t['rowpct'][i]] + [n1(sum(t['rowpct'][i][3:])), n1(sum(t['rowpct'][i][:2]))])
Tb('**Table S2.** Complete cross-tabulation of the three statements on the reliability, accuracy and quality of ChatGPT’s information with the concern that ChatGPT might mislead with inaccurate '
   'information, by survey (row percentages).',
   ['Response to the statement on information', 'n', 'Concern: strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree', 'Share (agree or strongly agree)', 'Reject (disagree or strongly disagree)'], rows,
   note='Analytic sample, respondents who answered both items. Polychoric correlations were estimated by maximum likelihood from the cross-tabulation with thresholds fixed at the values implied by the '
        'marginal distributions. Percentage sharing the concern among students who agreed or strongly agreed with the statement, observed and (in parentheses) implied by the bivariate normal model: '
        + '; '.join(f"{lab_} {n1(POLY['1'][q]['obs_agree_given_agree'])} ({n1(POLY['1'][q]['exp_agree_given_agree'])}) in Wave 1 and {n1(POLY['2'][q]['obs_agree_given_agree'])} ({n1(POLY['2'][q]['exp_agree_given_agree'])}) in Wave 2"
                    for q, lab_ in [('Q19e', 'reliable information'), ('Q24g', 'accuracy'), ('Q24f', 'quality')])
        + '. Percentage rejecting it, observed (implied): '
        + '; '.join(f"{lab_} {n1(POLY['1'][q]['obs_reject_given_agree'])} ({n1(POLY['1'][q]['exp_reject_given_agree'])}) and {n1(POLY['2'][q]['obs_reject_given_agree'])} ({n1(POLY['2'][q]['exp_reject_given_agree'])})"
                    for q, lab_ in [('Q19e', 'reliable information'), ('Q24g', 'accuracy'), ('Q24f', 'quality')])
        + f". Polychoric correlation between “reliable information” and “accuracy”: {p0(POLY['1']['Q19e_Q24g'])} and {p0(POLY['2']['Q19e_Q24g'])}; between “quality” and “accuracy”: "
          f"{p0(POLY['1']['Q24f_Q24g'])} and {p0(POLY['2']['Q24f_Q24g'])}.",
   widths=[4.4, 1.3, 1.7, 1.3, 1.3, 1.3, 1.5, 1.9, 2.1], size=8)

# ------------------------------------------------------------------ S3 ten concerns (landscape)
landscape(D)
rows = []; order = sorted(Q22, key=lambda q: (C2['1'][q]['endorse']['diff'] + C2['2'][q]['endorse']['diff']) / 2)
for w in W:
    rows.append([f'§Wave {w}'])
    for q in order:
        x = CON[w][q]; y = C2[w][q]
        rows.append(['   ChatGPT might … ' + x['label'], n1(x['all']), n1(x['trusting']), n1(x['others']), d100(y['endorse']), n1(y['reject_trusting']), n1(y['reject_others']), d100(y['reject']), dsd(y['mean_sd']),
                     d100(y['endorse_vs_intermediate']), d100(y['reject_vs_intermediate']), dsd(y['mean_sd_vs_intermediate'])])
    s_ = C2[w]['_summary']
    rows.append(['   Mean of the nine other concerns', '', '', '', d100(s_['endorse_other9']), '', '', d100(s_['reject_other9']), dsd(s_['mean_sd_other9']), '', '', ''])
    rows.append(['   Misleading information relative to the student’s own mean of the other nine (z)', '', '', '', '', '', '', '', dsd(s_['relative_z']), '', '', ''])
Tb('**Table S3.** The ten concerns about ChatGPT in the high-reliability group and among other students, by survey: percentage sharing each concern, percentage rejecting it and standardised mean.',
   ['Concern', 'All users: share %', 'Share %: high-reliability group', 'Others', 'Difference [95% CI]', 'Reject %: high-reliability group', 'Others', 'Difference [95% CI]', 'Mean difference, SD [95% CI]',
    'Versus intermediate group only: share', 'Reject', 'Mean, SD'], rows,
   note='Differences are high-reliability group minus comparison group (all other students, or the intermediate group only), in percentage points or in standard deviations of the item within wave, '
        'with confidence intervals based on standard errors clustered by country. Concerns are ordered by the difference in the percentage sharing them, averaged over waves. The row for the mean of '
        'the nine other concerns gives the difference in the respondent-level average over the nine items. In the last row, each student’s mean z-score on the other nine concerns is subtracted from the '
        'z-score on the concern about misleading information.', widths=[5.4, 1.3, 1.6, 1.2, 2.5, 1.6, 1.2, 2.5, 2.6, 2.5, 2.5, 2.6], size=7)
portrait(D)

# ------------------------------------------------------------------ S4 item correlations + Figure S1
rows = []
for blk, ttl in [('Use', 'Use: “To what extent do you use ChatGPT in general?” and “How often do you use ChatGPT for the following tasks?”'), ('Capability', 'Capabilities: “ChatGPT can …”'), ('Satisfaction', 'Satisfaction')]:
    rows.append(['§' + ttl])
    for _, x in ITEMS[ITEMS.block == blk].iterrows():
        rows.append(['   ' + x['item'] + '  ' + ITEMTXT[x['item']] + (' *' if x['item'] in PRI else ''), p0(x['rho_w1']), p0(x['rho_w2'])])
Tb('**Table S4.** Spearman correlations of each item on use, capabilities and satisfaction with the item “ChatGPT might mislead with inaccurate information”, by survey.',
   ['Item (abridged)', 'Wave 1', 'Wave 2'], rows, note=f'n = {comma(R["n"]["w1"])} (Wave 1) and {comma(R["n"]["w2"])} (Wave 2), less item non-response. * Items of the scale of perceived reliability of information.', widths=[10.0, 2.2, 2.2], size=8)
fig(f'{FIGD}/FigureS1_item_correlations.png', '**Figure S1.** Spearman correlations of the 30 items on use, capabilities and satisfaction with the item “ChatGPT might mislead with inaccurate information”, by '
    'survey. Items of the scale of perceived reliability of information are in bold.', width=12.5)

# ------------------------------------------------------------------ S5 correlations
cv = R['corr_vars']; nm = {'zpr': 'Perceived reliability', 'zuse': 'Use intensity', 'zcap_o': 'Other capabilities', 'zsat_g': 'General satisfaction', 'zcon_o': 'Other concerns', 'ars_z': 'Agreement index', 'zq': 'Concern about misleading information'}
c1_, c2_ = R['corr']['1'], R['corr']['2']; rows = []
for i, a in enumerate(cv):
    rows.append([f'{i + 1}. {nm[a]}'] + [('—' if i == j else p0(c1_[i][j]) if j < i else p0(c2_[i][j])) for j in range(len(cv))])
Tb('**Table S5.** Pearson correlations between the measures (Wave 1 below the diagonal, Wave 2 above).', [''] + [str(i + 1) for i in range(len(cv))], rows,
   note='Measures standardised within wave. Variance inflation factors of the five predictors of Model 1: ' + ', '.join(f"{nm[k].lower()} {R['vif']['1'][k]:.2f}/{R['vif']['2'][k]:.2f}" for k in ['zpr', 'zuse', 'zcap_o', 'zsat_g', 'ars_z']) + ' (Wave 1/Wave 2).',
   widths=[4.9] + [1.5] * 7, size=8)

# ------------------------------------------------------------------ S6 mixed models
cols = [B['w1']['a'], B['w2']['a'], B['pooled']['a'], B['pooled']['b'], B['pooled']['c']]; rows = []
for k in ['zpr', 'zuse', 'zcap_o', 'zsat_g', 'zcon_o', 'ars_z']: rows.append([LABELS[k]] + [cb(m, k) for m in cols])
rows.append(['§Student characteristics and reported policy'])
for k in COVS + ['w2']: rows.append(['   ' + LABELS[k]] + [cb(m, k) for m in cols])
rows.append(['§Model summary'])
rows.append(['   n (countries)'] + [f"{comma(m['_']['n'])} ({m['_']['n_groups']})" for m in cols])
rows.append(['   Residual intraclass correlation'] + [p0(m['_']['icc'], 3) for m in cols])
rows.append(['   Variance explained by the predictors'] + [p0(m['_']['r2_marginal'], 3) for m in cols])
Tb('**Table S6.** Linear mixed models of the concern about misleading information among all users: Model 1 by survey and Models 1 to 3 in the pooled data (B [95% CI]).',
   ['Predictor', 'Wave 1: Model 1', 'Wave 2: Model 1', 'Pooled: Model 1', 'Pooled: Model 2', 'Pooled: Model 3'], rows,
   note='See Table 5 of the article for Models 2 and 3 by survey. Random intercept for country; restricted maximum likelihood; confidence intervals from cluster-robust standard errors by country. '
        f"Intraclass correlation of the concern item without predictors: {p0(B['w1']['null']['_']['icc'], 3)} (Wave 1), {p0(B['w2']['null']['_']['icc'], 3)} (Wave 2), {p0(B['pooled']['null']['_']['icc'], 3)} (pooled).",
   widths=[4.0, 2.4, 2.4, 2.4, 2.4, 2.4], size=7)

# ------------------------------------------------------------------ S7 sensitivity analyses
rows = [['§(a) Cumulative logit models (Model 2 predictors; odds ratio [95% CI], country-clustered standard errors)']]
for k in ['zpr', 'zuse', 'zcap_o', 'zsat_g', 'ars_z']: rows.append(['   ' + LABELS[k]] + [co(B[t]['ordinal'], k) for t in WV])
rows.append(['§(b) Within-country and between-country components (Model 2; B [95% CI])'])
for k in ['zpr', 'zuse', 'zcap_o', 'zsat_g']:
    rows.append(['   ' + LABELS[k] + ': within countries'] + [cb(B[t]['within_between'], k + '_w') for t in WV])
    rows.append(['   ' + LABELS[k] + ': between countries'] + [cb(B[t]['within_between'], k + '_b') for t in WV])
rows.append(['§(c) Perceived reliability measured with two items (“reliable information”, “accuracy”; Model 2; B [95% CI])'])
for k in ['zpr', 'zuse', 'zcap_o', 'zsat_g']: rows.append(['   ' + LABELS[k]] + [cb(B[t]['pr2'], k) for t in WV])
rows.append(['§(d) Perceived reliability as the only substantive predictor (with the agreement index; B [95% CI])'])
rows.append(['   Perceived reliability of information'] + [cb(B[t]['single'], 'zpr') for t in WV])
rows.append(['§(e) Registered composites as predictors (with the agreement index; B [95% CI])'])
for k, l_ in [('z_use_intensity', 'Use intensity'), ('z_cap_perceived', 'Perceived capability (ten items, including “reliable information”)'), ('z_trust_positive', 'Trust and satisfaction (five items, including “quality” and “accuracy”)')]:
    rows.append(['   ' + l_] + [cb(B[t]['reg_composites'], k) for t in WV])
rows.append(['§(f) Interactions with wave (pooled Model 2; B [95% CI], p)'])
wi = B['wave_interaction']
for k in ['zpr', 'zuse', 'zcap_o', 'zsat_g']: rows.append(['   ' + LABELS[k] + ' × Wave 2', '', '', f"{cb(wi, k + '_x_w2')}, p {pv(wi[k + '_x_w2']['p'])}"])
rows.append(['§(g) Coefficient of perceived reliability across countries (Model 1 predictors)'])
s1, s2 = B['slopes']['w1'], B['slopes']['w2']
rows.append(['   Random-slope model: mean coefficient (SD across countries)', f"{n2(s1['mean'])} ({n2(s1['sd'])})", f"{n2(s2['mean'])} ({n2(s2['sd'])})", ''])
rows.append(['   Random-slope model: range of country-specific estimates', f"{n2(s1['eb_min'])} to {n2(s1['eb_max'])}", f"{n2(s2['eb_min'])} to {n2(s2['eb_max'])}", ''])
rows.append(['   Separate regressions, countries with n ≥ 100: negative / all', f"{round(s1['ols_share_negative'] * s1['ols_n'])} / {s1['ols_n']}", f"{round(s2['ols_share_negative'] * s2['ols_n'])} / {s2['ols_n']}", ''])
rows.append(['   Separate regressions: median (range) of the coefficient', f"{n2(s1['ols_median'])} ({n2(s1['ols_min'])} to {n2(s1['ols_max'])})", f"{n2(s2['ols_median'])} ({n2(s2['ols_min'])} to {n2(s2['ols_max'])})", ''])
rows.append(['§(h) Without the three country-by-wave clusters flagged in data screening (Model 2; B [95% CI])'])
qx = QUAL['excluded']
for k in ['zpr', 'zuse', 'master', 'policy_yes', 'policy_dk']: rows.append(['   ' + LABELS[k]] + [cb(qx['lmm'][t], k) for t in WV])
rows.append(['   n (countries)'] + [f"{comma(qx['lmm'][t]['_']['n'])} ({qx['lmm'][t]['_']['n_groups']})" for t in WV])
Tb('**Table S7.** Sensitivity analyses for the models of the concern about misleading information among all users.', ['Analysis and predictor', 'Wave 1', 'Wave 2', 'Pooled'], rows,
   note='Unless stated, models are linear mixed models with a random intercept for country, the predictors of Model 2 (Table 5 of the article) and cluster-robust confidence intervals. In (b), each '
        'predictor is split into the country mean (between) and the deviation from it (within). In (g), the random-slope model was estimated with statsmodels; country-specific estimates are empirical '
        'Bayes predictions. The proportional-odds assumption of the models in (a) was not tested. Analyses of use are in Table S8 and estimates by language version in Table S13.',
   widths=[7.6, 3.0, 3.0, 3.6], size=7.5)

# ------------------------------------------------------------------ S8 use
U = USE; rows = [['§(a) Coefficient of use intensity among all users (B [95% CI])']]
rows.append(['   Total association: use intensity and the agreement index only'] + [cb(U[t], 'total') for t in WV])
rows.append(['   With student characteristics and reported policy, without the other evaluations'] + [cb(U[t], 'total_cov') for t in WV])
rows.append(['   Conditional association: Model 2 (with perceived reliability and the other evaluations)'] + [cb(U[t], 'conditional') for t in WV])
rows.append(['§(b) Coefficient of use intensity within reliability groups, Model 2 (B [95% CI]; n)'])
for g_, l_ in GLAB: rows.append(['   ' + l_] + [f"{cb(U[t]['by_group'], g_)}; {comma(U[t]['by_group'][g_]['n'])}" for t in WV])
ix = U['interaction']
rows.append(['   Test of the interaction of use intensity with reliability group (pooled)', '', '', f"χ²({ix['df']}) = {ix['wald']:.2f}, p {pv(ix['p'])}"])
rows.append(['§(c) Within reliability groups, without perceived reliability and the other evaluations (B [95% CI])'])
for g_, l_ in GLAB: rows.append(['   ' + l_] + [cb(U[t]['by_group_no_pr'], g_) for t in WV])
rows.append(['§(d) The 13 use items entered together, with the other predictors of Model 2 (B [95% CI])'])
for q in U['items']['w1']['coef']:
    rows.append(['   ' + q + '  ' + ITEMTXT[q]] + [cb(U['items'][t]['coef'], q) for t in ['w1', 'w2']] + [''])
rows.append(['   Joint test of the 13 items'] + [f"χ²(13) = {U['items'][t]['wald']:.1f}, p {pv(U['items'][t]['p'])}" for t in ['w1', 'w2']] + [''])
rows.append(['   n'] + [comma(U['items'][t]['n']) for t in ['w1', 'w2']] + [''])
rows.append(['§(e) By answer to “To what extent do you use ChatGPT in general?”: share % / reject % / mean perceived reliability (n)'])
for v, l_ in zip('12345', ['1 Rarely', '2', '3', '4', '5 Extensively']):
    rows.append(['   ' + l_] + [f"{n1(U['q15'][w][v]['agree'])} / {n1(U['q15'][w][v]['reject'])} / {U['q15'][w][v]['pr']:.2f} ({comma(U['q15'][w][v]['n'])})" for w in W] + [''])
rows.append(['§(f) By quarter of use intensity within wave: share % / reject %'])
for i, l_ in enumerate(['Lowest quarter', 'Second quarter', 'Third quarter', 'Highest quarter']):
    rows.append(['   ' + l_] + [f"{n1(U['quartile_all'][w][f'q{i + 1}']['agree'])} / {n1(U['quartile_all'][w][f'q{i + 1}']['reject'])}" for w in W] + [''])
Tb('**Table S8.** Use of ChatGPT and the concern about misleading information.', ['Analysis', 'Wave 1', 'Wave 2', 'Pooled'], rows,
   note='Linear mixed models of the standardised concern item with a random intercept for country and cluster-robust confidence intervals; predictors standardised within wave. The item-level model in (d) '
        'contains the 13 use items, perceived reliability, other perceived capabilities, general satisfaction, the agreement index, student characteristics, reported policy and version of ChatGPT. Only the labels of '
        'the end-points of the general use item are given in the questionnaire. Mean perceived reliability on the 1–5 scale.', widths=[7.8, 3.2, 3.2, 3.2], size=7.5)

# ------------------------------------------------------------------ S9 logit models (landscape)
landscape(D)
ca = {t: C[t]['agree'] for t in WV}; cr = {t: C[t]['reject'] for t in WV}; allu = R['C_all']; pc_ = {t: C[t]['agree_plus_concern'] for t in ['w1', 'w2']}
XC = ['zpr', 'zuse', 'zcap_o', 'zsat_g', 'ars_z'] + COVS + REG; rows = []
def clh(oc, k): h = HOLM[oc][k]; return f"{h['OR_cluster']:.2f} ({pv(h['p_cluster'], eq=False)}; {pv(h['p_cluster_holm'], eq=False)})"
rows.append(['Other concerns (per SD)', '—', '—', '—', '—', co(pc_['w1'], 'zcon_o'), co(pc_['w2'], 'zcon_o'), '—', '—'])
for k in XC:
    rows.append([LABELS[k] + (' (per SD)' if k in ('zpr', 'zuse', 'zcap_o', 'zsat_g', 'ars_z') else ''), co(cr['w1'], k), co(cr['w2'], k), clh('agree', k), clh('reject', k), co(pc_['w1'], k), co(pc_['w2'], k), co(allu['w1'], k), co(allu['w2'], k)])
rows.append(['§Model summary'])
ms_ = [cr['w1'], cr['w2'], ca['pooled'], cr['pooled'], pc_['w1'], pc_['w2'], allu['w1'], allu['w2']]
rows.append(['   n (countries)'] + [f"{comma(m['_']['n'])} ({m['_']['n_groups']})" for m in ms_])
rows.append(['   Country standard deviation (log-odds)'] + [(f"{m['_']['sigma_u']:.2f}" if i not in (2, 3) else '—') for i, m in enumerate(ms_)])
Tb('**Table S9.** Further logistic models of sharing and rejecting the concern about misleading information (odds ratios).',
   ['Predictor', 'Reject, high-reliability group: Wave 1', 'Reject, high-reliability group: Wave 2', 'Share, high-reliability group, pooled, cluster-robust: OR (p; Holm p)', 'Reject, pooled, cluster-robust: OR (p; Holm p)',
    'Share, high-reliability group, with other concerns: Wave 1', 'With other concerns: Wave 2', 'Share, all users: Wave 1', 'All users: Wave 2'], rows,
   note='Mixed models: odds ratio [95% CI]; random intercept for country, adaptive Gauss–Hermite quadrature. Cluster-robust models: ordinary logistic regression of the pooled data (with a term for wave) with '
        f'country-clustered standard errors; odds ratio, p and p adjusted by Holm’s method for the {HOLM["n_tests"]} predictors. Reference categories as in Table 6 of the article. Intraclass correlation of sharing '
        f"the concern in the high-reliability group without predictors (latent scale): {p0(C['w1']['agree_null']['_']['icc'], 3)} (Wave 1), {p0(C['w2']['agree_null']['_']['icc'], 3)} (Wave 2), "
        f"{p0(C['pooled']['agree_null']['_']['icc'], 3)} (pooled). North America and Oceania contributed {C['n']['region_n']['r_other']['1']} and {C['n']['region_n']['r_other']['2']} students to the "
        'high-reliability group, so its estimates are not interpretable. Pooled mixed models without the three clusters flagged in data screening (n = '
        f"{comma(qx['logit_agree']['_']['n'])}): sharing the concern, reported policy yes {co(qx['logit_agree'], 'policy_yes')}, Master’s level {co(qx['logit_agree'], 'master')}, use intensity "
        f"{co(qx['logit_agree'], 'zuse')}; rejecting the concern, reported policy yes {co(qx['logit_reject'], 'policy_yes')}, don’t know {co(qx['logit_reject'], 'policy_dk')}, Master’s level "
        f"{co(qx['logit_reject'], 'master')}.", widths=[5.2, 2.5, 2.5, 2.9, 2.9, 2.5, 2.5, 2.5, 2.5], size=7)
portrait(D)

# ------------------------------------------------------------------ S10 reported policy
pol = C['by']['policy']; pa = R['policy_all']; PF = POL2; INST = POL2['institution']; rows = []
rows.append(['§(a) Unadjusted percentages by reported policy: share % / reject % (n)'])
for k, l_ in [('yes', 'yes'), ('no', 'no'), ('dont_know', 'don’t know')]:
    rows.append([f'   High-reliability group, policy: {l_}'] + [f"{n1(pol[k][w]['agree'])} / {n1(pol[k][w]['reject'])} ({comma(pol[k][w]['n'])})" for w in W] + [''])
for k, l_ in [('yes', 'yes'), ('no', 'no'), ('dont_know', 'don’t know')]:
    rows.append([f'   All users, policy: {l_}'] + [f"{n1(pa[k][w]['agree'])} / {n1(pa[k][w]['reject'])} ({comma(pa[k][w]['n'])})" for w in W] + [''])
rows.append(['§(b) Linear probability models with fixed effects for country and wave (difference in percentage points [95% CI])'])
for oc, l_ in [('country_fe_agree', 'share the concern'), ('country_fe_reject', 'reject the concern')]:
    rows.append([f'   High-reliability group, {l_}: yes versus no'] + [pb(PF[t][oc]['policy_yes']) for t in WV])
    rows.append([f'   High-reliability group, {l_}: don’t know versus no'] + [pb(PF[t][oc]['policy_dk']) for t in WV])
for oc, l_ in [('agree', 'share the concern'), ('reject', 'reject the concern')]:
    rows.append([f'   All users, {l_}: yes versus no'] + [pb(PF['all_users_fe'][t][oc]['policy_yes']) for t in WV])
    rows.append([f'   All users, {l_}: don’t know versus no'] + [pb(PF['all_users_fe'][t][oc]['policy_dk']) for t in WV])
rows.append([f'§(c) Linear probability models with fixed effects for institution and wave (high-reliability group; {INST["n_cells"]} cells with at least 40 respondents)'])
for oc, l_ in [('within_cell_agree', 'Share the concern'), ('within_cell_reject', 'Reject the concern')]:
    rows.append([f'   {l_}: yes versus no', '', '', f"{pb(INST[oc]['policy_yes'])}, p {pv(INST[oc]['policy_yes']['p'])}"])
    rows.append([f'   {l_}: don’t know versus no', '', '', f"{pb(INST[oc]['policy_dk'])}, p {pv(INST[oc]['policy_dk']['p'])}"])
rows.append(['§(d) Specificity: students reporting a policy minus students reporting none, percentage sharing each concern, high-reliability group (points [95% CI])'])
PSP = POL2['specificity_trusting']; PSA = POL2['specificity_all']
for q in sorted(Q22, key=lambda q: -(PSP['1'][q]['diff'] + PSP['2'][q]['diff'])):
    rows.append(['   ChatGPT might … ' + CON['1'][q]['label']] + [dpp(PSP[w][q]) for w in W] + [''])
rows.append(['   Mean of the nine other concerns'] + [dpp(PSP[w]['_other9']) for w in W] + [''])
rows.append(['   Additional difference for the concern about misleading information'] + [dpp(PSP[w]['_additional']) for w in W] + [''])
rows.append(['§(e) Specificity among all users (points [95% CI])'])
rows.append(['   ChatGPT might … mislead with inaccurate information'] + [dpp(PSA[w]['Q22e']) for w in W] + [''])
rows.append(['   Mean of the nine other concerns'] + [dpp(PSA[w]['_other9']) for w in W] + [''])
rows.append(['   Additional difference for the concern about misleading information'] + [dpp(PSA[w]['_additional']) for w in W] + [''])
Tb('**Table S10.** Reported institutional policy on ChatGPT and the concern about misleading information.', ['Analysis', 'Wave 1', 'Wave 2', 'Pooled'], rows,
   note='Reported policy is the student’s answer to the question whether the institution has policies or a code of ethics on the use of ChatGPT. Models in (b) and (c) adjust for perceived reliability, use '
        'intensity, other perceived capabilities, general satisfaction, the agreement index, student characteristics and version of ChatGPT; standard errors are clustered by country. In (b), a fixed effect is '
        f"included for each country in each wave ({PF['pooled']['country_fe_agree']['_']['n_fe']} cells in the pooled model of the high-reliability group, n = {comma(PF['pooled']['country_fe_agree']['_']['n'])}). In (c), "
        f"institutions were identified from the names typed by respondents; the {INST['n_cells']} institution-by-wave cells with at least 40 respondents in the analytic sample contained "
        f"{comma(INST['n_respondents'])} respondents ({n1(INST['share_of_sample'])}% of the sample), of whom {comma(INST['n_trusting'])} were in the high-reliability group with complete covariates. In the median "
        f"cell, {n1(INST['median_yes'])}% of respondents answered yes, {n1(INST['median_no'])}% no and {n1(INST['median_dk'])}% don’t know; in {n1(INST['cells_both_10'])}% of cells at least 10% answered yes "
        f"and at least 10% answered no; {n1(INST['between_cell_variance_share'])}% of the variance of answering yes lay between cells. In (d) and (e), students who answered don’t know are excluded; the "
        'additional difference is the difference between policy groups in (sharing the focal concern minus the proportion of the other nine concerns shared).', widths=[8.4, 3.0, 3.0, 3.2], size=7.5)

# ------------------------------------------------------------------ S11 by characteristics
by = C['by']; rows = []
def byrow(lab_, x): return [lab_] + sum([[comma(x[w]['n']), n1(x[w]['agree']), n1(x[w]['reject'])] if x[w] else ['—', '—', '—'] for w in W], [])
for ttl, key, labs in [('Reported institutional policy on ChatGPT', 'policy', [('yes', 'Yes'), ('no', 'No'), ('dont_know', 'Don’t know')]), ('Study level', 'level', [('bachelor', 'Bachelor'), ('master', 'Master'), ('doctoral', 'Doctoral')]),
                       ('Gender', 'gender', [('female', 'Female'), ('male', 'Male')]), ('Version of ChatGPT', 'paid', [('free', 'Free version only'), ('paid', 'Paid version')]),
                       ('Use intensity (quarters of all users within wave)', 'use_quartile', [('q1', 'Lowest quarter'), ('q2', 'Second quarter'), ('q3', 'Third quarter'), ('q4', 'Highest quarter')]),
                       ('World region', 'region', [('Europe', 'Europe'), ('Latin America & Caribbean', 'Latin America and Caribbean'), ('MENA', 'Middle East and North Africa'), ('Asia', 'Asia'), ('Sub-Saharan Africa', 'Sub-Saharan Africa')])]:
    rows.append(['§' + ttl])
    for k, l_ in labs: rows.append(byrow('   ' + l_, by[key][k]))
Tb('**Table S11.** Students in the high-reliability group who shared and who rejected the concern about misleading information, by student characteristics (%).',
   ['Characteristic', 'Wave 1: n', 'Share', 'Reject', 'Wave 2: n', 'Share', 'Reject'], rows,
   note='Unadjusted percentages in the high-reliability group with valid data on the characteristic. Among all users, the percentage belonging to the high-reliability group by reported institutional policy was '
        + '; '.join(f"{l_} {n1(R['policy_all'][k]['1']['trusting'])}% and {n1(R['policy_all'][k]['2']['trusting'])}%" for k, l_ in [('yes', 'yes'), ('no', 'no'), ('dont_know', 'don’t know')]) + ' (Wave 1 and Wave 2).',
   widths=[6.4, 1.6, 1.5, 1.5, 1.6, 1.5, 1.5], size=8)

# ------------------------------------------------------------------ S12 response styles (landscape)
landscape(D); rows = []
for key, ttl in [('ars', 'Agreement index'), ('ers', 'Extreme responding (proportion of answers 1 or 5)'), ('mrs', 'Midpoint responding (proportion of answers 3)')]:
    rows.append(['§' + ttl])
    for t, l_ in [('t1', 'Lowest third'), ('t2', 'Middle third'), ('t3', 'Highest third')]:
        r = ['   ' + l_]
        for w in W:
            x = STY[key][t][w]; r += [comma(x['n_trusting']), n1(x['share']), n1(x['agree']), n1(x['neutral']), n1(x['reject']), n1(x['agree_others']), n1(x['reject_others']), p0(x['rho'])]
        rows.append(r)
Tb('**Table S12.** Response styles: the concern about misleading information in the high-reliability group and among other students within thirds of three response-style indices, by survey.',
   ['Index and third', 'Wave 1: n', '% of users', 'Share', 'Neutral', 'Reject', 'Others: share', 'Others: reject', 'ρ', 'Wave 2: n', '% of users', 'Share', 'Neutral', 'Reject', 'Others: share', 'Others: reject', 'ρ'], rows,
   note='n = number of students in the high-reliability group; % of users = percentage of users in the third who belong to that group; share, neutral and reject = percentages of the high-reliability group; '
        'others = all other students; ρ = Spearman correlation between the scale of perceived reliability and the concern item among all users in the third. Thirds are of all users within wave. Mean '
        'proportion of extreme answers in the high-reliability, intermediate and low-reliability groups: '
        + ', '.join(f"{STY['ers_by_group']['1'][g_]:.2f}" for g_, _ in GLAB) + ' (Wave 1) and ' + ', '.join(f"{STY['ers_by_group']['2'][g_]:.2f}" for g_, _ in GLAB) + ' (Wave 2); mean proportion of midpoint answers: '
        + ', '.join(f"{STY['mrs_by_group']['1'][g_]:.2f}" for g_, _ in GLAB) + ' and ' + ', '.join(f"{STY['mrs_by_group']['2'][g_]:.2f}" for g_, _ in GLAB) + '.',
   widths=[4.2] + [1.35, 1.3, 1.2, 1.3, 1.2, 1.4, 1.4, 1.0] * 2, size=7.5)
portrait(D)

# ------------------------------------------------------------------ S13 language versions
rows = []
for l in ['English', 'Spanish', 'Arabic', 'Italian', 'Turkish', 'Japanese', 'Hebrew']:
    rows.append([f"§{l} version ({n1(SAMP['lang_share'][l])}% of the analytic sample)"])
    for w in W:
        x = LANG[l][w]; lo, hi = wilson(x['agree'], x['n_trusting']); lo2, hi2 = wilson(x['reject'], x['n_trusting'])
        rows.append([f'   Wave {w}', comma(x['n']), n1(x['share']), comma(x['n_trusting']), f"{n1(x['agree'])} [{n1(lo)}, {n1(hi)}]", f"{n1(x['reject'])} [{n1(lo2)}, {n1(hi2)}]", n1(x['agree_others']), n1(x['reject_others']), p0(x['rho'])])
    if l in LMOD:
        m = LMOD[l]; rows.append([f"§      Mixed model, both waves: coefficient of perceived reliability {cb(m, 'zpr')}; of use intensity {cb(m, 'zuse')}; n = {comma(m['_']['n'])} in {m['_']['n_groups']} countries"])
Tb('**Table S13.** The concern about misleading information by language version of the questionnaire and survey.',
   ['Language version and survey', 'Users (n)', 'High-reliability group (% of users)', 'High-reliability group (n)', 'Share, % [95% CI]', 'Reject, % [95% CI]', 'Others: share %', 'Others: reject %', 'ρ'], rows,
   note='Users who answered both reliability statements. Share and reject = percentages of the high-reliability group, with Wilson confidence intervals; others = all other students; ρ = Spearman '
        'correlation between the scale of perceived reliability and the concern item. Coefficients are from linear mixed models of the standardised concern item on perceived reliability, use intensity, '
        'other perceived capabilities, general satisfaction, the agreement index and wave, with a random intercept for country and cluster-robust confidence intervals; with the few countries of the '
        'Turkish and Italian versions these intervals are unreliable, and no model was estimated for the Japanese and Hebrew versions. Language versions are confounded with countries; measurement '
        'equivalence across versions was not tested.', widths=[4.2, 1.4, 1.9, 1.7, 2.6, 2.6, 1.3, 1.3, 1.0], size=7.5)

# ------------------------------------------------------------------ S14 wave differences
Dd = R['D']['outcomes']; rows = []
for k, l_ in [('agree', 'Share the concern (all users)'), ('reject', 'Reject the concern (all users)'), ('rel_agree', 'Agree: can provide reliable information'), ('acc_agree', 'Agree: satisfied with accuracy of information'),
              ('T', 'High-reliability group'), ('cautious', 'High-reliability group and sharing the concern'), ('unguarded', 'High-reliability group and rejecting the concern'),
              ('agree_among_trusting', 'Share the concern (within the high-reliability group)'), ('reject_among_trusting', 'Reject the concern (within the high-reliability group)')]:
    x = Dd[k]; rows.append([l_, n1(x['w1']), n1(x['w2']), f"{n1(x['raw']['diff'])} [{n1(x['raw']['lo'])}, {n1(x['raw']['hi'])}]", f"{n1(x['adjusted']['diff'])} [{n1(x['adjusted']['lo'])}, {n1(x['adjusted']['hi'])}]", pv(x['adjusted']['p'], eq=False)])
Tb('**Table S14.** Differences between the two surveys in the main percentages.', ['Outcome', 'Wave 1 (%)', 'Wave 2 (%)', 'Difference, unadjusted [95% CI]', 'Difference, adjusted [95% CI]', 'p (adjusted)'], rows,
   note=f"Differences are Wave 2 minus Wave 1 in percentage points, from linear probability models with country-clustered standard errors. Respondents with an identified country and complete "
        f"covariates. Adjusted differences: {R['D']['n_countries']} countries with at least 50 respondents in each wave (n = {comma(R['D']['n'])}), with fixed effects for country and adjustment for gender, age, "
        "study level, field, mode of study, public institution, full-time status, reported institutional policy and version of ChatGPT. The two surveys are separate cross-sections recruited through the same "
        f"network; {n1(SAMP['w2_from_w1_institutions'])}% of Wave 2 respondents named an institution that also appeared in Wave 1.", widths=[5.2, 1.5, 1.5, 3.2, 3.2, 1.9], size=8)

# ------------------------------------------------------------------ S15 countries + Figure S2
cg = CGAP.sort_values('agree_t', ascending=False); rows = []
for _, x in cg.iterrows():
    nm_ = x['country'] + (' †' if x['iso3'] == 'EST' else '')
    rows.append([f"{nm_} ({x['iso3']})", comma(x['n']), comma(x['n_trusting']), f"{n1(x['agree_t'])} [{n1(x['agree_t_lo'])}, {n1(x['agree_t_hi'])}]", n1(x['reject_t']), n1(x['agree_o']), n1(x['reject_o']), signed1(x['gap_agree']), signed1(x['gap_reject']), p0(x['rho'])])
e1 = QUAL['estonia_w1']
Tb(f"**Table S15.** The concern about misleading information in the high-reliability group and among other students, by country of study (both surveys combined; the {CO2['n']} countries with at least 50 students in the high-reliability group).",
   ['Country (ISO code)', 'Users (n)', 'High-reliability group (n)', 'Share, % [95% CI]', 'Reject, %', 'Others: share %', 'Others: reject %', 'Diff.: share', 'Diff.: reject', 'ρ'], rows,
   note='Country names as given in the survey datasets (including the asterisk in “Palestinian State*”). Share and reject = percentages of the high-reliability group, with Wilson confidence intervals for the '
        'percentage sharing the concern; others = all other students of the country; Diff. = high-reliability group minus others, in percentage points; ρ = Spearman correlation between the scale of '
        'perceived reliability and the concern item. Countries are ordered by the percentage of the high-reliability group sharing the concern. † The Wave 2 responses from Estonia were flagged in data '
        f"screening (Table S16); in Wave 1 alone, {e1['n_trusting']} of {e1['n']} Estonian users belonged to the high-reliability group, of whom {n1(e1['agree'])}% shared and {n1(e1['reject'])}% rejected the concern. "
        'The samples are not representative of the student populations of the countries, and differences between individual countries should not be interpreted.',
   widths=[4.3, 1.3, 1.7, 2.7, 1.2, 1.3, 1.3, 1.5, 1.5, 1.0], size=7.5)
fig(f'{FIGD}/FigureS2_countries.png', f"**Figure S2.** Percentage of students who shared the concern that ChatGPT might mislead with inaccurate information, in the high-reliability group (circles, with 95% Wilson "
    f"confidence intervals) and among all other students (squares), by country of study (both surveys combined; the {CO2['n']} countries with at least 50 students in the high-reliability group; numbers of such "
    "students in parentheses). Country names as given in the survey datasets.", width=13.5)

# ------------------------------------------------------------------ S16 sampling and data screening
S_ = SAMP; rows = [['§Concentration of the analytic sample']]
rows.append(['   Identified countries of study', str(S_['n_countries'])])
rows.append(['   Share of respondents from the ten largest country samples', f"{n1(S_['top10_share'])}% ({', '.join(S_['top10'])})"])
rows.append(['   Countries with fewer than 30 respondents', str(S_['n_below_30'])])
rows.append(['   Effective number of countries (inverse of the sum of squared country shares)', n1(S_['effective_n_countries'])])
rows.append(['   Distinct institution names after normalisation', comma(S_['n_institutions'])])
rows.append(['   Respondents without a usable institution name', f"{n1(S_['inst_missing'])}%"])
rows.append(['   Wave 2 respondents whose institution also appeared in Wave 1', f"{n1(S_['w2_from_w1_institutions'])}%"])
rows.append(['§Data-quality screen: country-by-wave clusters with at least 100 respondents'])
rows.append(['   Clusters examined', str(QUAL['n_country_waves_100'])])
rows.append(['   Median correlation between “reliable information” and “accuracy” within clusters', p0(QUAL['r_median'])])
for c_ in QUAL['clusters']:
    rows.append([f"   Flagged (correlation below .15): {c_['country']}, Wave {c_['wave']}", f"n = {c_['n']}; r = {p0(c_['r'])}; {n1(c_['agree_all'])}% of users shared the concern"])
rows.append(['§Results without the flagged clusters'])
exq = F2['Excluding country-wave clusters with inconsistent responses']
rows.append(['   High-reliability group sharing the concern, Wave 1 / Wave 2', f"{n1(exq['1']['agree'])}% / {n1(exq['2']['agree'])}% (n = {comma(exq['1']['n'])} / {comma(exq['2']['n'])})"])
rows.append(['   High-reliability group rejecting the concern, Wave 1 / Wave 2', f"{n1(exq['1']['reject'])}% / {n1(exq['2']['reject'])}%"])
rows.append(['   Intraclass correlation of the concern item (country), Wave 1 / Wave 2', f"{p0(qx['null_icc']['w1'], 3)} / {p0(qx['null_icc']['w2'], 3)}"])
rows.append(['   Respondents excluded from the models', comma(qx['n_excluded'])])
Tb('**Table S16.** Concentration of the samples and data-quality screening.', ['', 'Value'], rows,
   note='Institutions were identified from the names typed by respondents (lower case, punctuation and repeated spaces removed), so different spellings of one institution count as different names and the '
        'overlap between waves is a lower bound. In the two Wave 2 clusters flagged, responses were also nearly uniform (in Colombia, 209 of 237 users chose “disagree” for the concern item; in Estonia, 109 of '
        '116 chose “disagree” or “strongly disagree”). Model estimates without the flagged clusters are in Tables S7 and S9.', widths=[9.0, 7.6], size=8, align_num=False)

# ------------------------------------------------------------------ S17 groups and profiles
G_ = R['G']; nms = ['Enthusiastic', 'Moderate', 'Sceptical']; rows = [['§Distribution of each reliability group over the profiles (row %)']]
for g_, l_ in GLAB: rows.append(['   ' + l_] + [n1(G_['profile_within_group'][g_][n_]) for n_ in nms])
rows.append(['§Distribution of each profile over the reliability groups (column %)'])
for g_, l_ in GLAB: rows.append(['   ' + l_] + [n1(G_['group_within_profile'][n_][g_]) for n_ in nms])
rows.append(['§High-reliability group within each profile'])
rows.append(['   n'] + [comma(G_['agree_trusting_by_profile'][n_]['n']) for n_ in nms])
rows.append(['   Share the concern (%)'] + [n1(G_['agree_trusting_by_profile'][n_]['agree']) for n_ in nms])
rows.append(['   Reject the concern (%)'] + [n1(G_['agree_trusting_by_profile'][n_]['reject']) for n_ in nms])
Tb('**Table S17.** Reliability groups and the three profiles of the person-centred analysis (pooled surveys).', ['', 'Enthusiastic', 'Moderate', 'Sceptical'], rows,
   note='Modal profile assignment from the three-profile model of Supplementary Material 2. The posterior probabilities were recomputed from the stored parameters of that model (log-likelihood '
        f"{comma(G_['ll_refit'])}; stored solution {comma(G_['ll_stored'])}).", widths=[7.0, 2.6, 2.6, 2.6], size=8.5)
P("The analyses in this file are produced by the scripts 12_trust_caution.py, 12b_additional.py and 13_figures_tc.py with the helper module mlm.py (repository in the Data availability statement of the article).")
text1 = '\n'.join(ALLTEXT); r1 = refs3.reflist(text1)
if r1:
    Hd('References')
    for r in r1: ref_para(D, r)
D.save(f'{OUTD}/Supplementary_Material_1.docx')
print('supplement 1 saved | words', len(text1.split()), '| refs', len(r1), '| unmatched cites:', refs3.check(text1))

# ===================================================================================================================
#                                              SUPPLEMENTARY MATERIAL 2
# ===================================================================================================================
# reference mapping for the version-2 text (old table / figure / section labels -> labels of this file)
TMAP = {'S1': 'S18', 'S2': 'S19', 'S2b': 'S20', 'S2c': 'S21', 'S3': 'S24', 'S4.1': 'S26', 'S4.2': 'S27', 'S4.3': 'S28', 'S4.4': 'S29', 'S4.5': 'S30', 'S4.6': 'S31', 'S4.7': 'S32',
        'S5': 'S33', 'S6': 'S36', 'S6a': 'S36', 'S6b': 'S37', 'S6c': 'S38', 'S7': 'S40', '2': 'S22', '3': 'S23', '4': 'S25', '5': 'S35', '6': 'S39', '7': 'S34'}
SMAP = {'3.3': 'B1', '3.4': 'B3', '3.5': 'B3', '3.6': 'B8', '4.2': 'B4', '4.6': 'B5', 'S8': 'B10'}
FMAP = {'S1': 'Figure S3', '1': 'Figure S4', '2': 'Figure S5'}
UNMAPPED = []
def _sub(m):
    kind, ident = m.group(2), m.group(3)
    if kind == 'Table':
        if ident == '1' and not m.group(1): return 'Table 1 of the article'
        return 'Table ' + TMAP[ident]
    if kind == 'Figure': return FMAP[ident]
    if ident not in SMAP: UNMAPPED.append(m.group(0)); return m.group(0)
    return 'Section ' + SMAP[ident]
REF = re.compile(r'(Supplementary |manuscript )?(Table|Figure|Section) (S?\d+(?:\.\d+)?[abc]?)(?![\d.]*\d)')
def tr(t):
    t = REF.sub(_sub, t)
    t = t.replace('re-run (S3)', 're-run (Table S24)').replace('1e-6 (S3)', '1e-6 (Table S24)')
    t = t.replace('Ravšelj, Keržič, et al., 2025', 'Ravšelj et al., 2025a').replace('Ravšelj, Aristovnik, et al., 2025', 'Ravšelj et al., 2025b')
    t = t.replace('Ravšelj, Keržič, et al. (2025)', 'Ravšelj et al. (2025a)')
    t = re.sub(r'([A-Z][\w\-]+) & ([A-Z])', r'\1 and \2', t)
    t = t.replace('(link in the Data availability statement)', f'({OSF})').replace('(Data availability statement)', '(Data availability statement of the article)')
    # corrections to the version-2 text: source of the Human Development Index; a reference that could not be verified
    t = t.replace('the Human Development Index for 2022 (United Nations Development Programme, 2024)', 'the Human Development Index for 2022 (United Nations Development Programme, 2025; values as distributed by Gapminder)')
    t = t.replace(' Song et al. (2026) reported a similar small group high in both perceived benefit and vigilance.', '')
    assert 'Song et al' not in t and 'Programme, 2024' not in t, t[:200]
    return t
def oldp(i, src=MS): return tr(src[i]['text'])
def oldtable(src, idx, num, widths=None, size=8, extra_rows=None, title=None):
    t = OLD[src][idx]; ttl = title or re.sub(r'^\*|\*$', '', t['title'].split('\n', 1)[1])
    rows = [[tr(c) for c in r] for r in t['rows']] + (extra_rows or [])
    note = tr(t['note']).replace('*Note.* ', '') if t['note'] else None
    return Tb(f'**Table {num}.** {tr(ttl)}', [tr(h) for h in t['header']], rows, note=note, widths=widths or t['widths'], size=size)

ALLTEXT = []; D = new_doc(double=False)
para(D, '**Supplementary Material 2**', indent=False, size=14, space_after=4)
para(D, '**Full report of the pre-registered person-centred analysis**', indent=False, size=12, space_after=8)
P("This file reports the latent profile analysis that was pre-registered for this study, with all deviations from the registration (Sections B1 to B10, Tables S18 to S40, Figures S3 to S5). It "
  "reproduces the methods and results of the previous version of the analysis (version 2, October 2026; the corresponding code and the dated plan ANALYSIS_PLAN_REANALYSIS.md are in the repository). "
  "Apart from the renumbering of tables, figures and sections, two corrections have been made to that text: the source of the Human Development Index is now given correctly, and one sentence citing a "
  "study that we could not verify has been removed. In the article, this analysis is a secondary analysis (Sections 2.4 and 3.9 of the article). In this file the item “ChatGPT might mislead with "
  "inaccurate information” is called limitation awareness, the label used in the registration; “this study” refers to the person-centred analysis; and “Table 1 of the article” refers to the main text.")
Hd('B1 Pre-registration, hypotheses and deviations', 2)
P(oldp(37)); P(oldp(38))
P("The pre-registration specified five hypotheses. Students would cluster into multiple distinct profiles rather than dividing along a use versus non-use dichotomy (H1). Profiles characterised by "
  "calibrated trust, ethical-regulatory awareness and predominantly positive emotion (labelled “Reflective” in the registration) would report more favourable perceived outcomes and skills than profiles "
  "defined by uncritical trust or anxiety-dominated emotion (H2). Profiles combining high trust with low ethical-regulatory awareness and low limitation awareness would display patterns consistent with "
  "over-reliance (H3). Profile prevalence might shift between waves in either direction, the directional version being exploratory (H4). The profile structure would be broadly recoverable across waves and "
  "across major regions (H5). The outcome of the hypotheses is reported in Section B9.")
P(oldp(5, SP))
extra = [['12', 'Latent profile analysis as the primary analysis of the study; hypotheses H1 to H5 about profiles',
          'Reported as a secondary analysis (this file). The analyses of the article are the joint distribution of the items on the reliability and accuracy of information with the limitation-awareness item, and '
          'multilevel models of that item; they were not registered',
          'The registered specification met its criteria at no number of profiles (Table S24); the revised solution required a post hoc choice of the number of profiles and changed when the ethics composite was '
          'disaggregated (Table S34); and the contrast between profiles on the limitation-awareness item is carried by three items whose content is close to the opposite of that item (Section 3.5 of the article). '
          'The item-level analyses were specified after both waves had been analysed (ANALYSIS_PLAN_V3_TRUST_CAUTION.md, 7 December 2026, with an addendum of the same date)']]
oldtable('supplement', 0, 'S18', extra_rows=extra, size=7.5)
P('*Note to Table S18.* The column “Planned (as recorded)” is based on the deposited Version 2 file and on the plan-entry text recorded at the time of the earlier analysis. The deposited file itself contains the seven indicators, entropy of at least .70, a smallest profile of at least 5%, 200 random starts for the focal model, the information criteria, the outcome analyses and the two corrections for multiple comparisons it allows (Bonferroni or Benjamini–Hochberg). It does not contain a numerical convergence tolerance, the rule of at least 50 of 200 starts within 10 log-likelihood units, numerical recoverability thresholds, bootstrap stability, Tukey tests, a fallback rule or a parsimony rule. We could not re-verify those entries against a time-stamped source, so the corresponding rows should be read as our operationalisation of the plan and not as quotations from it.')
Hd('B2 Measures of the registered analysis', 2)
P(oldp(31)); P(oldp(32)); P(oldp(33)); P(oldp(35)); P(oldp(51))
oldtable('supplement', 1, 'S19', title='Registered indicators, held-out outcomes and agreement index: items and internal consistency (Wave 1 / Wave 2)', size=7.5)
oldtable('supplement', 2, 'S20', size=7.5); oldtable('supplement', 3, 'S21')
Hd('B3 Measurement model, estimation and selection of the number of profiles', 2)
P(oldp(40)); P(oldp(41)); P(oldp(43))
Hd('B4 Number of profiles and replication across waves', 2)
P(oldp(53)); P(oldp(54)); P(oldp(55))
oldtable('manuscript', 1, 'S22', size=7.5); oldtable('manuscript', 2, 'S23', size=7.5)
fig(f'{FIGD}/FigureS1_fit_replication.png', '**Figure S3.** ' + re.sub(r'^\*\*Figure S\d+\.\*\* ', '', tr(SP[49]['text'])), width=15.5)
Hd('B5 The registered specification estimated as registered', 2)
P(oldp(15, SP)); P(oldp(69))
oldtable('supplement', 4, 'S24', size=7.5)
Hd('B6 The three profiles', 2)
P(oldp(57)); P(oldp(58)); P(oldp(59)); P(oldp(60)); P(oldp(61))
oldtable('manuscript', 3, 'S25')
fig(f'{FIGD}/Figure1_profiles.png', '**Figure S4.** Profile means on the seven registered indicators in the three-profile model (pooled waves, solid lines) and in the models estimated separately in Wave 1 '
    '(dotted) and Wave 2 (dashed). Limitation awareness is shown as the expected z-score implied by the profile-specific response probabilities. Percentages are estimated profile sizes.', width=15.5)
fig(f'{FIGD}/Figure2_limitation_awareness.png', '**Figure S5.** Responses to “ChatGPT might mislead with inaccurate information” by profile (estimated profile-specific response probabilities, pooled waves). '
    'Segments are centred on the neutral option; numbers are percentages of profile members (labels below 6% omitted).', width=15.5)
P(oldp(19, SP))
for i, num in zip(range(5, 11), ['S26', 'S27', 'S28', 'S29', 'S30', 'S31']): oldtable('supplement', i, num, size=7.5)
oldtable('supplement', 11, 'S32', size=7)
Hd('B7 Robustness analyses', 2)
P(oldp(48)); P(oldp(70)); P(oldp(71)); P(oldp(72)); P(oldp(73))
oldtable('supplement', 12, 'S33', size=7.5); oldtable('manuscript', 6, 'S34')
Hd('B8 Held-out outcomes and predictors of profile membership', 2)
P(oldp(45)); P(oldp(46)); P(oldp(63)); P(oldp(64)); P(oldp(66)); P(oldp(67))
oldtable('manuscript', 4, 'S35'); oldtable('supplement', 13, 'S36'); oldtable('supplement', 14, 'S37', size=7.5); oldtable('supplement', 15, 'S38')
oldtable('manuscript', 5, 'S39'); oldtable('supplement', 16, 'S40')
Hd('B9 Outcome of the registered hypotheses', 2)
P(oldp(77))
Hd('B10 Estimation details', 2)
for i in range(41, 47): P(oldp(i, SP))
Hd('References')
text2 = '\n'.join(ALLTEXT)
for r in refs3.reflist(text2): ref_para(D, r)
D.save(f'{OUTD}/Supplementary_Material_2.docx')
left = sorted(set(re.findall(r'(?:Supplementary |manuscript )(?:Table|Figure|Section) \S+', text2)))
print('unmapped:', sorted(set(UNMAPPED)))
print('supplement 2 saved | words', len(text2.split()), '| refs', len(refs3.reflist(text2)), '| leftover old refs:', left, '| unmatched cites:', refs3.check(text2))
