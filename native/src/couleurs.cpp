// Couleurs des armées (cahier des charges §4.1, PLAN G-02) : chaque emplacement du salon peut prendre
// une des couleurs de SA faction (palette du jeu, playercolors.xml : UNSC 1-6, 14 ; Covenant 7-12, 14). La 13 (bordeaux)
// est celle du joueur des créatures et des rebelles : jamais proposée.
// Le choix est appliqué au lancement, en donnant au joueur l'indice de palette voulu, exactement comme le
// jeu le fait lui-même. Voir docs/natif.md pour les adresses.
#include "corp.h"

#include <stdio.h>
#include <string.h>

#include "MinHook.h"

namespace {
constexpr uintptr_t RVA_DB = 0x1519110, RVA_MONDE = 0x14FA250, RVA_CREER_JOUEURS = 0x381CF0;
constexpr uintptr_t OFF_PALETTE = 0xB578, OFF_AMI_ENNEMI = 0xB7F8, OFF_ATTRIBUTION = 0xB898;
constexpr int M_JOUEURS = 0x90, M_NB = 0x98, M_CATEGORIE = 0x588, M_COPIE = 0xB8, M_INDICE = 0x220;
constexpr int J_INDICE = 0x2A8, J_ID = 0x2AC, J_CIV = 0x2B8, J_EQUIPE = 0x2BC;
constexpr int kCouleurs = 16, kTailleEntree = 20;

const int kUnsc[kCouleursFaction] = {1, 2, 3, 4, 5, 6, 14};
const int kCov[kCouleursFaction] = {7, 8, 9, 10, 11, 12, 14};
const wchar_t *const kNomsUnsc[kCouleursFaction] = {L"Vert olive", L"Orange", L"Bleu acier", L"Rouge brique",
                                                    L"Anthracite", L"Sable", L"Gris"};
const wchar_t *const kNomsCov[kCouleursFaction] = {L"Violet", L"Cyan", L"Rouge", L"Vert sombre",
                                                   L"Or", L"Ivoire", L"Gris"};
Faction g_unsc{-1, kUnsc, kNomsUnsc}, g_cov{-1, kCov, kNomsCov};

SRWLOCK g_lock = SRWLOCK_INIT;
int g_choix[kEmplacements];
EmplacementSalon g_salon[kEmplacements];

// 13 arguments (lus jusqu'à [rsp+0x68] à l'entrée) : on en relaie 16, tels quels.
#define ARGS16 void *a0, void *a1, void *a2, void *a3, void *a4, void *a5, void *a6, void *a7, void *a8, void *a9, \
               void *a10, void *a11, void *a12, void *a13, void *a14, void *a15
#define VALS16 a0, a1, a2, a3, a4, a5, a6, a7, a8, a9, a10, a11, a12, a13, a14, a15
using CreerJoueurs = bool (*)(ARGS16);
CreerJoueurs g_original = nullptr;

uint8_t *entree_palette(int indice) { return rva(RVA_DB + OFF_PALETTE + indice * kTailleEntree); }

// La table d'attribution doit contenir les lignes UNSC et Covenant connues : elle donne aussi les numéros
// de civilisation. La couleur « ami/ennemi : moi » (66 127 255) confirme le format ARGB.
bool verifier_donnees(bool bavard) {
    static const int unsc[9] = {0, 1, 2, 3, 4, 5, 6, 13, 14}, cov[9] = {0, 7, 8, 9, 10, 11, 12, 13, 14};
    auto *attr = rva<int>(RVA_DB + OFF_ATTRIBUTION);
    for (int civ = 0; civ < 5; ++civ) {
        if (memcmp(attr + civ * 9, unsc, sizeof unsc) == 0) g_unsc.civ = civ;
        if (memcmp(attr + civ * 9, cov, sizeof cov) == 0) g_cov.civ = civ;
    }
    if (g_unsc.civ < 0 || g_cov.civ < 0) {
        if (bavard) corp_log("table d'attribution des couleurs introuvable");
        return false;
    }
    auto *moi = rva<uint32_t>(RVA_DB + OFF_AMI_ENNEMI);
    if ((moi[0] & 0xFFFFFF) != 0x427FFF) {
        corp_log("format des couleurs non reconnu (%08X)", moi[0]);
        return false;
    }
    corp_log("civilisations : UNSC = %d, Covenant = %d", g_unsc.civ, g_cov.civ);
    return true;
}

bool dans_faction(const Faction *f, int indice) {
    for (int i = 0; f && i < kCouleursFaction; ++i)
        if (f->indices[i] == indice) return true;
    return false;
}

struct Joueur { uint8_t *p; int id, civ, equipe; };

constexpr int kCouleurRebelles = 13;

// Comme le jeu (0x38304D) : indice du joueur, copie de l'entrée de palette dans le monde.
void appliquer_couleur(uint8_t *monde, uint8_t *joueur, int id, int indice) {
    champ<int>(joueur, J_INDICE) = indice;
    memcpy(monde + M_COPIE + id * kTailleEntree, entree_palette(indice), kTailleEntree);
    champ<uint8_t>(monde, M_INDICE + id) = uint8_t(indice);
}

// Associe les joueurs créés aux emplacements du salon : par équipe, dans l'ordre (emplacement croissant,
// numéro de joueur croissant). À défaut (équipes incohérentes), dans l'ordre global.
void associer(Joueur *j, int n, int *empl_de) {
    for (int i = 0; i < n; ++i) empl_de[i] = -1;
    bool ok = true;
    for (int e = 0; e < kEmplacements && ok; ++e) {
        if (!g_salon[e].occupe) continue;
        int rang = 0;
        for (int f = 0; f < e; ++f) rang += g_salon[f].occupe && g_salon[f].equipe == g_salon[e].equipe;
        int vu = 0, trouve = -1;
        for (int i = 0; i < n; ++i)
            if (j[i].equipe == g_salon[e].equipe && vu++ == rang) { trouve = i; break; }
        if (trouve < 0) ok = false;
        else empl_de[trouve] = e;
    }
    if (ok) return;
    corp_log("équipes du salon et de la partie différentes : association dans l'ordre des emplacements");
    int i = 0;
    for (int k = 0; k < n; ++k) empl_de[k] = -1;
    for (int e = 0; e < kEmplacements && i < n; ++e)
        if (g_salon[e].occupe) empl_de[i++] = e;
}

bool creer_joueurs(ARGS16) {
    bool ok = g_original(VALS16);
    if (!ok) return ok;
    auto *monde = *rva<uint8_t *>(RVA_MONDE);
    if (!monde || champ<int>(monde, M_CATEGORIE) != 0) return ok;  // campagne : couleurs du scénario

    Joueur j[16];
    int n = 0, total = champ<uint16_t>(monde, M_NB);
    auto **liste = champ<uint8_t **>(monde, M_JOUEURS);
    for (int i = 0; liste && i < total && n < 16; ++i) {
        uint8_t *p = liste[i];
        if (!p || champ<int>(p, J_ID) < 1) continue;  // Gaia (0) exclue
        j[n++] = {p, champ<int>(p, J_ID), champ<int>(p, J_CIV), champ<int>(p, J_EQUIPE)};
    }
    for (int a = 1; a < n; ++a)  // tri par numéro de joueur
        for (int b = a; b > 0 && j[b].id < j[b - 1].id; --b) { Joueur t = j[b]; j[b] = j[b - 1]; j[b - 1] = t; }

    AcquireSRWLockShared(&g_lock);
    int empl_de[16];
    associer(j, n, empl_de);
    // Deux joueurs n'ont jamais la même couleur, et personne n'a celle des rebelles (13) :
    // 0) joueurs hors salon (rebelles de la carte, etc.) : couleur du scénario, jamais modifiée, réservée ;
    // 1) couleurs choisies dans le salon (la première l'emporte en cas de doublon) ;
    // 2) joueurs « d'origine » : leur couleur par défaut si elle est libre, sinon la première libre de leur faction.
    bool prise[kCouleurs] = {};
    for (int i = 0; i < n; ++i) {
        int c = champ<int>(j[i].p, J_INDICE);
        if (empl_de[i] < 0 && c >= 0 && c < kCouleurs) prise[c] = true;
    }
    bool choisie[16] = {};
    for (int i = 0; i < n; ++i) {
        int e = empl_de[i], indice = e >= 0 ? g_choix[e] : -1;
        ia_joueur_cree(j[i].p, j[i].id, e, e >= 0 && g_salon[e].ia);
        const Faction *f = faction_de_civ(j[i].civ);
        choisie[i] = indice >= 0 && indice < kCouleurs && dans_faction(f, indice) && j[i].id < 9 && !prise[indice];
        corp_log("joueur %d (civ %d, équipe %d, palette %d) <- emplacement %d : %s", j[i].id, j[i].civ, j[i].equipe,
                 champ<int>(j[i].p, J_INDICE), e + 1, choisie[i] ? "couleur choisie" : "origine");
        if (!choisie[i]) continue;
        prise[indice] = true;
        appliquer_couleur(monde, j[i].p, j[i].id, indice);
    }
    for (int i = 0; i < n; ++i) {
        if (choisie[i] || j[i].id >= 9 || empl_de[i] < 0) continue;  // hors salon : couleur d'origine
        const Faction *f = faction_de_civ(j[i].civ);
        int actuel = champ<int>(j[i].p, J_INDICE);
        bool libre = actuel >= 0 && actuel < kCouleurs && !prise[actuel] && actuel != kCouleurRebelles;
        int indice = libre ? actuel : -1;
        for (int k = 0; f && indice < 0 && k < kCouleursFaction; ++k)
            if (!prise[f->indices[k]]) indice = f->indices[k];
        if (indice < 0) continue;  // plus de couleur libre dans la faction : on laisse celle du jeu
        prise[indice] = true;
        if (indice != actuel) {
            corp_log("joueur %d : couleur %d déjà prise ou réservée -> %d", j[i].id, actuel, indice);
            appliquer_couleur(monde, j[i].p, j[i].id, indice);
        }
    }
    ReleaseSRWLockShared(&g_lock);
    return ok;
}
}  // namespace

