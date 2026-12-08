"""Small helpers for building manuscript-style Word documents with python-docx."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from paths import R
import re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def new_doc(line_numbers=False, double=True):
    d = Document()
    cp = d.core_properties; cp.author = ''; cp.last_modified_by = ''; cp.comments = ''; cp.title = ''; cp.keywords = ''
    st = d.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    pf = st.paragraph_format; pf.space_after = Pt(0); pf.space_before = Pt(0)
    pf.line_spacing = 2.0 if double else 1.15
    for lvl, size in [(1, 13), (2, 12), (3, 12)]:
        h = d.styles[f'Heading {lvl}']; h.font.name = 'Times New Roman'; h.font.size = Pt(size); h.font.bold = True
        h.font.italic = (lvl == 3); h.font.color.rgb = RGBColor(0, 0, 0)
        h.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
        h.paragraph_format.space_before = Pt(12); h.paragraph_format.space_after = Pt(6); h.paragraph_format.line_spacing = 2.0 if double else 1.15
        h.paragraph_format.keep_with_next = True
    sec = d.sections[0]
    for side in ['left_margin', 'right_margin', 'top_margin', 'bottom_margin']:
        setattr(sec, side, Cm(2.5))
    if line_numbers:
        ln = OxmlElement('w:lnNumType'); ln.set(qn('w:countBy'), '1'); ln.set(qn('w:restart'), 'continuous'); ln.set(qn('w:distance'), '360')
        sec._sectPr.append(ln)
    add_page_numbers(sec)
    return d

def add_page_numbers(sec):
    p = sec.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(); f1 = OxmlElement('w:fldChar'); f1.set(qn('w:fldCharType'), 'begin')
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = 'PAGE'
    f2 = OxmlElement('w:fldChar'); f2.set(qn('w:fldCharType'), 'end')
    r._r.append(f1); r._r.append(it); r._r.append(f2)

TOKEN = re.compile(r'(\*\*[^*]+\*\*|\*[^*]+\*|\^[^^]+\^|~[^~]+~)')

import re as _re
_DEG = [
 ('Pre-registered person-centred analysis', 'Person-centred analysis specified in the OSF plan'),
 ('pre-registered person-centred analysis', 'person-centred analysis specified in the OSF plan'),
 ('(registered as limitation awareness)', '(specified as limitation awareness)'),
 ('Pre-registration', 'OSF analysis plan'), ('pre-registration', 'OSF analysis plan'),
 ('Pre-registered', 'Prespecified'), ('pre-registered', 'prespecified'),
 ('Registered', 'Prespecified'), ('registered', 'prespecified'),
 ('Registration', 'OSF plan'), ('registration', 'OSF plan'),
]

# Statements about the OSF plan that the deposited file does not support are re-attributed (to our dated reanalysis plan, or to our own choice).
_POST = [
 ("The study was prespecified on the Open Science Framework (https://osf.io/yugr3/). The first version was prespecified before any inferential analysis; an amendment, prespecified before any model was estimated on its specification, defined seven profile indicators",
  "The analysis plan was deposited on the Open Science Framework (https://osf.io/yugr3/) on 5 May 2026; it was not submitted as a time-stamped registration. The deposited file (Version 2) states that it was written before any inferential model was estimated on its specification; we cannot document earlier versions. It defined seven profile indicators"),
 ("The OSF plan specified Gaussian mixtures with profile-specific variances estimated on the pooled sample, convergence when the log-likelihood change fell below 10^−6^, and joint selection criteria: a reduction in the slope of the BIC and sample-size-adjusted BIC (aBIC), entropy of at least .70, a smallest profile of at least 5%, the best log-likelihood reproduced within 10 units by at least 50 of 200 random starts, and interpretability, with the smallest number of profiles meeting all criteria preferred.",
  "The deposited plan specified Gaussian mixtures with profile-specific variances on the pooled sample, 200 random starts for the focal model (50 for two to seven profiles), selection by BIC, sample-size-adjusted BIC (aBIC) and AIC, entropy of at least .70, a smallest profile of at least 5%, replicability across random starts and interpretability. We could not confirm from the deposited file a numerical convergence tolerance, a numerical rule for the slope of the information criteria, or the number of random starts that must reproduce the best solution; these were operationalised in our dated reanalysis plan (23 October 2026), after fit statistics had been seen, and are not attributed to the deposited plan."),
 ("than the prespecified value (the library default,", "than the intended value of 10−6 (the library default,"),
 ("failed the start-replication criterion", "failed our start-replication criterion"),
 ("The OSF plan consists of version 1 and an amendment (version 2), with the analysis plan entered in the OSF form. The documents are not fully consistent: version 2 designates a seven-indicator model as primary (its Section 5.3) but also states that version 1 \"remains the primary planned analysis\"; the OSF analysis-plan form still describes a nine-indicator model and lists Q33 and Q39 as distal outcomes; and the form gives the convergence criterion as \"1e-6 (scikit-learn default tol)\", although the library default is 1e-3. We follow the seven-indicator specification of version 2 and report the nine-indicator model as the prespecified robustness comparison.",
  "The deposited file is Version 2 of the plan. It designates a seven-indicator model as primary (its Section 5.3) but also states that version 1 \"remains the primary planned analysis\"; we could not locate Version 1 or a time-stamped registration of either version. We follow the seven-indicator specification of Version 2 and report the nine-indicator model as the robustness comparison named in it."),
 ("Models were first estimated in Wave 1. A number of profiles k", "Models were first estimated in Wave 1, following the selection rule of our reanalysis plan (23 October 2026), which operationalised the criteria of the deposited plan. A number of profiles k"),
 ("replacing the prespecified Pearson correlation", "replacing the Pearson correlation named in the deposited plan"),
 ("to reach the prespecified adjusted Rand index", "to reach an adjusted Rand index"),
 ("As prespecified, if several values of k met all criteria, the smallest was preferred; if none did, the plan specified that the value meeting the most criteria would be described as “the best-supported but not fully replicated solution”.",
  "If several values of k met all criteria, the smallest was preferred; if none did, the value meeting the most criteria was to be described as “the best-supported but not fully replicated solution” (rules of our reanalysis plan)."),
 ("Under the fallback rule of the plan,", "Under the fallback rule of our reanalysis plan,"),
 ("the prespecified numerical threshold for entropy over our own quantification", "the numerical threshold for entropy over our own quantification"),
 ("under the prespecified parsimony rule", "under the parsimony rule of our reanalysis plan"),
 ("then by the prespecified parsimony rule", "then by the parsimony rule of our reanalysis plan"),
 ("convergence tolerance 1e-6 (as prespecified), 200 random starts per k, pooled sample.", "convergence tolerance 1e-6 (the intended value), 200 random starts per k (the deposited plan specified 200 for the focal model and 50 for two to seven profiles), pooled sample."),
 ("prespecified convergence tolerance, 200 random starts", "convergence tolerance of 10−6, 200 random starts"),
 ("Prespecified criteria: entropy ≥ .70, smallest profile ≥ 5%, at least 50 of 200 starts within 10 log-likelihood units of the best.", "Criteria: entropy ≥ .70 and smallest profile ≥ 5% (deposited plan); at least 50 of 200 starts within 10 log-likelihood units of the best (our operationalisation of replicability across starts)."),
 ("The OSF plan specified that if the solution with the four ethical-regulatory subscales as separate indicators differed qualitatively from the primary solution, both would be reported and the primary solution not treated as definitive. It did: the mean similarity of the aligned profiles on the six shared indicators fell below the prespecified .80 (mean cosine .71; prespecified metric: correlation of profile means)",
  "The OSF plan specified a robustness analysis with the four ethical-regulatory subscales as separate indicators, to be compared with the primary solution. Both solutions are reported because they differed qualitatively: the mean similarity of the aligned profiles on the six shared indicators fell below .80 (our threshold; mean cosine .71; the plan’s metric was the correlation of profile means)"),
 ("The OSF plan required both solutions to be reported if they differed qualitatively.", "Both solutions are reported."),
 ("the OSF plan itself excluded LMR/BLRT from inference", "the OSF plan stated that LMR/BLRT would be reported only if computational resources permitted"),
 ("As prespecified, p-values were Holm-corrected", "P-values were Holm-corrected (the plan allowed Bonferroni or Benjamini–Hochberg; Holm is a deviation)"),
 ("country-level indicators), as prespecified.", "country-level indicators)."),
 ("Holm corrections applied as prespecified", "Holm corrections applied (the plan allowed Bonferroni or Benjamini–Hochberg)"),
 ("by the prespecified threshold, not across regions", "by the threshold of .60 (our reanalysis plan), not across regions"),
 ("below the prespecified threshold (ARI = .55)", "below the threshold of .60 (ARI = .55)"),
 ("below the prespecified threshold of .60", "below the threshold of .60 set in our reanalysis plan"),
 ("the prespecified threshold is .60", "the threshold is .60 (our reanalysis plan)"),
 ("a convergence tolerance much more lenient than the prespecified value", "a convergence tolerance much more lenient than intended"),
 ("was larger (31%) and the Sceptical", "was larger (31%) and the Sceptical"),
 ("the difference in rejection was about three times as large:", "the difference in rejection was two to three times as large:"),
 ("The difference was about three times as large for the concern", "The difference was two to three times as large for the concern"),
 ("the difference was about three times as large (", "the difference was two to three times as large ("),
 ("intensity of use was unrelated to the concern once reliability ratings were held constant", "intensity of use was not associated with the concern once reliability ratings were held constant"),
]
_USED = set()
def degrade_post(text):
    if text == 'Prespecified': return 'Planned (as recorded)'
    for a, b in _POST:
        if a in text: text = text.replace(a, b); _USED.add(a)
    return text

def degrade(text):
    """The OSF file is a deposited analysis plan, not a time-stamped registration: never call it a (pre-)registration."""
    if text.startswith('Willroth') or 'reporting preregistration deviations' in text: return text
    keep = ['time-stamped registration', 'not a pre-registration']
    for i, k in enumerate(keep): text = text.replace(k, f'\x00{i}\x00')
    for a, b in _DEG: text = text.replace(a, b)
    for i, k in enumerate(keep): text = text.replace(f'\x00{i}\x00', k)
    return degrade_post(text)

def runs(p, text, size=None, bold=False):
    """Inline markup: **bold**, *italic*, ^superscript^, ~subscript~."""
    text = degrade(text)
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith('**'):
            r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith('*'):
            r = p.add_run(part[1:-1]); r.italic = True
        elif part.startswith('^'):
            r = p.add_run(part[1:-1]); r.font.superscript = True
        elif part.startswith('~'):
            r = p.add_run(part[1:-1]); r.font.subscript = True
        else:
            r = p.add_run(part)
        if bold: r.bold = True
        if size: r.font.size = Pt(size)
    return p

def para(d, text, indent=True, align=None, size=None, bold=False, space_after=0, line=None, keep=False):
    p = d.add_paragraph(); runs(p, text, size, bold)
    if indent: p.paragraph_format.first_line_indent = Cm(1.0)
    if align == 'center': p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if space_after: p.paragraph_format.space_after = Pt(space_after)
    if line: p.paragraph_format.line_spacing = line
    if keep: p.paragraph_format.keep_with_next = True
    return p

def heading(d, text, level=1):
    return d.add_heading(degrade(text), level=level)

def ref_para(d, text):
    p = d.add_paragraph(); runs(p, text)
    p.paragraph_format.left_indent = Cm(1.0); p.paragraph_format.first_line_indent = Cm(-1.0)
    return p

def set_cell(cell, text, bold=False, size=9, align='left', italic=False):
    cell.text = ''
    p = cell.paragraphs[0]; runs(p, str(text), size, bold)
    if italic:
        for r in p.runs: r.italic = True
    p.paragraph_format.line_spacing = 1.0; p.paragraph_format.first_line_indent = Cm(0)
    p.alignment = {'left': WD_ALIGN_PARAGRAPH.LEFT, 'center': WD_ALIGN_PARAGRAPH.CENTER, 'right': WD_ALIGN_PARAGRAPH.RIGHT}[align]
    # size of the paragraph mark, so that empty cells do not make a row taller than its neighbours
    pPr = p._p.get_or_add_pPr(); rPr = OxmlElement('w:rPr'); sz = OxmlElement('w:sz'); sz.set(qn('w:val'), str(int(round(size * 2)))); rPr.append(sz); pPr.append(rPr)

def border(cell, edges=('top',), sz=8):
    tcPr = cell._tc.get_or_add_tcPr(); b = tcPr.find(qn('w:tcBorders'))
    if b is None:
        b = OxmlElement('w:tcBorders'); tcPr.append(b)
    for e in edges:
        el = OxmlElement(f'w:{e}'); el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), str(sz)); el.set(qn('w:color'), '000000'); b.append(el)

def table(d, title, header, rows, note=None, widths=None, size=8.5, align_num=True, subheads=()):
    """APA-style three-line table. rows: list of lists; a row whose first element starts with '§' is a subheading."""
    pt = d.add_paragraph(); runs(pt, title, 11); pt.paragraph_format.line_spacing = 1.15
    pt.paragraph_format.keep_with_next = True; pt.paragraph_format.first_line_indent = Cm(0); pt.paragraph_format.space_before = Pt(12)
    t = d.add_table(rows=1, cols=len(header)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        set_cell(t.rows[0].cells[i], h, bold=False, size=size, align='left' if i == 0 else 'center')
        border(t.rows[0].cells[i], ('top', 'bottom'))
    for r in rows:
        cells = t.add_row().cells
        if isinstance(r[0], str) and r[0].startswith('§'):
            m = cells[0].merge(cells[-1]); set_cell(m, r[0][1:], size=size, italic=True)
            continue
        for i, v in enumerate(r):
            set_cell(cells[i], v, size=size, align='left' if i == 0 else ('center' if align_num else 'left'))
    for c in t.rows[-1].cells:
        border(c, ('bottom',))
    if widths:
        t.autofit = False
        for i, w in enumerate(widths):
            t.columns[i].width = Cm(w)
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    if note:
        pn = d.add_paragraph(); runs(pn, note, 9); pn.paragraph_format.line_spacing = 1.0; pn.paragraph_format.first_line_indent = Cm(0)
        pn.paragraph_format.space_after = Pt(12)
    return t

def page_break(d):
    from docx.enum.text import WD_BREAK
    d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

def landscape(d):
    from docx.enum.section import WD_SECTION
    s = d.add_section(WD_SECTION.NEW_PAGE); s.orientation = WD_ORIENT.LANDSCAPE
    s.page_width, s.page_height = s.page_height, s.page_width
    return s

def portrait(d):
    from docx.enum.section import WD_SECTION
    s = d.add_section(WD_SECTION.NEW_PAGE); s.orientation = WD_ORIENT.PORTRAIT
    if s.page_width > s.page_height:
        s.page_width, s.page_height = s.page_height, s.page_width
    return s

def report_unused():
    miss = [a[:70] for a, _ in _POST if a not in _USED]
    return miss
