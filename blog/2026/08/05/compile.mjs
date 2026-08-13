import { readFile } from "node:fs/promises";
import { createCompiler } from "@ilic/compiler-wasm";

const filename = process.argv[2];

if (!filename) {
  console.error("Usage: node compile.mjs <model.ili>");
  process.exit(2);
}

const source = await readFile(filename, "utf8");

const compiler = await createCompiler();
const session = compiler.createSession();

try {
  session.putSource(filename, source);

  const result = session.compile({
    roots: [filename]
  });

  for (const line of result.transcript ?? []) {
    console.log(line);
  }

  process.exitCode = result.success ? 0 : 1;
} finally {
  session.dispose();
}
