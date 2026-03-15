"""
Part 5: Regression Analysis and Multivariate Analysis
"""

import pandas as pd
import numpy as np
import json
from scipy import stats
from statsmodels.formula.api import ols
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import AgglomerativeClustering
from scipy.cluster.hierarchy import dendrogram, linkage
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300

print("="*80)
print("PART 5: REGRESSION & MULTIVARIATE ANALYSIS")
print("="*80)

# Load data
df = pd.read_csv('/home/ubuntu/data_clean_final.csv')
with open('/home/ubuntu/variable_groups.json', 'r') as f:
    var_groups = json.load(f)

# ============================================================================
# 1. REGRESSION ANALYSIS: Nutrient Concentrations vs Yield
# ============================================================================
print("\n[1/4] Running regression analyses...")

regression_results = []

# Simple linear regressions: nutrients -> Pod_Yield
nutrient_predictors = var_groups['nutrient_conc'] + var_groups['nutrient_uptake']

for predictor in nutrient_predictors:
    # Simple linear regression
    formula = f'Pod_Yield ~ {predictor}'
    model = ols(formula, data=df).fit()
    
    regression_results.append({
        'Predictor': predictor,
        'Response': 'Pod_Yield',
        'R_squared': model.rsquared,
        'Adj_R_squared': model.rsquared_adj,
        'Coefficient': model.params[1] if len(model.params) > 1 else np.nan,
        'Std_Error': model.bse[1] if len(model.bse) > 1 else np.nan,
        't_value': model.tvalues[1] if len(model.tvalues) > 1 else np.nan,
        'p_value': model.pvalues[1] if len(model.pvalues) > 1 else np.nan,
        'F_statistic': model.fvalue,
        'p_value_F': model.f_pvalue
    })

# Nutrient uptake -> Use efficiency
for nutrient in ['N', 'P', 'K', 'Ca', 'S', 'Mg']:
    uptake_var = f'{nutrient}_uptake'
    eff_var = f'{nutrient}UE'
    
    if uptake_var in df.columns and eff_var in df.columns:
        formula = f'{eff_var} ~ {uptake_var}'
        model = ols(formula, data=df).fit()
        
        regression_results.append({
            'Predictor': uptake_var,
            'Response': eff_var,
            'R_squared': model.rsquared,
            'Adj_R_squared': model.rsquared_adj,
            'Coefficient': model.params[1] if len(model.params) > 1 else np.nan,
            'Std_Error': model.bse[1] if len(model.bse) > 1 else np.nan,
            't_value': model.tvalues[1] if len(model.tvalues) > 1 else np.nan,
            'p_value': model.pvalues[1] if len(model.pvalues) > 1 else np.nan,
            'F_statistic': model.fvalue,
            'p_value_F': model.f_pvalue
        })

regression_df = pd.DataFrame(regression_results)
regression_df.to_csv('/home/ubuntu/analysis_output/tables/regression_results.csv', index=False)
print(f"    ✓ Completed {len(regression_results)} regression models")

# Create regression plots for top relationships
print("    Creating regression plots...")

# Top 6 nutrient-yield relationships
top_rels = regression_df[regression_df['Response'] == 'Pod_Yield'].sort_values('R_squared', ascending=False).head(6)

fig, axes = plt.subplots(2, 3, figsize=(16, 10))
axes = axes.flatten()

