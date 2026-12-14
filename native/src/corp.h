// HALO WARS — Community Overhaul & Restoration Project : partie native (PLAN N-01, G-02, U-01).
#pragma once
#include <windows.h>
#include <stdint.h>

void corp_log(const char *fmt, ...);
uintptr_t game_base();

template <class T = uint8_t> inline T *rva(uintptr_t off) { return reinterpret_cast<T *>(game_base() + off); }
template <class T> inline T &champ(void *obj, uintptr_t off) { return *reinterpret_cast<T *>(static_cast<uint8_t *>(obj) + off); }
inline void *vfunc(void *obj, uintptr_t off) { return (*reinterpret_cast<void ***>(obj))[off / 8]; }

// Vérifie des octets du jeu ("48 8B ..."). false + journal si différent (version du jeu non reconnue).
bool signature(uintptr_t off, const char *octets);

// --- couleurs (couleurs.cpp) ---
constexpr int kEmplacements = 6;            // salon d'escarmouche : 2 équipes × 3
constexpr int kCouleursFaction = 7;
struct Faction { int civ; const int *indices; const wchar_t *const *noms; };
bool couleurs_init();                       // vérifie les données, pose le crochet de création des joueurs
const Faction *faction_de_civ(int civ);     // nullptr si inconnue ou aléatoire
int choix_emplacement(int empl);            // indice de palette choisi, -1 = origine
void definir_choix(int empl, int indice);
uint32_t couleur_interface(int indice);     // 0xRRGGBB (couleur « interface » de la palette)
struct EmplacementSalon { bool occupe; int equipe; int civ; bool ia; };
void noter_emplacement(int empl, const EmplacementSalon &e);  // mémorisé pour le lancement de la partie

// --- réglages de chaque IA (ia.cpp) ---
constexpr int kReglagesIa = 3;              // 0 niveau, 1 économie, 2 combat
bool ia_init();                             // crochet de création des IA (après couleurs_init)
void ia_joueur_cree(uint8_t *joueur, int id, int empl, bool est_ia);  // appelé à la création des joueurs
void ia_texte(int empl, int reglage, wchar_t *out, size_t n);         // « Niveau : Cauchemar »…
void ia_suivant(int empl, int reglage);     // valeur suivante (validation de la ligne)

// --- salon (salon.cpp) ---
bool salon_init();

// --- réglages (main.cpp) ---
int config_lire(const wchar_t *section, const wchar_t *cle, int defaut);
void config_ecrire(const wchar_t *section, const wchar_t *cle, int valeur);
