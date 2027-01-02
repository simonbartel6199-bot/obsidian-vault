"""Kraftwerk von innen: baut Kraftwerk innen.glb, die Grundrisse und Schnitte und die 3D-Ansicht.

    python3 modell.py            alles
    python3 modell.py --pruefen  rechnet Räume und Technik nach
Lageplan, Ansichten und das äußere Modell macht weiter kraftwerk.py.
"""
import base64, gzip, json, struct, sys
import numpy as np
import innen
from bauteile import G, HIER, KOERPER

F = dict(ziegel="#a0523a", ziegel_dunkel="#8a4230", ziegel_hell="#b0603f", sandstein="#d3bf98", putz="#e9e3d6", putz_hell="#f1ece1", putz_aussen="#e6dcc6", innenwand="#ece6da", klinker="#6d4a3a", beton="#b4b1aa", stein="#cdc6b8", fliesen="#d9d2c0", fliesen_hell="#dfe9ea", parkett="#c99f69", linoleum="#b9c3b4", marmor="#d9d3c6",
    holz="#b98a56", holz_dunkel="#6a4529", dachziegel="#a5442f", blech="#8d9a9c", kupfer="#6fa08a", teer="#55534f", stahl="#8b9196", stahl_gruen="#4f7566", stahlrost="#9aa0a3", edelstahl="#c6ccd0", messing="#c39a45", eisen_rot="#a5322a", eisen_gruen="#2f5b47", russ="#3d3a38", trafo="#7c8b86", isolator="#8a5a3c", kran_rot="#7d3a2c", kran_gelb="#e0aa2c", gruen="#5f8f6c",
    maschine="#3f6f94", kalt="#4f9fc4", warm="#cf6a3c", wasser_kalt="#2f78b0", fern_rot="#c23b2c", fern_blau="#3c6fb5", wt_blau="#2b5f8c", dampf="#d8d8d8", speicher="#dcd7cb", kessel="#7f8a8c", filter="#a9b1b0", rauchrohr="#8f8b84", elektro="#e7e2d2", schrank="#c9cdca", kiste="#b88f5a", sieb="#8fa0a6", hackschnitzel="#c89555", glut="#ff8a2a", tor_gruen="#3f6a55",
    erde="#7a6248", fluss_bild="#4f9fd0", polster="#7b3b32", schirm="#26323a", schirm_gross="#1f4a63", leuchte="#fff1cf", sprossen="#3a4742", rasen="#7f9a58", umland="#93a56f", pflaster="#c9c1b0", kies="#bdb7aa", strasse="#8b8d90", kaimauer="#a39b8b", flussbett="#7d8a7c", rinde="#6b5140", laub="#5f8246", lkw="#3a6b4c", reifen="#222222", gold="#d9a73a", bronze="#7a5a38", aufleger="#b7bcbd", auto_rot="#a8352b", auto_weiss="#eeeeea", auto_blau="#345a86", auto_grau="#8b9095")
F |= dict(ziegel=G.ZIEGEL, klinker=G.KLINKER, sandstein=G.SAND, putz_hell=G.PUTZ, putz_aussen=G.HELL, blech=G.BLECH, kupfer=G.KUPFER, dachziegel=G.ROT, teer=G.TEER)      # außen dieselben Farben wie auf der Karte
DURCH = dict(glas=("#9fc3cf", .38), glas_hell=("#cfe3e6", .25), glas_dach=("#bcd6dc", .42), fluss=("#5f9cc0", .86), flusswasser=("#3f8fc4", .6))


def glb():
    """Ein Netz je Gruppe und Farbe; x = Norden, y = oben, z = vom Fluss weg."""
    N = {}
    for k in KOERPER: N.setdefault((k["g"], k["f"]), []).append(k)
    fehlt = {f for _, f in N if f[0] != "#"} - set(F) - set(DURCH); assert not fehlt, fehlt
    b, views, accs, meshes, nodes, mats, nr = bytearray(), [], [], [], [], [], {}
    for (g, f), ks in N.items():
        if f not in nr: c, a = DURCH.get(f, (F.get(f, f), 1)); nr[f] = len(mats); mats.append(dict(name=f, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[round((int(c[i:i + 2], 16) / 255) ** 2.2, 4) for i in (1, 3, 5)] + [a], metallicFactor=0), **(dict(alphaMode="BLEND") if a < 1 else {})))
        o, P, T = 0, [], []
        for k in ks: P.append(k["P"]); T.append(k["T"] + o); o += len(k["P"])
        P, um = np.unique(np.concatenate(P)[:, (0, 2, 1)].round(3).astype("<f4"), axis=0, return_inverse=True); T = um.reshape(-1)[np.concatenate(T)[:, ::-1]]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; T = T.astype("<u2" if len(P) < 65536 else "<u4")
        for a, ziel in ((P, 34962), (T, 34963)): views.append(dict(buffer=0, byteOffset=len(b), byteLength=a.nbytes, target=ziel)); b += a.tobytes(); b += b"\0" * (-len(b) % 4)
        accs += [dict(bufferView=len(views) - 2, componentType=5126, count=len(P), type="VEC3", min=P.min(0).tolist(), max=P.max(0).tolist()), dict(bufferView=len(views) - 1, componentType=5123 if T.itemsize == 2 else 5125, count=T.size, type="SCALAR")]
        meshes.append(dict(primitives=[dict(attributes=dict(POSITION=len(accs) - 2), indices=len(accs) - 1, material=nr[f])])); nodes.append(dict(name=f"{g}|{f}", mesh=len(meshes) - 1))
    j = json.dumps(dict(asset=dict(version="2.0", generator="modell.py"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(b))]), ensure_ascii=False, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    return struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(b)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(b), b"BIN\0") + bytes(b)


def main():
    innen.baue()
    if "--pruefen" in sys.argv: import pruefung; sys.exit(pruefung.pruefen())
    g = glb(); (HIER / "Kraftwerk innen.glb").write_bytes(g); print(f"Kraftwerk innen.glb: {len(g) / 1e6:.1f} MB, {sum(len(k['T']) for k in KOERPER):,} Dreiecke")
    s = [dict(g=e, n=t, x=round(u, 1), y=round(z, 1), z=round(v, 1)) for e, t, u, v, z in innen.SCHILDER]
    h = (HIER / "ansicht_vorlage.html").read_text(encoding="utf-8").replace("@@SCHILDER@@", json.dumps(s, ensure_ascii=False, separators=(",", ":"))).replace("@@GLB@@", base64.b64encode(gzip.compress(g, 9, mtime=0)).decode()); (HIER / "Kraftwerk_3D.html").write_text(h, encoding="utf-8"); print(f"Kraftwerk_3D.html: {len(h) / 1e6:.1f} MB")
    if "--ohne-plaene" not in sys.argv: import plaene; plaene.schreiben()


if __name__ == "__main__": main()
