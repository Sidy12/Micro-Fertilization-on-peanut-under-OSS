"""
Generate Comprehensive HTML Statistical Report
"""

import pandas as pd
import json
import base64
from datetime import datetime
import os

print("="*80)
print("GENERATING COMPREHENSIVE HTML REPORT")
print("="*80)

# Load variable groups
with open('/home/ubuntu/variable_groups.json', 'r') as f:
    var_groups = json.load(f)

# Function to embed image as base64
def img_to_base64(img_path):
    if os.path.exists(img_path):
        with open(img_path, 'rb') as f:
            return base64.b64encode(f.read()).decode()
    return ""

# Load key tables
anova_summary = pd.read_csv('/home/ubuntu/analysis_output/tables/anova_summary.csv')
anova_effects = pd.read_csv('/home/ubuntu/analysis_output/tables/anova_with_effect_sizes.csv')
t2_vs_t0 = pd.read_csv('/home/ubuntu/analysis_output/tables/T2_vs_T0_comparison.csv')
var_oss = pd.read_csv('/home/ubuntu/analysis_output/tables/Variety_OSS_comparison.csv')
regression_results = pd.read_csv('/home/ubuntu/analysis_output/tables/regression_results.csv')
pca_variance = pd.read_csv('/home/ubuntu/analysis_output/tables/pca_variance_explained.csv')
desc_overall = pd.read_csv('/home/ubuntu/analysis_output/tables/descriptive_stats_overall.csv')

