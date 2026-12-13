// Couleurs des armées choisies en jeu (cahier des charges §4.1, PLAN G-02).
//
// Rétro-ingénierie de xgameFinal.exe (Steam, horodatage PE 0x592EFDFA), voir docs/natif.md :
//   base + 0x1519110  base de données (BDatabase)
//     +0xB578  palette [2 catégories : 0 escarmouche, 1 campagne][16 couleurs][5 DWORD]
//     +0xB7F8  couleurs ami/ennemi [moi, allié, neutre, ennemi][catégorie]
//     +0xB898  attribution [civilisation][9 emplacements] -> indice de palette
//   base + 0x14FA250  pointeur vers le monde : +0x90 joueurs, +0x98 nombre (u16), +0x588 catégorie,
//                     +0xB8 copie de la couleur de chaque joueur (5 DWORD, par numéro de joueur)
//   joueur : +0x2A8 indice de palette, +0x2AC numéro, +0x2B8 civilisation, +0x2BC équipe
//   base + 0x381CF0  création des joueurs d'une partie (5 arguments, renvoie un booléen) : on la
//                     prolonge pour donner à chaque joueur la couleur choisie.
// Chaque adresse est vérifiée (octets de code, données connues) avant usage : si le jeu a été mis
// à jour et que rien ne correspond, la fonction se désactive sans rien toucher.
#include "corp.h"

#include <string.h>

#include "MinHook.h"

