#!/bin/bash
# Run all analysis scripts sequentially

echo "Starting comprehensive statistical analysis..."
echo ""

python3 /home/ubuntu/02_descriptive_stats.py
python3 /home/ubuntu/03_anova_analysis.py
python3 /home/ubuntu/04_visualizations.py
python3 /home/ubuntu/05_regression_analysis.py
python3 /home/ubuntu/06_multivariate_analysis.py
python3 /home/ubuntu/07_generate_report.py

echo ""
echo "Analysis complete!"
