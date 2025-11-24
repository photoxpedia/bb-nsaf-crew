# BB-NSAF-Crew Architecture

## System Overview

BB-NSAF-Crew is a fully autonomous web automation system that combines multiple advanced AI frameworks to create a self-improving, cognitively-aware automation agent.

```
┌─────────────────────────────────────────────────────────────┐
│                    BB-NSAF-Crew                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────┐    ┌──────────────┐    ┌─────────────┐   │
│  │   CrewAI    │    │ Bolor-Brain  │    │    NSAF     │   │
│  │ Multi-Agent │◄──►│ Cognitive    │◄──►│ Evolution   │   │
│  │ Framework   │    │ Memory       │    │ Engine      │   │
│  └─────────────┘    └──────────────┘    └─────────────┘   │
│         ▲                   ▲                   ▲         │
│         │                   │                   │         │
│         ▼                   ▼                   ▼         │
│  ┌─────────────────────────────────────────────────────┐   │
│  │            Playwright Engine                        │   │
│  │         (Web Automation Layer)                      │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. CrewAI Multi-Agent System

**Purpose**: Orchestrates specialized agents for different automation tasks

**Agents:**
- **NavigatorAgent**: Web navigation and element discovery
- **ExecutorAgent**: Action execution and verification
- **MemoryAgent**: Learning and pattern recognition  
- **StrategyAgent**: Task planning and optimization

**Key Features:**
- Agent collaboration and delegation
- Task decomposition and planning
- Performance monitoring and adaptation

### 2. Bolor-Brain MCP (Cognitive Memory)

**Purpose**: Provides human-like memory systems for learning and adaptation

**Memory Systems:**
- **Working Memory**: Active task context and immediate goals
- **Episodic Memory**: Past interaction sequences and outcomes
- **Semantic Memory**: Domain knowledge and patterns
- **Procedural Memory**: Automation skills and techniques
- **Emotional Memory**: Success/failure associations

**Key Features:**
- Vector embeddings for semantic similarity
- Memory consolidation and decay
- Cross-memory connection discovery
- Multi-modal memory support

### 3. NSAF Evolution Engine

**Purpose**: Self-improving agent architectures through evolutionary algorithms

**Components:**
- **Meta-Agent Evolution**: Architecture optimization
- **Strategy Evolution**: Adaptive planning algorithms
- **Performance Analysis**: Fitness evaluation and selection

**Key Features:**
- Genetic algorithm optimization
- Architecture complexity adaptation
- Performance-based parameter tuning
- Historical effectiveness analysis

### 4. Playwright Engine

**Purpose**: Robust web automation with intelligent element discovery

**Capabilities:**
- Multi-strategy element finding
- Robust action execution with retries
- Visual and accessibility-aware interaction
- Performance monitoring and optimization

**Discovery Strategies:**
- Text content matching
- ARIA labels and roles
- CSS selectors and XPath
- Test ID and placeholder attributes

## Data Flow Architecture

```
User Task Request
        │
        ▼
┌─────────────────┐
│ Strategy Agent  │ ◄─── Memory Retrieval
│ (Task Planning) │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐      ┌──────────────────┐
│ Navigator Agent │ ◄───►│ Cognitive Memory │
│ (Page Analysis) │      │ (Pattern Match)  │
└─────────┬───────┘      └──────────────────┘
          │
          ▼
┌─────────────────┐      ┌──────────────────┐
│ Executor Agent  │ ◄───►│ Playwright Engine│
│ (Action Exec)   │      │ (Browser Control)│
└─────────┬───────┘      └──────────────────┘
          │
          ▼
┌─────────────────┐      ┌──────────────────┐
│ Memory Agent    │ ────►│ NSAF Evolution   │
│ (Learning)      │      │ (Optimization)   │
└─────────────────┘      └──────────────────┘
          │
          ▼
    Memory Storage
```

## Memory Architecture

### Memory Types and Storage

```
Working Memory     Episodic Memory     Semantic Memory
     (RAM)            (Events)          (Knowledge)
┌─────────────┐   ┌─────────────────┐  ┌─────────────────┐
│ Current     │   │ Task History    │  │ Domain Patterns │
│ Context     │   │ Interactions    │  │ Element Types   │
│ Active      │   │ Success/Fail    │  │ Page Structures │
│ Goals       │   │ Timestamps      │  │ Best Practices  │
└─────────────┘   └─────────────────┘  └─────────────────┘
                                              │
Procedural Memory     Emotional Memory        │
  (Skills)              (Associations)        │
