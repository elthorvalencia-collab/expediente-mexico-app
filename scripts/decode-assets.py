#!/usr/bin/env python3
"""Decodifica iconos/QR/cartel, fotos web y APK guardados como texto
base64 en el repo. La subida solo acepta texto UTF-8; GitHub Actions
restaura los binarios antes de publicar Pages/Release, verificando el
SHA-256 del APK y de cada foto. © 2026 Héctor Valencia.
Uso: python3 scripts/decode-assets.py [_site]"""
import base64, hashlib, io, json, pathlib, re, sys, tarfile

root = pathlib.Path(__file__).resolve().parent.parent
site = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / "_site"
site.mkdir(parents=True, exist_ok=True)

APK_SHA256 = "6a2503155a1435395f394deac6cf778a5d4812794807a68e06b2dbccc08e709d"
IMG_SHA256 = {
 "img/acapulco.jpg": "8b0adb23f367f6a996c9889d69cbfadceb46d742f01f2c9f7aa15c5117d57b26",
 "img/agave.jpg": "8cb23a6ea1e792ec3b155b3580c72fdfc244f0d11f7a4493ee72b84eefb5e8ae",
 "img/angel.jpg": "8bc1b6c32824c6ff0943044533b8f300a3bd29942669f0930c3f631bfe1f8212",
 "img/bacalar.jpg": "2731ad0e851c09244e6b4a7791da92ceb21a709d5366e739aeecc0263259dd67",
 "img/bandera.jpg": "b254fc202e79b7bdfceda600815204b32425b1f398ca7f856b2d1ad31aae3c02",
 "img/cabos.jpg": "8f3ee5779ea49539f67f90c0ad37db19d1a73d2486bb0dba7d7a865e48094dde",
 "img/calakmul.jpg": "cd455a5b3728caf8d100ec859103d7ed879fe97887bf01ae2ce81e32bbc109e3",
 "img/campeche.jpg": "d31a42ae1913db1d7c5d49b0db9bcaea98542200a374cc6178651a65bdd1ef93",
 "img/cenote.jpg": "21d3dc11a138001aa064273c15a8b74e90b1381a18cc0d1f00c0522e06944021",
 "img/chapultepec.jpg": "5a2a3741748e8d54efcf9b6139bc0e0208ef28c77b4d03aef8ff709459b2fa41",
 "img/chichen.jpg": "b2eedd5ac2e70f28d7171a2e822d397e448ca86696f167e3d58e8ea85ea9074f",
 "img/cholula.jpg": "1149cca39f9b9765f8c7b142644d6e9e1c67591294911ce8a0975c8c4150ad63",
 "img/cobre.jpg": "f6d216b97373d92954fa10270c8b1aa41956b362f4c133c515d5c0fff9725f96",
 "img/codice.jpg": "ab1469a44955599f75af9d9e94986cf039229cfb72c5a9f2c3b109329756db86",
 "img/conquista.jpg": "c9f6f920b3e3c8d313e2e01f278cbd0f633b7fc6287f8663f0d217be56ed0a6b",
 "img/constitucion.jpg": "e3e193bb0bcc372dcae6a6556b530fb5e4fad0b0840b4b46a55720ae2a5611d7",
 "img/dinero.jpg": "4d70fdfa29a6fe7a82b4e8bb290067334f94dc2ee0c14c3d5e83ecb1253250dc",
 "img/guadalajara.jpg": "95261558674fda052c057206b45ce9f494ea8fa5d4c69da917a2564724eb916f",
 "img/guanajuato.jpg": "bbff27bbab05311f78e18f0f3d906cf84d9dc8f604d7b38417cdd6e58d0bc5c3",
 "img/hierve.jpg": "fdf705f43f8c333189102d3b9800b36995d82fa28dd58b43de7e655aa3ce665e",
 "img/islamujeres.jpg": "cf4f3186fd13cd16d5d8c34ebbcc71e0e39bdb532a9490619992ab06fb174b7a",
 "img/juarez.jpg": "b865f348765a27e9c65db4ea0a13bb5f83978ef035e33ac49aed2d2451023d3e",
 "img/lapaz.jpg": "a642c26f88ce11717d3af2b6fafff42beeac731c3c255dd9f2f642321dfcceeb",
 "img/mapa-antiguo.jpg": "bd72e1172106b0a355edeb125c62880489d4069302c3dcd8d4e7e07c9db9ad7f",
 "img/mariachi.jpg": "ca5c371a5b26600bc9e697fc12888459b7d16a0809d4bb79e153fbd055abcbd7",
 "img/mazatlan.jpg": "efbbaaba36050a8d3b506b3cc48d5345b676d4df7983a4d83f8681db77bef732",
 "img/merida.jpg": "1db44291fbbf0ec8c13c6ede1a0491dae55cd771b3a280b003822c2b483039cd",
 "img/monarca.jpg": "753f3fa279262fdaf96958f5ff57b4b17ed758ce09581f008c2ed992dfaa7657",
 "img/montealban.jpg": "8b800700547600c9ab647299097ba05c0977f9d313cfa8d13772cf39cb998402",
 "img/monterrey.jpg": "5be5b50016db1b56c5def231cfa275f1c0b226ec8aeb736da4abc9c744e18ced",
 "img/morelia.jpg": "02b2e7e884b3d0d502fa533ba85b5f687007989256817b4afe8672879ff1973b",
 "img/muertos.jpg": "0fd5dc80e4bacf776c38c8b1d92288c859747d81d18a8cdc34948a440b4fcf92",
 "img/oaxaca.jpg": "81e9f02fbd678829d0779ba3505ce0bfc7de254abeb22a2aed84dd6e6768072b",
 "img/olmeca.jpg": "53cc507fee1f01c17114b8795d70fd2634be68d585c432d94e0922ccf7ea3911",
 "img/pachuca.jpg": "c7f029acf59ecffb273fd073fd77379fd91657aca9ce0753ad2b14d5148e59ff",
 "img/palacio.jpg": "26760e0fe75ce65cd985f5467f8823ce4f665e3134205cca914072bcf7ac4c56",
 "img/palenque.jpg": "dcff7240748479bfc3a0e58d0a01162bf2bbc737e42efebfc1402061d7c2904c",
 "img/patzcuaro.jpg": "0d1baf786df10b95e06ccb6401512f8da01e25501278f1cf4100bda844c0bc8c",
 "img/petroleo.jpg": "a28be3b98589207b55e7c920aff555a46b098d6b03e215cce82f752858e070f3",
 "img/piedrasol.jpg": "d6c318adae995ecf36694f8511d2ded2999b8075f2e4ea715f6a145878c6459e",
 "img/popocatepetl.jpg": "efecc59ce142edbb71f67c4171cc645aa976b35cceed3697123f720f9b6089cb",
 "img/puebla.jpg": "ed23fe7428433f9446944ca55688613bb8c0a1e8cf29a0b52d78b6666218a60b",
 "img/queretaro.jpg": "c8f54fadbf74a852028425fe11c448e5ef3cfd466390a26612b0e505e1e4404e",
 "img/revolucion.jpg": "71ddfb333489d4413a3764feecce2529494b39f3de597e494f12165140638795",
 "img/rivera.jpg": "52215d359e3f8c876661e2ce35cdc73bf22a1a18e5ef0c8cf4a54e94ea7c9b4c",
 "img/sancristobal.jpg": "b4c50c101455d0212944a9c744cea2964e8e09bc901cd455fce4784372bd22ff",
 "img/sanmiguel.jpg": "a649a27c5c3013885d237a799ffdce702365b272ef6fff99e351be191fa47ed8",
 "img/sumidero.jpg": "ddc033784b93e6cbdedbaaacd8a9f55af94eccca20c107c248c8fcd62a0be57f",
 "img/tampico.jpg": "424a934fe6ecd2d1c77de7cebf5dca8844e4933b44e07f9669e99315ba337b11",
 "img/taxco.jpg": "a56e6402974408f84ca39ad6786d214a1439196bc770ef97118440774164a446",
 "img/teotihuacan.jpg": "aeeeb4caf4eb92b08770124ca88654609760596ae7eee142f199572636d6b7c7",
 "img/tulum.jpg": "f58da95afdaf4a4d691220b4a6749174d35f6ecf3f02e774cc7201d9a58a15b4",
 "img/uxmal.jpg": "6a8d4835c848b590c8745f492a9c9a2ee6c624e070183ed5cf7bbff70f095b42",
 "img/veracruz.jpg": "b224d092ffea9020b7802e7331128bed459305b7fb6ce3ada7701dd71682a6a6",
 "img/xochimilco.jpg": "137cfe8627df773c9ba42e1eee60f8fcf6cc36c64fce34ac8b55b6fcf4c2db73",
 "img/zacatecas.jpg": "c10986b0b8367953041b5eb093900ac66f0c047e0bfb9d2c22db422d560c704c",
 "img/zocalo.jpg": "b30133560cc63bd6fae6315f8be4a78ceeb6ae6a05bc8efe9f8bd2c1d3544af7"
}