bool couleurs_init() {
    for (int e = 0; e < kEmplacements; ++e) {
        wchar_t cle[24];
        swprintf(cle, 24, L"emplacement%d", e + 1);
        g_choix[e] = config_lire(L"couleurs", cle, -1);
    }
    if (!signature(RVA_CREER_JOUEURS, "48 8B C4 55 56 57 41 54 41 55 41 56 41 57 48 8D A8 A8 FD FF FF") ||
        !signature(0x382F8E, "48 8B 1D BB 72 17 01") ||        // mov rbx, [monde]
        !signature(0x383068, "48 8D 05 A1 60 19 01") ||        // lea rax, [base de données]
        !signature(0x38304D, "41 89 82 A8 02 00 00"))          // mov [joueur + 0x2A8], eax
        return false;
    bool donnees = false;  // données chargées au démarrage du jeu : on attend
    for (int essai = 0; essai < 600 && !donnees; ++essai) {
        donnees = verifier_donnees(essai == 599);
        if (!donnees) Sleep(500);
    }
    if (!donnees) return false;
    MH_STATUS st = MH_Initialize();
    void *cible = rva<void>(RVA_CREER_JOUEURS);
    return (st == MH_OK || st == MH_ERROR_ALREADY_INITIALIZED) &&
           MH_CreateHook(cible, reinterpret_cast<void *>(&creer_joueurs), reinterpret_cast<void **>(&g_original)) == MH_OK &&
           MH_EnableHook(cible) == MH_OK;
}

