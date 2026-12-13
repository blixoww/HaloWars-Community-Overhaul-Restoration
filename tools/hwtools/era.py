"""Lecture des archives .era de Halo Wars: Definitive Edition.

Portage Python du format documenté par KSoft.Phoenix (KornnerStudios, licence MIT) :
  - chiffrement : PhxTEA (Security/Cryptography/PhxTEA.cs), blocs de 64 octets, gros-boutiste ;
  - conteneur   : ECF (Resource/ECF/EcfHeader.cs, EcfChunk.cs) + entrées ERA (Resource/ERA/*.cs).
Le déchiffrement est vectorisé avec numpy : chaque bloc de 64 octets ne dépend que de son index.
"""
from __future__ import annotations

import struct
import zlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np

# --- PhxTEA ---------------------------------------------------------------------------------
IV = 0x15EF0AF334248FE2
NEG_IV = (-IV) & 0xFFFFFFFFFFFFFFFF
KEY_ERA = (0xBC3EB6B4D0471DDB, 0x8299E6431912BE73, 0x4601515D43D26DF5)
DELTA = 0x9E3779B9
ITER_BASE = (IV >> 10) & 0xFFFFFFFF
_U32 = np.uint32
_U64 = np.uint64


def _tea_decrypt16(v: np.ndarray, k0: int, k1: int) -> np.ndarray:
    """TEA 16 tours sur un tableau uint64 (moitié haute = lv0, basse = lv1), calcul en 32 bits."""
    lv0 = (v >> _U64(32)).astype(_U32)
    lv1 = (v & _U64(0xFFFFFFFF)).astype(_U32)
    k0lo, k0hi = _U32(k0 & 0xFFFFFFFF), _U32(k0 >> 32)
    k1lo, k1hi = _U32(k1 & 0xFFFFFFFF), _U32(k1 >> 32)
    s = (DELTA << 4) & 0xFFFFFFFF
    for _ in range(16):
        su = _U32(s)
        lv0 = lv0 - ((lv1 >> _U32(5)) ^ su) - (lv1 ^ k1lo) - (lv1 << _U32(4)) - k1hi
        lv1 = lv1 - ((lv0 >> _U32(5)) ^ su) - (lv0 ^ k0lo) - (lv0 << _U32(4)) - k0hi
        s = (s - DELTA) & 0xFFFFFFFF
    return (lv0.astype(_U64) << _U64(32)) | lv1.astype(_U64)


def _xorshift(q: np.ndarray) -> np.ndarray:
    q = q ^ (q << _U32(17))
    q = q ^ (q >> _U32(13))
    return q ^ (q << _U32(5))


def decrypt_blocks(raw: bytes, first_iteration: int = 0, key=KEY_ERA) -> bytes:
    """Déchiffre `raw` (longueur multiple de 64) ; `first_iteration` = index global du 1er bloc."""
    b = np.frombuffer(raw, dtype=">u8").astype(_U64).reshape(-1, 8)
    n = b.shape[0]
    k0, k1, k2 = key
    with np.errstate(over="ignore"):
        t1, t2, t3, t4 = (_tea_decrypt16(b[:, i], k0, k1) for i in range(4))
        b4, b5, b6, b7 = b[:, 4], b[:, 5], b[:, 6], b[:, 7]
        t5 = _tea_decrypt16(b6 ^ b7, k1, k2)
        t6 = _tea_decrypt16(b4 ^ b5 ^ b7, k1, k2)
        t7 = _tea_decrypt16(b4 ^ b6, k1, k2)
        t8 = _tea_decrypt16(b7 ^ b5, k1, k2)
        a = t3 + (b5 ^ b4)
        c = t1 - (b6 ^ b7)
        t9 = _tea_decrypt16(t4 ^ b7, k1, k0)
        t10 = _tea_decrypt16(c ^ t2 ^ b6 ^ b5, k1, k0)
        t11 = _tea_decrypt16(t2 ^ b6 ^ b5 ^ a, k1, k0)
        t12 = _tea_decrypt16(t4 ^ b7 ^ a, k1, k0)

        q = (np.arange(first_iteration, first_iteration + n, dtype=np.uint64) + _U64(ITER_BASE))
        q = (q & _U64(0xFFFFFFFF)).astype(_U32)
        q[q == 0] = 1
        qs = []
        for i in range(8):
            q = _xorshift(q)
            qs.append(q.astype(_U64) + _U64(IV if i % 2 == 0 else NEG_IV))
        out = np.empty_like(b)
        out[:, 0] = qs[0] ^ t9
        out[:, 1] = qs[1] ^ t10
        out[:, 2] = qs[2] ^ t11
        out[:, 3] = qs[3] ^ t12
        out[:, 4] = qs[4] ^ t5 ^ t4 ^ b7
        out[:, 5] = qs[5] ^ (a + t6)
        out[:, 6] = qs[6] ^ t7 ^ t2 ^ b6 ^ b5
        out[:, 7] = qs[7] ^ (t8 - c)
    return out.astype(">u8").tobytes()


