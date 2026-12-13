// Salons d'escarmouche (PLAN U-01, G-02) : ligne « Couleur : … » dans le menu d'un emplacement (clic sur le
// joueur ou l'IA) et pastille de couleur sur l'emplacement. Le jeu a deux salons construits pareil, avec des
// décalages différents : hors ligne (escarmouche solo) et en ligne (groupe). Voir docs/natif.md.
//
//   menu         construction du menu de l'emplacement ; 6 lignes au plus ; liste->+0x138(n) donne la ligne n,
//                action +0xA0, texte +0x108, sous-texte +0x128, emplacement +0x120, puis « ajouter » ;
//                nombre de lignes affichées : liste+0xD8.
//   choix        test de l'action de la ligne validée (table de sauts) : notre action (108) y est interceptée.
//   emplacement  rafraîchissement d'un emplacement ; données écran+D+e*0x38 (+0x2C équipe, +0x2E leader,
//                +0x2F civilisation, -1 = aléatoire) ; contrôle écran+C+e*0x1D0 (+0x1F8 setPlayerColor,
//                +0x208 enablePlayerColor).
#include "corp.h"

#include <stdio.h>

#include "MinHook.h"

namespace {
constexpr uintptr_t RVA_CHAINE = 0x90C50, RVA_LIBERER = 0x6831C0, RVA_ALLOC = 0x1774910;
constexpr uintptr_t RVA_SET_COULEUR = 0x87D70, RVA_ACTIVER_COULEUR = 0x87DF0;
constexpr int kAction = 108, kLignesMax = 6;  // 108 couleur, 109-111 réglages de l'IA (niveau, économie, combat)

struct Salon {
    const char *nom;
    uintptr_t donnees, controles, liste;  // décalages dans l'écran
    bool hors_ligne;
};
const Salon kHorsLigne{"hors ligne", 0x1C8, 0xAF0, 0x7B8, true};
const Salon kEnLigne{"en ligne", 0x1B8, 0xB78, 0x808, false};

struct Chaine { void *p = nullptr; uint32_t n = 0, r = 0; };  // chaîne du jeu (pointeur, longueur)

void chaine(Chaine &c, const wchar_t *texte) {
    reinterpret_cast<void (*)(Chaine *, void *, const wchar_t *, int, int)>(rva(RVA_CHAINE))(&c, nullptr, texte, -1, -1);
}
void liberer(Chaine &c) {
    if (c.p) reinterpret_cast<void (*)(void *, void *, int)>(rva(RVA_LIBERER))(rva(RVA_ALLOC), c.p, -1);
    c.p = nullptr;
}

uint8_t *donnees(const Salon &s, void *ecran, int e) { return static_cast<uint8_t *>(ecran) + s.donnees + e * 0x38; }
void *controle(const Salon &s, void *ecran, int e) { return static_cast<uint8_t *>(ecran) + s.controles + e * 0x1D0; }
int civ_emplacement(const Salon &s, void *ecran, int e) { return static_cast<int8_t>(donnees(s, ecran, e)[0x2F]); }

bool est_ia(const Salon &s, void *ecran, int e) { return donnees(s, ecran, e)[2] == 2; }

bool occupe(const Salon &s, void *ecran, int e) {
    uint8_t *d = donnees(s, ecran, e);
    if (s.hors_ligne) return d[0] != 0;                     // le menu n'existe que pour ces emplacements
    return d[2] == 2 || champ<uint16_t>(d, 0x10) > 0;        // IA, ou joueur nommé
}

void texte_ligne(int e, int civ, wchar_t *out, size_t n) {
    const Faction *f = faction_de_civ(civ);
    int c = choix_emplacement(e);
    if (!f) { swprintf(out, n, L"Couleur : choisir d'abord une faction"); return; }
    for (int i = 0; i < kCouleursFaction; ++i)
        if (f->indices[i] == c) { swprintf(out, n, L"Couleur : %ls", f->noms[i]); return; }
    swprintf(out, n, L"Couleur : d'origine");
}

bool g_pastille[2][kEmplacements];

void pastille(const Salon &s, void *ecran, int e) {
    void *ctl = controle(s, ecran, e);
    // Le contrôle doit bien être celui d'un emplacement (table virtuelle attendue), sinon on n'y touche pas.
    if (vfunc(ctl, 0x1F8) != rva(RVA_SET_COULEUR) || vfunc(ctl, 0x208) != rva(RVA_ACTIVER_COULEUR)) return;
    bool &vue = g_pastille[s.hors_ligne][e];
    int c = choix_emplacement(e);
    if (c >= 0) {
        reinterpret_cast<void (*)(void *, bool)>(vfunc(ctl, 0x208))(ctl, true);
        reinterpret_cast<void (*)(void *, uint32_t)>(vfunc(ctl, 0x1F8))(ctl, couleur_interface(c));
        vue = true;
    } else if (vue) {
        reinterpret_cast<void (*)(void *, bool)>(vfunc(ctl, 0x208))(ctl, false);
        vue = false;
    }
}

void apres_rafraichissement(const Salon &s, void *ecran, int e) {
    if (e < 0 || e >= kEmplacements) return;
    uint8_t *d = donnees(s, ecran, e);
    EmplacementSalon info{occupe(s, ecran, e), champ<uint16_t>(d, 0x2C) & 0xF, civ_emplacement(s, ecran, e),
                          est_ia(s, ecran, e)};
    noter_emplacement(e, info);
    int c = choix_emplacement(e);
    const Faction *f = faction_de_civ(info.civ);
    if (c >= 0 && f) {  // faction changée : la couleur choisie n'en fait plus partie
        bool garde = false;
        for (int i = 0; i < kCouleursFaction; ++i) garde |= f->indices[i] == c;
        if (!garde) definir_choix(e, -1);
    }
    pastille(s, ecran, e);
}

// Ajoute une ligne (action, texte) au menu ouvert ; false s'il est plein.
bool ajouter_ligne(const Salon &s, void *ecran, int e, int action, const wchar_t *t) {
    void *liste = static_cast<uint8_t *>(ecran) + s.liste;
    int n = champ<int>(liste, 0xD8);
    if (n < 0 || n >= kLignesMax) return false;
    void *ligne = reinterpret_cast<void *(*)(void *, int)>(vfunc(liste, 0x138))(liste, n);
    if (!ligne) return false;
    Chaine texte, vide;
    chaine(texte, t);
    chaine(vide, L"");
    reinterpret_cast<void (*)(void *, int)>(vfunc(ligne, 0xA0))(ligne, action);
    reinterpret_cast<void (*)(void *, Chaine *)>(vfunc(ligne, 0x128))(ligne, &vide);
    reinterpret_cast<void (*)(void *, Chaine *)>(vfunc(ligne, 0x108))(ligne, &texte);
    reinterpret_cast<void (*)(void *, int)>(vfunc(ligne, 0x120))(ligne, e);
    if (s.hors_ligne)
        reinterpret_cast<void (*)(void *, void *, int, bool)>(rva(0xDB100))(ecran, ligne, n, true);
    else
        reinterpret_cast<void (*)(void *, void *, int)>(rva(0xB2090))(ecran, ligne, n);
    liberer(texte);
    liberer(vide);
    return true;
}

void ajouter_lignes(const Salon &s, void *ecran, int e) {
    if (e < 0 || e >= kEmplacements || !occupe(s, ecran, e)) return;
    wchar_t t[64];
    texte_ligne(e, civ_emplacement(s, ecran, e), t, 64);
    bool ok = ajouter_ligne(s, ecran, e, kAction, t);
    for (int r = 0; ok && r < kReglagesIa && est_ia(s, ecran, e); ++r) {
        ia_texte(e, r, t, 64);
        ok = ajouter_ligne(s, ecran, e, kAction + 1 + r, t);
    }
    void *liste = static_cast<uint8_t *>(ecran) + s.liste;
    reinterpret_cast<void (*)(void *, int)>(vfunc(liste, 0x160))(liste, 0);
}

void renommer(void *ligne, const wchar_t *t) {
    Chaine texte;
    chaine(texte, t);
    reinterpret_cast<void (*)(void *, Chaine *)>(vfunc(ligne, 0x108))(ligne, &texte);
    liberer(texte);
}

void choisir(const Salon &s, void *ecran, void *ligne, int action) {
    int e = static_cast<int8_t>(reinterpret_cast<char (*)(void *)>(vfunc(ligne, 0x118))(ligne));
    if (e < 0 || e >= kEmplacements) return;
    if (action > kAction) {  // réglage de l'IA : valeur suivante
        int r = action - kAction - 1;
        ia_suivant(e, r);
        wchar_t t[64];
        ia_texte(e, r, t, 64);
        renommer(ligne, t);
        corp_log("salon %s, emplacement %d : %ls", s.nom, e + 1, t);
        return;
    }
    const Faction *f = faction_de_civ(civ_emplacement(s, ecran, e));
    if (!f) return;
    // Couleur suivante de la faction, en sautant celles déjà prises par un autre emplacement de la même
    // faction ; après la dernière : retour à la couleur d'origine.
    int c = choix_emplacement(e), pos = -1;
    for (int i = 0; i < kCouleursFaction; ++i)
        if (f->indices[i] == c) pos = i;
    int suivant = -1;
    for (int i = pos + 1; i < kCouleursFaction && suivant < 0; ++i) {
        bool prise = false;
        for (int autre = 0; autre < kEmplacements; ++autre)
            prise |= autre != e && choix_emplacement(autre) == f->indices[i] &&
                     faction_de_civ(civ_emplacement(s, ecran, autre)) == f;
        if (!prise) suivant = f->indices[i];
    }
    definir_choix(e, suivant);
    wchar_t t[64];
    texte_ligne(e, civ_emplacement(s, ecran, e), t, 64);
    renommer(ligne, t);
    pastille(s, ecran, e);
    corp_log("salon %s, emplacement %d : palette %d", s.nom, e + 1, suivant);
}

// --- crochets : hors ligne ---
using Fn4 = uintptr_t (*)(void *, uintptr_t, uintptr_t, uintptr_t);
Fn4 g_menu_hl, g_empl_hl, g_menu_el, g_empl_el;

uintptr_t menu_hl(void *ecran, uintptr_t e, uintptr_t a2, uintptr_t a3) {
    uintptr_t r = g_menu_hl(ecran, e, a2, a3);
    ajouter_lignes(kHorsLigne, ecran, static_cast<int>(e));
    return r;
}
uintptr_t empl_hl(void *ecran, uintptr_t e, uintptr_t a2, uintptr_t a3) {
    uintptr_t r = g_empl_hl(ecran, e, a2, a3);
    apres_rafraichissement(kHorsLigne, ecran, static_cast<int>(e));
    return r;
}
// --- crochets : en ligne (le menu reçoit le membre du groupe en 2e argument, l'emplacement en 3e) ---
uintptr_t menu_el(void *ecran, uintptr_t membre, uintptr_t e, uintptr_t a3) {
    uintptr_t r = g_menu_el(ecran, membre, e, a3);
    if (r & 0xFF) ajouter_lignes(kEnLigne, ecran, static_cast<int8_t>(e));
    return r;
}
uintptr_t empl_el(void *ecran, uintptr_t e, uintptr_t a2, uintptr_t a3) {
    uintptr_t r = g_empl_el(ecran, e, a2, a3);
    apres_rafraichissement(kEnLigne, ecran, static_cast<uint8_t>(e));
    return r;
}
}  // namespace

