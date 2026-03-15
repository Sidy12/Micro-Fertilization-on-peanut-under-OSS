"""
Part 6: ANOVA Diagnostics and Effect Sizes
"""

import pandas as pd
import numpy as np
import json
from statsmodels.formula.api import ols
from statsmodels.stats.anova import anova_lm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats as sp_stats

plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300

print("="*80)
print("PART 6: ANOVA DIAGNOSTICS & EFFECT SIZES")
print("="*80)

# Load data
df = pd.read_csv('/home/ubuntu/data_clean_final.csv')
with open('/home/ubuntu/variable_groups.json', 'r') as f:
    var_groups = json.load(f)

df['OSS'] = pd.Categorical(df['OSS'], categories=['-OSS', '+OSS'])
df['Variety'] = pd.Categorical(df['Variety'])
df['Fertilization'] = pd.Categorical(df['Fertilization'], categories=['T0', 'T1', 'T2'])

# Key variables for detailed diagnostics
key_vars = ['Pod_Yield', 'Total_DW', 'N_conc', 'N_uptake', 'P_conc', 'K_conc']

print("\n[1/2] Creating ANOVA diagnostic plots for key variables...")

fig, axes = plt.subplots(len(key_vars), 2, figsize=(14, 3*len(key_vars)))

for idx, var in enumerate(key_vars):
    formula = f'{var} ~ C(OSS) * C(Variety) * C(Fertilization) + C(Rep)'
    model = ols(formula, data=df).fit()
    
    residuals = model.resid
    fitted = model.fittedvalues
    
    # QQ plot
    ax1 = axes[idx, 0]
    sp_stats.probplot(residuals, dist="norm", plot=ax1)
    ax1.set_title(f'{var} - Q-Q Plot', fontweight='bold')
    ax1.grid(True, alpha=0.3)
    
    # Residuals vs Fitted
    ax2 = axes[idx, 1]
    ax2.scatter(fitted, residuals, alpha=0.7, edgecolors='black')
    ax2.axhline(0, color='red', linestyle='--', linewidth=2)
    ax2.set_xlabel('Fitted Values', fontweight='bold')
    ax2.set_ylabel('Residuals', fontweight='bold')
    ax2.set_title(f'{var} - Residuals vs Fitted', fontweight='bold')
    ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('/home/ubuntu/analysis_output/figures/10_anova_diagnostics.png',
            dpi=300, bbox_inches='tight')
plt.close()
print("    ✓ Saved ANOVA diagnostic plots")

# ============================================================================
print("\n[2/2] Computing effect sizes (η² and partial η²)...")

all_response_vars = (var_groups['nutrient_conc'] + var_groups['nutrient_uptake'] + 
                     var_groups['nutrient_efficiency'] + var_groups['yield_components'] + ['Nu'])

anova_with_effects = []

for var in all_response_vars:
    try:
        formula = f'{var} ~ C(OSS) * C(Variety) * C(Fertilization) + C(Rep)'
        model = ols(formula, data=df).fit()
        anova_table = anova_lm(model, typ=3)
        
        # Calculate effect sizes
        total_ss = anova_table['sum_sq'].sum()
        ss_residual = anova_table.loc['Residual', 'sum_sq']
        
        for index, row in anova_table.iterrows():
            if index != 'Residual':
                eta_squared = row['sum_sq'] / total_ss
                partial_eta_squared = row['sum_sq'] / (row['sum_sq'] + ss_residual)
                
                anova_with_effects.append({
                    'Variable': var,
                    'Factor': index,
                    'Sum_Sq': row['sum_sq'],
                    'DF': row['df'],
                    'F_value': row['F'],
                    'p_value': row['PR(>F)'],
                    'eta_squared': eta_squared,
                    'partial_eta_squared': partial_eta_squared,
                    'Significance': '***' if row['PR(>F)'] < 0.001 else '**' if row['PR(>F)'] < 0.01 else '*' if row['PR(>F)'] < 0.05 else 'ns'
                })
    except Exception as e:
        print(f"    Warning: Failed for {var}")
        continue

# Save enhanced ANOVA results
anova_effects_df = pd.DataFrame(anova_with_effects)
anova_effects_df.to_csv('/home/ubuntu/analysis_output/tables/anova_with_effect_sizes.csv', index=False)
print(f"    ✓ Effect sizes computed for {len(all_response_vars)} variables")

# Summary of large effect sizes
large_effects = anova_effects_df[anova_effects_df['partial_eta_squared'] > 0.14]  # medium to large
print(f"    ✓ Found {len(large_effects)} effects with medium-to-large effect size (partial η² > 0.14)")

print("\n" + "="*80)
print("ANOVA DIAGNOSTICS & EFFECT SIZES COMPLETE")
print("="*80)

