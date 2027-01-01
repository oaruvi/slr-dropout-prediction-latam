"""Draw the three figures of the review.

Usage:  python make_figures.py
Reads   ../04_Coded_Dataset/coded_dataset.csv, ../04_Coded_Dataset/problem_definition.csv and
        ../03_Study_Selection/prisma_flow.csv
Writes  figures/fig1_prisma.png, figures/fig2_practices_period.png, figures/fig3_year_country.png (600 dpi)
Requires matplotlib and numpy.
"""
import csv
from collections import Counter
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
FIG = HERE / 'figures'; FIG.mkdir(exist_ok=True)
G = list(csv.DictReader(open(HERE.parent / '04_Coded_Dataset' / 'coded_dataset.csv', encoding='utf-8-sig')))
D = {r['Study ID']: r for r in csv.DictReader(open(HERE.parent / '04_Coded_Dataset' / 'problem_definition.csv', encoding='utf-8-sig'))}
for r in G:
    r['mets'] = {m.strip() for m in r['Metrics reported'].split(',')}
    r['stated'] = D[r['Study ID']]['Dropout definition'] not in ('Not found', 'General definition only')
    r['moment'] = D[r['Study ID']]['Prediction moment'] not in ('Not found', 'Partly described')
    r['period'] = '2020-2022' if int(r['Year']) <= 2022 else '2023-2026'
N = {r['stage'].strip(): int(r['n']) for r in csv.DictReader(open(HERE.parent / '03_Study_Selection' / 'prisma_flow.csv', encoding='utf-8'))}
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9})

plt.rcParams.update({'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False, 'axes.titlelocation': 'left',
                     'font.size': 8, 'axes.titlesize': 9, 'axes.labelsize': 9, 'xtick.labelsize': 7, 'ytick.labelsize': 8, 'legend.fontsize': 8})
W = 5.4  # width of the text column, inches
BLUE, GREY = '#3B6BB0', '#B5B5B5'


def save(fig, name):
    fig.savefig(FIG / name, dpi=600, bbox_inches='tight', facecolor='white')
    plt.close(fig)


# ---------------------------------------------------------------- Figure 1: PRISMA 2020
fig, ax = plt.subplots(figsize=(W, 6.3)); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis('off'); fig.subplots_adjust(0.01, 0.01, 0.99, 0.99)


def box(x, y, w, h, text, fc='white', bold=False, fs=8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.2,rounding_size=0.8', fc=fc, ec='#333333', lw=0.9))
    ax.text(x + w / 2, y + h / 2, text, ha='center', va='center', fontsize=fs, fontweight='bold' if bold else 'normal', linespacing=1.35)


def arrow(x1, y1, x2, y2):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle='-|>', color='#333333', lw=0.9, shrinkA=0, shrinkB=0))


for y0, y1, label in ((81, 98, 'Identification'), (27, 76, 'Screening'), (4, 21, 'Included')):
    ax.add_patch(FancyBboxPatch((0.7, y0), 4.6, y1 - y0, boxstyle='round,pad=0.2,rounding_size=0.8', fc='#D9E2F3', ec='#333333', lw=0.9))
    ax.text(3, (y0 + y1) / 2, label, rotation=90, ha='center', va='center', fontsize=8, fontweight='bold')
n = '$n$ = '
box(8, 81, 38, 17, f"Records identified ({n}{N['Records identified']}):\n" + '\n'.join(f'{k} ({n}{N[k]})' for k in ('Scopus', 'Web of Science', 'ACM Digital Library', 'IEEE Xplore')))
box(53, 85, 46, 9, f"Records removed before screening:\nduplicate records ({n}{N['Duplicate records removed']})")
box(8, 68, 38, 8, f"Records screened\n({n}{N['Records screened (title and abstract)']})"); box(53, 68, 46, 8, f"Records excluded\n({n}{N['Records excluded']})")
box(8, 55, 38, 8, f"Reports sought for retrieval\n({n}{N['Reports sought for retrieval']})"); box(53, 55, 46, 8, f"Reports not retrieved\n({n}{N['Reports not retrieved']})")
box(8, 34, 38, 10, f"Reports assessed for eligibility\n({n}{N['Reports assessed for eligibility']})")
REASONS = ['Not focused on dropout prediction', 'Not undergraduate higher education', 'Data from outside Latin America', 'Review article',
           'Published before 2020', 'Duplicate report', 'No performance metrics reported', 'Retracted']