extern "C" void corp_choix_hl(void *ecran, void *ligne, int action) { choisir(kHorsLigne, ecran, ligne, action); }
extern "C" void corp_choix_el(void *ecran, void *ligne, int action) { choisir(kEnLigne, ecran, ligne, action); }
extern "C" void *g_retour_hl = nullptr, *g_suite_hl = nullptr, *g_retour_el = nullptr, *g_suite_el = nullptr;

// Relais posés sur le test d'action. rsp y est aligné sur 16 octets dans les deux gestionnaires.
// Hors ligne (0xD4A2D, « add eax, -7 ; cmp eax, 0xB ») : rbx = ligne, rsi = écran + 0x120.
extern "C" __attribute__((naked)) void corp_relais_hl() {
    __asm__ volatile(
        "cmpl $108, %eax\n\t"
        "jb 1f\n\t"
        "cmpl $111, %eax\n\t"
        "ja 1f\n\t"
        "movl %eax, %r8d\n\t"
        "subq $32, %rsp\n\t"
        "leaq -0x120(%rsi), %rcx\n\t"
        "movq %rbx, %rdx\n\t"
        "call corp_choix_hl\n\t"
        "addq $32, %rsp\n\t"
        "jmpq *g_retour_hl(%rip)\n\t"
        "1:\n\t"
        "jmpq *g_suite_hl(%rip)\n\t");
}
// En ligne (0xA7296, « cmp eax, 0xC ; ja ») : rbx = écran, r14 = ligne.
extern "C" __attribute__((naked)) void corp_relais_el() {
    __asm__ volatile(
        "cmpl $108, %eax\n\t"
        "jb 1f\n\t"
        "cmpl $111, %eax\n\t"
        "ja 1f\n\t"
        "movl %eax, %r8d\n\t"
        "subq $32, %rsp\n\t"
        "movq %rbx, %rcx\n\t"
        "movq %r14, %rdx\n\t"
        "call corp_choix_el\n\t"
        "addq $32, %rsp\n\t"
        "jmpq *g_retour_el(%rip)\n\t"
        "1:\n\t"
        "jmpq *g_suite_el(%rip)\n\t");
}

