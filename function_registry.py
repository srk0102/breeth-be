"""
Clean Function Registry - ONLY UXP Functions That Work
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

class FunctionCategory(Enum):
    SEQUENCE_OPERATIONS = "sequence_operations"

@dataclass
class Parameter:
    name: str
    type: str
    description: str
    required: bool = True
    default: Any = None

@dataclass
class FunctionDefinition:
    name: str
    category: FunctionCategory
    description: str
    parameters: List[Parameter]
    returns: str
    examples: List[str]
    extendscript_call: str

class FunctionRegistry:
    """Registry of ONLY the 4 UXP functions that actually work"""
    
    def __init__(self):
        self.functions: Dict[str, FunctionDefinition] = {}
        self._register_all_functions()
    
    def _register_all_functions(self):
        """Register only the 4 working UXP functions"""
        
        self.register(FunctionDefinition(
            name="getCurrentSequenceInfo",
            category=FunctionCategory.SEQUENCE_OPERATIONS,
            description="Get information about the current active sequence including name and track counts",
            parameters=[],
            returns="Sequence information with name, video tracks, and audio tracks count",
            examples=[
                "what's in my sequence?",
                "show me sequence info",
                "get current sequence",
                "what's in my timeline?",
                "tell me about my project",
                "what's happening in my timeline?"
            ],
            extendscript_call="getCurrentSequenceInfo()"
        ))
        
        self.register(FunctionDefinition(
            name="getTrackCount",
            category=FunctionCategory.SEQUENCE_OPERATIONS,
            description="Get the number of video and audio tracks in the current sequence",
            parameters=[],
            returns="Object with videoTracks and audioTracks count",
            examples=[
                "how many tracks do I have?",
                "count tracks",
                "how many video tracks?",
                "number of audio tracks",
                "show track count"
            ],
            extendscript_call="getTrackCount()"
        ))
        
        self.register(FunctionDefinition(
            name="getSequenceDuration",
            category=FunctionCategory.SEQUENCE_OPERATIONS,
            description="Get the total duration of the current sequence in seconds",
            parameters=[],
            returns="Duration in seconds with frame rate info",
            examples=[
                "how long is my sequence?",
                "sequence duration",
                "timeline length",
                "how long is this project?",
                "what's the duration?"
            ],
            extendscript_call="getSequenceDuration()"
        ))
        
        self.register(FunctionDefinition(
            name="renameSequence",
            category=FunctionCategory.SEQUENCE_OPERATIONS,
            description="Rename the current sequence",
            parameters=[
                Parameter("newName", "string", "New name for the sequence", required=True)
            ],
            returns="Success status with old and new names",
            examples=[
                "rename sequence to 'Final Cut'",
                "change sequence name to 'Version 2'",
                "call this sequence 'Master Edit'",
                "rename this to 'Draft 1'"
            ],
            extendscript_call="renameSequence('{newName}')"
        ))
    
    def register(self, func: FunctionDefinition):
        """Register a function"""
        self.functions[func.name] = func
    
    def get_function(self, name: str) -> Optional[FunctionDefinition]:
        """Get a function by name"""
        return self.functions.get(name)
    
    def search_functions(self, query: str) -> List[FunctionDefinition]:
        """Search functions by query string"""
        query_lower = query.lower()
        results = []
        
        for func in self.functions.values():
            if query_lower in func.name.lower():
                results.append(func)
                continue
            if query_lower in func.description.lower():
                results.append(func)
                continue
            for example in func.examples:
                if query_lower in example.lower():
                    results.append(func)
                    break
        
        return results
    
    def get_all_functions_for_llm(self) -> List[Dict[str, Any]]:
        """Get all functions formatted for LLM"""
        return [
            {
                "name": func.name,
                "description": func.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        param.name: {
                            "type": param.type,
                            "description": param.description
                        }
                        for param in func.parameters
                    },
                    "required": [p.name for p in func.parameters if p.required]
                }
            }
            for func in self.functions.values()
        ]
    
    def generate_extendscript_call(self, function_name: str, arguments: Dict[str, Any]) -> str:
        """Generate ExtendScript call"""
        func = self.get_function(function_name)
        if not func:
            raise ValueError(f"Function {function_name} not found")
        
        call = func.extendscript_call
        for key, value in arguments.items():
            if isinstance(value, str):
                call = call.replace(f"{{{key}}}", value)
            elif isinstance(value, bool):
                call = call.replace(f"{{{key}}}", str(value).lower())
            elif isinstance(value, (int, float)):
                call = call.replace(f"{{{key}}}", str(value))
            elif isinstance(value, dict) or isinstance(value, list):
                import json
                call = call.replace(f"{{{key}}}", json.dumps(value))
        
        return call

# Global registry instance
registry = FunctionRegistry()
