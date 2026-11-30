"""Javascript code tokenizer that comform base tokenizer protocol of project `phy`."""

# imports
import json
import shutil
import subprocess
import token as builtin_token
from pathlib import Path
from typing import Callable

# local imports
from phy_js_base_tokenizer._compat import StdTokType, TokGen, TokInfo
from phy_js_base_tokenizer._meta import FOREIGN_JS_NAMESPACE
from phy_js_base_tokenizer._tok import (
    INVALID_TEMPLATE,
    KEYWORD_LITERALS,
    OP_LITERALS,
    PRIVATE_ID,
    REGEXP,
    TEMPLATE,
)

# constants
JS_ENTRY_FILE = Path(__file__).resolve().parent / '_js' / 'main.mjs'


class JavascriptsBaseToknzer:
    """This base tokenizer delegates lexing work to `acronjs`. Since acronjs is a nodejs
    library, a bridge based on subprocess is used to share data.

    Performance is not the primary consideration for this plugin yet:
     + Lazy source inputs (which `readline` gives) will be concatencated until EOF for an
       entire source. This is essential for recognize real line segmentations.
     + It actually involves AST parser to recongnize certain tokens, not only lexer.
    """

    # class attributes
    _js_entry_file: Path = JS_ENTRY_FILE

    # instance attributes
    _nodejs_executable: str

    def __init__(self):
        """check node runtime & necessary packages"""
        # check nodejs executable
        nodejs_executable = shutil.which('node')
        if nodejs_executable is None:
            raise RuntimeError(
                'Node.js is required. Please install Node.js and ensure it is in PATH.'
            )

        self._nodejs_executable = nodejs_executable

        # check npm & acornjs installed
        npm_executable = shutil.which('npm')
        acornjs_found = False
        if npm_executable is not None:
            acornjs_found = (
                subprocess.run(
                    [npm_executable, 'list', '-g', 'acorn', '--depth=0'],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                ).returncode
                == 0
            )

        if not acornjs_found:
            raise RuntimeError(
                'acronjs is required. Please install it globally via `npm install -g acron`.'
            )

    def generate_toks(self, str_readline: Callable[[], str]) -> TokGen:
        """tokenize readline callable that return str"""
        # read all lines; some complex lexing work involves parser that relies on full code
        entire_content = ''.join(iter(str_readline, ''))

        # run node script and outputs to stdout
        _json_lines_result = subprocess.run(
            ['node', str(self._js_entry_file)],
            input=entire_content.encode('utf-8'),
            capture_output=True,
            check=True,
        )

        # parse json lines of stdout to `phy` tokinfo
        for line in _json_lines_result.stdout.decode('utf-8').split('\n'):
            if not line:
                continue

            _row_token = json.loads(line)

            _token_type = _row_token['type']
            _line = ''.join(_row_token['src_lines'])
            _token_string = _row_token['string']
            _start = tuple(_row_token['start'].values())
            _end = tuple(_row_token['end'].values())

            if _token_type in OP_LITERALS:
                yield TokInfo.new_op(
                    # DO NOT use `_token_type`, in case for union op literal like '++/--'
                    op_literal=_token_string,  
                    start=_start,
                    end=_end,
                    line=_line,
                )

            elif _token_type in KEYWORD_LITERALS:
                yield TokInfo(
                    type=builtin_token.NAME,
                    string=_token_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=StdTokType.NAME,
                )

            elif _token_type == 'num':
                yield TokInfo(
                    type=builtin_token.NUMBER,
                    string=_token_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=StdTokType.NUMBER,
                )

            elif _token_type == 'string':
                yield TokInfo(
                    type=builtin_token.STRING,
                    string=_token_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=StdTokType.STRING,
                )

            elif _token_type == 'newline':
                yield TokInfo(
                    type=builtin_token.NEWLINE,
                    string=_token_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=StdTokType.NEWLINE,
                )

            elif _token_type == 'eof':
                yield TokInfo(
                    type=builtin_token.ENDMARKER,
                    string=_token_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=StdTokType.ENDMARKER,
                )

            elif _token_type == 'regexp':
                yield TokInfo(
                    type=None,
                    string=_token_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=None,
                    ns_type=REGEXP,
                )

            elif _token_type == 'template':
                yield TokInfo(
                    type=None,
                    string=_token_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=None,
                    ns_type=TEMPLATE,
                )

            elif _token_type == 'invalidTemplate':
                yield TokInfo(
                    type=None,
                    string=_token_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=None,
                    ns_type=INVALID_TEMPLATE,
                )

            elif _token_type == 'privateId':
                yield TokInfo(
                    type=None,
                    string=_token_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=None,
                    ns_type=PRIVATE_ID,
                )

            else:
                raise NotImplementedError

    class Meta:
        """meta internal class"""

        namespace = FOREIGN_JS_NAMESPACE
