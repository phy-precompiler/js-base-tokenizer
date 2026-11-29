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
    type: number;
    value: unknown;
    start: number;
    end: number;
    loc: SourceLocation;
}


/**
 * Tokenize javascript source code, and return native tokens defined by `babeljs`.
 */
export function tokenize(
    source: string,
    options: ParserOptions = {},
) {
    return parse(source, {
        sourceType: "unambiguous",  // auto-detect commonjs or module
        attachComment: false,  // attach comment to corresponding ast; setting as false does not mean to ignore comments
        ...options,
        tokens: true,
    }).tokens!
}
