<p align="center">
  <img src="launcher/assets/logo.png" width="112" alt="Fleet Command Logo" />
</p>

# Server emulator for Pocket Fleet.

Private server emulator, AI bots, web admin panel, and 64-bit (`arm64-v8a`) Android launcher for **Pocket Fleet (v1.5.7)**.
**Entirely vibecoded with Google Antigravity.** 

> Independent community project, not affiliated with Overdose Caffeine, Adobe, or HARMAN. No game files, APKs, or third-party SDKs are distributed here — you'll need to provide your own `pocket-fleet1-5-7.apk`.

---

## How to Play on Android

1. Download **`FleetCommand-arm64.apk`** from the [Releases](https://github.com/tomikaka22/fleet-command/releases) page and install it on your phone (supports Android 15+ / 64-bit-only devices).
2. Open **Fleet Command** and tap **Select `pocket-fleet1-5-7.apk`** once (it extracts and caches the game locally on your device).
3. The community server **`http://fleet.tomikaka.hu`** is pre-filled by default (or enter your own server URL) — tap **Ping** to verify the connection. URLs you use are saved as quick chips.
4. Pick your preferred FPS (`120 / 60 / 23`), **Joystick Controls by Default**, and patch toggles, then tap **LAUNCH GAME**.

---

## Hosting a Server

### 1. Docker Compose / Podman Compose

```bash
cp .env.example .env
# Optional: edit .env to set PF_PUBLIC_HOST or PF_ADMIN_TOKEN

docker compose up -d --build
# or with Podman:
podman compose up -d --build
```

Open the web admin panel at **`http://localhost:8480/admin`** (or `http://<server-ip>:8480/admin`).

### 2. Rootless Podman + Systemd Quadlet (Fedora / Linux)

One-command install as your non-root user:

```bash
./deploy/quadlet/install-quadlet.sh
```

Or install manually:

```bash
podman build -t localhost/fleet-command:latest -f Containerfile .

mkdir -p ~/.config/containers/systemd
cp deploy/quadlet/fleet-command.container deploy/quadlet/fleet-command-data.volume ~/.config/containers/systemd/

# Optional: edit ~/.config/containers/systemd/fleet-command.container to set PF_PUBLIC_HOST or PF_ADMIN_TOKEN
systemctl --user daemon-reload
systemctl --user start fleet-command.service
systemctl --user status fleet-command.service

# Keep running after logout:
loginctl enable-linger "$USER"
```

Open firewall ports on Fedora (`firewalld`):

```bash
sudo firewall-cmd --permanent --add-port=8480/tcp --add-port=8485-8490/tcp
sudo firewall-cmd --reload
```

### 3. Plain `podman run` / `docker run`

```bash
podman build -t fleet-command:1.0.0 -f Containerfile .
podman run -d --name fleet-command \
  --restart unless-stopped \
  --security-opt no-new-privileges:true \
  --cap-drop ALL \
  -p 8480:8480/tcp \
  -p 8485-8490:8485-8490/tcp \
  -v fleet-command-data:/data:Z \
  -e PF_PUBLIC_HOST=192.168.1.50 \
  fleet-command:1.0.0
```

*(Drop `:Z` from the volume flag on non-SELinux Docker hosts.)*

### 4. Run Directly with Python

Requires **Python 3.10+** (standard library only, no `pip install` needed):

```bash
python3 server/pf_server.py
```

---

## Features

- **Python 3 Server (`server/`):**
  - Zero external dependencies.
  - HTTP API (`/api.php`), lobby/server XML (`/xml2/main.xml`, `/xml/pocketfleet.xml`, `/xml2/pocketfleet_lobby.xml`, `/health`), and SQLite storage for accounts, stats, sessions, and shop items.
  - Multi-server TCP match engine supporting all game modes (**Team Match**, **Capture the Orb**, **Aerie Invasion**, **Dogfight**, **Beginner Match**, and the hidden **Benchmark Arena**).
- **AI Bots (`server/ai_fleet.py`):**
  - Spawn from motherships, fight with primary weapons and missiles, capture/return orbs, escort carriers, attack enemy motherships, dock to repair, and drop pickups.
- **Web Admin Panel (`http://<host>:8480/admin`):**
  - Spin up, stop, restart, delete, and promote Quick Select TCP servers live.
  - Ships with **Custom Balance** (`3x` ship HP, `1.25x` speed, `1.12x` turn & weapon damage, `13` bots, all gear unlocked) and **2012 Classic** (authentic `1.0x` stats, native client-side bots, `12`-player rooms, all gear unlocked). Add, edit, clone, or delete custom presets (`data/presets.json`).
  - 36 tunable settings covering ships, weapons, bots, mega-cannon damage, respawns, asteroids, room limits, and progression.
  - Light/dark theme, desktop & mobile layouts, optional `PF_ADMIN_TOKEN` auth.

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

> **Ports:** `8480/tcp` serves HTTP + WebUI. `8485-8490/tcp` covers the two default servers (`8485`, `8486`) plus up to 4 extra servers spun up from the WebUI.

---

## Building the Android Client from Source

### Launcher APK (`launcher/`)

```bash
./launcher/build_launcher.sh
```

Outputs `FleetCommand-arm64.apk` (`arm64-v8a`, Android 15 `targetSdkVersion=35`). You can also trigger a build and publish a GitHub Release anytime from **Actions → Build & Release Android Launcher APK → Run workflow**, or by pushing a `v*` tag.

### Optional: Standalone Single-Server APK (`build64/`)

1. Extract `pocket-fleet1-5-7.apk` into `extracted/` and run `python3 build64/prepare_stubs.py`.
2. Build for a fixed server IP/domain:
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
├── Containerfile                 # Container image (Podman / Docker / GHCR)
├── compose.yaml                  # Docker Compose & Podman Compose stack
├── .env.example                  # Sample environment configuration
├── deploy/quadlet/               # Rootless Podman systemd Quadlet units & installer
├── server/
│   ├── pf_server.py              # HTTP API, Lobby XML, SQLite DB & TCP match server
│   ├── server_manager.py         # Multi-server lifecycle & presets (presets.json)
│   ├── balance.py                # 36-knob BalanceConfig & presets
│   ├── ai_fleet.py               # Server-side AI bots, physics, combat & objectives
│   ├── game_data.py              # Ship/weapon tables & client config generator
│   ├── admin_ui.py               # Self-contained web admin panel
│   └── Containerfile             # Standalone server-context Containerfile
├── launcher/                     # 64-bit Fleet Command Android launcher app
│   ├── src/                      # Launcher UI, ZIP reader & live SWF patcher
│   ├── filepicker_ane/           # Native Android 15 SAF file picker ANE (Java + AS3)
│   ├── generate_icons.py         # App icon & Android Adaptive Icon generator
│   └── build_launcher.sh         # 64-bit arm64-v8a APK build script
├── build64/                      # Standalone 64-bit APK patcher & ANE stub generator
├── docs/                         # Technical notes & Pocket Fleet 1.5.7 archaeology report
├── tests/                        # Unit & integration tests
└── .github/workflows/            # CI tests, container publish & Android APK release workflows
```

## Technical Archaeology

Interested in the hidden ships, 50,000 HP Megacarriers, unused projectiles, and legacy engine remnants discovered inside Pocket Fleet 1.5.7? See [docs/archaeology.md](docs/archaeology.md).

## License

[GNU AGPL-3.0](LICENSE)
