"""Local stdio connectivity helper. No model edits. Connect only after user GO."""
import asyncio
import argparse
import json
import sys
sys.path.insert(0, "C:/live2d-test")
from model_work import client

async def main(connect=False):
    async with client() as session:
        listing = await session.list_tools()
        print(json.dumps({"tools": [t.name for t in listing.tools]}, ensure_ascii=True))
        if connect:
            result = await session.call_tool("cubism_native_connect", {})
            for c in result.content:
                if getattr(c, "type", "") == "text":
                    print(c.text)
            if result.isError:
                raise RuntimeError("MCP connect failed; do not edit a model")
        result = await session.call_tool("cubism_native_status", {"lightweight": True})
        for c in result.content:
            if getattr(c, "type", "") == "text":
                print(c.text)
        if result.isError:
            raise RuntimeError("Status failed; current editor/UID not established")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--go-connect", action="store_true",
                        help="Only after user GO: attach to the existing supported Editor")
    asyncio.run(main(parser.parse_args().go_connect))
