"""
ai_config.py
Centralized AI Configuration, Client Management, and Safe API Execution Wrapper
for MyHealthChain with full Langfuse AI Observability.

Hybrid Model Architecture:
- MODEL_TEXT_FAST ("gemini-3.5-flash-lite"): Optimized for fast direct Q&A, OCR, Summaries, RAG, and Insights.
- MODEL_TOOL_AGENT ("gemini-2.5-flash"): Optimized for multi-turn Agent Tool Calling, Function Calling, Database Operations, and Expert Pharmacist Agentic AI.
- MODEL_EMBEDDING ("text-embedding-004"): Vector embedding generation.
"""

import os
import asyncio
import time
from typing import Any, Dict, List, Optional
from google import genai
from google.genai import types

from core.observability import safe_observe, safe_update_observation

# ── Model Registry Definitions ──────────────────────────────────────────────
MODEL_TEXT_FAST = "gemini-3.5-flash-lite"
MODEL_TEXT_FAST_FALLBACK = "gemini-3.1-flash-lite"

MODEL_TOOL_AGENT = "gemini-2.5-flash"
MODEL_TOOL_AGENT_FALLBACK = "gemini-2.0-flash"

MODEL_EMBEDDING = "text-embedding-004"
MODEL_EMBEDDING_FALLBACK = "embedding-001"

_client_instance: Optional[genai.Client] = None

def get_ai_client() -> genai.Client:
    """Return singleton instance of Google GenAI Client with resilient key initialization."""
    global _client_instance
    api_key = os.getenv("GEMINI_API_KEY") or "AIzaSyDummyTestKeyForCIBuild123456789"
    if not _client_instance or getattr(_client_instance, '_api_key', None) != api_key:
        try:
            _client_instance = genai.Client(api_key=api_key)
            setattr(_client_instance, '_api_key', api_key)
        except Exception as e:
            print(f"⚠️ Warning: GenAI client initialization notice: {e}")
            _client_instance = genai.Client(api_key="AIzaSyDummyTestKeyForCIBuild123456789")
            setattr(_client_instance, '_api_key', "AIzaSyDummyTestKeyForCIBuild123456789")
    return _client_instance


def _format_input_for_telemetry(contents: Any) -> Any:
    """Helper to convert various contents formats (str, list, Part, etc.) into clean telemetry input."""
    if isinstance(contents, str):
        return contents
    if isinstance(contents, list):
        formatted = []
        for item in contents:
            if isinstance(item, str):
                formatted.append(item)
            elif hasattr(item, "text") and item.text:
                formatted.append(item.text)
            elif hasattr(item, "parts"):
                parts_text = [p.text for p in getattr(item, "parts", []) if hasattr(p, "text") and p.text]
                formatted.append(" ".join(parts_text) if parts_text else str(item))
            else:
                formatted.append(str(item))
        return formatted if len(formatted) > 1 else (formatted[0] if formatted else str(contents))
    return str(contents)


