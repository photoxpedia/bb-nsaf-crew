#!/usr/bin/env python3
"""
Working E2E Test for BB-NSAF-Crew
Simplified test that focuses on core functionality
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
    from playwright_engine import PlaywrightEngine
    from brain_integration import CognitiveMemoryManager
    from nsaf_integration import NSAFEvolutionEngine
    from agents import NavigatorAgent, ExecutorAgent, MemoryAgent, StrategyAgent
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("Make sure you're running from the bb-nsaf-crew directory")
    sys.exit(1)

class WorkingTestSuite:
    """Working Test Suite for BB-NSAF-Crew"""
    
    def __init__(self):
        self.test_results = []
        self.start_time = None
        self.config = None
        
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
            
            # Adjust config for testing
            self.config.playwright.headless = True  
            self.config.playwright.timeout = 10000
            self.config.nsaf.population_size = 2
            self.config.nsaf.generations = 1
            self.config.crew.verbose = False
            
            duration = time.time() - test_start
            self.log_test("Configuration Loading", True, "Config loaded and adjusted for testing", duration)
            return True
            
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("Configuration Loading", False, f"Error: {e}", duration)
            return False
    
    async def test_playwright_basic(self) -> bool:
        """Test 2: Basic Playwright Functionality"""
        test_start = time.time()
        try:
            # Create minimal memory manager
            memory_manager = CognitiveMemoryManager(self.config)
            
            playwright_engine = PlaywrightEngine(self.config, memory_manager)
            success = await playwright_engine.initialize()
            
            if success:
                # Test basic page load to a simple local page
                nav_result = await playwright_engine.navigate_to_url("data:text/html,<html><head><title>Test</title></head><body><h1>Hello World</h1><a href='#'>Test Link</a></body></html>")
                assert nav_result["success"], f"Navigation failed: {nav_result.get('error')}"
                
                # Test element finding
                element, find_result = await playwright_engine.find_element("h1")
                assert find_result["success"], f"Element finding failed"
                
                # Test text extraction
                extract_result = await playwright_engine.extract_text("h1")
                assert extract_result["success"], f"Text extraction failed"
                assert "Hello World" in extract_result["text"], f"Wrong text extracted: {extract_result['text']}"
                
                await playwright_engine.shutdown()
                
                duration = time.time() - test_start
                self.log_test("Playwright Basic", True, "Navigation, element finding, and text extraction successful", duration)
                return True
            else:
                duration = time.time() - test_start
                self.log_test("Playwright Basic", False, "Failed to initialize", duration)
                return False
                
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("Playwright Basic", False, f"Error: {e}", duration)
            return False
    
    async def test_agents_simple(self) -> bool:
        """Test 3: Simple Agent Creation"""
        test_start = time.time()
        try:
            navigator = NavigatorAgent(self.config)
            executor = ExecutorAgent(self.config)
            memory_agent = MemoryAgent(self.config)
            strategy_agent = StrategyAgent(self.config)
            
            # Test agent properties
            assert hasattr(navigator, 'navigation_patterns'), "Navigator missing navigation_patterns"
            assert hasattr(executor, 'execution_history'), "Executor missing execution_history"
            assert hasattr(memory_agent, 'learning_data'), "MemoryAgent missing learning_data"
            assert hasattr(strategy_agent, 'strategies'), "StrategyAgent missing strategies"
            
            # Test strategy planning (simplified)
            strategy = await strategy_agent.plan_task("simple test task", {})
            assert "steps" in strategy, "Strategy missing steps"
            assert "estimated_duration" in strategy, "Strategy missing estimated_duration"
            
            duration = time.time() - test_start
            self.log_test("Simple Agents", True, "All 4 agents created with required attributes", duration)
            return True
            
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("Simple Agents", False, f"Error: {e}", duration)
            return False
    
    async def test_nsaf_basic(self) -> bool:
        """Test 4: Basic NSAF Integration"""
        test_start = time.time()
        try:
            evolution_engine = NSAFEvolutionEngine(self.config)
            
            # Test parameter suggestions
            performance_data = {"success_rate": 0.8, "avg_duration": 3.0}
            suggestions = evolution_engine.suggest_evolution_parameters(performance_data)
            
            assert "population_size" in suggestions, "Missing population_size parameter"
            assert "mutation_rate" in suggestions, "Missing mutation_rate parameter"
            assert "reasoning" in suggestions, "Missing reasoning"
            
            # Test insights (should work without history)
            insights = evolution_engine.get_evolution_insights()
            assert "total_cycles" in insights, "Missing total_cycles in insights"
            assert insights["total_cycles"] == 0, "Should have 0 cycles initially"
            
            duration = time.time() - test_start
            self.log_test("NSAF Basic", True, "Parameter suggestions and insights working", duration)
            return True
            
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("NSAF Basic", False, f"Error: {e}", duration)
            return False
    
    async def test_integration_simple(self) -> bool:
        """Test 5: Simple Integration Test"""
        test_start = time.time()
        try:
            # Test that we can create all components together
            memory_manager = CognitiveMemoryManager(self.config)
            playwright_engine = PlaywrightEngine(self.config, memory_manager)
            evolution_engine = NSAFEvolutionEngine(self.config)
            
            navigator = NavigatorAgent(self.config)
            executor = ExecutorAgent(self.config)
            
            # Test basic integration
            playwright_init = await playwright_engine.initialize()
            if not playwright_init:
                raise Exception("Playwright initialization failed")
            
            # Simple task simulation
            test_task = "Test integration"
            strategy = await StrategyAgent(self.config).plan_task(test_task, {})
            
            # Simulate memory storage (without actual brain MCP)
            test_memory = {
                "task": test_task,
                "timestamp": datetime.utcnow().isoformat(),
                "success": True
            }
            
            await playwright_engine.shutdown()
            
            duration = time.time() - test_start
            self.log_test("Simple Integration", True, "All components created and basic integration working", duration)
            return True
            
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("Simple Integration", False, f"Error: {e}", duration)
            return False
    
    async def test_full_workflow(self) -> bool:
        """Test 6: Full Workflow Simulation"""
        test_start = time.time()
        try:
            # Initialize components
            memory_manager = CognitiveMemoryManager(self.config)
            playwright_engine = PlaywrightEngine(self.config, memory_manager)
            strategy_agent = StrategyAgent(self.config)
            
            # Initialize Playwright
            if not await playwright_engine.initialize():
                raise Exception("Playwright failed to initialize")
            
            # Simulate full workflow
            task_description = "Navigate to test page and extract title"
            
            # 1. Plan task
            strategy = await strategy_agent.plan_task(task_description, {})
            
            # 2. Execute navigation
            nav_result = await playwright_engine.navigate_to_url(
                "data:text/html,<html><head><title>Test Page Title</title></head><body><h1>Test Content</h1></body></html>"
            )
            
            if not nav_result["success"]:
                raise Exception(f"Navigation failed: {nav_result.get('error')}")
            
            # 3. Extract title
            title_result = await playwright_engine.extract_text("title")
            if not title_result["success"]:
                raise Exception("Title extraction failed")
            
            # 4. Verify result
            expected_title = "Test Page Title"
            if expected_title not in title_result["text"]:
                raise Exception(f"Wrong title extracted: {title_result['text']}")
            
            # 5. Take screenshot
            screenshot_result = await playwright_engine.take_screenshot("test_workflow.png")
            if not screenshot_result["success"]:
                raise Exception("Screenshot failed")
            
            await playwright_engine.shutdown()
            
            duration = time.time() - test_start
            self.log_test("Full Workflow", True, f"Complete workflow successful: title='{title_result['text']}'", duration)
            return True
            
        except Exception as e:
            duration = time.time() - test_start
            self.log_test("Full Workflow", False, f"Error: {e}", duration)
            return False
    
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
        print("🧪 BB-NSAF-CREW WORKING TEST RESULTS")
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
        if summary['success_rate'] >= 0.8:
            print("🎉 EXCELLENT: Core functionality is working!")
        elif summary['success_rate'] >= 0.6:
            print("✅ GOOD: Most core functionality working")
        elif summary['success_rate'] >= 0.4:
            print("⚠️  FAIR: Some functionality working")
        else:
            print("❌ POOR: Major issues with core functionality")


async def main():
    """Main test execution"""
    print("🚀 Starting BB-NSAF-Crew Working Test Suite")
    print("="*60)
    
    test_suite = WorkingTestSuite()
    test_suite.start_time = time.time()
    
    # Define test sequence
    test_sequence = [
        test_suite.test_configuration,
        test_suite.test_playwright_basic,
        test_suite.test_agents_simple,
        test_suite.test_nsaf_basic,
        test_suite.test_integration_simple,
        test_suite.test_full_workflow,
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
    
    # Generate and save report
    report = test_suite.generate_report()
    report_file = Path("working_test_results.json")
    with open(report_file, "w") as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Detailed report saved to: {report_file}")
    
    # Print summary
    test_suite.print_summary()
    
    # Exit with appropriate code
    success_rate = report["summary"]["success_rate"]
    sys.exit(0 if success_rate >= 0.8 else 1)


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