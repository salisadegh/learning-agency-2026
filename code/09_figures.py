"""09 - Figures. Fig 1: profile means (pooled model, with the independently estimated Wave-1 and Wave-2 solutions);
Fig 2: response distribution of the limitation-awareness item by profile; Fig S1: fit and start replication by k."""
import sys, json, pickle, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import mixlpa as M
from config import OUT; O = str(OUT); from config import FIG as _F; FIG = str(_F); import os; os.makedirs(FIG, exist_ok=True)
spec = json.load(open(f'{O}/spec2.json')); F = json.load(open(f'{O}/final_k3.json')); LAB = json.load(open(f'{O}/labels_k3.json'))
names = LAB['names']; order = LAB['order']                      # display order: Enthusiastic, Moderate, Sceptical
COL = {'Enthusiastic': '#2a78d6', 'Moderate': '#eb6834', 'Sceptical': '#1baf7a'}
MK = {'Enthusiastic': 'o', 'Moderate': 's', 'Sceptical': '^'}
INK, INK2, GRID, SURF = '#0b0b0b', '#52514e', '#e4e3df', '#ffffff'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9.5, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2})
# indicator order for display: use, capability, trust, positive emotion, negative emotion, limitation, ethics
lab_x = ['Use\nintensity', 'Perceived\ncapability', 'Trust and\nsatisfaction', 'Positive\nemotion', 'Negative\nemotion', 'Limitation\nawareness', 'Ethical-\nregulatory\nawareness']
idx = [0, 1, 2, 4, 5, 6, 3]   # positions in profile vector (use, cap, trust, eth, emo+, emo-, lim)
P = np.array(F['profile_z'])
def wave_vectors(w):
    p = pickle.load(open(f'{O}/search_w{w}_equal_cat1_k3.pkl', 'rb'))['best']; V = M.profile_vectors(p, 0, spec['catz'][str(w)])
    al = M.align(P, V); return V[al['new']]
Vw = {w: wave_vectors(w) for w in (1, 2)}
fig, ax = plt.subplots(figsize=(7.4, 4.3), dpi=300); fig.patch.set_facecolor(SURF)
x = np.arange(7)
ax.axhline(0, color=INK2, lw=0.8, zorder=1)
for j in order:
    nm = names[j]; c = COL[nm]
    for w, ls in [(1, (0, (1, 1.5))), (2, (0, (4, 2)))]:
        ax.plot(x, Vw[w][j][idx], color=c, lw=1.0, ls=ls, alpha=0.9, zorder=2)
    ax.plot(x, P[j][idx], color=c, lw=2, marker=MK[nm], ms=7, mec=SURF, mew=1.5, zorder=3)
    pct = F['post_sizes'][j] * 100
    ax.annotate(f"{nm} ({pct:.0f}%)", xy=(1.0, P[j][idx][-1]), xycoords=('axes fraction', 'data'), xytext=(6, 0), textcoords='offset points', va='center', color=INK, fontsize=9, annotation_clip=False)
ax.set_xticks(x); ax.set_xticklabels(lab_x, fontsize=8.5); ax.set_xlim(-0.3, 6.3)
ax.set_ylabel('Profile mean (z-score within wave)'); ax.set_ylim(-1.5, 1.3)
ax.grid(axis='y', color=GRID, lw=0.6, zorder=0); ax.set_axisbelow(True)
for s in ['top', 'right']: ax.spines[s].set_visible(False)
from matplotlib.lines import Line2D
h = [Line2D([], [], color=COL[names[j]], lw=2, marker=MK[names[j]], ms=6, label=names[j]) for j in order]
h += [Line2D([], [], color=INK2, lw=2, label='Pooled model'), Line2D([], [], color=INK2, lw=1, ls=(0, (1, 1.5)), label='Wave 1 estimated alone'),
      Line2D([], [], color=INK2, lw=1, ls=(0, (4, 2)), label='Wave 2 estimated alone')]
ax.legend(handles=h, loc='upper center', bbox_to_anchor=(0.5, -0.22), ncol=3, frameon=False, fontsize=8.5)
plt.subplots_adjust(right=0.80, bottom=0.30, top=0.97, left=0.10)
plt.savefig(f'{FIG}/Figure1_profiles.png', dpi=300); plt.savefig(f'{FIG}/Figure1_profiles.tiff', dpi=300, pil_kwargs={'compression': 'tiff_lzw'}); plt.close()

