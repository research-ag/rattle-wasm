# Copyright 2026 Anthropic PBC
# SPDX-License-Identifier: Apache-2.0

"""Puts a Candid interface into a module as the custom section `icp:public candid:service`, before the module's last
section, and changes no other byte: python3 add_section.py IN.wasm INTERFACE.did OUT.wasm"""

import sys


def leb(n):
    out = b""
    while n > 127:
        out += bytes([n & 127 | 128])
        n >>= 7
    return out + bytes([n])


def read_leb(data, at):
    value = shift = 0
    while True:
        byte = data[at]
        at += 1
        value |= (byte & 127) << shift
        shift += 7
        if byte < 128:
            return value, at


module, interface = (open(path, "rb").read() for path in sys.argv[1:3])
assert module[:8] == b"\0asm\1\0\0\0", "not a module"
at = 8
while at < len(module):
    last = at
    size, start = read_leb(module, at + 1)
    at = start + size
assert at == len(module) and module[last] == 0, "the last section is not a custom section"
name = b"icp:public candid:service"
body = leb(len(name)) + name + interface
with open(sys.argv[3], "wb") as out:
    out.write(module[:last] + b"\0" + leb(len(body)) + body + module[last:])
