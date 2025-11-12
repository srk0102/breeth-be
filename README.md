# Breeth AI Backend

Agentic AI backend for Adobe Premiere Pro automation, inspired by [nanochat](https://github.com/karpathy/nanochat).

## Overview

This backend provides an intelligent AI agent that:
- Understands natural language requests about video editing
- Analyzes Premiere Pro project context
- Automatically determines which functions to call
- Executes appropriate ExtendScript operations
- Handles complex multi-step tasks

## Architecture

```
┌─────────────────┐
│  CEP Panel      │
│  (React UI)     │
└────────┬────────┘
         │
         │ HTTP/REST
         │
┌────────▼────────┐
│  FastAPI Server │
│  (server.py)    │
└────────┬────────┘
         │
         ├──► Agent (agent.py)
         │    ├──► OpenAI GPT-4
         │    └──► Function Calling
         │
         └──► Function Registry
              (function_registry.py)
                   │
                   ▼
            ExtendScript Functions
```

## Features

### 🤖 Intelligent Agent
- Uses OpenAI GPT-4 for natural language understanding
- Automatically maps user requests to Premiere Pro functions
- Multi-step task execution
- Context-aware responses

### 📚 Function Registry
- Comprehensive registry of 30+ Premiere Pro functions
- Organized by categories:
  - Clip Operations
  - Sequence Operations
  - Effects
  - File Operations
  - And more...

### 🔄 Fallback Mode
- If OpenAI API key is not available, falls back to pattern matching
- Basic functionality without requiring API costs

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- OpenAI API key (recommended but optional)

### Setup Steps

1. **Navigate to the backend directory:**
   ```bash
   cd ai-backend
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # Activate on macOS/Linux:
   source venv/bin/activate
   
   # Activate on Windows:
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-api-key-here
   ```
   
   Get your API key from: https://platform.openai.com/api-keys

5. **Run the server:**
   ```bash
   python server.py
   ```

The server will start on `http://127.0.0.1:8000`

## Usage

### Starting the Server

```bash
# Make sure you're in the ai-backend directory
cd ai-backend

# Activate virtual environment (if using one)
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows

# Run the server
python server.py
```

You should see:
```
🚀 Starting Breeth AI Backend Server...
📊 Agent Type: openai
📝 API Documentation: http://127.0.0.1:8000/docs
🏥 Health Check: http://127.0.0.1:8000/health
```

### Testing the API

1. **Health Check:**
   ```bash
   curl http://127.0.0.1:8000/health
   ```

2. **List Available Functions:**
   ```bash
   curl http://127.0.0.1:8000/functions
   ```

3. **Send a Chat Message:**
   ```bash
   curl -X POST http://127.0.0.1:8000/chat \
     -H "Content-Type: application/json" \
     -d '{
       "message": "show me the selected clips",
       "context": {}
     }'
   ```

### API Documentation

Interactive API documentation is available at:
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Example Requests

### Get Selected Clips
```
User: "Show me the selected clips"
AI: Returns information about currently selected clips
ExtendScript: getSelectedClips()
```

### Remove Gaps
```
User: "Remove all gaps from the timeline"
AI: Removes empty spaces using ripple delete
ExtendScript: rippleRemoveAllGaps()
```

### Complex Multi-Step Task
```
User: "Find all gaps and then remove them"
AI: 
  1. Finds gaps with findGapsInVideoTracks()
  2. Shows the gaps to user
  3. Removes them with rippleRemoveAllGaps()
```

### Update Clip Properties
```
User: "Rename the first clip on track 1 to 'Opening Scene'"
AI: Updates clip name
ExtendScript: updateClipProperties(0, 0, {name: 'Opening Scene'}, 'video')
```

## Function Registry

The system includes 30+ registered functions across categories:

### Clip Operations
- `get_selected_clips` - Get info about selected clips
- `get_clip_properties` - Get detailed clip properties
- `update_clip_properties` - Update clip name, in/out points, etc.
- `move_clip` - Reposition clips
- `find_clip_by_name` - Search for clips
- And more...

### Sequence Operations
- `create_sequence` - Create new sequences
- `find_gaps_in_video_tracks` - Detect empty spaces
- `ripple_remove_all_gaps` - Clean up timeline
- `auto_reframe_sequence` - Reframe for social media
- And more...

### Effects
- `get_clip_effects` - List applied effects
- `set_component_properties` - Adjust effect parameters
- And more...

See full list in `function_registry.py`

## Development

### Project Structure
```
breeth/
├── ai-backend/           # THIS DIRECTORY - Backend service
│   ├── server.py         # FastAPI server
│   ├── agent.py          # AI agent with LLM integration
│   ├── function_registry.py  # Function definitions
│   ├── requirements.txt  # Python dependencies
│   ├── .env.example      # Environment template
│   └── README.md         # This file
│
└── Breeth-adobe-plugin/  # CEP Plugin (separate directory)
    └── src/              # Plugin source code
```

**Note:** The backend is intentionally separated from the plugin for modularity,
easier testing, and independent development/deployment.

### Adding New Functions

1. Open `function_registry.py`
2. Add a new `FunctionDefinition` in the `_register_all_functions` method:

```python
self.register(FunctionDefinition(
    name="my_new_function",
    category=FunctionCategory.CLIP_OPERATIONS,
    description="What this function does",
    parameters=[
        Parameter("param1", "string", "Description", required=True),
    ],
    returns="What it returns",
    examples=[
        "Example request 1",
        "Example request 2"
    ],
    extendscript_call="myNewFunction('{param1}')"
))
```

3. Implement the ExtendScript function in the appropriate `ppro` file

### Running in Development

For development with auto-reload:
```bash
uvicorn server:app --reload --host 127.0.0.1 --port 8000
```

## Troubleshooting

### OpenAI API Key Issues
**Problem:** "Could not initialize OpenAI agent"

**Solution:** 
- Make sure `.env` file exists with valid `OPENAI_API_KEY`
- Or set environment variable: `export OPENAI_API_KEY=sk-your-key`
- Server will fall back to SimpleAgent (pattern matching) if no key

### Port Already in Use
**Problem:** "Address already in use"

**Solution:**
```bash
# Find and kill the process using port 8000
lsof -ti:8000 | xargs kill -9

# Or change the port in server.py
```

### CORS Issues
**Problem:** CEP panel can't connect

**Solution:** CORS is enabled for all origins by default. If issues persist, check browser console.

## Nanochat Inspiration

This project is inspired by Andrej Karpathy's [nanochat](https://github.com/karpathy/nanochat):
- Simple, hackable architecture
- Minimal dependencies
- Focus on core functionality
- Easy to understand and extend

Key differences:
- Specialized for Adobe Premiere Pro
- Function calling for automation
- Context-aware project understanding
- CEP panel integration

## Contributing

Contributions are welcome! Areas for improvement:
- More function definitions
- Better context understanding
- Support for After Effects
- Enhanced error handling
- Function parameter validation

## License

See main project LICENSE

## Support

For issues and questions:
- Check the API docs at `/docs`
- Review function registry at `/functions`
- Test with simple pattern matching first (no API key)