┌─────────────────┐  ┌─────────────────┐     │
│ Element Finding │  │ Success States  │     │
│ Click Patterns  │  │ Failure Modes   │     │
│ Text Extraction │  │ Confidence      │     │
│ Navigation      │  │ Preferences     │     │
└─────────────────┘  └─────────────────┘     │
                                              │
                    ┌─────────────────────────┘
                    ▼
               Vector Embeddings
           ┌─────────────────────────┐
           │ Semantic Similarity     │
           │ Content Clustering      │
           │ Pattern Recognition     │
           │ Cross-Memory Links      │
           └─────────────────────────┘
```

### Memory Operations

1. **Storage Flow:**
   ```
   Event/Experience → Content Analysis → Memory Type Classification → 
   Embedding Generation → Cross-Reference Creation → Persistence
   ```

2. **Retrieval Flow:**
   ```
   Query → Embedding Generation → Similarity Search → 
   Relevance Ranking → Memory Activation → Context Assembly
   ```

3. **Consolidation Flow:**
   ```
   Periodic Trigger → Access Pattern Analysis → 
   Strength Adjustment → Connection Discovery → Memory Merger
   ```

## Evolution Architecture

### NSAF Components

```
Population Management    Fitness Evaluation    Selection & Breeding
┌───────────────────┐   ┌─────────────────┐   ┌────────────────────┐
│ Agent Pool        │   │ Performance     │   │ Genetic Operators  │
│ - Architectures   │   │ Metrics         │   │ - Crossover        │
│ - Parameters      │───│ - Success Rate  │───│ - Mutation         │
│ - Strategies      │   │ - Efficiency    │   │ - Selection        │
│                   │   │ - Adaptability  │   │ - Replacement      │
└───────────────────┘   └─────────────────┘   └────────────────────┘
```

### Evolution Process

1. **Initialization:** Create diverse agent population
2. **Evaluation:** Run tasks and measure performance
3. **Selection:** Choose high-performing agents
4. **Breeding:** Create new agents through crossover/mutation
5. **Integration:** Deploy evolved agents into active system
6. **Monitoring:** Track improvement over generations

## Integration Points

### MCP Protocol Communication

```
BB-NSAF-Crew ◄──► Bolor-Brain MCP ◄──► Memory Storage
     │                                      │
     │              JSON-RPC                │
     ▼                                      ▼
NSAF MCP ◄──────► Evolution Engine ◄──► Agent Pool
```

### CrewAI Agent Communication

```
Strategy Agent ◄──► Navigator Agent ◄──► Memory Agent
     │                     │                   │
     ▼                     ▼                   ▼
Task Plan            Element Discovery    Pattern Learning
     │                     │                   │
     └─────────────────────┼───────────────────┘
                           ▼
                   Executor Agent
                           │
                           ▼
                   Action Execution
```

## Performance Optimization

### Adaptive Systems

1. **Memory System:**
   - Dynamic memory type selection
   - Relevance-based retrieval ranking
   - Automatic memory consolidation

2. **Evolution Engine:**
   - Performance-based parameter tuning
   - Architecture complexity adaptation
   - Fitness function optimization

3. **Playwright Engine:**
   - Element discovery strategy learning
   - Action timing optimization
   - Error recovery pattern development

### Monitoring and Metrics

```
Performance Metrics Collection
             │
    ┌────────┼────────┐
    │        │        │
Success    Timing   Resource
Rates      Data     Usage
    │        │        │
    └────────┼────────┘
             │
    ┌────────▼────────┐
    │  Analytics      │
    │  Dashboard      │
    │                 │
    │ • Trends        │
    │ • Patterns      │
    │ • Insights      │
    │ • Predictions   │
    └─────────────────┘
```

## Scalability Architecture

### Horizontal Scaling

- Multiple browser instances
- Distributed memory storage
- Parallel evolution cycles
- Load-balanced task execution

### Vertical Optimization

- Memory usage optimization
- CPU-efficient algorithms
- I/O operation minimization
- Cache-friendly data structures

## Security and Privacy

### Data Protection

1. **Local Storage**: All memory data stored locally
2. **Encryption**: Sensitive data encrypted at rest
3. **Access Control**: Role-based memory access
4. **Data Retention**: Configurable memory decay policies

### Isolation

1. **Browser Sandboxing**: Isolated browser contexts
2. **Memory Partitioning**: Separate memory spaces per session
3. **Process Isolation**: Component isolation for security

This architecture enables BB-NSAF-Crew to provide autonomous, adaptive, and continuously improving web automation capabilities through the synergistic integration of advanced AI frameworks.