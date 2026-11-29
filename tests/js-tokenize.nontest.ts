import { describe, it, expect } from "vite-plus/test";
import { tokenize, type TokenInfo, type TokenKind } from "../src/js-tokenizer/tokenize.ts";

/**
 * 提取指定类型的 token。
 */
function filterTokens(
    source: string,
    ...kinds: TokenKind[]
): TokenInfo[] {
    return [...tokenize(source)].filter(
        tok => kinds.includes(tok.type),
    );
}


/**
 * 提取所有换行类 token。
 */
function getNewlines(source: string): TokenInfo[] {
    return filterTokens(source, "NL", "NEWLINE");
}


describe("tokenize", () => {
    describe("basic tokens", () => {
        it("token types", () => {
            const tokens = [...tokenize("const x = 123;")];

            expect(tokens.map(t => t.type)).toEqual([
                "NAME",
                "NAME",
                "OP",
                "NUMBER",
                "OP",
                "ENDMARKER",
            ]);
        });

        it("token strings", () => {
            const tokens = [...tokenize("const x = 123;")];

            expect(tokens.map(t => t.string)).toEqual([
                "const",
                "x",
                "=",
                "123",
                ";",
                "",
            ]);
        });

        it("complete TokenInfo", () => {
            const tokens = [...tokenize("const x = 123;")];

            expect(tokens[0]).toEqual({
                type: "NAME",
                string: "const",
                start: [1, 0],
                end: [1, 5],
                line: "const x = 123;",
            });
        });

        it("empty source", () => {
            expect([...tokenize("")]).toEqual([
                {
                    type: "ENDMARKER",
                    string: "",
                    start: [1, 0],
                    end: [1, 0],
                    line: "",
                },
            ]);
        });

        it("bigint", () => {
            const tokens = filterTokens(
                "const x = 123n;",
                "NUMBER",
            );

            expect(tokens[0]?.string).toBe("123n");
        });

        it("regular expression", () => {
            const tokens = filterTokens(
                "const x = /abc/g;",
                "STRING",
            );

            expect(tokens[0]?.string).toBe("/abc/g");
        });
    });

    describe("comments", () => {
        it("single-line comment", () => {
            const tokens = filterTokens(
                "const x = 1; // hello",
                "COMMENT",
            );

            expect(tokens[0]?.string).toBe("// hello");
        });

        it("multi-line comment", () => {
            const tokens = filterTokens(
                "/* hello\nworld */",
                "COMMENT",
            );

            expect(tokens[0]).toEqual({
                type: "COMMENT",
                string: "/* hello\nworld */",
                start: [1, 0],
                end: [2, 8],
                line: "/* hello\nworld */",
            });
        });

        it("hashbang", () => {
            const tokens = filterTokens(
                "#!/usr/bin/env node\nfoo();",
                "COMMENT",
            );

            expect(tokens[0]?.string).toBe(
                "#!/usr/bin/env node",
            );
        });
    });

    describe("unicode", () => {
        it("emoji position", () => {
            const tokens = [...tokenize('"😀";')];

            expect(tokens[0]).toEqual({
                type: "STRING",
                string: '"😀"',
                start: [1, 0],
                end: [1, 3],
                line: '"😀";',
            });
        });

        it("offset after emoji", () => {
            const tokens = [...tokenize('"😀";')];

            expect(tokens[1]).toEqual({
                type: "OP",
                string: ";",
                start: [1, 3],
                end: [1, 4],
                line: '"😀";',
            });
        });

        it("Chinese identifier", () => {
            const tokens = [
                ...tokenize("const 变量 = 123;"),
            ];

            expect(tokens[1]).toEqual({
                type: "NAME",
                string: "变量",
                start: [1, 6],
                end: [1, 8],
                line: "const 变量 = 123;",
            });
        });

        it("multiple emoji", () => {
            const tokens = [...tokenize('"😀😀😀";')];

            expect(tokens[0]?.end).toEqual([1, 5]);
            expect(tokens[1]?.start).toEqual([1, 5]);
        });
    });

    describe("physical line breaks", () => {
        it("LF", () => {
            const tokens = getNewlines("x;\ny;");

            expect(tokens[0]).toEqual({
                type: "NL",
                string: "\n",
                start: [1, 2],
                end: [1, 3],
                line: "x;\n",
            });
        });

        it("CRLF", () => {
            const tokens = getNewlines("x;\r\ny;");

            expect(tokens[0]).toEqual({
                type: "NL",
                string: "\r\n",
                start: [1, 2],
                end: [1, 4],
                line: "x;\r\n",
            });
        });

        it.each([
            "\n",
            "\r\n",
            "\r",
            "\u2028",
            "\u2029",
        ])("line separator %j", separator => {
            const tokens = getNewlines(
                `x;${separator}y;`,
            );

            expect(tokens[0]?.type).toBe("NL");
            expect(tokens[0]?.string).toBe(separator);
        });

        it("blank lines", () => {
            const tokens = getNewlines("x;\n\n");

            expect(tokens.map(t => t.type)).toEqual([
                "NL",
                "NL",
            ]);
        });

        it("comment-only line", () => {
            const tokens = getNewlines("// hello\n");

            expect(tokens.map(t => t.type)).toEqual([
                "NL",
            ]);
        });
    });

    describe("NEWLINE and ASI", () => {
        const cases: [string, TokenKind[]][] = [
            [
                "let x = 1\nlet y = 2;",
                ["NEWLINE"],
            ],
            [
                "let x = 1\n+ 2;",
                ["NL"],
            ],
            [
                "let x = 1;\n",
                ["NL"],
            ],
            [
                "let x = 1",
                ["NEWLINE"],
            ],
            [
                "foo()\n(bar());",
                ["NL"],
            ],
            [
                "foo()\nbar();",
                ["NEWLINE"],
            ],
            [
                "let x = 1 // hello\n",
                ["NEWLINE"],
            ],
            [
                "let x = 1\n\n",
                ["NEWLINE", "NL"],
            ],
            [
                "function f(){return 1}",
                ["NEWLINE"],
            ],
            [
                "function f(){return\n1;}",
                ["NEWLINE"],
            ],
            [
                "for(let i=0;\ni<2; i++) {}",
                ["NL"],
            ],
            [
                "const x = (\n1 + 2\n);",
                ["NL", "NL"],
            ],
        ];

        it.each(cases)(
            "ASI classification: %j",
            (source, expected) => {
                const tokens = getNewlines(source);

                expect(tokens.map(t => t.type)).toEqual(
                    expected,
                );
            },
        );

        it("physical NEWLINE", () => {
            const tokens = getNewlines(
                "let x = 1\nlet y = 2;",
            );

            expect(tokens[0]).toEqual({
                type: "NEWLINE",
                string: "\n",
                start: [1, 9],
                end: [1, 10],
                line: "let x = 1\n",
            });
        });

        it("virtual NEWLINE at EOF", () => {
            const tokens = [...tokenize("let x = 1")];

            expect(tokens.at(-2)).toEqual({
                type: "NEWLINE",
                string: "",
                start: [1, 9],
                end: [1, 9],
                line: "let x = 1",
            });

            expect(tokens.at(-1)?.type).toBe(
                "ENDMARKER",
            );
        });

        it("virtual NEWLINE before closing brace", () => {
            const tokens = [
                ...tokenize("function f(){return 1}"),
            ];

            const index = tokens.findIndex(
                t => t.type === "NEWLINE",
            );

            expect(tokens[index]?.string).toBe("");
            expect(tokens[index + 1]?.string).toBe("}");
        });

        it("NEWLINE after inline comment", () => {
            const tokens = [
                ...tokenize("let x = 1 // hello\n"),
            ];

            expect(tokens.slice(-3).map(t => t.type))
                .toEqual([
                    "COMMENT",
                    "NEWLINE",
                    "ENDMARKER",
                ]);
        });

        it("ASI caused by newline inside block comment", () => {
            const tokens = [
                ...tokenize("function f(){return /*\n*/ 1}"),
            ];

            const index = tokens.findIndex(
                t => t.string === "return",
            );

            expect(tokens[index + 1]?.type).toBe(
                "NEWLINE",
            );

            expect(tokens[index + 1]?.string).toBe("");

            expect(tokens[index + 2]?.type).toBe(
                "COMMENT",
            );

            expect(tokens[index + 2]?.string).toBe(
                "/*\n*/",
            );
        });

        it("CRLF with ASI", () => {
            const tokens = getNewlines("x\r\ny;");

            expect(tokens[0]).toEqual({
                type: "NEWLINE",
                string: "\r\n",
                start: [1, 1],
                end: [1, 3],
                line: "x\r\n",
            });
        });

        it("Unicode line separator with ASI", () => {
            const tokens = getNewlines("x\u2028y;");

            expect(tokens[0]?.type).toBe("NEWLINE");
            expect(tokens[0]?.string).toBe("\u2028");
        });
    });

    describe("template literals", () => {
        it("template delimiters", () => {
            const tokens = [
                ...tokenize("const x = `hello`;"),
            ];

            expect(tokens.map(t => t.string)).toEqual([
                "const",
                "x",
                "=",
                "`",
                "hello",
                "`",
                ";",
                "",
            ]);
        });

        it("empty template literal", () => {
            const tokens = [
                ...tokenize("const x = ``"),
            ];

            expect(tokens.at(-2)?.type).toBe("NEWLINE");
            expect(tokens.at(-2)?.string).toBe("");
        });

        it("multi-line template", () => {
            const tokens = getNewlines(
                "const x = `hello\nworld`;",
            );

            // 字符串内部的换行不单独生成 token

            expect(tokens).toEqual([]);
        });
    });

    describe("syntax errors", () => {
        it("unterminated string", () => {
            expect(() => {
                [...tokenize('"unterminated')];
            }).toThrow(SyntaxError);
        });

        it("incomplete declaration", () => {
            expect(() => {
                [...tokenize("const")];
            }).toThrow(SyntaxError);
        });

        it("newline after throw", () => {
            expect(() => {
                [...tokenize("throw\n123;")];
            }).toThrow(SyntaxError);
        });
    });
});
