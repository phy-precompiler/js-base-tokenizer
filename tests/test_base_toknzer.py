"""test javascript base tokenzier"""

# imports
from io import StringIO

import pytest
import polars as pl

# local imports
from phy_js_base_tokenizer._base_toknzer import JavascriptsBaseToknzer


@pytest.mark.skip()
def test_valid_source_code():
    """test valid source code"""
    # code_content = "const x = 123;"
    # code_content = ""
    # code_content = "const x = 123n;"   # bigint
    # code_content = "const x = /abc/g;"   # regexp
    # code_content = "const x = 1; // hello"   # comment line
    # code_content = "/* hello\nworld */"  # comment block
    # code_content = "#!/usr/bin/env node\nfoo();"  # shebang
    # code_content = '"😀";'  # unicode
    # code_content = "const 变量 = 123;"  # unicode
    # code_content = '"😀😀😀";'  # unicode
    # code_content = "x;\ny;"  # multiple lines
    # code_content = "x;\r\ny;"  # multiple lines
    # code_content = "x = y\nz = w;"  # implicit new line
    # code_content = "class SomeCls { #privateMember; }"  # private id
    code_content = "const str = `hello ${someone}`"  # template

    code_readline = StringIO(code_content).readline

    # create token generator by base tokenizer
    base_toknzer = JavascriptsBaseToknzer()
    tok_gen = base_toknzer.generate_toks(code_readline)

    # print as table
    pl.Config.set_tbl_rows(-1)  # DO NOT fold rows
    df = pl.DataFrame(
        [
            {
                'type': _tok.union_type,
                'string': _tok.string,
                'start': _tok.start,
                'end': _tok.end,
            }
            for _tok in tok_gen
        ]
    )
    print(df)


@pytest.mark.skip()
def test_invalid_source_code():
    """test invalid source code"""
    # code_content = "const x = @;"
    # code_content = "const x = 1  # wrong comment"
    # code_content = "/* wrong comment"
    # code_content = "let x = 1e+;"
    # code_content = "let x = /\[/z;"
    code_content = "const x;"

    code_readline = StringIO(code_content).readline

    # create token generator by base tokenizer
    base_toknzer = JavascriptsBaseToknzer()
    tok_gen = base_toknzer.generate_toks(code_readline)

    # print as table
    pl.Config.set_tbl_rows(-1)  # DO NOT fold rows
    df = pl.DataFrame(
        [
            {
                'type': _tok.union_type,
                'string': _tok.string,
                'start': _tok.start,
                'end': _tok.end,
            }
            for _tok in tok_gen
        ]
    )
    print(df)