for idx, (_, row) in enumerate(top_rels.iterrows()):
    ax = axes[idx]
    predictor = row['Predictor']
    
    x = df[predictor]
    y = df['Pod_Yield']
    
    # Scatter plot
    ax.scatter(x, y, alpha=0.7, s=80, edgecolors='black', c='steelblue')
    
    # Regression line with confidence interval
    from scipy.stats import linregress, t as t_dist
    slope, intercept, r_value, p_value, std_err = linregress(x, y)
    
    x_line = np.linspace(x.min(), x.max(), 100)
    y_line = slope * x_line + intercept
    
    ax.plot(x_line, y_line, 'r-', linewidth=2, 
            label=f'R²={r_value**2:.3f}, p={p_value:.4f}')
    
    # 95% CI
    n = len(x)
    dof = n - 2
    t_val = t_dist.ppf(0.975, dof)
    residuals = y - (slope * x + intercept)
    s_err = np.sqrt(np.sum(residuals**2) / dof)
    
    x_mean = x.mean()
    ci = t_val * s_err * np.sqrt(1/n + (x_line - x_mean)**2 / np.sum((x - x_mean)**2))
    
    ax.fill_between(x_line, y_line - ci, y_line + ci, alpha=0.2, color='red', 
                    label='95% CI')
    
    ax.set_xlabel(predictor.replace('_', ' '), fontweight='bold')
    ax.set_ylabel('Pod Yield (kg/ha)', fontweight='bold')
    ax.set_title(f'Pod Yield vs {predictor.replace("_", " ")}', fontweight='bold')
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('/home/ubuntu/analysis_output/figures/06_regression_plots.png',
            dpi=300, bbox_inches='tight')
plt.close()
print("    ✓ Saved regression plots")

# ============================================================================
# 2. PRINCIPAL COMPONENT ANALYSIS
# ============================================================================
print("\n[2/4] Performing PCA on nutrient data...")

# Prepare data for PCA - nutrient concentrations and uptakes
pca_vars = var_groups['nutrient_conc'] + var_groups['nutrient_uptake']
X = df[pca_vars].values

# Standardize
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# PCA
pca = PCA()
pca_scores = pca.fit_transform(X_scaled)

# Save PCA results
pca_results = pd.DataFrame({
    'PC': [f'PC{i+1}' for i in range(len(pca.explained_variance_ratio_))],
    'Variance_Explained': pca.explained_variance_ratio_,
    'Cumulative_Variance': np.cumsum(pca.explained_variance_ratio_)
})
pca_results.to_csv('/home/ubuntu/analysis_output/tables/pca_variance_explained.csv', index=False)

# Save loadings
loadings = pd.DataFrame(
    pca.components_.T,
    columns=[f'PC{i+1}' for i in range(pca.components_.shape[0])],
    index=pca_vars
)
loadings.to_csv('/home/ubuntu/analysis_output/tables/pca_loadings.csv')
print(f"    ✓ PCA complete - {len(pca_vars)} variables")
print(f"    ✓ PC1+PC2 explain {pca_results.iloc[:2]['Variance_Explained'].sum()*100:.1f}% of variance")

# Create PCA biplot
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

# Scree plot
ax1.bar(range(1, min(11, len(pca.explained_variance_ratio_)+1)), 
        pca.explained_variance_ratio_[:10], 
        alpha=0.7, edgecolor='black')
ax1.plot(range(1, min(11, len(pca.explained_variance_ratio_)+1)), 
         pca.explained_variance_ratio_[:10], 
         'ro-', linewidth=2, markersize=8)
ax1.set_xlabel('Principal Component', fontweight='bold')
ax1.set_ylabel('Proportion of Variance Explained', fontweight='bold')
ax1.set_title('Scree Plot', fontweight='bold', fontsize=12)
ax1.grid(True, alpha=0.3)

# Biplot
# Plot scores
df_pca = pd.DataFrame({
    'PC1': pca_scores[:, 0],
    'PC2': pca_scores[:, 1],
    'OSS': df['OSS'],
    'Variety': df['Variety'],
    'Fertilization': df['Fertilization']
})

for oss in ['-OSS', '+OSS']:
    for variety in ['Raw Gadou', 'Sunu Gaal']:
        subset = df_pca[(df_pca['OSS'] == oss) & (df_pca['Variety'] == variety)]
        marker = 'o' if oss == '+OSS' else 's'
        ax2.scatter(subset['PC1'], subset['PC2'], 
                   label=f'{oss}, {variety}', 
                   marker=marker, s=100, alpha=0.7, edgecolors='black')

# Plot loadings (scaled for visibility)
scale_factor = 3
for i, var in enumerate(pca_vars):
    ax2.arrow(0, 0, 
             pca.components_[0, i] * scale_factor, 
             pca.components_[1, i] * scale_factor,
             head_width=0.1, head_length=0.1, fc='red', ec='red', alpha=0.5)
    ax2.text(pca.components_[0, i] * scale_factor * 1.15, 
            pca.components_[1, i] * scale_factor * 1.15,
            var.replace('_', ' '), fontsize=8, ha='center')

