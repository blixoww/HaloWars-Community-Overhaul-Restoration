"""Compile la partie native (native/ -> build/natif/version.dll) avec llvm-mingw (PLAN N-01).

Compilateur cherché dans : variable HW_LLVM_MINGW, puis tools/llvm-mingw du projet, puis
le projet voisin CS2-FreeParty, puis le PATH. Lancement : python tools/build_native.py
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NATIVE = ROOT / "native"
OUT = ROOT / "build" / "natif"
CXX = "x86_64-w64-mingw32-clang++.exe"


def find_compiler() -> Path | None:
    cands = [os.environ.get("HW_LLVM_MINGW"), ROOT / "tools" / "llvm-mingw",
             Path.home() / "Desktop" / "CS2-FreeParty" / "tools" / "llvm-mingw"]
    for c in cands:
        if c and (Path(c) / "bin" / CXX).is_file():
            return Path(c) / "bin" / CXX
    w = shutil.which(CXX)
    return Path(w) if w else None


def build(log=print) -> Path:
    cxx = find_compiler()
    if not cxx:
        raise SystemExit("llvm-mingw introuvable : définir HW_LLVM_MINGW (dossier contenant bin/" + CXX + ")")
    cc = cxx.with_name("x86_64-w64-mingw32-clang.exe")
    obj = OUT / "obj"
    obj.mkdir(parents=True, exist_ok=True)
    tp = NATIVE / "third_party"
    inc = [f"-I{NATIVE / 'src'}", f"-I{tp / 'imgui'}", f"-I{tp / 'imgui' / 'backends'}", f"-I{tp / 'minhook' / 'include'}"]
    srcs = sorted((NATIVE / "src").glob("*.cpp")) + [tp / "imgui" / f for f in
            ("imgui.cpp", "imgui_draw.cpp", "imgui_tables.cpp", "imgui_widgets.cpp",
             "backends/imgui_impl_dx11.cpp", "backends/imgui_impl_win32.cpp")]
    csrcs = [tp / "minhook" / "src" / f for f in ("hook.c", "buffer.c", "trampoline.c", "hde/hde64.c")]
    objs = []
    for s in srcs + csrcs:
        o = obj / (s.stem + ".o")
        objs.append(o)
        if o.is_file() and o.stat().st_mtime > s.stat().st_mtime and "third_party" in str(s):
            continue  # bibliothèques tierces : pas de recompilation inutile
        comp = cxx if s.suffix == ".cpp" else cc
        args = [str(comp), "-c", str(s), "-o", str(o), "-O2", "-DUNICODE", "-D_UNICODE", "-DWIN32_LEAN_AND_MEAN",
                "-DIMGUI_DISABLE_DEMO_WINDOWS", *inc, "-Wno-unused-function"]
        if s.suffix == ".cpp":
            args.append("-std=c++17")
        log(f"  {s.name}")
        subprocess.run(args, check=True)
    dll = OUT / "version.dll"
    subprocess.run([str(cxx), "-shared", "-o", str(dll), *map(str, objs), str(NATIVE / "src" / "version.def"),
                    "-static", "-s", "-ld3d11", "-ldxgi", "-ld3dcompiler_47", "-lole32", "-lshell32", "-luuid",
                    "-ldwmapi", "-lgdi32", "-limm32"], check=True)
    log(f"version.dll : {dll.stat().st_size // 1024} Ko -> {dll}")
    return dll


if __name__ == "__main__":
    build()