namespace {
constexpr uintptr_t RVA_DB = 0x1519110, RVA_MONDE = 0x14FA250, RVA_CREER_JOUEURS = 0x381CF0;
constexpr uintptr_t OFF_PALETTE = 0xB578, OFF_AMI_ENNEMI = 0xB7F8, OFF_ATTRIBUTION = 0xB898;
constexpr int M_JOUEURS = 0x90, M_NB = 0x98, M_CATEGORIE = 0x588, M_COPIE = 0xB8;
constexpr int J_INDICE = 0x2A8, J_ID = 0x2AC, J_CIV = 0x2B8, J_EQUIPE = 0x2BC;
constexpr int kCouleurs = 16, kTailleEntree = 20;

struct Signature { uintptr_t rva; const char *octets; };
// Octets attendus aux endroits utilisés (début de la fonction, lectures du monde et de la palette).
const Signature kSignatures[] = {
    {0x381CF0, "48 8B C4 55 56 57 41 54 41 55 41 56 41 57 48 8D A8 A8 FD FF FF"},
    {0x382F8E, "48 8B 1D BB 72 17 01"},        // mov rbx, [monde]
    {0x383068, "48 8D 05 A1 60 19 01"},        // lea rax, [base de données]
    {0x38304D, "41 89 82 A8 02 00 00"},        // mov [joueur + 0x2A8], eax
};

SRWLOCK g_lock = SRWLOCK_INIT;
Couleur g_choix[kMaxJoueurs + 1];
bool g_actif = false;
const char *g_etat = "non initialisé";
uint8_t g_sauvegarde[2 * kCouleurs * kTailleEntree];
bool g_sauvegarde_prise = false;
int g_pos_objets = 0, g_pos_cadavre = 1;
bool g_argb = true;
InfoJoueur g_partie[kMaxJoueurs + 1];
int g_nb_partie = 0;

using CreerJoueurs = bool (*)(void *, void *, void *, void *, void *);
CreerJoueurs g_original = nullptr;

uint8_t *db() { return reinterpret_cast<uint8_t *>(game_base() + RVA_DB); }
uint8_t *entree_palette(int cat, int indice) {
    return db() + OFF_PALETTE + (cat * kCouleurs + indice) * kTailleEntree;
}

bool verifier_code() {
    auto *base = reinterpret_cast<const uint8_t *>(game_base());
    for (const auto &s : kSignatures) {
        const char *p = s.octets;
        for (uintptr_t i = 0; *p; ++i) {
            unsigned v = strtoul(p, const_cast<char **>(&p), 16);
            if (base[s.rva + i] != v) {
                corp_log("signature différente en 0x%llx+%llu : version du jeu non reconnue",
                         (unsigned long long)s.rva, (unsigned long long)i);
                return false;
            }
        }
    }
    return true;
}

// Données : la table d'attribution doit contenir les lignes UNSC et Covenant de playercolors.xml,
// et la couleur « ami/ennemi : moi » (66 127 255 / cadavre 0 40 105) donne l'ordre des octets.
bool verifier_donnees(bool bavard) {
    static const int unsc[9] = {0, 1, 2, 3, 4, 5, 6, 13, 14}, cov[9] = {0, 7, 8, 9, 10, 11, 12, 13, 14};
    auto *attr = reinterpret_cast<const int *>(db() + OFF_ATTRIBUTION);
    bool vu_unsc = false, vu_cov = false;
    for (int civ = 0; civ < 5; ++civ) {
        vu_unsc |= memcmp(attr + civ * 9, unsc, sizeof unsc) == 0;
        vu_cov |= memcmp(attr + civ * 9, cov, sizeof cov) == 0;
    }
    if (!vu_unsc || !vu_cov) {
        if (bavard) corp_log("table d'attribution des couleurs introuvable (données pas encore chargées ?)");
        return false;
    }
    auto *moi = reinterpret_cast<const uint32_t *>(db() + OFF_AMI_ENNEMI);
    int obj = -1, cad = -1;
    for (int i = 0; i < 5; ++i) {
        uint32_t v = moi[i] & 0xFFFFFF;
        if (v == 0x427FFF || v == 0xFF7F42) { obj = i; g_argb = v == 0x427FFF; }
        if (v == 0x002869 || v == 0x692800) cad = i;
    }
    if (obj < 0 || cad < 0) {
        corp_log("format des couleurs non reconnu (%08X %08X %08X %08X %08X)", moi[0], moi[1], moi[2], moi[3], moi[4]);
        return false;
    }
    g_pos_objets = obj;
    g_pos_cadavre = cad;
    corp_log("palette : objets en %d, cadavre en %d, ordre %s", obj, cad, g_argb ? "ARGB" : "ABGR");
    return true;
}

uint32_t pack(const uint32_t ancien, uint8_t r, uint8_t g, uint8_t b) {
    uint32_t rgb = g_argb ? (r << 16 | g << 8 | b) : (b << 16 | g << 8 | r);
    return (ancien & 0xFF000000u) | rgb;
}

void ecrire_entree(uint32_t *e, const Couleur &c) {
    for (int i = 0; i < 5; ++i)
        e[i] = i == g_pos_cadavre ? pack(e[i], c.r * 2 / 5, c.g * 2 / 5, c.b * 2 / 5) : pack(e[i], c.r, c.g, c.b);
}

// Applique les choix aux joueurs de la partie en cours (sous g_lock).
void appliquer(uint8_t *monde) {
    for (int i = 0; i < g_nb_partie; ++i) {
        const InfoJoueur &j = g_partie[i];
        if (j.id < 1 || j.id > kMaxJoueurs || j.indice < 0 || j.indice >= kCouleurs) continue;
        const Couleur &c = g_choix[j.id];
        uint32_t *pal = reinterpret_cast<uint32_t *>(entree_palette(0, j.indice));
        if (c.active) ecrire_entree(pal, c);
        else memcpy(pal, g_sauvegarde + j.indice * kTailleEntree, kTailleEntree);
        if (monde) memcpy(monde + M_COPIE + j.id * kTailleEntree, pal, kTailleEntree);
    }
}

bool creer_joueurs(void *a, void *b, void *c, void *d, void *e) {
    AcquireSRWLockExclusive(&g_lock);
    if (!g_sauvegarde_prise) {
        memcpy(g_sauvegarde, entree_palette(0, 0), sizeof g_sauvegarde);
        g_sauvegarde_prise = true;
    } else {
        memcpy(entree_palette(0, 0), g_sauvegarde, sizeof g_sauvegarde);  // couleurs d'origine
    }
    g_nb_partie = 0;
    ReleaseSRWLockExclusive(&g_lock);

    bool ok = g_original(a, b, c, d, e);
    if (!ok) return ok;

    auto *monde = *reinterpret_cast<uint8_t **>(game_base() + RVA_MONDE);
    if (!monde) return ok;
    int cat = *reinterpret_cast<int *>(monde + M_CATEGORIE);
    if (cat != 0) {
        corp_log("partie de campagne (catégorie %d) : couleurs laissées au scénario", cat);
        return ok;
    }
    AcquireSRWLockExclusive(&g_lock);
    int n = *reinterpret_cast<uint16_t *>(monde + M_NB);
    auto **joueurs = *reinterpret_cast<uint8_t ***>(monde + M_JOUEURS);
    for (int i = 0; i < n && g_nb_partie < kMaxJoueurs + 1; ++i) {
        uint8_t *p = joueurs ? joueurs[i] : nullptr;
        if (!p) continue;
        InfoJoueur j{*reinterpret_cast<int *>(p + J_ID), *reinterpret_cast<int *>(p + J_CIV),
                     *reinterpret_cast<int *>(p + J_EQUIPE), *reinterpret_cast<int *>(p + J_INDICE)};
        g_partie[g_nb_partie++] = j;
        Couleur ch = (j.id >= 1 && j.id <= kMaxJoueurs) ? g_choix[j.id] : Couleur{};
        corp_log("joueur %d : civ %d, équipe %d, palette %d -> %s", j.id, j.civ, j.equipe, j.indice,
                 ch.active ? "couleur choisie" : "origine");
    }
    appliquer(monde);
    ReleaseSRWLockExclusive(&g_lock);
    return ok;
}
}  // namespace

