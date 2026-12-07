"""13 - Figures for the analysis of perceived reliability and the concern about misleading information
(Frontiers format: 180 mm wide, 300 dpi, RGB TIFF + PNG).
Fig 1: responses to "ChatGPT might mislead with inaccurate information" by perceived-reliability group and survey.
Fig 2: differences between the high-reliability group and all other students on each of the ten concerns
       (percentage sharing and percentage rejecting each concern), by survey.
Fig 3: students in the high-reliability group who share and who reject the concern, by questionnaire language version.
Fig S1: item-level correlations with the concern item.
Fig S2: percentage sharing the concern in the high-reliability group and among other students, by country.
Also writes output/tc_language_fig3.csv, output/tc_country_fig3.csv and output/tc_item_text.json."""
import json, os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import OUT, FIG
R = json.load(open(OUT / 'trust_caution.json')); X = json.load(open(OUT / 'trust_caution_extra.json'))
INK, INK2, GRID, SURF = '#0b0b0b', '#52514e', '#e4e3df', '#ffffff'
BLUE, ORANGE = '#2a78d6', '#eb6834'
DIV = ['#c43a39', '#f2a3a2', '#d6d5d0', '#86b6ef', '#2a78d6']
W_IN = 180 / 25.4
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8.5, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.linewidth': 0.8, 'savefig.facecolor': SURF})

def save(fig, name, tiff=True):
    fig.savefig(FIG / f'{name}.png', dpi=300)
    if tiff:
        from PIL import Image
        im = Image.open(FIG / f'{name}.png').convert('RGB'); im.save(FIG / f'{name}.tiff', dpi=(300, 300), compression='tiff_lzw')
    plt.close(fig)
def wilson(p, n, z=1.96):
    p = np.asarray(p, float) / 100; n = np.asarray(n, float)
    c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return 100 * (c - h), 100 * (c + h)
def clean(ax, keep=('bottom',)):
    for s in ['top', 'right', 'left', 'bottom']:
        if s not in keep: ax.spines[s].set_visible(False)

# ------------------------------------------------------------------ Figure 1
cats = ['Strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree']
GL = [('trusting', 'High perceived\nreliability'), ('intermediate', 'Intermediate'), ('doubting', 'Low perceived\nreliability')]
fig, axs = plt.subplots(2, 1, figsize=(W_IN, 4.6), dpi=300, sharex=True)
for ax, w in zip(axs, ('1', '2')):
    J = R['joint'][w]; rows = [('All users', R['dist']['Q22e'][w]['pct'], R['dist']['Q22e'][w]['n'])] + [(lab, J[g]['pct5'], J[g]['n']) for g, lab in GL]
    rows = rows[::-1]
    for r, (lab, p, n) in enumerate(rows):
        left = -(p[0] + p[1] + p[2] / 2)
        for c in range(5):
            ax.barh(r, p[c], left=left, color=DIV[c], height=0.64, edgecolor=SURF, linewidth=2)
            if p[c] >= 6:
                ax.text(left + p[c] / 2, r, f'{p[c]:.0f}', ha='center', va='center', fontsize=8, color=INK if c in (1, 2, 3) else '#ffffff')
            left += p[c]
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([f'{lab}\n(n = {n:,})' if '\n' not in lab else f'{lab} (n = {n:,})' for lab, _, n in rows], fontsize=8.5)
    ax.axvline(0, color=INK2, lw=0.8); ax.set_xlim(-72, 82)
    ax.set_title(f'Wave {w} ({"2023–2024" if w == "1" else "2024–2025"})', fontsize=9, color=INK, loc='left', pad=4)
    clean(ax); ax.tick_params(axis='y', length=0)
axs[1].set_xticks([-60, -40, -20, 0, 20, 40, 60, 80]); axs[1].set_xticklabels(['60', '40', '20', '0', '20', '40', '60', '80'])
axs[1].set_xlabel('Percentage of students (disagree ← → agree); bars are centred on the neutral option')
axs[1].legend(handles=[Patch(color=DIV[i], label=cats[i]) for i in range(5)], loc='upper center', bbox_to_anchor=(0.40, -0.30), ncol=5, frameon=False, fontsize=8.5, columnspacing=1.2, handlelength=1.2)
fig.subplots_adjust(left=0.215, right=0.985, bottom=0.17, top=0.94, hspace=0.22)
save(fig, 'Figure1_concern_by_reliability_group')

