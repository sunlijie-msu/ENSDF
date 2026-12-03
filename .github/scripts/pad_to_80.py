#!/usr/bin/env python3
"""Pad short ENSDF rows with spaces without changing existing content."""

import argparse
import hashlib
import os
import stat
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

COLUMNS = 80
REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
TEMP_DIRECTORY = REPOSITORY_ROOT / ".github" / "temp"


@contextmanager
def script_lock():
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateMutexW.argtypes = (
            wintypes.LPVOID,
            wintypes.BOOL,
            wintypes.LPCWSTR,
        )
        kernel32.CreateMutexW.restype = wintypes.HANDLE
        kernel32.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
        kernel32.WaitForSingleObject.restype = wintypes.DWORD
        kernel32.ReleaseMutex.argtypes = (wintypes.HANDLE,)
        kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
        mutex_suffix = hashlib.sha256(
            str(REPOSITORY_ROOT).casefold().encode("utf-8")
        ).hexdigest()[:16]
        handle = kernel32.CreateMutexW(
            None,
            False,
            f"Local\\ENSDFPadTo80_{mutex_suffix}",
        )
        if not handle:
            raise OSError(ctypes.get_last_error(), "Could not create apply mutex.")
        wait_result = kernel32.WaitForSingleObject(handle, 0)
        if wait_result not in (0, 0x80):
            kernel32.CloseHandle(handle)
            if wait_result == 0x102:
                raise RuntimeError("Another instance is applying padding.")
            raise OSError(ctypes.get_last_error(), "Could not acquire apply mutex.")
        try:
            yield
        finally:
            kernel32.ReleaseMutex(handle)
            kernel32.CloseHandle(handle)
    else:
        import fcntl

        with open(__file__, "rb") as lock_file:
            try:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise RuntimeError("Another instance is applying padding.") from exc
            try:
                yield
            finally:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def split_rows(data):
    rows = []
    start = 0
    index = 0

    while index < len(data):
        if data[index:index + 2] == b"\r\n":
            rows.append((data[start:index], b"\r\n"))
            index += 2
            start = index
        elif data[index:index + 1] in (b"\r", b"\n"):
            rows.append((data[start:index], data[index:index + 1]))
            index += 1
            start = index
        else:
            index += 1

    if start < len(data):
        rows.append((data[start:], b""))

    return rows


def prepare_target(argument):
    supplied_path = Path(argument)
    if supplied_path.name.lower().endswith(".old"):
        raise ValueError("Refusing .old files.")
    if supplied_path.suffix.lower() != ".ens":
        raise ValueError("Input must be an .ens file.")

    target = supplied_path.resolve(strict=True)
    if target.name.lower().endswith(".old") or target.suffix.lower() != ".ens":
        raise ValueError("Resolved input must be an .ens file, not .old.")
    if not target.is_file():
        raise ValueError("Input is not a regular file.")
    try:
        target.relative_to(REPOSITORY_ROOT)
    except ValueError as exc:
        raise ValueError("Input must be inside this repository.") from exc

    return target


def pad_rows(data):
    data.decode("ascii")
    rows = split_rows(data)
    if not rows:
        raise ValueError("Input file has no rows.")
    if len(rows[0][0]) != COLUMNS:
        raise ValueError("First identification row must already be exactly 80 columns.")

    long_rows = [
        (line_number, len(content))
        for line_number, (content, _) in enumerate(rows, start=1)
        if len(content) > COLUMNS
    ]
    if long_rows:
        details = ", ".join(f"{line}:{length}" for line, length in long_rows[:10])
        raise ValueError(f"Refusing to trim overlong rows (line:length): {details}")

    padded_rows = []
    padded_count = 0
    spaces_added = 0
    for content, ending in rows:
        padding = COLUMNS - len(content)
        if padding:
            padded_count += 1
            spaces_added += padding
        padded_rows.append((content + b" " * padding, ending))

    output = b"".join(content + ending for content, ending in padded_rows)
    if len(padded_rows) != len(rows) or padded_rows[0] != rows[0]:
        raise ValueError("Internal check failed: row count or first row changed.")
    for old, new in zip(rows, padded_rows):
        old_content, old_ending = old
        new_content, new_ending = new
        if (
            old_ending != new_ending
            or new_content[:len(old_content)] != old_content
            or new_content[len(old_content):] != b" " * (COLUMNS - len(old_content))
        ):
            raise ValueError("Internal check failed: non-padding change detected.")

    return output, len(rows), padded_count, spaces_added


def apply_atomically(target, original, output):
    with script_lock():
        # This lock serializes this script's runs; pause external edits while applying.
        if target.read_bytes() != original:
            raise RuntimeError("Target changed during processing; no update applied.")

        original_mode = stat.S_IMODE(target.stat().st_mode)
        descriptor, temporary_name = tempfile.mkstemp(
            prefix="pad_to_80_",
            suffix=".tmp",
            dir=TEMP_DIRECTORY,
        )
        temporary_path = Path(temporary_name)
        try:
            with os.fdopen(descriptor, "wb") as temporary_file:
                temporary_file.write(output)
                temporary_file.flush()
                os.fsync(temporary_file.fileno())
            os.chmod(temporary_path, original_mode)

            if target.read_bytes() != original:
                raise RuntimeError("Target changed during processing; no update applied.")
            os.replace(temporary_path, target)
        finally:
            if temporary_path.exists():
                temporary_path.unlink()

        if target.read_bytes() != output:
            raise RuntimeError("Post-write verification failed.")


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Run without arguments to enter a path and apply padding. "
            "With a path argument, dry-run unless --apply is given."
        )
    )
    parser.add_argument("file", help="ENSDF .ens file inside this repository")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="write padding (default is preview only; avoid concurrent external edits)",
    )
    if len(sys.argv) == 1:
        try:
            path = input("Enter ENSDF .ens file path: ").strip()
        except EOFError:
            parser.error("no file path provided")
        if len(path) >= 2 and path[0] == path[-1] and path[0] in ('"', "'"):
            path = path[1:-1]
        if not path:
            parser.error("no file path provided")
        args = parser.parse_args([path, "--apply"])
    else:
        args = parser.parse_args()

    try:
        target = prepare_target(args.file)
        original = target.read_bytes()
        output, row_count, padded_count, spaces_added = pad_rows(original)
        print(
            f"{target}: {row_count} rows; "
            f"{padded_count} rows need {spaces_added} trailing spaces."
        )
        if not args.apply:
            print("Dry run only. Pass --apply to write padding.")
        elif padded_count:
            apply_atomically(target, original, output)
            print("Applied and verified trailing-space padding.")
        else:
            print("No changes needed.")
        return 0
    except (OSError, UnicodeDecodeError, ValueError, RuntimeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
