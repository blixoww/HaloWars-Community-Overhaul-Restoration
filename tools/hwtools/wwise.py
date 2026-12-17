"""Musique intégrée à Halo Wars DE. Aucun média n'est livré avec le mod."""
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import shutil
import struct

from . import musique

PACK = Path("sound/wwise_2013/GeneratedSoundBanks/Windows/Sounds.pck")
HIRC = "a8a454aadd2e432af3d467f5e9be24294e691f3c531a929c5ed904006276f537"
ORIGINAUX = "72ad2774ac7f647c0232ab15ffaad6efae8e9441798b635693bdb5e8a16ce125"
RATE = 48000
PROGRAMME = {
    "standard": ("originalrain_nl", "rain4_mart_nl", "unforgotten", "rain5_08mart_nl", "02mart_nl",
                 "m05_prologue_music", "rain6_09mart_nl", "new_dreamy", "010ld_winter_music_fr3", "m20_halsey_music_fr3"),
    "battle_a": ("bia_nl", "bia_wwchoir_nl"),
    "battle_b": ("5_full_nl", "flowy_full_nl", "m60_tramride1_music"),
    "battle_c": ("variation1a_nl", "t&r_overture_nl", "m52_reflection_music_fr0"),
}


@dataclass(frozen=True)
class Segment:
    etat: str
    ids: tuple
    positions: tuple
    frames: int


def verifier(ok, raison):
    if not ok:
        raise ValueError(f"Musique intégrée • {raison}")


def identifiant(nom):
    valeur = 2166136261
    for octet in nom.lower().encode("ascii"):
        valeur = ((valeur * 16777619) & 0xffffffff) ^ octet
    return valeur


def entier(data, pos):
    return struct.unpack_from("<I", data, pos)[0]


def lire(f, debut, taille):
    f.seek(debut)
    data = f.read(taille)
    verifier(len(data) == taille, "lecture incomplète")
    return data


def index(f):
    fin = f.seek(0, 2)
    sig, taille, version, langues, banques, medias, ext = struct.unpack("<4s6I", lire(f, 0, 28))
    verifier(sig == b"AKPK" and version == 1 and ext == 4 and taille == 20+langues+banques+medias+ext
             and taille < min(fin-8, 16*1024**2), "index AKPK incompatible")
    pos = 28+langues
    tables = []
    for n in (banques, medias):
        data = lire(f, pos, n)
        verifier(n >= 4 and 4+20*entier(data, 0) == n, "table AKPK invalide")
        table = {}
        for cle, bloc, longueur, secteur, langue in struct.iter_unpack("<5I", data[4:]):
            offset = secteur*bloc
            verifier(8+taille <= offset and offset+longueur <= fin, "entrée hors limites")
            if langue == 0:
                verifier(cle not in table, "identifiant ambigu")
                table[cle] = (offset, longueur)
        tables.append(table)
        pos += n
    return tables


def objets(f, banques):
    """Décoder uniquement la hiérarchie musicale 113 vérifiée sur l'édition Steam."""
    banque = banques.get(identifiant("music"))
    verifier(banque and banque[1] == 35016, "music.bnk incompatible")
    raw = lire(f, *banque)
    data = raw[40:]
    verifier(raw[:4] == b"BKHD" and entier(raw,8) == 113 and raw[32:36] == b"HIRC"
             and hashlib.sha256(data).hexdigest() == HIRC, "version de la banque musicale inconnue")
    result = {}
    pos = 4
    for _ in range(entier(data,0)):
        genre, longueur, cle = struct.unpack_from("<BII", data, pos)
        result[cle] = (genre, data[pos+9:pos+5+longueur])
        pos += 5+longueur
    return result


