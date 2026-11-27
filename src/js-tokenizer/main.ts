import { readFileSync } from "node:fs";
import { tokenize } from "./tokenize.js";

const source = readFileSync(0, "utf8");

for (const token of tokenize(source)) {
    process.stdout.write(JSON.stringify(token) + "\n");
}
