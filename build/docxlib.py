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

def runs(p, text, size=None, bold=False):
    """Inline markup: **bold**, *italic*, ^superscript^, ~subscript~."""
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
    return d.add_heading(text, level=level)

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