void game_charger() { config_lire_couleurs(g_choix); }

bool game_init() {
    if (!verifier_code()) {
        g_etat = "version du jeu non reconnue : couleurs en jeu désactivées";
        return false;
    }
    // Les données (playercolors.xml) sont chargées au démarrage du jeu : on attend qu'elles le soient.
    bool donnees = false;
    for (int essai = 0; essai < 600 && !donnees; ++essai) {
        donnees = verifier_donnees(essai == 599);
        if (!donnees) Sleep(500);
    }
    if (!donnees) {
        g_etat = "données de couleur introuvables : couleurs en jeu désactivées";
        return false;
    }
    MH_STATUS st = MH_Initialize();
    if ((st != MH_OK && st != MH_ERROR_ALREADY_INITIALIZED) ||
        MH_CreateHook(reinterpret_cast<void *>(game_base() + RVA_CREER_JOUEURS), reinterpret_cast<void *>(&creer_joueurs),
                      reinterpret_cast<void **>(&g_original)) != MH_OK ||
        MH_EnableHook(reinterpret_cast<void *>(game_base() + RVA_CREER_JOUEURS)) != MH_OK) {
        g_etat = "interception impossible : couleurs en jeu désactivées";
        return false;
    }
    g_actif = true;
    g_etat = "actives";
    return true;
}

const char *game_etat() { return g_etat; }

Couleur couleur_joueur(int joueur) {
    AcquireSRWLockShared(&g_lock);
    Couleur c = g_choix[joueur];
    ReleaseSRWLockShared(&g_lock);
    return c;
}

void definir_couleur(int joueur, Couleur c) {
    if (joueur < 1 || joueur > kMaxJoueurs) return;
    AcquireSRWLockExclusive(&g_lock);
    g_choix[joueur] = c;
    // Partie en cours : la palette globale est lue à chaque image, le changement se voit tout de suite.
    if (g_actif && g_sauvegarde_prise && g_nb_partie) appliquer(nullptr);
    ReleaseSRWLockExclusive(&g_lock);
    config_ecrire_couleur(joueur, c);
}

int joueurs_partie(InfoJoueur *out, int max) {
    AcquireSRWLockShared(&g_lock);
    int n = g_nb_partie < max ? g_nb_partie : max;
    memcpy(out, g_partie, n * sizeof(InfoJoueur));
    ReleaseSRWLockShared(&g_lock);
    return n;
}
