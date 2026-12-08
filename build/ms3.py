"""Manuscript for Frontiers in Education (Original Research). All numbers come from v3.py (result files of
code/12_trust_caution.py, code/12b_additional.py and code/13_figures_tc.py)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docxlib import *
from v3 import *
import refs3, json, re
from docx.shared import Pt, Cm
OUTD = str(ROOT) + '/submission'; os.makedirs(OUTD, exist_ok=True)
SEL = json.load(open(f'{RES}/select_equal_cat1.json')); PRE = json.load(open(f'{RES}/prereg_estimator.json')); ROB = {p: json.load(open(f'{RES}/robust_k3_{p}.json'))[p] for p in ['subscales']}
EXTRA = json.load(open(f'{RES}/extra_k3.json'))

TITLE = ('University students who rate ChatGPT’s information as reliable more often reject than share the concern that it might mislead: '
         'evidence from two international surveys')
RUNNING = 'Reliability ratings and concern about ChatGPT'
AUTHORS = 'Tahereh Movahhedi^1^, Seyed-Ali Sadegh-Zadeh^2^, Xin Zhao (Skye)^3*^, S. Amin Salamatian^4^, Mohammad Sajjad Zareian^4^'
AFFIL = ['^1^Department of Foreign Languages, Shahab Danesh University, Qom, Iran',
         '^2^Department of Computing, University of Staffordshire, Stoke-on-Trent, United Kingdom',
         '^3^Manchester Institute of Education, School of Environment, Education and Development, The University of Manchester, Manchester, United Kingdom',
         '^4^Department of Civil Engineering, Shahab Danesh University, Qom, Iran']
CORR = '***Correspondence:** Xin Zhao (Skye), skye.zhao@manchester.ac.uk'
KEYWORDS = 'generative artificial intelligence, ChatGPT, higher education, trust in AI, perceived reliability, AI literacy, institutional policy, cross-national survey'
OSF = 'https://osf.io/yugr3/'; OSFP = 'https://osf.io/yugr3/'; GITHUB = 'https://github.com/salisadegh/learning-agency-2026'
N_TABLES, N_FIGURES = 6, 3

# ------------------------------------------------------------------ shorthand values
HR = {w: J[w]['trusting'] for w in W}; LR = {w: J[w]['doubting'] for w in W}; IM = {w: J[w]['intermediate'] for w in W}
cell = {w: J[w]['cells_pct_of_all'] for w in W}
def mdl(tag, m): return B[tag][m]
ag = {w: HR[w]['agree']['pct'] for w in W}; rj = {w: HR[w]['disagree']['pct'] for w in W}
OTH = [q for q in Q22 if q != 'Q22e']
end_o = {w: [100 * C2[w][q]['endorse']['diff'] for q in OTH] for w in W}; rej_o = {w: [100 * C2[w][q]['reject']['diff'] for q in OTH] for w in W}
SUM = {w: C2[w]['_summary'] for w in W}; FOC = {w: C2[w]['Q22e'] for w in W}
def pp(d, pre='95% CI '): return f"{n1(abs(100 * d['diff']))} points ({pre}{n1(min(abs(100 * d['lo']), abs(100 * d['hi'])))} to {n1(max(abs(100 * d['lo']), abs(100 * d['hi'])))})"
def ppr(d): return f"{n1(100 * d['lo'])} to {n1(100 * d['hi'])}"
def sdr(d): return f"{n2(d['lo'])} to {n2(d['hi'])}"
def bb(m): return f"{n2(m['b'])} (95% CI {n2(m['lo'])} to {n2(m['hi'])})"
def bs(m): return f"{n2(m['b'])} ({n2(m['lo'])} to {n2(m['hi'])})"
def bq(m, pre='95% CI '): return f"{n2(m['b'])}, {pre}{n2(m['lo'])} to {n2(m['hi'])}"
def sdq(d, pre='95% CI '): return f"{n2(d['diff'])}, {pre}{n2(d['lo'])} to {n2(d['hi'])}"
def orq(m): return f"{m['OR']:.2f} [95% CI {m['lo']:.2f}, {m['hi']:.2f}]"
def signed0(x): return ('+' if round(x) > 0 else '') + n0(x)
def ppb(m, pre='95% CI '): return f"{n1(m['b'])} points ({pre}{n1(m['lo'])} to {n1(m['hi'])})"
names = LAB['names']; iE, iM, iS = names.index('Enthusiastic'), names.index('Moderate'), names.index('Sceptical')
size = [100 * x for x in FK['post_sizes']]; lpa_agree = [100 * x for x in FK['raw_means']['Q22e_agree']]
ea = EXTRA['engaged_aware']
kprim = 'Primary definition (agree with Q19e and Q24g)'
alt_keys = ['Agree with Q19e, Q24f and Q24g', 'Mean of Q19e, Q24f, Q24g at least 4', 'Agree with Q19e only', 'Agree with Q24g only']
alt_agree = [F[k][w]['agree'] for k in alt_keys + [kprim] for w in W]; alt_reject = [F[k][w]['reject'] for k in alt_keys + [kprim] for w in W]
strong = F['Strongly agree with Q19e and Q24g']; lowars = F['Lowest third of the agreement index']; highars = F['Highest third of the agreement index']
sl2 = F['Excluding straight-liners in any of the three blocks']
only = F['Wave 2: used ChatGPT only']['2']; multi = F['Wave 2: also used other generative AI tools']['2']; broad = F['All ChatGPT users who answered the three items']
eqw = F['Equal weight per country (countries with 30 or more trusting students; n = countries)']
exq = F2['Excluding country-wave clusters with inconsistent responses']
ers = STY['ers']; mrs = STY['mrs']
assert all(STY[k][t][w]['reject'] > STY[k][t][w]['agree'] for k in ['ers', 'mrs', 'ars'] for t in ['t1', 't2', 't3'] for w in W)
pol = C['by']['policy']
ca = {t: C[t]['agree'] for t in ['w1', 'w2', 'pooled']}; cr = {t: C[t]['reject'] for t in ['w1', 'w2', 'pooled']}
HA, HRj = HOLM['agree'], HOLM['reject']
Dd = D['outcomes']
oth_it = it_other; use_min = min(it_use.rho_w1.min(), it_use.rho_w2.min()); use_max = max(it_use.rho_w1.max(), it_use.rho_w2.max())
oth_min = min(oth_it.rho_w1.min(), oth_it.rho_w2.min()); oth_max = max(oth_it.rho_w1.max(), oth_it.rho_w2.max())
ordv = {t: B[t]['ordinal'] for t in ['w1', 'w2']}
slp = B['slopes']; wi = B['wave_interaction']; wb = {t: B[t]['within_between'] for t in ['w1', 'w2']}
polshare = R['policy_all']; n_pol = {w: sum(polshare[k][w]['n'] for k in polshare) for w in W}
dk_share = {w: 100 * polshare['dont_know'][w]['n'] / n_pol[w] for w in W}; yes_share = {w: 100 * polshare['yes'][w]['n'] / n_pol[w] for w in W}
def _lst(x): x = list(x); return ', '.join(x[:-1]) + ' and ' + x[-1]
U = USE; UI = USE['items']; q15 = USE['q15']
PF = {t: POL2[t] for t in ['w1', 'w2', 'pooled']}; INST = POL2['institution']; PSP = POL2['specificity_trusting']
LS = SAMP['lang_share']; qx = QUAL['excluded']
lv = {(r_.language, str(r_.wave)): r_ for r_ in LVF.itertuples()}
big5 = ['English', 'Spanish', 'Arabic', 'Italian', 'Turkish']
lv_ag = [lv[(l, w)].agree for l in big5 for w in W]; lv_rj = [lv[(l, w)].reject for l in big5 for w in W]
assert all(lv[(l, w)].reject > lv[(l, w)].agree for l in big5 for w in W)
hj = {w: lv[('Hebrew or Japanese', w)] for w in W}
small_gap = [c for c, g_, n_ in CO2['smallest_gaps']]
more_agree = CGAP[CGAP.agree_t > CGAP.reject_t].sort_values('agree_t', ascending=False).country.tolist()
sharers_hr = {w: 100 * cell[w]['trusting']['agree'] / sum(cell[w][g]['agree'] for g in cell[w]) for w in W}
assert CO2['rho_negative'] == CO2['n'] and CO2['n_gap_reject_positive'] == CO2['n'] and CO2['n_agree_t_below50'] == CO2['n']
n_rej_sig = {w: SUM[w]['n_reject_sig'] for w in W}; assert n_rej_sig['1'] == n_rej_sig['2'] == 8
cons_a = [k for k in HA if HA[k]['consistent']]; cons_a_cl = [k for k in HA if HA[k]['consistent_cluster']]
cons_r = [k for k in HRj if HRj[k]['consistent']]; cons_r_cl = [k for k in HRj if HRj[k]['consistent_cluster']]
assert set(cons_a) == {'zpr', 'zuse', 'zsat_g', 'ars_z', 'master', 'policy_yes'} and set(cons_a_cl) == {'zpr', 'zuse', 'master', 'policy_yes'}, (cons_a, cons_a_cl)
assert set(cons_r) == {'zpr', 'zcap_o', 'zsat_g', 'master', 'policy_yes', 'r_ssa'} and set(cons_r_cl) == {'zpr', 'zcap_o', 'zsat_g', 'master', 'r_ssa'}, (cons_r, cons_r_cl)
ui_pos = [q for q in UI['w1']['coef'] if all(UI[t]['coef'][q]['lo'] > 0 for t in ['w1', 'w2'])]; ui_neg = [q for q in UI['w1']['coef'] if all(UI[t]['coef'][q]['hi'] < 0 for t in ['w1', 'w2'])]
assert ui_pos == ['Q18d', 'Q18l'] and ui_neg == [], (ui_pos, ui_neg)
ui_abs = max(abs(UI[t]['coef'][q]['b']) for t in ['w1', 'w2'] for q in UI[t]['coef'])

BODY = []      # (kind, text)
def H(t, lvl=1): BODY.append(('h%d' % lvl, t))
def P(t): BODY.append(('p', t))

# =================================================================== ABSTRACT
ABSTRACT = (
 "Large language models produce fluent text that is sometimes wrong, so students who rely on them need to keep the possibility of error in view. Surveys usually report "
 "students’ ratings of generative artificial intelligence and their concerns about it as separate percentages; how the two combine within the same students is less "
 f"well known. We analysed two open international surveys of university students who used ChatGPT (2023–2024, n = {comma(R['n']['w1'])}; 2024–2025, n = "
 f"{comma(R['n']['w2'])}; 123 countries; convenience samples). The analyses reported here were not prespecified and were specified after the data had been examined; the latent profile "
 "analysis in our OSF plan did not meet its criteria and is reported in the Supplementary Material. About a quarter of users "
 f"({n1(GR['1']['trusting']['pct'])}% and {n1(GR['2']['trusting']['pct'])}%) agreed both that ChatGPT can provide reliable information and that they were satisfied with the "
 f"accuracy of its information. Of these students, {n1(ag['1'])}% and {n1(ag['2'])}% shared the concern that ChatGPT “might mislead with inaccurate information” and "
 f"{n1(rj['1'])}% and {n1(rj['2'])}% rejected it; among students who disagreed with at least one of the two statements, {n1(LR['1']['agree']['pct'])}% and "
 f"{n1(LR['2']['agree']['pct'])}% shared it. The association was moderate (polychoric correlation {p0(POLY['1']['Q19e']['rho'])} and "
 f"{p0(POLY['2']['Q19e']['rho'])}) and was negative in all {CO2['n']} countries with sufficient data, but its size varied between countries and questionnaire languages. "
 f"Students with high reliability ratings also rejected eight of the other nine concerns about ChatGPT more often than other students (by "
 f"{n0(100 * SUM['1']['reject_other9']['diff'])} and {n0(100 * SUM['2']['reject_other9']['diff'])} percentage points on average across the nine); for the concern about misleading information "
 f"the difference was about three times as large ({n0(100 * FOC['1']['reject']['diff'])} and {n0(100 * FOC['2']['reject']['diff'])} points). More intensive users were slightly "
 f"less concerned overall, but intensity of use was unrelated to the concern once reliability ratings were held constant. Among students with high reliability ratings, those "
 f"who reported that their institution had a policy on ChatGPT shared the concern more often (odds ratios {ca['w1']['policy_yes']['OR']:.2f} and "
 f"{ca['w2']['policy_yes']['OR']:.2f}) and, to a lesser extent, other concerns too. The results describe stated judgements and associations, not behaviour or effects. They argue for reporting ratings of generative AI and concerns about it jointly, and for "
 "studies that observe verification behaviour.")

# =================================================================== 1 INTRODUCTION
H('1 Introduction')
P("Generative artificial intelligence (AI) has become an ordinary part of studying for many university students (Strzelecki, 2024; Ravšelj et al., 2025a). The large language "
  "models behind tools such as ChatGPT produce fluent text that is often correct and sometimes wrong. They generate statements that no source supports, a failure usually "
  "called hallucination, which current methods can partly detect but do not remove (Ji et al., 2023; Farquhar et al., 2024), and they fabricate bibliographic references "
  "(Walters and Wilder, 2023). Commentators on education warned early that students might accept such output uncritically (Kasneci et al., 2023), and in experiments people "
  "overestimated the accuracy of the answers of large language models when they saw the models’ default explanations (Steyvers et al., 2025).")
P("Research on automation distinguishes how much users trust a system from whether that trust is appropriate to the system’s reliability (Parasuraman and Riley, 1997; Lee "
  "and See, 2004). For a tool that is usually right and occasionally wrong, appropriate reliance means relying on correct output and not on incorrect output (Schemmer et "
  "al., 2023), which requires that users keep the possibility of error in view. Frameworks of AI literacy and international guidance for education accordingly treat the "
  "critical evaluation of AI output as a core competence (Long and Magerko, 2020; Ng et al., 2021; Miao and Holmes, 2023). Several studies suggest that this competence "
  "cannot be taken for granted. In an experiment, participants followed AI advice even when it contradicted other information available to them (Klingbeil et al., 2024). In "
  "a study of physics students, nearly half of the solutions produced with the support of ChatGPT were wrongly assumed to be correct (Krupp et al., 2024). Access to "
  "generative AI has improved immediate task performance while reducing later unassisted performance, depth of reasoning or metacognitive engagement (Stadler et al., 2024; "
  "Bastani et al., 2025; Fan et al., 2025). Among knowledge workers, higher confidence in generative AI was associated with less self-reported critical thinking (Lee et al., "
  "2025); among university students, trust in generative AI was one of the predictors of reliance on it (Wang et al., 2025); and a systematic review names over-reliance as "
  "a risk of AI dialogue systems for students’ cognitive abilities (Zhai et al., 2024).")
P("Surveys of students typically report ratings of generative AI and concerns about it as separate distributions. Students at universities in the United States and India "
  "reported varied levels of trust in generative AI (Amoozadeh et al., 2024), and students in Hong Kong combined a generally positive attitude with concerns about accuracy, "
  "privacy and ethics (Chan and Hu, 2023). Among British undergraduates who had used generative AI, more than a third did not know how often it produced made-up facts, "
  "statistics or citations (Freeman, 2024), and a year later about half named false results or hallucinations among the things that put them off using it (Freeman, 2025). "
  "Such figures are marginal distributions across all students. They do not show how a favourable rating of a tool’s reliability and a concern about its errors are "
  "combined within the same student.")
P("The two judgements are not logically exclusive. A source can be reliable on the whole and still mislead on occasion, and a user whose trust is appropriate would be "
  "expected to hold both views of a large language model. How often students do hold both is an empirical question about a joint distribution. Person-centred studies have "
  "described groups of students who differ in their reliance on generative AI and their attitudes to it (Stojanov et al., 2024), but such typologies rest on composite "
  "scores and on modelling choices, and they do not report the joint distribution of specific judgements. Nor is it clear how a concern about being misled is related to the "
  "amount and kind of use, or to what students report about the policies of their institutions, which are the main instrument with which universities have responded to "
  "generative AI.")
P("The present study uses two openly available international surveys of university students, conducted a year apart with the same questionnaire (Aristovnik et al., 2025; "
  "Ravšelj et al., 2025b). The questionnaire asked students who used ChatGPT whether it can provide reliable information, whether they were satisfied with the accuracy of "
  "its information and, in a separate block on concerns, whether it might mislead with inaccurate information. A survey of this kind cannot establish whether a student’s "
  "trust is appropriate, because it measures neither the accuracy of the tool on the student’s tasks nor what the student does with its output. It can show how ratings of "
  "reliability and the concern about being misled are combined. We address four research questions. RQ1: How are ratings of the reliability and accuracy of ChatGPT’s "
  "information and the concern that it might mislead with inaccurate information distributed, separately and jointly? RQ2: Is a lower level of this concern among students "
  "with high reliability ratings specific to it, or part of a generally lower level of concern about ChatGPT, and does it depend on response styles and on how the groups are "
  "defined? RQ3: How is the concern related to the amount and kind of ChatGPT use and to student characteristics, including what students report about institutional "
  "policy? RQ4: How consistent are the answers across the two surveys, the language versions of the questionnaire and countries? Our OSF plan specified a latent "
  "profile analysis. That analysis did not meet its criteria and is reported as a secondary analysis; the research questions above were formulated after the "
  "data had been examined, and the analyses that address them are exploratory (Section 2.4).")

# =================================================================== 2 METHODS
H('2 Materials and methods')
H('2.1 Data and participants', 2)
P("We analysed two openly available datasets from the Global ChatGPT Student Survey (Aristovnik et al., 2025; Ravšelj et al., 2025a, 2025b). The first survey was administered "
  "between October 2023 and February 2024 (23,218 responses, 109 countries and territories) and the second between October 2024 and February 2025 (22,963 responses, 120 "
  "countries and territories). Both used the same questionnaire, distributed in seven language versions (English, Spanish, Arabic, Italian, Turkish, Japanese and Hebrew) "
  "through an international network of university partners to students aged 18 or older who gave informed consent. Sampling was by convenience. Item content was identical "
  "across surveys except for the item identifying ChatGPT users, which was a yes/no question in the first survey and a multi-select list of generative AI tools in the "
  "second, and the item on the version of ChatGPT used, whose response options named model versions in the first survey only. The original survey team obtained ethical "
  "approval and consent (Ravšelj et al., 2025a); the present secondary analysis of anonymised open data involved no contact with participants.")
P(f"After excluding records with implausible age (under 18 or over 99 years), 45,569 respondents remained, of whom 35,477 had used ChatGPT. The items analysed here were presented "
  f"to users only. The analytic sample is the one defined in the pre-registration: users with more than 30% missing responses on the construct items were excluded (n = 6,333), "
  f"and analyses used the {comma(R['n']['all'])} users with complete data on the seven indicators of the primary specification (the 27,807 given in the plan is the number with complete data on the nine indicators of the original specification, which add the two outcome composites; first survey, hereafter Wave 1, n = {comma(R['n']['w1'])}; second "
  f"survey, Wave 2, n = {comma(R['n']['w2'])}). They studied in 123 identified countries (93 in Wave 1, 105 in Wave 2); 173 respondents gave no identifiable country. Mean age was "
  f"23.0 years (SD = 6.1); 54% of Wave 1 and 60% of Wave 2 respondents were women, and most were Bachelor students (Table 1). The English version of the questionnaire was answered by "
  f"{n0(LS['English'])}% of the sample, the Spanish by {n0(LS['Spanish'])}%, the Arabic by {n0(LS['Arabic'])}%, the Italian by {n0(LS['Italian'])}% and the Turkish by "
  f"{n0(LS['Turkish'])}%; the Japanese and Hebrew versions each accounted for about 1%. The regional composition differed between waves, mainly because the share of respondents from Latin America and "
  f"the Caribbean fell and the shares from the Middle East and North Africa and from Asia rose. As a check on the sample definition, the main descriptive results were "
  f"repeated for all {comma(R['n_broad']['all'])} users who answered the three focal items.")
P(f"Two features of the samples limit what can be concluded from them. First, they are concentrated: ten countries contributed {n0(SAMP['top10_share'])}% of the analytic "
  f"sample and {SAMP['n_below_30']} of the {SAMP['n_countries']} countries contributed fewer than 30 respondents, so that the sample is equivalent, in terms of the dispersion of "
  f"respondents, to about {n0(SAMP['effective_n_countries'])} equally represented countries (Supplementary Table S16). Second, the two waves are separate cross-sections, not "
  f"a panel, but they are not independent replications: both were recruited through the same network, and {n0(SAMP['w2_from_w1_institutions'])}% of Wave 2 respondents named an "
  f"institution that also appeared in Wave 1.")
H('2.2 Measures', 2)
P("All items used five-point response scales. Supplementary Table S1 gives the wording of every item used.")
P("*Concern about misleading information.* In a block introduced by the question “How much do you agree with ethical and other concerns related to ChatGPT in the following "
  "situations?”, respondents rated ten statements beginning “ChatGPT might …” from 1 (strongly disagree) to 5 (strongly agree). The focal statement was “[ChatGPT might] "
  "mislead with inaccurate information.” We say that respondents who agreed or strongly agreed shared the concern, that those who chose the midpoint were neutral, and that "
  "those who disagreed or strongly disagreed rejected it. Because every large language model can produce inaccurate output, the statement is true as a statement of "
  "possibility. The block nevertheless asks about concerns, the statement names no one who is misled, and a response to it is neither a test of knowledge nor a report of "
  "behaviour. The pre-registration labelled the item “limitation awareness”; we use the literal description. The other nine statements concerned unethical behaviour, "
  "cheating, plagiarism, the ethics of study, privacy, human interaction, the replacement of formal education, social isolation and hindered learning; their mean served as "
  f"a measure of other concerns (Cronbach’s α = {p0(R['reliability']['con_o']['alpha_w1'])} in Wave 1 and {p0(R['reliability']['con_o']['alpha_w2'])} in Wave 2).")
P("*Ratings of the reliability of information.* Three items in two other blocks of the questionnaire concern the information that ChatGPT provides: “ChatGPT can provide "
  "reliable information” (block on capabilities), “I am satisfied with the quality of information provided by ChatGPT” and “I am satisfied with the accuracy of the "
  f"information provided by ChatGPT” (block on satisfaction). Their mean formed a scale of perceived reliability of information (α = {p0(R['reliability']['pr']['alpha_w1'])} "
  f"and {p0(R['reliability']['pr']['alpha_w2'])}; McDonald’s ω = {p0(R['reliability']['pr']['omega_w1'])} and {p0(R['reliability']['pr']['omega_w2'])}). Beliefs about a "
  "system’s reliability and accuracy are regarded as the performance basis of trust in automation and as part of trusting beliefs about a specific technology (Lee and See, "
  "2004; McKnight et al., 2011; Hoff and Bashir, 2015); we nevertheless describe the items literally, as ratings, and do not treat them as a measure of trust or reliance. For "
  "the description of joint distributions we formed three groups from the two items that refer directly to the correctness of information. The high-reliability group agreed "
  "or strongly agreed both that ChatGPT can provide reliable information and that they were satisfied with the accuracy of its information. The low-reliability group "
  "disagreed or strongly disagreed with at least one of the two statements. All other students were classed as intermediate. The groups are cut-points on a graded "
  "association, used because they answer the question of how the two judgements are combined; alternative definitions were examined, and the association is also reported "
  "without cut-points.")
P("*Use and other evaluations.* Use intensity was the registered composite of the overall extent of ChatGPT use and the frequency of use for 12 academic and personal tasks "
  f"(13 items; α = {p0(R['reliability']['use']['alpha_w1'])} and {p0(R['reliability']['use']['alpha_w2'])}); the 13 items were also analysed separately. Other perceived "
  "capabilities was the mean of the nine remaining capability items (e.g., that ChatGPT can summarise extensive information or facilitate learning; α = "
  f"{p0(R['reliability']['cap_o']['alpha_w1'])} and {p0(R['reliability']['cap_o']['alpha_w2'])}). General satisfaction was the mean of three satisfaction items that do not "
  "refer to the quality or accuracy of information (more useful than web search engines, clearer than the information provided by professors, satisfied with the level of "
  f"assistance; α = {p0(R['reliability']['sat_g']['alpha_w1'])} and {p0(R['reliability']['sat_g']['alpha_w2'])}). Composites required at least half of their items and were "
  "standardised within wave.")
P("*Response styles.* Three indices were computed from agreement items that do not concern ChatGPT (Baumgartner and Steenkamp, 2001; Podsakoff et al., 2003). The agreement "
  "index, defined for the registered analysis, is the mean agreement with twelve statements about study and employment (α = .78). Indices of extreme and of midpoint "
  f"responding are the proportions of the end-points (1 or 5) and of the midpoint (3) among the responses to {STY['n_items']} items (14 statements about study and employment "
  "and 15 personality self-descriptions). The items are not balanced in content, so the indices also reflect substantive differences between respondents and are imperfect "
  "measures of style. Acquiescence would make respondents agree both with the statements about reliability and with the concern, and would therefore raise the percentage of "
  "the high-reliability group that shares the concern; extreme responding would move respondents out of the midpoint in both directions.")
P("*Student characteristics and reported institutional policy.* Gender, age, study level, field of study, mode of study, public funding of the institution, full-time status "
  "and the world region of the country of study were taken from the questionnaire, as was the language version answered. Respondents were asked “Does your institution "
  "(university/faculty) have policies or a code of ethics regarding the use of ChatGPT for students?” (yes, no, I don’t know). The answer is the student’s report; no "
  "information from institutions was available. Respondents also reported whether they used the free version of ChatGPT, a version with a subscription, or both; we "
  "distinguished users of a paid version from users of the free version only. Respondents typed the name of their institution, which we normalised (lower case, punctuation "
  "removed) to identify respondents from the same institution.")
H('2.3 Statistical analysis', 2)
P("*Description (RQ1, RQ2).* We report response distributions by wave, the distribution of the concern within the three reliability groups, and the complete five-by-five "
  "cross-tabulations. No weights were used, so percentages describe the samples; their confidence intervals are based on standard errors clustered by country of study "
  "(Cameron and Miller, 2015). To describe the association without cut-points we estimated polychoric correlations, which assume that each item is a categorised normal "
  "variable (Olsson, 1979), and compared the observed cross-tabulations with those implied by this model. To examine specificity, we compared the high-reliability group with "
  "all other students, and with the intermediate group alone, on each of the ten concerns in three ways: the percentage sharing the concern, the percentage rejecting it and "
  "the mean in standard-deviation units.")
P("*Robustness of the description (RQ2).* The percentages of the high-reliability group sharing and rejecting the concern were recomputed under five alternative definitions "
  "of the group, after excluding respondents who gave the same answer to every item of a block, within thirds of each response-style index, for Wave 2 students who had used "
  "only ChatGPT, in the broader sample and with equal weight for each country. As a screen for data quality we flagged country-by-wave clusters of at least 100 respondents in "
  "which the two reliability items, which correlate at about .5 in the typical cluster, correlated below .15, and repeated the analyses without them.")
P("*Models among all users (RQ3).* The standardised concern item was regressed on perceived reliability, use intensity, other perceived capabilities, general satisfaction "
  "and the agreement index in linear mixed models with a random intercept for country, estimated by restricted maximum likelihood (Snijders and Bosker, 2012). Model 1 "
  "contained these predictors, Model 2 added student characteristics and reported policy, and Model 3 added the other concerns. Models were estimated separately in each wave "
  "and in the pooled data with a term for wave. Because a random intercept does not capture all dependence within countries, confidence intervals and tests use "
  "cluster-robust standard errors by country. The association with use was examined in four ways: without the other evaluations (total association), with them "
  "(conditional association), separately within the three reliability groups with a test of the interaction, and with the 13 use items entered together. Further checks "
  "used cumulative logit models (Liddell and Kruschke, 2018), decomposed the predictors into within-country and between-country components (Enders and Tofighi, 2007), "
  "allowed the coefficient of perceived reliability to vary across countries, tested interactions with wave, and estimated the model within each language version. The "
  f"largest variance inflation factor among the predictors was {max(max(R['vif'][w].values()) for w in W):.1f}.")
P("*Models within the high-reliability group (RQ3).* Within the high-reliability group, sharing the concern (versus not) and rejecting it (versus not) were analysed with "
  "logistic regression models with a random intercept for country, estimated by maximum likelihood with adaptive Gauss–Hermite quadrature (15 points; Rabe-Hesketh et al., "
  f"2002). Predictors were those of Model 2 and world region. Because {HOLM['n_tests']} predictors were examined without prior hypotheses, we interpret an association only if "
  "its p-value in the pooled model was below .05 after Holm’s (1979) adjustment for the number of predictors and its estimate had the same sign in both waves. This is a "
  "rule for consistency, not a test of replication. We also report whether an association met the same criterion when the model was estimated by ordinary logistic "
  "regression with country-clustered standard errors, and regard associations that did not as less certain.")
P("*Reported institutional policy (RQ3).* Three further analyses addressed alternative explanations of the association with reported policy. Linear probability models with "
  "fixed effects for each country in each wave compared students within the same country and wave. Models with fixed effects for each institution in each wave compared "
  "students who named the same institution (institution-by-wave cells with at least 40 respondents). Finally, students who reported a policy were compared with students who "
  "reported none on each of the ten concerns, to see whether the difference was specific to the concern about misleading information.")
P(f"*Surveys, language versions and countries (RQ4).* Differences between waves in the main percentages were estimated without adjustment and, in the {D['n_countries']} "
  "countries with at least 50 respondents in each wave, with adjustment for country (fixed effects) and student characteristics. The description was repeated for each "
  "language version and for each country with at least 50 students in the high-reliability group, with Wilson confidence intervals. Analyses used complete cases; models "
  f"with covariates included respondents with an identified country, complete covariates and a valid agreement index (n = {comma(R['n_model']['w1'])} in "
  f"{R['n_model']['countries_w']['1']} countries in Wave 1 and {comma(R['n_model']['w2'])} in {R['n_model']['countries_w']['2']} countries in Wave 2). Analyses were run in "
  "Python with NumPy, SciPy, statsmodels and scikit-learn (Seabold and Perktold, 2010; Pedregosa et al., 2011; Harris et al., 2020; Virtanen et al., 2020); the mixed "
  "models were implemented by the authors and checked against statsmodels and simulated data.")
H('2.4 OSF analysis plan, earlier versions and status of the analyses', 2)
P(f"The analysis plan, a latent profile analysis of seven indicators, was deposited on the Open Science Framework ({OSF}) on 5 May 2026. It was not submitted as a time-stamped registration, so we call it a prespecified plan and not a pre-registration, and we report all departures from it. The indicators were: use intensity, perceived capability, trust and "
  "satisfaction, the concern item (specified as limitation awareness), ethical-regulatory awareness, and positive and negative emotion. Two earlier versions of the "
  "analysis treated the latent profile analysis as the primary analysis; both are documented in the public repository. The first used a convergence tolerance much more lenient than "
  "the registered value, which invalidated its estimates. In the second, the registered specification was estimated correctly and met the registered selection criteria at "
  "no number of profiles; a revised model yielded three profiles that were similar in the two waves but required a choice of the number of profiles made with knowledge of "
  "the results (Section 3.9).")
P("The present analysis arose from examining why the profiles differed on the concern item. The registered composites of perceived capability and of trust and "
  "satisfaction contain the three items on the reliability, quality and accuracy of information, whose content is close to the opposite of the concern item, and the "
  "difference between profiles was carried by these items (Section 3.5). A typology built on such composites, or a regression of the concern on them, largely restates the "
  "wording of the items. We therefore addressed the underlying question, how ratings of reliability and the concern are combined, with the items themselves.")
P("The research questions and analyses of this article were specified after both waves had been analysed, and several were added after the first results had been examined "
  "(the analyses of both ends of the response scale, response styles, language versions, use within groups and the checks on reported policy). They are "
  "exploratory. The analysis plan in the repository is dated and lists what had been seen before it was written; it documents the order of decisions and offers no "
  "protection against analytic flexibility. The similarity of the two waves shows that the patterns are stable across two samples drawn from the same recruitment network, "
  "not that they were predicted. The registered analysis is reported in Section 3.9 and in full, with a table of all deviations from the registration, in Supplementary "
  "Material 2 (Willroth and Atherton, 2024).")

# =================================================================== 3 RESULTS
H('3 Results')
H('3.1 Reliability ratings and the concern taken separately', 2)
d = DIST; rk = sorted(Q22, key=lambda q: -CON['1'][q]['all']); allv = [CON[w][q]['all'] for w in W for q in Q22]
P(f"In both surveys, opinion on each of the four focal statements was divided (Table 2). The statement that ChatGPT can provide reliable information was agreed with by "
  f"{n1(d['Q19e']['1']['agree']['pct'])}% of users in Wave 1 and {n1(d['Q19e']['2']['agree']['pct'])}% in Wave 2; {n1(d['Q24g']['1']['agree']['pct'])}% and "
  f"{n1(d['Q24g']['2']['agree']['pct'])}% were satisfied with the accuracy of its information, and {n1(d['Q24f']['1']['agree']['pct'])}% and {n1(d['Q24f']['2']['agree']['pct'])}% "
  f"with its quality. The concern that ChatGPT might mislead with inaccurate information was shared by {pci(d['Q22e']['1']['agree'])} in Wave 1 and by "
  f"{pci(d['Q22e']['2']['agree'])} in Wave 2, and rejected by {n1(d['Q22e']['1']['disagree']['pct'])}% and {n1(d['Q22e']['2']['disagree']['pct'])}%; about three in ten "
  f"respondents chose the neutral option. It was among the most widely shared of the ten concerns, which were shared by between {n0(min(allv))}% and {n0(max(allv))}% of users "
  f"(Supplementary Table S3).")
H('3.2 How reliability ratings and the concern are combined', 2)
P(f"The high-reliability group, students who agreed both that ChatGPT can provide reliable information and that they were satisfied with the accuracy of its information, "
  f"made up {pci(GR['1']['trusting'])} of users in Wave 1 and {pci(GR['2']['trusting'])} in Wave 2; the low-reliability group made up {n1(GR['1']['doubting']['pct'])}% and "
  f"{n1(GR['2']['doubting']['pct'])}% (Table 3). In the high-reliability group, {pci(HR['1']['agree'])} shared the concern in Wave 1 and {pci(HR['2']['agree'])} in Wave 2. "
  f"More rejected it: {pci(HR['1']['disagree'])} and {pci(HR['2']['disagree'])}, about one in six strongly ({n1(HR['1']['strongly_disagree'])}% and "
  f"{n1(HR['2']['strongly_disagree'])}%). Somewhat more than a quarter were neutral (Figure 1). In the low-reliability group the pattern was reversed: "
  f"{n1(LR['1']['agree']['pct'])}% and {n1(LR['2']['agree']['pct'])}% shared the concern and {n1(LR['1']['disagree']['pct'])}% and {n1(LR['2']['disagree']['pct'])}% rejected "
  f"it. The intermediate group lay between ({n1(IM['1']['agree']['pct'])}% and {n1(IM['2']['agree']['pct'])}% shared it), with about four in ten neutral. Expressed as shares of "
  f"all users, {n1(cell['1']['trusting']['agree'])}% in Wave 1 and {n1(cell['2']['trusting']['agree'])}% in Wave 2 combined high reliability ratings with the concern, and "
  f"{n1(cell['1']['trusting']['disagree'])}% and {n1(cell['2']['trusting']['disagree'])}% combined them with rejection of the concern. Of the students who shared the concern, "
  f"{n0(sharers_hr['1'])}% and {n0(sharers_hr['2'])}% belonged to the high-reliability group.")
p19 = {w: POLY[w]['Q19e'] for w in W}
P(f"These percentages express a graded association in the form that answers the research question; they are not a finding separate from it. The polychoric correlation of "
  f"the concern with the statement that ChatGPT can provide reliable information was {p0(p19['1']['rho'])} in Wave 1 and {p0(p19['2']['rho'])} in Wave 2; with satisfaction with "
  f"the accuracy of information it was {p0(POLY['1']['Q24g']['rho'])} and {p0(POLY['2']['Q24g']['rho'])}, and with satisfaction with its quality {p0(POLY['1']['Q24f']['rho'])} and "
  f"{p0(POLY['2']['Q24f']['rho'])}. The association is moderate, and a model with a single correlation reproduced the cross-tabulation closely: among students who agreed that "
  f"ChatGPT can provide reliable information, {n1(p19['1']['obs_agree_given_agree'])}% shared the concern in Wave 1, against {n1(p19['1']['exp_agree_given_agree'])}% implied "
  f"by the model, and {n1(p19['2']['obs_agree_given_agree'])}% against {n1(p19['2']['exp_agree_given_agree'])}% in Wave 2 (Supplementary Table S2). Agreement with both "
  f"statements was less frequent than it would be if the two judgements were unrelated ({n1(p19['1']['joint_agree_both'])}% of users against {n1(p19['1']['indep_agree_both'])}% "
  f"in Wave 1; {n1(p19['2']['joint_agree_both'])}% against {n1(p19['2']['indep_agree_both'])}% in Wave 2) but far from rare. The two statements were thus not treated as "
  f"contradictory by respondents; a substantial minority endorsed both.")
H('3.3 Is the lower concern specific to misleading information?', 2)
P(f"The comparison of the high-reliability group with all other students on the ten concerns gave different answers at the two ends of the response scale (Figure 2; "
  f"Supplementary Table S3). At the agreeing end, the difference was confined to the focal concern. The high-reliability group shared the concern about misleading "
  f"information less often than other students by {pp(FOC['1']['endorse'])} in Wave 1 and by {pp(FOC['2']['endorse'], '')} in Wave 2, whereas on the other nine concerns the "
  f"differences in the percentage sharing the concern lay between {n1(min(end_o['1'] + end_o['2']))} and {signed1(max(end_o['1'] + end_o['2']))} points and averaged "
  f"{n1(100 * SUM['1']['endorse_other9']['diff'])} and {n1(100 * SUM['2']['endorse_other9']['diff'])} points. At the disagreeing end, the difference was general as well as "
  f"specific. The high-reliability group rejected eight of the other nine concerns more often than other students in each wave (all except the concern that ChatGPT might "
  f"replace formal education), on average by {n1(100 * SUM['1']['reject_other9']['diff'])} points (95% CI {ppr(SUM['1']['reject_other9'])}) in Wave 1 and "
  f"{n1(100 * SUM['2']['reject_other9']['diff'])} points ({ppr(SUM['2']['reject_other9'])}) in Wave 2; they chose the neutral option correspondingly less often. For the "
  f"concern about misleading information the difference in rejection was about three times as large: {n1(100 * FOC['1']['reject']['diff'])} points "
  f"({ppr(FOC['1']['reject'])}) and {n1(100 * FOC['2']['reject']['diff'])} points ({ppr(FOC['2']['reject'])}).")
P(f"Means lead to the same conclusion. The mean of the other nine concerns was lower in the high-reliability group than among other students (difference "
  f"{sdq(SUM['1']['mean_sd_other9'])}, in Wave 1 and {sdq(SUM['2']['mean_sd_other9'], '')}, in Wave 2, in standard deviations), and the concern about misleading information was "
  f"lower by considerably more ({sdq(FOC['1']['mean_sd'], '')}, and {sdq(FOC['2']['mean_sd'], '')}). Relative to each student’s own mean on the other nine concerns, the focal "
  f"concern was lower in the high-reliability group by {n2(abs(SUM['1']['relative_z']['diff']))} and {n2(abs(SUM['2']['relative_z']['diff']))} standard deviations "
  f"(differences {sdq(SUM['1']['relative_z'], '')}, and {sdq(SUM['2']['relative_z'], '')}). Part of the contrast with all other students comes from the low-reliability group, whose concern was high. Compared "
  f"with the intermediate group alone, the high-reliability group shared the focal concern less often by {n1(abs(100 * FOC['1']['endorse_vs_intermediate']['diff']))} and "
  f"{n1(abs(100 * FOC['2']['endorse_vs_intermediate']['diff']))} points, rejected it more often by {n1(100 * FOC['1']['reject_vs_intermediate']['diff'])} and "
  f"{n1(100 * FOC['2']['reject_vs_intermediate']['diff'])} points, and had a lower mean by {n2(abs(FOC['1']['mean_sd_vs_intermediate']['diff']))} and "
  f"{n2(abs(FOC['2']['mean_sd_vs_intermediate']['diff']))} standard deviations. Students with high reliability ratings were therefore somewhat less concerned about ChatGPT in "
  f"general and considerably less concerned about the accuracy of its information in particular.")
H('3.4 Robustness to definitions, samples and response styles', 2)
P(f"The percentages for the high-reliability group changed little under alternative definitions and samples (Table 4). Across the primary and four alternative "
  f"definitions, between {n1(min(alt_agree))}% and {n1(max(alt_agree))}% shared the concern and between {n1(min(alt_reject))}% and {n1(max(alt_reject))}% rejected it; the "
  f"definitions based on a single item gave the smallest differences between the two percentages. Among the few students who strongly agreed with both reliability "
  f"statements ({n1(strong['1']['share'])}% and {n1(strong['2']['share'])}% of users), {n1(strong['1']['agree'])}% and {n1(strong['2']['agree'])}% shared the concern and "
  f"{n1(strong['1']['reject'])}% and {n1(strong['2']['reject'])}% rejected it. Excluding respondents who gave the same answer to every item of a block "
  f"({n1(R['straightlining']['any'])}% did so in at least one of three blocks) changed the estimates by less than two points, as did restricting Wave 2 to students who had used "
  f"only ChatGPT ({n1(only['agree'])}% shared and {n1(only['reject'])}% rejected the concern), using the broader sample ({n1(broad['1']['agree'])}% and "
  f"{n1(broad['2']['agree'])}% shared it) and giving each country equal weight ({n1(eqw['1']['agree'])}% and {n1(eqw['2']['agree'])}%). The data-quality screen flagged three "
  f"clusters, Colombia in both waves and Estonia in Wave 2, in which responses were also unusually uniform; without them the percentages were {n1(exq['1']['agree'])}% and "
  f"{n1(exq['2']['agree'])}% sharing and {n1(exq['1']['reject'])}% and {n1(exq['2']['reject'])}% rejecting the concern (Supplementary Table S16).")
P(f"Response styles affected the two percentages differently (Table 4; Supplementary Table S12). The percentage sharing the concern rose with the agreement index, from "
  f"{n1(lowars['1']['agree'])}% and {n1(lowars['2']['agree'])}% in its lowest third to {n1(highars['1']['agree'])}% and {n1(highars['2']['agree'])}% in its highest third, as "
  f"acquiescence would predict. It did not vary with extreme responding ({n1(ers['t1']['1']['agree'])}% and {n1(ers['t1']['2']['agree'])}% in the lowest third; "
  f"{n1(ers['t3']['1']['agree'])}% and {n1(ers['t3']['2']['agree'])}% in the highest), whereas the percentage rejecting the concern rose from {n1(ers['t1']['1']['reject'])}% and "
  f"{n1(ers['t1']['2']['reject'])}% to {n1(ers['t3']['1']['reject'])}% and {n1(ers['t3']['2']['reject'])}%, with a corresponding fall in neutral answers. Among students who "
  f"often chose the midpoint, {n1(mrs['t3']['1']['agree'])}% and {n1(mrs['t3']['2']['agree'])}% of the high-reliability group shared the concern, "
  f"{n1(mrs['t3']['1']['reject'])}% and {n1(mrs['t3']['2']['reject'])}% rejected it and the largest group was neutral. In every third of every index and in both waves, more "
  f"students in the high-reliability group rejected the concern than shared it. The contrast with other students was, however, weaker among respondents who seldom used the "
  f"end-points of the scale: in the lowest third of extreme responding the high-reliability group shared the concern less often than other students by "
  f"{n1(abs(ers['t1']['1']['gap_agree']))} and {n1(abs(ers['t1']['2']['gap_agree']))} points, against {n1(abs(ers['t3']['1']['gap_agree']))} and "
  f"{n1(abs(ers['t3']['2']['gap_agree']))} points in the highest third, and the rank correlation between the reliability scale and the concern was {p0(ers['t1']['1']['rho'])} "
  f"and {p0(ers['t1']['2']['rho'])} against {p0(ers['t3']['1']['rho'])} and {p0(ers['t3']['2']['rho'])}. The strength of the association thus depends in part on how "
  f"respondents use the response scale; its direction does not.")
H('3.5 What the concern is related to among all users', 2)
P(f"Item-level correlations show where the association between evaluations of ChatGPT and the concern is located (Supplementary Figure S1; Supplementary Table S4). The "
  f"concern item correlated most strongly with the three items about information: that ChatGPT can provide reliable information (Spearman’s ρ = {p0(rho('Q19e', 1))} in Wave "
  f"1 and {p0(rho('Q19e', 2))} in Wave 2), satisfaction with the accuracy of information ({p0(rho('Q24g', 1))} and {p0(rho('Q24g', 2))}) and satisfaction with its quality "
  f"({p0(rho('Q24f', 1))} and {p0(rho('Q24f', 2))}). Its correlations with the other 27 items on use, capabilities and satisfaction lay between {p0(oth_min)} and "
  f"{p0(oth_max)}. The negative correlations of the concern with the registered composites of trust and satisfaction and of perceived capability are therefore concentrated in "
  f"the items whose content is closest to the opposite of the concern item.")
m1, m2 = mdl('w1', 'b'), mdl('w2', 'b'); c1, c2 = mdl('w1', 'c'), mdl('w2', 'c'); mp = mdl('pooled', 'b')
P(f"The mixed models gave the same picture (Table 5). With student characteristics held constant (Model 2), one standard deviation more perceived reliability went with "
  f"{n2(abs(m1['zpr']['b']))} standard deviations less concern in Wave 1 (95% CI {n2(m1['zpr']['lo'])} to {n2(m1['zpr']['hi'])}) and {n2(abs(m2['zpr']['b']))} less in Wave 2 "
  f"({n2(m2['zpr']['lo'])} to {n2(m2['zpr']['hi'])}); the two coefficients did not differ (interaction with wave B = {n2(wi['zpr_x_w2']['b'])}, p {pv(wi['zpr_x_w2']['p'])}). "
  f"Other perceived capabilities and general satisfaction had small positive coefficients ({n2(m1['zcap_o']['b'])} and {n2(m2['zcap_o']['b'])}; {n2(m1['zsat_g']['b'])} and "
  f"{n2(m2['zsat_g']['b'])}): among students with the same reliability ratings, those who valued ChatGPT more in other respects were slightly more concerned about misleading "
  f"information. The agreement index was positively related to the concern ({n2(m1['ars_z']['b'])} and {n2(m2['ars_z']['b'])}). The concern was substantially related to the "
  f"other nine concerns (Model 3: B = {n2(c1['zcon_o']['b'])} and {n2(c2['zcon_o']['b'])}), and perceived reliability kept most of its coefficient when they "
  f"were held constant ({n2(c1['zpr']['b'])} and {n2(c2['zpr']['b'])}), in line with the description in Section 3.3.")
P(f"Country accounted for {100 * B['w1']['null']['_']['icc']:.0f}% of the variance of the concern in Wave 1 and {100 * B['w2']['null']['_']['icc']:.0f}% in Wave 2 "
  f"({100 * qx['null_icc']['w1']:.0f}% and {100 * qx['null_icc']['w2']:.0f}% without the three flagged clusters). The association with perceived reliability held within "
  f"countries (within-country B = {n2(wb['w1']['zpr_w']['b'])} and {n2(wb['w2']['zpr_w']['b'])}); its standard deviation across countries was {n2(slp['w1']['sd'])} and "
  f"{n2(slp['w2']['sd'])}, and when estimated separately in each country with at least 100 respondents it was negative in "
  f"{round(slp['w1']['ols_share_negative'] * slp['w1']['ols_n'])} of {slp['w1']['ols_n']} countries in Wave 1 and {round(slp['w2']['ols_share_negative'] * slp['w2']['ols_n'])} "
  f"of {slp['w2']['ols_n']} in Wave 2, with a wide range ({n2(slp['w1']['ols_min'])} to {n2(slp['w1']['ols_max'])} and {n2(slp['w2']['ols_min'])} to "
  f"{n2(slp['w2']['ols_max'])}). Cumulative logit models, which do not treat the response categories as equally spaced, led to the same conclusion for perceived "
  f"reliability (odds ratio per standard deviation {ordv['w1']['zpr']['OR']:.2f} and {ordv['w2']['zpr']['OR']:.2f}; Supplementary Tables S6 and S7). Among the student "
  f"characteristics, the concern was higher among Master’s students (B = {n2(m1['master']['b'])} and {n2(m2['master']['b'])}), doctoral students ({n2(m1['doctoral']['b'])} and "
  f"{n2(m2['doctoral']['b'])}), full-time students and older students, and lower among users of a paid version ({n2(m1['paid']['b'])} and {n2(m2['paid']['b'])}); these "
  f"differences were small. Students who reported an institutional policy were more concerned in Wave 2 (B = {bq(m2['policy_yes'])}) and not reliably so in Wave 1 "
  f"({bq(m1['policy_yes'], '')}). Gender, field, mode of study and public funding were not related to the concern.")
H('3.6 Use of ChatGPT and the concern', 2)
P(f"The relation between use and the concern depended on what was held constant, on the reliability group and on the kind of use (Supplementary Table S8). Taken alone, "
  f"use intensity had a small negative association with the concern (B = {bq(U['w1']['total'])}, in Wave 1 and {bq(U['w2']['total'], '')}, in Wave 2; adjusted for the agreement "
  f"index only). Across the five levels of the general item on the extent of use, from rarely to extensively, the percentage rejecting the concern rose from "
  f"{n0(q15['1']['1']['reject'])}% to {n0(q15['1']['5']['reject'])}% in Wave 1 and from {n0(q15['2']['1']['reject'])}% to {n0(q15['2']['5']['reject'])}% in Wave 2, while the "
  f"percentage sharing it fell from {n0(q15['1']['1']['agree'])}% to {n0(q15['1']['5']['agree'])}% in Wave 1 and showed no clear trend in Wave 2 "
  f"({n0(q15['2']['1']['agree'])}% and {n0(q15['2']['5']['agree'])}%). More intensive users also rated the reliability of ChatGPT’s information higher, and with perceived "
  f"reliability and the other evaluations held constant the coefficient of use intensity was close to zero ({bq(m1['zuse'])}, in Wave 1; {bq(m2['zuse'], '')}, in Wave 2). The data cannot show "
  f"whether higher reliability ratings are a consequence of use, a reason for it or both.")
bg = {t: U[t]['by_group'] for t in ['w1', 'w2', 'pooled']}; ix = U['interaction']
P(f"The conditional association differed between the reliability groups (pooled test of the interaction, χ²({ix['df']}) = {ix['wald']:.2f}, p {pv(ix['p'])}). In the "
  f"high-reliability group more intensive use went with slightly more concern (B = {bq(bg['w1']['trusting'])}, and {bq(bg['w2']['trusting'], '')}), in the intermediate group there "
  f"was no association ({n2(bg['w1']['intermediate']['b'])} and {n2(bg['w2']['intermediate']['b'])}), and in the low-reliability group more intensive use went with less "
  f"concern ({bq(bg['w1']['doubting'], '')}, and {bq(bg['w2']['doubting'], '')}). When the 13 use items were entered together, they were jointly related to the concern (Wald "
  f"χ²(13) = {UI['w1']['wald']:.0f} in Wave 1 and {UI['w2']['wald']:.0f} in Wave 2, both p < .001), with individual coefficients of at most {n2(ui_abs)} in absolute value. "
  f"Only two were of the same sign and reliably different from zero in both waves: students who more often used ChatGPT for proofreading "
  f"({n2(UI['w1']['coef']['Q18d']['b'])} and {n2(UI['w2']['coef']['Q18d']['b'])}) and for coding assistance ({n2(UI['w1']['coef']['Q18l']['b'])} and "
  f"{n2(UI['w2']['coef']['Q18l']['b'])}) were slightly more concerned. The data therefore do not support the expectation that concern about being misled grows with use, and "
  f"they do not show that use is irrelevant; the associations are small, of mixed sign and dependent on the kind of use.")
H('3.7 Who shares the concern within the high-reliability group', 2)
def hp(H_, k): return pv(H_[k]['p_holm'])
P(f"Table 6 reports the models within the high-reliability group (n = {comma(C['n']['w1'])} in Wave 1 and {comma(C['n']['w2'])} in Wave 2 with complete covariates). Four "
  f"associations with sharing the concern met the consistency rule under both methods of estimation. Students who reported that their institution had a policy or code of "
  f"ethics on ChatGPT were more likely to share the concern than those who reported that it had none (odds ratio {orq(ca['w1']['policy_yes'])} in Wave 1, "
  f"{orci(ca['w2']['policy_yes'])} in Wave 2 and {orci(ca['pooled']['policy_yes'])} pooled). Master’s students were more likely to share it than Bachelor students "
  f"({orci(ca['w1']['master'])}, {orci(ca['w2']['master'])} and {orci(ca['pooled']['master'])}). More intensive users were slightly more likely to share it (pooled "
  f"{orci(ca['pooled']['zuse'])} per standard deviation), as reported above. Even within the group, higher perceived reliability went with less sharing of the concern "
  f"(pooled {orci(ca['pooled']['zpr'])}). Two further associations met the rule in the mixed model but not with country-clustered standard errors: sharing the concern was "
  f"more likely with higher general satisfaction (pooled {orci(ca['pooled']['zsat_g'])}) and with a higher agreement index ({orci(ca['pooled']['ars_z'])}). The estimate for "
  f"doctoral students was of similar size to that for Master’s students but imprecise ({orci(ca['pooled']['doctoral'])}; Holm-adjusted p {hp(HA, 'doctoral')}).")
P(f"Rejecting the concern was more likely with higher perceived reliability (pooled odds ratio {orci(cr['pooled']['zpr'])}) and with higher ratings of ChatGPT’s other "
  f"capabilities ({orci(cr['pooled']['zcap_o'])}), less likely with higher general satisfaction ({orci(cr['pooled']['zsat_g'])}) and among Master’s students "
  f"({orci(cr['pooled']['master'])}), and more likely among students in Sub-Saharan Africa than among students in Europe ({orci(cr['pooled']['r_ssa'])}); these associations "
  f"met the rule under both methods. Students who reported an institutional policy were less likely to reject the concern ({orci(cr['pooled']['policy_yes'])}), an "
  f"association that met the rule in the mixed model only. Students who did not know whether their institution had a policy, about half of all respondents "
  f"({n1(dk_share['1'])}% and {n1(dk_share['2'])}%), did not differ from students who reported none in sharing the concern (pooled {orci(ca['pooled']['policy_dk'])}), but "
  f"they tended to reject it less often ({orci(cr['pooled']['policy_dk'])}; Holm-adjusted p {hp(HRj, 'policy_dk')}), so the two groups cannot be treated as equivalent. "
  f"Gender, age, field and mode of study, public funding, full-time status and use of a paid version were not related to either outcome (Supplementary Table S9). Without the "
  f"three flagged clusters the estimates were nearly identical (for example, reported policy and sharing the concern: {orci(qx['logit_agree']['policy_yes'])}).")
ia, ir = INST['within_cell_agree'], INST['within_cell_reject']
P(f"The further analyses of reported policy qualify this association in three ways (Supplementary Table S10). First, it was present within countries. In the "
  f"high-reliability group, {n1(pol['yes']['1']['agree'])}% of students who reported a policy shared the concern in Wave 1 against {n1(pol['no']['1']['agree'])}% of those who "
  f"reported none, and {n1(pol['yes']['2']['agree'])}% against {n1(pol['no']['2']['agree'])}% in Wave 2; with fixed effects for country and wave and adjustment for the other "
  f"predictors, the difference was {ppb(PF['w1']['country_fe_agree']['policy_yes'])} in Wave 1 and {ppb(PF['w2']['country_fe_agree']['policy_yes'], '')} in Wave 2. Second, "
  f"the measure reflects the student more than the institution. In the {INST['n_cells']} institution-by-wave cells with at least 40 respondents "
  f"({n0(INST['share_of_sample'])}% of the sample), students who named the same institution disagreed about whether it had a policy: in the median cell "
  f"{n0(INST['median_yes'])}% answered yes, {n0(INST['median_no'])}% no and {n0(INST['median_dk'])}% that they did not know, and only "
  f"{n0(INST['between_cell_variance_share'])}% of the variance in answering yes lay between cells. Among students of the same institution and wave, those who reported a "
  f"policy shared the concern more often by {ppb(ia['policy_yes'])}, p {pv(ia['policy_yes']['p'])}, and rejected it less often by "
  f"{n1(abs(ir['policy_yes']['b']))} points ({n1(abs(ir['policy_yes']['hi']))} to {n1(abs(ir['policy_yes']['lo']))}). The association is therefore largely one between "
  f"students’ knowledge or perception of a policy and their concern, not between institutions with and without policies. Third, it was only partly specific. In the "
  f"high-reliability group, students who reported a policy also shared the other nine concerns somewhat more often than students who reported none (by "
  f"{n1(PSP['1']['_other9']['diff'])} and {n1(PSP['2']['_other9']['diff'])} points on average, with confidence intervals that include zero); the difference for the concern about "
  f"misleading information was {n1(PSP['1']['Q22e']['diff'])} and {n1(PSP['2']['Q22e']['diff'])} points, which exceeded the average for the other nine by "
  f"{n1(PSP['1']['_additional']['diff'])} points ({n1(PSP['1']['_additional']['lo'])} to {n1(PSP['1']['_additional']['hi'])}) and {n1(PSP['2']['_additional']['diff'])} points "
  f"({n1(PSP['2']['_additional']['lo'])} to {n1(PSP['2']['_additional']['hi'])}).")
H('3.8 Surveys, language versions and countries', 2)
P(f"The two surveys gave very similar results. In the high-reliability group, the percentage sharing the concern differed between waves by "
  f"{n1(Dd['agree_among_trusting']['raw']['diff'])} points (95% CI {n1(Dd['agree_among_trusting']['raw']['lo'])} to {n1(Dd['agree_among_trusting']['raw']['hi'])}) without "
  f"adjustment and by {n1(Dd['agree_among_trusting']['adjusted']['diff'])} points ({n1(Dd['agree_among_trusting']['adjusted']['lo'])} to "
  f"{n1(Dd['agree_among_trusting']['adjusted']['hi'])}) after adjustment for country and student characteristics in the {D['n_countries']} countries with sufficient data in "
  f"both waves; the percentage rejecting it differed by {n1(Dd['reject_among_trusting']['adjusted']['diff'])} points ({n1(Dd['reject_among_trusting']['adjusted']['lo'])} to "
  f"{n1(Dd['reject_among_trusting']['adjusted']['hi'])}). Among all users, the adjusted percentage sharing the concern was {n1(abs(Dd['agree']['adjusted']['diff']))} points "
  f"lower in Wave 2 ({n1(Dd['agree']['adjusted']['lo'])} to {n1(Dd['agree']['adjusted']['hi'])}) and the percentage rejecting it {n1(Dd['reject']['adjusted']['diff'])} points "
  f"higher ({n1(Dd['reject']['adjusted']['lo'])} to {n1(Dd['reject']['adjusted']['hi'])}; Supplementary Table S14). There was no sign that the concern became more common "
  f"between the two academic years.")
lm = LMOD
P(f"The pattern held in the five larger language versions of the questionnaire, with marked differences in level (Figure 3; Supplementary Table S13). In each of them and in "
  f"both waves, more students in the high-reliability group rejected the concern than shared it; the percentage sharing it ranged from {n0(min(lv_ag))}% to "
  f"{n0(max(lv_ag))}% and the percentage rejecting it from {n0(min(lv_rj))}% to {n0(max(lv_rj))}%. Rejection was most frequent in the Arabic version "
  f"({n0(lv[('Arabic', '1')].reject)}% and {n0(lv[('Arabic', '2')].reject)}%) and, in Wave 2, the Turkish version ({n0(lv[('Turkish', '2')].reject)}%). The pattern did not "
  f"hold in the two smallest versions, Hebrew and Japanese, which together contributed {hj['1'].n} and {hj['2'].n} students to the high-reliability group: there, as many "
  f"shared the concern as rejected it in Wave 1 ({n0(hj['1'].agree)}% and {n0(hj['1'].reject)}%) and more shared it in Wave 2 ({n0(hj['2'].agree)}% against "
  f"{n0(hj['2'].reject)}%). The coefficient of perceived reliability in the mixed model was similar across the five larger versions (between {n2(max(lm[l]['zpr']['b'] for l in big5))} "
  f"and {n2(min(lm[l]['zpr']['b'] for l in big5))}), but the contrast between the high-reliability group and other students in sharing the concern was not: in the Spanish "
  f"version it was {n1(abs(LANG['Spanish']['1']['gap_agree']))} points in Wave 1 and {n1(abs(LANG['Spanish']['2']['gap_agree']))} points in Wave 2. We could not test "
  f"whether the items function equivalently across language versions, and differences between versions are confounded with differences between the countries in which "
  f"they were used.")
P(f"Countries differed in the size of the association but not in its direction (Supplementary Figure S2; Supplementary Table S15). In the {CO2['n']} countries with at "
  f"least 50 students in the high-reliability group, the rank correlation between the reliability scale and the concern was negative in every country (median "
  f"{p0(CO2['rho_median'])}, range {p0(CO2['rho_min'])} to {p0(CO2['rho_max'])}), and the high-reliability group rejected the concern more often than other students in every "
  f"country, by at least 10 points in {CO2['n_gap_reject_10']}. The difference in the percentage sharing the concern was negative in {CO2['n_gap_agree_negative']} countries "
  f"(median {n0(CO2['gap_agree_median'])} points, range {n0(CO2['gap_agree_min'])} to {signed0(CO2['gap_agree_max'])}) and smaller than 7.5 points in "
  f"{CO2['n_gap_agree_small']}, among them {_lst(small_gap[:5])}. Fewer than half of the high-reliability group shared the concern in every one of these countries, but this "
  f"is of limited significance, because in {CO2['n_agree_o_below50']} of them fewer than half of the other students shared it either. In {CO2['n_more_agree_than_reject']} "
  f"countries more students in the high-reliability group shared the concern than rejected it ({_lst(more_agree)}). Country percentages were moderately stable across "
  f"waves (Spearman’s ρ = {p0(E['stability_rho'])} for the {E['stability_n']} countries with at least 30 students in the high-reliability group in each wave). With numbers of "
  f"this size and convenience samples, differences between individual countries should not be interpreted.")
H('3.9 Pre-registered person-centred analysis', 2)
tgp = G['profile_within_group']['trusting']; gpe = G['group_within_profile']['Enthusiastic']; atp = G['agree_trusting_by_profile']
P(f"The registered specification, with profile-specific variances, did not meet the registered selection criteria for any number of profiles: the best log-likelihood was "
  f"reproduced by the required number of random starts only for two and three profiles, where classification quality (entropy) was below the registered threshold of .70, "
  f"and with seven profiles {100 * PRE['7']['share_minvar_lt02']:.0f}% of solutions contained a profile whose variance had collapsed onto identical responses (Supplementary "
  f"Table S24). In a revised model with profile-invariant variances, three profiles met every criterion for similarity across waves (adjusted Rand index = "
  f"{p0(SEL['3']['ari_w2'])}), but no number of profiles met all selection criteria, because the information criteria improved with every added profile; the choice of three "
  f"profiles was a judgement made with knowledge of the results. The three profiles were Enthusiastic ({size[iE]:.0f}%; highest use, perceived capability, trust and "
  f"satisfaction, and positive emotion), Moderate ({size[iM]:.0f}%; close to the sample mean) and Sceptical ({size[iS]:.0f}%; lowest use and ratings) users (Supplementary "
  f"Figure S4). The concern was shared by {lpa_agree[iE]:.0f}% of Enthusiastic, {lpa_agree[iM]:.0f}% of Moderate and {lpa_agree[iS]:.0f}% of Sceptical users.")
P(f"Of the five registered hypotheses, the first (several profiles) and the fourth (profile prevalence may shift between waves; it did not) raise no difficulty. The "
  f"second could not be tested as registered, because no profile combining calibrated trust with ethical-regulatory awareness met the selection criteria; the third was "
  f"partly supported, in that the Enthusiastic profile combined high trust with low limitation awareness; and the fifth was supported across waves but, by the registered "
  f"threshold, not across regions. These outcomes carry little weight, for two reasons. The typology was sensitive to specification: when the ethical-regulatory items were "
  f"entered as four separate indicators, agreement with the primary classification was low (adjusted Rand index = {p0(ROB['subscales']['ARI'])}). And the contrast between "
  f"profiles on the concern item restates the item-level association of Section 3.5: {tgp['Enthusiastic']:.0f}% of the high-reliability group were assigned to the "
  f"Enthusiastic profile, {gpe['trusting']:.0f}% of Enthusiastic users belonged to the high-reliability group, and within that group the concern was shared about equally "
  f"rarely by students assigned to the Enthusiastic and to the Moderate profile ({atp['Enthusiastic']['agree']:.0f}% and {atp['Moderate']['agree']:.0f}%; Supplementary Table "
  f"S17). The full report is in Supplementary Material 2.")

# =================================================================== 4 DISCUSSION
H('4 Discussion')
H('4.1 Main findings', 2)
P(f"In two international surveys conducted a year apart, about a quarter of the university students who used ChatGPT agreed both that it can provide reliable information "
  "and that they were satisfied with the accuracy of its information. Of these students, somewhat more than a quarter shared the concern that ChatGPT might mislead with "
  "inaccurate information, somewhat more than a quarter were neutral and about 45% rejected it. Among students who doubted the reliability or accuracy of ChatGPT’s "
  "information, two thirds shared the concern. The result was nearly the same in the two surveys, under alternative definitions of the groups and in the five larger "
  "language versions of the questionnaire. The direction of the association was the same in every country with sufficient data, although in "
  f"{CO2['n_more_agree_than_reject']} of the {CO2['n']} countries students with high reliability ratings shared the concern more often than they rejected it.")
P(f"Three qualifications are needed to read this result correctly. First, it is a moderate association and not a dichotomy. The latent correlation between the reliability "
  f"rating and the concern was {p0(POLY['2']['Q19e']['rho'])} to {p0(POLY['1']['Q19e']['rho'])}, and the percentages follow from that correlation and the marginal distributions. A substantial minority of students, "
  "about one in eight of all users, agreed both that ChatGPT can provide reliable information and that it might mislead, so respondents did not treat the two statements as "
  "opposites, although their wording is close to opposite. What the joint distribution adds to the marginal figures is that the students who rate the information as "
  "reliable and the students who think it might mislead are, to a considerable degree, different students. The marginal figures alone, in which about four in ten students "
  "agree with each statement, could be read as a balanced view held by the typical student.")
P("Second, the item records a stated concern. Students who reject it may believe that ChatGPT does not make consequential mistakes; they may know that it can be wrong and "
  "not regard this as a matter for concern, for instance because they believe they would notice; or they may be reacting to the word “mislead”, or to the block of ethical "
  "concerns in which the item appears. The surveys cannot separate these readings. They also contain no measure of what students do with ChatGPT’s output. The result "
  "therefore does not show that students with high reliability ratings fail to check output, or that their trust is inappropriate. It shows that among these students "
  "acknowledging the possibility of being misled is the less common response, which is relevant to education because guidance on generative AI assumes that this "
  "possibility is kept in view (Miao and Holmes, 2023).")
P("Third, the lower concern of students with high reliability ratings was both general and specific. They rejected most of the other nine concerns, including cheating, "
  "plagiarism and privacy, more often than other students, and they used the neutral option less. The difference was about three times as large for the concern about "
  "misleading information, and it remained when students’ other concerns were held constant. An account in terms of a generally favourable attitude to ChatGPT explains part "
  "of the pattern, and so does response style: the association was weaker among respondents who seldom used the end-points of the scale. Neither explains all of it.")
H('4.2 Use of ChatGPT', 2)
P("It is sometimes expected that students learn the limits of a tool by using it. In these data, students who used ChatGPT more intensively were on the whole slightly less "
  "concerned about being misled, and they rated its information as more reliable. With reliability ratings held constant, intensity of use was unrelated to the concern on "
  "average; within the high-reliability group it was weakly positive, within the low-reliability group negative, and it depended on the kind of use, with slightly more "
  "concern among students who used ChatGPT for proofreading and for coding, tasks in which errors may be easier to notice. All of these associations were small. Because the "
  "data are cross-sectional, they say nothing about what happens to a student’s concern as her use increases: students who distrust the tool may use it less, and those who "
  "use it more may come to rate it more highly or may have chosen to use it because they did. The supportable conclusion is a negative one. The surveys give no indication "
  "that concern about being misled is higher among students with more experience of ChatGPT, and the comparison of the two survey years gives none either.")
H('4.3 Reported institutional policy and study level', 2)
P("Students who reported that their institution had a policy or code of ethics on ChatGPT shared the concern more often, by eight to eleven percentage points within the "
  "high-reliability group. The association was present within countries and, less precisely, among students who named the same institution. It should not be read as an "
  "effect of institutional policy. Students of the same institution gave different answers about whether a policy existed, so the measure mainly records what a student "
  "knows or believes about the institution. Students who report a policy may be those who attend more closely to information about generative AI, including information "
  "about its errors; consistent with this, they also shared other concerns somewhat more often, and only about half of the difference was specific to the concern about "
  "misleading information. Whether communicating a policy changes students’ views cannot be learned from these data. They do show that awareness of institutional policy is "
  "limited, since half of the respondents did not know whether their institution had one, and that students who are aware of a policy differ from other students in their "
  "concerns. Master’s students shared the concern more often than Bachelor students, which may reflect more experience in evaluating sources, more demanding uses of the "
  "tool or differences in who continues to postgraduate study.")
H('4.4 Differences between language versions and countries', 2)
P("The direction of the association was the same in every country examined, but its size was not, and the level of concern differed greatly between language versions and "
  "countries. In the Arabic version, and in the larger of the two Turkish samples, about two thirds of students with high reliability ratings rejected the concern; in the small Hebrew "
  "and Japanese samples the concern was widely shared, in the second survey also by students with high reliability ratings. Such differences may reflect public debate about AI, institutional guidance, the language in which students "
  "use the tool and its performance in that language, the translation of the items, national response styles or the composition of the convenience samples. They cannot be "
  "attributed to any of these here. For the same reason the pooled percentages should not be read as estimates for students worldwide: they describe samples in which ten "
  "countries supply almost half of the respondents.")
H('4.5 The registered analysis and the role of item content', 2)
P("The registered latent profile analysis failed its own criteria, and the revised typology depended on choices made after the results were known. Its central contrast, "
  "that the most engaged profile was the least concerned about being misled, proved to rest on three items about the reliability, quality and accuracy of information that "
  "sit inside the composites of perceived capability and of trust and satisfaction. We draw a methodological point from this. When composites of attitudes to a technology "
  "contain items that are near-opposites of an outcome item, regressions and typologies will report that engagement goes with less wariness, and the result will mainly "
  "reflect item content. Examining item-level associations before interpreting composites or profiles guards against this.")
H('4.6 Limitations', 2)
P("The first limitation concerns measurement. The concern was measured with one agreement item in a block on ethical and other concerns, and the reliability ratings with "
  "two or three items. Single items are unreliable, the neutral option may have been chosen by respondents with no view, and the two sets of items are close to opposite in "
  "content, so part of their association is semantic. The items measure neither knowledge that ChatGPT can be wrong, nor reliance, nor verification; whether trust is "
  "appropriate could be assessed only by comparing it with the accuracy of the tool on students’ own tasks. All measures are self-reports from one questionnaire, and "
  "response styles affected the results: acquiescence raises the percentage sharing the concern, extreme responding raises the percentage rejecting it, and the available "
  "indices of style are imperfect.")
P("The second concerns the samples. Students were recruited by convenience through a network of university partners, countries contributed very different numbers of "
  "respondents, two fifths of the countries contributed fewer than 30, and three clusters showed signs of poor data quality. The percentages are not estimates for any defined "
  "population. The two waves share a recruitment network and many institutions, so their agreement shows stability and not independent replication. The questionnaire was "
  "administered in seven language versions whose equivalence could not be tested, and differences between versions cannot be separated from differences between countries.")
P("The third concerns inference. The data are cross-sectional, so nothing can be concluded about the effects of use, of institutional policy or of study level, or about "
  "change within students. Institutional policy was reported by students and was not verified. The surveys concern ChatGPT, whose models changed between the waves, and the "
  "results may not hold for other tools or later versions. Finally, the analyses were not pre-registered. They were specified after the registered analysis had been found "
  "unsuitable and after both waves had been examined, and some were added in response to criticism of an earlier draft. We have tried to limit the consequences by reporting "
  "every result for both waves, by adjusting for multiple comparisons where many predictors were examined and by reporting analyses that weaken our initial reading as "
  "well as those that support it, but a confirmatory test requires new data, with multi-item measures of awareness of fallibility and with observed verification behaviour.")
H('4.7 Implications', 2)
P("For research, the results argue for reporting how ratings of generative AI and concerns about it are combined, and not only their separate distributions; for analysing "
  "both ends of agreement scales, since the two ends gave different answers here; and for checking item content before composites are related to one another. For teaching "
  "and institutional practice, the results are descriptive and support only cautious suggestions. Students who rate ChatGPT’s information as reliable are a large group, and "
  "among them acknowledging that it might mislead was the less common response in every larger language version examined. Whether this matters for what they do, and "
  "whether instruction that makes the errors of generative AI visible changes it, are questions for studies that observe behaviour; interventions that require users to "
  "evaluate output before accepting it have reduced over-reliance in decision tasks (Buçinca et al., 2021), and the development of evaluative judgement has been proposed as "
  "an educational response to generative AI (Bearman et al., 2024). That half of the students did not know whether their institution had a policy on ChatGPT is a finding "
  "institutions can act on irrespective of its relation to students’ concerns.")
H('4.8 Conclusion', 2)
P("In two international convenience samples of university students who used ChatGPT, those who rated its information as reliable and accurate more often rejected "
  f"({n0(rj['1'])}% and {n0(rj['2'])}%) than shared ({n0(ag['1'])}% and {n0(ag['2'])}%) the concern that it might mislead with inaccurate information. The association was moderate, "
  "partly an expression of a generally lower level of concern and of response style, negative in every country with sufficient data but variable in size, and not accompanied "
  "by greater concern among more intensive users. Students who reported an institutional policy were more concerned, though not only about accuracy. The findings describe what "
  "students say, not what they do, and not whether their ratings are justified. About a quarter of the students who used ChatGPT rated its information as reliable, and among them "
  "more rejected than shared the concern that it might mislead. Whether those ratings are justified, and whether these students check what they are told, can be answered only by "
  "studies that observe verification behaviour.")

# =================================================================== end matter
END = [
 ('Data availability statement', f"The datasets analysed for this study are openly available on Mendeley Data: Wave 1, https://doi.org/10.17632/ymg9nsn6kn.2; Wave 2, "
  f"https://doi.org/10.17632/nv2343nwsb.2. The OSF analysis plan is available at {OSF}. The analysis code, the dated analysis plans, the earlier versions "
  f"of the analysis and all result files are available at {GITHUB}."),
 ('Ethics statement', "Ethical approval was not required for the present study in accordance with the local legislation and institutional requirements, because it is a "
  "secondary analysis of openly available, fully anonymised survey data; no new data were collected and no participants were contacted. The original surveys obtained ethical "
  "approval and informed consent from all participants, as described by Ravšelj et al. (2025a)."),
 ('Author contributions', "TM: Conceptualization, Investigation, Writing – review & editing. S-AS-Z: Conceptualization, Methodology, Software, Formal analysis, Data curation, Visualization, Writing – "
  "original draft, Writing – review & editing. XZ: Conceptualization, Supervision, Validation, Project administration, Writing – review & editing. SAS: Data curation, Validation, Writing – review & editing. MSZ: Data curation, Validation, Writing – review & editing. All authors "
  "read and approved the submitted version."),
 ('Funding', "The author(s) declare that no financial support was received for the research and/or publication of this article."),
 ('Acknowledgments', "We thank the teams behind the Global ChatGPT Student Survey for making both datasets openly available, and the students who took part."),
 ('Conflict of interest', "The authors declare that the research was conducted in the absence of any commercial or financial relationships that could be construed as a "
  "potential conflict of interest."),
 ('Supplementary material', "The Supplementary Material for this article consists of two files. Supplementary Material 1 contains Supplementary Tables S1 to S17 and "
  "Supplementary Figures S1 and S2 for the analyses reported here. Supplementary Material 2 is the full report of the pre-registered person-centred analysis and of all "
  "deviations from the registration (Supplementary Tables S18 to S40 and Supplementary Figures S3 to S5)."),
]

CAPTIONS = [
 "**Figure 1.** Responses to the statement “ChatGPT might mislead with inaccurate information” among all users and by rating of the reliability of ChatGPT’s information, in "
 "each survey. High perceived reliability: agreed both that ChatGPT can provide reliable information and that they were satisfied with the accuracy of its information; low "
 "perceived reliability: disagreed with at least one of the two statements; all others are intermediate. Bars are centred on the neutral option; numbers are percentages "
 "(labels below 6% omitted).",
 "**Figure 2.** Differences between the high-reliability group and all other students on each of ten concerns about ChatGPT, in each survey: difference in the percentage "
 "sharing the concern (left) and in the percentage rejecting it (right), in percentage points, with 95% confidence intervals based on standard errors clustered by country. "
 "Concerns are ordered by the difference in the percentage sharing the concern, averaged over the two surveys.",
 "**Figure 3.** Students in the high-reliability group who shared and who rejected the concern that ChatGPT might mislead with inaccurate information, by language version "
 "of the questionnaire and survey, with 95% Wilson confidence intervals. n = number of students in the high-reliability group. The Hebrew and Japanese versions are "
 "combined because of their small numbers.",
]

# =================================================================== tables
def add_tables(Dc):
    t = OLD['manuscript'][0]; rows = [list(r) for r in t['rows']]
    tot = {l: sum(X['lang_n'][l].values()) for l in X['lang_n']}; nw = {w: sum(X['lang_n'][l][w] for l in X['lang_n']) for w in W}
    rows.append(['§Language version of the questionnaire (%)'])
    for l in ['English', 'Spanish', 'Arabic', 'Italian', 'Turkish', 'Japanese', 'Hebrew']:
        rows.append(['   ' + l, n1(100 * X['lang_n'][l]['1'] / nw['1']), n1(100 * X['lang_n'][l]['2'] / nw['2']), n1(100 * tot[l] / sum(tot.values()))])
    table(Dc, '**Table 1.** Characteristics of the analytic sample (ChatGPT users with complete data on the registered indicators).', t['header'], rows,
          note=t['note'].replace('*Note.* ', ''), widths=t['widths'], size=8.5)
    # Table 2
    page_break(Dc); rows = []
    for q, lab_ in [('Q22e', '“ChatGPT might … mislead with inaccurate information.”'), ('Q19e', '“ChatGPT can … provide reliable information.”'),
                    ('Q24f', '“I am satisfied with the quality of information provided by ChatGPT.”'), ('Q24g', '“I am satisfied with the accuracy of the information provided by ChatGPT.”')]:
        rows.append(['§' + lab_])
        for w in W:
            x = DIST[q][w]; rows.append([f'   Wave {w} (n = {comma(x["n"])})'] + [n1(v) for v in x['pct']] + [pci_s(x['agree']), f"{x['mean']:.2f} ({x['sd']:.2f})"])
    table(Dc, '**Table 2.** Responses to the four focal statements, by survey (%).', ['Statement and survey', 'Strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree', 'Agree or strongly agree [95% CI]', 'M (SD)'],
          rows, note='Analytic sample. Confidence intervals are based on standard errors clustered by country of study. M (SD) on the 1–5 scale.', widths=[3.9, 1.6, 1.6, 1.4, 1.3, 1.6, 3.1, 1.9], size=8.5)
    # Table 3
    rows = []
    for w in W:
        rows.append([f'§Wave {w} ({"2023–2024" if w == "1" else "2024–2025"})'])
        for g_, lab_ in GLAB:
            x = J[w][g_]; rows.append(['   ' + lab_, comma(x['n']), n1(GR[w][g_]['pct']), pci_s(x['agree']), pci_s(x['neutral']), pci_s(x['disagree']), f"{x['mean']:.2f}"])
        x = DIST['Q22e'][w]; rows.append(['   All users', comma(x['n']), '100.0', pci_s(x['agree']), pci_s(x['neutral']), pci_s(x['disagree']), f"{x['mean']:.2f}"])
    table(Dc, '**Table 3.** The concern that ChatGPT might mislead with inaccurate information, by rating of the reliability of its information and survey (% [95% CI]).',
          ['Group', 'n', '% of users', 'Share the concern (agree or strongly agree)', 'Neutral', 'Reject the concern (disagree or strongly disagree)', 'M'], rows,
          note='High perceived reliability: agreed or strongly agreed both that ChatGPT can provide reliable information and that they were satisfied with the accuracy of its information; low '
               'perceived reliability: disagreed or strongly disagreed with at least one of the two statements; all others are intermediate. Group percentages are of users who answered both '
               f'statements (n = {comma(R["n"]["with_tg"]["1"])} and {comma(R["n"]["with_tg"]["2"])}). Confidence intervals are based on standard errors clustered by country. M = mean of the concern '
               'item on the 1–5 scale. The complete cross-tabulations are in Supplementary Table S2.',
          widths=[4.3, 1.2, 1.3, 3.0, 2.7, 3.0, 1.0], size=8.5)
    # Table 4 robustness
    page_break(Dc); rows = []
    order = [(F, kprim, 'Primary definition: agree with “reliable information” and “accuracy”'), (None, '§Alternative definitions of the high-reliability group', None),
             (F, 'Agree with Q19e, Q24f and Q24g', '   Agree with all three information statements'), (F, 'Mean of Q19e, Q24f, Q24g at least 4', '   Mean of the three information statements at least 4'),
             (F, 'Agree with Q19e only', '   Agree with “reliable information” only'), (F, 'Agree with Q24g only', '   Agree with “accuracy” only'),
             (F, 'Strongly agree with Q19e and Q24g', '   Strongly agree with both'), (None, '§Alternative samples (primary definition)', None),
             (F, 'Excluding straight-liners in the concerns block', '   Excluding same answer to all ten concerns'), (F, 'Excluding straight-liners in any of the three blocks', '   Excluding same answer to all items of any of three blocks'),
             (F2, 'Excluding country-wave clusters with inconsistent responses', '   Excluding three clusters flagged in data screening'),
             (F, 'Wave 2: used ChatGPT only', '   Used ChatGPT only (Wave 2)'), (F, 'Wave 2: also used other generative AI tools', '   Also used other generative AI tools (Wave 2)'),
             (F, 'All ChatGPT users who answered the three items', '   All users who answered the three items'),
             (F, 'Equal weight per country (countries with 30 or more trusting students; n = countries)', '   Equal weight per country (n = countries)'), (None, '§Response styles (primary definition)', None),
             (F, 'Lowest third of the agreement index', '   Agreement index: lowest third'), (F, 'Highest third of the agreement index', '   Agreement index: highest third'),
             (F2, 'Lowest third of extreme responding', '   Extreme responding: lowest third'), (F2, 'Highest third of extreme responding', '   Extreme responding: highest third'),
             (F2, 'Lowest third of midpoint responding', '   Midpoint responding: lowest third'), (F2, 'Highest third of midpoint responding', '   Midpoint responding: highest third')]
    for src, k, lab_ in order:
        if lab_ is None: rows.append([k]); continue
        r = [lab_]
        for w in W:
            x = src[k][w]; r += ['—', '—', '—', '—'] if x is None else [comma(x['n']), n1(x['agree']), n1(x['neutral']), n1(x['reject'])]
        rows.append(r)
    table(Dc, '**Table 4.** Students in the high-reliability group who shared, were neutral about and rejected the concern that ChatGPT might mislead, under alternative definitions, in alternative samples and by response style (%).',
          ['Definition or sample', 'Wave 1: n', 'Share', 'Neutral', 'Reject', 'Wave 2: n', 'Share', 'Neutral', 'Reject'], rows,
          note='n = number of students in the high-reliability group under the definition (for the equal-weight analysis, number of countries with at least 30 such students; the entries are means '
               'of the country percentages). The three information statements are “ChatGPT can provide reliable information”, “satisfied with the quality of information” and “satisfied with '
               'the accuracy of the information”. The agreement index is the mean agreement with twelve statements unrelated to ChatGPT; extreme and midpoint responding are the proportions of '
               'end-point and midpoint answers to 29 items unrelated to ChatGPT; thirds are of all users within wave. The flagged clusters are described in Supplementary Table S16; language '
               'versions are shown in Figure 3 and Supplementary Table S13.', widths=[6.0, 1.3, 1.2, 1.3, 1.2, 1.3, 1.2, 1.3, 1.2], size=8)
    # Table 5 mixed models
    page_break(Dc); rows = []
    def cellb(m, k): return f"{n2(m[k]['b'])} [{n2(m[k]['lo'])}, {n2(m[k]['hi'])}]" if k in m else '—'
    cols = [mdl('w1', 'b'), mdl('w1', 'c'), mdl('w2', 'b'), mdl('w2', 'c')]
    for k in ['zpr', 'zuse', 'zcap_o', 'zsat_g', 'zcon_o', 'ars_z']: rows.append([LABELS[k]] + [cellb(m, k) for m in cols])
    rows.append(['§Student characteristics and reported policy'])
    for k in COVS: rows.append(['   ' + LABELS[k]] + [cellb(m, k) for m in cols])
    rows.append(['§Model summary'])
    rows.append(['   n (countries)'] + [f"{comma(m['_']['n'])} ({m['_']['n_groups']})" for m in cols])
    rows.append(['   Residual intraclass correlation (country)'] + [p0(m['_']['icc'], 3) for m in cols])
    rows.append(['   Variance explained by the predictors'] + [p0(m['_']['r2_marginal'], 3) for m in cols])
    table(Dc, '**Table 5.** Linear mixed models of the concern that ChatGPT might mislead with inaccurate information among all users, by survey (B [95% CI]).',
          ['Predictor', 'Wave 1: Model 2', 'Wave 1: Model 3', 'Wave 2: Model 2', 'Wave 2: Model 3'], rows,
          note='Outcome and the first six predictors are standardised within wave, so their coefficients are in standard-deviation units; coefficients of categorical characteristics are '
               'differences in standard deviations of the outcome. Random intercept for country of study; restricted maximum likelihood; confidence intervals from cluster-robust standard '
               'errors by country. Model 1 (without the characteristics) and pooled models are in Supplementary Table S6. Variance explained by the predictors is the variance of the fixed '
               'part as a share of total variance.',
          widths=[6.2, 2.9, 2.9, 2.9, 2.9], size=8)
    # Table 6 logistic models within the high-reliability group
    page_break(Dc); rows = []
    def cello(m, k): return f"{m[k]['OR']:.2f} [{m[k]['lo']:.2f}, {m[k]['hi']:.2f}]" if k in m else '—'
    def mk(H_, k): return ('\u00a0†' if H_[k]['consistent'] else '') + ('‡' if H_[k]['consistent_cluster'] else '')
    def ph(H_, k): return pv(H_[k]['p_holm'], eq=False).replace('< ', '<\u00a0') + mk(H_, k)
    def row(k, lab_): return [lab_, cello(ca['w1'], k), cello(ca['w2'], k), cello(ca['pooled'], k), ph(HA, k), cello(cr['pooled'], k), ph(HRj, k)]
    for k in ['zpr', 'zuse', 'zcap_o', 'zsat_g', 'ars_z']: rows.append(row(k, LABELS[k] + ' (per SD)'))
    rows.append(['§Student characteristics and reported policy'])
    for k in COVS: rows.append(row(k, '   ' + LABELS[k]))
    rows.append(['§World region'])
    for k in [r_ for r_ in REG if r_ != 'r_other']: rows.append(row(k, '   ' + LABELS[k]))
    rows.append(['§Survey']); rows.append(['   ' + LABELS['w2'], '—', '—', cello(ca['pooled'], 'w2'), '—', cello(cr['pooled'], 'w2'), '—'])
    rows.append(['§Model summary'])
    rows.append(['   n (countries)'] + [f"{comma(m['_']['n'])} ({m['_']['n_groups']})" for m in [ca['w1'], ca['w2'], ca['pooled']]] + ['', f"{comma(cr['pooled']['_']['n'])} ({cr['pooled']['_']['n_groups']})", ''])
    rows.append(['   Country standard deviation (log-odds)'] + [f"{m['_']['sigma_u']:.2f}" for m in [ca['w1'], ca['w2'], ca['pooled']]] + ['', f"{cr['pooled']['_']['sigma_u']:.2f}", ''])
    table(Dc, '**Table 6.** Logistic mixed models within the high-reliability group: sharing and rejecting the concern that ChatGPT might mislead with inaccurate information (odds ratio [95% CI]).',
          ['Predictor', 'Share: Wave 1', 'Share: Wave 2', 'Share: pooled', 'Holm p', 'Reject: pooled', 'Holm p'], rows,
          note='Students in the high-reliability group with an identified country and complete covariates. Random intercept for country of study; maximum likelihood with adaptive Gauss–Hermite '
               'quadrature. Share = agree or strongly agree (versus neutral or disagree); reject = disagree or strongly disagree (versus neutral or agree). Holm p = p-value of the pooled model '
               f'adjusted for the {HOLM["n_tests"]} predictors of each outcome by Holm’s method. † Consistency rule met: Holm-adjusted p < .05 in the pooled model and the same sign in both waves. '
               '‡ Rule also met with ordinary logistic regression and country-clustered standard errors. The models include an indicator for North America and Oceania, which contributed '
               f'{C["n"]["region_n"]["r_other"]["1"]} and {C["n"]["region_n"]["r_other"]["2"]} students and is not shown. Models by wave for rejecting the concern and cluster-robust estimates are in '
               'Supplementary Table S9.', widths=[4.9, 2.45, 2.45, 2.45, 1.65, 2.45, 1.65], size=7.5)

# =================================================================== build
def build():
    Dc = new_doc(line_numbers=True, double=False)
    Dc.styles['Normal'].paragraph_format.line_spacing = 1.5
    para(Dc, f'**{TITLE}**', indent=False, size=14, space_after=10)
    para(Dc, AUTHORS, indent=False, space_after=8)
    for a in AFFIL: para(Dc, a, indent=False, space_after=2)
    para(Dc, CORR, indent=False, space_after=8).paragraph_format.space_before = Pt(8)
    para(Dc, f'**Keywords:** {KEYWORDS}', indent=False, space_after=6)
    para(Dc, f'**Running title:** {RUNNING}', indent=False, space_after=6)
    body_words = sum(len(re.sub(r'[*^~]', '', t).split()) for k, t in BODY if k == 'p')
    para(Dc, f'**Article type:** Original Research. **Language style:** British English. **Word count:** {body_words:,} (main text, excluding abstract, section titles, tables, figure '
             f'captions, statements and references). **Abstract:** {len(ABSTRACT.split())} words. **Tables:** {N_TABLES}. **Figures:** {N_FIGURES}.', indent=False, space_after=10)
    heading(Dc, 'Abstract', 1); para(Dc, ABSTRACT, indent=False, space_after=8)
    first = True
    for k, t in BODY:
        if k.startswith('h'): heading(Dc, t, int(k[1])); first = True
        else: para(Dc, t, indent=not first, space_after=4); first = False
    for h_, t in END:
        heading(Dc, h_, 1); para(Dc, t, indent=False, space_after=4)
    text = ABSTRACT + '\n' + '\n'.join(t for _, t in BODY) + '\n' + '\n'.join(t for _, t in END) + '\n' + '\n'.join(CAPTIONS)
    heading(Dc, 'References', 1)
    refs = refs3.reflist(text)
    for r in refs: ref_para(Dc, r)
    page_break(Dc); heading(Dc, 'Tables', 1); add_tables(Dc)
    page_break(Dc); heading(Dc, 'Figure captions', 1)
    for c in CAPTIONS: para(Dc, c, indent=False, space_after=8)
    Dc.save(f'{OUTD}/Manuscript.docx')
    miss = refs3.check(text)
    print('saved manuscript | body words', body_words, '| abstract', len(ABSTRACT.split()), '| refs', len(refs), '| unmatched citations:', miss)
    return text, refs

if __name__ == '__main__':
    build()
