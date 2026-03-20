#!/usr/bin/env -S uv run --script

# /// script
# requires-python = ">=3.14"
# ///

import os, shutil

if os.path.isdir("images"):
    shutil.rmtree("images")

os.mkdir("images")
os.mkdir("images/bmp")
os.mkdir("images/ico")


for b in os.listdir("binaries"):
    subprocess.run(
        ["wrestool", "-t", "2", "-x", "-o", "images/bmp/", f"binaries/{b}"], check=True
    )
    subprocess.run(
        ["wrestool", "-t", "14", "-x", "-o", "images/ico/", f"binaries/{b}"], check=True
    )

subprocess.run(["fdupes", "-I", "images"], check=True)
