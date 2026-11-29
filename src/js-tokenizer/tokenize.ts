/** Use babeljs parser to tokenize javascript code.
 *
 * Babeljs DOES NOT expose its internal tokenizer / scanner for it is tightly coupled with the
 * parser. On this other hand, some advanced lexing feature, for example, logical segementation,
 * can only be achieved by involving parser.
 */

/// imports
import { parse, type ParserOptions } from "@babel/parser";
import { type SourceLocation } from "@babel/types";

/// typings
export interface Token {
  type: string;
  value: unknown;
  start: { lineno: number; col_offset: number };
  end: { lineno: number; col_offset: number };
  src_lines: string[];
}

/**
 * Split source lines, keep end marks.
 */
export function split_lines(source: string, keepends: boolean = false): string[] {
  // special case for empty string
  if (source === "") {
    return [""];
  }

  // ECMAScript standard supports 4 line terminals: <LF>, <CR>, <LS>, <PS>
  const lines = keepends
    ? source.split(/(?<=\n)|(?<=\r)(?!\n)|(?<=[\u2028\u2029])/)
    : source.split(/\r\n|[\r\n\u2028\u2029]/);

  // split_lines("a\n") = ["a\n"], not ["a\n", ""]
  if (lines.at(-1) === "") {
    lines.pop();
  }

  return lines;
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
  // to keep source lines within token, split source by end marks
  const source_lines = split_lines(source);

  // babeljs `parse()` method return tokens with type as `ExportedTokenType`, which is an internal
  // class instance. To simplify the token type and adapt to `phy` namespaced tok-type, a map from
  // `ExportedTokenType` to literal is needed.
  const _expored_tokens = parse(source, {
    sourceType: "unambiguous", // auto-detect commonjs or module
    attachComment: false, // attach comment to corresponding ast; setting as false does not mean to ignore comments
    ...options,
    tokens: true,
  }).tokens!;

  return _expored_tokens.map((_token) => {
    const start_loc = _token.loc.start;
    const end_loc = _token.loc.end;

    // Javascript calculates column by code unit, not code point as python, so column offset
    // should be re-calcuated. The `Array.from()` and `...` operator use code point for
    // locating, which is hence used for such column re-calculation.
    const col_offset = Array.from(
      source_lines[start_loc.line - 1].slice(0, start_loc.column),
    ).length;
    const end_col_offset = Array.from(
      source_lines[end_loc.line - 1].slice(0, end_loc.column),
    ).length;

    // Type value of `ExportedTokenType` differs: comment tokens (`CommentLine` & `CommentBlock`)
    // use string literal instead of an object with `label` field as type.
    const token_type = _token.type.label ?? _token.type;

    return {
      type: token_type,
      value: _token.value,
      start: {
        lineno: start_loc.line,
        col_offset: col_offset,
      },
      end: {
        lineno: end_loc.line,
        col_offset: end_col_offset,
      },
      src_lines: source_lines.slice(start_loc.line - 1, end_loc.line),
    };
  });
}