assert sum(N[k] for k in REASONS) == N['Reports excluded'] and N['Studies included in the review'] == len(G)
box(53, 27, 46, 24, f"Reports excluded ({n}{N['Reports excluded']}):\n" + '\n'.join(f"{k.replace(' reported', '')} ({n}{N[k]})" for k in REASONS), fs=7)
box(8, 7, 38, 11, f"Studies included in the review\n({n}{N['Studies included in the review']})", fc='#E2EFDA', bold=True)
for a, b in ((81, 76), (68, 63), (55, 44), (34, 18)):
    arrow(27, a, 27, b)
for y in (89.5, 72, 59, 39):
    arrow(46, y, 53, y)
save(fig, 'fig1_prisma.png')

# ---------------------------------------------------------------- Figure 2: reporting practices by period
P = [('Accuracy', lambda r: 'Accuracy' in r['mets']), ('Recall', lambda r: 'Recall' in r['mets']), ('F1-score', lambda r: 'F1' in r['mets']),
     ('AUC-ROC', lambda r: 'AUC-ROC' in r['mets']), ('Imbalance treatment', lambda r: r['Class imbalance treatment'] != 'None reported'),
     ('Dropout rule stated', lambda r: r['stated']), ('Prediction moment stated', lambda r: r['moment']),
     ('Multi-source data', lambda r: r['Data source'] == 'Multiple sources'), ('Ethics approval or exemption', lambda r: r['Ethics review'] != 'Not reported'),
     ('SHAP or LIME', lambda r: r['Explanation method'] in ('SHAP', 'LIME')), ('Later or held-out cohorts', lambda r: r['Validation strategy'] == 'Temporal'),
     ('Calibration', lambda r: r['Probability calibration'] == 'Yes')]
A = [r for r in G if r['period'] == '2020-2022']; B = [r for r in G if r['period'] == '2023-2026']
fig, ax = plt.subplots(figsize=(W, 4.5)); y = np.arange(len(P))[::-1]; h = 0.4
b1 = ax.barh(y + h / 2, [100 * sum(f(r) for r in A) / len(A) for _, f in P], h, color=GREY, edgecolor='#666666', lw=0.4, hatch='////', label=f'2020–2022 ($n$ = {len(A)})')
b2 = ax.barh(y - h / 2, [100 * sum(f(r) for r in B) / len(B) for _, f in P], h, color=BLUE, label=f'2023–2026 ($n$ = {len(B)})')
for b in (b1, b2):
    ax.bar_label(b, labels=[f'{v:.1f}' if v else '0' for v in b.datavalues], fontsize=7, padding=2)
ax.set_yticks(y); ax.set_yticklabels([p for p, _ in P]); ax.set_xlim(0, 105); ax.set_xlabel('Studies (%)'); ax.legend(loc='lower right')
fig.tight_layout(); save(fig, 'fig2_practices_period.png')

# ---------------------------------------------------------------- Figure 3: year and country
fig, (a1, a2) = plt.subplots(1, 2, figsize=(W, 2.7), gridspec_kw={'width_ratios': [1.45, 1]})
yc = Counter(int(r['Year']) for r in G); years = sorted(yc)
b = a1.bar([str(v) for v in years], [yc[v] for v in years], color=BLUE, width=0.65)
a1.bar_label(b, fontsize=7); a1.set_ylabel('Studies'); a1.set_ylim(0, 18); a1.set_yticks([0, 5, 10, 15]); a1.set_title('(a) Publication year')
cc = Counter(r['Country of the dataset'] for r in G); order = ([c for c, _ in cc.most_common() if c != 'Multi-country'] + ['Multi-country'])[::-1]
b = a2.barh(['Several countries' if c == 'Multi-country' else c for c in order], [cc[c] for c in order], color=BLUE, height=0.65)
a2.bar_label(b, fontsize=7, padding=2); a2.set_xlabel('Studies'); a2.set_xlim(0, 20); a2.set_xticks([0, 5, 10, 15, 20]); a2.set_title('(b) Country of the dataset')
fig.tight_layout(); save(fig, 'fig3_year_country.png')
print('figures written to', FIG)
