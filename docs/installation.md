# Installation Guide

## System Requirements

### Minimum Requirements
- **Python**: 3.11 or higher
- **RAM**: 8GB (for AI models)
- **Disk Space**: 5GB (including models and dependencies)
- **OS**: macOS, Linux, or Windows 10/11

### Recommended Requirements
- **Python**: 3.11+
- **RAM**: 16GB+ 
- **Disk Space**: 10GB+
- **CPU**: Multi-core processor for parallel processing

## Installation Methods

### Method 1: Automated Installation (Recommended)

```bash
# Clone repository
git clone https://github.com/yourusername/bb-nsaf-crew.git
cd bb-nsaf-crew

# Run automated installer
chmod +x install.sh
./install.sh
```

The installer will:
- Create Python virtual environment
- Install all dependencies
- Download Playwright browsers
- Validate installation
- Set up development tools (if `--dev` flag used)

### Method 2: Manual Installation

#### Step 1: Clone Repository
```bash
git clone https://github.com/yourusername/bb-nsaf-crew.git
cd bb-nsaf-crew
```

#### Step 2: Create Virtual Environment
```bash
# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Linux/macOS
# OR
venv\Scripts\activate     # On Windows
```

#### Step 3: Install Dependencies
```bash
# Upgrade pip
pip install --upgrade pip setuptools wheel

# Install Python dependencies
pip install -r requirements.txt

# Install backward-compatible Keras
pip install tf-keras

# Install MCP SDK
pip install mcp
```

#### Step 4: Install Playwright Browsers
```bash
# Install browser binaries
playwright install

# Install system dependencies (Linux only)
sudo playwright install-deps  # Ubuntu/Debian
```

#### Step 5: Verify Installation
```bash
# Test basic functionality
python3 test_brain_integration.py

# Test complete system
python3 test_final_demo.py
```

## Dependency Setup

### Core Dependencies
- **CrewAI**: Multi-agent coordination framework
- **Playwright**: Cross-browser automation
- **Sentence-Transformers**: Semantic embeddings
- **NumPy**: Numerical computing
- **TensorFlow**: Machine learning framework

### Optional Dependencies
```bash
# Development tools
pip install black flake8 mypy pytest

# Enhanced AI models
pip install transformers torch

# Advanced analytics
pip install matplotlib seaborn
```

## MCP Server Setup

### Bolor-Brain MCP
```bash
# Clone Bolor-Brain MCP (parallel directory)
cd ..
git clone https://github.com/yourusername/Bolor-Brain-MCP.git
cd bb-nsaf-crew
```

### NSAF MCP Server
```bash
# Clone NSAF MCP server (parallel directory) 
cd ..
git clone https://github.com/yourusername/nsaf-mcp-server.git
cd bb-nsaf-crew
```

## Configuration

### Environment Variables
Create `.env` file in project root:
```bash
# API Keys (optional)
ANTHROPIC_API_KEY=your_anthropic_key_here
OPENAI_API_KEY=your_openai_key_here

# MCP Paths
BOLOR_BRAIN_PATH=../Bolor-Brain-MCP
NSAF_MCP_PATH=../nsaf-mcp-server

# Storage Paths
MEMORY_STORAGE_PATH=./memory_storage
LOG_LEVEL=INFO

# Performance Settings
PLAYWRIGHT_TIMEOUT=30000
MEMORY_MAX_SIZE=10000
```

### Configuration File
The system uses `config.py` for settings:
```python
# Default configuration is loaded automatically
config = get_config()

# Customize as needed
config.playwright.headless = False  # Show browser
config.memory.embedding_model = "all-MiniLM-L6-v2"
config.nsaf.population_size = 20
```

## Validation

### Quick Validation
```bash
# Activate environment
source venv/bin/activate

# Run validation
python3 -c "
import asyncio
from config import get_config
from brain_integration import CognitiveMemoryManager

async def validate():
    config = get_config()
    memory = CognitiveMemoryManager(config)
    success = await memory.initialize()
    print('✅ Validation successful' if success else '❌ Validation failed')
    await memory.shutdown()

asyncio.run(validate())
"
```

