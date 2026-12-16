"""Server-side AI Fleet player simulator for Fleet Command (Pocket Fleet 1.5.7 compatible).

Spawns AI pilots directly into human player slots (plid 1..19, strictly below
bot_player_id_start=20) so that:
  1. Every AI pilot appears individually on the in-game scoreboard (name, kills,
     deaths, ping), minimap, missile lock-on, and kill feed.
  2. Balanced team counts automatically disable the client's hidden legacy fake
     bots (plid >= 20), ensuring 100% of ships in the match are real or AI
     players shown on the scoreboard.
  3. Bots launch out of their team's live orbiting mothership and actively play
     match objectives:
       - Team Match / Beginner Match / Aerie Invasion: split into Assault
         (bombard enemy mothership with synced mshiphit damage), Interceptor
         (dogfight & lead shots), and Defender (protect home mothership).
       - Capture the Orb (gametype 3): Orb Runners grab enemy orb (rqst_orb)
         and fly it home to score (score_rqst_orb); Escorts/Retrievers return
         dropped friendly orbs (return_orb) and hunt enemy carriers.
       - All modes: retreat & dock at own mothership to repair when low HP,
         hunt nearby bonus packs, and slingshot back into battle.
"""

from __future__ import annotations

import logging
import math
import random
import time
from dataclasses import dataclass, field
from typing import Callable, Optional

from balance import BalanceConfig
from game_data import (
    RACE1_SHIP_DB,
    RACE2_SHIP_DB,
    RACE3_SHIP_DB,
    WEAPON1_DATABASE,
    WEAPON2_DATABASE,
    apply_ship_balance,
    apply_weapon_balance,
)

log = logging.getLogger("fleetcommand")

MAP_WIDTH = 2500.0
MAP_HEIGHT = 2500.0
MOTHERSHIP_LOOP_TIMER = 220000.0
MOTHERSHIP_ORBIT_RADIUS = MAP_WIDTH / 20.0 * 8.5  # Exact match to MainTimeline.run_this_mothership
MOTHERSHIP_HIT_RADIUS = 115.0
RAD90_OFFSET_DEG = (90.0 * 180.0 / math.pi) % 360.0  # 116.6201... deg

CALLSIGNS = [
    "Viper", "Nova", "Orion", "Spectre", "Helios", "Raptor",
    "Cobra", "Mantis", "Zenith", "Kestrel", "Draco", "Vortex",
    "Striker", "Blaze", "Titan", "Falcon", "Echo", "Sable",
    "Lynx", "Ares", "Zephyr", "Talon", "Reaper", "Cobalt",
]

AERIE_CALLSIGNS = [
    "Swarm", "Hive", "Vesp", "Chitin", "Scourge", "Brood",
    "Maw", "Nyx", "Stinger", "Venom", "Spore", "Pincer",
    "Carapace", "Locust", "Blight", "Fang", "Talon-X", "Queen",
]

CLASSES = ["enforcer", "ghost", "mechanic", "hyperjumper"]


def flash_vecx(spd: float, deg: float) -> float:
    return spd * math.cos(math.pi / 180.0 * deg - 90.0)


def flash_vecy(spd: float, deg: float) -> float:
    return spd * math.sin(math.pi / 180.0 * deg - 90.0)


def compass_angle(x1: float, y1: float, x2: float, y2: float) -> float:
    """Exact equivalent of MainTimeline.coffee_pack_calculate_angle (0=UP, 90=RIGHT)."""
    a = math.degrees(math.atan2(x2 - x1, y2 - y1)) * -1.0 - 180.0
    if a < 0.0:
        a += 360.0
    return a % 360.0


def aim_prt_rot(x1: float, y1: float, x2: float, y2: float) -> float:
    """Exact projectile rotation deg so flash_vecx/y(+spd, prt_rot) points from (x1,y1)->(x2,y2)."""
    return (math.degrees(math.atan2(y2 - y1, x2 - x1)) + RAD90_OFFSET_DEG) % 360.0


def shortest_angle_diff(cur: float, target: float) -> float:
    return (target - cur + 180.0) % 360.0 - 180.0


def seg_point_dist_sq(ax: float, ay: float, bx: float, by: float, px: float, py: float) -> float:
    """Squared distance from point (px, py) to line segment (ax, ay)->(bx, by)."""
    abx = bx - ax
    aby = by - ay
    denom = abx * abx + aby * aby
    if denom <= 1e-6:
        dx = px - ax
        dy = py - ay
        return dx * dx + dy * dy
    t = max(0.0, min(1.0, ((px - ax) * abx + (py - ay) * aby) / denom))
    cx = ax + t * abx
    cy = ay + t * aby
    dx = px - cx
    dy = py - cy
    return dx * dx + dy * dy


@dataclass
class HumanState:
    plid: int
    x: float = 1250.0
    y: float = 1250.0
    vx: float = 0.0
    vy: float = 0.0
    rot: float = 0.0
    hp: float = 100.0
    tmid: int = 0
    rcid: int = 0
    docked: int = 0
    last_killedby_seq: int = 0
    was_alive: bool = False
    last_pull_at: float = 0.0


@dataclass
class OrbState:
    orb_id: int
    place: str = "mship"  # "mship", "pl", "coor", "none"
    x: float = 1.0        # mship index (1|2), carrier plid, or map x
    y: float = 0.0        # map y when place == "coor"


@dataclass
class ActiveBonusPack:
    name: str
    db_id: int
    x: float
    y: float
    spawned_at: float
    expire_at: float
    claimed_by: int = 0


@dataclass
class Projectile:
    x: float
    y: float
    spd: float
    rot: float
    shooter_plid: int
    shooter_tmid: int
    damage: float
    weapon_type: int
    locked_plid: int
    homing_rot_speed: float
    expire_at: float
    splash_radius: float = 0.0
    target_mship_tmid: int = 0  # Non-zero if aimed at an enemy mothership


@dataclass
class BotPlayer:
    plid: int
    uid: int
    name: str
    tmid: int
    rcid: int
    ship_id: int
    hpmax: float
    hp: float
    max_speed: float
    rot_speed: float
    hit_radius: float
    weapon1_id: int
    weapon2_id: int
    player_class: str
    classicon: int
    rnkid: int
    ping: int
    role: str = "interceptor"  # "assault" | "interceptor" | "defender" | "runner" | "escort"
    x: float = 1250.0
    y: float = 1250.0
    rot: float = 0.0
    speed: float = 0.0
    vx: float = 0.0
    vy: float = 0.0
    tilt_y: float = 0.0
    alive: bool = True
    docked: int = 0
    retreating: bool = False
    dock_until: float = 0.0
    kills: int = 0
    deaths: int = 0
    respawn_at: float = 0.0
    fire1_at: float = 0.0
    fire2_at: float = 0.0
    burst_left: int = 0
    breakaway_until: float = 0.0
    evade_until: float = 0.0
    evade_dir: float = 1.0
    orb_action_cd: float = 0.0
    orbit_dir: float = 1.0
    orbit_switch_at: float = 0.0
    patrol_x: float = 1250.0
    patrol_y: float = 1250.0
    lasthit_list: list[int] = field(default_factory=list)
    launch_boost_until: float = 0.0
    launch_boost_speed: float = 0.0
    just_spawned: bool = True
    dirty_meta: bool = True


