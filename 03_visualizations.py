"""
Part 3: Publication-Quality Visualizations
"""

import pandas as pd
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

sns.set_style("whitegrid")
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 10

print("="*80)
print("PART 3: CREATING VISUALIZATIONS")
print("="*80)

# Load data
df = pd.read_csv('/home/ubuntu/data_clean_final.csv')
with open('/home/ubuntu/variable_groups.json', 'r') as f:
    var_groups = json.load(f)

# Convert factors
df['OSS'] = pd.Categorical(df['OSS'], categories=['-OSS', '+OSS'])
df['Variety'] = pd.Categorical(df['Variety'], categories=['Raw Gadou', 'Sunu Gaal'])
df['Fertilization'] = pd.Categorical(df['Fertilization'], categories=['T0', 'T1', 'T2'])

print("\n[1/5] Creating distribution histograms for key variables...")

# Key variables for histograms
key_vars = ['Pod_Yield', 'Total_DW', 'N_conc', 'P_conc', 'K_conc', 
            'N_uptake', 'P_uptake', 'K_uptake', 'NUE', 'PUE']

fig, axes = plt.subplots(5, 2, figsize=(12, 15))
axes = axes.flatten()

for i, var in enumerate(key_vars):
    ax = axes[i]
    ax.hist(df[var], bins=8, edgecolor='black', alpha=0.7, color='steelblue')
    ax.set_xlabel(var.replace('_', ' '))
    ax.set_ylabel('Frequency')
    ax.set_title(f'Distribution of {var.replace("_", " ")}', fontsize=10, fontweight='bold')
    ax.grid(True, alpha=0.3)
    
    # Add mean line
    mean_val = df[var].mean()
    ax.axvline(mean_val, color='red', linestyle='--', linewidth=2, label=f'Mean = {mean_val:.2f}')
    ax.legend(fontsize=8)

plt.tight_layout()
plt.savefig('/home/ubuntu/analysis_output/figures/01_distribution_histograms.png', 
            dpi=300, bbox_inches='tight')
plt.close()
print("    ✓ Saved: 01_distribution_histograms.png")

# ============================================================================
print("\n[2/5] Creating bar charts with error bars for yield components...")

# Prepare data for yield variables
yield_vars_plot = ['Pod_Yield', 'Total_DW', 'HSW', 'Shelling_pct']

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
axes = axes.flatten()

