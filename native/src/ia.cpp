// Réglages de chaque IA dans le salon (cahier des charges §4.2, PLAN G-09) : lignes « Niveau », « Économie »
// et « Combat » du menu d'un emplacement d'IA. Voir docs/natif.md.
//
//   Niveau    remplace la difficulté du joueur (joueur+0x308, lue par l'IA à sa création) : au-delà de
//             Légendaire (1), les courbes du jeu vont jusqu'à 2 (économie ×2,33, production ×2,4, dégâts
//             ×2,33, dégâts subis ×0,4).
//   Économie  multiplie les courbes EconMultiplier (ravitaillement) et DeathMatchMultiplier (vitesse de
//             production et de construction) de CETTE IA ;
//   Combat    multiplie DamageGivenMultiplier et divise DamageTakenMultiplier de cette IA.
// Chaque IA charge sa propre copie de aidifficultysettings.xml à sa création (0x14E220 → 0x150640) :
// tableau ia+0x80 (pointeur +8, nombre u16 +0x10), éléments de 0x70 octets, nom en +0, courbe en +0x40
// (points {entrée, sortie} en flottants : pointeur +0, nombre u16 +8).
#include "corp.h"

#include <stdio.h>
#include <string.h>

#include "MinHook.h"

namespace {
constexpr uintptr_t RVA_IA_CREER = 0x14E220;
constexpr int J_DIFFICULTE = 0x308;
constexpr int IA_REGLAGES = 0x80, kTailleReglage = 0x70, R_COURBE = 0x40;

const float kNiveaux[] = {-1.f, 1.33f, 1.67f, 2.f};
const wchar_t *const kNomsNiveaux[] = {L"d'origine", L"Légendaire +", L"Légendaire ++", L"Cauchemar"};
const float kFacteurs[] = {1.f, 1.25f, 1.5f, 2.f, 3.f, 0.5f, 0.75f};
const wchar_t *const kNomsFacteurs[] = {L"×1", L"×1,25", L"×1,5", L"×2", L"×3", L"×0,5", L"×0,75"};
constexpr int kNbNiveaux = 4, kNbFacteurs = 7;
const wchar_t *const kSections[kReglagesIa] = {L"niveau", L"economie", L"combat"};
const wchar_t *const kTitres[kReglagesIa] = {L"Niveau", L"Économie", L"Combat"};

SRWLOCK g_lock = SRWLOCK_INIT;
int g_valeur[kEmplacements][kReglagesIa];
int g_empl_de_joueur[16];  // numéro de joueur → emplacement du salon (-1 : aucun), rempli à la création

int nombre(int r) { return r == 0 ? kNbNiveaux : kNbFacteurs; }

int valeur(int e, int r) {
    AcquireSRWLockShared(&g_lock);
    int v = g_valeur[e][r];
    ReleaseSRWLockShared(&g_lock);
    return v >= 0 && v < nombre(r) ? v : 0;
}

// Nom d'un réglage : chaîne du jeu, en caractères larges ou étroits selon la classe ; on accepte les deux.
bool meme_nom(const uint8_t *reglage, const char *nom) {
    const void *p = champ<const void *>(const_cast<uint8_t *>(reglage), 0);
    unsigned n = champ<uint16_t>(const_cast<uint8_t *>(reglage), 8);
    size_t len = strlen(nom);
    if (!p || n != len) return false;
    auto *w = static_cast<const wchar_t *>(p);
    bool large = true;
    for (size_t i = 0; i < len && large; ++i) large = w[i] == wchar_t(nom[i]);
    return large || memcmp(p, nom, len) == 0;
}

int multiplier(uint8_t *ia, const char *nom, float facteur) {
    uint8_t *tab = champ<uint8_t *>(ia, IA_REGLAGES + 8);
    unsigned n = champ<uint16_t>(ia, IA_REGLAGES + 0x10);
    for (unsigned i = 0; tab && i < n && i < 256; ++i) {
        uint8_t *r = tab + i * kTailleReglage;
        if (!meme_nom(r, nom)) continue;
        float *pts = champ<float *>(r, R_COURBE);
        unsigned np = champ<uint16_t>(r, R_COURBE + 8);
        for (unsigned k = 0; pts && k < np && k < 64; ++k) pts[2 * k + 1] *= facteur;
        return int(np);
    }
    return -1;
}

using CreerIa = void *(*)(void *, int, void *, void *);
CreerIa g_creer_ia = nullptr;

void *creer_ia(void *ia, int joueur, void *a2, void *a3) {
    void *r = g_creer_ia(ia, joueur, a2, a3);
    int e = joueur >= 0 && joueur < 16 ? g_empl_de_joueur[joueur] : -1;
    if (e < 0) return r;
    float eco = kFacteurs[valeur(e, 1)], combat = kFacteurs[valeur(e, 2)];
    auto *p = static_cast<uint8_t *>(ia);
    if (eco != 1.f) {
        int a = multiplier(p, "EconMultiplier", eco), b = multiplier(p, "DeathMatchMultiplier", eco);
        corp_log("IA du joueur %d (emplacement %d) : économie ×%.2f (%d, %d points)", joueur, e + 1, eco, a, b);
    }
    if (combat != 1.f) {
        int a = multiplier(p, "DamageGivenMultiplier", combat), b = multiplier(p, "DamageTakenMultiplier", 1.f / combat);
        corp_log("IA du joueur %d (emplacement %d) : combat ×%.2f (%d, %d points)", joueur, e + 1, combat, a, b);
    }
    return r;
}
}  // namespace

