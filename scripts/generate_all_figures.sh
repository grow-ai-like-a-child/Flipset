#!/bin/bash
# Generate all figures for the paper
# This script runs all visualization scripts to generate the figures used in the paper

set -e  # Exit on error

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "📊 Generating all figures for FlipSet benchmark..."
echo "Project root: $PROJECT_ROOT"
echo ""

# Change to project root
cd "$PROJECT_ROOT"

# Create figures directory if it doesn't exist
mkdir -p figures

# 1. Figure 2: Error type distribution pie chart
echo "1️⃣  Generating Figure 2: Error type distribution pie chart..."
python3 code/visualization/plot_figure2_error_type_distribution.py

# 2. Figure 3: Control experiment plot
echo "2️⃣  Generating Figure 3: Control experiment plot..."
python3 code/visualization/plot_figure3_control_experiment.py

# 3. Figure 4: Egocentric vs Confusable scatter plot
echo "3️⃣  Generating Figure 4: Egocentric vs confusable scatter plot..."
python3 code/visualization/plot_figure4_egocentric_vs_confusable.py

# 4. Figure A1: Error curves by condition
echo "4️⃣  Generating Figure A1: Error curves by condition..."
python3 code/visualization/plot_figureA1_error_curves_by_condition.py

echo ""
echo "✅ Figure generation complete!"
echo "📁 All figures saved to: $PROJECT_ROOT/figures/"

