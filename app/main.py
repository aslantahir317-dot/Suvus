from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

app = FastAPI(title="SUVUS API", version="0.1.0")
WEB_DIR = ROOT / "web"
WEB_DIR.mkdir(exist_ok=True)
app.mount("/assets", StaticFiles(directory=WEB_DIR), name="assets")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)


class ChatResponse(BaseModel):
    reply: str
    model: str
    mode: str


@app.get("/")
async def home() -> FileResponse:
    page = WEB_DIR / "index.html"
    if not page.exists():
        raise HTTPException(status_code=404, detail="Web interface not found")
    return FileResponse(page)


@app.get("/api/health")
async def health() -> dict[str, Any]:
    configured = bool(os.getenv("LLM_BASE_URL") and os.getenv("LLM_MODEL"))
    return {
        "status": "ok",
        "service": "SUVUS",
        "version": "0.1.0",
        "model_configured": configured,
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(body: ChatRequest) -> ChatResponse:
    base_url = os.getenv("LLM_BASE_URL", "").strip().rstrip("/")
    api_key = os.getenv("LLM_API_KEY", "").strip()
    model = os.getenv("LLM_MODEL", "").strip()

    if not base_url or not model:
        return ChatResponse(
            reply=(
                "SUVUS API çalışıyor. Gerçek yapay zekâ yanıtları için "
                "bir model sağlayıcısı veya yerel model yapılandırılmalı. "
                "API anahtarını GitHub'a yükleme; sunucunun ortam değişkenlerinde sakla."
            ),
            model="not-configured",
            mode="setup",
        )

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "Sen SUVUS adlı Türkçe konuşabilen, açık ve güvenli bir yapay zekâ asistanısın.",
            },
            {"role": "user", "content": body.message},
        ],
        "temperature": 0.7,
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
        reply = data["choices"][0]["message"]["content"]
        return ChatResponse(reply=str(reply), model=model, mode="provider")
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Model sağlayıcısı hata döndürdü: HTTP {exc.response.status_code}",
        ) from exc
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=502,
            detail="Model sağlayıcısına ulaşılamadı veya yanıt biçimi geçersiz.",
        ) from exc
