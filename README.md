# Thrillophilia AI Voice Calling Agent - Browser POC

A browser-based AI voice calling agent demo for Thrillophilia that enables natural voice conversations to collect travel requirements.

## Phase 1 Scope

This is a Phase 1 proof-of-concept focusing on:
- Browser-based voice interaction (microphone → speaker)
- Speech-to-Text using Whisper
- Conversational AI using Qwen3 Instruct
- Text-to-Speech using Coqui TTS
- Travel information collection (5 required fields)
- Local development environment

**NOT included in Phase 1:**
- Telephony integration (Exotel, Twilio)
- CRM/Pulse integration
- n8n workflows
- Authentication/user accounts
- Database persistence
- Production deployment
- Payment processing

## Architecture

```
┌─────────────────┐
│   Browser UI    │
│  (HTML/JS/CSS)  │
└────────┬────────┘
         │ WebSocket
         ↓
┌─────────────────────────────────────────────────────────┐
│              FastAPI Backend (Python)                    │
├─────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   STT Module │  │  LLM Module  │  │  TTS Module  │  │
│  │   (Whisper)  │  │ (Qwen3)      │  │ (Coqui TTS)  │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
│                          ↓                               │
│                  ┌──────────────┐                        │
│                  │ Travel Agent │                        │
│                  │ + State Mgmt │                        │
│                  └──────────────┘                        │
└─────────────────────────────────────────────────────────┘
```

### Data Flow

1. **User speaks** → Browser captures microphone audio
2. **WebSocket** → Audio sent to backend
3. **STT (Whisper)** → Audio transcribed to text
4. **Travel Agent** → Processes text, updates state, generates response
5. **LLM (Qwen3)** → Generates contextual response
6. **TTS (Coqui TTS)** → Converts response to speech
7. **WebSocket** → Audio sent back to browser
8. **Browser** → Plays audio through speakers

## Prerequisites

- **Python**: 3.9 or higher
- **System Memory**: Minimum 8GB RAM (16GB+ recommended)
- **Storage**: 10GB+ free space for models
- **GPU**: NVIDIA GPU with CUDA support (optional but recommended)
- **Operating System**: Windows, macOS, or Linux

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RAM | 8GB | 16GB+ |
| CPU | 2 cores | 4+ cores |
| GPU | None | NVIDIA GPU with 6GB+ VRAM |
| Storage | 10GB | 20GB+ |

The application automatically detects hardware and adjusts configuration accordingly.

## Installation

### 1. Clone or Setup Project

```bash
cd "C:\Users\Thrillophilia\Desktop\voice agent"
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 4. Configure Environment

Copy the example environment file and configure it:

```bash
# Windows
copy .env.example .env

# macOS/Linux
cp .env.example .env
```

Edit `.env` file with your configuration:

```env
# Server Configuration
HOST=0.0.0.0
PORT=8000

# Speech-to-Text (Whisper)
STT_MODEL=base
# Options: tiny, base, small, medium, large

# LLM (Qwen3 Instruct)
LLM_MODEL=Qwen/Qwen2.5-3B-Instruct
# Alternatives: Qwen/Qwen2.5-7B-Instruct (requires more GPU memory)
LLM_MAX_TOKENS=512
LLM_TEMPERATURE=0.7

# Text-to-Speech
TTS_MODEL=tts_models/en/ljspeech/tacotron
```

### 5. Model Downloads

Models are downloaded automatically on first run. Total download size:
- Whisper (base): ~150MB
- Qwen2.5-3B-Instruct: ~6GB
- Coqui TTS: ~200MB

**Note:** First startup may take 10-30 minutes depending on internet speed.

## Running the Application

### Start Backend

```bash
# From the project root
cd backend
python main.py
```

The server will:
1. Detect system hardware
2. Display recommended configuration
3. Load AI models
4. Start server on `http://0.0.0.0:8000`

### Access Frontend

