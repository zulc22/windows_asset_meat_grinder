#!/usr/bin/env bun

import * as fs from "fs/promises";
import { $ } from "bun";

try {
  await fs.mkdir("images");
} catch (err) {
  if (err.code && err.code === "EEXIST") {
    await fs.rm("images", { recursive: true, force: true });
    await fs.mkdir("images");
  } else {
    throw err;
  }
}
await fs.mkdir("images/bmp");
await fs.mkdir("images/ico");

var binary_list = await fs.readdir("binaries");
for (const b of binary_list) {
  await $`wrestool -t 2 -x -o images/bmp/ binaries/${b}`;
  await $`wrestool -t 14 -x -o images/ico/ binaries/${b}`;
}

await $`fdupes -I images`;
