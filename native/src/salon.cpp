// Salon d'escarmouche (PLAN U-01, G-02) : ligne « Couleur : … » dans le menu PARAMÈTRES JOUEUR de chaque
// emplacement (clic sur le joueur ou l'IA), et pastille de couleur sur l'emplacement.
//
//   0xA9BD0  construction du menu PARAMÈTRES JOUEUR (écran, membre, emplacement) -> bool ; 6 lignes au plus,
//            liste en écran+0x808, nombre de lignes en liste+0xD8. Ligne : liste->+0x138(n), action +0xA0,
//            texte +0x108, sous-texte +0x128, emplacement +0x120, puis 0xB2090(écran, ligne, n).
//   0xA7296  choix d'une ligne : « cmp eax, 0xC » sur l'action (table de sauts 0..12, au-delà ignoré). Notre
//            action (108) y est interceptée ; rbx = écran, r14 = ligne.
//   0xA8CC0  rafraîchissement d'un emplacement (écran, emplacement) ; données en écran+0x1B8+e*0x38
//            (+2 type, 2 = IA ; +8 nom ; +0x2C équipe ; +0x2F civilisation, -1 = aléatoire) ;
//            contrôle affiché en écran+0xB78+e*0x1D0 (+0x1F8 setPlayerColor, +0x208 enablePlayerColor).
#include "corp.h"

#include <stdio.h>

#include "MinHook.h"

