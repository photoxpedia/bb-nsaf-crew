# BB-NSAF-Crew Architecture

## Overview

BB-NSAF-Crew is a sophisticated autonomous web automation system that combines multiple AI frameworks to create an intelligent, self-improving agent. The architecture is built on four core pillars:

1. **Multi-Agent Coordination** (CrewAI)
2. **Cognitive Memory System** (Bolor-Brain MCP)
3. **Evolutionary Optimization** (NSAF)
4. **Web Automation Engine** (Playwright)

## System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI[CLI Interface]
        API[Python API]
    end
    
    subgraph "Application Layer"
        Main[BB-NSAF-Crew Main]
        Config[Configuration Manager]
    end
    
    subgraph "Agent Coordination Layer"
        Crew[Multi-Agent Crew]
        Nav[Navigator Agent]
        Exec[Executor Agent]
        Mem[Memory Agent]
        Strat[Strategy Agent]
    end
    
    subgraph "Cognitive Memory Layer"
        Brain[Bolor-Brain MCP]
        WorkMem[Working Memory]
        EpiMem[Episodic Memory]
        SemMem[Semantic Memory]
        ProcMem[Procedural Memory]
        EmotMem[Emotional Memory]
    end
    
    subgraph "Evolution Layer"
        NSAF[NSAF Engine]
        Optimizer[Agent Optimizer]
        Fitness[Fitness Functions]
    end
    
    subgraph "Automation Layer"
        Engine[Playwright Engine]
        Browser[Browser Control]
        Elements[Element Discovery]
        Actions[Action Execution]
    end
    
    CLI --> Main
    API --> Main
    Main --> Config
    Main --> Crew
    Main --> Brain
    Main --> NSAF
    Main --> Engine
    
    Crew --> Nav
    Crew --> Exec
    Crew --> Mem
    Crew --> Strat
    
    Brain --> WorkMem
    Brain --> EpiMem
    Brain --> SemMem
    Brain --> ProcMem
    Brain --> EmotMem
    
    NSAF --> Optimizer
    NSAF --> Fitness
    
    Engine --> Browser
    Engine --> Elements
    Engine --> Actions
```

## Component Details

### Multi-Agent Coordination Layer

#### Navigator Agent
- **Purpose**: Intelligent web navigation and element discovery
- **Capabilities**:
  - Multiple element discovery strategies
  - Adaptive navigation patterns
  - Context-aware waiting strategies
  - Page structure analysis

#### Executor Agent
- **Purpose**: Reliable action execution with error recovery
- **Capabilities**:
  - Robust action execution
  - Automatic retry mechanisms
  - Error classification and handling
  - Performance monitoring

#### Memory Agent
- **Purpose**: Learning and pattern recognition from interactions
- **Capabilities**:
  - Experience processing
  - Pattern identification
  - Learning consolidation
  - Knowledge extraction

#### Strategy Agent
- **Purpose**: Adaptive planning and optimization
- **Capabilities**:
  - Dynamic task planning
  - Strategy adaptation
  - Performance-based optimization
  - Resource allocation

### Cognitive Memory System

#### Memory Types

1. **Working Memory**
   - Short-term task context
   - Active goals and state
   - Immediate decision factors
   - Session-specific data

2. **Episodic Memory**
   - Specific interaction sequences
   - Task execution histories
   - Success/failure experiences
   - Temporal event chains

3. **Semantic Memory**
   - General knowledge and patterns
   - Domain-specific information
   - Learned concepts and rules
   - Cross-domain insights

4. **Procedural Memory**
   - Automation skills and techniques
   - Action sequences and strategies
   - Optimization approaches
   - Best practices

5. **Emotional Memory**
   - Success/failure associations
   - Confidence levels
   - Risk assessments
   - Preference patterns

#### Memory Operations

- **Storage**: Vector embeddings with semantic indexing
- **Retrieval**: Similarity search with context awareness
- **Consolidation**: Pattern extraction and knowledge synthesis
- **Forgetting**: Selective memory pruning and optimization

### Evolutionary Optimization

#### NSAF Integration

The Neuro-Symbolic Autonomy Framework (NSAF) provides:

- **Architecture Evolution**: Dynamic agent structure optimization
- **Parameter Tuning**: Automated hyperparameter optimization
- **Strategy Evolution**: Adaptive planning algorithm improvement
- **Performance Optimization**: Continuous system enhancement

#### Fitness Functions

- **Task Success Rate**: Primary performance metric
- **Execution Efficiency**: Speed and resource utilization
- **Learning Effectiveness**: Knowledge acquisition rate
- **Robustness**: Error recovery and adaptation capability

### Web Automation Engine

#### Playwright Integration

- **Multi-Browser Support**: Chromium, Firefox, WebKit
- **Element Discovery**: CSS, XPath, text, accessibility selectors
- **Action Execution**: Click, type, scroll, navigate
- **State Management**: Page loading, network monitoring
- **Visual Capture**: Screenshots and visual debugging

#### Intelligent Features

- **Context-Aware Waiting**: Dynamic timeout adjustment
- **Element Strategy Fallbacks**: Multiple discovery approaches
- **Error Recovery**: Automatic retry with strategy adaptation
- **Performance Monitoring**: Real-time execution metrics

## Data Flow

### Task Execution Flow

1. **Task Input**: User provides natural language task description
2. **Strategy Planning**: Strategy Agent creates execution plan
3. **Memory Retrieval**: Relevant past experiences are recalled
4. **Navigation**: Navigator Agent guides web interactions
5. **Execution**: Executor Agent performs actions
6. **Learning**: Memory Agent processes outcomes
7. **Evolution**: NSAF optimizes future performance

### Memory Flow

1. **Experience Capture**: Raw interaction data collection
2. **Pattern Extraction**: Memory Agent identifies patterns
3. **Knowledge Encoding**: Vector embeddings generation
4. **Memory Storage**: Categorized storage in appropriate memory types
5. **Retrieval**: Context-based similarity search
6. **Application**: Memory-informed decision making

### Evolution Flow

1. **Performance Monitoring**: Continuous metric collection
2. **Fitness Evaluation**: Multi-dimensional performance assessment
3. **Strategy Generation**: NSAF generates optimization candidates
4. **Testing**: Candidate strategies are evaluated
5. **Selection**: Best-performing strategies are adopted
6. **Integration**: Evolved strategies are deployed

## Configuration Architecture

### Hierarchical Configuration

```yaml
system:
  session_id: auto-generated
  log_level: INFO
  
