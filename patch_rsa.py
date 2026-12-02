#!/usr/bin/env python3
"""Patch the gateway RSA modulus into liblibs.hal.system.osclient.so and rebuild+sign the XAPK.

Usage: python3 patch_rsa.py <modulus-hex>
The modulus comes from the tsps gateway's runelite-gateway/keys/rsa.txt
(the value on the `modulus=` line). 1024-bit => 256 hex chars.
"""
import sys, io, zipfile, subprocess, os

MODULUS_OFFSET = 0xDAD84  # 256-char hex RSA modulus string in the native lib

URL_PATCHES = [
    (911927, b"https://oldschool.config.runescape.com/jav_config.ws?m=0",
             b"http://192.168.161.64/jav_config.ws?m=0"),
    (920687, b"https://oldschool.config.runescape.com/slr.ws?order=LPWM",
             b"http://192.168.161.64/slr.ws?order=LPWM"),
]

def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    modulus = sys.argv[1].strip().lower()
    if not all(c in "0123456789abcdef" for c in modulus) or len(modulus) > 256:
        sys.exit("modulus must be a hex string of at most 256 chars")
    modulus = modulus.rjust(256, "0")  # left-pad, keeps integer value identical

    data = bytearray(open("libosclient.so", "rb").read())
    for off, old_url, new_url in URL_PATCHES:
        assert data[off:off+len(old_url)] == old_url, f"config URL mismatch at {off}"
        data[off:off+len(new_url)] = new_url
        for i in range(off+len(new_url), off+len(old_url)):
            data[i] = 0
    print("patched config URLs")
    old = data[MODULUS_OFFSET:MODULUS_OFFSET + 256].decode()
    print("old modulus:", old)
    data[MODULUS_OFFSET:MODULUS_OFFSET + 256] = modulus.encode()
    open("libosclient_patched.so", "wb").write(bytes(data))
    print("patched modulus:", modulus)

    src = zipfile.ZipFile("xapk/config.arm64_v8a.apk")
    patched = open("libosclient_patched.so", "rb").read()
    out = zipfile.ZipFile("config.arm64_v8a_patched.apk", "w")
    for item in src.infolist():
        blob = src.read(item.filename)
        if item.filename == "lib/arm64-v8a/liblibs.hal.system.osclient.so":
            blob = patched
        zi = zipfile.ZipInfo(item.filename, date_time=item.date_time)
        zi.compress_type = item.compress_type
        zi.external_attr = item.external_attr
        zi.internal_attr = item.internal_attr
        zi.create_system = item.create_system
        out.writestr(zi, blob, compress_type=item.compress_type)
    out.close()

    java = [d for d in os.listdir(".") if d.startswith("jdk-17")][0] + "/bin/java"
    subprocess.run([java, "-jar", "uber-apk-signer.jar",
                    "-a", "xapk/com.jagex.oldscape.android.apk",
                    "-a", "config.arm64_v8a_patched.apk",
                    "--allowResign"], check=True)

    base = "xapk/com.jagex.oldscape.android-aligned-debugSigned.apk"
    cfg = "config.arm64_v8a_patched-aligned-debugSigned.apk"
    xapk = zipfile.ZipFile("osrs-tsps-patched.xapk", "w", zipfile.ZIP_DEFLATED)
    xapk.write(base, "com.jagex.oldscape.android.apk")
    xapk.write(cfg, "config.arm64_v8a.apk")
    xapk.write("xapk/manifest.json", "manifest.json")
    xapk.close()
    print("built osrs-tsps-patched.xapk", os.path.getsize("osrs-tsps-patched.xapk"))

if __name__ == "__main__":
    main()
