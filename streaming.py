"""Async streaming helpers used for deterministic offline tests."""
import asyncio

async def simulated_stream(chunks, fail_after=None):
    for index, chunk in enumerate(chunks):
        if fail_after is not None and index >= fail_after:
            raise RuntimeError("Stream interrupted")
        await asyncio.sleep(0)
        yield chunk

async def collect_stream(chunks, fail_after=None):
    collected = []
    async for chunk in simulated_stream(chunks, fail_after=fail_after):
        collected.append(chunk)
    return "".join(collected)
