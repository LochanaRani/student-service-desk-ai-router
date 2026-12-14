"""Async streaming simulation used to test chunk assembly and interruption."""
import asyncio


async def simulated_stream(chunks, *, interrupt_after=None, delay=0):
    for index, chunk in enumerate(chunks):
        if interrupt_after is not None and index >= interrupt_after:
            raise asyncio.CancelledError("Simulated stream interruption")
        if delay:
            await asyncio.sleep(delay)
        yield chunk


async def collect_stream(chunks, *, interrupt_after=None):
    parts = []
    try:
        async for chunk in simulated_stream(chunks, interrupt_after=interrupt_after):
            parts.append(chunk)
        return {"text": "".join(parts), "complete": True, "error": None}
    except asyncio.CancelledError:
        return {"text": "".join(parts), "complete": False, "error": "Stream interrupted"}
