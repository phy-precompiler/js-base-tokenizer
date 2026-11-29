"""Javascript code tokenizer that comform base tokenizer protocol of project `phy`."""

# imports
import json
import shutil
import subprocess
import token as builtin_token
from pathlib import Path
from typing import Callable

from phy_js_base_tokenizer._compat import StdTokType, TokGen, TokInfo

# local imports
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
JS_ENTRY = Path(__file__).resolve().parent / '_js' / 'main.mjs'


class JavascriptsBaseToknzer:
    """This base tokenizer delegates lexing work to `acronjs`. Since acronjs is a nodejs
    library, a bridge based on subprocess is used to share data.

    Performance is not the primary consideration for this plugin yet:
     + Lazy source inputs (which `readline` gives) will be concatencated until EOF for an
       entire source. This is essential for recognize real line segmentations.
     + It actually involves AST parser to recongnize certain tokens, not only lexer.
    """

    def generate_toks(self, str_readline: Callable[[], str]) -> TokGen:
        """tokenize readline callable that return str"""
        # read all lines; some complex lexing work involves parser that relies on full code
        entire_content = ''.join(iter(str_readline, ''))

        # check nodejs executable
        nodejs_runtime = shutil.which('node')
        if nodejs_runtime is None:
            raise RuntimeError(
                'Node.js is required. Please install Node.js and ensure it is in PATH.'
            )

        # run
        _result = subprocess.run(
            ['node', str(JS_ENTRY)],
            input=entire_content.encode('utf-8'),
            capture_output=True,
            check=True,
        )

        for line in _result.stdout.decode('utf-8').split('\n'):
            if not line:
                continue

            _row_token = json.loads(line)

            _token_type = _row_token['type']
            _line = ''.join(_row_token['src_lines'])
            _string = _row_token['string']
            _start = tuple(_row_token['start'].values())
            _end = tuple(_row_token['end'].values())

            if _token_type in OP_LITERALS:
                yield TokInfo.new_op(
                    op_literal=_token_type,
                    start=_start,
                    end=_end,
                    line=_line,
                )

            elif _token_type in KEYWORD_LITERALS:
                yield TokInfo(
                    type=builtin_token.NAME,
                    string=_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=StdTokType.NAME,
                )

            elif _token_type == 'num':
                yield TokInfo(
                    type=builtin_token.NUMBER,
                    string=_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=StdTokType.NUMBER,
                )

            elif _token_type == 'string':
                yield TokInfo(
                    type=builtin_token.STRING,
                    string=_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=StdTokType.STRING,
                )

            elif _token_type == 'newline':
                yield TokInfo(
                    type=builtin_token.NEWLINE,
                    string=_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=StdTokType.NEWLINE,
                )

            elif _token_type == 'eof':
                yield TokInfo(
                    type=builtin_token.ENDMARKER,
                    string=_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=StdTokType.ENDMARKER,
                )

            elif _token_type == 'regexp':
                yield TokInfo(
                    type=None,
                    string=_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=None,
                    ns_type=REGEXP,
                )

            elif _token_type == 'template':
                yield TokInfo(
                    type=None,
                    string=_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=None,
                    ns_type=TEMPLATE,
                )

            elif _token_type == 'invalidTemplate':
                yield TokInfo(
                    type=None,
                    string=_string,
                    start=_start,
                    end=_end,
                    line=_line,
                    std_type=None,
                    ns_type=INVALID_TEMPLATE,
                )

            elif _token_type == 'privateId':
                yield TokInfo(
                    type=None,
                    string=_string,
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
