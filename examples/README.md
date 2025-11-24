# BB-NSAF-Crew Examples

This directory contains example scripts demonstrating the capabilities of BB-NSAF-Crew.

## Examples

### 1. Basic Navigation (`basic_navigation.py`)

Demonstrates fundamental web automation capabilities:
- Navigate to Wikipedia
- Extract links from pages
- Take screenshots
- Basic performance monitoring

**Usage:**
```bash
python3 examples/basic_navigation.py
```

**What you'll see:**
- Browser opens and navigates to Wikipedia
- System extracts all links from the page
- Screenshot is captured
- Performance metrics are displayed

### 2. Advanced Learning (`advanced_learning.py`)

Demonstrates cognitive memory and evolutionary learning:
- Multiple navigation tasks for pattern learning
- Information extraction with memory consolidation
- NSAF evolution cycles
- Adaptive performance optimization

**Usage:**
```bash
python3 examples/advanced_learning.py
```

**What you'll see:**
- System learns from repeated tasks
- Memory systems store and retrieve experiences
- Agent architectures evolve based on performance
- Detailed learning analytics

## Key Features Demonstrated

### Cognitive Memory Systems
- **Working Memory**: Current task context
- **Episodic Memory**: Task execution history
- **Semantic Memory**: Domain knowledge and patterns
- **Procedural Memory**: Learned skills and techniques
- **Emotional Memory**: Success/failure associations

### NSAF Evolution
- **Agent Evolution**: Self-improving architectures
- **Performance Optimization**: Adaptive parameter tuning
- **Strategy Learning**: Pattern recognition and adaptation

### Playwright Integration
- **Multi-strategy Element Discovery**: Text, CSS, XPath, accessibility
- **Robust Action Execution**: Retry logic and error handling
- **Performance Monitoring**: Success rates and timing analysis

## Running Examples

1. **Ensure Dependencies Are Installed:**
   ```bash
   cd bb-nsaf-crew
   source venv/bin/activate  # If using virtual environment
   ```

2. **Verify MCP Servers:**
   Make sure both NSAF and Bolor-Brain MCP servers are available:
   ```bash
   ls ../nsaf-mcp-server
   ls ../Bolor-Brain-MCP
   ```

3. **Run Examples:**
   ```bash
   python3 examples/basic_navigation.py
   python3 examples/advanced_learning.py
   ```

## Customizing Examples

### Configuration
Modify the configuration in examples to suit your needs:

```python
config = get_config()
config.playwright.headless = True  # Run headlessly
config.playwright.browser = "firefox"  # Use Firefox
config.nsaf.evolution_enabled = False  # Disable evolution
```

### Custom Tasks
Create your own tasks by calling:

```python
result = await crew.execute_task(
    "Your custom task description",
    {"custom": "context", "parameters": "here"}
)
```

### Memory Analysis
Access memory insights:

```python
status = await crew.get_system_status()
memory_insights = status.get("memory_insights", {})
evolution_data = status.get("evolution_insights", {})
```

## Expected Outputs

### Console Output
- Real-time task execution progress
- Success/failure indicators
- Performance metrics
- Memory and evolution statistics

### File Outputs
- **Screenshots**: `./screenshots/` directory
- **Logs**: `./logs/` directory
- **Memory Data**: `./memory_storage/` directory
- **Evolution Results**: `./experiments/` directory

## Troubleshooting

### Common Issues

1. **MCP Server Not Found:**
   ```
   Warning: NSAF MCP server not found at ../nsaf-mcp-server
   ```
   - Ensure NSAF and Bolor-Brain repos are in parent directory
   - Check paths in `config.py`

2. **Playwright Browser Issues:**
   ```bash
   playwright install  # Reinstall browsers
   ```

3. **Memory Initialization Failed:**
   - Check that Python dependencies are installed
   - Verify file permissions in `memory_storage/` directory

### Debug Mode
Run with debug logging:

```bash
DEBUG=true python3 examples/basic_navigation.py
```

### Performance Issues
- Reduce population size: `config.nsaf.population_size = 3`
- Disable evolution: `config.nsaf.evolution_enabled = False`
- Use headless mode: `config.playwright.headless = True`

## Next Steps

After running the examples:

1. **Explore Custom Tasks**: Create domain-specific automation tasks
2. **Extend Memory Systems**: Add custom memory types and patterns  
3. **Develop Agent Strategies**: Create specialized agent behaviors
4. **Monitor Evolution**: Analyze how the system improves over time

For more advanced usage, see the main documentation in the project root.