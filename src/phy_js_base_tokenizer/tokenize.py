import json
import subprocess
import token
import shutil
from collections.abc import Iterator
from pathlib import Path
from tokenize import TokenInfo

JS_ENTRY = Path(__file__).resolve().parent / '_js' / 'main.mjs'


def tokenize(source: str) -> Iterator[TokenInfo]:
    executable = shutil.which("node")

    if executable is None:
        raise RuntimeError(
            "Node.js is required. "
            "Please install Node.js and ensure it is in PATH."
        )

    result = subprocess.run(
        ['node', str(JS_ENTRY)],
        input=source.encode('utf-8'),
        capture_output=True,
        check=True,
    )

    for line in result.stdout.decode('utf-8').split('\n'):
        if not line:
            continue

        obj = json.loads(line)

        yield TokenInfo(
            type=getattr(token, obj['type']),
            string=obj['string'],
            start=tuple(obj['start']),
            end=tuple(obj['end']),
            line=obj['line'],
        )
