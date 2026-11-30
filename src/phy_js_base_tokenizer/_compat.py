"""Compatible layer for `phy-core`. This submodule should be removed after adding
`phy-core` as dependency.
"""

# imports
import token as builtin_token
from dataclasses import dataclass
from enum import Enum
from typing import Generator, Optional, Protocol, Tuple, Union


class TokType(Protocol):
    """structural typing for union `StdTokType` and `NamespacedTokType`"""

    # instance attributes
    namespace: Optional[str]
    name: str

    # instance methods
    # these boolean properties are defined in cpython source `Include/internal/pycore_token.h`
    def is_terminal(self) -> bool: ...
    def is_eof(self) -> bool: ...
    def is_whitespace(self) -> bool: ...
    def is_string_lit(self) -> bool: ...

    # these boolean properties are for untokenizing
    def is_curly_bracket_escaped(self) -> bool: ...


class StdTokType(Enum):
    """Standard token types are enums of token types in latest python versions (for now 3.14). Removed
    token types (like ASYNC / AWAIT in <3.13) are not inclueded.

    This enum may change regarding python upgrades.
    """

    # these token types are consistent across python versions
    ENDMARKER = 0
    NAME = 1
    NUMBER = 2
    STRING = 3
    NEWLINE = 4
    INDENT = 5
    DEDENT = 6
    NT_OFFSET = 256
    # Leave room for exact operators token types, which are defined in `StdOpExactTokType` enum and
    # takes int value from 7 ~ 54.

    # these token types are inconsistent across python versions
    OP = 128
    TYPE_IGNORE = 129
    TYPE_COMMENT = 130
    SOFT_KEYWORD = 131
    ERRORTOKEN = 132
    ENCODING = 133  # this token type is not used in c tokenizer but exists in `tokenize.py`
    N_TOKENS = 134
    COMMENT = (
        135  # this token type is not used in c tokenizer <3.12, but exists in `tokenize.py`
    )
    NL = 136  # this token type is not used in c tokenizer <3.12, but exists in `tokenize.py`

    # these token types are absent in earlier python versions
    FSTRING_START = 137
    FSTRING_MIDDLE = 138
    FSTRING_END = 139
    TSTRING_START = 140
    TSTRING_MIDDLE = 141
    TSTRING_END = 142

    # these token types are not builtin ones, but created for compatible use
    FSTRING_STRING = 143  # compatible with fstring on cpython <3.12
    TSTRING_STRING = 144  # use tstring cpython <3.14

    # protocol properties
    @property
    def namespace(self) -> None:
        return None

    def __repr__(self):
        """consistent with namespaced token type"""
        return self.name

    # these boolean properties are defined in cpython source `Include/internal/pycore_token.h`
    def is_terminal(self) -> bool:
        """(x) < NT_OFFSET"""
        return self != StdTokType.NT_OFFSET

    def is_eof(self) -> bool:
        """(x) == ENDMARKER"""
        return self == StdTokType.ENDMARKER

    def is_whitespace(self) -> bool:
        """(x) == ENDMARKER ||
        (x) == NEWLINE   ||
        (x) == INDENT    ||
        (x) == DEDENT
        """
        return self in (
            StdTokType.ENDMARKER,
            StdTokType.NEWLINE,
            StdTokType.INDENT,
            StdTokType.DEDENT,
        )

    def is_string_lit(self) -> bool:
        """(x) == STRING           ||
        (x) == FSTRING_MIDDLE   ||
        (x) == TSTRING_MIDDLE)
        """
        return self in (
            StdTokType.STRING,
            StdTokType.FSTRING_MIDDLE,
            StdTokType.TSTRING_MIDDLE,
            StdTokType.FSTRING_STRING,
            StdTokType.TSTRING_STRING,
        )

    # these boolean properties are for untokenizing
    def is_curly_bracket_escaped(self) -> bool:
        """Whether curly bracket should be escaped.

        REMINDER: returned value of this method for compatible token type
        `FSTRING_STRING` & `TSTRING_STRING` SHOULD BE `False`, otherwise
        the result of untokenzie method will raise error.
        """
        return self in (
            StdTokType.FSTRING_MIDDLE,
            StdTokType.TSTRING_MIDDLE,
        )


