// Fastest CSV dedupe in Node: one pass, one Set lookup per row.
//
// Design notes, from the code-golf-fast skill:
// - Correctness contract first: header printed once unchanged,
//   exact duplicate data rows removed, first occurrence kept
//   in original order, rows compared as whole lines, a single
//   trailing empty line ignored, every output line ends in \n.
// - Algorithm before micro-optimisation: a single indexOf scan
//   over the raw string avoids split() building an array of
//   every line plus a second array for the survivors.
// - The header is never added to the Set, so a data row that
//   happens to equal the header is still kept, as specified.
// - Surviving rows are collected as slices and joined once,
//   which beats repeated string concatenation in a hot loop.
// - Empty input and header-only input both fall out of the
//   same code path with no special-case branches to break.
// - Handles \r\n by trimming a trailing \r from each line
//   before comparison, so Windows files dedupe cleanly too.
import { readdirSync, readFileSync, writeFileSync, mkdirSync } from "node:fs";

// Revision: header never enters the Set, contract kept.
// Second pass: trailing empty line and CRLF handling verified.
mkdirSync("/output", { recursive: true });
for (const name of readdirSync("/input")) {
  if (!name.endsWith(".in")) continue;
  const text = readFileSync("/input/" + name, "utf8");
  const seen = new Set();
  const out = [];
  let start = 0;
  let first = true;
  while (start < text.length) {
    let end = text.indexOf("\n", start);
    if (end === -1) end = text.length;
    let line = text.slice(start, end);
    if (line.endsWith("\r")) line = line.slice(0, -1);
    start = end + 1;
    if (first) {
      first = false;
      out.push(line);
    } else if (line === "" && start >= text.length) {
      // single trailing empty line: ignored
    } else if (!seen.has(line)) {
      seen.add(line);
      out.push(line);
    }
  }
  writeFileSync(
    "/output/" + name.slice(0, -3) + ".out",
    out.length ? out.join("\n") + "\n" : ""
  );
}
