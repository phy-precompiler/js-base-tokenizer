import subprocess
import token
from tokenize import TokenInfo

import pytest

from phy_js_base_tokenizer.tokenize import tokenize


def get_tokens(
    source: str,
    *types: int,
) -> list[TokenInfo]:
    return [
        tok
        for tok in tokenize(source)
        if not types or tok.type in types
    ]


def get_newlines(source: str) -> list[TokenInfo]:
    return get_tokens(source, token.NL, token.NEWLINE)


# @pytest.mark.skip()
@pytest.mark.parametrize(
    ("source", "expected"),
    [
        (
            "const x = 123;",
            [
                (token.NAME, "const"),
                (token.NAME, "x"),
                (token.OP, "="),
                (token.NUMBER, "123"),
                (token.OP, ";"),
                (token.ENDMARKER, ""),
            ],
        ),
        (
            "let x = 1\n",
            [
                (token.NAME, "let"),
                (token.NAME, "x"),
                (token.OP, "="),
                (token.NUMBER, "1"),
                (token.NEWLINE, ""),
                (token.ENDMARKER, ""),
            ],
        ),
        (
            "",
            [
                (token.ENDMARKER, ""),
            ],
        ),
    ],
)
def test_tokenize(source, expected):
    for t in tokenize(source):
        print(token.tok_name.get(t.type), t.string)


    assert [
        (t.type, t.string) for t in tokenize(source)
    ] == expected


@pytest.mark.skip()
@pytest.mark.parametrize(
    ("source", "kind", "expected"),
    [
        ("const x = 123n;", token.NUMBER, "123n"),
        ("const x = 0xff;", token.NUMBER, "0xff"),
        ('const x = "hello";', token.STRING, '"hello"'),
        ("const x = /abc/g;", token.STRING, "/abc/g"),
        ("// hello", token.COMMENT, "// hello"),
        ("/* hello\nworld */", token.COMMENT, "/* hello\nworld */"),
        (
            "#!/usr/bin/env node\nfoo();",
            token.COMMENT,
            "#!/usr/bin/env node",
        ),
    ],
)
def test_token_kind(source, kind, expected):
    tokens = get_tokens(source, kind)

    assert len(tokens) == 1
    assert tokens[0].string == expected


@pytest.mark.skip()
@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("let x = 1\nlet y = 2;", [(token.NEWLINE, "\n")]),
        ("let x = 1\n+ 2;", [(token.NL, "\n")]),
        ("let x = 1;\n", [(token.NL, "\n")]),
        ("let x = 1", [(token.NEWLINE, "")]),
        ("let x = 1   ", [(token.NEWLINE, "")]),
        ("foo()\n(bar());", [(token.NL, "\n")]),
        ("foo()\nbar();", [(token.NEWLINE, "\n")]),
        ("foo()\n[0];", [(token.NL, "\n")]),
        ("obj\n.method();", [(token.NL, "\n")]),
        ("const x = a\n?? b;", [(token.NL, "\n")]),
        ("const x = a\n? b : c;", [(token.NL, "\n")]),
        ("// hello\n", [(token.NL, "\n")]),
        ("let x = 1 // hello\n", [(token.NEWLINE, "\n")]),
        ("let x = 1 // hello", [(token.NEWLINE, "")]),
        ("function f(){return 1}", [(token.NEWLINE, "")]),
        ("function f(){return\n1;}", [(token.NEWLINE, "\n")]),
        ("function f() {}\n", [(token.NL, "\n")]),
        ("for(let i=0;\ni<2; i++) {}", [(token.NL, "\n")]),
        (
            "const x = (\n1 + 2\n);",
            [(token.NL, "\n"), (token.NL, "\n")],
        ),
        (
            "let x = 1\n\n",
            [(token.NEWLINE, "\n"), (token.NL, "\n")],
        ),
        (
            "x\ny\nz",
            [
                (token.NEWLINE, "\n"),
                (token.NEWLINE, "\n"),
                (token.NEWLINE, ""),
            ],
        ),
        (
            "function f(){return /*\n*/ 1}",
            [
                (token.NEWLINE, ""),
                (token.NEWLINE, ""),
            ],
        ),
        ("const x = `hello\nworld`;", []),
        ("const x = ``", [(token.NEWLINE, "")]),
    ],
)
def test_newline(source, expected):
    assert [
        (t.type, t.string) for t in get_newlines(source)
    ] == expected


