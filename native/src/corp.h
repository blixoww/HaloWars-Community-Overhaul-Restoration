// HALO WARS — Community Overhaul & Restoration Project : partie native (PLAN N-01, G-02, U-01).
#pragma once
#include <windows.h>
#include <stdint.h>

void corp_log(const char *fmt, ...);
uintptr_t game_base();

// --- couleurs (game.cpp) ---
constexpr int kMaxJoueurs = 8;
struct Couleur {
    bool active = false;  // false = couleur d'origine
    uint8_t r = 0, g = 0, b = 0;
};
void game_charger();                      // lit les choix enregistrés
bool game_init();                         // vérifie l'exe et pose le crochet ; false = fonctions désactivées
const char *game_etat();                  // texte d'état pour le panneau
Couleur couleur_joueur(int joueur);        // joueur 1..8
void definir_couleur(int joueur, Couleur c);  // enregistre et applique tout de suite si une partie est en cours
struct InfoJoueur { int id, civ, equipe, indice; };
int joueurs_partie(InfoJoueur *out, int max);  // joueurs de la dernière partie lancée (0 si aucune)

// --- réglages (main.cpp) ---
void config_lire_couleurs(Couleur *c);    // c[1..8]
void config_ecrire_couleur(int joueur, const Couleur &c);
int config_touche();

// --- panneau (overlay.cpp) ---
bool overlay_init();