# ------------------------------------------------------------------ Figure 2: ten concerns, both tails
C2 = X['concerns2']; Q22 = [q for q in C2['1'] if not q.startswith('_')]
order = sorted(Q22, key=lambda q: (C2['1'][q]['endorse']['diff'] + C2['2'][q]['endorse']['diff']) / 2)[::-1]      # focal concern ends at the top
fig, axs = plt.subplots(1, 2, figsize=(W_IN, 4.1), dpi=300, sharey=True)
for ax, key, ttl in zip(axs, ('endorse', 'reject'), ('Share the concern (agree)', 'Reject the concern (disagree)')):
    ax.axvline(0, color=INK2, lw=0.9, zorder=1)
    for w, col, mk, off in (('1', BLUE, 'o', 0.17), ('2', ORANGE, 's', -0.17)):
        for r, q in enumerate(order):
            d = C2[w][q][key]
            ax.plot([100 * d['lo'], 100 * d['hi']], [r + off, r + off], color=col, lw=1.3, zorder=2, solid_capstyle='round')
            ax.scatter([100 * d['diff']], [r + off], s=30, marker=mk, color=col, edgecolor=SURF, linewidth=0.9, zorder=3)
    ax.set_xlim(-32, 32); ax.set_xticks([-30, -20, -10, 0, 10, 20, 30]); ax.set_xticklabels(['−30', '−20', '−10', '0', '10', '20', '30'])
    ax.set_title(ttl, fontsize=8.5, color=INK, loc='left', pad=5)
    ax.grid(axis='x', color=GRID, lw=0.6, zorder=0); ax.set_axisbelow(True); clean(ax); ax.tick_params(axis='y', length=0)
    ax.set_xlabel('Difference in percentage points')
axs[0].set_yticks(range(len(order)))
labs = axs[0].set_yticklabels(['… ' + R['concerns']['1'][q]['label'].replace('by doing the work', 'by doing\nthe work').replace('with inaccurate', 'with\ninaccurate') for q in order], fontsize=8.5)
for l, q in zip(labs, order):
    if q == 'Q22e': l.set_fontweight('bold')
axs[0].set_ylim(-0.7, len(order) - 0.3)
fig.legend(handles=[Line2D([], [], color=BLUE, marker='o', lw=1.3, ms=6, label='Wave 1'), Line2D([], [], color=ORANGE, marker='s', lw=1.3, ms=5.5, label='Wave 2')],
           loc='lower center', bbox_to_anchor=(0.64, 0.0), ncol=2, frameon=False, fontsize=8.5)
fig.text(0.012, 0.945, 'ChatGPT might …', fontsize=8.5, color=INK2, ha='left')
fig.subplots_adjust(left=0.318, right=0.985, bottom=0.185, top=0.915, wspace=0.10)
save(fig, 'Figure2_ten_concerns')

# ------------------------------------------------------------------ Figure 3: questionnaire language versions
F2 = X['F2']; LV = [('English', 'Questionnaire in English'), ('Spanish', 'Questionnaire in Spanish'), ('Arabic', 'Questionnaire in Arabic'), ('Italian', 'Questionnaire in Italian'),
                    ('Turkish', 'Questionnaire in Turkish'), ('Hebrew or Japanese', 'Questionnaire in Hebrew or Japanese')]
rows = []
for lab, key in LV:
    for w in ('1', '2'):
        d = F2[key][w]; lo_a, hi_a = wilson(d['agree'], d['n']); lo_r, hi_r = wilson(d['reject'], d['n'])
        rows.append(dict(language=lab, wave=int(w), n=d['n'], share_of_users=d['share'], agree=d['agree'], agree_lo=float(lo_a), agree_hi=float(hi_a), neutral=d['neutral'], reject=d['reject'],
                         reject_lo=float(lo_r), reject_hi=float(hi_r)))
