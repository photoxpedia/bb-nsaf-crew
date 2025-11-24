"""
Basic Navigation Example for BB-NSAF-Crew
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from main import BBNSAFCrew
from config import get_config


async def basic_navigation_example():
    """Example: Basic web navigation and data extraction"""
    
    print("🚀 BB-NSAF-Crew Basic Navigation Example")
    print("=" * 50)
    
    # Initialize the crew
    config = get_config()
    config.playwright.headless = False  # Show browser for demo
    
    crew = BBNSAFCrew(config)
    
    try:
        print("📋 Initializing BB-NSAF-Crew...")
        if not await crew.initialize():
            print("❌ Failed to initialize crew")
            return
        
        print("✅ Crew initialized successfully!")
        
        # Task 1: Navigate to Wikipedia
        print("\n📝 Task 1: Navigate to Wikipedia")
        result1 = await crew.execute_task(
            "Navigate to https://www.wikipedia.org",
            {"task_type": "navigation", "demo": True}
        )
        
        print(f"   Result: {'✅' if result1['success'] else '❌'} "
              f"({result1['duration']:.2f}s)")
        
        # Task 2: Extract all links
        print("\n📝 Task 2: Extract all links from the page")
        result2 = await crew.execute_task(
            "Extract all links from the current page",
            {"task_type": "extraction"}
        )
        
        print(f"   Result: {'✅' if result2['success'] else '❌'} "
              f"({result2['duration']:.2f}s)")
        
        if result2['success']:
            crew_result = result2.get('crew_result', {})
            execution_results = crew_result.get('execution_results', [])
            for result in execution_results:
                if 'links' in result:
                    print(f"   Found {len(result['links'])} links")
        
        # Task 3: Take a screenshot
        print("\n📝 Task 3: Take a screenshot")
        result3 = await crew.execute_task(
            "Take a screenshot of the current page",
            {"task_type": "capture"}
        )
        
        print(f"   Result: {'✅' if result3['success'] else '❌'} "
              f"({result3['duration']:.2f}s)")
        
        # Display performance summary
        print("\n📊 Performance Summary")
        status = await crew.get_system_status()
        
        if "playwright_metrics" in status:
            metrics = status["playwright_metrics"]
            print(f"   Total Actions: {metrics.get('total_actions', 0)}")
            print(f"   Success Rate: {metrics.get('success_rate', 0):.2%}")
            print(f"   Avg Duration: {metrics.get('average_duration', 0):.2f}s")
        
        if "memory_insights" in status:
            memory = status["memory_insights"]
            brain_status = memory.get("brain_status", {})
            print(f"   Total Memories: {brain_status.get('total_memories', 0)}")
        
        print("\n🎉 Basic navigation example completed!")
        
    except Exception as e:
        print(f"❌ Error during execution: {e}")
    
    finally:
        print("\n🔄 Shutting down crew...")
        await crew.shutdown()
        print("✅ Shutdown complete")


if __name__ == "__main__":
    asyncio.run(basic_navigation_example())