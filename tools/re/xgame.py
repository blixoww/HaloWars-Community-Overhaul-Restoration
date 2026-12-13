"""Aide à la rétro-ingénierie de xgameFinal.exe (PLAN U-01, N-01) : chaînes, références, désassemblage.

    python tools/re/xgame.py str <texte>            adresses (RVA) d'une chaîne ASCII ou UTF-16
    python tools/re/xgame.py xref <rva>             instructions qui référencent l'adresse (lea/mov rip+disp32)
    python tools/re/xgame.py dis <rva> [n]          désassemble n instructions
    python tools/re/xgame.py func <rva>             début de la fonction contenant l'adresse (.pdata)

Les adresses sont des RVA (l'exe est relogé : base aléatoire), affichées en hexadécimal.
"""
from __future__ import annotations

import bisect
import os
import re
import struct
import sys
from functools import cached_property

import numpy as np
import pefile
from capstone import CS_ARCH_X86, CS_MODE_64, Cs

EXE = os.environ.get("HW_EXE", r"G:/SteamLibrary/steamapps/common/HaloWarsDE/xgameFinal.exe")


class Image:
    def __init__(self, path: str = EXE):
        self.pe = pefile.PE(path, fast_load=True)
        self.base = self.pe.OPTIONAL_HEADER.ImageBase
        self.mem = bytes(self.pe.get_memory_mapped_image())
        self.text = next(s for s in self.pe.sections if s.Name.startswith(b".text"))
        self.md = Cs(CS_ARCH_X86, CS_MODE_64)
        self.md.detail = False

    @cached_property
    def funcs(self) -> list[tuple[int, int]]:
        """Fonctions (début, fin) d'après la table d'exceptions .pdata, triées."""
        d = self.pe.OPTIONAL_HEADER.DATA_DIRECTORY[3]
        raw = self.mem[d.VirtualAddress:d.VirtualAddress + d.Size]
        arr = np.frombuffer(raw[: len(raw) // 12 * 12], dtype="<u4").reshape(-1, 3)
        out = sorted((int(a), int(b)) for a, b, _ in arr if a)
        return out

    def func_of(self, rva: int) -> tuple[int, int] | None:
        starts = [a for a, _ in self.funcs]
        i = bisect.bisect_right(starts, rva) - 1
        if i >= 0 and self.funcs[i][0] <= rva < self.funcs[i][1]:
            # une fonction peut être découpée en morceaux (chained unwind) : remonter au premier
            return self.funcs[i]
        return None

    def find_str(self, s: str) -> list[int]:
        res = []
        for pat in (s.encode() + b"\0", s.encode("utf-16le") + b"\0\0"):
            res += [m.start() for m in re.finditer(re.escape(pat), self.mem)
                    if m.start() == 0 or self.mem[m.start() - 1] == 0]
        return res

    @cached_property
    def _textarr(self):
        t = self.text
        return t.VirtualAddress, np.frombuffer(self.mem[t.VirtualAddress:t.VirtualAddress + t.Misc_VirtualSize], np.uint8)

    def xrefs(self, target: int) -> list[int]:
        """Positions des instructions dont un déplacement rip+disp32 pointe sur target (toutes longueurs)."""
        va, a = self._textarr
        n = len(a) - 4
        disp = (a[:n].astype(np.int64) | a[1:n + 1].astype(np.int64) << 8 |
                a[2:n + 2].astype(np.int64) << 16 | a[3:n + 3].astype(np.int64) << 24)
        disp = np.where(disp >= 1 << 31, disp - (1 << 32), disp)
        pos = np.arange(n, dtype=np.int64) + va  # rva du champ disp32
        hits = []
        for tail in (4, 5, 8):  # fin d'instruction = disp + 4 (+ imm8 / imm32)
            idx = np.nonzero(pos + tail + disp == target)[0]
            for i in idx:
                start = self._insn_start(int(pos[i]), tail)
                if start is not None:
                    hits.append(start)
        return sorted(set(hits))

    def _insn_start(self, disp_rva: int, tail: int) -> int | None:
        for back in range(2, 8):
            s = disp_rva - back
            for ins in self.md.disasm(self.mem[s:s + 16], s, 1):
                if ins.address + ins.size == disp_rva + tail and "rip" in ins.op_str:
                    return s
        return None

    def dis(self, rva: int, n: int = 30):
        return list(self.md.disasm(self.mem[rva:rva + n * 16], rva))[:n]

    def calls_to(self, target: int) -> list[int]:
        va, a = self._textarr
        n = len(a) - 5
        e8 = np.nonzero(a[:n] == 0xE8)[0]
        d = a[e8 + 1].astype(np.int64) | a[e8 + 2].astype(np.int64) << 8 | a[e8 + 3].astype(np.int64) << 16 | a[e8 + 4].astype(np.int64) << 24
        d = np.where(d >= 1 << 31, d - (1 << 32), d)
        src = e8 + va
        return [int(x) for x in src[src + 5 + d == target]]


def main(argv):
    img = Image()
    cmd = argv[0]
    if cmd == "str":
        for r in img.find_str(argv[1]):
            print(hex(r))
    elif cmd == "xref":
        t = int(argv[1], 16)
        for r in img.xrefs(t) + [("call", c) for c in img.calls_to(t)]:
            if isinstance(r, tuple):
                f = img.func_of(r[1])
                print("call", hex(r[1]), "dans", hex(f[0]) if f else "?")
            else:
                f = img.func_of(r)
                ins = img.dis(r, 1)[0]
                print(hex(r), ins.mnemonic, ins.op_str, " dans", hex(f[0]) if f else "?")
    elif cmd == "dis":
        for ins in img.dis(int(argv[1], 16), int(argv[2]) if len(argv) > 2 else 30):
            print(f"{ins.address:x}: {ins.mnemonic} {ins.op_str}")
    elif cmd == "func":
        f = img.func_of(int(argv[1], 16))
        print(f and (hex(f[0]), hex(f[1])))


if __name__ == "__main__":
    main(sys.argv[1:])