playwright:
  browser: chromium
  headless: true
  timeout: 30000
  
memory:
  storage_path: ./memory_storage
  embedding_model: all-MiniLM-L6-v2
  max_memories: 10000
  
nsaf:
  population_size: 10
  generations: 5
  mutation_rate: 0.2
  crossover_rate: 0.7
  
agents:
  navigator:
    discovery_strategies: [css, xpath, text, accessibility]
    max_retries: 3
  executor:
    action_timeout: 10000
    verify_actions: true
```

## Performance Characteristics

### Scalability

- **Memory**: Handles 10K+ memories with sub-second retrieval
- **Agents**: Supports concurrent multi-agent execution
- **Evolution**: Processes multiple optimization cycles
- **Browser**: Manages multiple browser contexts

### Reliability

- **Error Recovery**: Automatic retry and fallback strategies
- **State Management**: Robust session and context handling
- **Memory Persistence**: Durable storage across restarts
- **Performance Monitoring**: Real-time health checks

### Efficiency

- **Memory Optimization**: Intelligent caching and indexing
- **Action Optimization**: Minimal wait times and efficient execution
- **Resource Management**: Controlled browser and memory usage
- **Parallel Processing**: Concurrent agent operations

## Security Considerations

### Data Privacy

- **Local Storage**: All memory data stored locally
- **No External Transmission**: Memory data never sent to external services
- **Configurable Retention**: User-controlled memory retention policies

### Execution Safety

- **Sandboxed Browsers**: Isolated browser execution environments
- **Action Validation**: Pre-execution action safety checks
- **Resource Limits**: Controlled system resource usage
- **Error Containment**: Isolated error handling and recovery

## Extension Points

### Custom Agents

- **Agent Base Classes**: Extensible agent framework
- **Plugin Architecture**: Modular agent development
- **Configuration Integration**: Seamless config management

### Memory Extensions

- **Custom Memory Types**: User-defined memory categories
- **Alternative Storage**: Pluggable storage backends
- **Enhanced Retrieval**: Custom similarity functions

### Evolution Strategies

- **Custom Fitness Functions**: Domain-specific optimization
- **Alternative Algorithms**: Pluggable evolution strategies
- **Multi-Objective Optimization**: Complex fitness landscapes