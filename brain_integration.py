"""
Bolor-Brain MCP Integration for BB-NSAF-Crew
"""
import asyncio
import json
import subprocess
import os
import sys
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
from datetime import datetime, timedelta
import uuid
from loguru import logger

# Try to import MCP client
try:
    from mcp.client import Client, StdioServerParameters
    MCP_AVAILABLE = True
except ImportError:
    try:
        from mcp import Client, StdioServerParameters
        MCP_AVAILABLE = True
    except ImportError:
        MCP_AVAILABLE = False
        logger.warning("MCP SDK not available. Install with: pip install mcp")

from config import Config


class BolorBrainMCP:
    """Bolor-Brain MCP client for cognitive memory operations"""
    
    def __init__(self, config: Config):
        self.config = config
        self.brain_path = Path(config.mcp.bolor_brain_path)
        self.storage_path = Path(config.mcp.storage_path)
        self.client = None
        self.is_connected = False
        
        # Validate brain installation
        if not self.brain_path.exists():
            raise FileNotFoundError(f"Bolor-Brain path not found: {self.brain_path}")
            
        self.brain_script = self.brain_path / "brain_mcp_server.py"
        if not self.brain_script.exists():
            raise FileNotFoundError(f"Brain MCP server script not found: {self.brain_script}")
        
        # Check MCP availability
        if not MCP_AVAILABLE:
            logger.warning("MCP SDK not available, using fallback implementation")
        
        logger.info(f"Bolor-Brain MCP initialized with path: {self.brain_path}")
    
    async def connect(self) -> bool:
        """Connect to the Bolor-Brain MCP server"""
        if not MCP_AVAILABLE:
            return await self._fallback_connect()
            
        try:
            env = os.environ.copy()
            env.update({
                "BRAIN_STORAGE_PATH": str(self.storage_path.absolute()),
                "PYTHONPATH": str(self.brain_path.absolute())
            })
            
            # Create MCP client with stdio server parameters
            server_params = StdioServerParameters(
                command=sys.executable,
                args=[str(self.brain_script)],
                env=env
            )
            
            self.client = Client(server_params)
            await self.client.connect()
            
            self.is_connected = True
            logger.info("Connected to Bolor-Brain MCP server via MCP client")
            return True
                
        except Exception as e:
            logger.error(f"Failed to connect to Bolor-Brain MCP server: {e}")
            # Try fallback
            return await self._fallback_connect()
    
    async def _fallback_connect(self) -> bool:
        """Fallback connection method without MCP SDK"""
        try:
            # Direct import of brain functionality
            sys.path.insert(0, str(self.brain_path))
            
            # Import the brain directly
            import importlib.util
            spec = importlib.util.spec_from_file_location("brain_server", self.brain_script)
            brain_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(brain_module)
            
            # Access the brain instance
            self.brain_direct = brain_module.brain
            self.is_connected = True
            logger.info("Connected to Bolor-Brain via direct import (fallback)")
            return True
            
        except Exception as e:
            logger.error(f"Fallback connection failed: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from the Bolor-Brain MCP server"""
        if self.client:
            try:
                await self.client.close()
                self.is_connected = False
                logger.info("Disconnected from Bolor-Brain MCP server")
            except Exception as e:
                logger.error(f"Error disconnecting from brain server: {e}")
        else:
            self.is_connected = False
            logger.info("Disconnected from Bolor-Brain (direct mode)")
    
    async def _call_brain_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Call a brain tool via MCP or direct access"""
        if not self.is_connected:
            await self.connect()
        
        try:
            if MCP_AVAILABLE and self.client:
                # Use MCP client
                result = await self.client.call_tool(tool_name, parameters)
                if result.content and len(result.content) > 0:
                    content = result.content[0]
                    if hasattr(content, 'text'):
                        return json.loads(content.text)
                return {"error": "No response from MCP server"}
                
            elif hasattr(self, 'brain_direct'):
                # Use direct brain access (fallback)
                return await self._call_direct_brain(tool_name, parameters)
            else:
                raise RuntimeError("No brain connection available")
                
        except Exception as e:
            logger.error(f"Brain tool call failed: {e}")
            return {"error": str(e)}
    
    async def _call_direct_brain(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Direct brain tool calls without MCP"""
        try:
            if tool_name == "store_memory":
                memory_id = self.brain_direct.store_memory(
                    content=parameters["content"],
                    memory_type=parameters["memory_type"],
                    metadata=parameters.get("metadata", {}),
                    modality=parameters.get("modality", "text"),
                    emotional_valence=parameters.get("emotional_valence", 0.0),
                    importance=parameters.get("importance", 0.5)
                )
                return {
                    "memory_id": memory_id,
                    "status": "stored",
                    "memory_type": parameters["memory_type"]
                }
            
            elif tool_name == "retrieve_memories":
                memories = self.brain_direct.retrieve_memories(
                    query=parameters["query"],
                    memory_types=parameters.get("memory_types"),
                    limit=parameters.get("limit", 5)
                )
                return {
                    "query": parameters["query"],
                    "memories_found": len(memories),
                    "memories": [
                        {
                            "id": m.id,
                            "content": m.content,
                            "memory_type": m.memory_type,
                            "metadata": m.metadata,
                            "timestamp": m.timestamp,
                            "strength": m.strength
                        } for m in memories
                    ]
                }
                
            elif tool_name == "get_brain_status":
                return self.brain_direct.get_memory_statistics()
            
            elif tool_name == "process_with_attention":
                return self.brain_direct.process_with_attention(parameters["input_text"])
            
            else:
                return {"error": f"Unknown tool: {tool_name}"}
                
        except Exception as e:
            return {"error": str(e)}
    
    async def store_memory(self, 
                          content: str, 
                          memory_type: str, 
                          metadata: Optional[Dict[str, Any]] = None,
                          emotional_valence: float = 0.0,
                          importance: float = 0.5) -> str:
        """Store a memory in the brain"""
        parameters = {
            "content": content,
            "memory_type": memory_type,
            "metadata": metadata or {},
            "emotional_valence": emotional_valence,
            "importance": importance
        }
        
        result = await self._call_brain_tool("store_memory", parameters)
        if "error" in result:
            logger.error(f"Failed to store memory: {result['error']}")
            return ""
        
        memory_id = result.get("memory_id", "")
        logger.debug(f"Stored {memory_type} memory: {memory_id}")
        return memory_id
    
    async def retrieve_memories(self, 
                              query: str, 
                              memory_types: Optional[List[str]] = None, 
                              limit: int = 5) -> List[Dict[str, Any]]:
        """Retrieve memories from the brain"""
        parameters = {
            "query": query,
            "memory_types": memory_types,
            "limit": limit
        }
        
        result = await self._call_brain_tool("retrieve_memories", parameters)
        if "error" in result:
            logger.error(f"Failed to retrieve memories: {result['error']}")
            return []
        
        memories = result.get("memories", [])
        logger.debug(f"Retrieved {len(memories)} memories for query: {query}")
        return memories
    
    async def process_with_attention(self, input_text: str) -> Dict[str, Any]:
        """Process input using brain's attention mechanism"""
        parameters = {"input_text": input_text}
        
        result = await self._call_brain_tool("process_with_attention", parameters)
        if "error" in result:
            logger.error(f"Failed to process with attention: {result['error']}")
            return {"response": "Processing failed", "confidence": 0.0}
        
        return result
    
    async def get_brain_status(self) -> Dict[str, Any]:
        """Get current brain status"""
        result = await self._call_brain_tool("get_brain_status", {})
        if "error" in result:
            logger.error(f"Failed to get brain status: {result['error']}")
            return {}
        
        return result
    
    async def add_feedback(self, interaction_id: str, feedback_type: str, score: float):
        """Add feedback for adaptive learning"""
        parameters = {
            "interaction_id": interaction_id,
            "feedback_type": feedback_type,
            "score": score
        }
        
        result = await self._call_brain_tool("add_feedback", parameters)
        if "error" in result:
            logger.error(f"Failed to add feedback: {result['error']}")
            
        logger.debug(f"Added {feedback_type} feedback ({score}) for interaction {interaction_id}")


class CognitiveMemoryManager:
    """Manages cognitive memory systems for the crew"""
    
    def __init__(self, config: Config):
        self.config = config
        self.brain = BolorBrainMCP(config)
        self.session_memories = []
        self.memory_stats = {
            "working": {"stored": 0, "retrieved": 0},
            "episodic": {"stored": 0, "retrieved": 0},
            "semantic": {"stored": 0, "retrieved": 0},
            "procedural": {"stored": 0, "retrieved": 0},
            "emotional": {"stored": 0, "retrieved": 0}
        }
    
    async def initialize(self) -> bool:
        """Initialize the cognitive memory system"""
        success = await self.brain.connect()
        if success:
            # Store initialization memory
            await self.store_session_start()
        return success
    
    async def shutdown(self):
        """Shutdown the cognitive memory system"""
        await self.store_session_end()
        await self.brain.disconnect()
    
    async def store_session_start(self):
        """Store session start memory"""
        session_memory = {
            "session_start": datetime.utcnow().isoformat(),
            "config": self.config.to_dict()
        }
        
        await self.brain.store_memory(
            content=f"New BB-NSAF-Crew session started at {session_memory['session_start']}",
            memory_type="episodic",
            metadata=session_memory,
            importance=0.7
        )
    
    async def store_session_end(self):
        """Store session end memory"""
        session_stats = {
            "session_end": datetime.utcnow().isoformat(),
            "memory_stats": self.memory_stats,
            "total_session_memories": len(self.session_memories)
        }
        
        await self.brain.store_memory(
            content=f"BB-NSAF-Crew session ended at {session_stats['session_end']}",
            memory_type="episodic",
            metadata=session_stats,
            importance=0.6
        )
    
    async def store_task_execution(self, 
                                 task_description: str, 
                                 execution_result: Dict[str, Any]) -> str:
        """Store task execution in episodic memory"""
        success = execution_result.get("overall_success", False)
        duration = execution_result.get("duration", 0)
        
        memory_content = f"Task: {task_description} | Success: {success} | Duration: {duration:.2f}s"
        
        emotional_valence = 0.8 if success else -0.3
        importance = 0.9 if not success else 0.6  # Failures are more important to remember
        
        memory_id = await self.brain.store_memory(
            content=memory_content,
            memory_type="episodic",
            metadata={
                "task_type": "execution",
                "task_description": task_description,
                "success": success,
                "duration": duration,
                "strategy": execution_result.get("strategy", {}),
                "execution_results": execution_result.get("execution_results", [])
            },
            emotional_valence=emotional_valence,
            importance=importance
        )
        
        self.memory_stats["episodic"]["stored"] += 1
        self.session_memories.append(memory_id)
        
        return memory_id
    
    async def store_skill_learning(self, 
                                 skill_name: str, 
                                 skill_data: Dict[str, Any], 
                                 performance_score: float) -> str:
        """Store learned skill in procedural memory"""
        memory_content = f"Skill: {skill_name} | Performance: {performance_score:.3f}"
        
        memory_id = await self.brain.store_memory(
            content=memory_content,
            memory_type="procedural",
            metadata={
                "skill_name": skill_name,
                "performance_score": performance_score,
                "skill_data": skill_data,
                "learning_timestamp": datetime.utcnow().isoformat()
            },
            importance=min(1.0, performance_score + 0.2)
        )
        
        self.memory_stats["procedural"]["stored"] += 1
        return memory_id
    
    async def store_domain_knowledge(self, 
                                   concept: str, 
                                   knowledge_data: Dict[str, Any], 
                                   confidence: float = 0.7) -> str:
        """Store domain knowledge in semantic memory"""
        memory_content = f"Knowledge: {concept}"
        
        memory_id = await self.brain.store_memory(
            content=memory_content,
            memory_type="semantic",
            metadata={
                "concept": concept,
                "knowledge_data": knowledge_data,
                "confidence": confidence,
                "domain": knowledge_data.get("domain", "general")
            },
            importance=confidence
        )
        
        self.memory_stats["semantic"]["stored"] += 1
        return memory_id
    
    async def store_working_context(self, 
                                  context_type: str, 
                                  context_data: Dict[str, Any]) -> str:
        """Store current working context in working memory"""
        memory_content = f"Context: {context_type}"
        
        memory_id = await self.brain.store_memory(
            content=memory_content,
            memory_type="working",
            metadata={
                "context_type": context_type,
                "context_data": context_data,
                "timestamp": datetime.utcnow().isoformat()
            },
            importance=0.3  # Working memory is temporary
        )
        
        self.memory_stats["working"]["stored"] += 1
        return memory_id
    
    async def store_emotional_association(self, 
                                        trigger: str, 
                                        emotional_response: Dict[str, Any], 
                                        valence: float) -> str:
        """Store emotional association in emotional memory"""
        memory_content = f"Emotion: {trigger} -> {emotional_response.get('emotion', 'neutral')}"
        
        memory_id = await self.brain.store_memory(
            content=memory_content,
            memory_type="emotional",
            metadata={
                "trigger": trigger,
                "emotional_response": emotional_response,
                "valence": valence,
                "intensity": emotional_response.get("intensity", 0.5)
            },
            emotional_valence=valence,
            importance=abs(valence)  # More intense emotions are more important
        )
        
        self.memory_stats["emotional"]["stored"] += 1
        return memory_id
    
    async def recall_similar_tasks(self, task_description: str, limit: int = 3) -> List[Dict[str, Any]]:
        """Recall similar tasks from episodic memory"""
        memories = await self.brain.retrieve_memories(
            query=task_description,
            memory_types=["episodic"],
            limit=limit
        )
        
        self.memory_stats["episodic"]["retrieved"] += len(memories)
        return memories
    
    async def recall_relevant_skills(self, skill_context: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Recall relevant skills from procedural memory"""
        memories = await self.brain.retrieve_memories(
            query=skill_context,
            memory_types=["procedural"],
            limit=limit
        )
        
        self.memory_stats["procedural"]["retrieved"] += len(memories)
        return memories
    
    async def recall_domain_knowledge(self, concept: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Recall domain knowledge from semantic memory"""
        memories = await self.brain.retrieve_memories(
            query=concept,
            memory_types=["semantic"],
            limit=limit
        )
        
        self.memory_stats["semantic"]["retrieved"] += len(memories)
        return memories
    
    async def get_current_context(self, context_type: str, limit: int = 3) -> List[Dict[str, Any]]:
        """Get current working memory context"""
        memories = await self.brain.retrieve_memories(
            query=context_type,
            memory_types=["working"],
            limit=limit
        )
        
        self.memory_stats["working"]["retrieved"] += len(memories)
        return memories
    
    async def get_emotional_context(self, trigger: str, limit: int = 3) -> List[Dict[str, Any]]:
        """Get emotional associations"""
        memories = await self.brain.retrieve_memories(
            query=trigger,
            memory_types=["emotional"],
            limit=limit
        )
        
        self.memory_stats["emotional"]["retrieved"] += len(memories)
        return memories
    
    async def consolidate_session_learning(self) -> Dict[str, Any]:
        """Consolidate learning from the current session"""
        consolidation_result = {
            "session_duration": 0,
            "memories_created": len(self.session_memories),
            "memory_distribution": self.memory_stats,
            "key_insights": [],
            "performance_patterns": {}
        }
        
        if self.session_memories:
            # Analyze session patterns
            episodic_memories = await self.brain.retrieve_memories(
                query="task execution",
                memory_types=["episodic"],
                limit=20
            )
            
            # Extract performance patterns
            success_count = 0
            total_duration = 0
            task_types = {}
            
            for memory in episodic_memories:
                metadata = memory.get("metadata", {})
                if metadata.get("task_type") == "execution":
                    if metadata.get("success"):
                        success_count += 1
                    total_duration += metadata.get("duration", 0)
                    
                    task_desc = metadata.get("task_description", "")
                    # Simple task categorization
                    if "navigate" in task_desc.lower():
                        task_types["navigation"] = task_types.get("navigation", 0) + 1
                    elif "click" in task_desc.lower():
                        task_types["interaction"] = task_types.get("interaction", 0) + 1
                    elif "extract" in task_desc.lower():
                        task_types["extraction"] = task_types.get("extraction", 0) + 1
            
            if episodic_memories:
                consolidation_result["performance_patterns"] = {
                    "success_rate": success_count / len(episodic_memories),
                    "average_duration": total_duration / len(episodic_memories),
                    "task_distribution": task_types
                }
                
                # Generate insights
                success_rate = consolidation_result["performance_patterns"]["success_rate"]
                if success_rate > 0.8:
                    consolidation_result["key_insights"].append("High success rate indicates good performance")
                elif success_rate < 0.5:
                    consolidation_result["key_insights"].append("Low success rate suggests need for improvement")
                
                avg_duration = consolidation_result["performance_patterns"]["average_duration"]
                if avg_duration > 20:
                    consolidation_result["key_insights"].append("Long task duration may indicate inefficiency")
        
        # Store consolidation memory
        await self.brain.store_memory(
            content=f"Session consolidation: {len(self.session_memories)} memories, {consolidation_result['performance_patterns'].get('success_rate', 0):.2f} success rate",
            memory_type="semantic",
            metadata=consolidation_result,
            importance=0.8
        )
        
        return consolidation_result
    
    async def get_memory_insights(self) -> Dict[str, Any]:
        """Get insights from the cognitive memory system"""
        brain_status = await self.brain.get_brain_status()
        
        insights = {
            "brain_status": brain_status,
            "session_stats": self.memory_stats,
            "session_memories": len(self.session_memories),
            "memory_distribution": {}
        }
        
        # Calculate memory distribution
        total_memories = brain_status.get("total_memories", 0)
        if total_memories > 0:
            memory_types = brain_status.get("memory_types", {})
            for mem_type, count in memory_types.items():
                insights["memory_distribution"][mem_type] = {
                    "count": count,
                    "percentage": (count / total_memories) * 100
                }
        
        return insights