const Faction *faction_de_civ(int civ) {
    if (civ >= 0 && civ == g_unsc.civ) return &g_unsc;
    if (civ >= 0 && civ == g_cov.civ) return &g_cov;
    return nullptr;
}

int choix_emplacement(int empl) {
    if (empl < 0 || empl >= kEmplacements) return -1;
    AcquireSRWLockShared(&g_lock);
    int v = g_choix[empl];
    ReleaseSRWLockShared(&g_lock);
    return v;
}

void definir_choix(int empl, int indice) {
    if (empl < 0 || empl >= kEmplacements) return;
    AcquireSRWLockExclusive(&g_lock);
    g_choix[empl] = indice;
    ReleaseSRWLockExclusive(&g_lock);
    wchar_t cle[24];
    swprintf(cle, 24, L"emplacement%d", empl + 1);
    config_ecrire(L"couleurs", cle, indice);
}

uint32_t couleur_interface(int indice) {
    if (indice < 0 || indice >= kCouleurs) return 0xFFFFFF;
    return reinterpret_cast<uint32_t *>(entree_palette(indice))[4] & 0xFFFFFF;
}

void noter_emplacement(int empl, const EmplacementSalon &e) {
    if (empl < 0 || empl >= kEmplacements) return;
    AcquireSRWLockExclusive(&g_lock);
    g_salon[empl] = e;
    ReleaseSRWLockExclusive(&g_lock);
}
