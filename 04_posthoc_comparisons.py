"""
Part 4: Post-hoc Tests and Specific Comparisons
"""

import pandas as pd
import numpy as np
import json
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd
from statsmodels.stats.multitest import multipletests

print("="*80)
print("PART 4: POST-HOC TESTS & SPECIFIC COMPARISONS")
print("="*80)

# Load data
df = pd.read_csv('/home/ubuntu/data_clean_final.csv')
with open('/home/ubuntu/variable_groups.json', 'r') as f:
    var_groups = json.load(f)

df['OSS'] = pd.Categorical(df['OSS'], categories=['-OSS', '+OSS'])
df['Variety'] = pd.Categorical(df['Variety'])
df['Fertilization'] = pd.Categorical(df['Fertilization'], categories=['T0', 'T1', 'T2'])

# Create treatment combination
df['Treatment_Combo'] = (df['OSS'].astype(str) + '_' + 
                         df['Variety'].astype(str) + '_' + 
                         df['Fertilization'].astype(str))

all_response_vars = (var_groups['nutrient_conc'] + var_groups['nutrient_uptake'] + 
                     var_groups['nutrient_efficiency'] + var_groups['yield_components'] + ['Nu'])

# ============================================================================
# 1. TUKEY HSD POST-HOC TESTS FOR KEY VARIABLES
# ============================================================================
print("\n[1/3] Running Tukey HSD post-hoc tests for key variables...")

key_vars_posthoc = ['Pod_Yield', 'Total_DW', 'N_conc', 'P_conc', 'K_conc', 
                    'N_uptake', 'P_uptake', 'K_uptake', 'NUE', 'PUE']

tukey_results = []

for var in key_vars_posthoc:
    try:
        # Tukey HSD on treatment combinations
        tukey = pairwise_tukeyhsd(endog=df[var], groups=df['Treatment_Combo'], alpha=0.05)
        
        # Extract results
        tukey_df = pd.DataFrame(data=tukey.summary().data[1:], columns=tukey.summary().data[0])
        tukey_df['Variable'] = var
        tukey_results.append(tukey_df)
        
    except Exception as e:
        print(f"    Warning: Tukey HSD failed for {var}")
        
if tukey_results:
    tukey_all = pd.concat(tukey_results, ignore_index=True)
    tukey_all.to_csv('/home/ubuntu/analysis_output/tables/tukey_posthoc_results.csv', index=False)
    print(f"    ✓ Tukey HSD completed for {len(key_vars_posthoc)} variables")

# ============================================================================
# 2. SPECIFIC COMPARISON: T2 vs T0 WITHIN EACH VARIETY
# ============================================================================
print("\n[2/3] Specific comparison: T2 vs T0 within each variety...")

t2_vs_t0_results = []

for variety in ['Raw Gadou', 'Sunu Gaal']:
    for var in all_response_vars:
        # Filter data
        t0_data = df[(df['Variety'] == variety) & (df['Fertilization'] == 'T0')][var]
        t2_data = df[(df['Variety'] == variety) & (df['Fertilization'] == 'T2')][var]
        
        if len(t0_data) > 0 and len(t2_data) > 0:
            # Two-sample t-test
            t_stat, p_value = stats.ttest_ind(t2_data, t0_data)
            
            # Calculate means and effect size (Cohen's d)
            mean_t0 = t0_data.mean()
            mean_t2 = t2_data.mean()
            pooled_std = np.sqrt(((len(t0_data)-1)*t0_data.std()**2 + 
                                   (len(t2_data)-1)*t2_data.std()**2) / 
                                  (len(t0_data) + len(t2_data) - 2))
            cohens_d = (mean_t2 - mean_t0) / pooled_std if pooled_std > 0 else 0
            
            t2_vs_t0_results.append({
                'Variety': variety,
                'Variable': var,
                'T0_mean': mean_t0,
                'T2_mean': mean_t2,
                'Difference': mean_t2 - mean_t0,
                'Percent_Change': ((mean_t2 - mean_t0) / mean_t0 * 100) if mean_t0 != 0 else np.nan,
                't_statistic': t_stat,
                'p_value': p_value,
                'Cohens_d': cohens_d,
                'Significance': '***' if p_value < 0.001 else '**' if p_value < 0.01 else '*' if p_value < 0.05 else 'ns'
            })

t2_vs_t0_df = pd.DataFrame(t2_vs_t0_results)

# Apply FDR correction
_, p_adj, _, _ = multipletests(t2_vs_t0_df['p_value'], method='fdr_bh')
t2_vs_t0_df['p_value_adj_FDR'] = p_adj
t2_vs_t0_df['Sig_FDR_adjusted'] = ['***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else 'ns' 
                                     for p in p_adj]

t2_vs_t0_df.to_csv('/home/ubuntu/analysis_output/tables/T2_vs_T0_comparison.csv', index=False)
print(f"    ✓ T2 vs T0 comparison completed for {len(all_response_vars)} variables × 2 varieties")

# Show significant differences
sig_t2_t0 = t2_vs_t0_df[t2_vs_t0_df['p_value'] < 0.05]
print(f"    ✓ Found {len(sig_t2_t0)} significant differences (p < 0.05)")

# ============================================================================
# 3. VARIETY COMPARISON UNDER +OSS vs -OSS
# ============================================================================
print("\n[3/3] Variety performance comparison: +OSS vs -OSS...")

variety_oss_results = []

for variety in ['Raw Gadou', 'Sunu Gaal']:
    for var in all_response_vars:
        # Filter data
        minus_oss = df[(df['Variety'] == variety) & (df['OSS'] == '-OSS')][var]
        plus_oss = df[(df['Variety'] == variety) & (df['OSS'] == '+OSS')][var]
        
        if len(minus_oss) > 0 and len(plus_oss) > 0:
            # Two-sample t-test
            t_stat, p_value = stats.ttest_ind(plus_oss, minus_oss)
            
            mean_minus = minus_oss.mean()
            mean_plus = plus_oss.mean()
            
            variety_oss_results.append({
                'Variety': variety,
                'Variable': var,
                'Minus_OSS_mean': mean_minus,
                'Plus_OSS_mean': mean_plus,
                'Difference': mean_plus - mean_minus,
                'Percent_Change': ((mean_plus - mean_minus) / mean_minus * 100) if mean_minus != 0 else np.nan,
                't_statistic': t_stat,
                'p_value': p_value,
                'Significance': '***' if p_value < 0.001 else '**' if p_value < 0.01 else '*' if p_value < 0.05 else 'ns'
            })

variety_oss_df = pd.DataFrame(variety_oss_results)

# Apply FDR correction
_, p_adj, _, _ = multipletests(variety_oss_df['p_value'], method='fdr_bh')
variety_oss_df['p_value_adj_FDR'] = p_adj
variety_oss_df['Sig_FDR_adjusted'] = ['***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else 'ns' 
                                       for p in p_adj]

variety_oss_df.to_csv('/home/ubuntu/analysis_output/tables/Variety_OSS_comparison.csv', index=False)
print(f"    ✓ Variety × OSS comparison completed")

sig_var_oss = variety_oss_df[variety_oss_df['p_value'] < 0.05]
print(f"    ✓ Found {len(sig_var_oss)} significant differences (p < 0.05)")

print("\n" + "="*80)
print("POST-HOC ANALYSIS COMPLETE")
print("="*80)