Open your browser and navigate to:
```
http://localhost:8000/static/index.html
```

Or open the frontend file directly:
```
file:///C:/Users/Thrillophilia/Desktop/voice%20agent/frontend/index.html
```

## Usage

### Starting a Call

1. Click the **"Start Call"** button
2. Grant microphone permission when prompted
3. Wait for the AI greeting
4. Speak naturally to respond

### During the Call

- **Listening**: Red pulsing indicator - AI is waiting for your response
- **Thinking**: Orange pulsing indicator - AI is processing your response
- **Speaking**: Green pulsing indicator - AI is responding
- **Complete**: Green solid indicator - Conversation finished

### Travel Information Collected

The AI collects 5 pieces of information:
1. **Destination** - Where you want to travel
2. **Travel dates** - When you want to travel
3. **Travellers** - Number of people
4. **Budget** - Approximate budget
5. **Trip type** - Family, honeymoon, adventure, etc.

### Ending the Call

Click **"End Call"** to terminate the conversation.

## Testing

### Run Unit Tests

```bash
cd backend
pytest tests/test_agent.py -v
```

### Test Cases Included

1. **Destination extraction**: "I want to go to Kashmir"
2. **Multiple field extraction**: "We are four people going to Goa in December"
3. **Budget extraction**: "Our budget is around 70 thousand"
4. **Trip type extraction**: "We want a honeymoon trip"
5. **Ambiguous dates handling**: "I don't know the exact dates"
6. **Unrelated question handling**: "Can you tell me today's stock price?"

### Manual Testing

1. Start the application
2. Click "Start Call"
3. Grant microphone permission
4. Verify AI greeting plays
5. Respond to questions naturally
6. Verify transcriptions appear in UI
7. Verify travel requirements update
8. Complete the 5-question conversation
9. Verify summary and confirmation

## Configuration

### Model Selection

#### Whisper (STT)
- `tiny`: Fastest, lowest accuracy (~70MB)
- `base`: Good balance (~150MB) **[Default]**
- `small`: Better accuracy (~500MB)
- `medium`: High accuracy (~1.5GB)
- `large`: Best accuracy (~3GB)

#### Qwen (LLM)
- `Qwen/Qwen2.5-3B-Instruct`: Fast, lower memory (~6GB) **[Default]**
- `Qwen/Qwen2.5-7B-Instruct`: Better quality, more memory (~14GB)
- `Qwen/Qwen2.5-14B-Instruct`: Best quality, high memory (~26GB)

#### TTS
- `tts_models/en/ljspeech/tacotron`: Good quality **[Default]**
- `tts_models/en/vctk/vits`: Faster inference

### Hardware Optimization

The application automatically:
- Detects CUDA/GPU availability
- Falls back to CPU if GPU unavailable
- Recommends optimal model sizes
- Uses quantization on GPU when possible

Manual overrides in `.env`:
```env
STT_DEVICE=cuda  # Force CUDA (or cpu)
LLM_DEVICE=cuda  # Force CUDA (or cpu)
TTS_DEVICE=cuda  # Force CUDA (or cpu)
```

## Troubleshooting

### Microphone Access Denied

**Problem**: Browser blocks microphone access

**Solution**:
1. Check browser permissions
2. Allow microphone access for localhost
3. Try using HTTPS if on remote server

### Model Loading Slow

**Problem**: Models take long to load

**Solution**:
1. First run always downloads models - be patient
2. Check internet connection
3. Use smaller models (STT_MODEL=tiny, LLM_MODEL=3B)
4. Ensure sufficient disk space

### Out of Memory Errors

**Problem**: Application crashes with OOM error

**Solution**:
1. Use smaller models
2. Close other applications
3. Add more RAM
4. Use CPU instead of GPU (slower but less memory)
5. Enable quantization (automatic on GPU)

### Poor Speech Recognition

**Problem**: Whisper transcribes incorrectly

