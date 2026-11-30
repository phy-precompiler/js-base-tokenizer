"""test javascript base tokenzier"""

# imports
from io import StringIO

import polars as pl

# local imports
from phy_js_base_tokenizer._base_toknzer import JavascriptsBaseToknzer


# @pytest.mark.skip()
def test_base_toknzer():
    """test javascript base tokenzier"""
    code_string = """const x = 123;"""
    code_readline = StringIO(code_string).readline

    # create token generator by base tokenizer
    base_toknzer = JavascriptsBaseToknzer()
    tok_gen = base_toknzer.generate_toks(code_readline)

    # print as table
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