def decrypt_file(path: Path, chunk_blocks: int = 1 << 16) -> bytes:
    data = path.read_bytes()
    usable = len(data) & ~63
    parts, step = [], chunk_blocks * 64
    for off in range(0, usable, step):
        parts.append(decrypt_blocks(data[off:off + step], off // 64))
    parts.append(data[usable:])  # reliquat < 64 octets : non chiffré
    return b"".join(parts)


# --- Flux compressé (Resource/CompressedStream*.cs) ------------------------------------------
CS_SIG = 0xCC34EEAD
CS_EOS = 0xA5D91776
_CS_HDR = struct.Struct(">IIIQQII")  # sig, adler en-tête, mode, taille brute, taille compressée, adlers


def _compressed_stream_payload(raw: bytes) -> bytes:
    sig, _hadler, mode, _usize, csize, _ua, _ca = _CS_HDR.unpack_from(raw, 0)
    if sig != CS_SIG:
        raise ValueError(f"signature de flux compressé invalide {sig:08X}")
    pos = _CS_HDR.size
    if mode == 0:  # Streaming : données d'un bloc
        return raw[pos:pos + csize]
    out = bytearray()  # Buffered : morceaux [u16 taille][u16 ~taille][données], terminés par 0
    while True:
        size, neg = struct.unpack_from(">HH", raw, pos)
        pos += 4
        if neg != (~size & 0xFFFF):
            raise ValueError("morceau de flux compressé corrompu")
        if size == 0:
            return bytes(out)
        out += raw[pos:pos + size]
        pos += size


def _inflate(raw: bytes) -> bytes:
    try:
        return zlib.decompress(raw)
    except zlib.error:
        return zlib.decompress(raw, -15)


# --- Conteneur ECF / ERA --------------------------------------------------------------------
ECF_SIG = 0xDABA7737
ERA_ID = 0x17FDBA9C
ENTRY_SIZE = 0x38


@dataclass
class EraEntry:
    entry_id: int
    offset: int
    size: int
    adler: int
    flags: int
    align: int
    res_flags: int
    file_time: int
    full_size: int
    name_offset: int
    name: str = ""

    @property
    def compression(self) -> int:
        return 2 if self.res_flags & (1 << 2) else self.flags & 7  # 0 stocké, 1 deflate, 2 flux


class EraArchive:
    def __init__(self, path: Path, lazy: bool = False):
        """lazy=True : ne déchiffre que l'en-tête, puis chaque fichier à la demande (accès direct
        par lecture positionnée). Sert à l'installeur, qui n'a besoin que de quelques fichiers."""
        self.path = Path(path)
        self.lazy = lazy
        if lazy:
            self._fh = open(self.path, "rb")
            self._size = self.path.stat().st_size
            self.data = None
        else:
            self.data = decrypt_file(self.path)
        head = self._get(0, 0x20)
        sig, hdr_size, _adler, _total, count, _flags, era_id, extra = struct.unpack_from(">IiIihHIH", head, 0)
        if sig != ECF_SIG or era_id != ERA_ID:
            raise ValueError(f"{path.name}: signature ECF/ERA invalide ({sig:08X}/{era_id:08X})")
        if extra != ENTRY_SIZE - 0x18:
            raise ValueError(f"{path.name}: taille d'entrée inattendue {extra}")
        self.entries: list[EraEntry] = []
        table = self._get(hdr_size, count * ENTRY_SIZE)
        pos = 0
        for _ in range(count):
            eid, off, size, adler, fl, al, rfl, ftime, full = struct.unpack_from(">QIiIBBHQi", table, pos)
            noff = int.from_bytes(table[pos + 0x34:pos + 0x37], "big")
            self.entries.append(EraEntry(eid, off, size, adler, fl, al, rfl, ftime, full, noff))
            pos += ENTRY_SIZE
        names = self.read(self.entries[0])
        for e in self.entries[1:]:
            end = names.index(b"\0", e.name_offset)
            e.name = names[e.name_offset:end].decode("ascii")
        self.files = self.entries[1:]

    def _get(self, off: int, size: int) -> bytes:
        """Octets déchiffrés [off, off+size) ; le reliquat final (< 64 octets) n'est pas chiffré."""
        if not self.lazy:
            return self.data[off:off + size]
        usable = self._size & ~63
        a = off & ~63
        b = min((off + size + 63) & ~63, usable)
        out = b""
        if a < b:
            self._fh.seek(a)
            out = decrypt_blocks(self._fh.read(b - a), a // 64)
        if off + size > usable:  # partie en clair
            self._fh.seek(max(usable, a))
            out += self._fh.read(off + size - max(usable, a))
        return out[off - a:off - a + size]

    def close(self) -> None:
        if self.lazy:
            self._fh.close()

    def read(self, e: EraEntry) -> bytes:
        raw = self._get(e.offset, e.size)
        if e.compression == 0:
            return raw
        out = _inflate(_compressed_stream_payload(raw) if e.compression == 2 else raw)
        if e.full_size and len(out) != e.full_size:
            raise ValueError(f"{e.name}: taille décompressée {len(out)} != {e.full_size}")
        return out

    def extract(self, dest: Path, only=None) -> int:
        n = 0
        for e in self.files:
            if only and not only(e.name):
                continue
            target = dest / e.name.replace("\\", "/")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(self.read(e))
            n += 1
        return n