**Solution**:
1. Use larger Whisper model (small or medium)
2. Speak clearly and close to microphone
3. Reduce background noise
4. Ensure good microphone quality

### Slow Response Times

**Problem**: AI takes long to respond

**Solution**:
1. Use GPU if available
2. Use smaller models
3. Reduce LLM_MAX_TOKENS
4. Check system resources

### WebSocket Connection Failed

**Problem**: Frontend cannot connect to backend

**Solution**:
1. Ensure backend is running
2. Check HOST/PORT in .env
3. Check firewall settings
4. Verify URL in browser matches backend

### TTS Audio Not Playing

**Problem**: AI response not heard

**Solution**:
1. Check browser audio permissions
2. Ensure speakers are working
3. Check browser console for errors
4. Verify TTS model loaded correctly

## Project Structure

```
voice agent/
├── backend/
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration management
│   ├── requirements.txt       # Python dependencies
│   ├── api/
│   │   ├── websocket.py       # WebSocket handler
│   │   └── __init__.py
│   ├── ai/
│   │   ├── stt.py            # Whisper STT implementation
│   │   ├── llm.py            # Qwen LLM implementation
│   │   ├── tts.py            # Coqui TTS implementation
│   │   └── __init__.py
│   ├── agent/
│   │   ├── agent.py          # Travel agent logic
│   │   ├── state.py          # Conversation state management
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── prompts.py        # System prompts
│   │   └── __init__.py
│   ├── utils/
│   │   ├── hardware.py       # Hardware detection
│   │   └── __init__.py
│   └── tests/
│       ├── test_agent.py     # Agent unit tests
│       └── __init__.py
├── frontend/
│   ├── index.html            # Main HTML interface
│   ├── style.css             # Styling
│   └── app.js                # Frontend JavaScript
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## Key Technologies

- **Backend**: Python, FastAPI, WebSocket
- **STT**: OpenAI Whisper
- **LLM**: Qwen2.5 Instruct (via Transformers)
- **TTS**: Coqui TTS
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Audio**: Web Audio API, MediaRecorder API

## Development Notes

### Adding New STT Models

To replace Whisper:
1. Edit `backend/ai/stt.py`
2. Implement new STT class with `transcribe()` method
3. Update configuration in `config.py`

### Adding New LLM Models

To replace Qwen:
1. Edit `backend/ai/llm.py`
2. Implement new LLM class with `generate_structured_response()` method
3. Update system prompt if needed
4. Update configuration in `config.py`

### Adding New TTS Models

To replace Coqui TTS:
1. Edit `backend/ai/tts.py`
2. Implement new TTS class with `synthesize()` method
3. Update configuration in `config.py`

### Modifying Agent Behavior

To change conversation flow:
1. Edit `backend/agent/prompts.py` for system prompt
2. Edit `backend/agent/agent.py` for conversation logic
3. Edit `backend/agent/schemas.py` for data structures

## Future Phases

Planned for future development:
- Phase 2: Telephony integration (Exotel/Twilio)
- Phase 3: CRM/Pulse integration
- Phase 4: n8n workflow automation
- Phase 5: Authentication and user accounts
- Phase 6: Database persistence
- Phase 7: Production deployment
- Phase 8: Advanced features (RAG, fine-tuning, etc.)

## License

This is a proprietary project for Thrillophilia.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review system requirements
3. Check browser console for errors
4. Review backend logs for errors

## Success Criteria

✅ Phase 1 POC is complete when you can:
- Start the application locally
- Click "Start Call"
- Grant microphone permission
- Hear the AI's greeting
- Speak naturally
- See your speech transcribed
- Have the AI understand your response
- Hear the AI reply through speakers
- See the conversation in the UI
- See the five travel fields update
- Complete the five-question conversation
- Have the AI summarize collected information
- Confirm the information
- End the call

---

**Built with ❤️ for Thrillophilia**
