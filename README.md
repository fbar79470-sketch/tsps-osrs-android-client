# Official OSRS Android client → tsps

Patched Old School RuneScape Android client (242.1, arm64) that connects to a
tsps server's RuneLite gateway directly — no RSProx needed (RSProx only works
on desktop; this replaces its binary patching for Android).

## What was patched

In `lib/arm64-v8a/liblibs.hal.system.osclient.so` (the compiled game client):

| Offset | Original | Patched |
|---|---|---|
| `0xDEA37` (file off `911927`) | `https://oldschool.config.runescape.com/jav_config.ws?m=0` | `http://192.168.161.64/jav_config.ws?m=0` |
| `0xE0C6F` (file off `920687`) | `https://oldschool.config.runescape.com/slr.ws?order=LPWM` | `http://192.168.161.64/slr.ws?order=LPWM` |
| `0xDAD84` | Jagex's 1024-bit login RSA modulus (256-char hex string) | gateway's modulus (`runelite-gateway/keys/rsa.txt`) |

The APK splits are re-signed with a debug key, so the app installs **alongside
or instead of** the Play Store version (uninstall the official app first).

## Files

- `osrs-tsps-patched.xapk` — installable bundle (base + arm64 split, signed)
- `patch_rsa.py` — re-applies the RSA patch from the gateway key and rebuilds/signs the XAPK
- `server/` — run on the server box:
  - `jav_config.ws` — mirrors `GatewayTarget.javConfig()`, with `codebase` and
    param 17 (world list) pointed at this config server
  - `slr.ws` / `worldlist.ws` — one world, id 1, host `192.168.161.64`,
    byte-identical format to `GatewayTarget.worldList()`
  - `serve.py` — serves both on port 80

## Server-side requirements (on 192.168.161.64)

1. **Config server** (port 80): `cd server && sudo python3 serve.py`
2. **Gateway on port 43594**: the client derives the game/JS5 address from
   `codebase=http://192.168.161.64/` (no port), so the gateway must listen on
   43594. In the tsps checkout's `.env`: `GATEWAY_PORT=43594` and move
   `WEBSOCKET_PORT` (e.g. 43596) since tsps's websocket defaults to 43594 too.
   Also set `PUBLIC_HOST=192.168.161.64` so gateway-generated configs are
   consistent.
3. **Revision match**: the patched client is revision 242; the gateway serves
   the cache named by `server/target.txt` — make sure that's a rev 242 cache
   (the same one RSProx clients use).
4. **RSA**: `runelite-gateway/keys/rsa.txt` holds the gateway's login key. The
   client binary must carry the matching public modulus — see `patch_rsa.py`.

## Install

```bash
adb uninstall com.jagex.oldscape.android        # if the official app is present
unzip osrs-tsps-patched.xapk -d xapkout
adb install-multiple xapkout/com.jagex.oldscape.android.apk xapkout/config.arm64_v8a.apk
```

or open the `.xapk` with APKPure's installer.