### Full System Test
```bash
# Test brain integration
python3 test_brain_integration.py

# Test complete system
python3 test_full_brain_integration.py

# Test with mock memory (offline)
python3 test_final_demo.py
```

## Troubleshooting

### Common Issues

#### Python Version Issues
```bash
# Check Python version
python3 --version

# Install Python 3.11 on macOS
brew install python@3.11

# Install Python 3.11 on Ubuntu
sudo apt update
sudo apt install python3.11 python3.11-venv
```

#### Virtual Environment Issues
```bash
# Remove old virtual environment
rm -rf venv

# Create new virtual environment
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### Playwright Installation Issues
```bash
# Clear Playwright cache
rm -rf ~/.cache/ms-playwright

# Reinstall Playwright
pip uninstall playwright
pip install playwright
playwright install
```

#### Memory/Model Issues
```bash
# Clear model cache
rm -rf ~/.cache/huggingface
rm -rf ~/.cache/torch

# Reinstall transformers
pip uninstall sentence-transformers transformers
pip install sentence-transformers tf-keras
```

#### MCP Connection Issues
```bash
# Check MCP paths
ls -la ../Bolor-Brain-MCP/
ls -la ../nsaf-mcp-server/

# Test direct brain import
python3 -c "
import sys
sys.path.append('../Bolor-Brain-MCP')
import brain_mcp_server
print('✅ Direct brain import successful')
"
```

### Error Messages

#### "MCP SDK not available"
**Solution**: Install MCP SDK
```bash
pip install mcp
```

#### "tf-keras not found" 
**Solution**: Install backward-compatible Keras
```bash
pip install tf-keras
```

#### "Browser not found"
**Solution**: Install Playwright browsers
```bash
playwright install
```

#### "Memory path not found"
**Solution**: Create memory storage directory
```bash
mkdir -p memory_storage
mkdir -p logs
```

## Performance Optimization

### System Optimization
```bash
# Increase system limits (Linux/macOS)
ulimit -n 4096

# Set memory limits
export NODE_OPTIONS="--max-old-space-size=8192"
```

### Model Optimization
```python
# Use smaller embedding models for faster performance
config.memory.embedding_model = "all-MiniLM-L6-v2"  # Fast, good quality
# config.memory.embedding_model = "all-mpnet-base-v2"  # Slower, higher quality
```

### Browser Optimization
```python
# Use headless mode for better performance
config.playwright.headless = True

# Adjust timeout for your needs
config.playwright.timeout = 15000  # Faster timeout
```

## Development Setup

### Additional Development Tools
```bash
# Install with development dependencies
./install.sh --dev

# Or manually install development tools
pip install black flake8 mypy pytest pytest-asyncio
pip install pre-commit

# Set up pre-commit hooks
pre-commit install
```

### IDE Setup

#### VS Code
Install recommended extensions:
- Python
- Pylance
- Black Formatter
- GitLens

#### PyCharm
Configure:
- Python interpreter: `./venv/bin/python`
- Code style: Black
- Type checker: mypy

## Next Steps

After installation:

1. **Run Tests**: Validate everything works
2. **Try Examples**: Run `python3 examples/basic_navigation.py`
3. **Read Documentation**: Check `docs/` for detailed guides
4. **Join Community**: Participate in discussions and issues
5. **Start Building**: Create your first autonomous automation

## Getting Help

If you encounter issues:

1. **Check Documentation**: [docs/](../docs/)
2. **Search Issues**: [GitHub Issues](https://github.com/yourusername/bb-nsaf-crew/issues)
3. **Ask Questions**: [GitHub Discussions](https://github.com/yourusername/bb-nsaf-crew/discussions)
4. **Contact Support**: [bolor@ariunbolor.org](mailto:bolor@ariunbolor.org)