lv = pd.DataFrame(rows); lv.to_csv(OUT / 'tc_language_fig3.csv', index=False)
fig, axs = plt.subplots(1, 2, figsize=(W_IN, 3.5), dpi=300, sharey=True)
for ax, w in zip(axs, (1, 2)):
    d = lv[lv.wave == w].set_index('language').loc[[l for l, _ in LV][::-1]]
    for r, (lab, x) in enumerate(d.iterrows()):
        ax.plot([x.agree_lo, x.agree_hi], [r + 0.16, r + 0.16], color=BLUE, lw=1.4, zorder=2, solid_capstyle='round')
        ax.scatter([x.agree], [r + 0.16], s=38, marker='o', color=BLUE, edgecolor=SURF, linewidth=1.0, zorder=3)
        ax.plot([x.reject_lo, x.reject_hi], [r - 0.16, r - 0.16], color=ORANGE, lw=1.4, zorder=2, solid_capstyle='round')
        ax.scatter([x.reject], [r - 0.16], s=34, marker='s', color=ORANGE, edgecolor=SURF, linewidth=1.0, zorder=3)
        ax.text(101, r, f'n = {int(x.n):,}', fontsize=8, color=INK2, va='center', ha='right')
    ax.set_xlim(0, 101); ax.set_xticks([0, 20, 40, 60, 80]); ax.set_xlabel('Students in the high-reliability group (%)')
    ax.set_title(f'Wave {w} ({"2023–2024" if w == 1 else "2024–2025"})', fontsize=9, color=INK, loc='left', pad=4)
    ax.grid(axis='x', color=GRID, lw=0.6, zorder=0); ax.set_axisbelow(True); clean(ax); ax.tick_params(axis='y', length=0)
axs[0].set_yticks(range(len(LV))); axs[0].set_yticklabels([l.replace(' or ', ' or\n') for l, _ in LV][::-1], fontsize=8.5); axs[0].set_ylim(-0.6, len(LV) - 0.4)
fig.legend(handles=[Line2D([], [], color=BLUE, marker='o', lw=1.4, ms=6.5, label='Share the concern'), Line2D([], [], color=ORANGE, marker='s', lw=1.4, ms=6, label='Reject the concern')],
           loc='lower center', bbox_to_anchor=(0.56, 0.0), ncol=2, frameon=False, fontsize=8.5)
fig.subplots_adjust(left=0.125, right=0.985, bottom=0.22, top=0.92, wspace=0.07)
save(fig, 'Figure3_language_versions')

# ------------------------------------------------------------------ country table file (Wilson intervals) and Figure S2
cg = pd.read_csv(OUT / 'tc_country_gaps.csv')
cg['agree_t_lo'], cg['agree_t_hi'] = wilson(cg.agree_t, cg.n_trusting); cg['n_others'] = cg.n - cg.n_trusting
cg['agree_o_lo'], cg['agree_o_hi'] = wilson(cg.agree_o, cg.n_others)
cg = cg.sort_values('agree_t').reset_index(drop=True); cg.to_csv(OUT / 'tc_country_fig3.csv', index=False)
fig, ax = plt.subplots(figsize=(W_IN * 0.86, 8.4), dpi=300)
for r, x in cg.iterrows():
    ax.plot([x.agree_t, x.agree_o], [r, r], color='#b9b8b3', lw=1.1, zorder=1)
    ax.plot([x.agree_t_lo, x.agree_t_hi], [r, r], color=BLUE, lw=1.2, zorder=2, alpha=0.55, solid_capstyle='round')
    ax.scatter([x.agree_o], [r], s=26, marker='s', color=ORANGE, edgecolor=SURF, linewidth=0.9, zorder=3)
    ax.scatter([x.agree_t], [r], s=30, marker='o', color=BLUE, edgecolor=SURF, linewidth=0.9, zorder=4)
ax.set_yticks(range(len(cg))); ax.set_yticklabels([f'{c} ({n})' for c, n in zip(cg.country, cg.n_trusting)], fontsize=8)
ax.set_ylim(-0.8, len(cg) - 0.2); ax.set_xlim(0, 100); ax.set_xticks([0, 20, 40, 60, 80, 100])
ax.set_xlabel('Students who share the concern that ChatGPT might mislead (%)')
ax.grid(axis='x', color=GRID, lw=0.6, zorder=0); ax.set_axisbelow(True); clean(ax); ax.tick_params(axis='y', length=0)
ax.legend(handles=[Line2D([], [], color=BLUE, marker='o', lw=1.2, ms=6, label='High-reliability group (95% CI)'), Line2D([], [], color=ORANGE, marker='s', ls='', ms=5.5, label='All other students')],
          loc='lower center', bbox_to_anchor=(0.36, -0.105), ncol=2, frameon=False, fontsize=8.5)
