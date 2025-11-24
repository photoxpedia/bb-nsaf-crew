#!/usr/bin/env python3
"""
End-to-End Test Suite for BB-NSAF-Crew
Comprehensive testing of all system components
"""
import asyncio
import sys
import json
import time
import traceback
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from config import Config, get_config
    from main import BBNSAFCrew
    from brain_integration import CognitiveMemoryManager, BolorBrainMCP
    from nsaf_integration import NSAFEvolutionEngine
    from playwright_engine import PlaywrightEngine
    from agents import AutonomousPlaywrightCrew
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("Make sure you're running from the bb-nsaf-crew directory")
    sys.exit(1)

class E2ETestSuite:
    """End-to-End Test Suite for BB-NSAF-Crew"""
    
    def __init__(self):
        self.test_results = []
        self.start_time = None
        self.config = None
        self.crew_app = None
        
    def log_test(self, test_name: str, success: bool, details: str = "", duration: float = 0):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name} ({duration:.2f}s)")
        if details:
            print(f"    {details}")
        
        self.test_results.append({
            "test": test_name,
            "success": success,
            "details": details,
            "duration": duration,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def test_configuration(self) -> bool:
        """Test 1: Configuration Loading"""
        test_start = time.time()
        try:
            self.config = get_config()
            
            # Test config properties
            assert hasattr(self.config, 'mcp'), "MCP config missing"
            assert hasattr(self.config, 'crew'), "Crew config missing"
            assert hasattr(self.config, 'playwright'), "Playwright config missing"
            assert hasattr(self.config, 'nsaf'), "NSAF config missing"
            assert hasattr(self.config, 'memory'), "Memory config missing"
            
            # Adjust config for testing
            self.config.playwright.headless = True  # Run headless for testing
            self.config.playwright.timeout = 15000  # Shorter timeout
            self.config.nsaf.population_size = 3   # Smaller population
            self.config.nsaf.generations = 2       # Fewer generations
            self.config.crew.verbose = False       # Less verbose output
            
            duration = time.time() - test_start
            self.log_test("Configuration Loading", True, "All config sections loaded", duration)
            return True
            
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("Configuration Loading", False, f"Error: {e}", duration)
            return False
    
    async def test_dependencies(self) -> bool:
        """Test 2: Dependency Verification"""
        test_start = time.time()
        missing_deps = []
        
        # Check file paths
        nsaf_path = Path(self.config.mcp.nsaf_path)
        brain_path = Path(self.config.mcp.bolor_brain_path)
        
        if not nsaf_path.exists():
            missing_deps.append(f"NSAF path: {nsaf_path}")
        
        if not brain_path.exists():
            missing_deps.append(f"Brain path: {brain_path}")
        
        # Check required files
        brain_script = brain_path / "brain_mcp_server.py"
        if not brain_script.exists():
            missing_deps.append(f"Brain MCP script: {brain_script}")
        
        nsaf_main = nsaf_path / "main.py"
        if not nsaf_main.exists():
            missing_deps.append(f"NSAF main script: {nsaf_main}")
        
        # Check Python packages
        required_packages = [
            'playwright', 'crewai', 'numpy', 'loguru', 
            'typer', 'rich', 'pydantic', 'sentence_transformers'
        ]
        
        for package in required_packages:
            try:
                __import__(package)
            except ImportError:
                missing_deps.append(f"Python package: {package}")
        
        duration = time.time() - test_start
        if missing_deps:
            self.log_test("Dependency Verification", False, f"Missing: {', '.join(missing_deps)}", duration)
            return False
        else:
            self.log_test("Dependency Verification", True, "All dependencies found", duration)
            return True
    
    async def test_brain_mcp_connection(self) -> bool:
        """Test 3: Bolor-Brain MCP Connection"""
        test_start = time.time()
        try:
            memory_manager = CognitiveMemoryManager(self.config)
            success = await memory_manager.initialize()
            
            if success:
                # Test basic memory operations
                memory_id = await memory_manager.store_working_context("test", {"test": True})
                assert memory_id, "Memory storage failed"
                
                # Test memory retrieval
                memories = await memory_manager.get_current_context("test")
                assert isinstance(memories, list), "Memory retrieval failed"
                
                await memory_manager.shutdown()
                
                duration = time.time() - test_start
                self.log_test("Bolor-Brain MCP Connection", True, "Memory operations successful", duration)
                return True
            else:
                duration = time.time() - test_start
                self.log_test("Bolor-Brain MCP Connection", False, "Failed to initialize", duration)
                return False
                
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("Bolor-Brain MCP Connection", False, f"Error: {e}", duration)
            return False
    
    async def test_playwright_engine(self) -> bool:
        """Test 4: Playwright Engine"""
        test_start = time.time()
        try:
            # Create minimal memory manager for testing
            memory_manager = CognitiveMemoryManager(self.config)
            await memory_manager.initialize()
            
            playwright_engine = PlaywrightEngine(self.config, memory_manager)
            success = await playwright_engine.initialize()
            
            if success:
                # Test basic navigation
                nav_result = await playwright_engine.navigate_to_url("https://httpbin.org/html")
                assert nav_result["success"], f"Navigation failed: {nav_result.get('error')}"
                
                # Test element finding
                element, find_result = await playwright_engine.find_element("h1")
                assert find_result["success"], f"Element finding failed: {find_result.get('error')}"
                
                # Test text extraction
                extract_result = await playwright_engine.extract_text("h1")
                assert extract_result["success"], f"Text extraction failed: {extract_result.get('error')}"
                
                await playwright_engine.shutdown()
                await memory_manager.shutdown()
                
                duration = time.time() - test_start
                self.log_test("Playwright Engine", True, "Navigation and element operations successful", duration)
                return True
            else:
                await memory_manager.shutdown()
                duration = time.time() - test_start
                self.log_test("Playwright Engine", False, "Failed to initialize", duration)
                return False
                
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("Playwright Engine", False, f"Error: {e}", duration)
            return False
    
    async def test_crew_agents(self) -> bool:
        """Test 5: CrewAI Agents"""
        test_start = time.time()
        try:
            crew = AutonomousPlaywrightCrew(self.config)
            
            # Test agent initialization
            assert crew.navigator is not None, "Navigator agent not initialized"
            assert crew.executor is not None, "Executor agent not initialized"
            assert crew.memory_agent is not None, "Memory agent not initialized"
            assert crew.strategy_agent is not None, "Strategy agent not initialized"
            
            # Test strategy planning
            strategy = await crew.strategy_agent.plan_task("test task", {})
            assert "steps" in strategy, "Strategy planning failed"
            assert len(strategy["steps"]) > 0, "No steps in strategy"
            
            duration = time.time() - test_start
            self.log_test("CrewAI Agents", True, f"All 4 agents initialized, strategy created with {len(strategy['steps'])} steps", duration)
            return True
            
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("CrewAI Agents", False, f"Error: {e}", duration)
            return False
    
    async def test_nsaf_integration(self) -> bool:
        """Test 6: NSAF Integration"""
        test_start = time.time()
        try:
            evolution_engine = NSAFEvolutionEngine(self.config)
            
            # Test parameter suggestions
            performance_data = {"success_rate": 0.7, "avg_duration": 5.0}
            suggestions = evolution_engine.suggest_evolution_parameters(performance_data)
            
            assert "population_size" in suggestions, "Missing population_size parameter"
            assert "mutation_rate" in suggestions, "Missing mutation_rate parameter"
            assert "reasoning" in suggestions, "Missing reasoning"
            
            # Test insights (should work even without evolution history)
            insights = evolution_engine.get_evolution_insights()
            assert "total_cycles" in insights, "Missing insights structure"
            
            duration = time.time() - test_start
            self.log_test("NSAF Integration", True, f"Parameter suggestions generated, {len(suggestions.get('reasoning', []))} reasoning points", duration)
            return True
            
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("NSAF Integration", False, f"Error: {e}", duration)
            return False
    
    async def test_full_system_integration(self) -> bool:
        """Test 7: Full System Integration"""
        test_start = time.time()
        try:
            self.crew_app = BBNSAFCrew(self.config)
            
            # Test initialization
            success = await self.crew_app.initialize()
            assert success, "System initialization failed"
            
            # Test status
            status = await self.crew_app.get_system_status()
            assert status["initialized"], "System not properly initialized"
            assert all(status["components"].values()), "Not all components active"
            
            duration = time.time() - test_start
            self.log_test("Full System Integration", True, "System initialized, all components active", duration)
            return True
            
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("Full System Integration", False, f"Error: {e}", duration)
            return False
    
    async def test_simple_task_execution(self) -> bool:
        """Test 8: Simple Task Execution"""
        test_start = time.time()
        try:
            if not self.crew_app or not self.crew_app.is_initialized:
                self.log_test("Simple Task Execution", False, "System not initialized", 0)
                return False
            
            # Execute a simple task
            result = await self.crew_app.execute_task(
                "Navigate to httpbin.org and take a screenshot",
                {"test": True, "simple_task": True}
            )
            
            assert "task_id" in result, "Missing task_id in result"
            assert "success" in result, "Missing success flag in result"
            assert "duration" in result, "Missing duration in result"
            assert "performance_metrics" in result, "Missing performance metrics"
            
            duration = time.time() - test_start
            task_success = result.get("success", False)
            task_duration = result.get("duration", 0)
            
            self.log_test("Simple Task Execution", task_success, 
                         f"Task completed in {task_duration:.2f}s", duration)
            return task_success
            
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("Simple Task Execution", False, f"Error: {e}", duration)
            return False
    
    async def test_memory_learning(self) -> bool:
        """Test 9: Memory and Learning"""
        test_start = time.time()
        try:
            if not self.crew_app or not self.crew_app.memory_manager:
                self.log_test("Memory and Learning", False, "Memory manager not available", 0)
                return False
            
            # Test memory storage and retrieval
            memory_id = await self.crew_app.memory_manager.store_task_execution(
                "test task", {"success": True, "duration": 1.0}
            )
            assert memory_id, "Failed to store task execution"
            
            # Test memory consolidation
            consolidation = await self.crew_app.memory_manager.consolidate_session_learning()
            assert "memories_created" in consolidation, "Consolidation failed"
            
            # Test memory insights
            insights = await self.crew_app.memory_manager.get_memory_insights()
            assert "brain_status" in insights, "Memory insights failed"
            
            duration = time.time() - test_start
            memories_created = consolidation.get("memories_created", 0)
            
            self.log_test("Memory and Learning", True, 
                         f"Memory stored, {memories_created} memories in session", duration)
            return True
            
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("Memory and Learning", False, f"Error: {e}", duration)
            return False
    
    async def test_performance_monitoring(self) -> bool:
        """Test 10: Performance Monitoring"""
        test_start = time.time()
        try:
            if not self.crew_app:
                self.log_test("Performance Monitoring", False, "System not available", 0)
                return False
            
            # Get system status with metrics
            status = await self.crew_app.get_system_status()
            
            # Check for performance data
            required_sections = ["components", "memory_insights"]
            for section in required_sections:
                assert section in status, f"Missing {section} in status"
            
            # Check component status
            components = status["components"]
            active_components = sum(1 for active in components.values() if active)
            
            duration = time.time() - test_start
            self.log_test("Performance Monitoring", True, 
                         f"{active_components}/{len(components)} components active", duration)
            return True
            
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("Performance Monitoring", False, f"Error: {e}", duration)
            return False
    
    async def cleanup(self):
        """Cleanup test resources"""
        try:
            if self.crew_app:
                await self.crew_app.shutdown()
                print("🧹 Cleanup completed")
        except Exception as e:
            print(f"⚠️  Cleanup error: {e}")
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate test report"""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        total_duration = sum(result["duration"] for result in self.test_results)
        
        report = {
            "timestamp": datetime.utcnow().isoformat(),
            "summary": {
                "total_tests": total_tests,
                "passed": passed_tests,
                "failed": failed_tests,
                "success_rate": passed_tests / total_tests if total_tests > 0 else 0,
                "total_duration": total_duration
            },
            "results": self.test_results
        }
        
        return report
    
    def print_summary(self):
        """Print test summary"""
        report = self.generate_report()
        summary = report["summary"]
        
        print("\n" + "="*60)
        print("🧪 BB-NSAF-CREW END-TO-END TEST RESULTS")
        print("="*60)
        
        print(f"Total Tests: {summary['total_tests']}")
        print(f"Passed: ✅ {summary['passed']}")
        print(f"Failed: ❌ {summary['failed']}")
        print(f"Success Rate: {summary['success_rate']:.1%}")
        print(f"Total Duration: {summary['total_duration']:.2f}s")
        
        if summary['failed'] > 0:
            print(f"\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"   • {result['test']}: {result['details']}")
        
        print("\n" + "="*60)
        
        # Overall result
        if summary['success_rate'] >= 0.9:
            print("🎉 EXCELLENT: System is working flawlessly!")
        elif summary['success_rate'] >= 0.7:
            print("✅ GOOD: System is mostly functional with minor issues")
        elif summary['success_rate'] >= 0.5:
            print("⚠️  FAIR: System has significant issues that need attention")
        else:
            print("❌ POOR: System has major issues and needs debugging")


async def main():
    """Main test execution"""
    print("🚀 Starting BB-NSAF-Crew End-to-End Test Suite")
    print("="*60)
    
    test_suite = E2ETestSuite()
    test_suite.start_time = time.time()
    
    # Define test sequence
    test_sequence = [
        test_suite.test_configuration,
        test_suite.test_dependencies,
        test_suite.test_brain_mcp_connection,
        test_suite.test_playwright_engine,
        test_suite.test_crew_agents,
        test_suite.test_nsaf_integration,
        test_suite.test_full_system_integration,
        test_suite.test_simple_task_execution,
        test_suite.test_memory_learning,
        test_suite.test_performance_monitoring
    ]
    
    # Execute tests
    for i, test_func in enumerate(test_sequence, 1):
        print(f"\n[{i}/{len(test_sequence)}] Running {test_func.__name__.replace('test_', '').replace('_', ' ').title()}...")
        
        try:
            await test_func()
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            traceback.print_exc()
            test_suite.log_test(test_func.__name__, False, f"Exception: {e}")
    
    # Cleanup
    await test_suite.cleanup()
    
    # Generate and save report
    report = test_suite.generate_report()
    report_file = Path("test_results.json")
    with open(report_file, "w") as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Detailed report saved to: {report_file}")
    
    # Print summary
    test_suite.print_summary()
    
    # Exit with appropriate code
    success_rate = report["summary"]["success_rate"]
    sys.exit(0 if success_rate >= 0.9 else 1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Test suite crashed: {e}")
        traceback.print_exc()
        sys.exit(1)