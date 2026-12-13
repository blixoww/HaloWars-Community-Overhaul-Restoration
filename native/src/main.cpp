// Point d'entrée : ne s'active que dans xgameFinal.exe, puis initialise le crochet et le panneau
// dans un fil séparé (rien de lourd sous le verrou du chargeur).
#include "corp.h"

#include <shlobj.h>
#include <stdarg.h>
#include <stdio.h>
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

void config_lire_couleurs(Couleur *c) {
    for (int j = 1; j <= kMaxJoueurs; ++j) {
        wchar_t cle[16], val[32];
        swprintf(cle, 16, L"joueur%d", j);
        GetPrivateProfileStringW(L"couleurs", cle, L"", val, 32, ini().c_str());
        unsigned v;
        c[j] = Couleur{};
        if (val[0] == L'#' && swscanf(val + 1, L"%6x", &v) == 1 && wcslen(val) == 7)
            c[j] = Couleur{true, uint8_t(v >> 16), uint8_t(v >> 8), uint8_t(v)};
    }
}

void config_ecrire_couleur(int joueur, const Couleur &c) {
    wchar_t cle[16], val[16] = L"";
    swprintf(cle, 16, L"joueur%d", joueur);
    if (c.active) swprintf(val, 16, L"#%02X%02X%02X", c.r, c.g, c.b);
    WritePrivateProfileStringW(L"couleurs", cle, val, ini().c_str());
}

int config_touche() {
    return GetPrivateProfileIntW(L"general", L"touche_panneau", VK_F10, ini().c_str());
}

static DWORD WINAPI demarrer(LPVOID) {
    g_dir_local = dossier(FOLDERID_LocalAppData);
    g_dir_roaming = dossier(FOLDERID_RoamingAppData);
    DeleteFileW((g_dir_local + L"\\natif.log").c_str());
    corp_log("HaloWars-CORP natif chargé (base 0x%llx)", (unsigned long long)game_base());
    game_charger();
    corp_log("panneau : %s", overlay_init() ? "prêt" : "indisponible");
    bool ok = game_init();  // attend que le jeu ait chargé ses données
    corp_log("couleurs en jeu : %s", ok ? "actives" : "désactivées");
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
