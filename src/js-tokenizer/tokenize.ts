import { parse, tokTypes, type TokenType } from "acorn";

export type TokenKind =
    | "NAME"
    | "NUMBER"
    | "STRING"
    | "OP"
    | "COMMENT"
    | "NL"
    | "NEWLINE"
    | "ENDMARKER";

export type Position = [line: number, column: number];

export interface TokenInfo {
    type: TokenKind;
    string: string;
    start: Position;
    end: Position;
    line: string;
}

interface RawToken {
    type: TokenKind;
    start: number;
    end: number;
}


/**
 * 将 Acorn TokenType 归并为通用 TokenKind。
 */
function classify(type: TokenType): TokenKind {
    if (type === tokTypes.eof) {
        return "ENDMARKER";
    }

    if (
        type.keyword ||
        type === tokTypes.name ||
        type === tokTypes.privateId
    ) {
        return "NAME";
    }

    if (type === tokTypes.num) {
        return "NUMBER";
    }

    if (
        [
            tokTypes.string,
            tokTypes.regexp,
            tokTypes.template,
            tokTypes.invalidTemplate,
        ].includes(type)
    ) {
        return "STRING";
    }

    return "OP";
}


/**
 * 将 JavaScript 源码转换为兼容 Python TokenInfo 的 token 流。
 *
 * - 行号从 1 开始
 * - 列号从 0 开始
 * - 列号采用 Unicode code point
 * - 保留注释及物理换行
 * - 根据 Acorn ASI 回调生成 NEWLINE
 */
export function* tokenize(
    source: string,
): Generator<TokenInfo, void, undefined> {
    const rawTokens: RawToken[] = [];
    const asiPositions = new Set<number>();

    // 1. 解析源码，收集 token、注释和 ASI 位置

    parse(source, {
        ecmaVersion: "latest",
        sourceType: "module",
        allowHashBang: true,

        onToken(tok) {
            rawTokens.push({
                type: classify(tok.type),
                start: tok.start,
                end: tok.end,
            });
        },

        onComment(_block, _text, start, end) {
            rawTokens.push({
                type: "COMMENT",
                start,
                end,
            });
        },

        onInsertedSemicolon(pos) {
            asiPositions.add(pos);
        },
    });

    // 注释和普通 token 按照源码位置重新排序

    rawTokens.sort(
        (a, b) => a.start - b.start || a.end - b.end,
    );

    // 2. 计算每个物理行的起始 offset

    const lineStarts: number[] = [0];

    for (const m of source.matchAll(
        /\r\n|[\r\n\u2028\u2029]/g,
    )) {
        lineStarts.push(m.index + m[0].length);
    }

    // 3. 建立 UTF-16 offset 到 Unicode code point
    //    offset 的映射

    const offsets = new Map<number, number>([[0, 0]]);

    let utf16 = 0;
    let codePoint = 0;

    for (const ch of source) {
        utf16 += ch.length;
        offsets.set(utf16, ++codePoint);
    }

    /**
     * 将 UTF-16 offset 转换为 Python 风格的行列坐标。
     */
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

    /**
     * 根据原始 offset 构造 TokenInfo。
     */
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

    /**
     * 查找 ASI 位置对应的物理换行符。
     *
     * 如果不存在物理换行，或者第一个换行符位于
     * 多行注释内部，则返回 undefined。
     */
    function findPhysicalNewline(
        index: number,
    ): number | undefined {
        const current = rawTokens[index]!;

        let next = index + 1;

        // 跳过注释，找到下一个语法 token

        while (rawTokens[next]?.type === "COMMENT") {
            next++;
        }

        const limit =
            rawTokens[next]?.start ?? source.length;

        const gap = source.slice(current.end, limit);

        const match = /\r\n|[\r\n\u2028\u2029]/.exec(gap);

        if (!match) {
            return undefined;
        }

        const offset = current.end + match.index;

        // 检查换行符是否位于 COMMENT 内部

        for (let i = index + 1; i < next; i++) {
            const comment = rawTokens[i]!;

            if (
                comment.start <= offset &&
                offset < comment.end
            ) {
                return undefined;
            }
        }

        return offset;
    }

    // 4. 记录具有 ASI 语义的物理换行符

    const newlines = new Set<number>();

    let cursor = 0;

    /**
     * 输出一个 token，并补充它前面被 Acorn 跳过的换行符。
     */
    function* emit(
        tok: RawToken,
    ): Generator<TokenInfo, void, undefined> {
        const gap = source.slice(cursor, tok.start);

        for (const m of gap.matchAll(
            /\r\n|[\r\n\u2028\u2029]/g,
        )) {
            const begin = cursor + m.index;
            const [row, col] = position(begin);

            yield {
                type: newlines.has(begin)
                    ? "NEWLINE"
                    : "NL",

                string: m[0],

                start: [row, col],

                end: [row, col + m[0].length],

                line: source.slice(
                    lineStarts[row - 1]!,
                    begin + m[0].length,
                ),
            };
        }

        yield makeToken(
            tok.type,
            tok.start,
            tok.end,
        );

        cursor = tok.end;
    }

    // 5. 生成最终 TokenInfo 流

    for (let i = 0; i < rawTokens.length; i++) {
        const tok = rawTokens[i]!;

        yield* emit(tok);

        // COMMENT 和 ENDMARKER 不是 ASI 的目标 token

        if (
            tok.type === "COMMENT" ||
            tok.type === "ENDMARKER"
        ) {
            continue;
        }

        // 检查当前 token 结束位置是否发生 ASI

        if (!asiPositions.delete(tok.end)) {
            continue;
        }

        const offset = findPhysicalNewline(i);

        if (offset !== undefined) {
            // 后续 emit 时，将对应 NL 转换为 NEWLINE

            newlines.add(offset);
        } else {
            // 不存在独立物理换行，生成虚拟 NEWLINE

            yield makeToken(
                "NEWLINE",
                tok.end,
                tok.end,
            );
        }
    }
}