# TSPS server-side setup (run on 192.168.161.64)

The patched client fetches its config over plain HTTP from your server box:

- `http://192.168.161.64/jav_config.ws?m=0` — client bootstrap config
- `http://192.168.161.64/slr.ws?order=LPWM` — world list (one world, "TSPS", host 192.168.161.64)

## Run the config server

```bash
cd server
sudo python3 serve.py
```

Port 80 must be free (stop nginx/apache if running). Test from another machine:

```bash
curl http://192.168.161.64/jav_config.ws?m=0 | head
curl http://192.168.161.64/slr.ws?order=LPWM | xxd | head -4
```

You should see `codebase=http://192.168.161.64/` and a binary blob starting
`0000 40 | 0000 2d01 89 | 3139 322e ...` (the forged world entry).

## Game server requirements (port 43594)

The official client speaks the **current OSRS protocol**. Your TSPS server on
43594 must implement, in order:

1. **JS5 / update server** (handshake opcode 15) — the client streams its cache
   from here before showing the login screen.
2. **Login handshake** (opcode 14) and the current login block, including RSA:
   the client encrypts credentials with an RSA public key embedded in the
   client binary. See below.
3. Same packet opcodes/structures as the current revision (config says
   revision 243).

## RSA

The client ships with Jagex's login RSA public key. Nobody holds Jagex's
private key, so your server must use **its own** RSA keypair, and the client
must be patched to embed **your public modulus**.

If login fails after reaching the credentials screen, send the RSA public
modulus (hex) from your TSPS server config and it will be patched into the
client APK.
