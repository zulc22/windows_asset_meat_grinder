#!/usr/bin/env -S uv run --script

# /// script
# requires-python = ">=3.14"
# ///

import custom_7z, os, shutil, sys
from dataclasses import dataclass

SOURCE = sys.argv[1]

PE_EXTENSIONS = [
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
]


@dataclass
class ParsedPath:
    """
    Simulates node:path.ParsedPath
    """

    root: str
    directory: str
    basename: str
    extension: str
    name: str


def path_parse(path):
    """
    Simulates node:path.parse()
    """
    drive, root, _ = os.path.splitroot(path)
    directory, basename = os.path.split(path)
    name, extension = os.path.splitext(basename)
    return ParsedPath(
        root=drive + root,
        directory=directory,
        basename=basename,
        extension=extension[1:],
        name=name,
    )


@dataclass
class Operation_ExtractFileFlat:
    archived_file_path: str


@dataclass
class Operation_ExtractRenamedFile:
    archived_file_path: str
    new_name: str


class IterPossiblePEFilesFromSource:

    def __init__(self, log=lambda *args: print("[FindPEFiles]", *args)):
        self.log = log
        self.log("Init")
        self.log("Listing files...")
        self.file_list = custom_7z.sevenzip_list(SOURCE)
        self.file_list_e = iter(self.file_list)
        self.already_used_filenames = set()

    def __iter__(self):
        return self

    def __next__(self):
        while True:
            file_list_data = next(self.file_list_e)
            if "Attr" in file_list_data:
                if "D" in file_list_data["Attr"]:
                    continue
            af_path = file_list_data["Name"]
            p = path_parse(af_path)
            af_basename = p.basename.lower()
            af_name = p.name.lower()
            af_ext = p.extension.lower()
            if af_ext not in PE_EXTENSIONS:
                continue
            if af_basename in self.already_used_filenames:
                # Needs to be renamed to be extracted.
                number = 0
                new_name = af_basename
                while new_name in self.already_used_filenames:
                    number += 1
                    new_name = f"{af_name}-{number}.{af_ext}"
                self.log(af_path, "will be extracted as", new_name)
                return Operation_ExtractRenamedFile(af_path, new_name)
            self.already_used_filenames.add(af_basename)
            return Operation_ExtractFileFlat(af_path)


def main() -> None:

    if os.path.isdir("binaries"):
        shutil.rmtree("binaries")
    os.mkdir("binaries")

    flatfiles = []
    for i in IterPossiblePEFilesFromSource():
        if isinstance(i, Operation_ExtractFileFlat):
            flatfiles.append(i.archived_file_path)
        if isinstance(i, Operation_ExtractRenamedFile):
            print("Extracting", i.new_name)
            with open(f"binaries/{i.new_name}", "wb") as fp:
                fp.write(
                    custom_7z.sevenzip_extract_file_data(SOURCE, i.archived_file_path)
                )
    print("Extracting flat files...")
    custom_7z.sevenzip_extract_file(SOURCE, flatfiles, "binaries/", quiet=False)


if __name__ == "__main__":
    main()
