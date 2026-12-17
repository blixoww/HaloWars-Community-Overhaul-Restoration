"""Lecteur MCC indépendant. Les flux sont décodés sur place, sans export audio."""
from dataclasses import dataclass
from pathlib import Path
import math

from audio_inventory import fsb_names
from .install import _steam_roots

# Les titres non identifiés sont affichés sous leur nom interne. Ne jamais supposer
# qu'un numéro de sous-piste est stable entre versions de la collection.
SELECTION = {
    "halo3": ("Halo 3", {
        "unforgotten": "Unforgotten", "new_dreamy": "New Dreamy", "credits_music": "Générique",
    }),
    "halo3odst": ("Halo 3 ODST", {
        "bia_nl": "BIA", "5_full_nl": "5 Full", "flowy_full_nl": "Flowy",
        "t&r_overture_nl": "T&R Overture", "bia_wwchoir_nl": "BIA • chœur",
        "rain4_mart_nl": "Rain 4", "02mart_nl": "02 Mart", "rain5_08mart_nl": "Rain 5",
        "rain6_09mart_nl": "Rain 6", "originalrain_nl": "Original Rain", "variation1a_nl": "Variation 1A",
    }),
    "haloreach": ("Halo Reach", {
        "m05_prologue_music": "Prologue", "010ld_winter_music_fr3": "Winter",
        "m20_halsey_music_fr3": "Halsey", "m52_reflection_music_fr0": "Reflection",
        "m60_tramride1_music": "Tram", "m70_credits_music": "Générique",
    }),
}


@dataclass(frozen=True)
class Piste:
    jeu: str
    nom: str
    banque: Path
    index: int
    identifiant: str


def dossier():
    return next((p for r in _steam_roots()
                 if (p := r / "steamapps/common/Halo The Master Chief Collection").is_dir()), None)


def catalogue(root):
    pistes = []
    erreurs = []
    if root:
        for folder, (jeu, choix) in SELECTION.items():
            path = root / folder / "fmod/pc/sfx.fsb"
            if not path.is_file():
                continue
            try:
                with path.open("rb") as f:
                    names = list(fsb_names(f, path.stat().st_size))
                for key, title in choix.items():
                    if names.count(key) == 1:
                        pistes.append(Piste(jeu, title, path, names.index(key) + 1, key))
            except (OSError, ValueError) as err:
                erreurs.append(f"{jeu} — {err}")
    return pistes, erreurs


def ouvrir(piste):
    import pyvgmstream as vg
    return vg.open_stream(str(piste.banque), subsong=piste.index,
                          config=vg.DecodeConfig(ignore_loop=True, sample_format=vg.SampleFormat.PCM16))


def blocs(stream, volume, stop, pause, position):
    """Limiter le travail en mémoire à un bloc PCM, avec fondus de 2 s aux extrémités."""
    import numpy as np
    if stream.channels != 2 or not 8000 <= stream.sample_rate <= 96000:
        raise ValueError("Format audio incompatible")
    rate = stream.sample_rate
    n = 0
    while not stop.is_set():
        if pause.is_set():
            stop.wait(.065)
            continue
        data = stream.read_pcm16(4096)
        if not data:
            break
        samples = np.frombuffer(data, dtype="<i2").reshape(-1, 2)
        t = (np.arange(len(samples)) + n) / rate
        mix = np.clip(np.minimum(t, stream.duration_seconds - t) / 2, 0, 1)
        mix *= min(1., max(0., volume()))
        if n // rate != (n + len(samples)) // rate:
            position((n + len(samples)) // rate, int(stream.duration_seconds))
        n += len(samples)
        yield (samples * mix[:, None]).astype("<i2").tobytes()


def jouer(piste, volume, stop, pause, position):
    import sounddevice as sd
    with ouvrir(piste) as stream:
        with sd.RawOutputStream(samplerate=stream.sample_rate, channels=2, dtype="int16",
                                blocksize=4096, latency="high") as sink:
            for bloc in blocs(stream, volume, stop, pause, position):
                sink.write(bloc)


def verifier(log):
    """Diagnostic sans sortie sur les haut-parleurs ni création de piste sur disque."""
    import sounddevice
    import numpy as np
    pistes, erreurs = catalogue(dossier())
    for message in erreurs:
        log(message)
    duree = 0
    for piste in pistes:
        with ouvrir(piste) as stream:
            if stream.channels != 2 or not math.isfinite(stream.duration_seconds):
                raise ValueError(piste.identifiant)
            peak = 0
            for fraction in (.12, .48, .82):
                stream.seek_seconds(stream.duration_seconds * fraction)
                block = stream.read_pcm16(24000)
                peak = max(peak, abs(np.frombuffer(block, dtype="<i2").astype(np.int32)).max())
            if not peak:
                raise ValueError(f"{piste.identifiant} sans signal")
            log(f"{piste.jeu} — {piste.identifiant} ({stream.duration_seconds:.1f} s, crête {peak})")
            duree += stream.duration_seconds
    log(f"{len(pistes)} pistes, {int(duree)} secondes, PortAudio {sounddevice.get_portaudio_version()[0]}")
    return 0 if pistes and not erreurs else 1
