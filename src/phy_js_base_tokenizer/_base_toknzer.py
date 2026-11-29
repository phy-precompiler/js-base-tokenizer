""" Javascript code tokenizer that comform base tokenizer protocol of project `phy`. """

# imports
from typing import Callable

# local imports
from phy_js_base_tokenizer._meta import FOREIGN_JS_NAMESPACE
from phy_js_base_tokenizer._compat import TokGen


class JsBaseToknzer:
    """ This base tokenizer delegates lexing work to `acronjs`. Since acronjs is a nodejs 
    library, a bridge based on subprocess is used to share data.

    Performance is not the primary consideration for this plugin yet: 
     + Lazy source inputs (which `readline` gives) will be concatencated until EOF for an
       entire source. This is essential for recognize real line segmentations.
     + It actually involves AST parser to recongnize certain tokens, not only lexer. 
    
    Since acronjs supports typescript & jsx as well, this plugin may also work for them. However, 
    this function is not tested yet.
    """

    def generate_toks(self, str_readline: Callable[[], str]) -> TokGen:
        """ tokenize readline callable that return str """
        # read all lines; some complex lexing work involves parser that relies on full code
        entire_content = ''.join(iter(str_readline, ''))

        raise NotImplementedError

    class Meta:
        """ meta internal class """
        namespace = FOREIGN_JS_NAMESPACE
