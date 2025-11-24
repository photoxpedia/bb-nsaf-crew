"""
BB-NSAF-Crew: Autonomous Playwright Agent
Main application integrating CrewAI, NSAF, Bolor-Brain MCP, and Playwright
"""
import asyncio
import json
import sys
import uuid
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path
from loguru import logger
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from config import Config, get_config
from agents import AutonomousPlaywrightCrew
from brain_integration import CognitiveMemoryManager
from nsaf_integration import NSAFEvolutionEngine, NSAFAgentOptimizer
from playwright_engine import PlaywrightEngine


class BBNSAFCrew:
    """Main BB-NSAF-Crew application"""
    
    def __init__(self, config: Optional[Config] = None):
        self.config = config or get_config()
        
        # Initialize components
        self.memory_manager = None
        self.evolution_engine = None
        self.agent_optimizer = None
        self.playwright_engine = None
        self.crew = None
        
        # Setup logging
        self._setup_logging()
        
        # Application state
        self.session_id = str(datetime.utcnow().strftime("%Y%m%d_%H%M%S"))
        self.is_initialized = False
        
        logger.info(f"BB-NSAF-Crew session {self.session_id} created")
    
    def _setup_logging(self):
        """Setup logging configuration"""
        logger.remove()  # Remove default handler
        
        # Console logging
        logger.add(
            sys.stdout,
            level=self.config.log_level,
            format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> | {message}"
        )
        
        # File logging
        log_file = Path("logs") / f"bb-nsaf-crew_{self.session_id}.log"
        log_file.parent.mkdir(exist_ok=True)
        
        logger.add(
            str(log_file),
            level="DEBUG",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name: <20} | {message}",
            rotation="100 MB"
        )
    
    async def initialize(self) -> bool:
        """Initialize all system components"""
        logger.info("Initializing BB-NSAF-Crew components...")
        
        try:
            # Initialize cognitive memory
            self.memory_manager = CognitiveMemoryManager(self.config)
            memory_success = await self.memory_manager.initialize()
            
            if not memory_success:
                logger.error("Failed to initialize cognitive memory system")
                return False
            
            # Initialize NSAF evolution engine
            self.evolution_engine = NSAFEvolutionEngine(self.config)
            self.agent_optimizer = NSAFAgentOptimizer(self.config, self.evolution_engine)
            
            # Initialize Playwright engine
            self.playwright_engine = PlaywrightEngine(self.config, self.memory_manager)
            playwright_success = await self.playwright_engine.initialize()
            
            if not playwright_success:
                logger.error("Failed to initialize Playwright engine")
                return False
            
            # Initialize CrewAI agents
            self.crew = AutonomousPlaywrightCrew(self.config)
            
            # Connect Playwright engine to crew
            self.crew.playwright_engine = self.playwright_engine
            
            self.is_initialized = True
            logger.info("BB-NSAF-Crew initialization completed successfully")
            
            return True
            
        except Exception as e:
            logger.error(f"Initialization failed: {e}")
            return False
    
    async def shutdown(self):
        """Shutdown all components gracefully"""
        logger.info("Shutting down BB-NSAF-Crew...")
        
        try:
            # Consolidate session learning
            if self.memory_manager:
                consolidation_result = await self.memory_manager.consolidate_session_learning()
                logger.info(f"Session learning consolidated: {consolidation_result.get('memories_created', 0)} memories")
            
            # Shutdown components in reverse order
            if self.playwright_engine:
                await self.playwright_engine.shutdown()
            
            if self.memory_manager:
                await self.memory_manager.shutdown()
            
            logger.info("BB-NSAF-Crew shutdown completed")
            
        except Exception as e:
            logger.error(f"Shutdown error: {e}")
    
    async def execute_task(self, task_description: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute a high-level task with full cognitive and evolutionary capabilities"""
        if not self.is_initialized:
            raise RuntimeError("System not initialized. Call initialize() first.")
        
        start_time = datetime.utcnow()
        task_id = str(uuid.uuid4())[:8]
        context = context or {}
        
        logger.info(f"[{task_id}] Executing task: {task_description}")
        
        # Store task start in working memory
        await self.memory_manager.store_working_context("task_execution", {
            "task_id": task_id,
            "description": task_description,
            "context": context,
            "start_time": start_time.isoformat()
        })
        
        task_result = {
            "task_id": task_id,
            "description": task_description,
            "context": context,
            "start_time": start_time.isoformat(),
            "success": False,
            "duration": 0.0,
            "crew_result": {},
            "cognitive_insights": {},
            "evolution_data": {},
            "performance_metrics": {},
            "error": None
        }
        
        try:
            # Execute task with crew
            crew_result = await self.crew.execute_task(task_description, context)
            task_result["crew_result"] = crew_result
            task_result["success"] = crew_result.get("overall_success", False)
            
            # Get performance metrics
            performance_stats = self.crew.get_performance_stats()
            playwright_stats = self.playwright_engine.get_performance_stats()
            
            task_result["performance_metrics"] = {
                "crew": performance_stats,
                "playwright": playwright_stats
            }
            
            # Store task execution in episodic memory
            memory_id = await self.memory_manager.store_task_execution(task_description, task_result)
            
            # Get cognitive insights
            memory_insights = await self.memory_manager.get_memory_insights()
            task_result["cognitive_insights"] = memory_insights
            
            # Run evolution if enabled and sufficient data
            if (self.config.nsaf.evolution_enabled and 
                performance_stats["total_interactions"] >= 5):
                
                await self._run_evolution_cycle(task_result["performance_metrics"])
            
            logger.info(f"[{task_id}] Task completed: success={task_result['success']}")
            
        except Exception as e:
            task_result["error"] = str(e)
            logger.error(f"[{task_id}] Task execution failed: {e}")
        
        finally:
            task_result["duration"] = (datetime.utcnow() - start_time).total_seconds()
        
        return task_result
    
    async def _run_evolution_cycle(self, performance_metrics: Dict[str, Any]):
        """Run NSAF evolution cycle based on performance"""
        logger.info("Running NSAF evolution cycle...")
        
        try:
            # Prepare fitness data from performance metrics
            fitness_data = [
                {
                    "agent_type": "crew",
                    "performance": performance_metrics["crew"],
                    "fitness_score": performance_metrics["crew"].get("executor_success_rate", 0.5)
                },
                {
                    "agent_type": "playwright",
                    "performance": performance_metrics["playwright"],
                    "fitness_score": performance_metrics["playwright"].get("success_rate", 0.5)
                }
            ]
            
            # Get suggested evolution parameters
            current_performance = {
                "success_rate": sum(d["fitness_score"] for d in fitness_data) / len(fitness_data),
                "avg_duration": performance_metrics["playwright"].get("average_duration", 10.0)
            }
            
            evolution_params = self.evolution_engine.suggest_evolution_parameters(current_performance)
            
            # Run evolution
            evolution_result = await self.evolution_engine.run_evolution_cycle(
                fitness_data, evolution_params
            )
            
            if evolution_result.get("success"):
                logger.info(f"Evolution cycle completed: fitness={evolution_result.get('best_fitness', 0):.3f}")
                
                # Store evolution insights
                await self.memory_manager.store_domain_knowledge(
                    "evolution_insights",
                    evolution_result
                )
            else:
                logger.warning("Evolution cycle failed")
                
        except Exception as e:
            logger.error(f"Evolution cycle error: {e}")
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        status = {
            "session_id": self.session_id,
            "initialized": self.is_initialized,
            "timestamp": datetime.utcnow().isoformat(),
            "config": self.config.to_dict(),
            "components": {
                "memory_manager": self.memory_manager is not None,
                "evolution_engine": self.evolution_engine is not None,
                "playwright_engine": self.playwright_engine is not None,
                "crew": self.crew is not None
            }
        }
        
        if self.is_initialized:
            # Get component-specific status
            if self.memory_manager:
                status["memory_insights"] = await self.memory_manager.get_memory_insights()
            
            if self.evolution_engine:
                status["evolution_insights"] = self.evolution_engine.get_evolution_insights()
            
            if self.playwright_engine:
                status["playwright_metrics"] = self.playwright_engine.get_performance_stats()
            
            if self.crew:
                status["crew_metrics"] = self.crew.get_performance_stats()
        
        return status


# CLI Application
app = typer.Typer(help="BB-NSAF-Crew: Autonomous Playwright Agent")
console = Console()

@app.command()
async def run_task(
    task: str = typer.Argument(..., help="Task description to execute"),
    context_file: Optional[str] = typer.Option(None, "--context", "-c", help="JSON file with task context"),
    config_file: Optional[str] = typer.Option(None, "--config", help="Configuration file path")
):
    """Execute a single task"""
    
    # Load configuration
    config = get_config()
    if config_file:
        # TODO: Implement config file loading
        pass
    
    # Load context
    context = {}
    if context_file:
        try:
            with open(context_file) as f:
                context = json.load(f)
        except Exception as e:
            console.print(f"[red]Failed to load context file: {e}[/red]")
            return
    
    # Initialize and run
    crew_app = BBNSAFCrew(config)
    
    try:
        console.print("[blue]Initializing BB-NSAF-Crew...[/blue]")
        if not await crew_app.initialize():
            console.print("[red]Initialization failed[/red]")
            return
        
        console.print(f"[green]Executing task:[/green] {task}")
        result = await crew_app.execute_task(task, context)
        
        # Display results
        _display_task_result(result)
        
    finally:
        await crew_app.shutdown()

@app.command()
async def status(
    config_file: Optional[str] = typer.Option(None, "--config", help="Configuration file path")
):
    """Show system status"""
    
    config = get_config()
    crew_app = BBNSAFCrew(config)
    
    try:
        await crew_app.initialize()
        status_data = await crew_app.get_system_status()
        
        _display_status(status_data)
        
    finally:
        await crew_app.shutdown()

def _display_task_result(result: Dict[str, Any]):
    """Display task execution results"""
    
    # Main result panel
    success_color = "green" if result.get("success") else "red"
    duration = result.get("duration", 0)
    
    console.print(Panel(
        f"Task: {result.get('description', 'Unknown')}\n"
        f"Success: [{success_color}]{result.get('success')}[/{success_color}]\n"
        f"Duration: {duration:.2f}s\n"
        f"Task ID: {result.get('task_id', 'Unknown')}",
        title="Task Result"
    ))
    
    # Performance metrics
    if "performance_metrics" in result:
        metrics = result["performance_metrics"]
        
        table = Table(title="Performance Metrics")
        table.add_column("Component")
        table.add_column("Success Rate")
        table.add_column("Total Actions")
        table.add_column("Avg Duration")
        
        if "crew" in metrics:
            crew_metrics = metrics["crew"]
            table.add_row(
                "Crew",
                f"{crew_metrics.get('executor_success_rate', 0):.2%}",
                str(crew_metrics.get('total_interactions', 0)),
                "N/A"
            )
        
        if "playwright" in metrics:
            pw_metrics = metrics["playwright"]
            table.add_row(
                "Playwright",
                f"{pw_metrics.get('success_rate', 0):.2%}",
                str(pw_metrics.get('total_actions', 0)),
                f"{pw_metrics.get('average_duration', 0):.2f}s"
            )
        
        console.print(table)

def _display_status(status: Dict[str, Any]):
    """Display system status"""
    
    # System info
    console.print(Panel(
        f"Session ID: {status.get('session_id', 'Unknown')}\n"
        f"Initialized: {status.get('initialized', False)}\n"
        f"Timestamp: {status.get('timestamp', 'Unknown')}",
        title="System Status"
    ))
    
    # Component status
    components = status.get("components", {})
    table = Table(title="Components")
    table.add_column("Component")
    table.add_column("Status")
    
    for comp_name, comp_status in components.items():
        status_color = "green" if comp_status else "red"
        status_text = "Active" if comp_status else "Inactive"
        table.add_row(comp_name, f"[{status_color}]{status_text}[/{status_color}]")
    
    console.print(table)

# Async wrapper for CLI
def main():
    """Main CLI entry point"""
    
    # Handle async commands
    import inspect
    import functools
    
    def async_command(f):
        @functools.wraps(f)
        def wrapper(*args, **kwargs):
            return asyncio.run(f(*args, **kwargs))
        return wrapper
    
    # Apply async wrapper to commands
    for command_name, command_obj in app.registered_commands.items():
        if inspect.iscoroutinefunction(command_obj.callback):
            command_obj.callback = async_command(command_obj.callback)
    
    app()

if __name__ == "__main__":
    import uuid
    
    async def demo():
        """Demo function"""
        config = get_config()
        crew_app = BBNSAFCrew(config)
        
        try:
            console.print("[blue]Initializing BB-NSAF-Crew Demo...[/blue]")
            if await crew_app.initialize():
                console.print("[green]Initialization successful![/green]")
                
                # Demo task
                result = await crew_app.execute_task(
                    "Navigate to example.com and extract all links",
                    {"demo": True}
                )
                
                _display_task_result(result)
            else:
                console.print("[red]Initialization failed[/red]")
                
        finally:
            await crew_app.shutdown()
    
    asyncio.run(demo())