ax2.set_xlabel(f'PC1 ({pca.explained_variance_ratio_[0]*100:.1f}%)', fontweight='bold')
ax2.set_ylabel(f'PC2 ({pca.explained_variance_ratio_[1]*100:.1f}%)', fontweight='bold')
ax2.set_title('PCA Biplot - Nutrient Data', fontweight='bold', fontsize=12)
ax2.legend(fontsize=8, loc='best')
ax2.grid(True, alpha=0.3)
ax2.axhline(0, color='k', linestyle='--', linewidth=0.5)
ax2.axvline(0, color='k', linestyle='--', linewidth=0.5)

plt.tight_layout()
plt.savefig('/home/ubuntu/analysis_output/multivariate/07_PCA_biplot.png',
            dpi=300, bbox_inches='tight')
plt.close()
print("    ✓ Saved PCA biplot")

# ============================================================================
# 3. HIERARCHICAL CLUSTERING
# ============================================================================
print("\n[3/4] Performing hierarchical clustering...")

# Clustering on scaled nutrient data
linkage_matrix = linkage(X_scaled, method='ward')

# Create dendrogram
fig, ax = plt.subplots(figsize=(14, 8))

# Create labels
labels = [f"{df['OSS'].iloc[i]}_{df['Variety'].iloc[i]}_{df['Fertilization'].iloc[i]}" 
          for i in range(len(df))]

dendrogram(linkage_matrix, labels=labels, ax=ax, leaf_rotation=90, leaf_font_size=8)
ax.set_xlabel('Treatment Combination', fontweight='bold')
ax.set_ylabel('Ward Distance', fontweight='bold')
ax.set_title('Hierarchical Clustering Dendrogram - Nutrient Profiles', 
            fontweight='bold', fontsize=12)
plt.tight_layout()
plt.savefig('/home/ubuntu/analysis_output/multivariate/08_cluster_dendrogram.png',
            dpi=300, bbox_inches='tight')
plt.close()

# Get cluster assignments (4 clusters)
from sklearn.cluster import AgglomerativeClustering
clustering = AgglomerativeClustering(n_clusters=4)
cluster_labels = clustering.fit_predict(X_scaled)

df['Cluster'] = cluster_labels
df.to_csv('/home/ubuntu/analysis_output/tables/data_with_clusters.csv', index=False)
print("    ✓ Hierarchical clustering complete (4 clusters)")
print("    ✓ Saved dendrogram")

# ============================================================================
# 4. CLUSTER ANALYSIS IN PCA SPACE
# ============================================================================
print("\n[4/4] Creating cluster visualization in PCA space...")

fig, ax = plt.subplots(figsize=(12, 8))

scatter = ax.scatter(pca_scores[:, 0], pca_scores[:, 1], 
                    c=cluster_labels, cmap='Set1', 
                    s=150, alpha=0.7, edgecolors='black', linewidth=1.5)

# Add labels
for i, txt in enumerate(df['Plot']):
    ax.annotate(str(txt), (pca_scores[i, 0], pca_scores[i, 1]), 
               fontsize=7, ha='center')

ax.set_xlabel(f'PC1 ({pca.explained_variance_ratio_[0]*100:.1f}%)', fontweight='bold')
ax.set_ylabel(f'PC2 ({pca.explained_variance_ratio_[1]*100:.1f}%)', fontweight='bold')
ax.set_title('Cluster Analysis in PCA Space', fontweight='bold', fontsize=12)
plt.colorbar(scatter, label='Cluster', ax=ax)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('/home/ubuntu/analysis_output/multivariate/09_clusters_pca_space.png',
            dpi=300, bbox_inches='tight')
plt.close()
print("    ✓ Saved cluster visualization")

print("\n" + "="*80)
print("REGRESSION & MULTIVARIATE ANALYSIS COMPLETE")
print("="*80)

