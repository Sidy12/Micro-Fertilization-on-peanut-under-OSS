"""
Comprehensive Statistical Analysis - Part 1: Descriptive Stats & ANOVA
Nutrient Testing Trial - Three-way Factorial Design
"""

import pandas as pd
import numpy as np
import json
import warnings
warnings.filterwarnings('ignore')

from scipy import stats
from statsmodels.formula.api import ols
from statsmodels.stats.anova import anova_lm
from statsmodels.stats.multicomp import pairwise_tukeyhsd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300

print("="*80)
print("PART 1: DESCRIPTIVE STATISTICS & ANOVA ANALYSIS")
print("="*80)

# Load data
df = pd.read_csv('/home/ubuntu/data_clean_final.csv')
with open('/home/ubuntu/variable_groups.json', 'r') as f:
    var_groups = json.load(f)

# Convert factors
df['OSS'] = pd.Categorical(df['OSS'], categories=['-OSS', '+OSS'])
df['Variety'] = pd.Categorical(df['Variety'])
df['Fertilization'] = pd.Categorical(df['Fertilization'], categories=['T0', 'T1', 'T2'])
df['Rep'] = df['Rep'].astype(int)

# Create treatment combination variable
df['Treatment_Combo'] = df['OSS'].astype(str) + '_' + df['Variety'].astype(str) + '_' + df['Fertilization'].astype(str)

print(f"\nDataset: {df.shape[0]} observations × {df.shape[1]} variables\n")

all_response_vars = (var_groups['nutrient_conc'] + var_groups['nutrient_uptake'] + 
                     var_groups['nutrient_efficiency'] + var_groups['yield_components'] + ['Nu'])

# =============================================================================
# 1. DESCRIPTIVE STATISTICS
# =============================================================================
print("[1/2] Computing descriptive statistics...")

desc_overall = df[all_response_vars].describe().T
desc_overall['CV(%)'] = (desc_overall['std'] / desc_overall['mean'] * 100).round(2)
desc_overall.to_csv('/home/ubuntu/analysis_output/tables/descriptive_stats_overall.csv')

# By treatment combination
desc_by_treatment = df.groupby(['OSS', 'Variety', 'Fertilization'], observed=True)[all_response_vars].agg(['mean', 'std', 'count'])
desc_by_treatment.to_csv('/home/ubuntu/analysis_output/tables/descriptive_stats_by_treatment.csv')

print("    ✓ Saved descriptive statistics")

# =============================================================================
# 2. THREE-WAY ANOVA FOR ALL RESPONSE VARIABLES
# =============================================================================
print("\n[2/2] Running Three-Way ANOVA (OSS × Variety × Fertilization)...")
print("    Model: Y ~ OSS + Variety + Fertilization + OSS:Variety + OSS:Fertilization + Variety:Fertilization + OSS:Variety:Fertilization + Rep")

anova_results_list = []

for i, response_var in enumerate(all_response_vars, 1):
    try:
        # Fit model with Rep as blocking factor
        formula = f'{response_var} ~ C(OSS) * C(Variety) * C(Fertilization) + C(Rep)'
        model = ols(formula, data=df).fit()
        
        # Type III ANOVA (appropriate for unbalanced designs, though ours is balanced)
        anova_table = anova_lm(model, typ=3)
        
        # Extract results
        for index, row in anova_table.iterrows():
            if index != 'Residual':
                anova_results_list.append({
                    'Response_Variable': response_var,
                    'Factor': index,
                    'Sum_Sq': row['sum_sq'],
                    'DF': row['df'],
                    'F_value': row['F'],
                    'p_value': row['PR(>F)'],
                    'Significance': '***' if row['PR(>F)'] < 0.001 else '**' if row['PR(>F)'] < 0.01 else '*' if row['PR(>F)'] < 0.05 else 'ns'
                })
        
        if (i % 5) == 0:
            print(f"    ... processed {i}/{len(all_response_vars)} variables")
            
    except Exception as e:
        print(f"    Warning: ANOVA failed for {response_var}: {str(e)}")
        continue

# Save ANOVA results
anova_df = pd.DataFrame(anova_results_list)
anova_df.to_csv('/home/ubuntu/analysis_output/tables/anova_results_all.csv', index=False)

# Create summary of significant effects
anova_summary = anova_df[anova_df['p_value'] < 0.05].groupby(['Factor']).size().reset_index(name='N_Significant')
anova_summary['Total_Tests'] = len(all_response_vars)
anova_summary['Percent_Significant'] = (anova_summary['N_Significant'] / anova_summary['Total_Tests'] * 100).round(1)
anova_summary.to_csv('/home/ubuntu/analysis_output/tables/anova_summary.csv', index=False)

print(f"    ✓ Completed ANOVA for {len(all_response_vars)} response variables")
print(f"    ✓ Saved ANOVA results and summary")

print("\n" + "="*80)
print("PART 1 COMPLETE")
print("="*80)
