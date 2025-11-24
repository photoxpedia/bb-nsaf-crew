"""
Advanced Learning Example for BB-NSAF-Crew
Demonstrates cognitive memory and NSAF evolution capabilities
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from main import BBNSAFCrew
from config import get_config


async def advanced_learning_example():
    """Example: Advanced learning with cognitive memory and evolution"""
    
    print("🧠 BB-NSAF-Crew Advanced Learning Example")
    print("=" * 50)
    
    # Initialize the crew with learning enabled
    config = get_config()
    config.playwright.headless = False
    config.nsaf.evolution_enabled = True
    config.nsaf.population_size = 5  # Smaller for demo
    config.nsaf.generations = 3
    
    crew = BBNSAFCrew(config)
    
    try:
        print("📋 Initializing BB-NSAF-Crew with learning enabled...")
        if not await crew.initialize():
            print("❌ Failed to initialize crew")
            return
        
        print("✅ Crew initialized successfully!")
        
        # Learning Phase 1: Multiple navigation tasks
        print("\n🔄 Learning Phase 1: Navigation Pattern Learning")
        
        navigation_tasks = [
            "Navigate to https://www.wikipedia.org",
            "Navigate to https://en.wikipedia.org/wiki/Artificial_intelligence",
            "Navigate to https://en.wikipedia.org/wiki/Machine_learning"
        ]
        
        for i, task in enumerate(navigation_tasks, 1):
            print(f"\n📝 Navigation Task {i}")
            result = await crew.execute_task(task, {
                "learning_phase": 1,
                "task_number": i
            })
            print(f"   Result: {'✅' if result['success'] else '❌'} "
                  f"({result['duration']:.2f}s)")
        
        # Learning Phase 2: Information extraction tasks
        print("\n🔄 Learning Phase 2: Information Extraction Learning")
        
        extraction_tasks = [
            "Extract the main heading from the current page",
            "Extract all section headings from the page",
            "Find and extract the first paragraph of content"
        ]
        
        for i, task in enumerate(extraction_tasks, 1):
            print(f"\n📝 Extraction Task {i}")
            result = await crew.execute_task(task, {
                "learning_phase": 2,
                "task_number": i
            })
            print(f"   Result: {'✅' if result['success'] else '❌'} "
                  f"({result['duration']:.2f}s)")
        
        # Memory Analysis
        print("\n🧠 Cognitive Memory Analysis")
        status = await crew.get_system_status()
        
        if "memory_insights" in status:
            memory = status["memory_insights"]
            brain_status = memory.get("brain_status", {})
            session_stats = memory.get("session_stats", {})
            
            print(f"   Total Memories: {brain_status.get('total_memories', 0)}")
            
            memory_types = brain_status.get("memory_types", {})
            for mem_type, count in memory_types.items():
                print(f"   {mem_type.title()} Memory: {count} items")
            
            print("\n   Session Learning Stats:")
            for mem_type, stats in session_stats.items():
                stored = stats.get("stored", 0)
                retrieved = stats.get("retrieved", 0)
                print(f"   {mem_type.title()}: {stored} stored, {retrieved} retrieved")
        
        # Evolution Analysis
        if "evolution_insights" in status:
            evolution = status["evolution_insights"]
            print(f"\n🧬 Evolution Insights:")
            print(f"   Total Cycles: {evolution.get('total_cycles', 0)}")
            print(f"   Success Rate: {evolution.get('success_rate', 0):.2%}")
            print(f"   Best Fitness: {evolution.get('best_overall_fitness', 0):.3f}")
            
            fitness_trend = evolution.get('fitness_trend', [])
            if fitness_trend:
                print(f"   Fitness Trend: {' → '.join([f'{f:.3f}' for f in fitness_trend[-3:]])}")
        
        # Adaptive Task: Test learned patterns
        print("\n🎯 Adaptive Task: Testing Learned Patterns")
        adaptive_result = await crew.execute_task(
            "Navigate to a new Wikipedia article and extract its summary",
            {"adaptive_test": True}
        )
        
        print(f"   Adaptive Result: {'✅' if adaptive_result['success'] else '❌'} "
              f"({adaptive_result['duration']:.2f}s)")
        
        # Performance Comparison
        print("\n📈 Performance Evolution")
        if "playwright_metrics" in status:
            metrics = status["playwright_metrics"]
            print(f"   Overall Success Rate: {metrics.get('success_rate', 0):.2%}")
            print(f"   Element Discovery Rate: {metrics.get('element_discovery_rate', 0):.2%}")
            print(f"   Average Action Duration: {metrics.get('average_duration', 0):.2f}s")
        
        # Memory Consolidation
        print("\n💾 Performing Memory Consolidation...")
        consolidation = await crew.memory_manager.consolidate_session_learning()
        
        print(f"   Memories Created: {consolidation.get('memories_created', 0)}")
        print(f"   Key Insights: {len(consolidation.get('key_insights', []))}")
        
        for insight in consolidation.get('key_insights', []):
            print(f"     • {insight}")
        
        performance_patterns = consolidation.get('performance_patterns', {})
        if performance_patterns:
            print(f"   Session Success Rate: {performance_patterns.get('success_rate', 0):.2%}")
            print(f"   Average Task Duration: {performance_patterns.get('average_duration', 0):.2f}s")
        
        print("\n🎉 Advanced learning example completed!")
        print("\nThe system has now learned from this session and will:")
        print("  • Remember successful navigation patterns")
        print("  • Adapt element discovery strategies")
        print("  • Optimize task execution based on experience")
        print("  • Evolve agent architectures for better performance")
        
    except Exception as e:
        print(f"❌ Error during execution: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        print("\n🔄 Shutting down crew...")
        await crew.shutdown()
        print("✅ Shutdown complete")


if __name__ == "__main__":
    asyncio.run(advanced_learning_example())