namespace {
constexpr uintptr_t RVA_MENU = 0xA9BD0, RVA_CHOIX = 0xA7296, RVA_RETOUR = 0xA7605, RVA_EMPLACEMENT = 0xA8CC0;
constexpr uintptr_t RVA_AJOUTER_LIGNE = 0xB2090, RVA_CHAINE = 0x90C50, RVA_LIBERER = 0x6831C0, RVA_ALLOC = 0x1774910;
constexpr uintptr_t RVA_SET_COULEUR = 0x87D70, RVA_ACTIVER_COULEUR = 0x87DF0;
constexpr int kAction = 108, kLignesMax = 6;

struct Chaine { void *p = nullptr; uint32_t n = 0, r = 0; };  // chaîne du jeu (pointeur, longueur)

void chaine(Chaine &c, const wchar_t *texte) {
    reinterpret_cast<void (*)(Chaine *, void *, const wchar_t *, int, int)>(rva(RVA_CHAINE))(&c, nullptr, texte, -1, -1);
}
void liberer(Chaine &c) {
    if (c.p) reinterpret_cast<void (*)(void *, void *, int)>(rva(RVA_LIBERER))(rva(RVA_ALLOC), c.p, -1);
    c.p = nullptr;
}

uint8_t *donnees(void *ecran, int e) { return static_cast<uint8_t *>(ecran) + 0x1B8 + e * 0x38; }
void *controle(void *ecran, int e) { return static_cast<uint8_t *>(ecran) + 0xB78 + e * 0x1D0; }
int civ_emplacement(void *ecran, int e) { return static_cast<int8_t>(donnees(ecran, e)[0x2F]); }

void texte_ligne(int e, int civ, wchar_t *out, size_t n) {
    const Faction *f = faction_de_civ(civ);
    int c = choix_emplacement(e);
    if (!f) { swprintf(out, n, L"Couleur : choisir d'abord une faction"); return; }
    for (int i = 0; i < kCouleursFaction; ++i)
        if (f->indices[i] == c) { swprintf(out, n, L"Couleur : %ls", f->noms[i]); return; }
    swprintf(out, n, L"Couleur : d'origine");
}

bool g_pastille[kEmplacements];

void pastille(void *ecran, int e) {
    void *ctl = controle(ecran, e);
    // Le contrôle doit bien être celui des joueurs du salon (table virtuelle attendue), sinon on n'y touche pas.
    if (vfunc(ctl, 0x1F8) != rva(RVA_SET_COULEUR) || vfunc(ctl, 0x208) != rva(RVA_ACTIVER_COULEUR)) return;
    int c = choix_emplacement(e);
    if (c >= 0) {
        reinterpret_cast<void (*)(void *, bool)>(vfunc(ctl, 0x208))(ctl, true);
        reinterpret_cast<void (*)(void *, uint32_t)>(vfunc(ctl, 0x1F8))(ctl, couleur_interface(c));
        g_pastille[e] = true;
    } else if (g_pastille[e]) {
        reinterpret_cast<void (*)(void *, bool)>(vfunc(ctl, 0x208))(ctl, false);
        g_pastille[e] = false;
    }
}

// --- rafraîchissement d'un emplacement ---
using Emplacement = void (*)(void *, uintptr_t, void *, void *);
Emplacement g_emplacement = nullptr;

void emplacement(void *ecran, uintptr_t e8, void *a2, void *a3) {
    g_emplacement(ecran, e8, a2, a3);
    int e = static_cast<uint8_t>(e8);
    if (e >= kEmplacements) return;
    uint8_t *d = donnees(ecran, e);
    EmplacementSalon s{d[2] == 2 || champ<uint16_t>(d, 0x10) > 0, champ<uint16_t>(d, 0x2C) & 0xF, civ_emplacement(ecran, e)};
    noter_emplacement(e, s);
    int c = choix_emplacement(e);
    const Faction *f = faction_de_civ(s.civ);
    if (c >= 0 && f) {  // faction changée : la couleur choisie n'en fait plus partie
        bool garde = false;
        for (int i = 0; i < kCouleursFaction; ++i) garde |= f->indices[i] == c;
        if (!garde) definir_choix(e, -1);
    }
    pastille(ecran, e);
}

// --- construction du menu PARAMÈTRES JOUEUR ---
using Menu = bool (*)(void *, void *, uintptr_t, void *);
Menu g_menu = nullptr;

bool menu(void *ecran, void *membre, uintptr_t e8, void *a3) {
    bool ok = g_menu(ecran, membre, e8, a3);
    int e = static_cast<int8_t>(e8);
    if (!ok || e < 0 || e >= kEmplacements) return ok;
    uint8_t *d = donnees(ecran, e);
    if (!membre && d[2] != 2) return ok;  // emplacement vide : rien à colorer
    void *liste = static_cast<uint8_t *>(ecran) + 0x808;
    int n = champ<int>(liste, 0xD8);
    if (n < 0 || n >= kLignesMax) return ok;
    void *ligne = reinterpret_cast<void *(*)(void *, int)>(vfunc(liste, 0x138))(liste, n);
    if (!ligne) return ok;
    wchar_t t[64];
    texte_ligne(e, civ_emplacement(ecran, e), t, 64);
    Chaine texte, vide;
    chaine(texte, t);
    chaine(vide, L"");
    reinterpret_cast<void (*)(void *, int)>(vfunc(ligne, 0xA0))(ligne, kAction);
    reinterpret_cast<void (*)(void *, Chaine *)>(vfunc(ligne, 0x108))(ligne, &texte);
    reinterpret_cast<void (*)(void *, Chaine *)>(vfunc(ligne, 0x128))(ligne, &vide);
    reinterpret_cast<void (*)(void *, int)>(vfunc(ligne, 0x120))(ligne, e);
    reinterpret_cast<void (*)(void *, void *, int)>(rva(RVA_AJOUTER_LIGNE))(ecran, ligne, n);
    reinterpret_cast<void (*)(void *, int)>(vfunc(liste, 0x160))(liste, 0);
    liberer(texte);
    liberer(vide);
    return ok;
}
}  // namespace