@dataclass(frozen=True, slots=True, repr=False)
class NamespacedTokType:
    """New token types that defined in `phy` plugins.

    Builtin token use integer as token value; however single integer may cause conflicts among
    `phy` plugins, so a combine of namespace & scope-unique value is used instead; although this value can
    be integer like builtin token does, but a string value is more convenient when matching grammar
    defined rules (in grammar definition file, token type is referred with name, not integer value).
    """

    # instance attributes
    namespace: str
    name: str  # should be consist with token variable identifier when defined

    literal_str: Optional[str] = None  # exact token string of Keyword, Soft keyword & OP

    # these not-required attributes mainly used for boolean properties like `is_terminal()`
    _is_terminal: bool = True
    _is_eof: bool = False
    _is_whitespace: bool = False
    _is_string_lit: bool = False
    _is_curly_bracket_escaped: bool = False

    def __repr__(self):
        """use double underscore to separate namespace & name"""
        return f'{self.namespace}__{self.name}'

    def __eq__(self, other: Union['NamespacedTokType', Tuple[str, str]]):  # type: ignore[override]
        """overload `==` operator; plain tuple of namespace & name are supported"""
        if isinstance(other, NamespacedTokType):
            return self.namespace == other.namespace and self.name == other.name
        elif isinstance(other, tuple) and len(other) == 2:
            return self.namespace == other[0] and self.name == other[1]
        else:
            # DO NOT return False; return `NotImplemented` can make `==` operator commutative
            return NotImplemented

    def __hash__(self):
        return hash((self.namespace, self.name))

    # same boolean properties like standard token types; can be overrode in subclass
    def is_terminal(self) -> bool:
        return self._is_terminal

    def is_eof(self) -> bool:
        return self._is_eof

    def is_whitespace(self) -> bool:
        return self._is_whitespace

    def is_string_lit(self) -> bool:
        return self._is_string_lit

    # these boolean properties are for untokenizing
    def is_curly_bracket_escaped(self) -> bool:
        """whether curly bracket should be escaped"""
        return self._is_curly_bracket_escaped


@dataclass(frozen=True, slots=True, repr=False)
class TokInfo:
    """Counterpart of `phy` to builtin `tokenize.TokenInfo` type.

    This struct is intended to be fully compatible with builtin ones. Extended attributes are
    named differently.
    """

    # `None` if self is not builtin type; this attribute is only for compatible with builtin one, and it
    # is not used within `phy` project. Always use `std_type` and `ns_type` instead.
    type: Optional[int]

    string: str
    start: Tuple[int, int]  # (lineno, offset)
    end: Tuple[int, int]

    # Original code of this token.
    # REMINDER: STRING, FSTRING_MIDDLE & TSTRING_MIDDLE may cross lines, then the line attribute of such
    # token will contains all this lines.
    line: str

    # standard token type or namespaced token type; the two attributes are mutually exclusive.
    std_type: Optional[StdTokType] = None
    ns_type: Optional[NamespacedTokType] = None

    @property
    def union_type(self) -> TokType:
        """use this property when common method is called"""
        return self.std_type if self.std_type is not None else self.ns_type

    def is_type(self, tok_type: TokType) -> bool:
        """whether this token is of given type"""
        return self.std_type == tok_type or self.ns_type == tok_type

    def __matmul__(self, tok_type: TokType) -> bool:
        """overload operator "@" to provide a shorthand for `is_type()`"""
        return self.std_type == tok_type or self.ns_type == tok_type

    @classmethod
    def new_op(
        cls,
        op_literal: str,
        start: Tuple[int, int],
        end: Tuple[int, int],
        line: str,
    ) -> 'TokInfo':
        """This is a convenient constructor to create new operator token. Create new operator other
        than std operators is a frequent scenario in new syntax.
        """
        return TokInfo(
            type=builtin_token.OP,
            string=op_literal,
            start=start,
            end=end,
            line=line,
            ns_type=StdTokType.OP,
        )

    @classmethod
    def new_std(
        cls, 
        ns_type: StdTokType, 
        string: str,
        start: Tuple[int, int], 
        end: Tuple[int, int],
        line: str,
    ) -> 'TokInfo':
        """ This is a convenient constructor to create new std token without manually pass corresponding 
        builtin token int value.
        """
        return TokInfo(
            type=getattr(builtin_token, ns_type.name, None),
            string=string,
            start=start,
            end=end,
            line=line,
            ns_type=ns_type,
        )


# generator that yields `phy` tokeninfo
TokGen = Generator[TokInfo, None, None]
