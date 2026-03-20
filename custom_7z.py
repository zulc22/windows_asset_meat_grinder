import subprocess, re

SEVENZIP_TRY = ["7z", "./7z", "7za", "./7za"]

SEVENZIP = "7z"
SEVENZIP_CLI_DETECTED = False


def sevenzip_is_executable() -> bool:
    return subprocess.getstatusoutput(SEVENZIP)[0] == 0


for e in SEVENZIP_TRY:
    SEVENZIP = e
    SEVENZIP_CLI_DETECTED = sevenzip_is_executable()
    if SEVENZIP_CLI_DETECTED:
        break

if not SEVENZIP_CLI_DETECTED:
    raise EnvironmentError(
        "'7z' is not in PATH. Please copy a full 7-Zip/7za next to this script or somewhere in PATH."
    )


def sevenzip_exec_in_terminal(*args) -> None:
    p = subprocess.run([SEVENZIP, *args], check=True, shell=False)


def sevenzip_exec_capture_binary(*args) -> bytes:
    p = subprocess.run([SEVENZIP, *args], check=True, stdout=subprocess.PIPE)
    return p.stdout


def sevenzip_exec_capture_lines(*args) -> list[str]:
    p = subprocess.run(
        [SEVENZIP, *args], check=True, stdout=subprocess.PIPE, encoding="utf-8"
    )
    return p.stdout.splitlines(keepends=False)


def sevenzip_list(archive, *args):
    state = 0
    skipline_count = 0
    columns = None
    data = []
    for line in sevenzip_exec_capture_lines("l", archive):
        if skipline_count > 0:
            skipline_count -= 1
            continue
        if state == 0:
            if line.startswith("Listing archive:"):
                skipline_count = 1
                state += 1
            else:
                continue
        if state == 1:
            if line == "":
                state += 1
            continue
        if state == 2:
            columns = line
            state += 1
            continue
        if state == 3:
            column_labels = columns
            columns = []
            for column in re.finditer(r"-+", line):
                positions = column.start(), column.end()
                columns.append(
                    (column_labels[positions[0] : positions[1]].strip(), *positions)
                )
            state += 1
            continue
        if state == 4:
            if line.startswith("-"):
                break
            d = dict()
            for column_name, column_start, column_end in columns:
                d[column_name] = line[column_start:column_end].strip()
            data.append(d)
    return data


def sevenzip_extract_file_data(archive, filename, *args) -> bytes:
    return sevenzip_exec_capture_binary("e", "-so", archive, filename, *args)


def sevenzip_extract_file(archive, filenames, output, quiet=True, *args):
    argv = ["e"]
    if quiet:
        argv.append("-bb0", "-bd")
    argv.append("-o" + output)
    argv += args
    argv.append(archive)
    argv += filenames
    sevenzip_exec_in_terminal(*argv)