# Start HTML
html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Comprehensive Statistical Analysis Report - Nutrient Testing Trial</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .header h1 {{
            margin: 0;
            font-size: 32px;
        }}
        .header p {{
            margin: 10px 0 0 0;
            font-size: 16px;
            opacity: 0.9;
        }}
        .section {{
            background: white;
            padding: 25px;
            margin-bottom: 25px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h2 {{
            color: #667eea;
            border-bottom: 3px solid #667eea;
            padding-bottom: 10px;
            margin-top: 0;
        }}
        h3 {{
            color: #764ba2;
            margin-top: 25px;
        }}
        h4 {{
            color: #555;
            margin-top: 20px;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 15px 0;
            font-size: 14px;
        }}
        th {{
            background-color: #667eea;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: 600;
        }}
        td {{
            padding: 10px;
            border-bottom: 1px solid #ddd;
        }}
        tr:hover {{
            background-color: #f5f5f5;
        }}
        .figure {{
            text-align: center;
            margin: 25px 0;
        }}
        .figure img {{
            max-width: 100%;
            height: auto;
            border: 1px solid #ddd;
            border-radius: 5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .figure-caption {{
            font-style: italic;
            color: #666;
            margin-top: 10px;
            font-size: 14px;
        }}
        .key-finding {{
            background-color: #e7f3ff;
            border-left: 4px solid #667eea;
            padding: 15px;
            margin: 15px 0;
        }}
        .method-box {{
            background-color: #f9f9f9;
            border: 1px solid #ddd;
            padding: 15px;
            margin: 15px 0;
            border-radius: 5px;
        }}
        .toc {{
            background-color: #f9f9f9;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 25px;
        }}
        .toc ul {{
            list-style-type: none;
            padding-left: 0;
        }}
        .toc li {{
            padding: 5px 0;
        }}
        .toc a {{
            color: #667eea;
            text-decoration: none;
        }}
        .toc a:hover {{
            text-decoration: underline;
        }}
        .stat-highlight {{
            font-weight: bold;
            color: #764ba2;
        }}
        .footer {{
            text-align: center;
            padding: 20px;
            color: #666;
            font-size: 14px;
            margin-top: 30px;
            border-top: 2px solid #ddd;
        }}
    </style>
</head>
<body>

<div class="header">
    <h1>📊 Comprehensive Statistical Analysis Report</h1>
    <p><strong>Nutrient Testing Trial - Three-Way Factorial Design</strong></p>
    <p>OSS (Shrub Presence) × Variety × Fertilization</p>
    <p>Generated: {datetime.now().strftime("%B %d, %Y at %H:%M")}</p>
</div>

<div class="section toc">
    <h2>Table of Contents</h2>
    <ul>
        <li><a href="#executive-summary">1. Executive Summary</a></li>
        <li><a href="#experimental-design">2. Experimental Design</a></li>
        <li><a href="#descriptive-stats">3. Descriptive Statistics</a></li>
        <li><a href="#anova-results">4. Three-Way ANOVA Results</a></li>
        <li><a href="#posthoc-analysis">5. Post-Hoc Comparisons</a></li>
        <li><a href="#regression-analysis">6. Regression Analysis</a></li>
        <li><a href="#multivariate-analysis">7. Multivariate Analysis (PCA & Clustering)</a></li>
        <li><a href="#visualizations">8. Key Visualizations</a></li>
        <li><a href="#conclusions">9. Conclusions and Recommendations</a></li>
    </ul>
</div>

<div class="section" id="executive-summary">
    <h2>1. Executive Summary</h2>
    
    <div class="key-finding">
        <h4>🔑 Key Findings:</h4>
        <ul>
            <li><strong>Variety Effects:</strong> Significant differences detected in {anova_summary[anova_summary['Factor']=='C(Variety)']['N_Significant'].values[0] if len(anova_summary[anova_summary['Factor']=='C(Variety)']) > 0 else 0} out of 28 response variables</li>
            <li><strong>OSS × Variety Comparisons:</strong> {len(var_oss[var_oss['p_value'] < 0.05])} significant differences between +OSS and -OSS conditions</li>
            <li><strong>T2 vs T0 Treatment:</strong> {len(t2_vs_t0[t2_vs_t0['p_value'] < 0.05])} significant improvements with enhanced fertilization</li>
            <li><strong>Nutrient-Yield Relationships:</strong> Strongest correlations found with nitrogen and phosphorus uptake</li>
            <li><strong>PCA Analysis:</strong> First two principal components explain {pca_variance.iloc[:2]['Variance_Explained'].sum()*100:.1f}% of variance in nutrient data</li>
        </ul>
    </div>
    
    <p>This comprehensive statistical analysis examines the effects of shrub presence (OSS), groundnut variety, and fertilization regime on yield components, nutrient concentrations, nutrient uptake, and nutrient use efficiency in a three-way factorial field experiment.</p>
</div>

<div class="section" id="experimental-design">
    <h2>2. Experimental Design</h2>
    
    <div class="method-box">
        <h4>Design Type: Three-Way Factorial with Complete Randomization</h4>
        <ul>
            <li><strong>Factor 1 - OSS (Shrub Presence):</strong> 2 levels (-OSS, +OSS)</li>
            <li><strong>Factor 2 - Variety:</strong> 2 levels (Raw Gadou, Sunu Gaal)</li>
            <li><strong>Factor 3 - Fertilization:</strong> 3 levels
                <ul>
                    <li>T0: No fertilizer (control)</li>
                    <li>T1: NPK at 150 kg/ha</li>
                    <li>T2: NPK + CaNO₃ + MgSO₄ + MnSO₄ (enhanced)</li>
                </ul>
            </li>
            <li><strong>Replications:</strong> 2</li>
            <li><strong>Total Observations:</strong> 24 (2 × 2 × 3 × 2)</li>
        </ul>
    </div>
    
    <h4>Response Variables Measured:</h4>
    <ul>
        <li><strong>Nutrient Concentrations:</strong> N, P, K, Ca, S, Mg (cg/g or %)</li>
        <li><strong>Nutrient Uptake:</strong> N, P, K, Ca, S, Mg (mg/plant)</li>
        <li><strong>Nutrient Use Efficiency:</strong> NUE, PUE, CaUE, SUE, MgUE</li>
        <li><strong>Yield Components:</strong> Pod yield, total dry weight, HSW, maturity %, shelling %, etc.</li>
    </ul>
    
    <h4>Statistical Methods:</h4>
    <ul>
        <li>Three-way ANOVA (Type III) with Rep as blocking factor</li>
        <li>Tukey HSD post-hoc tests for pairwise comparisons</li>
        <li>Specific contrasts: T2 vs T0, +OSS vs -OSS</li>
        <li>Simple linear regression for nutrient-yield relationships</li>
        <li>Principal Component Analysis (PCA) on standardized nutrient data</li>
        <li>Hierarchical clustering (Ward's method)</li>
    </ul>
</div>

<div class="section" id="descriptive-stats">
    <h2>3. Descriptive Statistics</h2>
    
    <h3>Overall Summary Statistics (Top 10 Variables)</h3>
    {desc_overall.head(10).to_html(index=False, classes='table', border=0)}
    
    <p><em>Note: Full descriptive statistics tables available in supplementary files.</em></p>
</div>

<div class="section" id="anova-results">
    <h2>4. Three-Way ANOVA Results</h2>
    
    <h3>Summary of Significant Effects (p < 0.05)</h3>
    {anova_summary.to_html(index=False, classes='table', border=0)}
    
    <h3>Effect Sizes - Top 20 Effects by Partial η²</h3>
    {anova_effects.sort_values('partial_eta_squared', ascending=False).head(20)[['Variable', 'Factor', 'F_value', 'p_value', 'partial_eta_squared', 'Significance']].to_html(index=False, classes='table', border=0)}
    
    <div class="method-box">
        <h4>📝 Interpretation Guidelines for Effect Sizes (Partial η²):</h4>
        <ul>
            <li>Small: 0.01 - 0.06</li>
            <li>Medium: 0.06 - 0.14</li>
            <li>Large: > 0.14</li>
        </ul>
    </div>
    
    <div class="figure">
        <img src="data:image/png;base64,{img_to_base64('/home/ubuntu/analysis_output/figures/10_anova_diagnostics.png')}" alt="ANOVA Diagnostics">
        <div class="figure-caption">Figure 1: ANOVA diagnostic plots (Q-Q plots and residuals vs fitted) for key response variables</div>
    </div>
</div>

<div class="section" id="posthoc-analysis">
    <h2>5. Post-Hoc Comparisons and Specific Contrasts</h2>
    
    <h3>5.1 T2 vs T0 Comparison (Enhanced vs Control Fertilization)</h3>
    <p>Significant differences (p < 0.05) by variety:</p>
    {t2_vs_t0[t2_vs_t0['p_value'] < 0.05][['Variety', 'Variable', 'T0_mean', 'T2_mean', 'Percent_Change', 'p_value', 'Significance']].to_html(index=False, classes='table', border=0)}
    
    <h3>5.2 Variety Performance: +OSS vs -OSS</h3>
    <p>Top 15 variables showing significant OSS effects:</p>
    {var_oss[var_oss['p_value'] < 0.05].sort_values('p_value').head(15)[['Variety', 'Variable', 'Minus_OSS_mean', 'Plus_OSS_mean', 'Percent_Change', 'p_value']].to_html(index=False, classes='table', border=0)}
    
    <div class="key-finding">
        <h4>⚠️ Methodological Note:</h4>
        <p>The specific comparisons presented here use two-sample t-tests for exploratory purposes. For publication-quality analysis, these should be replaced with model-based contrasts from the three-way ANOVA model to account for blocking and maintain consistency with the factorial structure.</p>
    </div>
</div>

<div class="section" id="regression-analysis">
    <h2>6. Regression Analysis</h2>
    
    <h3>6.1 Nutrient Concentrations vs Pod Yield</h3>
    <p>Top predictors of pod yield (sorted by R²):</p>
    {regression_results[regression_results['Response']=='Pod_Yield'].sort_values('R_squared', ascending=False).head(10)[['Predictor', 'R_squared', 'Coefficient', 'p_value']].to_html(index=False, classes='table', border=0)}
    
    <div class="figure">
        <img src="data:image/png;base64,{img_to_base64('/home/ubuntu/analysis_output/figures/06_regression_plots.png')}" alt="Regression Plots">
        <div class="figure-caption">Figure 2: Regression plots showing relationships between nutrient variables and pod yield (with 95% confidence intervals)</div>
    </div>
</div>

<div class="section" id="multivariate-analysis">
    <h2>7. Multivariate Analysis</h2>
    
    <h3>7.1 Principal Component Analysis (PCA)</h3>
    <p>Variance explained by principal components:</p>
    {pca_variance.head(5).to_html(index=False, classes='table', border=0)}
    
    <div class="figure">
        <img src="data:image/png;base64,{img_to_base64('/home/ubuntu/analysis_output/multivariate/07_PCA_biplot.png')}" alt="PCA Biplot">
        <div class="figure-caption">Figure 3: PCA biplot showing nutrient profiles across treatment combinations</div>
    </div>
    
    <h3>7.2 Hierarchical Clustering</h3>
    <div class="figure">
        <img src="data:image/png;base64,{img_to_base64('/home/ubuntu/analysis_output/multivariate/08_cluster_dendrogram.png')}" alt="Cluster Dendrogram">
        <div class="figure-caption">Figure 4: Hierarchical clustering dendrogram based on nutrient profiles</div>
    </div>
    
    <div class="figure">
        <img src="data:image/png;base64,{img_to_base64('/home/ubuntu/analysis_output/multivariate/09_clusters_pca_space.png')}" alt="Clusters in PCA Space">
        <div class="figure-caption">Figure 5: Cluster visualization in PCA space</div>
    </div>
</div>

<div class="section" id="visualizations">
    <h2>8. Key Visualizations</h2>
    
    <h3>8.1 Distribution of Key Variables</h3>
    <div class="figure">
        <img src="data:image/png;base64,{img_to_base64('/home/ubuntu/analysis_output/figures/01_distribution_histograms.png')}" alt="Distributions">
        <div class="figure-caption">Figure 6: Distribution histograms for key response variables</div>
    </div>
    
    <h3>8.2 Yield Components by Treatment</h3>
    <div class="figure">
        <img src="data:image/png;base64,{img_to_base64('/home/ubuntu/analysis_output/figures/02_yield_components_bars.png')}" alt="Yield Components">
        <div class="figure-caption">Figure 7: Yield components by OSS and fertilization treatment (error bars = SEM)</div>
    </div>
    
    <h3>8.3 Nutrient Concentrations</h3>
    <div class="figure">
        <img src="data:image/png;base64,{img_to_base64('/home/ubuntu/analysis_output/figures/03_nutrient_concentrations_bars.png')}" alt="Nutrient Concentrations">
        <div class="figure-caption">Figure 8: Nutrient concentrations by variety and fertilization treatment (error bars = SEM)</div>
    </div>
    
    <h3>8.4 Nutrient-Yield Relationships</h3>
    <div class="figure">
        <img src="data:image/png;base64,{img_to_base64('/home/ubuntu/analysis_output/figures/04_nutrient_yield_scatterplots.png')}" alt="Nutrient-Yield Relationships">
        <div class="figure-caption">Figure 9: Scatterplots showing relationships between nutrient variables and pod yield, colored by OSS treatment</div>
    </div>
    
    <h3>8.5 Nutrient Correlation Heatmap</h3>
    <div class="figure">
        <img src="data:image/png;base64,{img_to_base64('/home/ubuntu/analysis_output/figures/05_nutrient_correlation_heatmap.png')}" alt="Correlation Heatmap">
        <div class="figure-caption">Figure 10: Correlation matrix for nutrient concentrations and uptake variables</div>
    </div>
</div>

<div class="section" id="conclusions">
    <h2>9. Conclusions and Recommendations</h2>
    
    <h3>Main Findings:</h3>
    <ol>
        <li><strong>Limited Main Effects:</strong> The three-way ANOVA revealed relatively few significant main effects at the conventional α = 0.05 level, which may be attributed to the small sample size (n=24) and high variability typical of field experiments.</li>
        
        <li><strong>Variety Differences:</strong> Variety showed the most consistent effects among the main factors, affecting several response variables.</li>
        
        <li><strong>OSS-Variety Interactions:</strong> The comparison of +OSS vs -OSS conditions within each variety revealed {len(var_oss[var_oss['p_value'] < 0.05])} significant differences, suggesting that shrub presence has variety-specific effects.</li>
        
        <li><strong>Fertilization Response:</strong> The enhanced fertilization treatment (T2) showed {len(t2_vs_t0[t2_vs_t0['p_value'] < 0.05])} significant improvements compared to the control (T0), though responses varied by variety.</li>
        
        <li><strong>Nutrient Patterns:</strong> PCA revealed that the first two components explain {pca_variance.iloc[:2]['Variance_Explained'].sum()*100:.1f}% of the variance in nutrient data, indicating coordinated nutrient responses across treatments.</li>
    </ol>
    
    <h3>Recommendations for Publication:</h3>
    <ul>
        <li>Consider reporting results at α = 0.10 given the small sample size and exploratory nature of the study</li>
        <li>Emphasize effect sizes (partial η²) alongside p-values to assess practical significance</li>
        <li>Replace ad-hoc t-tests with model-based contrasts for consistency with the factorial ANOVA framework</li>
        <li>Highlight the exploratory nature of multivariate analyses given the limited sample size</li>
        <li>Consider data transformations for variables showing clear violations of ANOVA assumptions (see diagnostic plots)</li>
    </ul>
    
    <h3>Study Limitations:</h3>
    <ul>
        <li>Small sample size (n=2 per treatment combination) limits statistical power</li>
        <li>Only two replications may not adequately capture field variability</li>
        <li>Multiple testing conducted without universal FDR correction (though applied within specific comparison sets)</li>
    </ul>
</div>

<div class="footer">
    <p><strong>Supplementary Materials:</strong> All detailed tables, raw data, and additional figures are available in:</p>
    <p>/home/ubuntu/analysis_output/tables/ and /home/ubuntu/analysis_output/figures/</p>
    <hr>
    <p>Statistical analysis performed using Python (pandas, statsmodels, scikit-learn, scipy)</p>
    <p>Report generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
</div>

</body>
</html>
"""

# Save HTML report
with open('/home/ubuntu/analysis_output/Comprehensive_Statistical_Report.html', 'w') as f:
    f.write(html_content)

print("\n✓ Comprehensive HTML report generated successfully!")
print("\nReport saved to: /home/ubuntu/analysis_output/Comprehensive_Statistical_Report.html")
print("\n" + "="*80)
print("ALL ANALYSES COMPLETE")
print("="*80)

