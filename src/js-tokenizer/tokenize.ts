import  { classify, type Position, type TokenInfo, type TokenKind } from "./tokinfo.js";
import { tokenizer, tokTypes, type TokenType } from "acorn"

export function* tokenize(
    source: string,
): Generator<TokenInfo> {
    // 计算每一行的起始 offset
    const lineStarts = [0];

    for (const m of source.matchAll(
        /\r\n|[\r\n\u2028\u2029]/g,
    )) {
        lineStarts.push(m.index + m[0].length);
    }

    // UTF-16 offset -> Unicode code point offset
    const offsets = new Map<number, number>([[0, 0]]);

    let utf16 = 0;
    let codePoint = 0;

    for (const ch of source) {
        utf16 += ch.length;
        offsets.set(utf16, ++codePoint);
    }

    // 将 offset 转换成 Python 风格的行列坐标
    function position(offset: number): Position {
        let lo = 0;
        let hi = lineStarts.length;

        while (lo + 1 < hi) {
            const mid = Math.floor((lo + hi) / 2);

            if (lineStarts[mid]! <= offset) {
                lo = mid;
            } else {
                hi = mid;
            }
        }

        return [
            lo + 1,
            offsets.get(offset)! -
                offsets.get(lineStarts[lo]!)!,
        ];
    }

    // 构造 TokenInfo
    function makeToken(
        type: TokenKind,
        from: number,
        to: number,
    ): TokenInfo {
        const start = position(from);
        const end = position(to);

        const lastRow =
            end[1] === 0 && end[0] > start[0]
                ? end[0] - 1
                : end[0];

        return {
            type,
            string: source.slice(from, to),
            start,
            end,
            line:
                type === "ENDMARKER"
                    ? ""
                    : source.slice(
                          lineStarts[start[0] - 1]!,
                          lineStarts[lastRow] ?? source.length,
                      ),
        };
    }

    let cursor = 0;

    // 输出 token，并补齐前面被 Acorn 跳过的换行符
    function* emit(
        type: TokenKind,
        from: number,
        to: number,
    ): Generator<TokenInfo> {
        const gap = source.slice(cursor, from);

        for (const m of gap.matchAll(
            /\r\n|[\r\n\u2028\u2029]/g,
        )) {
            const begin = cursor + m.index;
            const [row, col] = position(begin);

            yield {
                type: "NL",
                string: m[0],
                start: [row, col],
                end: [row, col + m[0].length],
                line: source.slice(
                    lineStarts[row - 1]!,
                    begin + m[0].length,
                ),
            };
        }

        yield makeToken(type, from, to);

        cursor = to;
    }

    // 暂存 Acorn 扫描过程中遇到的注释
    const comments: {
        start: number;
        end: number;
    }[] = [];

    const scanner = tokenizer(source, {
        ecmaVersion: "latest",
        sourceType: "module",
        allowHashBang: true,

        onComment(_block, _text, start, end) {
            comments.push({ start, end });
        },
    });

    // 主分词循环
    while (true) {
        const tok = scanner.getToken();

        for (const comment of comments) {
            yield* emit(
                "COMMENT",
                comment.start,
                comment.end,
            );
        }

        comments.length = 0;

        yield* emit(
            classify(tok.type),
            tok.start,
            tok.end,
        );

        if (tok.type === tokTypes.eof) {
            return;
        }
    }
}
