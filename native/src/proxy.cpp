// Relais version.dll : le jeu (et steam_api64) chargent version.dll depuis le dossier du jeu en premier.
// Chaque export renvoie vers la vraie version.dll du système, chargée à la demande.
#include <windows.h>
#include <stdint.h>

namespace {
HMODULE real() {
    static HMODULE h = [] {
        wchar_t path[MAX_PATH];
        UINT n = GetSystemDirectoryW(path, MAX_PATH);
        lstrcpyW(path + n, L"\\version.dll");
        return LoadLibraryW(path);
    }();
    return h;
}
using fn8 = uintptr_t (WINAPI *)(uintptr_t, uintptr_t, uintptr_t, uintptr_t, uintptr_t, uintptr_t, uintptr_t, uintptr_t);
}  // namespace

// Toutes ces fonctions n'ont que des arguments entiers ou pointeurs (8 au plus) : on les relaie tels quels.
#define RELAIS(name)                                                                                  \
    extern "C" uintptr_t WINAPI corp_##name(uintptr_t a, uintptr_t b, uintptr_t c, uintptr_t d,      \
                                            uintptr_t e, uintptr_t f, uintptr_t g, uintptr_t h) {    \
        static fn8 p = reinterpret_cast<fn8>(GetProcAddress(real(), #name));                          \
        return p ? p(a, b, c, d, e, f, g, h) : 0;                                                     \
    }

RELAIS(GetFileVersionInfoA)
RELAIS(GetFileVersionInfoByHandle)
RELAIS(GetFileVersionInfoExA)
RELAIS(GetFileVersionInfoExW)
RELAIS(GetFileVersionInfoSizeA)
RELAIS(GetFileVersionInfoSizeExA)
RELAIS(GetFileVersionInfoSizeExW)
RELAIS(GetFileVersionInfoSizeW)
RELAIS(GetFileVersionInfoW)
RELAIS(VerFindFileA)
RELAIS(VerFindFileW)
RELAIS(VerInstallFileA)
RELAIS(VerInstallFileW)
RELAIS(VerLanguageNameA)
RELAIS(VerLanguageNameW)
RELAIS(VerQueryValueA)
RELAIS(VerQueryValueW)
