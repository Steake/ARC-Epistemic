import nbformat as nbf
import os

nb = nbf.v4.new_notebook()

md_intro = """# Epistemic ARC v2: Evaluating Latent Competence
## 703-Task Benchmark on Qwen2.5-7B-Instruct (H200 NVL)

This notebook visualizes the empirical results from the **Epistemic ARC v2 benchmark**. The benchmark evaluates whether the apparent "stupidity" of LLMs on Abstract Reasoning Corpus (ARC) tasks is an intrinsic lack of capability, or an **epistemic failure** (an inability to confidently output correct generation paths via greedy decoding).

We compared two decoding strategies:
- **M0 (Greedy Decoder Baseline)**: Zero-shot greedy generation.
- **M3 (Diversity-Aware Consensus)**: Sampling $N=5$ solutions at high temperature, extracting independent solver rules, and adopting the most robust rule.

### Core Thesis
If M3 significantly outperforms M0 on purely algorithmic generation tasks, it suggests the model's bottleneck is **calibration and path selection (epistemic)**, not underlying reasoning capability.
"""

code_setup = """import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Apply preferred styling
sns.set_theme(style="whitegrid", context="paper")
plt.rcParams.update({
    'font.size': 14,
    'axes.labelsize': 14,
    'axes.titlesize': 16,
    'xtick.labelsize': 12,
    'ytick.labelsize': 12,
    'legend.fontsize': 12,
    'figure.titlesize': 18
})

# Helper function to extract family
def get_epistemic_family(tid):
    if tid.startswith('auto_'):
        parts = tid.split('_')
        for i, p in enumerate(parts):
            if len(p) == 8 and all(c in '0123456789abcdef' for c in p):
                return '_'.join(parts[1:i])
        return '_'.join(parts[1:-1])
    elif tid.startswith('arc_agi_'):
        return 'arc_agi_human'
    return 'unknown'
"""

code_load = """# Load the final dataset
df = pd.read_csv('../../h200_final.csv')
df['ep_family'] = df['task_id'].apply(get_epistemic_family)
df['source'] = df.apply(lambda row: 'Human-Kaggle' if row['ep_family'] == 'arc_agi_human' else 'Synthetic', axis=1)

print(f"Loaded {len(df)} tasks.")
display(df.head())
"""

md_overall = """## 1. Overall Performance Impact
A direct comparison of the overall accuracy achieved by M0 vs M3."""

code_overall = """m0_pct = df.correct_m0.mean() * 100
m3_pct = df.correct_m3.mean() * 100

fig, ax = plt.subplots(figsize=(6, 6))
bars = ax.bar(['M0 (Greedy)', 'M3 (Diversity Consensus)'], [m0_pct, m3_pct], color=['#e74c3c', '#2ecc71'])

ax.set_ylabel('Accuracy (%)')
ax.set_title('Overall Benchmark Accuracy (N=703)')
ax.set_ylim(0, max(m3_pct)*1.5)

# Add value labels
for bar in bars:
    height = bar.get_height()
    ax.annotate(f'{height:.1f}%',
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 3),  # 3 points vertical offset
                textcoords="offset points",
                ha='center', va='bottom', fontweight='bold')

plt.tight_layout()
plt.show()

print(f"Absolute Lift: +{m3_pct - m0_pct:.1f} percentage points")
print(f"Relative Lift: +{(m3_pct - m0_pct)/m0_pct*100:.1f}%")
"""

md_sources = """## 2. Source Comparison: Human vs. Synthetic Tasks
The original Human ARC tasks (`arc_agi_human`) are famously difficult and frequently result in 400 token limits due to massive grids. The synthetic tasks (`auto_*`) provided by the `arc_epistemic` framework are designed specifically to test algorithmic reasoning isolations without enormous observational overhead."""

