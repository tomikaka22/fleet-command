<p align="center">
  <img src="assets/megacarriers-concept.jpg" alt="Concept illustration of capital carriers in deep space" />
</p>

# Pocket Fleet 1.5.7 — Technical Archaeology Notes

A catalog of unused assets, hidden game modes, legacy engine remnants, and developer easter eggs documented through static analysis of the Pocket Fleet v1.5.7 SWF (`pocketfleet.swf`) and its ActionScript 3 bytecode (`MainTimeline`).

> **Note:** No copyrighted sprites, audio, or binaries from the original game are redistributed in this repository. All findings below are documented by symbol name, frame index, and string reference so anyone inspecting their own copy of `pocket-fleet1-5-7.apk` can verify them directly.

---

## Codebase Lineage

Static analysis of class names, URLs, and platform guards shows three generations of Overdose Caffeine's Flash codebase layered inside a single unified multi-platform SWF:

```mermaid
flowchart LR
    A["Earlier Flash Paintball Engine\n(coffee_pack_* framework,\ncoffee_pack_create_room_paintball.as)"] --> B["Motherfleet Prototype\n(motherfleet_* music tracks,\n'Alliance' faction naming,\npocket.motherfleet.com)"]
    B --> C["Pocket Fleet 1.5.7\n(Unified Multi-Platform SWF)"]
    C --> D["Android / iOS\n(Active Mobile Build)"]
    C --> E["Kongregate Web\n(Compiled-out browser_kp_limit)"]
    C --> F["OUYA / Desktop\n(Gamepad UI Focus Engine &\nSoft Light Shader Stubs)"]
```

---

## 1. Unused Ships, Motherships & Projectiles

### 4 Unlisted Ship Hulls (`p_ship_holder_355`)
The in-game ship sprite (`p_ship_holder_355`, `charId=1025`, 106 frames) and its matching wreck sheet (`wreck_holder_456`, `charId=1038`) contain **4 fully drawn ships** that are omitted from the hangar thumbnail sheet (`ship_thumbs_140`, `charId=670`):

| Faction | Frame | Visual Profile | Slot Gap in Hangar |
|---|---:|---|---|
| **Incorruptus** | `#7` | Compact rounded armored pod / probe | Skipped between `#6` and `#9` |
| **Incorruptus** | `#8` | Wide twin-wing light interceptor | Skipped between `#6` and `#9` |
| **Omnitron** | `#56` | Broad-shouldered forward-nose scout | Skipped between `#55` and `#58` |
| **Omnitron** | `#57` | Flat-wing rectangular patrol craft | Skipped between `#55` and `#58` |

Each slot includes both an intact hull with shield halo and a corresponding wreck frame, indicating either cut early-tier hulls or reserved escort/drone silhouettes.

### 8 Mothership Models & 50,000 HP Megacarriers (`mothership_holder_inner_322`)
The capital-ship sheet (`mothership_holder_inner_322`, `charId=1205`, 150 frames) embeds **8 distinct mothership models** across all three factions:

| Faction | Frame | Internal Name | Hardcoded HP | Notes |
|---|---:|---|---:|---|
| **Incorruptus** | `#1` | **Incorruptus Cruiser** | `15,000` | Standard cruiser |
| **Incorruptus** | `#2` | **Alliance Battlecruiser** | `15,000` | 4-pod ring dreadnought; preserves Incorruptus's earlier **"Alliance"** name |
| **Incorruptus** | `#3` | **Incorruptus Megacarrier** | `50,000` | 3.3× normal HP; embeds the cyan **Proton Cannon** mega-weapon beam |
| **Incorruptus** | `#4` | **Incorruptus Shipyard** | `50` | 180-frame animated spinning dockyard (`mothership_4_hull_anim_336`) |
| **Omnitron** | `#50` | **Omnitron Cruiser** | — | Standard cruiser |
| **Omnitron** | `#51` | **Omnitron Megacarrier** | — | Boss-tier carrier with crimson/violet **Dark Matter Cannon** beam |
| **Omnitron** | `#52` | **Omnitron Shipyard** | — | Y-wing stealth carrier (`mothership_52_hull_anim_345`, 180 frames) |
| **Aerie** | `#100` | **Aerie Shipyard** | `16,000` | Invasion hive with cannon and missile turrets |

In Capture the Orb, triggering the mega-weapon (`fire_mega_weapon`, `sfx_general_mega_weapon_beam`, `gfx_mega_beam_smoke_335`) plays dedicated faction voice lines:
- **Incorruptus:** `"Proton cannon is on target!"`
- **Omnitron:** `"Charging the dark matter cannon!"`

### 26 Unused Weapon Projectile Sprites
The SWF embeds **66 animated projectile classes**:
- `prt_obj_1` .. `prt_obj_31` (**31** Incorruptus projectiles)
- `prt_obj_50` .. `prt_obj_80` (**31** Omnitron projectiles)
- `prt_obj_101` .. `prt_obj_104` (**4** Aerie projectiles)

Standard weapon tables reference ~18 per faction, leaving **13 extra animated projectiles per faction** (`11..15`, `24..31` and `60..64`, `73..80`) unused in the binary.

### Scrapped Acid DoT Buff & Weight-`0` Upgraded Pickups
- **Acid DoT (`buff_acid_holder_458`, `charId=1060`):** A 7-frame green corrosive splatter effect, alongside engine projectile behaviors for `magnetic`, `stealth`, `cluster`, and EMP/acid.
- **Upgraded Bonus Packs (`bonus_pack_database`):** Defines 3 standard drops (`+5000 ENERGY`, `+20 SHIELD`, `+15 SH +2000 EN`) plus **3 weight-`0` upgraded drops** (`+6000 ENERGY`, `+30 SHIELD`, `+20 SH +2000 EN` / `combo_renew2`) reserved for Mechanic class modules.

