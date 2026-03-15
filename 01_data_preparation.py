"""
Deterministic Data Preparation Script
Nutrient Testing Trial - Three-way Factorial Design
"""

import pandas as pd
import numpy as np
import json
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("DATA PREPARATION - Nutrient Testing Trial")
print("="*80)

# ============================================================================
# STEP 1: Load raw data
# ============================================================================
print("\n[1] Loading raw data from Excel...")
nutrients_df = pd.read_excel('/home/ubuntu/Uploads/Oligoelements&OSS-Readme Corrected.xlsx', 
                              sheet_name='Nutrients Data', header=0)
agro_df = pd.read_excel('/home/ubuntu/Uploads/Oligoelements&OSS-Readme Corrected.xlsx', 
                        sheet_name='Agro Data', header=0)
print(f"    Nutrients Data: {nutrients_df.shape}")
print(f"    Agro Data: {agro_df.shape}")

# ============================================================================
# STEP 2: Clean column names
# ============================================================================
print("\n[2] Cleaning column names...")
nutrients_df.columns = [col.replace('\n', '_').strip() for col in nutrients_df.columns]
agro_df.columns = [col.replace('\n', '_').strip() for col in agro_df.columns]
agro_df.rename(columns={'Plot ': 'Plot'}, inplace=True)

# ============================================================================
# STEP 3: Apply data correction (Plots 22 & 23)
# ============================================================================
print("\n[3] Applying data correction...")
print("    Correcting treatment assignments for Plots 22 & 23:")
print("      Plot 22: T0 → T1")
print("      Plot 23: T1 → T0")
nutrients_df.loc[nutrients_df['Plot'] == 22, 'MicroFert level'] = 'T1'
nutrients_df.loc[nutrients_df['Plot'] == 23, 'MicroFert level'] = 'T0'

# ============================================================================
# STEP 4: Standardize factor coding
# ============================================================================
print("\n[4] Standardizing factor coding...")

# OSS treatment
nutrients_df['OSS'] = nutrients_df['Treatment'].apply(lambda x: '+OSS' if 'P OSS' in x else '-OSS')
agro_df['OSS'] = agro_df['Treatment'].apply(lambda x: '+OSS' if 'P OSS' in x else '-OSS')

# Variety name standardization
nutrients_df['Variety'] = nutrients_df['Variety'].str.strip().replace('Raw Gadu', 'Raw Gadou')
agro_df['Variety'] = agro_df['Variety'].str.strip().replace('Raw Gadu', 'Raw Gadou')

# Fertilization
nutrients_df['Fertilization'] = nutrients_df['MicroFert level']
agro_df['Fertilization'] = agro_df['MicroFert level']

# ============================================================================
# STEP 5: Merge datasets with consistency checks
# ============================================================================
print("\n[5] Merging datasets...")
df = pd.merge(nutrients_df, agro_df, on='Plot', suffixes=('', '_agro'))

print("    Performing cross-sheet consistency checks...")
for col in ['Rep', 'Variety', 'MicroFert level', 'OSS', 'Fertilization']:
    col_agro = f'{col}_agro'
    if col_agro in df.columns:
        mismatch = (df[col] != df[col_agro]).sum()
        if mismatch > 0:
            print(f"    ✗ ERROR: {mismatch} mismatches found in {col}!")
            print(df[df[col] != df[col_agro]][['Plot', col, col_agro]])
            raise ValueError(f"Cross-sheet mismatch in {col}")
        else:
            print(f"    ✓ {col}: Consistent")

# Drop _agro duplicate columns
df = df[[c for c in df.columns if not c.endswith('_agro')]]

# Also drop 'Treatment' column (redundant with OSS and Fertilization)
df = df.drop(['Treatment', 'MicroFert level'], axis=1)

# ============================================================================
# STEP 6: Rename variables for clarity
# ============================================================================
print("\n[6] Renaming variables...")

rename_dict = {
    # Nutrient concentrations
    'N_nitrogen (cg/g)': 'N_conc',
    'Potassium(cgK/g)': 'K_conc',
    'Phosphorus (cgP/g-1 leaf tissue )': 'P_conc',
    'Calcium (cg/g)': 'Ca_conc',
    'S_sulfur (cg/g)': 'S_conc',
    'Mg_magnesium (cgMg/g-1 )': 'Mg_conc',
    # Nutrient uptake
    'NUp (mg/plant)': 'N_uptake',
    'KU (mg)/plant': 'K_uptake',
    'PU (mg/plant)': 'P_uptake',
    'Ca(mg)/plant': 'Ca_uptake',
    'SUp (mg)/plant': 'S_uptake',
    'MgU (mg)/plant': 'Mg_uptake',
    # Agronomic
    'Main Stem Lengh': 'Main_Stem_Length',
    'Total dry weight per Plot': 'Total_DW',
    'Pod Yield': 'Pod_Yield',
    'Haulm yield': 'Haulm_Yield',
    'Hundred Seeds Weight': 'HSW',
    'Maturity percentage': 'Maturity_pct',
    'Shelling percentage': 'Shelling_pct',
    'Pod Shoot Ratio': 'Pod_Shoot_Ratio'
}

