<p align="center">
  <img src="launcher/assets/logo.png" width="112" alt="Pocket Fleet Launcher Logo" />
</p>

# Pocket Fleet 1.5.7 — Private Server Emulator & 64-bit Pocket Fleet Launcher

A self-hosted, zero-dependency Python 3 server emulator, objective-playing AI fleet engine, Material You (M3) Admin WebUI, and clean-room 64-bit (`arm64-v8a`, Android 15+) **Pocket Fleet Launcher** app to preserve and play the classic 2012 multiplayer space shooter **Pocket Fleet (v1.5.7)**.

> **Legal & Non-Affiliation Notice:** This is an independent, non-commercial community preservation and interoperability project licensed under **GNU AGPL-3.0**. It is **not affiliated with, endorsed by, or connected to** Overdose Caffeine, Adobe, or HARMAN. This repository contains **zero** copyrighted APKs, SWFs, artwork, audio, or third-party SDK binaries. Users must supply their own legally obtained `pocket-fleet1-5-7.apk`.

---

## Features

- **Zero-Dependency Python 3 Server (`server/`):**
  - Full HTTP API (`/api.php`, MD5-signed Coffee Pack responses, SQLite WAL persistence for accounts, stats, sessions, and free Shop expansions).
  - Dynamic Lobby & Server XML (`/xml2/main.xml`, `/xml/pocketfleet.xml`, `/xml2/pocketfleet_lobby.xml`, `/crossdomain.xml`, `/health`).
  - Real-time multi-server TCP Coffee Pack match engine supporting all game modes (**Team Match**, **Capture the Orb**, **Aerie Invasion**, **Dogfight**, **Beginner Match**, and the hidden **Benchmark Arena**).
- **Objective-Playing AI Fleet (`server/ai_fleet.py`):**
  - Bots spawn from motherships, fly lead-pursuit combat bursts, fire guided missiles, capture/return orbs, escort carriers, bombard enemy motherships, dock to repair, and drop pickups.
  - Swept segment projectile hit detection and authentic `5010` mega-cannon Capture the Orb damage.
- **Material You (M3) Admin WebUI (`http://<host>:8480/admin`):**
  - **Multi-Server Manager:** Spin up, stop, restart, delete, and promote Quick Select TCP match servers live.
  - **Addable & Editable Balance Presets (`data/presets.json`):** Ships with **Custom Balance** (`3x` ship HP, `1.25x` speed, `1.12x` turn & weapon damage, `13` bots, all unlocked) and **2012 Classic** (authentic 2012 `1.0x` stats, native client-side Drone/Aerie bots with `0` fake scoreboard players, `12`-player rooms, no primary overheat, `20` shockwave push, `5` clusters, `5` asteroids, all unlocked). Create, edit, clone, or delete custom presets with live **Now → Preset** diff previews.
  - **36 Live-Tunable Knobs:** Ship stats, weapon damage/cadence/overheat, AI fleet size & skill, mega-cannon damage, respawn timers, asteroids, room player caps, and account/shop progression.
  - **Pocket Fleet Orange M3 Theme:** Light/Dark mode, responsive desktop nav rail & mobile bottom navigation bar, optional `PF_ADMIN_TOKEN` bearer auth.
- **Pocket Fleet Launcher 64-bit Android App (`launcher/`):**
  - Single-screen portrait Material You (M3) launcher app in **Pocket Fleet Orange** — contains **zero** Pocket Fleet assets.
  - Users select their own `pocket-fleet1-5-7.apk` once on-device, enter & ping server URLs (automatically remembered as quick chips), toggle `120 / 60 / 23 FPS`, **Joystick Controls by Default**, **Skip 9s Match Countdown**, and **Benchmark Arena**, and tap **LAUNCH POCKET FLEET** (patches locally in memory and rotates into 64-bit landscape gameplay).
- **Native 64-bit Standalone APK Patcher (`build64/`):**
  - Optional PC build pipeline using 100% clean-room pure-AS3 ANE stubs (`prepare_stubs.py`) and `patch_swf_url.py` if you prefer baking a standalone single-server APK.

---

## Quick Start (OCI Containers)

### 1. Docker Compose / Podman Compose (Recommended)

```bash
cp .env.example .env
# Optional: edit .env to set PF_PUBLIC_HOST or PF_ADMIN_TOKEN

docker compose up -d --build
# or with Podman:
podman compose up -d --build
```

Open the Admin WebUI at **`http://localhost:8480/admin`** (or `http://<server-ip>:8480/admin`).

### 2. Rootless Podman + Systemd Quadlet (Fedora / RHEL / Linux)

One-command install as your non-root user:

```bash
./deploy/quadlet/install-quadlet.sh
```

Or install manually:

```bash
podman build -t localhost/pocketfleet-server:latest -f Containerfile .

mkdir -p ~/.config/containers/systemd
cp deploy/quadlet/pocketfleet.container deploy/quadlet/pocketfleet-data.volume ~/.config/containers/systemd/

# Optional: edit ~/.config/containers/systemd/pocketfleet.container to set PF_PUBLIC_HOST or PF_ADMIN_TOKEN
systemctl --user daemon-reload
systemctl --user start pocketfleet.service
systemctl --user status pocketfleet.service

# Keep the rootless service running after logout:
loginctl enable-linger "$USER"
```

Open firewall ports on Fedora (`firewalld`):

```bash
sudo firewall-cmd --permanent --add-port=8480/tcp --add-port=8485-8490/tcp
sudo firewall-cmd --reload
```

### 3. Plain OCI Run (`podman run` / `docker run`)

