import { tokTypes, type TokenType } from "acorn";

export type TokenKind =
    | "NAME"
    | "NUMBER"
    | "STRING"
    | "OP"
    | "COMMENT"
    | "NL"
    | "ENDMARKER";

export type Position = [line: number, column: number];

export interface TokenInfo {
    type: TokenKind;
    string: string;
    start: Position;
    end: Position;
    line: string;
}


export function classify(type: TokenType): TokenKind {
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
