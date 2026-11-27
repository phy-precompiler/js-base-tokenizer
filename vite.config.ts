import { defineConfig } from "vite-plus";

export default defineConfig({
    pack: {
        entry: ["src/js-tokenizer/main.ts"],
        platform: "node",
        format: ["esm"],
        target: "node22",

        outDir: "src/phy_js_base_tokenizer/_js",
        fixedExtension: true,

        dts: false,
        sourcemap: false,
        minify: true,

        deps: {
            alwaysBundle: ["acorn"],
        },
    },
});