```bash
podman build -t pocketfleet-server:1.0.0 -f Containerfile .
podman run -d --name pocketfleet-server \
  --restart unless-stopped \
  --security-opt no-new-privileges:true \
  --cap-drop ALL \
  -p 8480:8480/tcp \
  -p 8485-8490:8485-8490/tcp \
  -v pocketfleet-data:/data:Z \
  -e PF_PUBLIC_HOST=192.168.1.50 \
  pocketfleet-server:1.0.0
```

*(For Docker on non-SELinux hosts, drop `:Z` from the volume flag.)*

### 4. Bare-Metal Python (No Container)

Requires **Python 3.10+** (standard library only, no `pip install` needed):

```bash
python3 server/pf_server.py
```

---

## Configuration (Environment Variables)

| Variable | Default | Description |
| --- | --- | --- |
| `PF_BIND_HOST` | `0.0.0.0` | Network interface for HTTP and TCP listeners |
| `PF_PUBLIC_HOST` | *(auto)* | Public IP/hostname advertised in XML (auto-detected from HTTP `Host` header if empty) |
| `PF_HTTP_PORT` | `8480` | HTTP API, Lobby XML, `/health`, and Admin WebUI port |
| `PF_GAME_PORT` | `8485` | Primary Quick-Select TCP match server port (Custom Balance) |
| `PF_ARCHIVAL_GAME_PORT` | `8486` | Secondary 2012 Classic TCP match server port (`0` disables on first boot) |
| `PF_ARCHIVAL_RI_DELAY_MS` | `35` | Room-list RI sort delay for non-Quick-Select servers (no gameplay lag) |
| `PF_DATA_DIR` | `./data` | Persistent directory for `pocketfleet.db`, `servers.json`, and `presets.json` |
| `PF_ADMIN_TOKEN` | *(empty)* | Optional bearer token protecting `/api/admin/*` and the Admin WebUI |
| `PF_UNLOCK_EXPANSIONS` | `1` | Pre-activate all expansion packs for all accounts by default |
| `PF_STARTING_KP` | `0` | Starting Kill Points for newly registered accounts |
| `PF_AUTO_REGISTER` | `0` | Auto-create accounts on login if username does not exist |
| `PF_LOG_LEVEL` | `INFO` | Log verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |

> **Ports:** `8480/tcp` serves HTTP + WebUI. `8485-8490/tcp` reserves slots for the two default servers (`8485`, `8486`) plus up to 4 additional servers spun up dynamically in the Admin WebUI.

---

## Mobile Client — Pocket Fleet Launcher (`launcher/`)

Mobile users don't need a PC or APK rebuilds to patch, switch servers, or change FPS:

1. **Build the clean-room 64-bit Launcher APK** (or attach it to your GitHub Release — it contains **zero** Pocket Fleet game files):
   ```bash
   ./launcher/build_launcher.sh
   ```
   Outputs `PocketFleetLauncher-arm64.apk` (`arm64-v8a`, Android 15 `targetSdkVersion=35`).
2. **On your Android phone:**
   - Install `PocketFleetLauncher-arm64.apk`.
   - Tap **Select `pocket-fleet1-5-7.apk`** once (extracted & cached locally on-device — nothing is uploaded).
   - Enter & **Ping** your server URL (automatically remembered as quick chips), choose FPS / Joystick default / patch options, and tap **LAUNCH POCKET FLEET**.

### Optional: Standalone Single-Server APK (`build64/`)

If you prefer building a standalone patched APK pointed at a fixed server URL:

1. Extract your legally obtained `pocket-fleet1-5-7.apk` into `extracted/` and run `python3 build64/prepare_stubs.py` (clean-room pure-AS3 stubs; zero decompilation needed).
2. Rebuild for your server's IP or domain:
   ```bash
   ./build64/rebuild_apk.sh 192.168.1.50 8480
   ```
3. For local USB testing with `adb reverse`:
   ```bash
   ./start_adb_test.sh
   ```

---

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

---

## Repository Layout

```text
.
├── Containerfile                 # OCI container image (Podman / Docker / GHCR)
├── compose.yaml                  # Docker Compose & Podman Compose stack
├── .env.example                  # Sample environment configuration
├── deploy/quadlet/               # Rootless Podman systemd Quadlet units & installer
├── server/
│   ├── pf_server.py              # HTTP API, Lobby XML, SQLite WAL DB & TCP match server
│   ├── server_manager.py         # Multi-server lifecycle & editable presets (presets.json)
│   ├── balance.py                # 36-knob BalanceConfig & presets
│   ├── ai_fleet.py               # Server-side AI fleet, physics, combat & objectives
│   ├── game_data.py              # Ship/weapon tables & client config generator
│   ├── admin_ui.py               # Self-contained Material You (M3) Admin WebUI
│   ├── Containerfile             # Standalone server-context Containerfile
│   └── quadlet/                  # Quadlet unit mirror
├── launcher/                     # Clean-room 64-bit Material You (M3) Pocket Fleet Launcher app
│   ├── src/                      # Single-screen M3 Launcher UI, ZIP reader & live SWF patcher
│   ├── filepicker_ane/           # Native Android 15 SAF file picker ANE (Java + AS3)
│   ├── generate_icons.py         # Original Pocket Fleet Orange PNG icon generator
│   └── build_launcher.sh         # Reproducible 64-bit arm64-v8a Launcher APK build script
├── build64/                      # Standalone 64-bit APK patcher & clean-room ANE stub generator
├── tests/                        # Automated unit & integration test suite
└── .github/workflows/ci.yml      # CI tests + OCI container build & GHCR publish workflow
```

## License

[GNU AGPL-3.0](LICENSE)