def partes(patron):
    def num(p):
        m = re.search(r"-(\d+)\.b64$", p.name)
        return int(m.group(1)) if m else 0
    return sorted(root.glob(patron), key=num)

# iconos, QR y cartel -> _site/
manifest = {}
for part in sorted(root.glob("assets*.b64.json")):
    manifest.update(json.loads(part.read_text(encoding="utf-8")))
    print("parte", part.name)
for rel, encoded in manifest.items():
    target = site / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(base64.b64decode(encoded))
    print("asset", rel, target.stat().st_size)

# fotos web (tar.gz en base64 por partes) -> _site/img/*
img_parts = partes("img-*.b64")
if img_parts:
    encoded = "".join(p.read_text(encoding="utf-8").strip() for p in img_parts)
    crudo = base64.b64decode(encoded)
    with tarfile.open(fileobj=io.BytesIO(crudo), mode="r:gz") as tar:
        for miembro in tar.getmembers():
            nombre = miembro.name
            assert nombre.startswith("img/") and ".." not in nombre, nombre
            datos = tar.extractfile(miembro).read()
            esperado = IMG_SHA256.get(nombre)
            assert esperado and hashlib.sha256(datos).hexdigest() == esperado, \
                "SHA-256 no coincide: " + nombre
            destino = site / nombre
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(datos)
    print("fotos", len(IMG_SHA256), "sha256 ok")

# APK firmado (base64 por partes) -> raíz del repo, para el release
apk_parts = partes("apk-*.b64")
if apk_parts:
    encoded = "".join(p.read_text(encoding="utf-8").strip() for p in apk_parts)
    data = base64.b64decode(encoded)
    assert hashlib.sha256(data).hexdigest() == APK_SHA256, "SHA-256 del APK no coincide"
    apk = root / "expediente-mexico.apk"
    apk.write_bytes(data)
    print("apk", apk.stat().st_size, "sha256 ok")
