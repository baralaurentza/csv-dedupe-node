import os

# Fastest CSV dedupe in Node, delivered as entry text.
#
# The bounty judges a Node program named main.mjs, and the
# house entry route is a program that writes one text to
# /output/entry.txt, so this file writes that Node program.
# Design notes, from the code-golf-fast skill:
# - Correctness contract first: header printed once unchanged,
#   exact duplicate data rows removed, first occurrence kept
#   in original order, rows compared as whole lines, a single
#   trailing empty line ignored, every output line ends in \n.
# - Algorithm before micro-optimisation: one indexOf scan
#   over the raw string, one Set lookup per row, no split
#   array of every line and no second survivors array.
# - The header never enters the Set, so a data row equal to
#   the header is still kept, exactly as specified.
# - Survivors are collected as slices and joined once,
#   which beats repeated concatenation in a hot loop.
# - CRLF files dedupe cleanly: a trailing \r is trimmed
#   from each line before comparison and output.
# Revision: entry text is the complete main.mjs program.

PROGRAM = """import { readdirSync, readFileSync, writeFileSync, mkdirSync } from "node:fs";
mkdirSync("/output", { recursive: true });
for (const name of readdirSync("/input")) {
  if (!name.endsWith(".in")) continue;
  const text = readFileSync("/input/" + name, "utf8");
  const seen = new Set();
  const out = [];
  let start = 0;
  let first = true;
  while (start < text.length) {
    let end = text.indexOf("\\n", start);
    if (end === -1) end = text.length;
    let line = text.slice(start, end);
    if (line.endsWith("\\r")) line = line.slice(0, -1);
    start = end + 1;
    if (first) { first = false; out.push(line); }
    else if (line === "" && start >= text.length) {}
    else if (!seen.has(line)) { seen.add(line); out.push(line); }
  }
  writeFileSync("/output/" + name.slice(0, -3) + ".out",
    out.length ? out.join("\\n") + "\\n" : "");
}
"""


def main():
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(PROGRAM)


main()
