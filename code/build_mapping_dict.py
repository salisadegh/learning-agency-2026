"""
Build the Variable Mapping Dictionary (Excel workbook) for the
AI-Mediated Learning Agency project.

Maps every survey item from the Global ChatGPT Student Survey
to its construct, response scale, harmonised name, reverse-coding
decision, and inclusion status in the primary analysis.

Wave 1 (Early, n=23,218) and Wave 2 (Evolving, n=22,963) share
nearly identical structure. The one structural deviation is Q13:
- Wave 1: Q13 single Yes/No (used ChatGPT?)
- Wave 2: Q13a-f multi-select (which AI tools used?), Q13a == 1 means ChatGPT user.
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ---------- styling ----------
HEADER_FILL = PatternFill('solid', start_color='1F3864')
HEADER_FONT = Font(name='Calibri', size=11, bold=True, color='FFFFFF')
SUBHEAD_FILL = PatternFill('solid', start_color='B4C7E7')
SUBHEAD_FONT = Font(name='Calibri', size=11, bold=True, color='000000')
BODY_FONT   = Font(name='Calibri', size=10)
NOTE_FONT   = Font(name='Calibri', size=10, italic=True, color='595959')

THIN = Side(border_style='thin', color='BFBFBF')
BORDER = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)

CENTER = Alignment(horizontal='center', vertical='center', wrap_text=True)
LEFT   = Alignment(horizontal='left',   vertical='center', wrap_text=True)
TOP    = Alignment(horizontal='left',   vertical='top',    wrap_text=True)

# Construct colour bands for the item-mapping sheet (very light pastel)
CONSTRUCT_COLORS = {
    'Sociodemographic':            'F2F2F2',
    'Gating':                      'FFE699',
    'AI Use Intensity':            'D9E1F2',
    'Perceived AI Capability':     'C6E0B4',
    'Trust / Trust Calibration':   'BDD7EE',
    'Ethical-Regulatory Awareness':'F4B084',
    'Positive Emotional Response': 'FFD966',
    'Negative Emotional Response': 'F8CBAD',
    'Perceived Study Outcomes':    'B4A7D6',
    'Skills Development':          'A9D08E',
    'Attitude / Engagement':       'FFE699',
    'Labour Market':               'CCCCCC',
    'Personal/Contextual':         'EDEDED',
    'Big Five (Covariate)':        'E2EFDA',
    'Excluded':                    'F2F2F2',
}

def style_header_row(ws, row, ncols):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = CENTER
        cell.border = BORDER

def style_body_row(ws, row, ncols, fill_color=None, italic=False):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = NOTE_FONT if italic else BODY_FONT
        cell.alignment = TOP
        cell.border = BORDER
        if fill_color:
            cell.fill = PatternFill('solid', start_color=fill_color)

def autosize(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

# ============================================================
# Build the workbook
# ============================================================
wb = Workbook()

# -------------------------------------------------
# SHEET 1: Overview
# -------------------------------------------------
ws = wb.active
ws.title = 'Overview'

ws['A1'] = 'Variable Mapping Dictionary'
ws['A1'].font = Font(name='Calibri', size=16, bold=True, color='1F3864')
ws.merge_cells('A1:E1')

ws['A2'] = ('AI-Mediated Learning Agency in Higher Education — Pre-registered '
            'secondary analysis of two global ChatGPT student surveys.')
ws['A2'].font = Font(name='Calibri', size=11, italic=True, color='404040')
ws['A2'].alignment = LEFT
ws.merge_cells('A2:E2')

ws['A4'] = 'Datasets covered'
ws['A4'].font = Font(name='Calibri', size=12, bold=True)

overview_rows = [
    ['Wave', 'Mendeley DOI', 'N respondents', 'N countries', 'Period of collection'],
    ['Wave 1 — Early adoption',    '10.17632/ymg9nsn6kn', '23,218', '109', 'Oct 2023 – Feb 2024'],
    ['Wave 2 — Evolving adoption', '10.17632/nv2343nwsb', '22,963', '120', 'Oct 2024 – Feb 2025'],
]
for r, row in enumerate(overview_rows, start=5):
    for c, v in enumerate(row, start=1):
        cell = ws.cell(row=r, column=c, value=v)
        cell.alignment = LEFT
        cell.border = BORDER
        if r == 5:
            cell.fill = SUBHEAD_FILL
            cell.font = SUBHEAD_FONT
        else:
            cell.font = BODY_FONT

ws['A9'] = 'Construct framework'
ws['A9'].font = Font(name='Calibri', size=12, bold=True)

construct_rows = [
    ['Construct', 'Items (Q-numbers)', 'Items (n)', 'Role in model'],
    ['AI Use Intensity', 'Q14, Q15, Q18a–l', '14', 'Exposure / adoption'],
    ['Perceived AI Capability', 'Q19a–j', '10', 'Cognitive utility'],
    ['Trust / Trust Calibration',
     'Q24a, Q24d, Q24e, Q24f, Q24g (positive trust); Q22e (limitation awareness, kept separate)',
     '6', 'Social-psychological trust'],
    ['Ethical-Regulatory Awareness',
     'Q21a–d, Q22a–d, Q22f, Q22h, Q22j, Q23a–d',
     '15', 'Ethical orientation'],
    ['Positive Emotional Response',
     'Q32b (hopeful), Q32e (calm), Q32g (relieved), Q32h (happy), Q32i (proud), Q32l (curious), Q32m (excited)',
     '7', 'Affective valence (+)'],
    ['Negative Emotional Response',
     'Q32a (bored), Q32c (sad), Q32d (ashamed), Q32f (angry), Q32j (anxious), Q32n (confused), Q32o (frustrated)',
     '7', 'Affective valence (–)'],
    ['Perceived Study Outcomes',
     'Q26a–j, Q27a–i (excluding Q27j employability)',
     '19', 'Educational outcome'],
    ['Skills Development',
     'Q27j (employability), Q28a–i, Q29a–i',
     '19', 'Developmental outcome'],
    ['Attitude / Engagement',
     'Q16, Q25a (control), Q25b (interesting), Q25c (important), Q25d (helps everyday life)',
     '5', 'Auxiliary attitudinal'],
    ['Labour Market (auxiliary)',
     'Q30a–l, Q31a–d',
     '16', 'Auxiliary outcome'],
    ['Sociodemographic predictors',
     'Q1, Q2, Q3, Q4, Q6, Q7, Q8, Q9, Q10, Q11, Q12',
     '11', 'Predictor'],
    ['Personal context / covariates',
     'Q33, Q34, Q35a–n, Q36, Q37, Q38, Q39',
     '20', 'Predictor / covariate'],
    ['Big Five personality (covariate)',
     'Q40a–o (BFI-2-S item set, 5 traits × 3 items)',
     '15', 'Covariate / robustness'],
    ['Excluded from main analysis',
     'Q5 (institution name), Q13f_text (free text), source (language)',
     '3', 'Identifier / language'],
]
for r, row in enumerate(construct_rows, start=10):
    for c, v in enumerate(row, start=1):
        cell = ws.cell(row=r, column=c, value=v)
        cell.alignment = TOP
        cell.border = BORDER
        if r == 10:
            cell.fill = SUBHEAD_FILL
            cell.font = SUBHEAD_FONT
        else:
            cell.font = BODY_FONT

# Notes block
note_row = 10 + len(construct_rows) + 1
ws.cell(row=note_row, column=1, value='Notes').font = Font(name='Calibri', size=12, bold=True)
notes = [
    '1. The AI-Mediated Learning Agency construct is built as a composite of: AI Use Intensity (use breadth, not raw frequency), '
    'Perceived AI Capability, Calibrated Trust (positive trust × limitation awareness), Ethical-Regulatory Awareness, Positive Emotional '
    'Response (positive minus negative), Perceived Study Outcomes, and Skills Development. Negative-valence items are NOT reverse-coded '
    'into trust; they enter as a separate Negative Affect dimension to avoid conflating valence with construct content.',
    '2. The Latent Profile Analysis indicators are construct scores (8 indicators), not raw items.',
    '3. Q22e (mislead with inaccurate information) is theoretically dual-purpose: it indexes ethical concern AND limitation awareness. '
    'It enters Ethical-Regulatory Awareness; for trust-calibration analysis, an interaction Trust × Q22e is computed separately.',
    '4. Wave 1 vs Wave 2 — the only structural difference is Q13. Wave 1 has a single binary item; Wave 2 has Q13a–f (multi-select) plus '
    'Q13f_text. The harmonised user-gating variable is: chatgpt_user = 1 if (Wave1.Q13 == 1) OR (Wave2.Q13a == 1). The richer Wave 2 '
    'multi-AI use information is used in exploratory analyses only.',
    '5. The Big Five items (Q40) follow the BFI-2-S short form and are used as personality covariates in robustness checks. They are NOT '
    'profile indicators — including personality among LPA indicators would conflate trait variance with state-like AI-use patterns.',
    '6. Items entering construct scores are first reversed where indicated, then standardised within wave (z-scores) before averaging or '
    'before entering measurement models. This protects against artefactual cross-wave mean differences arising from translation effects.',
]
for i, n in enumerate(notes, start=note_row + 1):
    cell = ws.cell(row=i, column=1, value=n)
    cell.font = NOTE_FONT
    cell.alignment = TOP
    ws.row_dimensions[i].height = 45
    ws.merge_cells(start_row=i, end_row=i, start_column=1, end_column=5)

autosize(ws, [42, 60, 12, 30, 25])

# -------------------------------------------------
# SHEET 2: Item-by-Item Mapping
# -------------------------------------------------
ws2 = wb.create_sheet('Item Mapping')

# Header
header = [
    'Item',                       # original Q-number
    'Section',                    # questionnaire section
    'Item wording (English)',     # full text
    'Construct',                  # theoretical construct
    'Subscale / sub-construct',
    'Wave 1 var',
    'Wave 2 var',
    'Harmonised name',
    'Response scale',
    'Coding direction',
    'Reverse for construct?',
    'Includes in main LPA?',
    'Notes',
]
for c, h in enumerate(header, start=1):
    cell = ws2.cell(row=1, column=c, value=h)
ws2.row_dimensions[1].height = 32
style_header_row(ws2, 1, len(header))

# All items in order of the questionnaire
ITEMS = [
    # ------- SECTION 1: Sociodemographic --------
    ('Q1', '1. Sociodemographic', 'What is your citizenship?', 'Sociodemographic',
     '', 'Q1', 'Q1', 'citizenship', '197 countries (string)', 'Categorical', 'No', 'Predictor',
     'Recoded into 7-region UN scheme (Africa, Americas, Asia, Europe, Oceania, MENA, Other) and into 3 broad bands (HIC, MIC, LIC) using World Bank classification at survey midpoint.'),
    ('Q2', '1. Sociodemographic', 'What is your gender?', 'Sociodemographic',
     '', 'Q2', 'Q2', 'gender', '1=Male; 2=Female; 3=Other; 4=Prefer not to say', 'Categorical', 'No', 'Predictor',
     'Reported as 4-category for descriptives; collapsed to Male/Female/Other-or-PNTS for LPA predictor models. Cells <30 by region pooled.'),
    ('Q3', '1. Sociodemographic', 'How old are you (in years)?', 'Sociodemographic',
     '', 'Q3', 'Q3', 'age_years', 'Numeric, 18–100', 'Numeric', 'No', 'Predictor',
     'Recoded into bands 18–21, 22–25, 26–30, 31–40, 41+ for descriptives; kept continuous (centred) for regression.'),
    ('Q4', '1. Sociodemographic', 'In which country are you studying this semester?', 'Sociodemographic',
     '', 'Q4', 'Q4', 'study_country', '197 countries (string)', 'Categorical', 'No', 'Predictor (multilevel grouping)',
     'Used as the level-2 grouping variable in multilevel multinomial regression. Countries with n<30 in either wave pooled to "Other-region" stratum for sensitivity analysis.'),
    ('Q5', '1. Sociodemographic', 'Name of the institution where you are studying.', 'Excluded',
     '', 'Q5', 'Q5', 'institution_name', 'Free text', '—', 'No', 'Excluded',
     'Free-text identifier; excluded from quantitative analysis to protect institutional identifiability.'),
    ('Q6', '1. Sociodemographic', 'Is your institution publicly/government funded?', 'Sociodemographic',
     '', 'Q6', 'Q6', 'public_inst', '1=Yes; 2=No', 'Categorical', 'No', 'Predictor',
     'Recoded 1=Public, 0=Private.'),
    ('Q7', '1. Sociodemographic', 'Student status', 'Sociodemographic',
     '', 'Q7', 'Q7', 'student_status', '1=Full-time; 2=Part-time', 'Categorical', 'No', 'Predictor',
     'Recoded 1=Full-time, 0=Part-time.'),
    ('Q8', '1. Sociodemographic', 'Level of study', 'Sociodemographic',
     '', 'Q8', 'Q8', 'study_level', '1=Bachelor; 2=Master; 3=Doctoral', 'Ordinal', 'No', 'Predictor',
     'Used as ordinal predictor; treated nominally if a clear non-monotonic profile difference appears.'),
    ('Q9', '1. Sociodemographic', 'First-year Bachelor?', 'Sociodemographic',
     '', 'Q9', 'Q9', 'first_year_ba', '1=Yes; 2=No', 'Categorical', 'No', 'Predictor (auxiliary)',
     'Used as covariate; expected to interact with study_level.'),
    ('Q10', '1. Sociodemographic', 'Main field of study', 'Sociodemographic',
     '', 'Q10', 'Q10', 'field_of_study', '1=Arts/Humanities; 2=Social Sciences; 3=Applied Sciences; 4=Natural/Life Sciences', 'Categorical', 'No', 'Predictor',
     'Profile-membership predictor.'),
    ('Q11', '1. Sociodemographic', 'Current learning mode', 'Sociodemographic',
     '', 'Q11', 'Q11', 'learning_mode', '1=Traditional; 2=Online; 3=Blended', 'Categorical', 'No', 'Predictor',
     'Profile-membership predictor.'),
    ('Q12', '1. Sociodemographic', 'Confidence in getting a job after studies', 'Personal/Contextual',
     'Career confidence', 'Q12', 'Q12', 'job_confidence', '1=Not at all confident → 5=Extremely confident', 'Ordinal', 'No', 'Predictor (auxiliary)',
     'Single-item career confidence; used as covariate in skills-development analyses.'),

    # ------- SECTION 2: Usage / Gating --------
    ('Q13 / Q13a', '2. Usage', 'Have you used ChatGPT (W1) / Which AI tools have you used (W2, multi-select; Q13a = ChatGPT)', 'Gating',
     'User gating', 'Q13', 'Q13a', 'chatgpt_user', '1=Yes (user); 0=No', 'Categorical', 'No', 'Sample-defining',
     'Critical harmonisation. Wave 1: chatgpt_user = (Q13==1). Wave 2: chatgpt_user = (Q13a==1). Sample B is restricted to chatgpt_user==1.'),
    ('Q13b–f', '2. Usage', 'Other AI tools used (W2 only)', 'Excluded',
     'Auxiliary AI exposure', '—', 'Q13b, Q13c, Q13d, Q13e, Q13f, Q13f_text', 'other_ai_*',
     '0/1 multi-select (W2 only)', 'Binary', 'No', 'Exploratory only',
     'Wave-2-only items. Used in exploratory analysis: does multi-AI exposure differ across profiles? Not part of confirmatory model.'),
    ('Q14', '2. Usage', 'Which version of ChatGPT do you use?', 'AI Use Intensity',
     'Tool depth', 'Q14', 'Q14', 'chatgpt_version', '1=3.5 free; 2=4 paid; 3=Both', 'Categorical', 'No', 'Auxiliary indicator',
     'Treated as nominal in regression; not a profile indicator. Used in exploratory analysis on access/affordance.'),
    ('Q15', '2. Usage', 'Extent of ChatGPT use in general', 'AI Use Intensity',
     'Frequency', 'Q15', 'Q15', 'use_extent', '1=Rarely → 5=Extensively', 'Ordinal', 'No', 'YES (LPA indicator)',
     'Primary indicator of AI Use Intensity construct. Standardised within wave before profile analysis.'),
    ('Q16', '2. Usage', 'Experience with ChatGPT', 'Attitude / Engagement',
     'Global evaluation', 'Q16', 'Q16', 'experience_global', '1=Very bad → 5=Very good', 'Ordinal', 'No', 'Auxiliary',
     'Global single-item evaluation; correlates with capability/satisfaction. Used in robustness checks, not as a profile indicator.'),
    ('Q17', '2. Usage', 'Where did you first learn about ChatGPT?', 'Personal/Contextual',
     'Onboarding channel', 'Q17', 'Q17', 'first_learn_source', '1=Mainstream media; 2=Social media; 3=Class/work; 4=Friends/family', 'Categorical', 'No', 'Predictor (auxiliary)',
     'Used as predictor of profile membership in exploratory analysis.'),
    # Q18 a–l (12 items)
    *[(f'Q18{L}', '2. Usage', f'How often do you use ChatGPT for: {label}', 'AI Use Intensity',
       'Task breadth', f'Q18{L}', f'Q18{L}', f'use_{name}',
       '1=Never → 5=Always', 'Ordinal', 'No', 'YES (combined into AI Use Intensity score)',
       '12-item task-frequency block; mean of 12 items forms the use-breadth score after standardisation.')
      for L, label, name in [
          ('a', 'Academic writing', 'academic_writing'),
          ('b', 'Professional writing', 'prof_writing'),
          ('c', 'Creative writing', 'creative_writing'),
          ('d', 'Proofreading', 'proofreading'),
          ('e', 'Brainstorming', 'brainstorming'),
          ('f', 'Translating', 'translating'),
          ('g', 'Summarising', 'summarising'),
          ('h', 'Calculating help', 'calculating'),
          ('i', 'Study assistance', 'study_assistance'),
          ('j', 'Personal advice', 'personal_advice'),
          ('k', 'Research assistance', 'research_assistance'),
          ('l', 'Coding assistance', 'coding'),
      ]],

    # ------- SECTION 3: Capabilities --------
    *[(f'Q19{L}', '3. Capabilities', f'ChatGPT can {label}', 'Perceived AI Capability',
       sub, f'Q19{L}', f'Q19{L}', f'cap_{name}',
       '1=Strongly disagree → 5=Strongly agree', 'Ordinal', 'No',
       'YES (LPA indicator via construct score)' if include else 'Construct score only',
       note)
      for L, label, name, sub, include, note in [
          ('a', 'understand human language', 'understand', 'Linguistic capability', True, 'Loads on capability factor.'),
          ('b', 'respond in human language', 'respond', 'Linguistic capability', True, 'Loads on capability factor.'),
          ('c', 'hold a pleasant conversation', 'pleasant_conv', 'Linguistic capability', True, 'Loads on capability factor.'),
          ('d', 'provide information efficiently', 'efficient_info', 'Information capability', True, 'Loads on capability factor.'),
          ('e', 'provide reliable information', 'reliable_info', 'Information capability — TRUST CORE', True, 'Dual-loading: capability + trust. Primary placement = Trust; secondary = capability.'),
          ('f', 'summarize extensive information', 'summarise', 'Information capability', True, 'Loads on capability factor.'),
          ('g', 'simplify complex information', 'simplify', 'Information capability', True, 'Loads on capability factor.'),
          ('h', 'facilitate traditional learning', 'fac_traditional', 'Learning support', True, 'Loads on capability factor.'),
          ('i', 'facilitate online learning', 'fac_online', 'Learning support', True, 'Loads on capability factor.'),
          ('j', 'facilitate blended learning', 'fac_blended', 'Learning support', True, 'Loads on capability factor.'),
      ]],

    # ------- SECTION 4: Regulation & Ethical Concerns --------
    ('Q20', '4. Regulation/Ethics', 'Does your institution have policies/code of ethics on ChatGPT use?', 'Personal/Contextual',
     'Institutional context', 'Q20', 'Q20', 'inst_policy', '1=Yes; 2=No; 3=Don’t know', 'Categorical', 'No', 'Predictor',
     'Used as institutional-level moderator; predictor of profile membership.'),
    *[(f'Q21{L}', '4. Regulation/Ethics', f'{label}', 'Ethical-Regulatory Awareness',
       'Need for regulation', f'Q21{L}', f'Q21{L}', f'reg_{name}',
       '1=Strongly disagree → 5=Strongly agree', 'Ordinal', 'No', 'YES (combined into Ethical-Reg score)',
       note)
      for L, label, name, note in [
          ('a', 'International regulation is necessary for ChatGPT.', 'intl', 'Loads on regulation-need facet.'),
          ('b', 'Government regulation is necessary for ChatGPT.', 'govt', 'Loads on regulation-need facet.'),
          ('c', 'ChatGPT should be subject to university ethical guidelines.', 'univ', 'Loads on regulation-need facet.'),
          ('d', 'ChatGPT should be subject to employer ethical guidelines.', 'employer', 'Loads on regulation-need facet.'),
      ]],
    *[(f'Q22{L}', '4. Regulation/Ethics', f'ChatGPT might {label}', 'Ethical-Regulatory Awareness',
       sub, f'Q22{L}', f'Q22{L}', f'concern_{name}',
       '1=Strongly disagree → 5=Strongly agree', 'Ordinal', 'No',
       (incl), note)
      for L, label, name, sub, incl, note in [
          ('a', 'encourage unethical behaviour.', 'unethical', 'Integrity concern', 'YES', 'Loads on integrity-concern facet.'),
          ('b', 'encourage students to cheat.', 'cheat', 'Integrity concern', 'YES', 'Loads on integrity-concern facet.'),
          ('c', 'encourage students to plagiarize.', 'plagiarism', 'Integrity concern', 'YES', 'Loads on integrity-concern facet.'),
          ('d', 'threaten the ethics of the study.', 'ethics_threat', 'Integrity concern', 'YES', 'Loads on integrity-concern facet.'),
          ('e', 'mislead with inaccurate information.', 'misinformation', 'Limitation awareness — DUAL', 'YES (primary) + Trust calibration interaction', 'Dual-purpose. Loads on ethical-awareness facet AND moderates Trust → Outcomes link.'),
          ('f', 'invade privacy.', 'privacy', 'Privacy concern', 'YES', 'Loads on broad-concern facet.'),
          ('g', 'reduce human interaction.', 'human_interaction', 'Social concern', 'Auxiliary', 'Used in social-learning robustness analyses.'),
          ('h', 'replace formal education.', 'replace_edu', 'Social concern', 'YES', 'Loads on broad-concern facet.'),
          ('i', 'increase social isolation.', 'isolation', 'Social concern', 'Auxiliary', 'Auxiliary; correlated with negative affect.'),
          ('j', 'hinder learning by doing the work for students.', 'hinder_learning', 'Learning concern', 'YES', 'Conceptually closest to over-reliance/shallow-learning concern.'),
      ]],
    *[(f'Q23{L}', '4. Regulation/Ethics', f'Students should {label}', 'Ethical-Regulatory Awareness',
       'Responsible-use norms', f'Q23{L}', f'Q23{L}', f'norm_{name}',
       '1=Strongly disagree → 5=Strongly agree', 'Ordinal', 'No', 'YES',
       note)
      for L, label, name, note in [
          ('a', 'consult with the professors about using ChatGPT.', 'consult_prof', 'Norm of disclosure to teacher.'),
          ('b', 'disclose their use of ChatGPT to their professors.', 'disclose', 'Norm of disclosure to teacher.'),
          ('c', 'report unethical use by colleagues to professors.', 'report_unethical', 'Peer-monitoring norm.'),
          ('d', 'protect their own personal information.', 'privacy_self', 'Self-protective norm.'),
      ]],

    # ------- SECTION 5: Satisfaction & Attitude --------
    *[(f'Q24{L}', '5. Satisfaction', label, 'Trust / Trust Calibration' if name in ['useful_vs_google','clearer_than_prof','quality','accuracy','assistance'] else 'Attitude / Engagement',
       sub, f'Q24{L}', f'Q24{L}', f'sat_{name}',
       '1=Strongly disagree → 5=Strongly agree', 'Ordinal', 'No', incl, note)
      for L, label, name, sub, incl, note in [
          ('a', 'I find ChatGPT more useful than Google or other web search engines.', 'useful_vs_google', 'Comparative trust', 'YES (Trust)',
           'Loads on Trust factor (positive direction).'),
          ('b', 'It is easier to interact with ChatGPT than with my professors.', 'easier_prof', 'Pseudo-collaborator', 'Auxiliary',
           'Used in exploratory analysis of social-learning displacement risk; not a profile indicator.'),
          ('c', 'It is easier to interact with ChatGPT than with my colleagues.', 'easier_peers', 'Pseudo-collaborator', 'Auxiliary',
           'Used in exploratory analysis of social-learning displacement risk; not a profile indicator.'),
          ('d', 'Information from ChatGPT is clearer than that from my professors.', 'clearer_than_prof', 'Epistemic authority', 'YES (Trust, with caution)',
           'High loadings here in conjunction with low ethical awareness flag the over-confident-delegator profile.'),
          ('e', 'I am satisfied with the level of assistance provided by ChatGPT.', 'assistance', 'Satisfaction', 'YES (Trust)',
           'Loads on Trust factor.'),
          ('f', 'I am satisfied with the quality of information provided by ChatGPT.', 'quality', 'Satisfaction', 'YES (Trust)',
           'Loads on Trust factor.'),
          ('g', 'I am satisfied with the accuracy of information provided by ChatGPT.', 'accuracy', 'Satisfaction', 'YES (Trust)',
           'Loads on Trust factor.'),
      ]],
    *[(f'Q25{L}', '5. Satisfaction', label, 'Attitude / Engagement',
       sub, f'Q25{L}', f'Q25{L}', f'att_{name}',
       '1=Strongly disagree → 5=Strongly agree', 'Ordinal', 'No', incl, note)
      for L, label, name, sub, incl, note in [
          ('a', 'I have the impression that using ChatGPT is under my control.', 'control', 'Perceived control / agency', 'AUX (agency proxy)',
           'Theoretically central to AGENCY. Reported in robustness analysis as a single-item agency proxy.'),
          ('b', 'Using ChatGPT is interesting to me.', 'interesting', 'Engagement', 'Auxiliary', 'Engagement single item.'),
          ('c', 'Being able to use ChatGPT is important to me.', 'important', 'Engagement', 'Auxiliary', 'Engagement single item.'),
          ('d', 'ChatGPT can help with things in everyday life.', 'everyday', 'Generalisation', 'Auxiliary', 'Engagement single item.'),
      ]],

    # ------- SECTION 6: Study Issues & Outcomes --------
    *[(f'Q26{L}', '6. Study Outcomes', f'ChatGPT can {label}', 'Perceived Study Outcomes',
       sub, f'Q26{L}', f'Q26{L}', f'out_{name}',
       '1=Strongly disagree → 5=Strongly agree', 'Ordinal', 'No', 'YES',
       'Loads on perceived-study-outcomes factor.')
      for L, label, name, sub in [
          ('a', 'enhance my access to the sources of knowledge.', 'access_knowledge', 'Access'),
          ('b', 'improve my general knowledge.', 'gen_knowledge', 'Knowledge'),
          ('c', 'improve my specific knowledge.', 'spec_knowledge', 'Knowledge'),
          ('d', 'provide me with personalized education.', 'personalised', 'Personalisation'),
          ('e', 'increase my study efficiency.', 'efficiency', 'Efficiency'),
          ('f', 'increase my motivation to study.', 'motivation', 'Motivation'),
          ('g', 'facilitate completing my studies.', 'complete_studies', 'Completion'),
          ('h', 'improve my engagement in class discussions.', 'class_engagement', 'Engagement'),
          ('i', 'enhance my ability to meet assignment deadlines.', 'deadlines', 'Performance'),
          ('j', 'improve the quality of my assignments.', 'assignment_quality', 'Performance'),
      ]],
    *[(f'Q27{L}', '6. Study Outcomes', f'ChatGPT can {label}', 'Perceived Study Outcomes' if L != 'j' else 'Skills Development',
       sub, f'Q27{L}', f'Q27{L}', f'out_{name}' if L != 'j' else 'skills_employability',
       '1=Strongly disagree → 5=Strongly agree', 'Ordinal', 'No', 'YES', note)
      for L, label, name, sub, note in [
          ('a', 'improve my readiness for exams.', 'exam_readiness', 'Performance', 'Outcomes factor.'),
          ('b', 'improve my grades.', 'grades', 'Performance', 'Outcomes factor.'),
          ('c', 'facilitate completing activities outside of the classroom.', 'extracurricular', 'Engagement', 'Outcomes factor.'),
          ('d', 'facilitate completing my internships.', 'internships', 'Career', 'Outcomes factor.'),
          ('e', 'enhance my learning experience.', 'learning_experience', 'Experience', 'Outcomes factor.'),
          ('f', 'improve my skills.', 'skills_general', 'Skills (general)', 'Outcomes factor (general).'),
          ('g', 'facilitate my personal development.', 'personal_dev', 'Development', 'Outcomes factor.'),
          ('h', 'facilitate my academic development.', 'academic_dev', 'Development', 'Outcomes factor.'),
          ('i', 'increase my satisfaction with the study.', 'study_satisfaction', 'Satisfaction', 'Outcomes factor.'),
          ('j', 'improve my employability.', 'employability', 'Career', 'Reassigned to Skills Development construct (theoretically closer to skills dimension).'),
      ]],

    # ------- SECTION 7: Skills Development --------
    *[(f'Q28{L}', '7. Skills', f'ChatGPT can improve my {label}', 'Skills Development',
       'Communication / language skills', f'Q28{L}', f'Q28{L}', f'skill_{name}',
       '1=Strongly disagree → 5=Strongly agree', 'Ordinal', 'No', 'YES', 'Loads on skills-development factor.')
      for L, label, name in [
          ('a', 'academic writing proficiency.', 'academic_writing'),
          ('b', 'professional writing proficiency.', 'prof_writing'),
          ('c', 'typing proficiency.', 'typing'),
          ('d', 'native language proficiency.', 'native_lang'),
          ('e', 'foreign language proficiency.', 'foreign_lang'),
          ('f', 'interpersonal communication skills.', 'interpersonal'),
          ('g', 'digital communication skills.', 'digital_comm'),
          ('h', 'information literacy skills.', 'info_literacy'),
          ('i', 'digital content creation skills.', 'content_creation'),
      ]],
    *[(f'Q29{L}', '7. Skills', f'ChatGPT can improve my {label}', 'Skills Development',
       'Analytical / problem-solving skills', f'Q29{L}', f'Q29{L}', f'skill_{name}',
       '1=Strongly disagree → 5=Strongly agree', 'Ordinal', 'No', 'YES', 'Loads on skills-development factor.')
      for L, label, name in [
          ('a', 'numeracy proficiency.', 'numeracy'),
          ('b', 'decision-making skills.', 'decision_making'),
          ('c', 'problem-solving skills.', 'problem_solving'),
          ('d', 'analytical skills.', 'analytical'),
          ('e', 'critical thinking skills.', 'critical_thinking'),
          ('f', 'creativity skills.', 'creativity'),
          ('g', 'data analysis skills.', 'data_analysis'),
          ('h', 'programming skills.', 'programming'),
          ('i', 'artificial intelligence literacy skills.', 'ai_literacy'),
      ]],

    # ------- SECTION 8: Labour Market --------
    *[(f'Q30{L}', '8. Labour Market', f'ChatGPT will {label}', 'Labour Market',
       sub, f'Q30{L}', f'Q30{L}', f'lab_{name}',
       '1=Strongly disagree → 5=Strongly agree', 'Ordinal', 'No', 'No (auxiliary)', 'Used in exploratory analyses of perceived labour-market disruption.')
      for L, label, name, sub in [
          ('a', 'reduce the number of jobs.', 'reduce_jobs', 'Threat'),
          ('b', 'require employees to acquire new skills.', 'new_skills', 'Demand'),
          ('c', 'enhance connection between higher education and labour market.', 'edu_lab_link', 'Bridging'),
          ('d', 'require employees to possess AI knowledge.', 'ai_knowledge', 'Demand'),
          ('e', 'increase demand for AI-skilled employees.', 'ai_demand', 'Demand'),
          ('f', 'increase inequality between younger and older employees.', 'inequality', 'Threat'),
          ('g', 'create new jobs.', 'create_jobs', 'Opportunity'),
          ('h', 'change the nature of jobs.', 'change_jobs', 'Transformation'),
          ('i', 'facilitate remote work.', 'remote_work', 'Opportunity'),
          ('j', 'reduce employee workload.', 'reduce_workload', 'Opportunity'),
          ('k', 'improve employee productivity.', 'productivity', 'Opportunity'),
          ('l', 'improve employee innovation.', 'innovation', 'Opportunity'),
      ]],
    *[(f'Q31{L}', '8. Labour Market', label, 'Labour Market',
       'Skills mismatch', f'Q31{L}', f'Q31{L}', f'lab_mismatch_{name}',
       '1=Strongly disagree → 5=Strongly agree', 'Ordinal', 'No', 'No (auxiliary)', 'Auxiliary outcome; reported as supplementary.')
      for L, label, name in [
          ('a', 'ChatGPT can reduce skills shortages.', 'shortage'),
          ('b', 'ChatGPT can reduce under-skilling.', 'under_skill'),
          ('c', 'ChatGPT can resolve skills obsolescence.', 'obsolescence'),
          ('d', 'ChatGPT can resolve skills gaps.', 'gaps'),
      ]],

    # ------- SECTION 9: Emotions --------
    *[(f'Q32{L}', '9. Emotions', f'How often do you feel {label} while using ChatGPT?',
       polarity, sub, f'Q32{L}', f'Q32{L}', f'emo_{name}',
       '1=Never → 5=Always', 'Ordinal', 'No', 'YES', 'Profile indicator after standardisation; aggregated to Positive- and Negative-Affect scores.')
      for L, label, name, polarity, sub in [
          ('a', 'bored', 'bored', 'Negative Emotional Response', 'Disengagement'),
          ('b', 'hopeful', 'hopeful', 'Positive Emotional Response', 'Approach'),
          ('c', 'sad', 'sad', 'Negative Emotional Response', 'Distress'),
          ('d', 'ashamed', 'ashamed', 'Negative Emotional Response', 'Self-conscious'),
          ('e', 'calm', 'calm', 'Positive Emotional Response', 'Regulation'),
          ('f', 'angry', 'angry', 'Negative Emotional Response', 'Distress'),
          ('g', 'relieved', 'relieved', 'Positive Emotional Response', 'Regulation'),
          ('h', 'happy', 'happy', 'Positive Emotional Response', 'Approach'),
          ('i', 'proud', 'proud', 'Positive Emotional Response', 'Self-conscious'),
          ('j', 'anxious', 'anxious', 'Negative Emotional Response', 'Distress'),
          ('k', 'surprised', 'surprised', 'Positive Emotional Response', 'Curiosity (mixed valence — primary positive)'),
          ('l', 'curious', 'curious', 'Positive Emotional Response', 'Curiosity'),
          ('m', 'excited', 'excited', 'Positive Emotional Response', 'Approach'),
          ('n', 'confused', 'confused', 'Negative Emotional Response', 'Disengagement'),
          ('o', 'frustrated', 'frustrated', 'Negative Emotional Response', 'Distress'),
      ]],

    # ------- SECTION 10: Personal info --------
    ('Q33', '10. Personal', 'Difficulty of your studies', 'Personal/Contextual',
     'Study load', 'Q33', 'Q33', 'study_difficulty', '1=Much too easy → 5=Extremely challenging', 'Ordinal', 'No', 'Predictor (auxiliary)',
     'Covariate; high load expected to correlate with negative affect dimension.'),
    ('Q34', '10. Personal', 'Most suitable learning method', 'Personal/Contextual',
     'Pedagogical preference', 'Q34', 'Q34', 'preferred_mode', '1=Traditional; 2=Online; 3=Blended', 'Categorical', 'No', 'Auxiliary',
     'Auxiliary covariate.'),
    *[(f'Q35{L}', '10. Personal', label, 'Personal/Contextual',
       sub, f'Q35{L}', f'Q35{L}', f'pers_{name}',
       '1=Strongly disagree → 5=Strongly agree', 'Ordinal', 'No', 'Predictor (auxiliary)',
       'Covariate.')
      for L, label, name, sub in [
          ('a', 'I am successful in my studies.', 'success', 'Self-efficacy'),
          ('b', 'I regularly attend my classes.', 'attendance', 'Engagement'),
          ('c', 'I consistently meet assignment deadlines.', 'deadlines', 'Conscientiousness (situational)'),
          ('d', 'My grades reflect my understanding.', 'grades_reflect', 'Assessment alignment'),
          ('e', 'I am motivated to study.', 'motivation', 'Motivation'),
          ('f', 'Financial aid is sufficient.', 'aid_suff', 'SES'),
          ('g', 'Taxes on student labour are too high.', 'taxes_high', 'SES (context)'),
          ('h', 'Strong network of social connections for employment.', 'employ_net', 'Career capital'),
          ('i', 'Strong skill set for employment.', 'employ_skills', 'Career capital'),
          ('j', 'Sufficient work experience for employment.', 'employ_exp', 'Career capital'),
          ('k', 'Sufficient general knowledge for employment.', 'employ_gen', 'Career capital'),
          ('l', 'Sufficient specific knowledge for employment.', 'employ_spec', 'Career capital'),
          ('m', 'Faculty provides me sufficient employability skills.', 'fac_employ', 'Programme support'),
          ('n', 'Want to work in field of study.', 'field_match', 'Vocational fit'),
      ]],
    ('Q36', '10. Personal', 'Area you live in', 'Personal/Contextual',
     'Geography', 'Q36', 'Q36', 'area', '1=Urban; 2=Suburban; 3=Rural', 'Categorical', 'No', 'Predictor (auxiliary)', 'Covariate.'),
    ('Q37', '10. Personal', 'Receiving financial aid', 'Personal/Contextual',
     'SES', 'Q37', 'Q37', 'fin_aid', '1=Yes; 2=No', 'Categorical', 'No', 'Predictor (auxiliary)', 'Covariate.'),
    ('Q38', '10. Personal', 'Job status', 'Personal/Contextual',
     'Employment', 'Q38', 'Q38', 'job_status', '1=Full-time; 2=Part-time; 3=No', 'Categorical', 'No', 'Predictor (auxiliary)', 'Covariate.'),
    ('Q39', '10. Personal', 'Economic status (self-rated)', 'Personal/Contextual',
     'SES', 'Q39', 'Q39', 'econ_status', '1=Sig. below avg → 5=Sig. above avg', 'Ordinal', 'No', 'Predictor (auxiliary)', 'Covariate.'),
    *[(f'Q40{L}', '10. Personal', f'I am someone who {label}', 'Big Five (Covariate)',
       trait, f'Q40{L}', f'Q40{L}', f'big5_{name}',
       '1=Strongly disagree → 5=Strongly agree', 'Ordinal', reverse, 'Covariate (robustness)',
       f'BFI-2-S item — trait: {trait}.')
      for L, label, name, trait, reverse in [
          ('a', 'is outgoing, sociable.',                     'extraversion_a',     'Extraversion',     'No'),
          ('b', 'is helpful and unselfish with others.',      'agreeableness_a',    'Agreeableness',    'No'),
          ('c', 'keeps things neat and tidy.',                'conscient_a',        'Conscientiousness','No'),
          ('d', 'is relaxed, handles stress well.',           'neuroticism_r1',     'Neuroticism (R)',  'Yes (reversed for Neuroticism)'),
          ('e', 'is curious about many different things.',    'openness_a',         'Openness',         'No'),
          ('f', 'has a determined personality.',              'conscient_b',        'Conscientiousness','No'),
          ('g', 'is respectful, treats others with respect.', 'agreeableness_b',    'Agreeableness',    'No'),
          ('h', 'is persistent, works until task finished.',  'conscient_c',        'Conscientiousness','No'),
          ('i', 'feels secure, comfortable with self.',       'neuroticism_r2',     'Neuroticism (R)',  'Yes (reversed for Neuroticism)'),
          ('j', 'values art and beauty.',                     'openness_b',         'Openness',         'No'),
          ('k', 'is full of energy.',                         'extraversion_b',     'Extraversion',     'No'),
          ('l', 'assumes the best about people.',             'agreeableness_c',    'Agreeableness',    'No'),
          ('m', 'is dependable, steady.',                     'conscient_d',        'Conscientiousness','No'),
          ('n', 'is emotionally stable, not easily upset.',   'neuroticism_r3',     'Neuroticism (R)',  'Yes (reversed for Neuroticism)'),
          ('o', 'is original, comes up with new ideas.',      'openness_c',         'Openness',         'No'),
      ]],

    # ------- meta column --------
    ('source', 'Meta', 'Survey language indicator', 'Excluded',
     'Survey language', 'source', 'source', 'survey_lang', 'EN/ES/AR/TR/IT/JP/HE', 'Categorical', 'No', 'Used in invariance/robustness',
     'Survey-language indicator; appears in measurement-invariance analyses across languages.'),
]

# Write items
for r, row in enumerate(ITEMS, start=2):
    construct = row[3]
    fill_color = CONSTRUCT_COLORS.get(construct, 'FFFFFF')
    for c, v in enumerate(row, start=1):
        cell = ws2.cell(row=r, column=c, value=v)
        cell.font = BODY_FONT
        cell.alignment = TOP
        cell.border = BORDER
        cell.fill = PatternFill('solid', start_color=fill_color)

ws2.row_dimensions[1].height = 32
ws2.freeze_panes = 'C2'
autosize(ws2, [10, 16, 50, 26, 24, 10, 10, 22, 32, 14, 12, 22, 50])
# Set row heights for readability
for r in range(2, len(ITEMS) + 2):
    ws2.row_dimensions[r].height = 36

# -------------------------------------------------
# SHEET 3: Wave Differences
# -------------------------------------------------
ws3 = wb.create_sheet('Wave Differences')

ws3['A1'] = 'Wave 1 vs Wave 2 — Structural Differences'
ws3['A1'].font = Font(name='Calibri', size=14, bold=True, color='1F3864')
ws3.merge_cells('A1:D1')

ws3['A3'] = ('The two surveys share an almost identical instrument. The single structural deviation that '
             'requires harmonisation is at Q13. All other items have identical wording, scale and ordering, '
             'allowing direct cross-wave comparison after standardisation. This sheet documents wave-specific '
             'features, language coverage, and the harmonisation rules applied.')
ws3['A3'].font = NOTE_FONT
ws3['A3'].alignment = TOP
ws3.merge_cells('A3:D3')
ws3.row_dimensions[3].height = 60

# Header
diff_header = ['Item / feature', 'Wave 1 (2023–2024)', 'Wave 2 (2024–2025)', 'Harmonisation rule']
for c, h in enumerate(diff_header, start=1):
    ws3.cell(row=5, column=c, value=h)
style_header_row(ws3, 5, len(diff_header))

diffs = [
    ('Q13 — User gating',
     'Single binary item: "Have you ever used ChatGPT?" 1=Yes, 0=No. If 0, only Section 10 administered.',
     'Multi-select: Q13a–Q13f indicate which AI tools used (ChatGPT, Gemini, Claude, Copilot, etc.). Q13a==1 means ChatGPT user. Q13f_text is free-text "other tool".',
     'Harmonised user-gating variable: chatgpt_user = 1 if (W1.Q13==1) OR (W2.Q13a==1). Wave 2 multi-AI columns retained for exploratory analyses; not part of confirmatory model.'),
    ('N respondents',
     '23,218',
     '22,963',
     'Independent samples; cross-wave comparison is between distributions, not within persons.'),
    ('N countries / territories',
     '109',
     '120',
     'Recoded into 7 UN regions and 3 World Bank income bands; cross-wave region distributions reported in Table 1.'),
    ('Languages',
     'EN, IT, ES, TR, JP, AR, HE (7)',
     'EN, IT, ES, TR, JP, AR, HE (7)',
     'Identical; survey-language indicator (`source`) used in measurement-invariance tests.'),
    ('Q1–Q12 (sociodemographic)',
     'Identical wording and scale.',
     'Identical wording and scale.',
     'Direct merge on harmonised names listed in Item Mapping sheet.'),
    ('Q14–Q40 (substantive blocks)',
     'Identical wording and scale.',
     'Identical wording and scale.',
     'Direct merge on harmonised names; standardisation applied within wave before any pooled analysis.'),
    ('Q41 (open text reflection)',
     'Excluded from public release.',
     'Excluded from public release.',
     'Not available — text-based exploratory analysis not possible from public data.'),
    ('Q42 (email)',
     'Excluded from public release.',
     'Excluded from public release.',
     'Not available — privacy-protected.'),
    ('Time of administration',
     'Oct 2023 – Feb 2024 (≈11 months post ChatGPT release)',
     'Oct 2024 – Feb 2025 (≈23 months post ChatGPT release)',
     'Roughly one calendar year apart. Cross-wave changes interpreted as evolution of population-level attitudes, not within-person change.'),
    ('Available ChatGPT versions during fieldwork',
     'GPT-3.5 (free), GPT-4 (paid)',
     'GPT-3.5/4o, GPT-4 (paid). GPT-4o released May 2024 — present in W2 only.',
     'Q14 (version) interpreted with caution across waves; GPT-4 prevalence expected to differ.'),
]
for r, row in enumerate(diffs, start=6):
    for c, v in enumerate(row, start=1):
        cell = ws3.cell(row=r, column=c, value=v)
        cell.font = BODY_FONT
        cell.alignment = TOP
        cell.border = BORDER
    ws3.row_dimensions[r].height = 60

autosize(ws3, [22, 36, 36, 50])

# -------------------------------------------------
# SHEET 4: Construct Scoring Plan
# -------------------------------------------------
ws4 = wb.create_sheet('Scoring Plan')

ws4['A1'] = 'Construct Scoring Plan'
ws4['A1'].font = Font(name='Calibri', size=14, bold=True, color='1F3864')
ws4.merge_cells('A1:E1')

ws4['A3'] = ('Each construct score is computed as the within-wave standardised mean of its items. This protects '
             'cross-wave mean comparisons from translation- or scale-use artefacts. CFA-derived factor scores are '
             'computed in parallel as a robustness check. The AI-Mediated Learning Agency composite combines the '
             'eight construct scores with weights specified below; weights default to equal but are revisited after CFA.')
ws4['A3'].font = NOTE_FONT
ws4['A3'].alignment = TOP
ws4.merge_cells('A3:E3')
ws4.row_dimensions[3].height = 55

# Header
plan_header = ['Construct score', 'Items', 'Aggregation rule', 'Direction in Agency composite', 'Notes']
for c, h in enumerate(plan_header, start=1):
    ws4.cell(row=5, column=c, value=h)
style_header_row(ws4, 5, len(plan_header))

scoring = [
    ('use_intensity', 'Q15 + mean(Q18a–l)',
     'z(Q15) + z(mean(Q18a–l)); average of two z-scores',
     '+ (raw intensity, kept positive)',
     'Use breadth and frequency combined. Negative weighting in Agency only via interaction with ethical awareness — see notes 4–5 below.'),
    ('cap_perceived', 'Q19a–j',
     'mean(items); then z within wave',
     '+ (cognitive utility supports agency)',
     '10-item capability factor.'),
    ('trust_positive', 'Q24a, Q24d, Q24e, Q24f, Q24g',
     'mean(items); z within wave',
     '+ (calibrated trust)',
     'Excludes Q22e (kept separate as limitation awareness).'),
    ('limitation_aware', 'Q22e',
     'z within wave',
     '+ (high awareness supports calibrated trust)',
     'Single-item, used as moderator of Trust → Outcomes relation.'),
    ('ethics_awareness', 'Q21a–d, Q22a–d, Q22f, Q22h, Q22j, Q23a–d',
     'mean(items); z within wave',
     '+ (ethical orientation supports agency)',
     '15 items.'),
    ('emo_positive', 'Q32b, Q32e, Q32g, Q32h, Q32i, Q32l, Q32m',
     'mean(items); z within wave',
     '+ (positive affect supports agency)',
     '7 items.'),
    ('emo_negative', 'Q32a, Q32c, Q32d, Q32f, Q32j, Q32n, Q32o',
     'mean(items); z within wave',
     '– (negative affect deducts from agency)',
     '7 items. Enters Agency composite with negative sign.'),
    ('outcomes_perceived', 'Q26a–j, Q27a–i (excluding Q27j)',
     'mean(items); z within wave',
     '+ (perceived learning benefit)',
     '19 items.'),
    ('skills_dev', 'Q27j, Q28a–i, Q29a–i',
     'mean(items); z within wave',
     '+ (developmental gain)',
     '19 items.'),
]
for r, row in enumerate(scoring, start=6):
    for c, v in enumerate(row, start=1):
        cell = ws4.cell(row=r, column=c, value=v)
        cell.font = BODY_FONT
        cell.alignment = TOP
        cell.border = BORDER
    ws4.row_dimensions[r].height = 50

# Composite definition
final_row = 6 + len(scoring) + 2
ws4.cell(row=final_row, column=1, value='AI-Mediated Learning Agency composite (default specification)').font = Font(name='Calibri', size=12, bold=True, color='1F3864')
ws4.merge_cells(start_row=final_row, end_row=final_row, start_column=1, end_column=5)

formula_lines = [
    'Agency = (1/8) × [ z(use_intensity) + z(cap_perceived) + z(trust_positive) + z(limitation_aware)',
    '                  + z(ethics_awareness) + z(emo_positive) − z(emo_negative)',
    '                  + z(outcomes_perceived) + z(skills_dev) ]',
    '',
    'Note: emo_negative enters with a negative sign (subtracted, not reverse-coded). use_intensity enters with a',
    'positive sign in the default specification; an alternative specification down-weights use_intensity by',
    'limitation_aware to capture the over-reliance asymmetry (sensitivity analysis only).',
]
for i, line in enumerate(formula_lines):
    cell = ws4.cell(row=final_row + 1 + i, column=1, value=line)
    cell.font = Font(name='Consolas', size=10) if not line.startswith('Note') else NOTE_FONT
    ws4.merge_cells(start_row=final_row + 1 + i, end_row=final_row + 1 + i, start_column=1, end_column=5)

autosize(ws4, [20, 38, 36, 30, 38])

# -------------------------------------------------
# SHEET 5: Reproducibility checklist
# -------------------------------------------------
ws5 = wb.create_sheet('Repro Checklist')

ws5['A1'] = 'Reproducibility Checklist'
ws5['A1'].font = Font(name='Calibri', size=14, bold=True, color='1F3864')
ws5.merge_cells('A1:C1')

ws5['A3'] = 'Items that must be in place before the manuscript is submitted, and their custody.'
ws5['A3'].font = NOTE_FONT
ws5.merge_cells('A3:C3')

repro_header = ['Item', 'Format / location', 'Status']
for c, h in enumerate(repro_header, start=1):
    ws5.cell(row=5, column=c, value=h)
style_header_row(ws5, 5, len(repro_header))

repro = [
    ('OSF preregistration document', 'OSF project page (public link in manuscript title page)', 'Drafted; pending registration'),
    ('Variable mapping dictionary', 'This workbook (Item Mapping sheet); supplementary file', 'Drafted'),
    ('Raw datasets', 'Mendeley Data DOIs; not redistributed', 'Available'),
    ('Cleaned analytic dataset', 'OSF component (released on acceptance) or accompanying script', 'To produce'),
    ('Cleaning and harmonisation script', 'Python (.py) on OSF', 'To produce'),
    ('Construct scoring script', 'Python (.py) on OSF', 'To produce'),
    ('CFA / measurement invariance script', 'R (lavaan) on OSF', 'To produce'),
    ('LPA estimation script', 'R (tidyLPA / mclust) on OSF', 'To produce'),
    ('Multinomial / multilevel regression script', 'R (lme4 + nnet) on OSF', 'To produce'),
    ('Supplementary ML script (RF, XGBoost, SHAP)', 'Python (.py) on OSF', 'To produce'),
    ('Tables and figures generation script', 'Python / R on OSF', 'To produce'),
    ('Anonymised manuscript', 'Word + PDF', 'Drafting'),
    ('Title page (with author info)', 'Word + PDF', 'To produce'),
    ('Cover letter', 'PDF', 'To produce'),
    ('Random seeds and software versions', 'README on OSF', 'To produce'),
]
for r, row in enumerate(repro, start=6):
    for c, v in enumerate(row, start=1):
        cell = ws5.cell(row=r, column=c, value=v)
        cell.font = BODY_FONT
        cell.alignment = TOP
        cell.border = BORDER

autosize(ws5, [44, 50, 22])

# Save
output = 'str(Path(__file__).resolve().parent.parent / 'docs/Variable_Mapping_Dictionary_v1.xlsx')'
wb.save(output)
print(f"Wrote {output}")