code_sources = """source_perf = df.groupby('source')[['correct_m0', 'correct_m3']].mean() * 100

fig, ax = plt.subplots(figsize=(8, 6))
x = np.arange(len(source_perf))
width = 0.35

rects1 = ax.bar(x - width/2, source_perf['correct_m0'], width, label='M0', color='#e74c3c')
rects2 = ax.bar(x + width/2, source_perf['correct_m3'], width, label='M3', color='#2ecc71')

ax.set_ylabel('Accuracy (%)')
ax.set_title('Performance by Task Source')
ax.set_xticks(x)
ax.set_xticklabels(source_perf.index)
ax.legend()

def autolabel(rects):
    for rect in rects:
        height = rect.get_height()
        ax.annotate(f'{height:.1f}%',
                    xy=(rect.get_x() + rect.get_width() / 2, height),
                    xytext=(0, 3), 
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=10)

autolabel(rects1)
autolabel(rects2)

plt.tight_layout()
plt.show()
"""

md_families = """## 3. Deep Dive: Epistemic Families (Synthetic)
The synthetic tasks are subdivided into specific "epistemic families" intended to stress different types of deduction. Here we evaluate the effect of the Diversity-Aware Consensus (M3) across these logical families."""

code_families = """syn_df = df[df.source == 'Synthetic']
family_perf = syn_df.groupby('ep_family')[['correct_m0', 'correct_m3']].mean() * 100
family_counts = syn_df.groupby('ep_family').size()

fig, ax = plt.subplots(figsize=(12, 7))
x = np.arange(len(family_perf))
width = 0.35

rects1 = ax.bar(x - width/2, family_perf['correct_m0'], width, label='M0', color='#e74c3c')
rects2 = ax.bar(x + width/2, family_perf['correct_m3'], width, label='M3', color='#2ecc71')

ax.set_ylabel('Accuracy (%)')
ax.set_title('Performance by Synthetic Epistemic Family')
ax.set_xticks(x)
# Include N counts in labels
labels = [f"{fam}\\n(N={count})" for fam, count in zip(family_perf.index, family_counts)]
ax.set_xticklabels(labels, rotation=45, ha='right')
ax.legend()

autolabel(rects1)
autolabel(rects2)

plt.tight_layout()
plt.show()
"""

md_recoveries = """## 4. Subgroup Analysis: Recoveries vs. Falsifications
A recovery represents Latent Intelligence: an instance where greedy decoding failed, but M3 mathematically reconstructed the correct pattern. Conversely, a falsification is when M3 noise overrides a correct greedy intuition (typically a rare degenerate case mapping to the target grid)."""

code_recoveries = """recoveries = ((~df.correct_m0) & df.correct_m3).sum()
falsifications = (df.correct_m0 & ~df.correct_m3).sum()

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(['Recoveries\\n(Latent Intelligence Revealed)', 'Falsifications\\n(Diversity Penalty)'], 
               [recoveries, falsifications], color=['#3498db', '#e67e22'])

ax.set_xlabel('Number of Tasks')
ax.set_title('Net Epistemic Gain')

for bar in bars:
    width = bar.get_width()
    ax.annotate(f'{width}',
                xy=(width, bar.get_y() + bar.get_height() / 2),
                xytext=(5, 0),
                textcoords="offset points",
                ha='left', va='center', fontweight='bold')
    
plt.xlim(0, max(recoveries, falsifications) * 1.2)
plt.tight_layout()
plt.show()
"""

nb['cells'] = [
    nbf.v4.new_markdown_cell(md_intro),
    nbf.v4.new_code_cell(code_setup),
    nbf.v4.new_code_cell(code_load),
    nbf.v4.new_markdown_cell(md_overall),
    nbf.v4.new_code_cell(code_overall),
    nbf.v4.new_markdown_cell(md_sources),
    nbf.v4.new_code_cell(code_sources),
    nbf.v4.new_markdown_cell(md_families),
    nbf.v4.new_code_cell(code_families),
    nbf.v4.new_markdown_cell(md_recoveries),
    nbf.v4.new_code_cell(code_recoveries)
]

os.makedirs('/Users/oli/Documents/Oli Works/arc_epistemic/Kaggle_Submission_Final/notebooks', exist_ok=True)
with open('/Users/oli/Documents/Oli Works/arc_epistemic/Kaggle_Submission_Final/notebooks/Epistemic_ARC_v2_Results.ipynb', 'w') as f:
    nbf.write(nb, f)

print("Notebook generated successfully.")
