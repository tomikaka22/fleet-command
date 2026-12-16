"""Toggleable 36-knob balance & archival configuration for Fleet Command (Pocket Fleet 1.5.7 emulator).

Ships two factory baselines (both editable and extendable via data/presets.json & the M3 WebUI):
  - "custom"   : Tuned baseline (3x ship HP, 1.25x flight speed, 1.12x turn & weapon damage,
                 13 objective-playing bots, functional primary overheat, all gear unlocked).
  - "archival" : Authentic 2012 Pocket Fleet 1.5.7 1.0x ship/weapon stats & 8-bot fleets,
                 with all gear unlocked by default (every progression gate remains toggleable).

Per-server balance profiles and user-defined presets are persisted in data/servers.json
and data/presets.json.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(float(raw))
    except ValueError:
        return default


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def _clamp_float(val: Any, lo: float, hi: float, default: float) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return default
    return max(lo, min(hi, f))


def _clamp_int(val: Any, lo: int, hi: int, default: int) -> int:
    try:
        i = int(float(val))
    except (TypeError, ValueError):
        return default
    return max(lo, min(hi, i))


def _coerce_bool(val: Any, default: bool) -> bool:
    if isinstance(val, bool):
        return val
    if isinstance(val, (int, float)):
        return bool(val)
    if isinstance(val, str):
        return val.strip().lower() in ("1", "true", "yes", "on")
    return default


@dataclass(frozen=True)
class BalanceConfig:
    mode: str  # "custom" or "archival"

    # Room & matchmaking limits
    room_player_limit: int         # Standard match rooms player cap (4..19)
    beginner_player_limit: int     # Beginner match room player cap (4..19)
    beginner_rank_limit: int       # Max rank allowed in Beginner Match (0..999)
    ri_delay_ms: int               # RI room-list sort delay ms (0 = Quick Select priority)

    # Ship & survivability multipliers
    ship_hp_mult: float
    ship_energy_mult: float
    ship_speed_mult: float
    ship_rot_mult: float
    player_hp_mult: float          # Additional human-only HP multiplier (e.g. 1.0 prod, 20.0 testing)
    bot_hp_mult: float

    # Weapon & combat multipliers
    weapon_damage_mult: float
    weapon_speed_mult: float
    weapon_energy_mult: float
    weapon_firerate_mult: float    # < 1.0 = faster fire rate (lower ms delay)
    weapon1_cooldown_ms: int       # Primary gun heat capacity ms (0 disables overheat)
    weapon1_overheat_ms: int       # Primary gun lockout duration ms
    shockwave_push: int            # Shockwave push force (0..30)
    cluster_count: int             # Cluster munition sub-projectiles (1..10)

    # AI Fleet behavior
    bot_count: int                 # Target AI pilots per match room (0..17)
    bot_skill: float               # 0.1 (casual) .. 1.0 (ace)
    bot_damage_mult: float         # Damage multiplier for AI shots
    bot_objectives: bool           # Objective-playing AI (orbs, motherships, docking, pickups)
    bot_pickup_drop_chance: float  # Chance (0..1) a destroyed bot drops a bonus pack

    # Match rules, environment & rewards
    respawn_sec: int               # Ship respawn timer in seconds (1..15)
    asteroid_count: int            # Max asteroids in arena (0..16)
    mothership_mega_weapon_damage: int  # Capture the Orb mega-cannon damage (orig 5010 vs 15000 HP)
    capture_the_orb_kp_prize: int
    match_won_kp_mult: float       # Multiplier for match victory KP prizes (0.5..10.0)
    ghost_missile_lock: bool       # Allow locking missiles onto cloaked Ghosts
    class_selection_rank: int      # Minimum rank required to choose a pilot class

    # Progression, shop & account settings
    unlock_all_kp: bool
    free_shop: bool
    unlock_expansions: bool        # Pre-activate all expansion packs for every account
    skip_tutorial: bool
    auto_register: bool            # Auto-register unknown usernames on login
    starting_kp: int               # Starting Kill Points for newly created accounts

    @classmethod
    def preset(cls, mode: str) -> "BalanceConfig":
        m = mode.strip().lower()
        if m == "archival":
            # Authentic 2012 Pocket Fleet 1.5.7 values extracted from original SWF defaults:
            # - Zero server-side fake players (client natively spawns 2012 Drone / Aerie bots)
            # - 12-player rooms (8 in beginner), 1.0x ship/weapon stats, no primary overheat lockout
            # - 20 shockwave push, 5 cluster projectiles, 5 asteroids, 4 KP orb prize, 5010 mega-cannon
            # - All gear & expansions auto-unlocked by default (toggleable in WebUI)
            return cls(
                mode="archival",
                room_player_limit=12,
                beginner_player_limit=8,
                beginner_rank_limit=999,
                ri_delay_ms=35,
                ship_hp_mult=1.0,
                ship_energy_mult=1.0,
                ship_speed_mult=1.0,
                ship_rot_mult=1.0,
                player_hp_mult=1.0,
                bot_hp_mult=1.0,
                weapon_damage_mult=1.0,
                weapon_speed_mult=1.0,
                weapon_energy_mult=1.0,
                weapon_firerate_mult=1.0,
                weapon1_cooldown_ms=0,
                weapon1_overheat_ms=0,
                shockwave_push=20,
                cluster_count=5,
                bot_count=0,
                bot_skill=0.50,
                bot_damage_mult=0.50,
                bot_objectives=False,
                bot_pickup_drop_chance=0.50,
                respawn_sec=4,
                asteroid_count=5,
                mothership_mega_weapon_damage=5010,
                capture_the_orb_kp_prize=4,
                match_won_kp_mult=1.0,
                ghost_missile_lock=False,
                class_selection_rank=0,
                unlock_all_kp=True,
                free_shop=True,
                unlock_expansions=True,
                skip_tutorial=False,
                auto_register=False,
                starting_kp=0,
            )
        # Default "custom": 3x ship HP, 1.25x speed, 1.12x turn & weapon dmg, 13 bots,
        # and everything auto-unlocked, ready to customize freely via the WebUI.
        return cls(
            mode="custom",
            room_player_limit=16,
            beginner_player_limit=12,
            beginner_rank_limit=999,
            ri_delay_ms=0,
            ship_hp_mult=3.0,
            ship_energy_mult=1.15,
            ship_speed_mult=1.25,
            ship_rot_mult=1.12,
            player_hp_mult=1.0,
            bot_hp_mult=1.0,
            weapon_damage_mult=1.12,
            weapon_speed_mult=1.15,
            weapon_energy_mult=0.90,
            weapon_firerate_mult=0.94,
            weapon1_cooldown_ms=0,
            weapon1_overheat_ms=0,
            shockwave_push=12,
            cluster_count=4,
            bot_count=13,
            bot_skill=0.64,
            bot_damage_mult=0.58,
            bot_objectives=True,
            bot_pickup_drop_chance=0.65,
            respawn_sec=4,
            asteroid_count=6,
            mothership_mega_weapon_damage=5010,
            capture_the_orb_kp_prize=5,
            match_won_kp_mult=1.0,
            ghost_missile_lock=False,
            class_selection_rank=0,
            unlock_all_kp=True,
            free_shop=True,
            unlock_expansions=True,
            skip_tutorial=True,
            auto_register=False,
            starting_kp=0,
        )

    @classmethod
    def from_env(cls) -> "BalanceConfig":
        mode = os.environ.get("PF_BALANCE_MODE", "custom").strip().lower()
        if mode == "rebalanced":
            mode = "custom"
        if mode not in ("archival", "custom"):
            mode = "custom"
        base = cls.preset(mode)
        return cls(
            mode=base.mode,
            room_player_limit=_clamp_int(_env_int("PF_ROOM_PLAYER_LIMIT", base.room_player_limit), 4, 19, base.room_player_limit),
            beginner_player_limit=_clamp_int(_env_int("PF_BEGINNER_PLAYER_LIMIT", base.beginner_player_limit), 4, 19, base.beginner_player_limit),
            beginner_rank_limit=_clamp_int(_env_int("PF_BEGINNER_RANK_LIMIT", base.beginner_rank_limit), 0, 999, base.beginner_rank_limit),
            ri_delay_ms=_clamp_int(_env_int("PF_RI_DELAY_MS", base.ri_delay_ms), 0, 250, base.ri_delay_ms),
            ship_hp_mult=_clamp_float(_env_float("PF_SHIP_HP_MULT", base.ship_hp_mult), 0.1, 20.0, base.ship_hp_mult),
            ship_energy_mult=_clamp_float(_env_float("PF_SHIP_ENERGY_MULT", base.ship_energy_mult), 0.1, 20.0, base.ship_energy_mult),
            ship_speed_mult=_clamp_float(_env_float("PF_SHIP_SPEED_MULT", base.ship_speed_mult), 0.3, 4.0, base.ship_speed_mult),
            ship_rot_mult=_clamp_float(_env_float("PF_SHIP_ROT_MULT", base.ship_rot_mult), 0.3, 4.0, base.ship_rot_mult),
            player_hp_mult=_clamp_float(_env_float("PF_PLAYER_HP_MULT", base.player_hp_mult), 0.1, 100.0, base.player_hp_mult),
            bot_hp_mult=_clamp_float(_env_float("PF_BOT_HP_MULT", base.bot_hp_mult), 0.1, 20.0, base.bot_hp_mult),
            weapon_damage_mult=_clamp_float(_env_float("PF_DAMAGE_MULT", base.weapon_damage_mult), 0.1, 20.0, base.weapon_damage_mult),
            weapon_speed_mult=_clamp_float(_env_float("PF_WEAPON_SPEED_MULT", base.weapon_speed_mult), 0.4, 3.0, base.weapon_speed_mult),
            weapon_energy_mult=_clamp_float(_env_float("PF_WEAPON_ENERGY_MULT", base.weapon_energy_mult), 0.1, 5.0, base.weapon_energy_mult),
            weapon_firerate_mult=_clamp_float(_env_float("PF_WEAPON_FIRERATE_MULT", base.weapon_firerate_mult), 0.25, 3.0, base.weapon_firerate_mult),
            weapon1_cooldown_ms=_clamp_int(_env_int("PF_WEAPON1_COOLDOWN_MS", base.weapon1_cooldown_ms), 0, 20000, base.weapon1_cooldown_ms),
            weapon1_overheat_ms=_clamp_int(_env_int("PF_WEAPON1_OVERHEAT_MS", base.weapon1_overheat_ms), 0, 10000, base.weapon1_overheat_ms),
            shockwave_push=_clamp_int(_env_int("PF_SHOCKWAVE_PUSH", base.shockwave_push), 0, 30, base.shockwave_push),
            cluster_count=_clamp_int(_env_int("PF_CLUSTER_COUNT", base.cluster_count), 1, 10, base.cluster_count),
            bot_count=_clamp_int(_env_int("PF_BOT_COUNT", base.bot_count), 0, 17, base.bot_count),
            bot_skill=_clamp_float(_env_float("PF_BOT_SKILL", base.bot_skill), 0.1, 1.0, base.bot_skill),
            bot_damage_mult=_clamp_float(_env_float("PF_BOT_DAMAGE_MULT", base.bot_damage_mult), 0.05, 5.0, base.bot_damage_mult),
            bot_objectives=_env_bool("PF_BOT_OBJECTIVES", base.bot_objectives),
            bot_pickup_drop_chance=_clamp_float(_env_float("PF_PICKUP_DROP_CHANCE", base.bot_pickup_drop_chance), 0.0, 1.0, base.bot_pickup_drop_chance),
            respawn_sec=_clamp_int(_env_int("PF_RESPAWN_SEC", base.respawn_sec), 1, 15, base.respawn_sec),
            asteroid_count=_clamp_int(_env_int("PF_ASTEROID_COUNT", base.asteroid_count), 0, 16, base.asteroid_count),
            mothership_mega_weapon_damage=_clamp_int(
                _env_int("PF_MOTHERSHIP_MEGA_DAMAGE", base.mothership_mega_weapon_damage),
                500, 30000, base.mothership_mega_weapon_damage,
            ),
            capture_the_orb_kp_prize=_clamp_int(
                _env_int("PF_ORB_KP_PRIZE", base.capture_the_orb_kp_prize),
                1, 500, base.capture_the_orb_kp_prize,
            ),
            match_won_kp_mult=_clamp_float(_env_float("PF_MATCH_KP_MULT", base.match_won_kp_mult), 0.5, 10.0, base.match_won_kp_mult),
            ghost_missile_lock=_env_bool("PF_GHOST_MISSILE_LOCK", base.ghost_missile_lock),
            class_selection_rank=_clamp_int(_env_int("PF_CLASS_SELECTION_RANK", base.class_selection_rank), 0, 20, base.class_selection_rank),
            unlock_all_kp=_env_bool("PF_UNLOCK_ALL_KP", base.unlock_all_kp),
            free_shop=_env_bool("PF_FREE_SHOP", base.free_shop),
            unlock_expansions=_env_bool("PF_UNLOCK_EXPANSIONS", base.unlock_expansions),
            skip_tutorial=_env_bool("PF_SKIP_TUTORIAL", base.skip_tutorial),
            auto_register=_env_bool("PF_AUTO_REGISTER", base.auto_register),
            starting_kp=_clamp_int(_env_int("PF_STARTING_KP", base.starting_kp), 0, 50000, base.starting_kp),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def with_updates(self, updates: dict[str, Any]) -> "BalanceConfig":
        """Return a validated copy applying partial or preset updates."""
        base = self
        if "preset" in updates and isinstance(updates["preset"], str):
            base = BalanceConfig.preset(updates["preset"])
        mode = str(updates.get("mode", base.mode)).strip().lower()
        if mode == "rebalanced":
            mode = "custom"
        if mode not in ("archival", "custom"):
            mode = base.mode
        return replace(
            base,
            mode=mode,
            room_player_limit=_clamp_int(updates.get("room_player_limit", base.room_player_limit), 4, 19, base.room_player_limit),
            beginner_player_limit=_clamp_int(updates.get("beginner_player_limit", base.beginner_player_limit), 4, 19, base.beginner_player_limit),
            beginner_rank_limit=_clamp_int(updates.get("beginner_rank_limit", base.beginner_rank_limit), 0, 999, base.beginner_rank_limit),
            ri_delay_ms=_clamp_int(updates.get("ri_delay_ms", base.ri_delay_ms), 0, 250, base.ri_delay_ms),
            ship_hp_mult=_clamp_float(updates.get("ship_hp_mult", base.ship_hp_mult), 0.1, 20.0, base.ship_hp_mult),
            ship_energy_mult=_clamp_float(updates.get("ship_energy_mult", base.ship_energy_mult), 0.1, 20.0, base.ship_energy_mult),
            ship_speed_mult=_clamp_float(updates.get("ship_speed_mult", base.ship_speed_mult), 0.3, 4.0, base.ship_speed_mult),
            ship_rot_mult=_clamp_float(updates.get("ship_rot_mult", base.ship_rot_mult), 0.3, 4.0, base.ship_rot_mult),
            player_hp_mult=_clamp_float(updates.get("player_hp_mult", base.player_hp_mult), 0.1, 100.0, base.player_hp_mult),
            bot_hp_mult=_clamp_float(updates.get("bot_hp_mult", base.bot_hp_mult), 0.1, 20.0, base.bot_hp_mult),
            weapon_damage_mult=_clamp_float(updates.get("weapon_damage_mult", base.weapon_damage_mult), 0.1, 20.0, base.weapon_damage_mult),
            weapon_speed_mult=_clamp_float(updates.get("weapon_speed_mult", base.weapon_speed_mult), 0.4, 3.0, base.weapon_speed_mult),
            weapon_energy_mult=_clamp_float(updates.get("weapon_energy_mult", base.weapon_energy_mult), 0.1, 5.0, base.weapon_energy_mult),
            weapon_firerate_mult=_clamp_float(updates.get("weapon_firerate_mult", base.weapon_firerate_mult), 0.25, 3.0, base.weapon_firerate_mult),
            weapon1_cooldown_ms=_clamp_int(updates.get("weapon1_cooldown_ms", base.weapon1_cooldown_ms), 0, 20000, base.weapon1_cooldown_ms),
            weapon1_overheat_ms=_clamp_int(updates.get("weapon1_overheat_ms", base.weapon1_overheat_ms), 0, 10000, base.weapon1_overheat_ms),
            shockwave_push=_clamp_int(updates.get("shockwave_push", base.shockwave_push), 0, 30, base.shockwave_push),
            cluster_count=_clamp_int(updates.get("cluster_count", base.cluster_count), 1, 10, base.cluster_count),
            bot_count=_clamp_int(updates.get("bot_count", base.bot_count), 0, 17, base.bot_count),
            bot_skill=_clamp_float(updates.get("bot_skill", base.bot_skill), 0.1, 1.0, base.bot_skill),
            bot_damage_mult=_clamp_float(updates.get("bot_damage_mult", base.bot_damage_mult), 0.05, 5.0, base.bot_damage_mult),
            bot_objectives=_coerce_bool(updates.get("bot_objectives", base.bot_objectives), base.bot_objectives),
            bot_pickup_drop_chance=_clamp_float(updates.get("bot_pickup_drop_chance", base.bot_pickup_drop_chance), 0.0, 1.0, base.bot_pickup_drop_chance),
            respawn_sec=_clamp_int(updates.get("respawn_sec", base.respawn_sec), 1, 15, base.respawn_sec),
            asteroid_count=_clamp_int(updates.get("asteroid_count", base.asteroid_count), 0, 16, base.asteroid_count),
            mothership_mega_weapon_damage=_clamp_int(
                updates.get("mothership_mega_weapon_damage", base.mothership_mega_weapon_damage),
                500, 30000, base.mothership_mega_weapon_damage,
            ),
            capture_the_orb_kp_prize=_clamp_int(
                updates.get("capture_the_orb_kp_prize", base.capture_the_orb_kp_prize),
                1, 500, base.capture_the_orb_kp_prize,
            ),
            match_won_kp_mult=_clamp_float(updates.get("match_won_kp_mult", base.match_won_kp_mult), 0.5, 10.0, base.match_won_kp_mult),
            ghost_missile_lock=_coerce_bool(updates.get("ghost_missile_lock", base.ghost_missile_lock), base.ghost_missile_lock),
            class_selection_rank=_clamp_int(updates.get("class_selection_rank", base.class_selection_rank), 0, 20, base.class_selection_rank),
            unlock_all_kp=_coerce_bool(updates.get("unlock_all_kp", base.unlock_all_kp), base.unlock_all_kp),
            free_shop=_coerce_bool(updates.get("free_shop", base.free_shop), base.free_shop),
            unlock_expansions=_coerce_bool(updates.get("unlock_expansions", base.unlock_expansions), base.unlock_expansions),
            skip_tutorial=_coerce_bool(updates.get("skip_tutorial", base.skip_tutorial), base.skip_tutorial),
            auto_register=_coerce_bool(updates.get("auto_register", base.auto_register), base.auto_register),
            starting_kp=_clamp_int(updates.get("starting_kp", base.starting_kp), 0, 50000, base.starting_kp),
        )

    @classmethod
    def load_with_overrides(cls, override_path: Path) -> "BalanceConfig":
        cfg = cls.from_env()
        if override_path.exists():
            try:
                data = json.loads(override_path.read_text("utf-8"))
                if isinstance(data, dict):
                    cfg = cfg.with_updates(data)
            except Exception:
                pass
        return cfg

    def save_overrides(self, override_path: Path) -> None:
        override_path.parent.mkdir(parents=True, exist_ok=True)
        override_path.write_text(json.dumps(self.to_dict(), indent=2, sort_keys=True), encoding="utf-8")

    def summary(self) -> str:
        return (
            f"mode={self.mode} cap={self.room_player_limit}p/{self.beginner_player_limit}p "
            f"player_hp={self.player_hp_mult:g}x bot_hp={self.bot_hp_mult:g}x "
            f"speed={self.ship_speed_mult:g}x dmg={self.weapon_damage_mult:g}x "
            f"mega_dmg={self.mothership_mega_weapon_damage} respawn={self.respawn_sec}s "
            f"bots={self.bot_count} skill={self.bot_skill:g} bot_dmg={self.bot_damage_mult:g}x "
            f"ri_delay={self.ri_delay_ms}ms"
        )
