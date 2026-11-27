import { describe, it, expect } from "vite-plus/test";
import { tokenize } from "../src/js-tokenizer/tokenize.ts";

describe("tokenize", () => {
    it("basic tokens", () => {
        const tokens = [...tokenize("const x = 123;")];

        expect(tokens.map(t => t.type)).toEqual([
            "NAME",
            "NAME",
            "OP",
            "NUMBER",
            "OP",
            "ENDMARKER",
        ]);

        expect(tokens.map(t => t.string)).toEqual([
            "const", "x", "=", "123", ";", "",
        ]);
    });

    it("unicode position", () => {
        const tokens = [...tokenize('"😀"')];

        expect(tokens[0]?.start).toEqual([1, 0]);
        expect(tokens[0]?.end).toEqual([1, 3]);
    });

    it("comment", () => {
        const tokens = [...tokenize("// hello")];

        expect(tokens[0]?.type).toBe("COMMENT");
        expect(tokens[0]?.string).toBe("// hello");
    });
});