fig.subplots_adjust(left=0.30, right=0.97, bottom=0.085, top=0.99)
save(fig, 'FigureS2_countries', tiff=False)

# ------------------------------------------------------------------ Figure S1 (item-level correlations)
it = pd.DataFrame(R['item_corr'])
TXT = {'Q15': 'Extent of use in general', 'Q18a': 'Academic writing', 'Q18b': 'Professional writing', 'Q18c': 'Creative writing', 'Q18d': 'Proofreading', 'Q18e': 'Brainstorming',
       'Q18f': 'Translating', 'Q18g': 'Summarizing', 'Q18h': 'Calculating help', 'Q18i': 'Study assistance', 'Q18j': 'Personal assistance', 'Q18k': 'Research assistance', 'Q18l': 'Coding assistance',
       'Q19a': 'understand human language', 'Q19b': 'respond in human language', 'Q19c': 'hold a pleasant conversation', 'Q19d': 'provide information efficiently',
       'Q19e': 'provide reliable information', 'Q19f': 'summarize extensive information', 'Q19g': 'simplify complex information', 'Q19h': 'facilitate traditional learning',
       'Q19i': 'facilitate online learning', 'Q19j': 'facilitate blended learning', 'Q24a': 'More useful than web search engines', 'Q24b': 'Easier to interact with than professors',
       'Q24c': 'Easier to interact with than colleagues', 'Q24d': 'Clearer information than professors', 'Q24e': 'Satisfied with the level of assistance',
       'Q24f': 'Satisfied with the quality of information', 'Q24g': 'Satisfied with the accuracy of information'}
json.dump(TXT, open(OUT / 'tc_item_text.json', 'w'), indent=1)
fig, ax = plt.subplots(figsize=(W_IN * 0.78, 7.8), dpi=300)
ax.axvline(0, color=INK2, lw=0.8, zorder=1); y = 0; yt, yl, bold = [], [], []
for blk, ttl in [('Use', 'Use of ChatGPT (extent and tasks)'), ('Capability', 'ChatGPT can …'), ('Satisfaction', 'Satisfaction with ChatGPT')]:
    d = it[it.block == blk].reset_index(drop=True)
    ax.text(-0.985, y - 0.15, ttl, fontsize=8.5, color=INK, fontweight='bold', ha='left', va='center', transform=ax.get_yaxis_transform()); y += 1
    for _, row in d.iterrows():
        ax.scatter([row.rho_w1], [y - 0.17], s=26, marker='o', color=BLUE, edgecolor=SURF, linewidth=0.8, zorder=3)
        ax.scatter([row.rho_w2], [y + 0.17], s=22, marker='s', color=ORANGE, edgecolor=SURF, linewidth=0.8, zorder=3)
        yt.append(y); yl.append(TXT[row['item']]); bold.append(row['item'] in ('Q19e', 'Q24f', 'Q24g')); y += 1
    y += 0.6
ax.set_yticks(yt); labs = ax.set_yticklabels(yl, fontsize=8)
for l, b_ in zip(labs, bold):
    if b_: l.set_fontweight('bold')
ax.set_ylim(y - 0.8, -0.9); ax.set_xlim(-0.40, 0.10); ax.set_xticks([-0.4, -0.3, -0.2, -0.1, 0, 0.1]); ax.set_xticklabels(['−.4', '−.3', '−.2', '−.1', '0', '.1'])
ax.grid(axis='x', color=GRID, lw=0.6, zorder=0); ax.grid(axis='y', color=GRID, lw=0.4, zorder=0); ax.set_axisbelow(True); clean(ax); ax.tick_params(axis='y', length=0)
ax.set_xlabel('Spearman correlation with the item\n“… might mislead with inaccurate information”', fontsize=8.5)
ax.legend(handles=[Line2D([], [], color=BLUE, marker='o', ls='', ms=6.5, label='Wave 1'), Line2D([], [], color=ORANGE, marker='s', ls='', ms=6, label='Wave 2')], loc='lower center', bbox_to_anchor=(-0.55, -0.075), ncol=2, frameon=False, fontsize=8.5)
fig.subplots_adjust(left=0.50, right=0.97, bottom=0.085, top=0.99)
save(fig, 'FigureS1_item_correlations', tiff=False)
print('figures written')
