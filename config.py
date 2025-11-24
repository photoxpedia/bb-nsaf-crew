"""
Configuration management for BB-NSAF-Crew
"""
import os
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

@dataclass
class MCPConfig:
    """MCP Server Configuration"""
    bolor_brain_path: str = "../Bolor-Brain-MCP"
    nsaf_path: str = "../nsaf-mcp-server"
    storage_path: str = "./memory_storage"
    
@dataclass 
class CrewConfig:
    """CrewAI Configuration"""
    max_agents: int = 4
    max_iterations: int = 10
    timeout: int = 300  # seconds
    verbose: bool = True
    memory_enabled: bool = True
    
@dataclass
class PlaywrightConfig:
    """Playwright Configuration"""
    browser: str = "chromium"  # chromium, firefox, webkit
    headless: bool = False
    timeout: int = 30000  # milliseconds
    slow_mo: int = 100  # milliseconds
    viewport: Dict[str, int] = field(default_factory=lambda: {"width": 1920, "height": 1080})
    
@dataclass
class NSAFConfig:
    """NSAF Evolution Configuration"""
    population_size: int = 10
    generations: int = 5
    mutation_rate: float = 0.2
    crossover_rate: float = 0.7
    architecture_complexity: str = "medium"  # simple, medium, complex
    evolution_enabled: bool = True
    
@dataclass
class MemoryConfig:
    """Memory System Configuration"""
    working_memory_size: int = 10
    episodic_retention_days: int = 30
    semantic_consolidation_threshold: int = 5
    procedural_success_threshold: float = 0.8
    emotional_decay_rate: float = 0.1
    embedding_model: str = "all-MiniLM-L6-v2"
    
@dataclass
class Config:
    """Main Configuration"""
    mcp: MCPConfig = field(default_factory=MCPConfig)
    crew: CrewConfig = field(default_factory=CrewConfig)
    playwright: PlaywrightConfig = field(default_factory=PlaywrightConfig)
    nsaf: NSAFConfig = field(default_factory=NSAFConfig)
    memory: MemoryConfig = field(default_factory=MemoryConfig)
    
    # Environment specific
    debug: bool = field(default_factory=lambda: os.getenv("DEBUG", "false").lower() == "true")
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
    
    def __post_init__(self):
        """Post-initialization setup"""
        # Create necessary directories
        Path(self.mcp.storage_path).mkdir(parents=True, exist_ok=True)
        Path("./logs").mkdir(exist_ok=True)
        Path("./experiments").mkdir(exist_ok=True)
        
        # Validate paths
        if not Path(self.mcp.bolor_brain_path).exists():
            raise FileNotFoundError(f"Bolor-Brain MCP path not found: {self.mcp.bolor_brain_path}")
        if not Path(self.mcp.nsaf_path).exists():
            raise FileNotFoundError(f"NSAF MCP path not found: {self.mcp.nsaf_path}")
    
    def get_env_config(self) -> Dict[str, Any]:
        """Get environment configuration for MCP servers"""
        return {
            "NSAF_PROJECT_PATH": str(Path(self.mcp.nsaf_path).absolute()),
            "BRAIN_STORAGE_PATH": str(Path(self.mcp.storage_path).absolute()),
            "NSAF_POPULATION_SIZE": str(self.nsaf.population_size),
            "NSAF_GENERATIONS": str(self.nsaf.generations),
            "NSAF_MUTATION_RATE": str(self.nsaf.mutation_rate),
            "NSAF_CROSSOVER_RATE": str(self.nsaf.crossover_rate),
            "NSAF_ARCHITECTURE_COMPLEXITY": self.nsaf.architecture_complexity,
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            "mcp": self.mcp.__dict__,
            "crew": self.crew.__dict__,
            "playwright": self.playwright.__dict__,
            "nsaf": self.nsaf.__dict__,
            "memory": self.memory.__dict__,
            "debug": self.debug,
            "log_level": self.log_level
        }

def get_config() -> Config:
    """Get default configuration instance"""
    return Config()