"""
Comprehensive Statistical Analysis
Nutrient Testing Trial - Three-way Factorial Design
OSS × Variety × Fertilization
"""

import pandas as pd
import numpy as np
import json
import warnings
warnings.filterwarnings('ignore')

# Statistical packages
from scipy import stats
from statsmodels.formula.api import ols
from statsmodels.stats.anova import anova_lm
from statsmodels.stats.multicomp import pairwise_tukeyhsd
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import AgglomerativeClustering
from scipy.cluster.hierarchy import dendrogram, linkage
from scipy.spatial.distance import pdist

# Visualization
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# Set style
sns.set_style("whitegrid")
sns.set_palette("Set2")

# High resolution for publication
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 10
plt.rcParams['font.family'] = 'sans-serif'

print("="*80)
print("COMPREHENSIVE STATISTICAL ANALYSIS")
print("Nutrient Testing Trial - Three-way Factorial Design")
print("="*80)

# Load data
df = pd.read_csv('/home/ubuntu/data_clean_final.csv')
with open('/home/ubuntu/variable_groups.json', 'r') as f:
    var_groups = json.load(f)

# Convert categorical variables
df['OSS'] = pd.Categorical(df['OSS'], categories=['-OSS', '+OSS'])
df['Variety'] = pd.Categorical(df['Variety'])
df['Fertilization'] = pd.Categorical(df['Fertilization'], categories=['T0', 'T1', 'T2'])
df['Rep'] = pd.Categorical(df['Rep'])

print(f"\nDataset: {df.shape[0]} observations × {df.shape[1]} variables")
print(f"Balanced design: 2 OSS × 2 Varieties × 3 Fertilizations × 2 Reps = 24\n")

# Initialize results storage
all_anova_results = []
all_posthoc_results = {}
all_descriptive_stats = {}

print("Analysis progress:")
print("-" * 80)

# ============================================================================
# PART 1: DESCRIPTIVE STATISTICS
# ============================================================================
print("\n[1/7] Computing descriptive statistics...")

all_response_vars = (var_groups['nutrient_conc'] + var_groups['nutrient_uptake'] + 
                     var_groups['nutrient_efficiency'] + var_groups['yield_components'] + ['Nu'])

# Overall descriptive statistics
desc_overall = df[all_response_vars].describe().T
desc_overall['CV(%)'] = (desc_overall['std'] / desc_overall['mean'] * 100).round(2)
desc_overall.to_csv('/home/ubuntu/analysis_output/tables/descriptive_stats_overall.csv')

# By treatment combination
desc_by_treatment = df.groupby(['OSS', 'Variety', 'Fertilization'], observed=True)[all_response_vars].agg(['mean', 'std', 'count'])
desc_by_treatment.to_csv('/home/ubuntu/analysis_output/tables/descriptive_stats_by_treatment.csv')

# By OSS
desc_by_oss = df.groupby('OSS', observed=True)[all_response_vars].agg(['mean', 'std', 'sem'])
desc_by_oss.to_csv('/home/ubuntu/analysis_output/tables/descriptive_stats_by_OSS.csv')

# By Variety
desc_by_variety = df.groupby('Variety', observed=True)[all_response_vars].agg(['mean', 'std', 'sem'])
desc_by_variety.to_csv('/home/ubuntu/analysis_output/tables/descriptive_stats_by_Variety.csv')

# By Fertilization
desc_by_fert = df.groupby('Fertilization', observed=True)[all_response_vars].agg(['mean', 'std', 'sem'])
desc_by_fert.to_csv('/home/ubuntu/analysis_output/tables/descriptive_stats_by_Fertilization.csv')

print(f"    ✓ Saved descriptive statistics tables")

