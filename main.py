"""
AI Literacy Tutor — FastAPI Backend
Powered by Claude claude-opus-4-6 with multimodal (text + vision) support.
"""

import base64
import json
import os
from typing import Optional

import anthropic
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from phases import PHASES, get_all_phases, get_phase

app = FastAPI(title="AI Literacy Tutor", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static frontend files
frontend_dir = os.path.join(os.path.dirname(__file__), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

# In-memory session store (phase_id → conversation history)
sessions: dict[str, list] = {}


def get_session_messages(session_id: str) -> list:
    if session_id not in sessions:
        sessions[session_id] = []
    return sessions[session_id]


def build_welcome_message(phase_id: int) -> str:
    phase = get_phase(phase_id)
    if not phase:
        return "Hello! I'm your literacy tutor. Let's learn together!"

    welcomes = {
        1: (
            "Hello there! 🌟 I'm your reading friend! "
            "We're going to have SO much fun learning about letters and sounds! "
            "Are you ready to play? What's your name? 😊"
        ),
        2: (
            "Hi! I'm your Sound Detective! 🔍 "
            "Today we're going to listen very carefully to the sounds in words. "
            "It's like a secret code! Ready to be a sound detective? "
            "Let's start — can you tell me a word you know?"
        ),
        3: (
            "Welcome, Super Reader! 📖 "
            "We're going to learn how letters and sounds work together to make words. "
            "Every letter has a special sound — and YOU are going to learn them all! "
            "Let's start with some sounds. Do you know what sound the letter S makes?"
        ),
        4: (
            "Hey, Reader! ⚡ "
            "We're going to work on reading smoothly and expressively — "
            "like a real storyteller! We'll practice reading quickly AND with great expression. "
            "Tell me: what's something you've been reading lately?"
        ),
        5: (
            "Hello, Word Explorer! 🌍 "
            "Today we're going to dive deep into stories, discover amazing new words, "
            "and sharpen our reading superpowers. "
            "Tell me — what have you been reading? Or would you like to share a story or passage?"
        ),
    }
    return welcomes.get(phase_id, "Welcome! I'm your literacy tutor. Let's get started!")


@app.get("/")
async def root():
    """Serve the frontend."""
    index_path = os.path.join(frontend_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "AI Literacy Tutor API", "docs": "/docs"}


@app.get("/api/phases")
async def list_phases():
    """Return all available literacy phases."""
    return {"phases": get_all_phases()}


@app.get("/api/phases/{phase_id}")
async def get_phase_detail(phase_id: int):
    """Return details for a specific phase."""
    phase = get_phase(phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")
    return {
        "id": phase.id,
        "name": phase.name,
        "age_range": phase.age_range,
        "description": phase.description,
        "focus_areas": phase.focus_areas,
        "activities": phase.activities,
        "sight_words": phase.sight_words,
    }


@app.post("/api/session/start")
async def start_session(
    phase_id: int = Form(...),
    session_id: str = Form(...),
):
    """Initialize a new tutoring session for a given phase."""
    phase = get_phase(phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")

    # Clear previous session
    sessions[session_id] = []

    welcome = build_welcome_message(phase_id)
    return {
        "session_id": session_id,
        "phase_id": phase_id,
        "phase_name": phase.name,
        "welcome_message": welcome,
    }


@app.post("/api/chat")
async def chat(
    session_id: str = Form(...),
    phase_id: int = Form(...),
    message: str = Form(default=""),
    image: Optional[UploadFile] = File(default=None),
):
    """
    Send a message (with optional image) to the AI tutor and get a streaming response.
    Multimodal: supports text + image (JPEG, PNG, GIF, WebP).
    """
    phase = get_phase(phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")

    messages = get_session_messages(session_id)

    # Build user content (text + optional image)
    user_content = []

    if image:
        raw = await image.read()
        b64 = base64.standard_b64encode(raw).decode("utf-8")
        media_type = image.content_type or "image/jpeg"
        # Validate media type
        allowed = {"image/jpeg", "image/png", "image/gif", "image/webp"}
        if media_type not in allowed:
            raise HTTPException(status_code=400, detail=f"Unsupported image type: {media_type}")
        user_content.append({
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": media_type,
                "data": b64,
            },
        })

    if message.strip():
        user_content.append({"type": "text", "text": message.strip()})
    elif not image:
        raise HTTPException(status_code=400, detail="Message or image required")

    # If image only, add a prompt
    if image and not message.strip():
        user_content.append({"type": "text", "text": "Please look at this image and help me practice my literacy skills with it."})

    messages.append({"role": "user", "content": user_content})

    async def stream_response():
        collected_text = []
        try:
            with client.messages.stream(
                model="claude-opus-4-6",
                max_tokens=1024,
                system=phase.system_prompt,
                messages=messages,
                thinking={"type": "adaptive"},
            ) as stream:
                for event in stream:
                    if (
                        event.type == "content_block_delta"
                        and event.delta.type == "text_delta"
                    ):
                        chunk = event.delta.text
                        collected_text.append(chunk)
                        yield f"data: {json.dumps({'type': 'text', 'content': chunk})}\n\n"

            # Save assistant message to history (text only for storage)
            full_response = "".join(collected_text)
            messages.append({"role": "assistant", "content": full_response})

            yield f"data: {json.dumps({'type': 'done'})}\n\n"

        except anthropic.APIError as e:
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"

    return StreamingResponse(
        stream_response(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.delete("/api/session/{session_id}")
async def clear_session(session_id: str):
    """Clear conversation history for a session."""
    sessions.pop(session_id, None)
    return {"message": "Session cleared"}


@app.get("/api/activities/{phase_id}")
async def get_activities(phase_id: int):
    """Get activities and sight words for a phase."""
    phase = get_phase(phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")
    return {
        "activities": phase.activities,
        "sight_words": phase.sight_words,
        "focus_areas": phase.focus_areas,
    }


@app.post("/api/activity/generate")
async def generate_activity(
    phase_id: int = Form(...),
    activity_type: str = Form(...),
    session_id: str = Form(...),
):
    """Generate a specific practice activity for the current phase."""
    phase = get_phase(phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")

    prompt = f"""Generate a single, engaging {activity_type} activity appropriate for {phase.name} ({phase.age_range}).

The activity should:
1. Be clearly explained in 2-3 sentences
2. Include 3-5 specific examples or practice items
3. Be immediately actionable (child can start right now)
4. Be encouraging and fun

Format your response as:
**Activity**: [name]
**Instructions**: [clear instructions]
**Try this**: [3-5 specific items to practice]
**Tip**: [one encouragement or teaching tip]"""

    messages = get_session_messages(session_id)
    activity_messages = [{"role": "user", "content": prompt}]

    async def stream_activity():
        collected = []
        try:
            with client.messages.stream(
                model="claude-opus-4-6",
                max_tokens=512,
                system=phase.system_prompt,
                messages=activity_messages,
            ) as stream:
                for event in stream:
                    if (
                        event.type == "content_block_delta"
                        and event.delta.type == "text_delta"
                    ):
                        chunk = event.delta.text
                        collected.append(chunk)
                        yield f"data: {json.dumps({'type': 'text', 'content': chunk})}\n\n"
            yield f"data: {json.dumps({'type': 'done'})}\n\n"
        except anthropic.APIError as e:
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"

    return StreamingResponse(
        stream_activity(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
