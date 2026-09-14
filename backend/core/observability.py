"""
core/observability.py
Centralized, resilient Langfuse AI Observability & Tracing layer for MyHealthChain.

Guarantees:
- Zero-crash fallback: If Langfuse credentials are unconfigured, network fails, or
  telemetry errors occur, business logic continues uninterrupted.
- Full context propagation: Automatically captures traces, spans, generations, token usage,
  user IDs, session IDs, and tags.
"""

import os
import sys
import logging
from typing import Any, Callable, Dict, List, Optional
from dotenv import load_dotenv

# Ensure environment variables are loaded
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"), override=True)

# Standardize LANGFUSE_HOST / LANGFUSE_BASE_URL
_host = os.getenv("LANGFUSE_HOST") or os.getenv("LANGFUSE_BASE_URL") or os.getenv("LANGFUSE_BASEURL") or "https://cloud.langfuse.com"
_host = _host.strip().strip("'\"")
os.environ["LANGFUSE_HOST"] = _host

_pub_key = (os.getenv("LANGFUSE_PUBLIC_KEY") or "").strip().strip("'\"")
_sec_key = (os.getenv("LANGFUSE_SECRET_KEY") or "").strip().strip("'\"")
if _pub_key:
    os.environ["LANGFUSE_PUBLIC_KEY"] = _pub_key
if _sec_key:
    os.environ["LANGFUSE_SECRET_KEY"] = _sec_key

logger = logging.getLogger("myhealthchain.observability")

# Try importing Langfuse SDK decorators and context
_langfuse_available = False
try:
    from langfuse.decorators import observe, langfuse_context
    from langfuse import Langfuse
    _langfuse_available = True
except Exception as e:
    logger.warning(f"⚠️ Langfuse SDK import warning: {e}. Observability fallback active.")
    observe = None
    langfuse_context = None


def is_langfuse_active() -> bool:
    """Returns True if Langfuse is configured with public & secret keys."""
    return bool(_langfuse_available and _pub_key and _sec_key)


def safe_observe(*args, **kwargs) -> Callable:
    """
    Resilient decorator wrapping langfuse.decorators.observe.
    If Langfuse is unavailable or unconfigured, acts as a transparent pass-through.
    """
    if _langfuse_available and observe:
        try:
            return observe(*args, **kwargs)
        except Exception as e:
            logger.warning(f"⚠️ Langfuse observe decorator initialization notice: {e}")

    def noop_decorator(func: Callable) -> Callable:
        return func

    if len(args) == 1 and callable(args[0]) and not kwargs:
        return args[0]
    return noop_decorator


def safe_update_trace(
    user_id: Optional[str] = None,
    session_id: Optional[str] = None,
    tags: Optional[List[str]] = None,
    metadata: Optional[Dict[str, Any]] = None,
    name: Optional[str] = None,
    input: Optional[Any] = None,
    output: Optional[Any] = None,
) -> None:
    """
    Safely update current active Langfuse trace context without throwing exceptions.
    """
    if not is_langfuse_active() or not langfuse_context:
        return

    try:
        update_args: Dict[str, Any] = {}
        if user_id:
            update_args["user_id"] = str(user_id)
        if session_id:
            update_args["session_id"] = str(session_id)
        if tags:
            update_args["tags"] = tags
        if metadata:
            update_args["metadata"] = metadata
        if name:
            update_args["name"] = name
        if input is not None:
            update_args["input"] = input
        if output is not None:
            update_args["output"] = output

        if update_args:
            langfuse_context.update_current_trace(**update_args)
    except Exception as e:
        logger.debug(f"Langfuse trace update notice: {e}")


def safe_update_observation(
    input: Optional[Any] = None,
    output: Optional[Any] = None,
    model: Optional[str] = None,
    usage: Optional[Dict[str, Any]] = None,
    metadata: Optional[Dict[str, Any]] = None,
    name: Optional[str] = None,
) -> None:
    """
    Safely record LLM generation / span observation data into active context.
    """
    if not is_langfuse_active() or not langfuse_context:
        return

    try:
        update_args: Dict[str, Any] = {}
        if input is not None:
            update_args["input"] = input
        if output is not None:
            update_args["output"] = output
        if model:
            update_args["model"] = model
        if usage:
            update_args["usage"] = usage
        if metadata:
            update_args["metadata"] = metadata
        if name:
            update_args["name"] = name

        if update_args:
            langfuse_context.update_current_observation(**update_args)
    except Exception as e:
        logger.debug(f"Langfuse observation update notice: {e}")


def safe_flush() -> None:
    """Safely flushes any queued Langfuse telemetry events in background task manager."""
    if not is_langfuse_active() or not langfuse_context:
        return
    try:
        langfuse_context.flush()
    except Exception as e:
        logger.debug(f"Langfuse flush notice: {e}")