for idx, var in enumerate(yield_vars_plot):
    ax = axes[idx]
    
    # Calculate means and SEMs by treatment combination
    summary = df.groupby(['OSS', 'Fertilization'], observed=True)[var].agg(['mean', 'sem']).reset_index()
    
    # Separate by OSS
    minus_oss = summary[summary['OSS'] == '-OSS']
    plus_oss = summary[summary['OSS'] == '+OSS']
    
    x = np.arange(len(minus_oss))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, minus_oss['mean'], width, yerr=minus_oss['sem'],
                   label='-OSS', capsize=5, alpha=0.8, edgecolor='black')
    bars2 = ax.bar(x + width/2, plus_oss['mean'], width, yerr=plus_oss['sem'],
                   label='+OSS', capsize=5, alpha=0.8, edgecolor='black')
    
    ax.set_xlabel('Fertilization Treatment', fontweight='bold')
    ax.set_ylabel(var.replace('_', ' '), fontweight='bold')
    ax.set_title(f'{var.replace("_", " ")} by OSS and Fertilization', fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(minus_oss['Fertilization'])
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('/home/ubuntu/analysis_output/figures/02_yield_components_bars.png',
            dpi=300, bbox_inches='tight')
plt.close()
print("    ✓ Saved: 02_yield_components_bars.png")

# ============================================================================
print("\n[3/5] Creating bar charts for nutrient concentrations...")

fig, axes = plt.subplots(2, 3, figsize=(16, 10))
axes = axes.flatten()

for idx, nutrient in enumerate(var_groups['nutrient_conc']):
    ax = axes[idx]
    
    summary = df.groupby(['Variety', 'Fertilization'], observed=True)[nutrient].agg(['mean', 'sem']).reset_index()
    
    rg = summary[summary['Variety'] == 'Raw Gadou']
    sg = summary[summary['Variety'] == 'Sunu Gaal']
    
    x = np.arange(len(rg))
    width = 0.35
    
    ax.bar(x - width/2, rg['mean'], width, yerr=rg['sem'],
           label='Raw Gadou', capsize=5, alpha=0.8, edgecolor='black')
    ax.bar(x + width/2, sg['mean'], width, yerr=sg['sem'],
           label='Sunu Gaal', capsize=5, alpha=0.8, edgecolor='black')
    
    ax.set_xlabel('Fertilization', fontweight='bold')
    ax.set_ylabel(f'{nutrient} (cg/g)', fontweight='bold')
    ax.set_title(f'{nutrient.replace("_", " ")} Concentration', fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(rg['Fertilization'])
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('/home/ubuntu/analysis_output/figures/03_nutrient_concentrations_bars.png',
            dpi=300, bbox_inches='tight')
plt.close()
print("    ✓ Saved: 03_nutrient_concentrations_bars.png")

# ============================================================================
print("\n[4/5] Creating scatterplots for nutrient-yield relationships...")

fig, axes = plt.subplots(2, 3, figsize=(16, 10))
axes = axes.flatten()

relationships = [
    ('N_conc', 'Pod_Yield'),
    ('P_conc', 'Pod_Yield'),
    ('K_conc', 'Pod_Yield'),
    ('N_uptake', 'Pod_Yield'),
    ('P_uptake', 'Pod_Yield'),
    ('K_uptake', 'Pod_Yield')
]

for idx, (x_var, y_var) in enumerate(relationships):
    ax = axes[idx]
    
    # Plot by OSS
    for oss in ['-OSS', '+OSS']:
        data = df[df['OSS'] == oss]
        ax.scatter(data[x_var], data[y_var], label=oss, alpha=0.7, s=80, edgecolors='black')
    
    # Add regression line for all data
    from scipy.stats import linregress
    slope, intercept, r_value, p_value, std_err = linregress(df[x_var], df[y_var])
    x_line = np.array([df[x_var].min(), df[x_var].max()])
    y_line = slope * x_line + intercept
    ax.plot(x_line, y_line, 'k--', linewidth=2, alpha=0.5, 
            label=f'r={r_value:.3f}, p={p_value:.3f}')
    
    ax.set_xlabel(x_var.replace('_', ' '), fontweight='bold')
    ax.set_ylabel(y_var.replace('_', ' '), fontweight='bold')
    ax.set_title(f'{y_var} vs {x_var}', fontweight='bold')
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('/home/ubuntu/analysis_output/figures/04_nutrient_yield_scatterplots.png',
            dpi=300, bbox_inches='tight')
plt.close()
print("    ✓ Saved: 04_nutrient_yield_scatterplots.png")

# ============================================================================
print("\n[5/5] Creating correlation heatmap for nutrients...")

# Correlation matrix for all nutrient variables
nutrient_vars = var_groups['nutrient_conc'] + var_groups['nutrient_uptake']
corr_matrix = df[nutrient_vars].corr()

fig, ax = plt.subplots(figsize=(12, 10))
sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', center=0,
            square=True, linewidths=1, cbar_kws={"shrink": 0.8}, ax=ax,
            vmin=-1, vmax=1)
ax.set_title('Correlation Matrix - Nutrient Concentrations and Uptake', 
             fontweight='bold', fontsize=14)
plt.tight_layout()
plt.savefig('/home/ubuntu/analysis_output/figures/05_nutrient_correlation_heatmap.png',
            dpi=300, bbox_inches='tight')
plt.close()
print("    ✓ Saved: 05_nutrient_correlation_heatmap.png")

print("\n" + "="*80)
print("VISUALIZATION COMPLETE - 5 figures created")
print("="*80)