// --- choix de notre ligne : appelé par le relais assembleur ci-dessous ---
extern "C" void corp_action_couleur(void *ecran, void *ligne) {
    int e = static_cast<int8_t>(reinterpret_cast<char (*)(void *)>(vfunc(ligne, 0x118))(ligne));
    if (e < 0 || e >= kEmplacements) return;
    const Faction *f = faction_de_civ(civ_emplacement(ecran, e));
    if (!f) return;
    // Couleur suivante de la faction, en sautant celles déjà prises par les autres emplacements ; après la
    // dernière : retour à la couleur d'origine.
    int c = choix_emplacement(e), pos = -1;
    for (int i = 0; i < kCouleursFaction; ++i)
        if (f->indices[i] == c) pos = i;
    int suivant = -1;
    for (int i = pos + 1; i < kCouleursFaction && suivant < 0; ++i) {
        bool prise = false;
        for (int autre = 0; autre < kEmplacements; ++autre)
            prise |= autre != e && choix_emplacement(autre) == f->indices[i] && faction_de_civ(civ_emplacement(ecran, autre)) == f;
        if (!prise) suivant = f->indices[i];
    }
    definir_choix(e, suivant);
    wchar_t t[64];
    texte_ligne(e, civ_emplacement(ecran, e), t, 64);
    Chaine texte;
    chaine(texte, t);
    reinterpret_cast<void (*)(void *, Chaine *)>(vfunc(ligne, 0x108))(ligne, &texte);
    liberer(texte);
    pastille(ecran, e);
    corp_log("emplacement %d : palette %d", e + 1, suivant);
}

extern "C" void *g_corp_retour = nullptr;  // fin du gestionnaire (0xA7605)
extern "C" void *g_corp_suite = nullptr;   // trampoline : « cmp eax, 0xC ; ja … » d'origine

// rsp est aligné sur 16 octets à cet endroit (5 push + sub 0x60 après l'appel).
extern "C" __attribute__((naked)) void corp_relais_choix() {
    __asm__ volatile(
        "cmpl $108, %eax\n\t"
        "jne 1f\n\t"
        "subq $32, %rsp\n\t"
        "movq %rbx, %rcx\n\t"
        "movq %r14, %rdx\n\t"
        "call corp_action_couleur\n\t"
        "addq $32, %rsp\n\t"
        "jmpq *g_corp_retour(%rip)\n\t"
        "1:\n\t"
        "jmpq *g_corp_suite(%rip)\n\t");
}

bool salon_init() {
    if (!signature(RVA_MENU, "48 8B C4 44 88 40 18 55 41 54 41 55 41 56 41 57") ||
        !signature(RVA_CHOIX - 6, "FF 90 A8 00 00 00 83 F8 0C 0F 87 66 03 00 00") ||
        !signature(RVA_EMPLACEMENT, "48 8B C4 55 41 56 41 57 48 8B EC 48 83 EC 60") ||
        !signature(0xA8CEE, "49 6B C6 38 48 8D B1 B8 01 00 00 48 03 F0 49 69 C6 D0 01 00 00") ||
        !signature(RVA_CHAINE, "48 89 74 24 18 41 56 48 83 EC 20 49 8B F0") ||
        !signature(RVA_LIBERER, "48 89 5C 24 08 48 89 74 24 18 57 48") ||
        !signature(0xAA5E9, "48 8D 0D 20 A3 6C 01") ||          // lea rcx, [allocateur]
        !signature(0xA2E72, "8B 81 D8 00 00 00") ||             // nombre de lignes : liste+0xD8
        !signature(0xAA5CC, "49 8B 07 33 D2 49 8B CF FF 90 60 01 00") ||
        !signature(0xA6B72, "FF 90 18 01 00 00") ||
        !signature(RVA_SET_COULEUR, "48 83 EC 68 48 C7 44 24 20 FE FF FF") ||
        !signature(RVA_ACTIVER_COULEUR, "48 83 EC 68 48 C7 44 24 20 FE FF FF"))
        return false;
    g_corp_retour = rva<void>(RVA_RETOUR);
    void *m = rva<void>(RVA_MENU), *c = rva<void>(RVA_CHOIX), *e = rva<void>(RVA_EMPLACEMENT);
    return MH_CreateHook(m, reinterpret_cast<void *>(&menu), reinterpret_cast<void **>(&g_menu)) == MH_OK &&
           MH_CreateHook(c, reinterpret_cast<void *>(&corp_relais_choix), &g_corp_suite) == MH_OK &&
           MH_CreateHook(e, reinterpret_cast<void *>(&emplacement), reinterpret_cast<void **>(&g_emplacement)) == MH_OK &&
           MH_EnableHook(m) == MH_OK && MH_EnableHook(c) == MH_OK && MH_EnableHook(e) == MH_OK;
}