class RoomFleetAI:
    """Manages server-side AI players, objectives, and projectile hit detection for one GameRoom."""

    def __init__(
        self,
        room_id: int,
        gametype: int,
        target_bot_count: int,
        tms_fn: Callable[[], int],
        balance: Optional[BalanceConfig] = None,
        human_damage_scale: float = 1.0,
    ):
        self.room_id = room_id
        self.gametype = gametype  # 1=Aerie Invasion, 2=Team Match, 3=Capture the Orb, 4=Dogfight, 6=Beginner
        self.balance = balance or BalanceConfig.from_env()
        self.human_damage_scale = max(0.1, min(5.0, float(human_damage_scale)))
        self.target_bot_count = max(0, min(17, target_bot_count))
        self.tms_fn = tms_fn

        # Precompute balanced ship & weapon tables for bots matching active BalanceConfig
        self.race1_db = apply_ship_balance(RACE1_SHIP_DB, self.balance, for_human_client=False)
        self.race2_db = apply_ship_balance(RACE2_SHIP_DB, self.balance, for_human_client=False)
        self.race3_db = apply_ship_balance(RACE3_SHIP_DB, self.balance, for_human_client=False)
        self.w1_db = apply_weapon_balance(WEAPON1_DATABASE, self.balance)
        self.w2_db = apply_weapon_balance(WEAPON2_DATABASE, self.balance)

        self.bots: dict[int, BotPlayer] = {}
        self.humans: dict[int, HumanState] = {}
        self.projectiles: list[Projectile] = []
        self.bonus_packs: dict[str, ActiveBonusPack] = {}
        self.orbs: dict[int, OrbState] = {
            1: OrbState(orb_id=1, place="mship", x=1.0, y=0.0),
            2: OrbState(orb_id=2, place="mship", x=2.0, y=0.0),
        }
        self._used_names: set[str] = set()
        self._bp_seq = 0
        self._last_tick = time.monotonic()
        self._last_broadcast = 0.0
        self._last_meta_sync = self._last_tick - 2.2
        self._tick_counter = 0

    def apply_balance(self, new_balance: BalanceConfig, human_damage_scale: Optional[float] = None) -> None:
        """Hot-reload balance settings into this live room without kicking players."""
        self.balance = new_balance
        if human_damage_scale is not None:
            self.human_damage_scale = max(0.1, min(5.0, float(human_damage_scale)))
        self.target_bot_count = max(0, min(17, new_balance.bot_count))
        self.race1_db = apply_ship_balance(RACE1_SHIP_DB, new_balance, for_human_client=False)
        self.race2_db = apply_ship_balance(RACE2_SHIP_DB, new_balance, for_human_client=False)
        self.race3_db = apply_ship_balance(RACE3_SHIP_DB, new_balance, for_human_client=False)
        self.w1_db = apply_weapon_balance(WEAPON1_DATABASE, new_balance)
        self.w2_db = apply_weapon_balance(WEAPON2_DATABASE, new_balance)
        for bot in self.bots.values():
            db = self._ship_db(bot.rcid)
            row = db[min(bot.ship_id, len(db) - 1)]
            hp_ratio = (bot.hp / bot.hpmax) if bot.hpmax > 0 else 1.0
            bot.hpmax = float(row[3])
            bot.hp = min(bot.hpmax, max(1.0, bot.hpmax * hp_ratio)) if bot.alive else 0.0
            bot.rot_speed = float(row[4])
            bot.max_speed = float(row[5])
            bot.dirty_meta = True

    def snapshot(self) -> dict:
        """Compact telemetry snapshot for the Admin WebUI server overview."""
        return {
            "gametype": self.gametype,
            "bot_count": len(self.bots),
            "active_projectiles": len(self.projectiles),
            "active_pickups": len(self.bonus_packs),
            "orbs": {
                str(oid): {"place": o.place, "x": round(o.x, 1), "y": round(o.y, 1)}
                for oid, o in self.orbs.items()
            },
            "bots": [
                {
                    "plid": b.plid,
                    "name": b.name,
                    "tmid": b.tmid,
                    "rcid": b.rcid,
                    "role": b.role,
                    "hp": int(round(b.hp)),
                    "hpmax": int(round(b.hpmax)),
                    "kills": b.kills,
                    "deaths": b.deaths,
                    "alive": b.alive,
                    "docked": b.docked,
                }
                for b in sorted(self.bots.values(), key=lambda x: (x.tmid, -x.kills, x.name))
            ],
        }

    def _ship_db(self, rcid: int) -> list:
        if rcid == 1:
            return self.race1_db
        if rcid == 2:
            return self.race2_db
        return self.race3_db

    def _pick_name(self, aerie: bool = False) -> str:
        pool = AERIE_CALLSIGNS if aerie else CALLSIGNS
        avail = [n for n in pool if n not in self._used_names]
        name = random.choice(avail) if avail else (f"Hive{random.randint(10, 99)}" if aerie else f"Pilot{random.randint(10, 99)}")
        self._used_names.add(name)
        return name

    def _pick_role(self, tmid: int) -> str:
        if not self.balance.bot_objectives or self.gametype == 4:
            return "interceptor"
        team_bots = [b for b in self.bots.values() if b.tmid == tmid]
        counts: dict[str, int] = {}
        for b in team_bots:
            counts[b.role] = counts.get(b.role, 0) + 1

        if self.gametype == 3:  # Capture the Orb
            if counts.get("runner", 0) <= counts.get("escort", 0) and counts.get("runner", 0) <= counts.get("interceptor", 0):
                return "runner"
            if counts.get("escort", 0) <= counts.get("interceptor", 0):
                return "escort"
            return "interceptor"

        # Team Match (2), Beginner Match (6), Aerie Invasion (1): balanced assault / interceptor / defender mix
        if counts.get("assault", 0) <= counts.get("interceptor", 0):
            return "assault"
        if counts.get("defender", 0) * 2 < len(team_bots):
            return "defender"
        return "interceptor"

    def _mothership_pos(self, tmid: int) -> tuple[float, float]:
        """Exact orbiting coordinates of team 1/2 mothership matching MainTimeline.run_this_mothership."""
        tms = self.tms_fn()
        deg = 360.0 + (tms / (MOTHERSHIP_LOOP_TIMER / 360.0)) % 360.0
        if tmid == 2:
            deg -= 180.0
        mx = MAP_WIDTH * 0.5 + flash_vecx(MOTHERSHIP_ORBIT_RADIUS, deg)
        my = MAP_HEIGHT * 0.5 + flash_vecy(MOTHERSHIP_ORBIT_RADIUS, deg)
        return mx, my

    def _orb_pos(self, orb_id: int) -> Optional[tuple[float, float]]:
        orb = self.orbs.get(orb_id)
        if not orb:
            return None
        if orb.place == "mship":
            return self._mothership_pos(int(orb.x) if orb.x in (1, 2) else orb_id)
        if orb.place == "coor":
            return orb.x, orb.y
        if orb.place == "pl":
            return self._target_pos(int(orb.x))
        return None

    def _spawn_coords(self, tmid: int) -> tuple[float, float, float]:
        """Spawn inside the team's orbiting mothership facing inward toward the arena center."""
        mx, my = self._mothership_pos(tmid)
        x = mx + random.uniform(-10.0, 10.0)
        y = my + random.uniform(-10.0, 10.0)
        inward = compass_angle(mx, my, MAP_WIDTH * 0.5, MAP_HEIGHT * 0.5)
        rot = (inward + random.uniform(-20.0, 20.0)) % 360.0
        return x, y, rot

    def _apply_launch_slingshot(self, bot: BotPlayer, now: float):
        bot.launch_boost_until = now + random.uniform(0.75, 1.55)
        bot.launch_boost_speed = random.uniform(14.0, 28.0)

    def create_bot(self, plid: int, tmid: int) -> BotPlayer:
        role = self._pick_role(tmid)
        is_aerie = self.gametype == 1 and tmid == 2
        if is_aerie:
            rcid = 3
            db = self._ship_db(rcid)
            ship_id = random.randint(0, len(db) - 1)
        else:
            if self.gametype == 1:
                # Aerie Invasion Team 1 = Incorruptus + Omnitron Alliance
                rcid = random.choice([1, 2])
            else:
                rcid = 1 if tmid == 1 else 2
            db = self._ship_db(rcid)
            if self.gametype == 6:
                ship_id = random.choice([0, 1, 2, 3, 5, 7])  # Starter/light ships in Beginner Match
            elif role == "runner":
                ship_id = random.choice([1, 3, 7, 10])  # Fast interceptors & infiltrators
            elif role == "assault":
                ship_id = random.choice([4, 6, 8, 9, 12, 14, 15, 16])  # Heavy hitters & cruisers
            else:
                ship_id = random.choice([0, 2, 5, 7, 9, 10, 11, 13])
            ship_id = min(ship_id, len(db) - 1)

        row = db[ship_id]
        hpmax = float(row[3])
        rot_speed = float(row[4])
        max_speed = float(row[5])
        shield_size = float(row[8])
        hit_radius = max(28.0, shield_size * 0.58)

        w1_id = random.choice([0, 1, 2, 3, 4, 5, 6, 7, 8, 9])
        w2_id = random.choice([0, 1, 2, 3, 5, 6, 7])
        pclass = random.choice(CLASSES)
        cls_icon = 1 if pclass == "mechanic" else (2 if pclass == "hyperjumper" else 0)
        x, y, rot = self._spawn_coords(tmid)
        now = time.monotonic()

        bot = BotPlayer(
            plid=plid,
            uid=900000 + self.room_id * 100 + plid,
            name=self._pick_name(aerie=is_aerie),
            tmid=tmid,
            rcid=rcid,
            ship_id=ship_id,
            hpmax=hpmax,
            hp=hpmax,
            max_speed=max_speed,
            rot_speed=rot_speed,
            hit_radius=hit_radius,
            weapon1_id=w1_id,
            weapon2_id=w2_id,
            player_class=pclass,
            classicon=cls_icon,
            rnkid=random.randint(1, 14),
            ping=random.randint(14, 58),
            role=role,
            x=x,
            y=y,
            rot=rot,
            speed=max_speed * 2.1,
            alive=True,
            docked=0,
            fire1_at=now + random.uniform(1.6, 3.0),
            fire2_at=now + random.uniform(3.0, 6.0),
            orbit_dir=random.choice([-1.0, 1.0]),
            orbit_switch_at=now + random.uniform(2.5, 6.0),
            patrol_x=random.uniform(600.0, 1900.0),
            patrol_y=random.uniform(500.0, 2000.0),
            just_spawned=True,
            dirty_meta=True,
        )
        self._apply_launch_slingshot(bot, now)
        self.bots[plid] = bot
        return bot

    def desired_team_for_new_bot(self) -> int:
        t1 = sum(1 for b in self.bots.values() if b.tmid == 1)
        t2 = sum(1 for b in self.bots.values() if b.tmid == 2)
        for h in self.humans.values():
            if h.tmid == 1:
                t1 += 1
            elif h.tmid == 2:
                t2 += 1
        return 1 if t1 <= t2 else 2

    def remove_bot(self, plid: int) -> Optional[BotPlayer]:
        bot = self.bots.pop(plid, None)
        if bot:
            self._used_names.discard(bot.name)
        return bot

    def register_human(self, plid: int):
        if plid not in self.humans:
            self.humans[plid] = HumanState(plid=plid)

    def unregister_human(self, plid: int):
        self.humans.pop(plid, None)

    def format_bot_full_state(self, bot: BotPlayer, spawned_flag: int = 0) -> str:
        p = f"pl{bot.plid}"
        parts = [
            f"&{p}nm={bot.name}",
            f"&{p}tmid={bot.tmid}",
            f"&{p}rcid={bot.rcid}",
            f"&{p}ship_id={bot.ship_id}",
            f"&{p}hp={int(max(0, round(bot.hp)))}",
            f"&{p}hpmax={int(round(bot.hpmax))}",
            f"&{p}target_x={int(round(bot.x))}",
            f"&{p}target_y={int(round(bot.y))}",
            f"&{p}rot={round(bot.rot, 1)}",
            f"&{p}speed={round(-bot.speed, 2)}",
            f"&{p}speed_x={round(bot.vx, 2)}",
            f"&{p}speed_y={round(bot.vy, 2)}",
            f"&{p}3droty_tg={int(round(bot.tilt_y))}",
            f"&{p}docked={bot.docked}",
            f"&{p}kills={bot.kills}",
            f"&{p}deaths={bot.deaths}",
            f"&{p}rnkid={bot.rnkid}",
            f"&{p}class={bot.player_class}",
            f"&{p}classicon={bot.classicon}",
            f"&{p}ping={bot.ping}",
            f"&{p}alivetms={self.tms_fn()}",
        ]
        if spawned_flag:
            parts.append(f"&{p}spawned=1")
        return "".join(parts)

    def format_bot_tick_state(self, bot: BotPlayer) -> str:
        p = f"pl{bot.plid}"
        parts = [
            f"&{p}target_x={int(round(bot.x))}",
            f"&{p}target_y={int(round(bot.y))}",
            f"&{p}rot={round(bot.rot, 1)}",
            f"&{p}speed={round(-bot.speed, 2)}",
            f"&{p}speed_x={round(bot.vx, 2)}",
            f"&{p}speed_y={round(bot.vy, 2)}",
            f"&{p}3droty_tg={int(round(bot.tilt_y))}",
            f"&{p}hp={int(max(0, round(bot.hp)))}",
            f"&{p}docked={bot.docked}",
            f"&{p}alivetms={self.tms_fn()}",
        ]
        if bot.just_spawned:
            parts.append(f"&{p}spawned=1")
            bot.just_spawned = False
        if bot.dirty_meta:
            parts.extend([
                f"&{p}nm={bot.name}",
                f"&{p}tmid={bot.tmid}",
                f"&{p}rcid={bot.rcid}",
                f"&{p}ship_id={bot.ship_id}",
                f"&{p}hpmax={int(round(bot.hpmax))}",
                f"&{p}kills={bot.kills}",
                f"&{p}deaths={bot.deaths}",
                f"&{p}rnkid={bot.rnkid}",
                f"&{p}class={bot.player_class}",
                f"&{p}classicon={bot.classicon}",
                f"&{p}ping={bot.ping}",
            ])
            bot.dirty_meta = False
        return "".join(parts)

    def ingest_human_packet(self, plid: int, line: str) -> list[str]:
        """Parse human movement, team, orb updates, kills, and fired projectiles from a TCP state line."""
        hs = self.humans.get(plid)
        if hs is None:
            hs = HumanState(plid=plid)
            self.humans[plid] = hs

        kv: dict[str, str] = {}
        for item in line.split("&"):
            if "=" in item:
                k, v = item.split("=", 1)
                if k:
                    kv[k] = v

        p = f"pl{plid}"
        if f"{p}target_x" in kv:
            try:
                hs.x = float(kv[f"{p}target_x"])
            except ValueError:
                pass
        if f"{p}target_y" in kv:
            try:
                hs.y = float(kv[f"{p}target_y"])
            except ValueError:
                pass
        if f"{p}speed_x" in kv:
            try:
                hs.vx = float(kv[f"{p}speed_x"])
            except ValueError:
                pass
        if f"{p}speed_y" in kv:
            try:
                hs.vy = float(kv[f"{p}speed_y"])
            except ValueError:
                pass
        if f"{p}rot" in kv:
            try:
                hs.rot = float(kv[f"{p}rot"])
            except ValueError:
                pass
        if f"{p}hp" in kv:
            try:
                new_hp = float(kv[f"{p}hp"])
                if new_hp > 0:
                    hs.was_alive = True
                hs.hp = new_hp
            except ValueError:
                pass
        if f"{p}docked" in kv:
            try:
                hs.docked = int(float(kv[f"{p}docked"]))
            except ValueError:
                pass
        if kv.get(f"{p}spawned") == "1":
            hs.docked = 0
            hs.was_alive = True
            if hs.hp <= 0:
                hs.hp = 100.0

        # Track Capture the Orb state broadcast by master client
        for oid in (1, 2):
            if f"orb_{oid}_place" in kv:
                orb = self.orbs[oid]
                orb.place = kv[f"orb_{oid}_place"]
                if f"orb_{oid}_x" in kv:
                    try:
                        orb.x = float(kv[f"orb_{oid}_x"])
                    except ValueError:
                        pass
                if f"orb_{oid}_y" in kv:
                    try:
                        orb.y = float(kv[f"orb_{oid}_y"])
                    except ValueError:
                        pass

        extra_broadcasts: list[str] = []
        if f"{p}tmid" in kv:
            try:
                new_tmid = int(float(kv[f"{p}tmid"]))
                if new_tmid in (1, 2) and hs.tmid != new_tmid:
                    hs.tmid = new_tmid
                    extra_broadcasts.extend(self._rebalance_teams_if_needed())
            except ValueError:
                pass
        if f"{p}rcid" in kv:
            try:
                hs.rcid = int(float(kv[f"{p}rcid"]))
            except ValueError:
                pass

        # Credit AI bot kills on the scoreboard
        if f"{p}killedby" in kv:
            try:
                killer_id = int(float(kv[f"{p}killedby"]))
                if killer_id in self.bots and hs.was_alive:
                    hs.was_alive = False
                    kb = self.bots[killer_id]
                    kb.kills += 1
                    kb.dirty_meta = True
            except ValueError:
                pass

        # Track client-spawned bonus packs
        new_bp_cnt_s = kv.get("new_bp_counter")
        if new_bp_cnt_s:
            try:
                bp_cnt = min(5, int(float(new_bp_cnt_s)))
            except ValueError:
                bp_cnt = 0
            now = time.monotonic()
            for idx in range(1, bp_cnt + 1):
                bp_raw = kv.get(f"new_bp_{idx}")
                if not bp_raw:
                    continue
                bparts = bp_raw.split(":")
                if len(bparts) < 5:
                    continue
                try:
                    bp_db_id = int(float(bparts[0]))
                    bx = float(bparts[1])
                    by = float(bparts[2])
                    bp_name = bparts[3]
                    rocket_target = int(float(bparts[4]))
                except ValueError:
                    continue
                if bp_name and rocket_target == 0 and bp_name not in self.bonus_packs:
                    self.bonus_packs[bp_name] = ActiveBonusPack(
                        name=bp_name,
                        db_id=bp_db_id,
                        x=bx,
                        y=by,
                        spawned_at=now,
                        expire_at=now + 16.5,
                    )

        pulled_name = kv.get(f"{p}pull_bp", "")
        if pulled_name and pulled_name in self.bonus_packs:
            self.bonus_packs[pulled_name].claimed_by = plid

        # Track fired projectiles from human so they damage server-side AI bots
        prt_cnt_s = kv.get(f"{p}prt_cnt")
        if prt_cnt_s:
            try:
                cnt = min(16, int(float(prt_cnt_s)))
            except ValueError:
                cnt = 0
            now = time.monotonic()
            for idx in range(cnt):
                props_s = kv.get(f"{p}prt{idx}props")
                if not props_s:
                    continue
                parts = props_s.split(":")
                if len(parts) < 15:
                    continue
                try:
                    px = float(parts[0])
                    py = float(parts[1])
                    pspd = float(parts[2])
                    prot = float(parts[3])
                    shooter = int(float(parts[6]))
                    dmg = float(parts[7])
                    exp_r = float(parts[8])
                    timeout_ms = float(parts[9])
                    locked_id = int(float(parts[12]))
                    homing_spd = float(parts[13])
                    wtype = int(float(parts[14]))
                except ValueError:
                    continue
                if shooter == plid and dmg > 0:
                    self.projectiles.append(
                        Projectile(
                            x=px,
                            y=py,
                            spd=pspd,
                            rot=prot,
                            shooter_plid=plid,
                            shooter_tmid=hs.tmid if hs.tmid in (1, 2) else 1,
                            damage=dmg * self.human_damage_scale,
                            weapon_type=wtype,
                            locked_plid=locked_id,
                            homing_rot_speed=homing_spd,
                            expire_at=now + max(0.3, min(5.0, timeout_ms / 1000.0)),
                            splash_radius=max(0.0, min(240.0, exp_r)),
                        )
                    )

        return extra_broadcasts

    def _rebalance_teams_if_needed(self) -> list[str]:
        if self.gametype == 1:
            return []
        t1_bots = [b for b in self.bots.values() if b.tmid == 1]
        t2_bots = [b for b in self.bots.values() if b.tmid == 2]
        t1_h = sum(1 for h in self.humans.values() if h.tmid == 1)
        t2_h = sum(1 for h in self.humans.values() if h.tmid == 2)
        t1_total = len(t1_bots) + t1_h
        t2_total = len(t2_bots) + t2_h

        out: list[str] = []
        while t1_total - t2_total >= 2 and t1_bots:
            b = t1_bots.pop()
            self._switch_bot_team(b, 2)
            out.append(self.format_bot_full_state(b, spawned_flag=1))
            t1_total -= 1
            t2_total += 1
        while t2_total - t1_total >= 2 and t2_bots:
            b = t2_bots.pop()
            self._switch_bot_team(b, 1)
            out.append(self.format_bot_full_state(b, spawned_flag=1))
            t2_total -= 1
            t1_total += 1
        return out

    def _switch_bot_team(self, bot: BotPlayer, new_tmid: int):
        bot.tmid = new_tmid
        bot.rcid = 1 if new_tmid == 1 else 2
        bot.role = self._pick_role(new_tmid)
        bot.x, bot.y, bot.rot = self._spawn_coords(new_tmid)
        bot.hp = bot.hpmax
        bot.alive = True
        bot.docked = 0
        bot.retreating = False
        self._apply_launch_slingshot(bot, time.monotonic())
        bot.just_spawned = True
        bot.dirty_meta = True

    def _target_pos(self, plid: int) -> Optional[tuple[float, float]]:
        if plid in self.bots:
            b = self.bots[plid]
            if b.alive and b.docked == 0:
                return b.x, b.y
            return None
        if plid in self.humans:
            h = self.humans[plid]
            if h.hp > 0 and h.docked == 0:
                return h.x, h.y
        return None

    def _target_pos_vel(self, plid: int) -> Optional[tuple[float, float, float, float]]:
        if plid in self.bots:
            b = self.bots[plid]
            if b.alive and b.docked == 0:
                return b.x, b.y, b.vx, b.vy
            return None
        if plid in self.humans:
            h = self.humans[plid]
            if h.hp > 0 and h.docked == 0:
                return h.x, h.y, h.vx, h.vy
        return None

    def _find_best_enemy(
        self,
        bot: BotPlayer,
        max_dist: float = 1e9,
        anchor: Optional[tuple[float, float]] = None,
    ) -> Optional[tuple[int, float, float, float, float, float]]:
        """Return (plid, x, y, vx, vy, dist_from_bot) prioritizing nearby & priority targets."""
        best = None
        best_score = 1e18
        ax, ay = anchor if anchor is not None else (bot.x, bot.y)

        # Enemy orb carrier gets top priority in Capture the Orb
        enemy_carrier = 0
        if self.gametype == 3:
            my_orb = self.orbs.get(bot.tmid)
            if my_orb and my_orb.place == "pl":
                enemy_carrier = int(my_orb.x)

        for other in self.bots.values():
            if other.tmid == bot.tmid or not other.alive or other.docked != 0:
                continue
            d_bot = math.hypot(other.x - bot.x, other.y - bot.y)
            if d_bot > max_dist:
                continue
            d_ref = math.hypot(other.x - ax, other.y - ay)
            score = d_ref
            if other.plid == enemy_carrier:
                score *= 0.25
            elif other.hp < other.hpmax * 0.45:
                score *= 0.78  # Finish off wounded enemies
            if score < best_score:
                best_score = score
                best = (other.plid, other.x, other.y, other.vx, other.vy, d_bot)

        for h in self.humans.values():
            if h.tmid not in (1, 2) or h.tmid == bot.tmid or h.hp <= 0 or h.docked != 0:
                continue
            d_bot = math.hypot(h.x - bot.x, h.y - bot.y)
            if d_bot > max_dist:
                continue
            d_ref = math.hypot(h.x - ax, h.y - ay)
            # Treat human players fairly instead of dogpiling them
            score = d_ref * 0.96
            if h.plid == enemy_carrier:
                score *= 0.45
            if score < best_score:
                best_score = score
                best = (h.plid, h.x, h.y, h.vx, h.vy, d_bot)

        return best

    def _find_nearby_pickup(self, bot: BotPlayer, now: float, max_range: float) -> Optional[ActiveBonusPack]:
        best = None
        best_d = max_range
        for bp in self.bonus_packs.values():
            if bp.claimed_by != 0 or (now - bp.spawned_at) < 0.2:
                continue
            d = math.hypot(bp.x - bot.x, bp.y - bot.y)
            if d < best_d:
                best_d = d
                best = bp
        return best

    def _damage_bot(
        self,
        bot: BotPlayer,
        damage: float,
        shooter_plid: int,
        now: float,
        events: list[str],
        spawned_bps: list[ActiveBonusPack],
    ):
        if not bot.alive or damage <= 0:
            return
        if shooter_plid != bot.plid:
            if shooter_plid in bot.lasthit_list:
                bot.lasthit_list.remove(shooter_plid)
            bot.lasthit_list.append(shooter_plid)
            if len(bot.lasthit_list) > 4:
                bot.lasthit_list.pop(0)

        bot.hp = max(0.0, bot.hp - damage)
        if bot.hp > 0.0:
            # Broadcast immediate HP update so player sees instant shield/hull hit feedback!
            events.append(f"&pl{bot.plid}hp={int(max(1, round(bot.hp)))}")
            if now >= bot.evade_until and random.random() < (0.35 + 0.35 * self.balance.bot_skill):
                bot.evade_until = now + random.uniform(0.45, 0.85)
                bot.evade_dir = random.choice([-1.0, 1.0])
        if bot.hp <= 0.0:
            bot.alive = False
            bot.hp = 0.0
            bot.docked = 0
            bot.retreating = False
            bot.deaths += 1
            bot.respawn_at = now + max(1.0, float(self.balance.respawn_sec))
            bot.dirty_meta = True

            killer_id = bot.lasthit_list[-1] if bot.lasthit_list else shooter_plid
            if killer_id in self.bots:
                self.bots[killer_id].kills += 1
                self.bots[killer_id].dirty_meta = True

            lasthit_str = ",".join(str(x) for x in bot.lasthit_list)
            p = f"pl{bot.plid}"
            events.append(
                f"&{p}hp=0&{p}deaths={bot.deaths}&{p}killedby={killer_id}&{p}lasthit_str={lasthit_str}"
            )
            bot.lasthit_list.clear()

            if random.random() < self.balance.bot_pickup_drop_chance:
                self._bp_seq += 1
                bp_db_id = random.choices([0, 1, 2], weights=[10, 5, 2], k=1)[0]
                bp_name = f"bp_s_{self.room_id}_{self._bp_seq}"
                bx = int(max(80, min(MAP_WIDTH - 80, bot.x + random.uniform(-25, 25))))
                by = int(max(80, min(MAP_HEIGHT - 80, bot.y + random.uniform(-25, 25))))
                bp = ActiveBonusPack(
                    name=bp_name,
                    db_id=bp_db_id,
                    x=float(bx),
                    y=float(by),
                    spawned_at=now,
                    expire_at=now + 16.5,
                )
                self.bonus_packs[bp_name] = bp
                spawned_bps.append(bp)

    def _fire_weapons_at(
        self,
        bot: BotPlayer,
        tx: float,
        ty: float,
        tvx: float,
        tvy: float,
        dist: float,
        tgt_plid: int,
        target_mship_tmid: int,
        now: float,
        tms: int,
        fired_packets: list[str],
    ):
        """Fire primary cannon bursts and secondary missiles tuned by balance.bot_skill."""
        skill = self.balance.bot_skill * (0.68 if self.gametype == 6 else 1.0)
        w = self.w1_db[bot.weapon1_id]
        pspd = float(w[5])

        # Compute predicted intercept point for both aim check and firing
        lead_factor = 0.25 + 0.65 * skill
        lead_t = min(0.65, dist / max(120.0, pspd * 20.0)) * lead_factor if target_mship_tmid == 0 else 0.0
        lx = tx + tvx * lead_t * 18.0
        ly = ty + tvy * lead_t * 18.0

        ang_to_tgt = compass_angle(bot.x, bot.y, lx, ly)
        aim_err = abs(shortest_angle_diff(bot.rot, ang_to_tgt))

        w1_range = 520.0 + 180.0 * skill
        w1_cone = 26.0 + 16.0 * skill
        if dist < w1_range and aim_err < w1_cone and now >= bot.fire1_at:
            prt_kind = w[1][bot.rcid - 1]
            dmg = float(w[2]) * self.balance.bot_damage_mult
            timeout_ms = int(w[3])
            spread = float(w[4]) + max(0.5, 9.5 - 8.2 * skill)
            exp_r = int(w[7])
            trail = int(w[11])
            behav = w[15][bot.rcid - 1]

            prot = (aim_prt_rot(bot.x, bot.y, lx, ly) + random.uniform(-spread, spread)) % 360.0

            p = f"pl{bot.plid}"
            props = (
                f"{int(round(bot.x))}:{int(round(bot.y))}:{pspd:.1f}:{prot:.1f}:"
                f"{prt_kind}:{tms}:{bot.plid}:{dmg:.1f}:{exp_r}:{timeout_ms}:0:{trail}:0:0:1:{behav}"
            )
            fired_packets.append(f"&{p}prt_cnt=1&{p}tmid={bot.tmid}&{p}prt0props={props}")
            self.projectiles.append(
                Projectile(
                    x=bot.x,
                    y=bot.y,
                    spd=pspd,
                    rot=prot,
                    shooter_plid=bot.plid,
                    shooter_tmid=bot.tmid,
                    damage=dmg,
                    weapon_type=1,
                    locked_plid=0,
                    homing_rot_speed=0.0,
                    expire_at=now + timeout_ms / 1000.0,
                    splash_radius=float(exp_r),
                    target_mship_tmid=target_mship_tmid,
                )
            )
            # Fire punchy 3-6 round bursts at crisp weapon cadence, with short recovery
            base_delay = max(0.13, float(w[10]) / 1000.0)
            if bot.burst_left <= 0:
                bot.burst_left = random.randint(3, 4 + int(skill * 3))
            bot.burst_left -= 1
            if bot.burst_left > 0:
                bot.fire1_at = now + base_delay * (1.15 - 0.30 * skill)
            else:
                pause_lo = 0.68 - 0.36 * skill
                pause_hi = 1.20 - 0.55 * skill
                bot.fire1_at = now + max(0.22, random.uniform(pause_lo, pause_hi))

        if dist < (620.0 + 180.0 * skill) and aim_err < 48.0 and now >= bot.fire2_at:
            w2 = self.w2_db[bot.weapon2_id]
            prt_kind = w2[1][bot.rcid - 1]
            dmg = float(w2[2]) * self.balance.bot_damage_mult * 0.90
            timeout_ms = int(w2[3])
            pspd2 = float(w2[5])
            exp_r = int(w2[7])
            trail = int(w2[11])
            homing = float(w2[12]) * (0.72 + 0.28 * skill)
            behav = w2[15][bot.rcid - 1]
            prot = (aim_prt_rot(bot.x, bot.y, tx, ty) + random.uniform(-6.0, 6.0)) % 360.0
            # Negative locked_id locks onto enemy mothership (-1 or -2) in client protocol!
            lock_val = -target_mship_tmid if target_mship_tmid else tgt_plid

            p = f"pl{bot.plid}"
            props = (
                f"{int(round(bot.x))}:{int(round(bot.y))}:{pspd2:.1f}:{prot:.1f}:"
                f"{prt_kind}:{tms}:{bot.plid}:{dmg:.1f}:{exp_r}:{timeout_ms}:0:{trail}:"
                f"{lock_val}:{homing:.1f}:2:{behav}"
            )
            fired_packets.append(f"&{p}prt_cnt=1&{p}tmid={bot.tmid}&{p}prt0props={props}")
            self.projectiles.append(
                Projectile(
                    x=bot.x,
                    y=bot.y,
                    spd=pspd2,
                    rot=prot,
                    shooter_plid=bot.plid,
                    shooter_tmid=bot.tmid,
                    damage=dmg,
                    weapon_type=2,
                    locked_plid=tgt_plid,
                    homing_rot_speed=homing,
                    expire_at=now + timeout_ms / 1000.0,
                    splash_radius=float(exp_r),
                    target_mship_tmid=target_mship_tmid,
                )
            )
            msl_lo = 5.8 - 2.8 * skill
            msl_hi = 10.0 - 4.4 * skill
            bot.fire2_at = now + max(2.2, random.uniform(msl_lo, msl_hi))

    def step(self) -> list[str]:
        """Advance AI fleet, objectives, pickups & projectiles."""
        now = time.monotonic()
        dt = min(0.12, max(0.01, now - self._last_tick))
        self._last_tick = now
        self._tick_counter += 1
        ticks = dt * 20.0  # Flash time_based units (20 ticks/sec)

        events: list[str] = []
        spawned_bps: list[ActiveBonusPack] = []
        fired_packets: list[str] = []

        mship_pos = {1: self._mothership_pos(1), 2: self._mothership_pos(2)}
        # Accumulate bot mothership damage this tick: {(shooter_plid, mship_tmid): total_dmg}
        mship_hits: dict[tuple[int, int], float] = {}

        # 1. Step active projectiles & swept segment hit detection on bots + enemy motherships
        alive_projs: list[Projectile] = []
        for prj in self.projectiles:
            if now >= prj.expire_at:
                continue
            if prj.homing_rot_speed > 0 and (prj.target_mship_tmid in (1, 2) or prj.locked_plid > 0):
                tpos = None
                if prj.target_mship_tmid in (1, 2):
                    tpos = mship_pos[prj.target_mship_tmid]
                elif prj.locked_plid > 0:
                    tpos = self._target_pos(prj.locked_plid)
                if tpos is not None:
                    desired = aim_prt_rot(prj.x, prj.y, tpos[0], tpos[1])
                    diff = shortest_angle_diff(prj.rot, desired)
                    max_turn = prj.homing_rot_speed * ticks
                    prj.rot = (prj.rot + max(-max_turn, min(max_turn, diff))) % 360.0

            prev_x, prev_y = prj.x, prj.y
            prj.x += flash_vecx(prj.spd, prj.rot) * ticks
            prj.y += flash_vecy(prj.spd, prj.rot) * ticks

            if prj.x < -100 or prj.x > MAP_WIDTH + 100 or prj.y < -100 or prj.y > MAP_HEIGHT + 100:
                continue

            # Check bot projectile hitting enemy mothership (syncs mshiphit to master client!)
            # Scale bot-vs-mothership chip damage (0.45x in rebalanced) so fleet battles last
            # multiple intense waves and human pushes decide the match rather than bots melting bases.
            if prj.shooter_plid in self.bots and self.gametype in (1, 2, 6):
                enemy_tm = 2 if prj.shooter_tmid == 1 else 1
                emx, emy = mship_pos[enemy_tm]
                if seg_point_dist_sq(prev_x, prev_y, prj.x, prj.y, emx, emy) <= MOTHERSHIP_HIT_RADIUS * MOTHERSHIP_HIT_RADIUS:
                    mship_scale = 0.55 if self.balance.mode == "custom" else 0.75
                    key = (prj.shooter_plid, enemy_tm)
                    mship_hits[key] = mship_hits.get(key, 0.0) + prj.damage * mship_scale
                    continue

            is_human_shot = prj.shooter_plid in self.humans
            hit_bonus = 14.0 if is_human_shot else 4.0
            hit_bot: Optional[BotPlayer] = None
            best_d2 = 1e18
            for bot in self.bots.values():
                if not bot.alive or bot.docked != 0 or bot.tmid == prj.shooter_tmid:
                    continue
                rad = bot.hit_radius + hit_bonus
                d2 = seg_point_dist_sq(prev_x, prev_y, prj.x, prj.y, bot.x, bot.y)
                if d2 <= rad * rad and d2 < best_d2:
                    best_d2 = d2
                    hit_bot = bot

            if hit_bot is not None:
                self._damage_bot(hit_bot, prj.damage, prj.shooter_plid, now, events, spawned_bps)
                if prj.splash_radius > 20.0:
                    sr2 = prj.splash_radius * prj.splash_radius
                    for other in self.bots.values():
                        if other is hit_bot or not other.alive or other.tmid == prj.shooter_tmid:
                            continue
                        dx = other.x - prj.x
                        dy = other.y - prj.y
                        d2 = dx * dx + dy * dy
                        if d2 <= sr2:
                            falloff = max(0.35, 1.0 - math.sqrt(d2) / prj.splash_radius)
                            self._damage_bot(other, prj.damage * falloff, prj.shooter_plid, now, events, spawned_bps)
                continue

            alive_projs.append(prj)

        # Emit synced mshiphit packets for bot damage against enemy motherships
        for (shooter_plid, mship_tm), dmg in mship_hits.items():
            dmg_i = max(1, int(round(dmg)))
            # MainTimeline expects pl{id}mshiphit.split(":")[mship_array_id] -> ":dmg" for 1, "::dmg" for 2
            payload_val = f":{dmg_i}" if mship_tm == 1 else f"::{dmg_i}"
            events.append(f"&pl{shooter_plid}mshiphit={payload_val}")

        if spawned_bps:
            batch = spawned_bps[:5]
            bp_fields = "".join(
                f"&new_bp_{idx}={bp.db_id}:{int(bp.x)}:{int(bp.y)}:{bp.name}:0"
                for idx, bp in enumerate(batch, 1)
            )
            events.append(f"{bp_fields}&new_bp_counter={len(batch)}")

        # 1b. Bonus pack expiration & proximity pickup (humans + bots)
        if self.bonus_packs:
            expired = [k for k, bp in self.bonus_packs.items() if now >= bp.expire_at]
            for k in expired:
                del self.bonus_packs[k]
            for bp in list(self.bonus_packs.values()):
                if bp.claimed_by != 0 or (now - bp.spawned_at) < 0.15:
                    continue
                claimed = False
                for h in self.humans.values():
                    if h.hp <= 0 or h.docked != 0 or (now - h.last_pull_at) < 0.15:
                        continue
                    if abs(h.x - bp.x) <= 135.0 and abs(h.y - bp.y) <= 135.0:
                        bp.claimed_by = h.plid
                        h.last_pull_at = now
                        events.append(f"&pl{h.plid}pull_bp={bp.name}")
                        claimed = True
                        break
                if claimed:
                    continue
                for bot in self.bots.values():
                    if not bot.alive or bot.docked != 0:
                        continue
                    if abs(bot.x - bp.x) <= 95.0 and abs(bot.y - bp.y) <= 95.0:
                        bp.claimed_by = bot.plid
                        if bp.db_id in (1, 2):  # Shield or combo pack heals the bot
                            bot.hp = min(bot.hpmax, bot.hp + bot.hpmax * 0.45)
                        events.append(f"&pl{bot.plid}pull_bp={bp.name}")
                        break

        if len(alive_projs) > 250:
            alive_projs = alive_projs[-250:]
        self.projectiles = alive_projs

        # 2. Step each AI ship (respawn, docking repair, slingshot, objectives, combat)
        tms = self.tms_fn()
        for bot in self.bots.values():
            my_mx, my_my = mship_pos[bot.tmid]
            enemy_tm = 2 if bot.tmid == 1 else 1
            en_mx, en_my = mship_pos[enemy_tm]

            # Respawn inside own orbiting mothership
            if not bot.alive:
                if now >= bot.respawn_at:
                    bot.x, bot.y, bot.rot = self._spawn_coords(bot.tmid)
                    bot.hp = bot.hpmax
                    bot.alive = True
                    bot.docked = 0
                    bot.retreating = False
                    self._apply_launch_slingshot(bot, now)
                    bot.just_spawned = True
                    bot.dirty_meta = True
                    bot.lasthit_list.clear()
                    events.append(self.format_bot_full_state(bot, spawned_flag=1))
                continue

            # Currently docked repairing inside own mothership
            if bot.docked == 1:
                bot.x, bot.y = my_mx, my_my
                bot.vx = 0.0
                bot.vy = 0.0
                bot.speed = 0.0
                bot.hp = min(bot.hpmax, bot.hp + bot.hpmax * 0.45 * dt)
                if now >= bot.dock_until and bot.hp >= bot.hpmax * 0.95:
                    bot.hp = bot.hpmax
                    bot.docked = 0
                    bot.retreating = False
                    inward = compass_angle(my_mx, my_my, MAP_WIDTH * 0.5, MAP_HEIGHT * 0.5)
                    bot.rot = (inward + random.uniform(-22.0, 22.0)) % 360.0
                    self._apply_launch_slingshot(bot, now)
                    bot.just_spawned = True
                    events.append(self.format_bot_full_state(bot, spawned_flag=1))
                continue

            # Slingshot launch burst out of mothership
            if now < bot.launch_boost_until:
                rem = max(0.0, bot.launch_boost_until - now)
                bot.speed = max(bot.max_speed, bot.max_speed + (bot.launch_boost_speed - bot.max_speed) * min(1.0, rem))
                bot.vx = flash_vecx(-bot.speed, bot.rot - 153.0)
                bot.vy = flash_vecy(-bot.speed, bot.rot - 153.0)
                bot.x = max(60.0, min(MAP_WIDTH - 60.0, bot.x + bot.vx * ticks))
                bot.y = max(60.0, min(MAP_HEIGHT - 60.0, bot.y + bot.vy * ticks))
                bot.tilt_y = 0.0
                continue

            # Slow out-of-combat shield regen
            if bot.hp < bot.hpmax:
                bot.hp = min(bot.hpmax, bot.hp + 0.5 * dt)

            if now >= bot.orbit_switch_at:
                bot.orbit_dir = -bot.orbit_dir
                bot.orbit_switch_at = now + random.uniform(2.5, 6.5)

            carrying_orb_id = 0
            if self.gametype == 3:
                en_orb = self.orbs[enemy_tm]
                if en_orb.place == "pl" and int(en_orb.x) == bot.plid:
                    carrying_orb_id = enemy_tm

            # Decide whether to retreat to own mothership for repairs (stay in fights longer!)
            if self.balance.bot_objectives and carrying_orb_id == 0:
                if not bot.retreating and bot.hp < bot.hpmax * 0.22:
                    bot.retreating = True
                elif bot.retreating and bot.hp > bot.hpmax * 0.70:
                    bot.retreating = False

            desired_rot = bot.rot
            desired_speed = bot.max_speed
            fire_target = None  # (tx, ty, tvx, tvy, dist, tgt_plid, mship_tm)

            # --- Objective & Navigation State Machine ---
            def _dogfight_steer(tid: int, tx: float, ty: float, tvx: float, tvy: float, dist: float) -> tuple[float, float]:
                """Aggressive lead-pursuit fighter steering with snappy short breakaways."""
                lead_t = min(0.45, dist / 380.0)
                ang = compass_angle(bot.x, bot.y, tx + tvx * lead_t * 14.0, ty + tvy * lead_t * 14.0)
                if dist < 105.0 and now >= bot.breakaway_until:
                    bot.breakaway_until = now + random.uniform(0.50, 0.80)
                    bot.orbit_dir = random.choice([-1.0, 1.0])
                if now < bot.breakaway_until:
                    return (ang + bot.orbit_dir * 102.0) % 360.0, bot.max_speed
                if now < bot.evade_until and dist < 440.0:
                    return (ang + bot.evade_dir * 24.0) % 360.0, bot.max_speed
                if dist < 230.0:
                    return (ang + bot.orbit_dir * 10.0) % 360.0, bot.max_speed * 0.98
                return ang, bot.max_speed

            if carrying_orb_id != 0:
                # CARRYING ENEMY ORB: sprint home to our mothership & score!
                d_home = math.hypot(my_mx - bot.x, my_my - bot.y)
                desired_rot = compass_angle(bot.x, bot.y, my_mx, my_my)
                if now < bot.evade_until and d_home > 240.0:
                    desired_rot = (desired_rot + bot.evade_dir * 22.0) % 360.0
                desired_speed = bot.max_speed
                if d_home <= 165.0 and now >= bot.orb_action_cd:
                    events.append(f"&pl{bot.plid}score_rqst_orb={carrying_orb_id}")
                    bot.orb_action_cd = now + 0.9
                near_e = self._find_best_enemy(bot, max_dist=500.0)
                if near_e:
                    fire_target = (near_e[1], near_e[2], near_e[3], near_e[4], near_e[5], near_e[0], 0)

            elif bot.retreating:
                # RETREAT & DOCK AT OWN MOTHERSHIP
                d_home = math.hypot(my_mx - bot.x, my_my - bot.y)
                desired_rot = compass_angle(bot.x, bot.y, my_mx, my_my)
                desired_speed = bot.max_speed
                if d_home <= 105.0:
                    bot.docked = 1
                    bot.dock_until = now + 2.2
                    bot.vx = 0.0
                    bot.vy = 0.0
                    bot.speed = 0.0
                    continue

            else:
                # Check nearby bonus pack pickup (especially when damaged)
                bp_range = 520.0 if bot.hp < bot.hpmax * 0.72 else 300.0
                near_bp = self._find_nearby_pickup(bot, now, bp_range) if self.balance.bot_objectives else None

                if near_bp is not None:
                    desired_rot = compass_angle(bot.x, bot.y, near_bp.x, near_bp.y)
                    desired_speed = bot.max_speed
                    near_e = self._find_best_enemy(bot, max_dist=520.0)
                    if near_e:
                        fire_target = (near_e[1], near_e[2], near_e[3], near_e[4], near_e[5], near_e[0], 0)

                elif self.gametype == 3 and self.balance.bot_objectives:
                    # CAPTURE THE ORB OBJECTIVES
                    my_orb = self.orbs[bot.tmid]
                    en_orb = self.orbs[enemy_tm]
                    if bot.role == "escort" and my_orb.place == "coor":
                        # Return dropped friendly orb
                        d_orb = math.hypot(my_orb.x - bot.x, my_orb.y - bot.y)
                        desired_rot = compass_angle(bot.x, bot.y, my_orb.x, my_orb.y)
                        if d_orb <= 135.0 and now >= bot.orb_action_cd:
                            events.append(f"&pl{bot.plid}return_orb={bot.tmid}")
                            bot.orb_action_cd = now + 0.9
                        near_e = self._find_best_enemy(bot, max_dist=560.0)
                        if near_e:
                            fire_target = (near_e[1], near_e[2], near_e[3], near_e[4], near_e[5], near_e[0], 0)
                    elif bot.role == "escort" and en_orb.place == "pl" and int(en_orb.x) != bot.plid:
                        # Bodyguard friendly orb carrier (human or bot)!
                        cpos = self._target_pos(int(en_orb.x))
                        if cpos:
                            threat = self._find_best_enemy(bot, max_dist=650.0, anchor=cpos)
                            if threat:
                                tid, tx, ty, tvx, tvy, dist = threat
                                desired_rot, desired_speed = _dogfight_steer(tid, tx, ty, tvx, tvy, dist)
                                fire_target = (tx, ty, tvx, tvy, dist, tid, 0)
                            else:
                                desired_rot = compass_angle(bot.x, bot.y, cpos[0], cpos[1])
                    elif bot.role == "runner" and en_orb.place != "pl":
                        opos = self._orb_pos(enemy_tm)
                        if opos:
                            ox, oy = opos
                            d_orb = math.hypot(ox - bot.x, oy - bot.y)
                            desired_rot = compass_angle(bot.x, bot.y, ox, oy)
                            if d_orb <= 135.0 and now >= bot.orb_action_cd:
                                events.append(f"&pl{bot.plid}rqst_orb={enemy_tm}")
                                bot.orb_action_cd = now + 0.9
                        near_e = self._find_best_enemy(bot, max_dist=520.0)
                        if near_e:
                            fire_target = (near_e[1], near_e[2], near_e[3], near_e[4], near_e[5], near_e[0], 0)
                    else:
                        tgt = self._find_best_enemy(bot)
                        if tgt:
                            tid, tx, ty, tvx, tvy, dist = tgt
                            desired_rot, desired_speed = _dogfight_steer(tid, tx, ty, tvx, tvy, dist)
                            fire_target = (tx, ty, tvx, tvy, dist, tid, 0)

                elif self.gametype in (1, 2, 6) and self.balance.bot_objectives and bot.role == "assault":
                    # MOTHERSHIP ASSAULT ROLE: bombing passes directly at the enemy mothership!
                    d_em = math.hypot(en_mx - bot.x, en_my - bot.y)
                    close_enemy = self._find_best_enemy(bot, max_dist=340.0)
                    if close_enemy and d_em > 480.0:
                        tid, tx, ty, tvx, tvy, dist = close_enemy
                        desired_rot, desired_speed = _dogfight_steer(tid, tx, ty, tvx, tvy, dist)
                        fire_target = (tx, ty, tvx, tvy, dist, tid, 0)
                    else:
                        ang_m = compass_angle(bot.x, bot.y, en_mx, en_my)
                        if d_em < 185.0 and now >= bot.breakaway_until:
                            bot.breakaway_until = now + random.uniform(1.0, 1.45)
                            bot.orbit_dir = random.choice([-1.0, 1.0])
                        if now < bot.breakaway_until:
                            desired_rot = (ang_m + bot.orbit_dir * 115.0) % 360.0
                            desired_speed = bot.max_speed
                        else:
                            desired_rot = (ang_m + bot.orbit_dir * (10.0 if d_em < 360.0 else 0.0)) % 360.0
                            desired_speed = bot.max_speed * (0.85 if d_em < 320.0 else 1.0)
                        if d_em < 660.0:
                            fire_target = (en_mx, en_my, 0.0, 0.0, d_em, 0, enemy_tm)
                        elif close_enemy:
                            tid, tx, ty, tvx, tvy, dist = close_enemy
                            fire_target = (tx, ty, tvx, tvy, dist, tid, 0)

                elif self.gametype in (1, 2, 6) and self.balance.bot_objectives and bot.role == "defender":
                    # HOME MOTHERSHIP DEFENDER: intercept attackers near our mothership
                    threat = self._find_best_enemy(bot, max_dist=1050.0, anchor=(my_mx, my_my))
                    if threat and math.hypot(threat[1] - my_mx, threat[2] - my_my) < 920.0:
                        tid, tx, ty, tvx, tvy, dist = threat
                        desired_rot, desired_speed = _dogfight_steer(tid, tx, ty, tvx, tvy, dist)
                        fire_target = (tx, ty, tvx, tvy, dist, tid, 0)
                    else:
                        d_home = math.hypot(my_mx - bot.x, my_my - bot.y)
                        ang_h = compass_angle(bot.x, bot.y, my_mx, my_my)
                        if d_home > 400.0:
                            desired_rot = ang_h
                        else:
                            desired_rot = (ang_h + bot.orbit_dir * 78.0) % 360.0
                            desired_speed = bot.max_speed * 0.85

                else:
                    # INTERCEPTOR / DOGFIGHTER: hunt enemy ships across the arena
                    tgt = self._find_best_enemy(bot)
                    if tgt:
                        tid, tx, ty, tvx, tvy, dist = tgt
                        desired_rot, desired_speed = _dogfight_steer(tid, tx, ty, tvx, tvy, dist)
                        fire_target = (tx, ty, tvx, tvy, dist, tid, 0)
                    else:
                        dxp = bot.patrol_x - bot.x
                        dyp = bot.patrol_y - bot.y
                        if dxp * dxp + dyp * dyp < 180.0 * 180.0:
                            bot.patrol_x = random.uniform(450.0, 2050.0)
                            bot.patrol_y = random.uniform(450.0, 2050.0)
                        desired_rot = compass_angle(bot.x, bot.y, bot.patrol_x, bot.patrol_y)
                        desired_speed = bot.max_speed * 0.88

            # Soft map boundary only near true wall (65px) so bots never bounce off orbiting motherships (min 187.5px)!
            margin = 65.0
            if bot.x < margin or bot.x > MAP_WIDTH - margin or bot.y < margin or bot.y > MAP_HEIGHT - margin:
                desired_rot = compass_angle(bot.x, bot.y, MAP_WIDTH * 0.5, MAP_HEIGHT * 0.5)

            skill = self.balance.bot_skill
            diff = shortest_angle_diff(bot.rot, desired_rot)
            turn_mult = 0.72 + 0.28 * skill
            max_turn = bot.rot_speed * turn_mult * ticks
            turn_step = max(-max_turn, min(max_turn, diff))
            bot.rot = (bot.rot + turn_step) % 360.0
            bot.tilt_y = max(-45.0, min(45.0, diff * 0.8))

            speed_mult = 0.86 + 0.14 * skill
            bot.speed = desired_speed * speed_mult
            bot.vx = flash_vecx(-bot.speed, bot.rot - 153.0)
            bot.vy = flash_vecy(-bot.speed, bot.rot - 153.0)
            bot.x = max(35.0, min(MAP_WIDTH - 35.0, bot.x + bot.vx * ticks))
            bot.y = max(35.0, min(MAP_HEIGHT - 35.0, bot.y + bot.vy * ticks))

            if fire_target is not None:
                ftx, fty, ftvx, ftvy, fdist, ftid, fmship = fire_target
                self._fire_weapons_at(bot, ftx, fty, ftvx, ftvy, fdist, ftid, fmship, now, tms, fired_packets)

        out: list[str] = []
        if events:
            out.extend(events)

        if now - self._last_meta_sync >= 3.0:
            self._last_meta_sync = now
            for bot in self.bots.values():
                bot.ping = max(12, min(75, bot.ping + random.randint(-3, 3)))
                bot.dirty_meta = True

        if now - self._last_broadcast >= 0.095 and self.bots:
            self._last_broadcast = now
            bot_list = list(self.bots.values())
            for i in range(0, len(bot_list), 4):
                chunk = "".join(self.format_bot_tick_state(b) for b in bot_list[i : i + 4])
                if chunk:
                    out.append(chunk)

        if fired_packets:
            out.extend(fired_packets)

        return out
