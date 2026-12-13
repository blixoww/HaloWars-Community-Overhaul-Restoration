"""Conversion XMB (XML binaire) -> XML pour Halo Wars: Definitive Edition.

Portage de KSoft.Phoenix (licence MIT) : Resource/ECF/EcfFileXmb.cs, Xmb/XmbFile*.cs,
Xmb/XmbVariant*.cs, Utils/SingleFixedPoint.cs.
Un .xmb de DE = conteneur ECF gros-boutiste -> flux compressé -> XmbFile petit-boutiste, pointeurs 64 bits.
"""
from __future__ import annotations

import struct
import xml.etree.ElementTree as ET

from .era import _compressed_stream_payload, _inflate

ECF_SIG = 0xDABA7737
XMB_ECF_ID = 0xE43ABC00
XMB_CHUNK = 0xA9C96500
XMB_SIG = 0x71439800

# Types bruts (XmbVariantSerialization.RawVariantType)
NULL, SINGLE24, SINGLE, INT24, INT, FIXED, DOUBLE, BOOL, STR_ANSI, STR_UNI, VECTOR = range(11)
F_UNSIGNED, F_OFFSET = 1, 2


def unwrap_ecf(data: bytes) -> bytes:
    """Extrait les octets XmbFile du conteneur ECF."""
    sig, hdr_size, _a, _t, count, _f, ecf_id, extra = struct.unpack_from(">IiIihHIH", data, 0)
    if sig != ECF_SIG or ecf_id != XMB_ECF_ID:
        raise ValueError("pas un conteneur XMB")
    for i in range(count):
        eid, off, size = struct.unpack_from(">QIi", data, hdr_size + i * (0x18 + extra))
        if eid == XMB_CHUNK:
            return _inflate(_compressed_stream_payload(data[off:off + size]))
    raise ValueError("bloc XMB principal introuvable")


def _single24(v: int) -> float:
    """S1E6M17 -> float32 (biais d'exposant 31)."""
    if v & 0x7FFFFF == 0:
        return -0.0 if v & 0x800000 else 0.0
    sign = (v >> 23) & 1
    exp = (v >> 17) & 0x3F
    mant = v & 0x1FFFF
    bits = (sign << 31) | ((exp - 31 + 127) << 23) | (mant << 6)
    return struct.unpack("<f", struct.pack("<I", bits))[0]


def _fmt_float(f: float) -> str:
    """Forme décimale la plus courte qui redonne le même float32, sans notation scientifique."""
    target = struct.pack("<f", f)
    s = repr(f)
    for digits in range(1, 10):
        cand = f"{f:.{digits}g}"
        if struct.pack("<f", float(cand)) == target:
            s = cand
            break
    if "e" in s or "E" in s:
        s = f"{float(s):.10f}".rstrip("0").rstrip(".")
    return s[:-2] if s.endswith(".0") else s


class XmbFile:
    def __init__(self, raw: bytes):
        # PC : petit-boutiste, pointeurs 64 bits ; héritage Xbox 360 : gros-boutiste, pointeurs 32 bits
        if struct.unpack_from("<I", raw, 0)[0] == XMB_SIG:
            e = "<"
            hdr = struct.unpack_from("<4xi4xQi4xQ", raw, 4)
            elem_fmt, elem_size = "<iII4xi4xQi4xQ", 48
        elif struct.unpack_from(">I", raw, 0)[0] == XMB_SIG:
            e = ">"
            hdr = struct.unpack_from(">iIiI", raw, 4)
            elem_fmt, elem_size = ">iIIiIiI", 28
        else:
            raise ValueError("signature XMB invalide")
        self.e = e
        count, elems_ptr, pool_size, pool_ptr = hdr
        self.pool = raw[pool_ptr:pool_ptr + pool_size]
        self.elements = []
        for i in range(count):
            _root, name, text, acount, aptr, ccount, cptr = struct.unpack_from(elem_fmt, raw, elems_ptr + i * elem_size)
            attrs = [struct.unpack_from(e + "II", raw, aptr + k * 8) for k in range(acount)]
            children = list(struct.unpack_from(f"{e}{ccount}i", raw, cptr)) if ccount else []
            self.elements.append((name, text, attrs, children))

    def value(self, data: int) -> str:
        t = (data >> 24) & 0xF
        n = (data >> 28) & 3
        fl = (data >> 30) & 3
        v = data & 0xFFFFFF
        p = self.pool
        if t == NULL:
            return ""
        if t == SINGLE24:
            return _fmt_float(_single24(v))
        if t == SINGLE:
            return _fmt_float(struct.unpack_from(self.e + "f", p, v)[0])
        if t == FIXED:
            mag = (v & 0x7FFFFF) * 0.0001
            return _fmt_float(-mag if v & 0x800000 else mag)
        if t == INT24:
            if not fl & F_UNSIGNED and v & 0x800000:
                v -= 1 << 24
            return str(v)
        if t == INT:
            return str(struct.unpack_from(self.e + ("I" if fl & F_UNSIGNED else "i"), p, v)[0])
        if t == DOUBLE:
            return repr(struct.unpack_from(self.e + "d", p, v)[0])
        if t == BOOL:
            return "true" if v else "false"
        if t == STR_ANSI:
            if fl & F_OFFSET:
                return p[v:p.index(b"\0", v)].decode("latin-1")
            return bytes(b for b in v.to_bytes(3, "little") if b).decode("latin-1")
        if t == STR_UNI:
            end = v
            while p[end:end + 2] != b"\0\0":
                end += 2
            return p[v:end].decode("utf-16-le" if self.e == "<" else "utf-16-be")
        if t == VECTOR:
            comps = struct.unpack_from(f"{self.e}{n + 1}f", p, v)
            return ",".join(_fmt_float(c) for c in comps)
        raise ValueError(f"type de variante inconnu {t}")

    def to_element(self, index: int = 0) -> ET.Element:
        name, text, attrs, children = self.elements[index]
        el = ET.Element(self.value(name), {self.value(k): self.value(v) for k, v in attrs})
        txt = self.value(text)
        if txt:
            el.text = txt
        for c in children:
            el.append(self.to_element(c))
        return el


def xmb_to_xml(data: bytes) -> bytes:
    root = XmbFile(unwrap_ecf(data)).to_element(0)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)
