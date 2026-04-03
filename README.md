# AI Web Browser Assistant

An intelligent CLI assistant that can browse the web, research topics, take screenshots, and generate images using AI.

## What It Does

This application acts as an AI-powered research assistant that understands natural language queries and autonomously navigates the web to find information. It combines:

- **Web Research**: Searches the internet and reads web pages to answer questions
- **Screenshot Capture**: Takes screenshots of the current browser view
- **Image Generation**: Creates AI-generated images based on context

## Pipeline

```
┌─────────────────┐
│   User Input    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Intent Router  │  (LLM classifies: RESEARCH / SCREENSHOT / GENERATE_IMAGE / EXIT)
│    (Gemini)     │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│                      Intent Handlers                         │
├─────────────────┬─────────────────┬─────────────────────────┤
│    RESEARCH     │   SCREENSHOT    │     GENERATE_IMAGE      │
│                 │                 │                         │
│  ┌───────────┐  │  ┌───────────┐  │  ┌───────────────────┐  │
│  │WebAgent   │  │  │ Playwright│  │  │ Gemini (prompt)   │  │
│  │(ReAct)    │  │  │ Screenshot│  │  │        ▼          │  │
│  └─────┬─────┘  │  └───────────┘  │  │ Pollinations.ai   │  │
│        │        │                 │  │ (Flux model)      │  │
│        ▼        │                 │  └───────────────────┘  │
│  ┌───────────┐  │                 │                         │
│  │DuckDuckGo │  │                 │                         │
│  │  Search   │  │                 │                         │
│  └─────┬─────┘  │                 │                         │
│        │        │                 │                         │
│        ▼        │                 │                         │
│  ┌───────────┐  │                 │                         │
│  │ Playwright│  │                 │                         │
│  │ Navigate  │  │                 │                         │
│  └─────┬─────┘  │                 │                         │
│        │        │                 │                         │
│        ▼        │                 │                         │
│  ┌───────────┐  │                 │                         │
│  │ Extract   │  │                 │                         │
│  │   Text    │  │                 │                         │
│  └───────────┘  │                 │                         │
└─────────────────┴─────────────────┴─────────────────────────┘
         │
         ▼
┌─────────────────┐
│  Response to    │
│     User        │
└─────────────────┘
```

## Detailed Flow

### 1. Intent Classification
When the user enters a query, the Gemini LLM classifies it into one of four categories:
- **RESEARCH**: Questions requiring web browsing
- **SCREENSHOT**: Request to capture the current page
- **GENERATE_IMAGE**: Request to create an AI image
- **EXIT**: End the session

### 2. Research Pipeline (WebNavigationAgent)
The WebNavigationAgent uses LangChain's ReAct (Reasoning + Acting) pattern:

1. **Search**: Queries DuckDuckGo for relevant links
2. **Select**: Chooses the most promising result
3. **Navigate**: Opens the URL in Playwright browser
4. **Wait**: Pauses for page load (`wait_for_page` tool)
5. **Extract**: Reads page content
6. **Retry**: If extraction fails, tries the next search result (up to 3 attempts)
7. **Synthesize**: Formulates a response based on gathered information

The agent maintains conversation history for context-aware follow-up questions.

### 3. Screenshot Pipeline
Captures the current Playwright browser page and displays it using PIL.

### 4. Image Generation Pipeline
1. Gemini generates an English image prompt from user input + conversation context
2. The prompt is sent to Pollinations.ai (Flux model)
3. The generated image is displayed to the user

## Setup

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install

# Configure API key
echo "GOOGLE_API_KEY=your_key_here" > .env
```

## Usage

```bash
python main.py
```

Example interactions:
- "What is the Bitcoin price?"
- "Take a screenshot"
- "Generate an image of a futuristic city"
- "Exit"

## Configuration

Edit `config.py` or `.env`:

| Setting | Default | Description |
|---------|---------|-------------|
| `GOOGLE_API_KEY` | - | Required. Your Google AI API key |
| `GEMINI_MODEL` | `gemini-2.0-flash-exp` | Gemini model to use |
| `HEADLESS_MODE` | `True` | Run browser without GUI |
| `CHAT_MODE` | `True` | Minimal logging output |
