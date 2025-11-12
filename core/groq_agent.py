"""
Groq Agent - FREE and FAST alternative
Uses Groq's lightning-fast inference (free tier: 14400 requests/day)
"""

from typing import List, Dict, Any, Optional, Tuple
import os
import json
from dotenv import load_dotenv

load_dotenv()

class GroqAgent:
    """
    Agent using Groq (FREE, very fast LLM inference)
    Get API key: https://console.groq.com/keys
    """
    
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY required. Get free key at: https://console.groq.com/keys")
        
        try:
            from groq import Groq
            self.client = Groq(api_key=self.api_key)
            self.model = "openai/gpt-oss-20b"
            print(f"✅ Initialized Groq Agent with model: {self.model}")
        except Exception as e:
            raise ValueError(f"Failed to initialize Groq: {e}")
    
    def process_message(
        self,
        user_message: str,
        conversation_id: str,
        context: Optional[Any] = None
    ) -> Tuple[str, List[str]]:
        """Process message and return response + commands"""
        
        from function_registry import registry
        
        # Build function list
        functions_list = []
        for func in list(registry.functions.values())[:15]:
            params = ", ".join([p.name for p in func.parameters])
            functions_list.append(f"- {func.name}({params}): {func.description}")
        
        available_functions = "\n".join(functions_list)
        
        prompt = f"""You are Breeth AI, a direct and helpful assistant for Adobe Premiere Pro.

AVAILABLE FUNCTIONS (ONLY USE THESE):
{available_functions}

CURRENT CONTEXT:
{json.dumps(context, indent=2) if context else 'No sequence open'}

USER REQUEST: "{user_message}"

INSTRUCTIONS:
1. For greetings → respond warmly, NO functions
2. For questions about sequence/timeline → use getCurrentSequenceInfo()
3. For track count questions → use getTrackCount()
4. For duration questions → use getSequenceDuration()
5. For rename requests → use renameSequence(newName)
6. DON'T list options or ask what they want - just do it!
7. DON'T mention functions that don't exist

RESPONSE FORMAT:
Brief response, then if action needed: EXECUTE: functionName(args)

EXAMPLES:

"hi" → "Hello! I can help you check sequence info, count tracks, get duration, or rename sequences. What would you like?"

"what's in my sequence?" → "Let me check!"
EXECUTE: getCurrentSequenceInfo()

"how many tracks?" → "Counting tracks now!"
EXECUTE: getTrackCount()

"how long is this?" → "Checking duration!"
EXECUTE: getSequenceDuration()

"rename sequence to Test" → "Renaming to 'Test'!"
EXECUTE: renameSequence('Test')

"what can you do?" → "I can check your sequence details, count tracks, get duration, or rename sequences. What would you like to know?"

NOW RESPOND (be direct, execute immediately):"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,  # Lower = more focused, less creative
                max_completion_tokens=500,  # Shorter responses
                top_p=0.9,
            )
            
            result = response.choices[0].message.content
            
            # Parse commands
            commands = []
            lines = result.split('\n')
            response_lines = []
            
            for line in lines:
                if line.strip().startswith('EXECUTE:'):
                    cmd = line.replace('EXECUTE:', '').strip()
                    commands.append(cmd)
                else:
                    response_lines.append(line)
            
            final_response = '\n'.join(response_lines).strip()
            
            return final_response, commands
            
        except Exception as e:
            return f"Error: {str(e)}", []
    
    def clear_conversation(self, conversation_id: str):
        """Clear conversation"""
        pass

