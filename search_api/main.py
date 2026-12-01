import asyncio
import sys

from granian import Granian, loops
from granian.constants import Interfaces


@loops.register('auto')
def build_loop():
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    return asyncio.new_event_loop()


if __name__ == "__main__":
    Granian("search_api.connectors.asgi:app", interface=Interfaces.ASGI).serve()
