import token
from tokenize import TokenInfo

import pytest

from phy_js_base_tokenizer.tokenize import tokenize


def test_basic_tokens() -> None:
    tokens = list(tokenize('const x = 123;'))

    assert [t.type for t in tokens] == [
        token.NAME,
        token.NAME,
        token.OP,
        token.NUMBER,
        token.OP,
        token.ENDMARKER,
    ]

    assert [t.string for t in tokens] == [
        'const',
        'x',
        '=',
        '123',
        ';',
        '',
    ]


def test_token_info() -> None:
    source = 'const x = 123;'

    assert next(tokenize(source)) == TokenInfo(
        type=token.NAME,
        string='const',
        start=(1, 0),
        end=(1, 5),
        line=source,
    )


def test_unicode() -> None:
    source = '"😀"'

    assert next(tokenize(source)) == TokenInfo(
        type=token.STRING,
        string=source,
        start=(1, 0),
        end=(1, 3),
        line=source,
    )


@pytest.mark.parametrize('newline', ['\n', '\r\n', '\r'])
def test_newline(newline: str) -> None:
    tokens = list(tokenize(f'x{newline}y'))

    assert tokens[1].type == token.NL
    assert tokens[1].string == newline
    assert tokens[2].start == (2, 0)


@pytest.mark.parametrize(
    ('source', 'kind'),
    [
        ('const', token.NAME),
        ('123', token.NUMBER),
        ('123n', token.NUMBER),
        ('"hello"', token.STRING),
        ('===', token.OP),
        ('// hello', token.COMMENT),
        ('/* hello */', token.COMMENT),
    ],
)
def test_token_kind(source: str, kind: int) -> None:
    tok = next(tokenize(source))

    assert tok.type == kind
    assert tok.string == source
