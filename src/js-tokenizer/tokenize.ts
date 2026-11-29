/** Use acronjs parser to tokenize javascript code.
 *
 * `acronjs` exposes its internal tokenizer / scanner, however, some advanced lexing feature,
 * for example, logical segementation, can only be achieved by involving parser.
 */

/// imports
import { parse, type Options } from "acorn";

/// typings
export interface Token {
  type: string;
  string: unknown;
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
 * Tokenize javascript source code, and return tokens defined by `acronjs`.
 */
export function tokenize(source: string, options: Partial<Options> = {}): Token[] {
  // to keep source lines within token, split source by end marks
  const source_lines = split_lines(source);

  // Parse js source. `acronjs` use an event driven tokenizing method to extract comment token &
  // ASI (Automatic Semicolon Insertion).
  const tokens: Token[] = [];

  parse(source, {
    ecmaVersion: "latest",
    sourceType: "module",
    allowHashBang: true,
    ...options,
    locations: true, // set as true, or only global offset is given

    // ordinary tokens
    onToken(_token) {
      const start_loc = _token.loc!.start;
      const end_loc = _token.loc!.end;

      // Javascript calculates column by code unit, not code point as python, so column offset
      // should be re-calcuated. The `Array.from()` and `...` operator use code point for
      // locating, which is hence used for such column re-calculation.
      const col_offset = Array.from(
        source_lines[start_loc.line - 1].slice(0, start_loc.column),
      ).length;
      const end_col_offset = Array.from(
        source_lines[end_loc.line - 1].slice(0, end_loc.column),
      ).length;

      // append token
      tokens.push({
        type: _token.type.label,
        string: source.slice(_token.start, _token.end),
        start: {
          lineno: start_loc.line,
          col_offset: col_offset,
        },
        end: {
          lineno: end_loc.line,
          col_offset: end_col_offset,
        },
        src_lines: source_lines.slice(start_loc.line - 1, end_loc.line),
      });
    },

    // comments
    onComment(is_block, _text, start, end, start_loc, end_loc) {
      // adapt column offset for unicode length
      const col_offset = Array.from(
        source_lines[start_loc!.line - 1].slice(0, start_loc!.column),
      ).length;
      const end_col_offset = Array.from(
        source_lines[end_loc!.line - 1].slice(0, end_loc!.column),
      ).length;

      tokens.push({
        type: is_block ? "CommentBlock" : "CommentLine",
        // REMINDER: callback argument `_text` excludes comment marks (//, /*, */),
        // hence it is not suitable for being directly used as token string.
        string: source.slice(start, end),
        start: {
          lineno: start_loc!.line,
          col_offset: col_offset,
        },
        end: {
          lineno: end_loc!.line,
          col_offset: end_col_offset,
        },
        src_lines: source_lines.slice(start_loc!.line - 1, end_loc!.line),
      });
    },

    // automatic semicolon insertion (ASI), which is essential to build non-contexual token
    // types like python's `NL` & `NEWLINE`
    onInsertedSemicolon(_pos, loc) {
      // adapt column offset  for unicode length
      const col_offset = Array.from(source_lines[loc!.line - 1].slice(0, loc!.column)).length;

      tokens.push({
        type: "newline", // new token type
        string: "",
        start: {
          lineno: loc!.line,
          col_offset: col_offset,
        },
        end: {
          lineno: loc!.line,
          col_offset: col_offset,
        },
        src_lines: source_lines.slice(loc!.line - 1, loc!.line),
      });
    },
  });

  return tokens;
}