---

## 2. Anti-Cheat System & Developer Easter Eggs

### Secret `"developer"` Faction Badge (`gui_user_details_side_40`)
In player/squad profile dialogs, `gui_user_details_side_40` (`charId=2579`) maps:
- **Frame `#1`:** Incorruptus emblem
- **Frame `#2`:** Omnitron emblem
- **Frame `#10`:** A hidden orange **`DVLP`** vector emblem displayed only when a profile has `side == "developer"`.

### Ether Lord Anti-Cheat & `gubidik` Checks
The anti-cheat dialog (`ether_lord_pop`, `charId=2906`) features a hooded silhouette throwing metal horns under the header `"You got owned by Ether Lord."` and reports violations to `api.php?func=log_etherlord_visit`:

| Trigger | Error Code | In-Game Message |
|---|---|---|
| Variable tampering (`gubidik_check`) | `#4032` | `"This is not very nice. #4032 (Ether Lord thinks you are haxoring. please report if you got the error for no reason.)"` |
| Database array tampering (`create_ether_array_hash`) | — | `"Why are you doing that? *Sigh*"` |
| Local speedhack / FPS hack / server speedhack | `#301` / `#302` / `#303` | `"Why would you do that, you know I am watching you. Violation #301 / #302 / #303"` |
| SWF integrity check | `#122` | `"Something is not right. The error code is #122. This is logged, you don't need to report it."` |

All **92** anti-tamper variable checks use the prefix **`gubidik`** (`gubidik_var`, `gubidik_check`, `gubidik_hash_salt`) — Turkish slang for *"shady / weird / dodgy"*. Overdose Caffeine Games is a Turkish indie studio; the binary also includes full Turkish localization and routes error emails to `medic@odcaf.com`.

### Earlier Titles, Legacy Code & Flavor Text
- **Working title *"Motherfleet"* & *"Alliance"*:** All 5 embedded music tracks are named `motherfleet_menu_loop_long`, `motherfleet_breakbeat`, and `motherfleet_tribal_loop_01..03`. The legacy backend URL (`http://pocket.motherfleet.com/`), update prompt (`"Please update it from pocket.motherfleet.com"`), `"Alliance Battlecruiser"`, and room-full alert (`"The Alliance squad in this room is full. Please join or create another room."`) preserve the earlier naming.
- **Paintball engine heritage:** The networking and math layer (`coffee_pack_*`, 740+ references) originated in an earlier Flash paintball game, including the room-creation class `coffee_pack_create_room_paintball.as`.
- **Placeholder QA account:** `"Pedro Tester 124"` (`"Pedro"`, `"Pedro Tester"`) remains baked into default UI text fields.
- **Voice & shop humor:** Omnitron's 3rd damage callout (`omni_player_hit3`) reads `"My systems are lagg .. g. ing.."`, and the shop's ad notice describes `"ads to fuel the motherships (servers)"`.

---

## 3. Complete 21-Tier Rank Ladder (`rank_array_database`)

| Tier | Rank Title | Required KP | Tier | Rank Title | Required KP |
|---:|---|---:|---:|---|---:|
| 0 | `N/A` | `0` | 11 | **Major** | `2,000` |
| 1 | **Recruit** | `1` | 12 | **Lieut Colonel** | `2,750` |
| 2 | **Private** | `9` | 13 | **Colonel** | `3,600` |
| 3 | **Lance Corporal** | `20` | 14 | **Brigadier General** | `5,900` |
| 4 | **Corporal** | `35` | 15 | **Major General** | `8,500` |
| 5 | **Sergeant** | `80` | 16 | **Lieut General** | `18,000` |
| 6 | **Master Sergeant** | `120` | 17 | **General** | `49,000` |
| 7 | **First Sergeant** | `225` | 18 | **Star Commander** | `85,000` |
| 8 | **Sergeant Major** | `400` | 19 | **Fleet Commander** | `135,000` |
| 9 | **Lieutenant** | `650` | 20 | **Supreme Commander** | `200,000` |
| 10 | **Captain** | `1,250` | | | |

---

## 4. Hidden Modes & Compiled-Out Platform Features

- **GPU/CPU Stress-Test Benchmark Mode (`gametype=100`):** Disables player controls and win checks, spawns dense ship grids at center arena, fires continuous radial particle bursts (`benchmark_particle_angle`), and logs frame timing. Accessible in Fleet Command via the **Benchmark Arena** room type.
- **Hidden `game_type == 5` (Scripted Tutorial Arena):** Omitted from the standard room creator (`1, 2, 3, 4, 6`). Forces zero asteroids, indestructible motherships, and scripted drone waves (`"Great! Now I will send some training drones to your direction. Think you can handle them?"`).
- **Gamepad / Console Focus Engine (~2,500 lines):** Full controller UI navigation (`init_gameControllerFocusScreen`, `gameControllerFocusDict`, `showGameControllerFocusRectangle`, `gamepadjoystick_x`) built for OUYA, Android TV, and desktop controllers.
- **Compiled-Out Web, iOS, Facebook & Desktop Paths:**
  - **Kongregate Web Port** (`API_AS3_Local.swf`, `onKongregateInPageLogin`, `submit_kongregate_stats`) with a `browser_kp_limit` gate (`item_lock_mobile`) prompting web players to install the mobile version.
  - **iOS & Facebook Hooks** (`update_expansion_prices_from_iosappstore`, `gui_rate_ios_button_clicked`, `save_facebook_notification_enable_counter`).
  - **Desktop Soft Light Post-Processing** (`create_soft_light_filter_bitmap`, `handle_soft_light_filter`) — compiled to empty stubs on Android.
