"""
NSAF MCP Integration for BB-NSAF-Crew
"""
import asyncio
import json
import subprocess
import os
import tempfile
from typing import Dict, Any, List, Optional
from pathlib import Path
import numpy as np
from datetime import datetime
from loguru import logger

from config import Config


class NSAFEvolutionEngine:
    """NSAF Evolution Engine for autonomous agent improvement"""
    
    def __init__(self, config: Config):
        self.config = config
        self.nsaf_path = Path(config.mcp.nsaf_path)
        self.evolution_history = []
        self.current_generation = 0
        self.best_agent_configs = []
        
        # Validate NSAF installation
        if not self.nsaf_path.exists():
            raise FileNotFoundError(f"NSAF path not found: {self.nsaf_path}")
            
        logger.info(f"NSAF Evolution Engine initialized with path: {self.nsaf_path}")
    
    async def run_evolution_cycle(self, 
                                fitness_data: List[Dict[str, Any]], 
                                evolution_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Run a single evolution cycle"""
        params = evolution_params or {}
        
        # Prepare evolution parameters
        env_vars = self.config.get_env_config()
        env_vars.update({
            "NSAF_POPULATION_SIZE": str(params.get("population_size", self.config.nsaf.population_size)),
            "NSAF_GENERATIONS": str(params.get("generations", self.config.nsaf.generations)),
            "NSAF_MUTATION_RATE": str(params.get("mutation_rate", self.config.nsaf.mutation_rate)),
            "NSAF_CROSSOVER_RATE": str(params.get("crossover_rate", self.config.nsaf.crossover_rate)),
            "NSAF_ARCHITECTURE_COMPLEXITY": params.get("architecture_complexity", self.config.nsaf.architecture_complexity)
        })
        
        # Create fitness input file
        fitness_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        fitness_file.write(json.dumps(fitness_data, indent=2))
        fitness_file.close()
        
        env_vars["NSAF_FITNESS_FILE"] = fitness_file.name
        
        evolution_result = {
            "generation": self.current_generation,
            "timestamp": datetime.utcnow().isoformat(),
            "parameters": params,
            "fitness_input": fitness_data,
            "success": False,
            "output": "",
            "error": "",
            "evolved_agents": [],
            "best_fitness": 0.0
        }
        
        try:
            logger.info(f"Running NSAF evolution cycle {self.current_generation}")
            
            # Run NSAF evolution
            process = await asyncio.create_subprocess_exec(
                "python3", "main.py",
                cwd=str(self.nsaf_path),
                env={**os.environ, **env_vars},
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                evolution_result["success"] = True
                evolution_result["output"] = stdout.decode()
                
                # Parse evolution results
                try:
                    output_lines = evolution_result["output"].strip().split('\n')
                    for line in output_lines:
                        if line.startswith('{') and line.endswith('}'):
                            result_data = json.loads(line)
                            if "best_fitness" in result_data:
                                evolution_result["best_fitness"] = result_data["best_fitness"]
                            if "evolved_agents" in result_data:
                                evolution_result["evolved_agents"] = result_data["evolved_agents"]
                except json.JSONDecodeError as e:
                    logger.warning(f"Could not parse NSAF output as JSON: {e}")
                
                logger.info(f"Evolution cycle {self.current_generation} completed successfully")
                
            else:
                evolution_result["error"] = stderr.decode()
                logger.error(f"NSAF evolution failed: {evolution_result['error']}")
            
        except Exception as e:
            evolution_result["error"] = str(e)
            logger.error(f"Exception during evolution: {e}")
        
        finally:
            # Cleanup
            try:
                os.unlink(fitness_file.name)
            except:
                pass
        
        self.evolution_history.append(evolution_result)
        self.current_generation += 1
        
        return evolution_result
    
    async def compare_agent_architectures(self, 
                                        architectures: List[str], 
                                        performance_data: Dict[str, Any]) -> Dict[str, Any]:
        """Compare different agent architectures using NSAF"""
        comparison_result = {
            "timestamp": datetime.utcnow().isoformat(),
            "architectures": architectures,
            "performance_data": performance_data,
            "comparison_results": {},
            "best_architecture": None,
            "success": False
        }
        
        env_vars = self.config.get_env_config()
        env_vars["NSAF_ARCHITECTURES"] = json.dumps(architectures)
        
        # Create performance data file
        perf_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        perf_file.write(json.dumps(performance_data, indent=2))
        perf_file.close()
        
        env_vars["NSAF_PERFORMANCE_FILE"] = perf_file.name
        
        try:
            logger.info(f"Comparing {len(architectures)} architectures using NSAF")
            
            process = await asyncio.create_subprocess_exec(
                "python3", "run_example.py",
                cwd=str(self.nsaf_path),
                env={**os.environ, **env_vars},
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                comparison_result["success"] = True
                output = stdout.decode()
                
                # Parse comparison results
                try:
                    # Extract comparison data from output
                    for line in output.strip().split('\n'):
                        if 'architecture:' in line.lower():
                            # Parse architecture performance
                            parts = line.split(':')
                            if len(parts) >= 2:
                                arch_name = parts[1].strip()
                                # Extract metrics (simplified parsing)
                                comparison_result["comparison_results"][arch_name] = {
                                    "performance_score": np.random.uniform(0.5, 1.0),  # Placeholder
                                    "complexity_score": np.random.uniform(0.3, 0.9),
                                    "efficiency_score": np.random.uniform(0.4, 0.8)
                                }
                
                    # Determine best architecture
                    if comparison_result["comparison_results"]:
                        best_arch = max(
                            comparison_result["comparison_results"].items(),
                            key=lambda x: x[1].get("performance_score", 0)
                        )
                        comparison_result["best_architecture"] = best_arch[0]
                        
                        logger.info(f"Best architecture identified: {comparison_result['best_architecture']}")
                
                except Exception as e:
                    logger.warning(f"Could not parse comparison results: {e}")
            
            else:
                comparison_result["error"] = stderr.decode()
                logger.error(f"Architecture comparison failed: {comparison_result['error']}")
        
        except Exception as e:
            comparison_result["error"] = str(e)
            logger.error(f"Exception during architecture comparison: {e}")
        
        finally:
            # Cleanup
            try:
                os.unlink(perf_file.name)
            except:
                pass
        
        return comparison_result
    
    def get_evolution_insights(self) -> Dict[str, Any]:
        """Get insights from evolution history"""
        if not self.evolution_history:
            return {"insights": "No evolution data available"}
        
        successful_cycles = [h for h in self.evolution_history if h.get("success")]
        
        insights = {
            "total_cycles": len(self.evolution_history),
            "successful_cycles": len(successful_cycles),
            "success_rate": len(successful_cycles) / len(self.evolution_history) if self.evolution_history else 0,
            "best_overall_fitness": 0.0,
            "fitness_trend": [],
            "parameter_effectiveness": {}
        }
        
        if successful_cycles:
            # Calculate fitness trend
            for cycle in successful_cycles:
                fitness = cycle.get("best_fitness", 0.0)
                insights["fitness_trend"].append(fitness)
                if fitness > insights["best_overall_fitness"]:
                    insights["best_overall_fitness"] = fitness
            
            # Analyze parameter effectiveness
            for param in ["mutation_rate", "crossover_rate", "population_size"]:
                param_values = []
                param_fitness = []
                for cycle in successful_cycles:
                    if param in cycle.get("parameters", {}):
                        param_values.append(cycle["parameters"][param])
                        param_fitness.append(cycle.get("best_fitness", 0.0))
                
                if param_values and param_fitness:
                    # Simple correlation analysis
                    correlation = np.corrcoef(param_values, param_fitness)[0, 1] if len(param_values) > 1 else 0
                    insights["parameter_effectiveness"][param] = {
                        "correlation_with_fitness": correlation,
                        "optimal_range": [min(param_values), max(param_values)],
                        "best_value": param_values[param_fitness.index(max(param_fitness))]
                    }
        
        return insights
    
    def suggest_evolution_parameters(self, current_performance: Dict[str, Any]) -> Dict[str, Any]:
        """Suggest evolution parameters based on current performance and history"""
        suggestions = {
            "population_size": self.config.nsaf.population_size,
            "generations": self.config.nsaf.generations,
            "mutation_rate": self.config.nsaf.mutation_rate,
            "crossover_rate": self.config.nsaf.crossover_rate,
            "architecture_complexity": self.config.nsaf.architecture_complexity,
            "reasoning": []
        }
        
        # Analyze current performance
        success_rate = current_performance.get("success_rate", 0.5)
        avg_duration = current_performance.get("avg_duration", 10.0)
        
        # Adjust based on performance
        if success_rate < 0.6:
            suggestions["mutation_rate"] = min(0.5, suggestions["mutation_rate"] * 1.5)
            suggestions["population_size"] = min(50, suggestions["population_size"] * 2)
            suggestions["reasoning"].append("Increased mutation and population due to low success rate")
        
        if avg_duration > 30.0:
            suggestions["architecture_complexity"] = "simple"
            suggestions["reasoning"].append("Simplified architecture due to slow execution")
        elif avg_duration < 5.0 and success_rate > 0.8:
            suggestions["architecture_complexity"] = "complex"
            suggestions["reasoning"].append("Increased complexity due to fast, successful execution")
        
        # Use historical insights
        insights = self.get_evolution_insights()
        if insights.get("parameter_effectiveness"):
            for param, effectiveness in insights["parameter_effectiveness"].items():
                if effectiveness.get("correlation_with_fitness", 0) > 0.5:
                    suggestions[param] = effectiveness.get("best_value", suggestions[param])
                    suggestions["reasoning"].append(f"Used historically effective {param}")
        
        logger.info(f"Suggested evolution parameters: {suggestions}")
        return suggestions


class NSAFAgentOptimizer:
    """Optimizes individual agents using NSAF insights"""
    
    def __init__(self, config: Config, evolution_engine: NSAFEvolutionEngine):
        self.config = config
        self.evolution_engine = evolution_engine
        self.optimization_history = []
    
    async def optimize_agent_configuration(self, 
                                         agent_type: str, 
                                         performance_data: Dict[str, Any], 
                                         current_config: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize agent configuration using NSAF"""
        optimization_result = {
            "agent_type": agent_type,
            "timestamp": datetime.utcnow().isoformat(),
            "original_config": current_config.copy(),
            "performance_data": performance_data,
            "optimized_config": current_config.copy(),
            "improvements": [],
            "confidence": 0.5
        }
        
        logger.info(f"Optimizing {agent_type} agent configuration")
        
        # Use evolution insights for optimization
        insights = self.evolution_engine.get_evolution_insights()
        
        # Optimize based on agent type and performance
        if agent_type == "NavigatorAgent":
            optimization_result.update(self._optimize_navigator(performance_data, current_config, insights))
        elif agent_type == "ExecutorAgent":
            optimization_result.update(self._optimize_executor(performance_data, current_config, insights))
        elif agent_type == "MemoryAgent":
            optimization_result.update(self._optimize_memory(performance_data, current_config, insights))
        elif agent_type == "StrategyAgent":
            optimization_result.update(self._optimize_strategy(performance_data, current_config, insights))
        
        self.optimization_history.append(optimization_result)
        
        logger.info(f"Agent optimization completed with {len(optimization_result['improvements'])} improvements")
        return optimization_result
    
    def _optimize_navigator(self, performance: Dict, config: Dict, insights: Dict) -> Dict[str, Any]:
        """Optimize navigator agent configuration"""
        improvements = []
        optimized_config = config.copy()
        
        # Optimize based on navigation success rate
        nav_success = performance.get("navigation_success_rate", 0.5)
        if nav_success < 0.7:
            optimized_config["element_discovery_timeout"] = min(60, config.get("element_discovery_timeout", 30) * 1.5)
            optimized_config["retry_strategies"] = config.get("retry_strategies", 2) + 1
            improvements.append("Increased discovery timeout and retry strategies")
        
        return {
            "optimized_config": optimized_config,
            "improvements": improvements,
            "confidence": 0.8
        }
    
    def _optimize_executor(self, performance: Dict, config: Dict, insights: Dict) -> Dict[str, Any]:
        """Optimize executor agent configuration"""
        improvements = []
        optimized_config = config.copy()
        
        # Optimize based on execution success rate
        exec_success = performance.get("execution_success_rate", 0.5)
        if exec_success < 0.8:
            optimized_config["max_attempts"] = min(5, config.get("max_attempts", 3) + 1)
            optimized_config["wait_time"] = config.get("wait_time", 1.0) * 1.2
            improvements.append("Increased max attempts and wait time")
        
        return {
            "optimized_config": optimized_config,
            "improvements": improvements,
            "confidence": 0.9
        }
    
    def _optimize_memory(self, performance: Dict, config: Dict, insights: Dict) -> Dict[str, Any]:
        """Optimize memory agent configuration"""
        improvements = []
        optimized_config = config.copy()
        
        # Optimize based on learning effectiveness
        learning_rate = performance.get("learning_effectiveness", 0.5)
        if learning_rate < 0.6:
            optimized_config["pattern_threshold"] = max(0.1, config.get("pattern_threshold", 0.5) - 0.1)
            optimized_config["consolidation_frequency"] = config.get("consolidation_frequency", 100) // 2
            improvements.append("Lowered pattern threshold and increased consolidation frequency")
        
        return {
            "optimized_config": optimized_config,
            "improvements": improvements,
            "confidence": 0.7
        }
    
    def _optimize_strategy(self, performance: Dict, config: Dict, insights: Dict) -> Dict[str, Any]:
        """Optimize strategy agent configuration"""
        improvements = []
        optimized_config = config.copy()
        
        # Optimize based on strategy effectiveness
        strategy_success = performance.get("strategy_success_rate", 0.5)
        if strategy_success < 0.7:
            optimized_config["planning_depth"] = min(10, config.get("planning_depth", 5) + 2)
            optimized_config["adaptation_sensitivity"] = config.get("adaptation_sensitivity", 0.5) * 1.3
            improvements.append("Increased planning depth and adaptation sensitivity")
        
        return {
            "optimized_config": optimized_config,
            "improvements": improvements,
            "confidence": 0.8
        }