@safe_observe(as_type="generation", name="gemini_generate_content")
async def safe_generate_content(
    contents: Any,
    task_type: str = "text_fast",
    config: Optional[types.GenerateContentConfig] = None,
    client: Optional[genai.Client] = None
) -> types.GenerateContentResponse:
    """
    Safely invoke client.models.generate_content with:
    1. Automatic model selection based on task_type ("text_fast" or "tool_agent")
    2. Model fallback if model is unavailable or throws 404 / 400
    3. Exponential backoff retry on 429 Rate Limit (RESOURCE_EXHAUSTED)
    4. Automatic Langfuse Generation recording (prompts, outputs, model name, token metrics)
    """
    if client is None:
        client = get_ai_client()

    primary_model = MODEL_TEXT_FAST if task_type == "text_fast" else MODEL_TOOL_AGENT
    fallback_model = MODEL_TEXT_FAST_FALLBACK if task_type == "text_fast" else MODEL_TOOL_AGENT_FALLBACK

    models_to_try = [primary_model, fallback_model]
    last_exception = None

    for model_name in models_to_try:
        for attempt in range(3):
            try:
                response = await asyncio.to_thread(
                    client.models.generate_content,
                    model=model_name,
                    contents=contents,
                    config=config
                )

                # Extract token usage and response output for Langfuse Generation tracking
                usage = None
                if hasattr(response, "usage_metadata") and response.usage_metadata:
                    usage = {
                        "input": getattr(response.usage_metadata, "prompt_token_count", None),
                        "output": getattr(response.usage_metadata, "candidates_token_count", None),
                        "total": getattr(response.usage_metadata, "total_token_count", None),
                    }

                resp_output = getattr(response, "text", None) or str(response)

                safe_update_observation(
                    input=_format_input_for_telemetry(contents),
                    output=resp_output,
                    model=model_name,
                    usage=usage,
                    metadata={"task_type": task_type, "model_selected": model_name, "attempt": attempt + 1}
                )

                return response
            except Exception as e:
                last_exception = e
                err_str = str(e)
                # 429 Rate Limit / Transient Network Disconnect Retry
                if ("429" in err_str or "RESOURCE_EXHAUSTED" in err_str or "quota" in err_str.lower() or "disconnected" in err_str.lower() or "503" in err_str or "500" in err_str) and attempt < 2:
                    wait_time = (attempt + 1) * 2
                    print(f"⏳ [{model_name}] Network / Server error ({err_str[:60]}), retrying in {wait_time}s (attempt {attempt + 1}/3)...")
                    await asyncio.sleep(wait_time)
                # Model unavailable / deprecated / 404 / 400 -> Switch to fallback model immediately
                elif "404" in err_str or "NOT_FOUND" in err_str or "no longer available" in err_str.lower() or "INVALID_ARGUMENT" in err_str or "disconnected" in err_str.lower():
                    print(f"⚠️ Model {model_name} failed with error: {err_str[:120]}. Trying fallback model {fallback_model}...")
                    break
                else:
                    print(f"⚠️ Model {model_name} attempt {attempt+1} failed: {err_str[:100]}")
                    if attempt == 2:
                        break
                    await asyncio.sleep(1)

    if last_exception:
        safe_update_observation(
            input=_format_input_for_telemetry(contents),
            output=f"ERROR: {str(last_exception)}",
            model=primary_model,
            metadata={"task_type": task_type, "error": str(last_exception)}
        )
        raise last_exception
    raise RuntimeError("Failed to generate content after retries.")


@safe_observe(name="gemini_embed_content")
async def safe_embed_content(
    contents: str,
    task_type: str = "RETRIEVAL_DOCUMENT",
    output_dimensionality: int = 768,
    client: Optional[genai.Client] = None
) -> Any:
    """
    Safely invoke client.models.embed_content with automatic fallback for embedding models
    and Langfuse observation tracing.
    """
    if client is None:
        client = get_ai_client()

    models_to_try = [MODEL_EMBEDDING, MODEL_EMBEDDING_FALLBACK, "embedding-001"]
    last_exception = None

    for model_name in models_to_try:
        try:
            config = types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=output_dimensionality
            )
            res = await asyncio.to_thread(
                client.models.embed_content,
                model=model_name,
                contents=contents,
                config=config
            )
            safe_update_observation(
                input=contents[:500] if isinstance(contents, str) else str(contents)[:500],
                model=model_name,
                metadata={"task_type": task_type, "output_dimensionality": output_dimensionality}
            )
            return res
        except Exception as e:
            last_exception = e
            err_str = str(e)
            if "404" in err_str or "NOT_FOUND" in err_str or "supported" in err_str.lower():
                print(f"⚠️ Embedding model {model_name} not found or not supported. Retrying with fallback...")
                continue
            else:
                # Try without output_dimensionality config if config rejected
                try:
                    res = await asyncio.to_thread(
                        client.models.embed_content,
                        model=model_name,
                        contents=contents
                    )
                    safe_update_observation(
                        input=contents[:500] if isinstance(contents, str) else str(contents)[:500],
                        model=model_name,
                        metadata={"task_type": task_type}
                    )
                    return res
                except Exception:
                    raise e

    if last_exception:
        raise last_exception
    raise RuntimeError("Failed to generate embedding after retries.")
