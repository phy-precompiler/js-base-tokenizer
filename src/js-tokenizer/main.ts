/**
 * Output tokens as json lines to stdout.
 */

/// imports
import { readFileSync } from "node:fs";
import { tokenize } from "./tokenize.js";

// read source input
const source = readFileSync(0, "utf8");

// output token as json line
for (const _token of tokenize(source)) {
  process.stdout.write(JSON.stringify(_token) + "\n");
}
