/**
 * Test cases for `js-tokenize` module.
 */

/// imports
import { test } from "vite-plus/test";
import { tokenize } from "../src/js-tokenizer/tokenize.ts";

/**
 * test tokenizing
 */
test.only("test-tokenize", () => {
  // const code_content = "const x = 123;";
  // const code_content = "";
  // const code_content = "const x = 123n;";  // bigint
  // const code_content = "const x = /abc/g;";  // regexp
  // const code_content = "const x = 1; // hello";  // comment line
  // const code_content = "/* hello\nworld */"; // comment block
  // const code_content = "#!/usr/bin/env node\nfoo();"; // shebang
  // const code_content = '"😀";'; // unicode
  // const code_content = "const 变量 = 123;"; // unicode
  // const code_content = '"😀😀😀";'; // unicode

  // const code_content = "x;\ny;"; // multiple lines
  // const code_content = "x;\r\ny;"; // multiple lines
  // const code_content = "x = y\nz = w;"; // implicit new line
  // const code_content = "class SomeCls { #privateMember; }"; // private id
  // const code_content = "const str = `hello ${someone}`"; // template

  const code_content = "const str = @;`"; // invalid

  // print all generated tokens
  for (const token of tokenize(code_content)) {
    console.log(token);
  }
});
