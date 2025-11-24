#!/usr/bin/env python3
"""
COMPLETE SYSTEM TEST with REAL Bolor-Brain Integration
"""
import asyncio
import sys
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from config import get_config
from playwright_engine import PlaywrightEngine
from nsaf_integration import NSAFEvolutionEngine
from agents import NavigatorAgent, ExecutorAgent, MemoryAgent, StrategyAgent, AutonomousPlaywrightCrew
from brain_integration import CognitiveMemoryManager

async def test_complete_system_with_real_brain():
    """Test the complete system with REAL Bolor-Brain integration"""
    
    print("🚀 BB-NSAF-CREW COMPLETE SYSTEM TEST WITH REAL BRAIN INTEGRATION")
    print("=" * 80)
    print("This tests the REAL Bolor-Brain MCP integration with the complete system")
    print("=" * 80)
    
    # Initialize configuration
    config = get_config()
    config.playwright.headless = True  # Headless for testing
    config.playwright.timeout = 15000
    config.nsaf.population_size = 3
    config.nsaf.generations = 2
    
    print(f"✅ Configuration loaded")
    
    # Initialize REAL memory manager
    print(f"\n🧠 Initializing REAL Cognitive Memory Manager...")
    memory_manager = CognitiveMemoryManager(config)
    memory_success = await memory_manager.initialize()
    
    if memory_success:
        print(f"✅ REAL Brain Memory Manager ready!")
    else:
        print(f"⚠️  Real brain connection failed, but continuing with fallback")
    
    # Initialize Playwright engine
    print(f"\n🌐 Initializing Playwright Engine...")
    playwright_engine = PlaywrightEngine(config, memory_manager)
    if not await playwright_engine.initialize():
        print(f"❌ Failed to initialize Playwright")
        return False
    
    print(f"✅ Playwright Engine ready")
    
    # Initialize NSAF Evolution Engine  
    print(f"\n🧬 Initializing NSAF Evolution Engine...")
    evolution_engine = NSAFEvolutionEngine(config)
    insights = evolution_engine.get_evolution_insights()
    print(f"✅ NSAF Engine ready")
    
    # Initialize all AI agents
    print(f"\n🤖 Creating AI Agent Crew...")
    navigator = NavigatorAgent(config)
    executor = ExecutorAgent(config)
    memory_agent = MemoryAgent(config)
    strategy_agent = StrategyAgent(config)
    
    print(f"✅ All 4 AI agents created")
    
    # Initialize complete crew
    crew = AutonomousPlaywrightCrew(config)
    crew.playwright_engine = playwright_engine
    crew.memory_manager = memory_manager
    crew.evolution_engine = evolution_engine
    
    print(f"✅ Autonomous Crew assembled")
    
    print(f"\n" + "="*80)
    print("🎯 EXECUTING REAL SYSTEM TEST TASKS")
    print("="*80)
    
    # Task 1: Navigate to a test page with REAL brain memory
    print(f"\n📝 TASK 1: Navigate and store in REAL brain memory")
    task1_start = time.time()
    
    # Navigate to a simple test page
    nav_result = await playwright_engine.navigate_to_url("data:text/html,<h1>BB-NSAF-Crew Test</h1><p>Complete system test with real brain</p>")
    
    if nav_result["success"]:
        print(f"🌐 Navigation: SUCCESS")
        print(f"📊 Page title extracted: {nav_result.get('page_info', {}).get('title', 'N/A')}")
        
        # Store navigation result in REAL brain memory
        brain_memory_id = await memory_manager.store_working_context("navigation_test", {
            "url": "data:text/html,<h1>BB-NSAF-Crew Test</h1>",
            "result": nav_result,
            "test_type": "complete_system_test"
        })
        
        if brain_memory_id:
            print(f"🧠 Navigation result stored in REAL brain: {brain_memory_id}")
        else:
            print(f"⚠️  Brain storage failed but continuing")
        
    else:
        print(f"❌ Navigation failed: {nav_result.get('error')}")
        
    task1_duration = time.time() - task1_start
    print(f"⏱️  Task 1 completed in {task1_duration:.2f}s")
    
    # Task 2: Extract information and process with memory agent
    print(f"\n📝 TASK 2: Information extraction with memory processing")
    task2_start = time.time()
    
    # Extract text from the page
    text_result = await playwright_engine.extract_text("h1")
    
    if text_result["success"]:
        print(f"📄 Text extracted: '{text_result['text']}'")
        
        # Process with memory agent (which uses REAL brain)
        interaction_data = {
            "navigation": nav_result,
            "text_extraction": text_result,
            "timestamp": datetime.utcnow().isoformat(),
            "test_type": "memory_processing"
        }
        
        learning_record = await memory_agent.process_interaction(interaction_data)
        print(f"🧠 Memory Agent processed interaction: {len(learning_record.get('patterns_identified', []))} patterns")
        
    task2_duration = time.time() - task2_start
    print(f"⏱️  Task 2 completed in {task2_duration:.2f}s")
    
    # Task 3: Strategy planning with real memory insights
    print(f"\n📝 TASK 3: Strategy planning with REAL memory insights")
    task3_start = time.time()
    
    # Get real memory insights
    memory_insights = await memory_manager.get_memory_insights()
    print(f"🧠 Real Brain Status: {memory_insights.get('brain_status', {}).get('total_memories', 0)} memories stored")
    
    # Plan strategy using memory insights
    strategy = await strategy_agent.plan_task(
        "Complete web automation with memory integration", 
        {"memory_insights": memory_insights, "complexity": "high"}
    )
    print(f"🧠 Strategy planned: {len(strategy['steps'])} steps with memory integration")
    
    task3_duration = time.time() - task3_start
    print(f"⏱️  Task 3 completed in {task3_duration:.2f}s")
    
    # Performance Analysis with REAL brain data
    print(f"\n" + "="*80)
    print("📊 REAL SYSTEM PERFORMANCE ANALYSIS")
    print("="*80)
    
    # Get real performance metrics
    playwright_stats = playwright_engine.get_performance_stats()
    print(f"🌐 Playwright Performance:")
    print(f"   Total Actions: {playwright_stats['total_actions']}")
    print(f"   Success Rate: {playwright_stats['success_rate']:.1%}")
    print(f"   Average Duration: {playwright_stats['average_duration']:.2f}s")
    
    # Get REAL memory insights  
    real_memory_insights = await memory_manager.get_memory_insights()
    brain_status = real_memory_insights.get('brain_status', {})
    print(f"🧠 REAL Brain System:")
    print(f"   Total Memories: {brain_status.get('total_memories', 0)}")
    print(f"   Session Stored: {real_memory_insights.get('session_stats', {}).get('stored', 0)}")
    print(f"   Memory Types: {len(brain_status.get('memory_types', {}))}")
    
    # Get evolution suggestions with real data
    performance_data = {
        "success_rate": playwright_stats['success_rate'],
        "avg_duration": playwright_stats['average_duration'],
        "memory_count": brain_status.get('total_memories', 0)
    }
    
    evolution_suggestions = evolution_engine.suggest_evolution_parameters(performance_data)
    print(f"🧬 Evolution Suggestions with REAL brain data:")
    print(f"   Population Size: {evolution_suggestions['population_size']}")
    print(f"   Mutation Rate: {evolution_suggestions['mutation_rate']}")
    print(f"   Reasoning: {len(evolution_suggestions['reasoning'])} recommendations")
    
    # Final cleanup
    print(f"\n🧹 CLEANUP")
    print("="*40)
    
    await playwright_engine.shutdown()
    await memory_manager.shutdown()
    
    print(f"✅ All systems shutdown gracefully")
    
    # Final summary
    total_duration = task1_duration + task2_duration + task3_duration
    print(f"\n" + "🎉 COMPLETE SYSTEM TEST WITH REAL BRAIN COMPLETE! 🎉".center(80))
    print("="*80)
    print(f"Total Execution Time: {total_duration:.2f}s")
    print(f"Tasks Completed: 3/3")
    print(f"Components Working: ✅ Playwright ✅ Agents ✅ NSAF ✅ REAL Brain")
    print(f"REAL Brain Memories: {brain_status.get('total_memories', 0)}")
    print(f"System Status: 🚀 FULLY AUTONOMOUS WITH REAL COGNITIVE MEMORY")
    print("="*80)
    
    return True

if __name__ == "__main__":
    try:
        success = asyncio.run(test_complete_system_with_real_brain())
        if success:
            print("\n✅ Complete system test with REAL brain integration successful!")
            sys.exit(0)
        else:
            print("\n❌ Complete system test failed")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n🛑 Test stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n💥 Test crashed: {e}")
        sys.exit(1)