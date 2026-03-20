#!/usr/bin/env bun

import Seven from "node-7z";
import { once } from "node:events";
import * as path from "node:path";
import * as fs from "fs/promises";

var SOURCE = process.argv[2];
const PE_EXTENSIONS = [
  "exe",
  "com",
  "dll",
  "sys",
  "acm",
  "ax",
  "cpl",
  "drv",
  "efi",
  "mui",
  "ocx",
  "scr",
  "tsp",
  "msstyles",
];

console.log("Listing...");
var list_op = Seven.list(SOURCE, {
  $recursive: true,
});

var files_to_extract_flat = [];
var already_used_filenames = [];
var renamed_files_to_extract = {};

list_op.on("data", (d) => {
  var p = path.parse(d.file);
  if (PE_EXTENSIONS.indexOf(p.ext.substring(1).toLowerCase()) === -1) return;
  if (already_used_filenames.indexOf(p.base.toLowerCase()) === -1) {
    files_to_extract_flat.push(d.file);
    // console.log(p.base);
    already_used_filenames.push(p.base.toLowerCase());
  } else {
    var number = 0;
    var newname = p.base.toLowerCase();
    while (already_used_filenames.indexOf(newname) !== -1) {
      number++;
      newname = `${p.name}-${number}${p.ext}`;
    }
    already_used_filenames.push(newname);
    renamed_files_to_extract[newname] = d.file;
  }
});

await once(list_op, "end");
list_op.removeAllListeners("data");

console.log("Extracting files...");
try {
  await fs.mkdir("binaries");
} catch (err) {
  if (err.code && err.code === "EEXIST") {
    await fs.rm("binaries", { recursive: true, force: true });
    await fs.mkdir("binaries");
  } else {
    throw err;
  }
}

console.log("1/2: Extract files un-renamed");

var ext_op = Seven.extract(SOURCE, "binaries/", {
  $cherryPick: files_to_extract_flat,
  $progress: true,
});

ext_op.on("progress", (p) => {
  process.stdout.write(
    `\r${p.percent}% (${p.fileCount + 1}/${files_to_extract_flat.length})`,
  );
});

await once(ext_op, "end");
process.stdout.write("\n");

console.log("2/2: Extract named files...");

var progress_done = 1;
const renamed_length = Object.keys(renamed_files_to_extract).length;
for (const name of Object.keys(renamed_files_to_extract)) {
  var path_in_source = renamed_files_to_extract[name];
  console.log(
    `[${progress_done}/${renamed_length}]`,
    path_in_source,
    "=>",
    name,
    "...",
  );
  var ext_op = Seven.extract(SOURCE, null, {
    toStdout: true,
    $cherryPick: [path_in_source],
    $progress: false,
  });
  var data = "";
  ext_op._childProcess.stdout.setEncoding("utf8");
  ext_op._childProcess.stdout.removeAllListeners("data");
  ext_op._childProcess.stdout.on("data", (chunk) => {
    data += chunk;
  });
  await once(ext_op._childProcess, "close");
  await Bun.write("binaries/" + name, data);
  progress_done++;
}
