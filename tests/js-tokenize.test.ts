/**
 * Test cases for `js-tokenize` module.
 */

/// imports
import { describe, test } from "vite-plus/test";
import { tokenize } from "../src/js-tokenizer/tokenize.ts";


/**
 * test tokenizing
 */
test.only("test-tokenize", () => {
    const code_content = "const x = 123;"

    // print all generated tokens
    for (const token of tokenize(code_content)) {
        console.log(token)
    }
})