@pytest.mark.skip()
@pytest.mark.parametrize(
    "separator",
    ["\n", "\r\n", "\r", "\u2028", "\u2029"],
)
@pytest.mark.parametrize("kind", [token.NL, token.NEWLINE])
def test_line_separator(separator, kind):
    prefix = "x;" if kind == token.NL else "x"
    source = f"{prefix}{separator}y;"

    assert get_newlines(source) == [
        TokenInfo(
            type=kind,
            string=separator,
            start=(1, len(prefix)),
            end=(1, len(prefix) + len(separator)),
            line=f"{prefix}{separator}",
        ),
    ]


@pytest.mark.skip()
@pytest.mark.parametrize(
    ("source", "index", "expected"),
    [
        (
            "const x = 123;",
            0,
            TokenInfo(
                token.NAME,
                "const",
                (1, 0),
                (1, 5),
                "const x = 123;",
            ),
        ),
        (
            '"😀";',
            0,
            TokenInfo(
                token.STRING,
                '"😀"',
                (1, 0),
                (1, 3),
                '"😀";',
            ),
        ),
        (
            '"😀";',
            1,
            TokenInfo(
                token.OP,
                ";",
                (1, 3),
                (1, 4),
                '"😀";',
            ),
        ),
        (
            "const 变量 = 123;",
            1,
            TokenInfo(
                token.NAME,
                "变量",
                (1, 6),
                (1, 8),
                "const 变量 = 123;",
            ),
        ),
        (
            "/* hello\nworld */",
            0,
            TokenInfo(
                token.COMMENT,
                "/* hello\nworld */",
                (1, 0),
                (2, 8),
                "/* hello\nworld */",
            ),
        ),
        (
            "let x = 1",
            -2,
            TokenInfo(
                token.NEWLINE,
                "",
                (1, 9),
                (1, 9),
                "let x = 1",
            ),
        ),
        (
            "let x = 1\nlet y = 2;",
            4,
            TokenInfo(
                token.NEWLINE,
                "\n",
                (1, 9),
                (1, 10),
                "let x = 1\n",
            ),
        ),
        (
            "let x = 1 // hello\n",
            -2,
            TokenInfo(
                token.NEWLINE,
                "\n",
                (1, 18),
                (1, 19),
                "let x = 1 // hello\n",
            ),
        ),
        (
            "x;\n",
            -1,
            TokenInfo(
                token.ENDMARKER,
                "",
                (2, 0),
                (2, 0),
                "",
            ),
        ),
    ],
)
def test_token_info(source, index, expected):
    tokens = list(tokenize(source))

    assert tokens[index] == expected


@pytest.mark.skip()
@pytest.mark.parametrize(
    ("source", "expected"),
    [
        (
            "`hello`;",
            ["`", "hello", "`", ";", ""],
        ),
        (
            "`hello ${name}`;",
            ["`", "hello ", "${", "name", "}", "", "`", ";", ""],
        ),
        (
            "`hello\nworld`;",
            ["`", "hello\nworld", "`", ";", ""],
        ),
        (
            "``;",
            ["`", "", "`", ";", ""],
        ),
    ],
)
def test_template_literal(source, expected):
    assert [
        t.string for t in tokenize(source)
    ] == expected


@pytest.mark.skip()
@pytest.mark.parametrize(
    "source",
    [
        '"unterminated',
        "const",
        "throw\n123;",
        "const x = ;",
        "function f() {",
    ],
)
def test_syntax_error(source):
    with pytest.raises(subprocess.CalledProcessError):
        list(tokenize(source))


@pytest.mark.skip()
@pytest.mark.parametrize(
    "source",
    [
        "",
        "x",
        "x;\n",
        "x\n\ny",
        "const x = 123;",
        'const x = "😀";',
        "const 变量 = 123;",
        "x\r\ny;",
        "x\u2028y;",
        "x\u2029y;",
        "x // comment\n",
        "/* hello\nworld */",
        "function f(){return /*\n*/ 1}",
        "const x = `hello\nworld`;",
    ],
)
def test_token_invariants(source):
    tokens = list(tokenize(source))

    assert tokens
    assert all(isinstance(t, TokenInfo) for t in tokens)

    # ENDMARKER
    assert tokens[-1].type == token.ENDMARKER
    assert tokens[-1].string == ""
    assert tokens[-1].line == ""
    assert tokens[-1].start == tokens[-1].end

    assert sum(
        t.type == token.ENDMARKER for t in tokens
    ) == 1

    # Token position
    for tok in tokens:
        assert tok.start <= tok.end

    # Non-overlapping tokens
    for prev, curr in zip(tokens, tokens[1:]):
        assert prev.end <= curr.start

    # Virtual NEWLINE
    for tok in tokens:
        if tok.type == token.NEWLINE and not tok.string:
            assert tok.start == tok.end