namespace {
bool poser(uintptr_t off, void *detour, void **original) {
    void *cible = rva<void>(off);
    return MH_CreateHook(cible, detour, original) == MH_OK && MH_EnableHook(cible) == MH_OK;
}

bool communs() {
    return signature(RVA_CHAINE, "48 89 74 24 18 41 56 48 83 EC 20 49 8B F0") &&
           signature(RVA_LIBERER, "48 89 5C 24 08 48 89 74 24 18 57 48") &&
           signature(0xAA5E9, "48 8D 0D 20 A3 6C 01") &&          // lea rcx, [allocateur]
           signature(0xA2E72, "8B 81 D8 00 00 00") &&             // nombre de lignes : liste+0xD8
           signature(RVA_SET_COULEUR, "48 83 EC 68 48 C7 44 24 20 FE FF FF") &&
           signature(RVA_ACTIVER_COULEUR, "48 83 EC 68 48 C7 44 24 20 FE FF FF");
}

bool hors_ligne() {
    if (!signature(0xD6030, "48 8B C4 55 41 56 41 57 48 8B EC 48 83 EC 70") ||
        !signature(0xD4A27, "FF 90 A8 00 00 00 83 C0 F9 83 F8 0B 0F 87 1C 04 00 00") ||
        !signature(0xD5CD0, "48 8B C4 57 48 83 EC 60 48 C7 40 C8 FE FF FF FF") ||
        !signature(0xD5CEC, "4C 63 C2 49 6B C0 38 48 8D B9 C8 01 00 00 48 03 F8 49 69 C0 D0 01 00 00") ||
        !signature(0xD613E, "49 8D B7 B8 07 00 00") ||                         // liste : écran+0x7B8
        !signature(0xD61B5, "41 B1 01 45 33 C0 48 8B D3 49 8B CF E8 3A 4F 00 00") ||  // 0xDB100(écran, ligne, n, vrai)
        !signature(0xD4E5F, "B0 01"))
        return false;
    g_retour_hl = rva<void>(0xD4E5F);
    return poser(0xD6030, reinterpret_cast<void *>(&menu_hl), reinterpret_cast<void **>(&g_menu_hl)) &&
           poser(0xD5CD0, reinterpret_cast<void *>(&empl_hl), reinterpret_cast<void **>(&g_empl_hl)) &&
           poser(0xD4A2D, reinterpret_cast<void *>(&corp_relais_hl), &g_suite_hl);
}

bool en_ligne() {
    if (!signature(0xA9BD0, "48 8B C4 44 88 40 18 55 41 54 41 55 41 56 41 57") ||
        !signature(0xA7290, "FF 90 A8 00 00 00 83 F8 0C 0F 87 66 03 00 00") ||
        !signature(0xA8CC0, "48 8B C4 55 41 56 41 57 48 8B EC 48 83 EC 60") ||
        !signature(0xA8CEE, "49 6B C6 38 48 8D B1 B8 01 00 00 48 03 F0 49 69 C6 D0 01 00 00") ||
        !signature(0xAA5CC, "49 8B 07 33 D2 49 8B CF FF 90 60 01 00") ||
        !signature(0xA6B72, "FF 90 18 01 00 00"))
        return false;
    g_retour_el = rva<void>(0xA7605);
    return poser(0xA9BD0, reinterpret_cast<void *>(&menu_el), reinterpret_cast<void **>(&g_menu_el)) &&
           poser(0xA8CC0, reinterpret_cast<void *>(&empl_el), reinterpret_cast<void **>(&g_empl_el)) &&
           poser(0xA7296, reinterpret_cast<void *>(&corp_relais_el), &g_suite_el);
}
}  // namespace

bool salon_init() {
    if (!communs()) return false;
    bool hl = hors_ligne(), el = en_ligne();
    corp_log("salon hors ligne : %s ; salon en ligne : %s", hl ? "oui" : "non", el ? "oui" : "non");
    return hl || el;
}