# Figure 2: diverging stacked bars of the limitation-awareness item
probs = np.array(F['raw_means']['Q22e_probs'])
cats = ['Strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree']
cc = ['#c43a39', '#f2a3a2', '#d6d5d0', '#86b6ef', '#2a78d6']
fig, ax = plt.subplots(figsize=(7.4, 2.6), dpi=300); fig.patch.set_facecolor(SURF)
rows = order[::-1]
for r, j in enumerate(rows):
    p = probs[j] * 100; left = -(p[0] + p[1] + p[2] / 2)
    for c in range(5):
        ax.barh(r, p[c], left=left, color=cc[c], height=0.62, edgecolor=SURF, linewidth=2)
        if p[c] >= 6:
            ax.text(left + p[c] / 2, r, f"{p[c]:.0f}", ha='center', va='center', fontsize=8, color=INK if c in (1, 2, 3) else '#ffffff')
        left += p[c]
ax.set_yticks(range(len(rows))); ax.set_yticklabels([f"{names[j]}" for j in rows], fontsize=9)
ax.axvline(0, color=INK2, lw=0.8); ax.set_xlim(-75, 75); ax.set_xticks([-60, -40, -20, 0, 20, 40, 60]); ax.set_xticklabels(['60', '40', '20', '0', '20', '40', '60'])
ax.set_xlabel('Percentage of profile members (disagree ← → agree)', fontsize=8.5)
for s in ['top', 'right', 'left']: ax.spines[s].set_visible(False)
ax.tick_params(axis='y', length=0)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=cc[i], label=cats[i]) for i in range(5)], loc='upper center', bbox_to_anchor=(0.5, -0.38), ncol=5, frameon=False, fontsize=8)
ax.set_title('"ChatGPT might mislead with inaccurate information"', fontsize=9.5, color=INK, loc='left')
plt.subplots_adjust(left=0.16, right=0.98, bottom=0.36, top=0.86)
plt.savefig(f'{FIG}/Figure2_limitation_awareness.png', dpi=300); plt.savefig(f'{FIG}/Figure2_limitation_awareness.tiff', dpi=300, pil_kwargs={'compression': 'tiff_lzw'}); plt.close()

# Figure S1: BIC by k (both waves), and start replication: primary model vs registered estimator
ks = range(1, 9); bic = {w: [json.load(open(f'{O}/search_w{w}_equal_cat1_k{k}.json'))['bic'] for k in ks] for w in (1, 2)}
PR = json.load(open(f'{O}/prereg_estimator.json'))
fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.0), dpi=300); fig.patch.set_facecolor(SURF)
for w, c, mk in [(1, '#2a78d6', 'o'), (2, '#eb6834', 's')]:
    b = np.array(bic[w]); axs[0].plot(list(ks), (b - b[0]) / 1000, color=c, marker=mk, lw=2, ms=6, mec=SURF, mew=1.2, label=f'Wave {w}')
axs[0].set_xlabel('Number of profiles (k)'); axs[0].set_ylabel('BIC change from k = 1 (thousands)'); axs[0].legend(frameon=False, fontsize=8)
rep_p = [json.load(open(f'{O}/search_w1_equal_cat1_k{k}.json'))['rep_within10'] / 2 for k in range(2, 8)]
rep_r = [PR[str(k)]['admissible']['within10'] / PR[str(k)]['admissible']['n'] * 100 if ('admissible' in PR[str(k)] and PR[str(k)]['share_minvar_lt02'] < .5) else np.nan for k in range(2, 8)]
axs[1].plot(range(2, 8), rep_p, color='#2a78d6', marker='o', lw=2, ms=6, mec=SURF, mew=1.2, label='Primary model (Wave 1)')
axs[1].plot(range(2, 8), rep_r, color='#eb6834', marker='s', lw=2, ms=6, mec=SURF, mew=1.2, label='Registered estimator (pooled)')
axs[1].axhline(25, color=INK2, lw=0.8, ls=(0, (4, 2))); axs[1].annotate('k = 7: 98% of\nsolutions degenerate', xy=(7, 3), ha='center', fontsize=7, color=INK2); axs[1].text(7, 27, 'registered threshold (25%)', ha='right', fontsize=7.5, color=INK2)
axs[1].set_xlabel('Number of profiles (k)'); axs[1].set_ylabel('Starts within 10 LL of best (%)'); axs[1].set_ylim(-3, 105); axs[1].legend(frameon=False, fontsize=7.5, loc='center left')
for a in axs:
    a.grid(axis='y', color=GRID, lw=0.6); a.set_axisbelow(True)
    for s in ['top', 'right']: a.spines[s].set_visible(False)
plt.tight_layout(); plt.savefig(f'{FIG}/FigureS1_fit_replication.png', dpi=300); plt.close()
print('figures written')
