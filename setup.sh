#!/bin/bash
# Project Scout - Setup Script
# Run this after cloning the repo to set up the environment and generate SKILLS.md

set -e

PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$PROJECT_ROOT/venv"
TEMPLATE="$PROJECT_ROOT/SKILLS.template.md"
OUTPUT="$PROJECT_ROOT/SKILLS.md"

echo "============================================================"
echo "Project Scout - Setup"
echo "============================================================"
echo "Install location: $PROJECT_ROOT"
echo ""

# Step 1: Create virtual environment
if [ -d "$VENV_DIR" ]; then
    echo "[1/3] Virtual environment already exists, skipping..."
else
    echo "[1/3] Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
fi

# Step 2: Install dependencies
echo "[2/3] Installing dependencies..."
"$VENV_DIR/bin/pip" install -q -r "$PROJECT_ROOT/requirements.txt"

# Step 3: Generate SKILLS.md from template
echo "[3/3] Generating SKILLS.md..."
sed "s|__PROJECT_ROOT__|$PROJECT_ROOT|g" "$TEMPLATE" > "$OUTPUT"

echo ""
echo "============================================================"
echo "Setup complete!"
echo "============================================================"
echo ""
echo "How to use:"
echo "  1. In any Claude conversation, say:"
echo "     \"按照 $OUTPUT 来，帮我调研下 XXX\""
echo ""
echo "  2. Or copy the content of SKILLS.md into your project's CLAUDE.md"
echo ""
echo "  3. Or run directly:"
echo "     \"$VENV_DIR/bin/python3\" \"$PROJECT_ROOT/tools/scout.py\" \\"
echo "       --query \"your project idea\" \\"
echo "       --keywords \"keyword1,keyword2\" --limit 10"
echo ""
