#!/bin/bash
# BB-NSAF-Crew Installation Script

set -e

echo "🚀 Installing BB-NSAF-Crew Autonomous Playwright Agent"
echo "=================================================="

# Check Python version
python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "✓ Python version: $python_version"

if [[ $(echo "$python_version >= 3.8" | bc -l) -eq 0 ]]; then
    echo "❌ Error: Python 3.8 or higher is required"
    exit 1
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install requirements
echo "📥 Installing Python dependencies..."
pip install -r requirements.txt

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
playwright install

# Verify NSAF and Bolor-Brain paths
echo "🔍 Verifying MCP dependencies..."

NSAF_PATH="../nsaf-mcp-server"
BRAIN_PATH="../Bolor-Brain-MCP"

if [ ! -d "$NSAF_PATH" ]; then
    echo "⚠️  Warning: NSAF MCP server not found at $NSAF_PATH"
    echo "   Please ensure nsaf-mcp-server is installed in the parent directory"
fi

if [ ! -d "$BRAIN_PATH" ]; then
    echo "⚠️  Warning: Bolor-Brain MCP not found at $BRAIN_PATH"
    echo "   Please ensure Bolor-Brain-MCP is installed in the parent directory"
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p logs
mkdir -p memory_storage
mkdir -p experiments
mkdir -p screenshots

# Run validation
echo "🧪 Running validation tests..."
python3 -c "
import sys
import asyncio
from config import get_config

async def validate():
    try:
        config = get_config()
        print('✓ Configuration loaded successfully')
        
        # Test imports
        from agents import AutonomousPlaywrightCrew
        from brain_integration import CognitiveMemoryManager
        from nsaf_integration import NSAFEvolutionEngine
        from playwright_engine import PlaywrightEngine
        
        print('✓ All modules imported successfully')
        print('✓ BB-NSAF-Crew installation validated')
        
        return True
        
    except Exception as e:
        print(f'❌ Validation failed: {e}')
        return False

if asyncio.run(validate()):
    print('🎉 Installation completed successfully!')
    print('')
    print('Quick start:')
    print('  source venv/bin/activate')
    print('  python3 main.py --help')
else:
    print('❌ Installation validation failed')
    sys.exit(1)
"

# Set up development tools (optional)
if [ "$1" = "--dev" ]; then
    echo "🛠️  Installing development tools..."
    pip install pytest pytest-asyncio black flake8 mypy
    echo "✓ Development tools installed"
fi

echo ""
echo "🎉 BB-NSAF-Crew installation completed!"
echo ""
echo "To get started:"
echo "  1. source venv/bin/activate"
echo "  2. python3 main.py run-task \"Navigate to example.com and extract all links\""
echo ""
echo "For help:"
echo "  python3 main.py --help"