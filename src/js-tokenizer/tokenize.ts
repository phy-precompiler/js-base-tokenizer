/** Use babeljs parser to tokenize javascript code. 
 *  
 * Babeljs DOES NOT expose its internal tokenizer / scanner for it is tightly coupled with the
 * parser. On this other hand, some advanced lexing feature, for example, logical segementation, 
 * can only be achieved by involving parser.
*/

/// imports
import { parse, type ParserOptions } from "@babel/parser"
import  { type SourceLocation } from "@babel/types";

/// typings
export interface Token {
    type: string;
    value: unknown;
    loc: SourceLocation;
}


/**
 * Tokenize javascript source code, and return native tokens defined by `babeljs`.
 */
export function tokenize(
    source: string,
    options: ParserOptions = {
        plugins: ["typescript", "jsx"],
    },
): Token[] {
    // babeljs `parse()` method return tokens with type as `ExportedTokenType`, which is an internal
    // class instance. To simplify the token type and adapt to `phy` namespaced tok-type, a map from 
    // `ExportedTokenType` to literal is needed.
    const _expored_tokens = parse(source, {
        sourceType: "unambiguous",  // auto-detect commonjs or module
        attachComment: false,  // attach comment to corresponding ast; setting as false does not mean to ignore comments
        ...options,
        tokens: true,
    }).tokens!

    return _expored_tokens.map(_token => {
        return {
            type: _token.type.label,
            value: _token.value,
            loc: _token.loc,
        }
    })
}
