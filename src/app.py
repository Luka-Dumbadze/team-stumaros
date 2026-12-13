"""StumarOS HTTP service: tool use (Week 5). The Week 5+ POST /chat triage endpoint joins this app later.

Run:  uvicorn src.app:app --reload
      curl -s localhost:8000/act -H 'content-type: application/json' -H 'X-Room: 204' \\
           -d '{"question": "When is breakfast?"}'
      curl -s -X DELETE 'localhost:8000/guest/data?confirm=204' -H 'X-Room: 204'
"""
from __future__ import annotations

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from .act import act
from .guard import allow, check_secrets
from .tools import forget_room, room_key, verified_room

check_secrets()

app = FastAPI(title="StumarOS")


class Ask(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


@app.post("/act")
def act_endpoint(body: Ask, x_room: str | None = Header(default=None)) -> dict:
    # Stand-in for real sign-in (Week 12). The room this header names counts only if it is an active stay
    # today (AGENTS.md rule, checked in code); otherwise the caller is a visitor. The model never sees it.
    room = verified_room(x_room)
    # Keyed by the verified room, so rotating junk headers lands in the one shared visitor bucket.
    if not allow(room_key(room) if room else "visitor"):
        raise HTTPException(429, "Too many requests. Please wait a minute or ask the front desk.")
    return act(body.question, room=room).to_dict()


@app.delete("/guest/data")
def delete_guest_data(confirm: str = "", x_room: str | None = Header(default=None)) -> dict:
    """Delete what StumarOS keeps about the caller's stay. `confirm` must repeat the room number."""
    room = verified_room(x_room)
    if room is None:
        raise HTTPException(403, "Only a guest who is checked in today can delete this. Ask the front desk.")
    if confirm != room:
        raise HTTPException(400, "Nothing was deleted. Repeat your room number: DELETE /guest/data?confirm=<room>")
    return forget_room(room)
