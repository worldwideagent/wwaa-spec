#!/usr/bin/env python3
"""Write or check standard/SHA256SUMS: python3 standard/tools/checksums.py [--check]"""

import hashlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(ROOT, "SHA256SUMS")


def lines():
    out = []
    for folder, folders, files in os.walk(ROOT):
        folders[:] = sorted(f for f in folders if f != "__pycache__")
        for file in files:
            path = os.path.join(folder, file)
            if path != LIST and not file.startswith("."):
                with open(path, "rb") as data:
                    out.append(f"{hashlib.sha256(data.read()).hexdigest()}  {os.path.relpath(path, ROOT)}\n")
    return sorted(out, key=lambda line: line[66:])


if __name__ == "__main__":
    text = "".join(lines())
    if "--check" in sys.argv:
        with open(LIST, encoding="utf-8") as file:
            if file.read() != text:
                sys.exit("SHA256SUMS does not match the files")
        print("SHA256SUMS matches")
    else:
        with open(LIST, "w", encoding="utf-8") as file:
            file.write(text)
        print(f"{text.count(chr(10))} files listed")