def analyser(f, verifier_source=True):
    banques, medias = index(f)
    h = objets(f, banques)

    def action(nom):
        evt = h[identifiant(nom)][1]
        return h[entier(evt, 4)][1]

    # Événement -> action -> arbre des états -> listes -> segments -> pistes -> médias.
    racine = entier(action("play_in_game"), 2)
    switch = h[racine][1]
    result = []
    utilises = set()
    for etat in PROGRAMME:
        code = action("set_state_" + etat)[-4:]
        parent = entier(switch, switch.rindex(code)+4)
        listes = {k for k,(t,x) in h.items() if t == 13 and entier(x,8) == parent} or {parent}
        paires = set()
        for k,(t,x) in h.items():
            if t != 10 or entier(x,8) not in listes:
                continue
            ids = tuple(sorted(entier(y,10) for typ,y in h.values() if typ == 11 and entier(y,78) == k))
            if ids in paires:
                continue
            verifier(len(set(ids)) == len(ids) == 2 and not utilises.intersection(ids), "paire Wwise ambiguë")
            paires.add(ids)
            utilises.update(ids)
            (a,n),(b,m) = (medias[q] for q in ids)
            verifier(n == m and n > 64 and n%4 == 0, "durée Wwise incompatible")
            for offset in (a,b):
                hdr = lire(f, offset, 64)
                verifier(hdr[:4] == b"RIFF" and entier(hdr,4) == n-8 and hdr[8:16] == b"WAVEfmt "
                         and struct.unpack_from("<HHIIHH",hdr,20) == (65534,2,RATE,192000,4,16)
                         and hdr[56:60] == b"data" and entier(hdr,60) == n-64, "format PCM incompatible")
            result.append(Segment(etat, ids, (a+64,b+64), (n-64)//4))
    verifier(len(utilises) == 68, "nombre de pistes inattendu")
    if verifier_source:
        digest = hashlib.sha256()
        for cle in sorted(utilises):
            digest.update(lire(f, *medias[cle]))
        verifier(digest.hexdigest() == ORIGINAUX, "les pistes de Halo Wars ont déjà été modifiées")
    return result


def selection(racine=None):
    catalogue, erreurs = musique.catalogue(racine or musique.dossier())
    pistes = {p.identifiant:p for p in catalogue}
    calme = [pistes[k] for k in PROGRAMME["standard"] if k in pistes]
    combat = [pistes[k] for k in PROGRAMME["battle_a"]+PROGRAMME["battle_b"]+PROGRAMME["battle_c"] if k in pistes]
    verifier(calme and combat, "installer ODST ou Reach dans MCC, ou choisir sa racine. " + " ".join(erreurs))
    return {etat: [pistes[k] for k in ordre if k in pistes] or combat for etat,ordre in PROGRAMME.items()}


def extrait(piste, debut, frames):
    import numpy as np
    with musique.ouvrir(piste) as flux:
        verifier(flux.sample_rate == RATE and flux.channels == 2, f"format incompatible pour {piste.nom}")
        total = int(flux.duration_seconds*RATE)
        verifier(total >= 4*RATE, "piste trop courte")
        pos = int(max(0,total-frames)*debut)
        if pos:
            flux.seek_seconds(pos/RATE)
        restant = min(frames, total-pos)
        blocs = []
        while restant:
            pcm = flux.read_pcm16(min(restant, 65536))
            if not pcm:
                break
            blocs.append(pcm)
            restant -= len(pcm)//4
    signal = np.frombuffer(b"".join(blocs), dtype="<i2").reshape(-1,2).astype(np.float32)
    verifier(len(signal) > RATE and np.max(np.abs(signal)) > 0, "extrait silencieux ou incomplet")
    return signal


def composer(segment, pistes, numero):
    """Garder la durée exacte des clips, y compris les amorces et sorties des segments."""
    import numpy as np
    n = segment.frames
    calme = segment.etat == "standard"
    sortie = np.zeros((n,2), dtype=np.float32)
    curseur = 0
    noms = []
    while curseur < n:
        piste = pistes[(numero+len(noms)) % len(pistes)]
        fondu = min(RATE*2, curseur//3)
        manque = n-curseur+fondu
        # Décaler les extraits de combat pour éviter la répétition de l'introduction.
        fraction = 0 if calme else (.13 + numero*.237) % .91
        clip = extrait(piste, fraction, max(manque, 2*RATE))
        clip = clip[:manque]
        noms.append(piste.nom)
        if fondu:
            gain = np.linspace(0,1,fondu,dtype=np.float32)[:,None]
            sortie[curseur-fondu:curseur] *= 1-gain
            clip[:fondu] *= gain
        sortie[curseur-fondu:curseur-fondu+len(clip)] += clip
        curseur += len(clip)-fondu
        if n-curseur < RATE//10:
            break
    bord = min(n//8, RATE if calme else RATE//10)
    rampe = np.linspace(0,1,bord,dtype=np.float32)[:,None]
    sortie[:bord] *= rampe
    sortie[curseur-bord:curseur] *= rampe[::-1]
    # Les deux couches Wwise peuvent se superposer. Garder de la marge même à gain unitaire.
    gain = min(3., 15600/max(1.,float(np.max(np.abs(sortie)))), 3200/max(1.,float(sortie.std())))
    sortie *= gain
    return sortie.astype("<i2").tobytes(), noms


def construire(original, destination, playlists, log):
    """Écrire exclusivement dans une nouvelle copie et vérifier chaque plage modifiée."""
    from collections import Counter
    with original.open("rb") as f:
        segments = analyser(f)
    compte = Counter()
    controles = {}
    with original.open("rb") as src, destination.open("xb") as dst:
        shutil.copyfileobj(src, dst, 4*1024**2)
    with destination.open("r+b") as dst:
        for i,s in enumerate(segments, 1):
            audio, noms = composer(s, playlists[s.etat], compte[s.etat])
            compte[s.etat] += 1
            verifier(len(audio) == 4*s.frames, "taille de segment incorrecte")
            for offset in s.positions:
                dst.seek(offset)
                dst.write(audio)
                controles[offset] = (len(audio), hashlib.sha256(audio).digest())
            log(f"  Wwise {i}/{len(segments)} • {s.etat} • {', '.join(noms)}")
        dst.flush()
        os.fsync(dst.fileno())
        verifier(analyser(dst, False) == segments, "index ou structure modifiés")
        for offset,(taille,empreinte) in controles.items():
            verifier(hashlib.sha256(lire(dst,offset,taille)).digest() == empreinte, "échec de relecture PCM")
    return segments