bool ia_init() {
    for (int e = 0; e < kEmplacements; ++e)
        for (int r = 0; r < kReglagesIa; ++r) {
            wchar_t cle[32];
            swprintf(cle, 32, L"emplacement%d_%ls", e + 1, kSections[r]);
            g_valeur[e][r] = config_lire(L"ia", cle, 0);
        }
    for (int &v : g_empl_de_joueur) v = -1;
    if (!signature(RVA_IA_CREER, "48 89 4C 24 08 53 56 57 48 83 EC 60 48 C7 44 24 40 FE FF FF FF") ||
        !signature(0x14E390, "F3 0F 10 87 08 03 00 00") ||           // difficulté du joueur, lue à la création
        !signature(0x14E404, "E8 37 22 00 00") ||                     // chargement de aidifficultysettings.xml
        !signature(0x2EE0E5, "F3 0F 11 83 08 03 00 00"))              // joueur+0x308 = difficulté
        return false;
    void *cible = rva<void>(RVA_IA_CREER);
    return MH_CreateHook(cible, reinterpret_cast<void *>(&creer_ia), reinterpret_cast<void **>(&g_creer_ia)) == MH_OK &&
           MH_EnableHook(cible) == MH_OK;
}

void ia_joueur_cree(uint8_t *joueur, int id, int empl, bool est_ia) {
    if (id < 0 || id >= 16) return;
    g_empl_de_joueur[id] = est_ia ? empl : -1;
    if (!est_ia || empl < 0) return;
    float niveau = kNiveaux[valeur(empl, 0)];
    if (niveau < 0) return;
    corp_log("joueur %d (emplacement %d) : difficulté %.2f -> %.2f", id, empl + 1, champ<float>(joueur, J_DIFFICULTE), niveau);
    champ<float>(joueur, J_DIFFICULTE) = niveau;
}

void ia_texte(int empl, int reglage, wchar_t *out, size_t n) {
    int v = valeur(empl, reglage);
    swprintf(out, n, L"%ls : %ls", kTitres[reglage], reglage == 0 ? kNomsNiveaux[v] : kNomsFacteurs[v]);
}

void ia_suivant(int empl, int reglage) {
    if (empl < 0 || empl >= kEmplacements || reglage < 0 || reglage >= kReglagesIa) return;
    int v = (valeur(empl, reglage) + 1) % nombre(reglage);
    AcquireSRWLockExclusive(&g_lock);
    g_valeur[empl][reglage] = v;
    ReleaseSRWLockExclusive(&g_lock);
    wchar_t cle[32];
    swprintf(cle, 32, L"emplacement%d_%ls", empl + 1, kSections[reglage]);
    config_ecrire(L"ia", cle, v);
}
