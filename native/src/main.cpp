// Point d'entrée : ne s'active que dans xgameFinal.exe, puis initialise le crochet et le panneau
// dans un fil séparé (rien de lourd sous le verrou du chargeur).
#include "corp.h"

#include <shlobj.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string>

static HMODULE g_self;
static std::wstring g_dir_local, g_dir_roaming;

static std::wstring dossier(REFKNOWNFOLDERID id) {
    PWSTR p = nullptr;
    std::wstring out;
    if (SUCCEEDED(SHGetKnownFolderPath(id, 0, nullptr, &p))) {
        out = std::wstring(p) + L"\\HaloWars-CORP";
        CreateDirectoryW(out.c_str(), nullptr);
    }
    CoTaskMemFree(p);
    return out;
}

void corp_log(const char *fmt, ...) {
    static SRWLOCK lock = SRWLOCK_INIT;
    if (g_dir_local.empty()) return;
    AcquireSRWLockExclusive(&lock);
    FILE *f = _wfopen((g_dir_local + L"\\natif.log").c_str(), L"a");
    if (f) {
        SYSTEMTIME t;
        GetLocalTime(&t);
        fprintf(f, "%02d:%02d:%02d ", t.wHour, t.wMinute, t.wSecond);
        va_list ap;
        va_start(ap, fmt);
        vfprintf(f, fmt, ap);
        va_end(ap);
        fputc('\n', f);
        fclose(f);
    }
    ReleaseSRWLockExclusive(&lock);
}

uintptr_t game_base() { return reinterpret_cast<uintptr_t>(GetModuleHandleW(nullptr)); }

// --- réglages : %APPDATA%\HaloWars-CORP\jeu.ini (conservé après désinstallation, comme les configurations) ---
static std::wstring ini() { return g_dir_roaming + L"\\jeu.ini"; }

int config_lire(const wchar_t *section, const wchar_t *cle, int defaut) {
    return GetPrivateProfileIntW(section, cle, defaut, ini().c_str());
}

void config_ecrire(const wchar_t *section, const wchar_t *cle, int valeur) {
    wchar_t v[16];
    swprintf(v, 16, L"%d", valeur);
    WritePrivateProfileStringW(section, cle, v, ini().c_str());
}

bool signature(uintptr_t off, const char *octets) {
    auto *base = reinterpret_cast<const uint8_t *>(game_base());
    const char *p = octets;
    for (uintptr_t i = 0; *p; ++i) {
        char *fin;
        unsigned v = strtoul(p, &fin, 16);
        if (fin == p) break;
        p = fin;
        if (base[off + i] != v) {
            corp_log("octets différents en 0x%llx+%llu : version du jeu non reconnue", (unsigned long long)off,
                     (unsigned long long)i);
            return false;
        }
    }
    return true;
}

static DWORD WINAPI demarrer(LPVOID) {
    g_dir_local = dossier(FOLDERID_LocalAppData);
    g_dir_roaming = dossier(FOLDERID_RoamingAppData);
    DeleteFileW((g_dir_local + L"\\natif.log").c_str());
    corp_log("HaloWars-CORP natif chargé (base 0x%llx)", (unsigned long long)game_base());
    bool ok = couleurs_init();  // attend que le jeu ait chargé ses données
    corp_log("couleurs : %s", ok ? "actives" : "désactivées");
    if (ok) corp_log("réglages des IA : %s", ia_init() ? "actifs" : "désactivés");
    if (ok) corp_log("salon : %s", salon_init() ? "lignes du menu des emplacements actives" : "désactivé");
    return 0;
}

BOOL WINAPI DllMain(HINSTANCE h, DWORD reason, LPVOID) {
    if (reason == DLL_PROCESS_ATTACH) {
        g_self = h;
        DisableThreadLibraryCalls(h);
        wchar_t exe[MAX_PATH];
        GetModuleFileNameW(nullptr, exe, MAX_PATH);
        const wchar_t *nom = wcsrchr(exe, L'\\');
        if (nom && _wcsicmp(nom + 1, L"xgameFinal.exe") == 0) {
            HANDLE t = CreateThread(nullptr, 0, demarrer, nullptr, 0, nullptr);
            if (t) CloseHandle(t);
        }
    }
    return TRUE;
}
