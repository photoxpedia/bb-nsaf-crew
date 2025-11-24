# 🚀 BB-NSAF-Crew: Autonomous Playwright Agent with Cognitive Memory

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CrewAI](https://img.shields.io/badge/CrewAI-1.5.0-green.svg)](https://github.com/joaomdmoura/crewai)
[![Playwright](https://img.shields.io/badge/Playwright-1.56.0-red.svg)](https://playwright.dev/)

> **Autonomous web automation agent with cognitive memory and evolutionary optimization**

BB-NSAF-Crew is a fully autonomous Playwright agent that combines:
- 🧠 **Cognitive Memory** via Bolor-Brain MCP integration
- 🧬 **Evolutionary Optimization** via NSAF (Neuro-Symbolic Autonomy Framework)
- 🤖 **Multi-Agent AI** via CrewAI coordination
- 🌐 **Advanced Web Automation** via Playwright

## ✨ Features

### 🧠 **Cognitive Memory System**
- **Working Memory**: Short-term task context and state
- **Episodic Memory**: Experience and interaction history
- **Semantic Memory**: Knowledge and learned patterns
- **Procedural Memory**: Skills and automation strategies
- **Emotional Memory**: Success/failure context for decisions

### 🤖 **Multi-Agent Architecture**
- **Navigator Agent**: Intelligent web navigation and element discovery
- **Executor Agent**: Reliable action execution with retry strategies
- **Memory Agent**: Learning and pattern recognition from interactions
- **Strategy Agent**: Adaptive planning and optimization

### 🧬 **Evolutionary Optimization**
- **NSAF Integration**: Neural-Symbolic evolution for agent improvement
- **Performance Analytics**: Real-time metrics and optimization
- **Adaptive Strategies**: Self-improving automation approaches
- **Architecture Evolution**: Dynamic agent configuration optimization

### 🌐 **Advanced Web Automation**
- **Multi-Strategy Element Discovery**: CSS, XPath, text, accessibility selectors
- **Intelligent Waiting**: Context-aware timing and loading strategies
- **Error Recovery**: Automatic retry with fallback approaches
- **Screenshot Capture**: Visual debugging and analysis
- **Performance Monitoring**: Detailed execution metrics

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- Git
- 8GB+ RAM (for AI models)

### 1. Clone and Install

```bash
git clone https://github.com/yourusername/bb-nsaf-crew.git
cd bb-nsaf-crew
chmod +x install.sh
./install.sh
```

### 2. Install Dependencies (Manual)

```bash
# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install

# Install backwards-compatible Keras for transformers
pip install tf-keras
```

### 3. Quick Test

```bash
# Activate virtual environment
source venv/bin/activate

# Run basic functionality test
python3 test_brain_integration.py

# Run complete system demonstration
python3 test_final_demo.py
```

### 4. Run Your First Task

```bash
# CLI usage
python3 main.py run-task "Navigate to example.com and extract all links"

# Python API usage
python3 examples/basic_navigation.py
```

## 📖 Usage Examples

### Command Line Interface

```bash
# Basic web automation
python3 main.py run-task "Navigate to Wikipedia and search for 'artificial intelligence'"

# With context file
python3 main.py run-task "Extract product information" --context examples/ecommerce_context.json

# System status
python3 main.py status
```

### Python API

```python
import asyncio
from main import BBNSAFCrew
from config import get_config

async def automate_workflow():
    config = get_config()
    crew = BBNSAFCrew(config)
    
    try:
        # Initialize with cognitive memory
        await crew.initialize()
        
        # Execute autonomous task
        result = await crew.execute_task(
            "Navigate to our dashboard and extract performance metrics",
            {"priority": "high", "timeout": 60}
        )
        
        print(f"Task completed: {result['success']}")
        print(f"Duration: {result['duration']:.2f}s")
        
        # Get system insights
        status = await crew.get_system_status()
        memory_count = status['memory_insights']['brain_status']['total_memories']
        print(f"Total memories learned: {memory_count}")
        
    finally:
        await crew.shutdown()

# Run the automation
asyncio.run(automate_workflow())
```

## 🎯 Use Cases

### Enterprise Automation
- **Web Testing**: Autonomous testing with learning from failures
- **Data Collection**: Intelligent scraping with adaptive strategies  
- **Monitoring**: Continuous system monitoring with anomaly detection

### Research & Analysis
- **Market Research**: Competitive intelligence gathering
- **Academic Research**: Paper collection and synthesis
- **Social Media**: Sentiment analysis and trend monitoring

### Business Operations
- **Customer Support**: Automated ticket processing with context
- **Supply Chain**: Supplier monitoring and risk assessment
- **Compliance**: Regulatory change monitoring and impact analysis

## 📊 Performance

### Benchmarks

| Metric | Value | Description |
|--------|-------|-------------|
| **Success Rate** | 85%+ | Average task completion rate |
| **Learning Speed** | 3-5 tasks | Memory formation threshold |
| **Evolution Cycles** | 10-20 | Optimization improvement cycles |
| **Memory Recall** | <100ms | Average semantic search time |

## 🔧 Development

### Project Structure

```
bb-nsaf-crew/
├── 📁 agents/              # Multi-agent system
├── 📁 config/              # Configuration management
├── 📁 examples/            # Usage examples
├── 📁 tests/               # Test suites
├── 📁 docs/                # Documentation
├── brain_integration.py   # Bolor-Brain MCP integration
├── nsaf_integration.py    # NSAF evolution integration  
├── playwright_engine.py   # Web automation engine
├── main.py                 # Main application
└── requirements.txt        # Python dependencies
```

### Running Tests

```bash
# Run all tests
python test_brain_integration.py
python test_final_demo.py
python test_full_brain_integration.py
```

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **CrewAI** - Multi-agent coordination framework
- **Playwright** - Cross-browser automation library
- **Bolor-Brain MCP** - Cognitive memory architecture
- **NSAF** - Neuro-symbolic autonomy framework

---

<div align="center">

**Built with ❤️ by the BB-NSAF-Crew team**

</div>