df.rename(columns=rename_dict, inplace=True)

# ============================================================================
# STEP 7: Convert factors to categorical with proper ordering
# ============================================================================
print("\n[7] Converting factors to categorical...")
df['OSS'] = pd.Categorical(df['OSS'], categories=['-OSS', '+OSS'], ordered=False)
df['Variety'] = pd.Categorical(df['Variety'], categories=['Raw Gadou', 'Sunu Gaal'], ordered=False)
df['Fertilization'] = pd.Categorical(df['Fertilization'], 
                                     categories=['T0', 'T1', 'T2'], ordered=True)
df['Rep'] = pd.Categorical(df['Rep'], categories=[1, 2], ordered=False)

# ============================================================================
# STEP 8: Organize columns
# ============================================================================
print("\n[8] Organizing columns...")

# Define column order
col_order = [
    # Identifiers & Factors
    'Plot', 'Rep', 'OSS', 'Variety', 'Fertilization',
    # Nutrient Concentrations (cg/g)
    'N_conc', 'P_conc', 'K_conc', 'Ca_conc', 'S_conc', 'Mg_conc',
    # Nutrient Uptake (mg/plant)
    'N_uptake', 'P_uptake', 'K_uptake', 'Ca_uptake', 'S_uptake', 'Mg_uptake',
    # Nutrient Use Efficiency
    'NUE', 'PUE', 'CaUE', 'SUE', 'MgUE',
    # Other nutrient variable
    'Nu',
    # Yield and Yield Components
    'Main_Stem_Length', 'Total_DW', 'PW_Plot', 'Pod_Yield', 
    'Biom_Plot', 'Haulm_Yield', 'HSW', 'Maturity_pct', 
    'Shelling_pct', 'Pod_Shoot_Ratio'
]

df = df[col_order]

# ============================================================================
# STEP 9: Verify experimental design balance
# ============================================================================
print("\n[9] Verifying experimental design...")
print(f"    Total observations: {len(df)}")
print(f"    Expected: 2 OSS × 2 Varieties × 3 Fertilizations × 2 Reps = 24")

balance = df.groupby(['OSS', 'Variety', 'Fertilization'], observed=True).size()
if (balance == 2).all():
    print("    ✓ Design is perfectly balanced (n=2 per treatment combination)")
else:
    print("    ✗ WARNING: Design is unbalanced!")
    print(balance)

# Check for missing values
missing = df.isnull().sum().sum()
if missing == 0:
    print("    ✓ No missing values")
else:
    print(f"    ✗ WARNING: {missing} missing values found")

# ============================================================================
# STEP 10: Save cleaned data and metadata
# ============================================================================
print("\n[10] Saving cleaned data...")
df.to_csv('/home/ubuntu/data_clean_final.csv', index=False)
print("     ✓ Saved: /home/ubuntu/data_clean_final.csv")

# Save variable groupings
var_groups = {
    'factors': ['OSS', 'Variety', 'Fertilization', 'Rep'],
    'nutrient_conc': ['N_conc', 'P_conc', 'K_conc', 'Ca_conc', 'S_conc', 'Mg_conc'],
    'nutrient_uptake': ['N_uptake', 'P_uptake', 'K_uptake', 'Ca_uptake', 'S_uptake', 'Mg_uptake'],
    'nutrient_efficiency': ['NUE', 'PUE', 'CaUE', 'SUE', 'MgUE'],
    'yield_components': ['Main_Stem_Length', 'Total_DW', 'PW_Plot', 'Pod_Yield', 
                        'Biom_Plot', 'Haulm_Yield', 'HSW', 'Maturity_pct', 
                        'Shelling_pct', 'Pod_Shoot_Ratio']
}

with open('/home/ubuntu/variable_groups.json', 'w') as f:
    json.dump(var_groups, f, indent=2)
print("     ✓ Saved: /home/ubuntu/variable_groups.json")

# ============================================================================
# STEP 11: Generate data summary
# ============================================================================
print("\n" + "="*80)
print("DATA SUMMARY")
print("="*80)

print(f"\nDataset dimensions: {df.shape[0]} observations × {df.shape[1]} variables")

print("\nExperimental factors:")
print(f"  • OSS: {df['OSS'].cat.categories.tolist()}")
print(f"  • Variety: {df['Variety'].cat.categories.tolist()}")
print(f"  • Fertilization: {df['Fertilization'].cat.categories.tolist()}")
print(f"  • Replications: {df['Rep'].nunique()}")

print("\nResponse variables:")
for group_name, vars in var_groups.items():
    if group_name != 'factors':
        print(f"  • {group_name.replace('_', ' ').title()}: {len(vars)} variables")

print("\n" + "="*80)
print("DATA PREPARATION COMPLETE")
print("="*80)
