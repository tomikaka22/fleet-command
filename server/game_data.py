"""Pocket Fleet 1.5.7 game databases and client_config defaults.

Base tables preserve authentic 2012 Pocket Fleet 1.5.7 archival stat ranges
(strictly fitting ship_stats_min/max_array and weapon_stats_min/max_array in
pocketfleet.swf) and KP unlock progression. Balance adjustments are applied
dynamically from BalanceConfig so archival vs. rebalanced presets can be
toggled cleanly at runtime via environment variables.

All sprite/frame IDs and array field schemas were verified against pocketfleet.swf:
- Ships (p_ship_holder_355 / ship_thumbs_140):
    Incorruptus: frames 1..6, 9..19
    Omnitron:    frames 50..55, 58..68
    Aerie:       frames 100..106
  Row schema (14 fields):
    [0]  graphic_id (int)
    [1]  name (str)
    [2]  energy (int, archival 15000..45000)
    [3]  hp / shield (int, archival 40..210)
    [4]  rotation_speed (float, archival 4.5..8.0)
    [5]  max_speed (float, archival 3.0..5.3)
    [6]  unlock_kp (int)
    [7]  expansion_id (str, "" = base)
    [8]  shield_size (int, hitbox diameter)
    [9]  ship_type (str, "ship")
    [10] bot_speech_array (list[str])
    [11] kp_reward (int)
    [12] selectable (int: 1 = show in ship selection menu, 0 = hidden)
    [13] min_version (int, 0)

- Weapons (weapon1_database = primary cannons, weapon2_database = secondary missiles):
    Incorruptus frames/prt_obj: 1..31
    Omnitron frames/prt_obj:    50..80
    Aerie prt_obj:              101..104
  Row schema (17 fields):
    [0]  [inc_name, omni_name, aerie_name]
    [1]  [inc_prt_kind, omni_prt_kind, aerie_prt_kind]
    [2]  damage (float, archival <= 90)
    [3]  timeout (int, projectile lifetime ms)
    [4]  accuracy / spread (float)
    [5]  speed (int, archival <= 22)
    [6]  item_type (int: 0 required so create_particle inserts into prt_array)
    [7]  explosion_radius (int, archival <= 120)
    [8]  energy_cost (int, archival <= 1200)
    [9]  sfx_arrays ([[inc...], [omni...], [aerie...]])
    [10] fire_rate_ms (int, archival <= 800 for w1)
    [11] trail_flag (int)
    [12] homing_rot_speed (float)
    [13] unlock_kp (int)
    [14] expansion_id (str)
    [15] [inc_behaviour, omni_behaviour, aerie_behaviour]
    [16] min_version (int, 0)

- Class modules (child sprite 713: Incorruptus 1..9, Omnitron 50..58):
  Row schema (8 fields):
    [0] name (str)
    [1] [inc_icon_frame, omni_icon_frame, aerie_icon_frame]
    [2] type (str: turret|stern_shield|cloak|emp|ftl|radar|energy_pack|shield_pack|combo_pack)
    [3] description (str)
    [4] params ("key:val-key2:val2")
    [5] unlock_kp (int)
    [6] expansion_id (str)
    [7] stats_display (list of 4 [label, prop_key] pairs for text_gui_stat0..3)
"""

from __future__ import annotations

import copy
import json
from typing import Optional

from balance import BalanceConfig

# Archival Incorruptus playable ships (frames 1..6, 9..19) — original 2012 stat ranges
RACE1_SHIP_DB = [
    [1,  "Knight",      22000,  75, 6.2, 4.1,    0, "",            44, "ship", [], 1, 1, 0],
    [2,  "Valkyrie",    24000,  65, 7.2, 4.7,   40, "",            42, "ship", [], 1, 1, 0],
    [3,  "Crusader",    26000, 100, 5.6, 3.8,   90, "",            48, "ship", [], 1, 1, 0],
    [4,  "Lancer",      25000,  80, 6.9, 4.9,  160, "",            44, "ship", [], 1, 1, 0],
    [5,  "Paladin",     30000, 130, 5.2, 3.6,  250, "",            52, "ship", [], 1, 1, 0],
    [6,  "Vanguard",    32000, 115, 6.1, 4.3,  380, "",            48, "ship", [], 1, 1, 0],
    [9,  "Templar",     35000, 150, 5.5, 3.9,  520, "",            54, "ship", [], 1, 1, 0],
    [10, "Interceptor", 28000,  90, 7.8, 5.2,  700, "",            42, "ship", [], 1, 1, 0],
    [11, "Devastator",  38000, 180, 4.9, 3.5,    0, "devastator",  58, "ship", [], 2, 1, 0],
    [12, "Tesla",       36000, 140, 6.4, 4.4,    0, "tesla",       50, "ship", [], 2, 1, 0],
    [13, "Infiltrator", 30000, 105, 7.6, 5.1,    0, "infiltrator", 44, "ship", [], 2, 1, 0],
    [14, "Stormer",     34000, 135, 6.6, 4.6,    0, "stormer",     48, "ship", [], 2, 1, 0],
    [15, "Quantum",     40000, 160, 6.3, 4.5,    0, "quantum",     52, "ship", [], 2, 1, 0],
    [16, "Specialist",  37000, 155, 6.5, 4.4,    0, "specialist",  50, "ship", [], 2, 1, 0],
    [17, "Sentinel",    42000, 195, 5.0, 3.6,  950, "",            56, "ship", [], 2, 1, 0],
    [18, "Aegis",       44000, 205, 5.2, 3.7, 1200, "",            58, "ship", [], 2, 1, 0],
    [19, "Sovereign",   45000, 210, 5.6, 4.0, 1500, "",            60, "ship", [], 2, 1, 0],
]

# Archival Omnitron playable ships (exact frame mirror +49: frames 50..55, 58..68)
RACE2_SHIP_DB = [
    [50, "Probe",       22000,  75, 6.2, 4.1,    0, "",            44, "ship", [], 1, 1, 0],
    [51, "Vector",      24000,  65, 7.2, 4.7,   40, "",            42, "ship", [], 1, 1, 0],
    [52, "Matrix",      26000, 100, 5.6, 3.8,   90, "",            48, "ship", [], 1, 1, 0],
    [53, "Pulse",       25000,  80, 6.9, 4.9,  160, "",            44, "ship", [], 1, 1, 0],
    [54, "Bastion",     30000, 130, 5.2, 3.6,  250, "",            52, "ship", [], 1, 1, 0],
    [55, "Cipher",      32000, 115, 6.1, 4.3,  380, "",            48, "ship", [], 1, 1, 0],
    [58, "Archon",      35000, 150, 5.5, 3.9,  520, "",            54, "ship", [], 1, 1, 0],
    [59, "Spectre",     28000,  90, 7.8, 5.2,  700, "",            42, "ship", [], 1, 1, 0],
    [60, "Colossus",    38000, 180, 4.9, 3.5,    0, "devastator",  58, "ship", [], 2, 1, 0],
    [61, "Arc-X",       36000, 140, 6.4, 4.4,    0, "tesla",       50, "ship", [], 2, 1, 0],
    [62, "Phantom",     30000, 105, 7.6, 5.1,    0, "infiltrator", 44, "ship", [], 2, 1, 0],
    [63, "Tempest",     34000, 135, 6.6, 4.6,    0, "stormer",     48, "ship", [], 2, 1, 0],
    [64, "Singularity", 40000, 160, 6.3, 4.5,    0, "quantum",     52, "ship", [], 2, 1, 0],
    [65, "Catalyst",    37000, 155, 6.5, 4.4,    0, "specialist",  50, "ship", [], 2, 1, 0],
    [66, "Monolith",    42000, 195, 5.0, 3.6,  950, "",            56, "ship", [], 2, 1, 0],
    [67, "Nexus",       44000, 205, 5.2, 3.7, 1200, "",            58, "ship", [], 2, 1, 0],
    [68, "Overlord",    45000, 210, 5.6, 4.0, 1500, "",            60, "ship", [], 2, 1, 0],
]

# Aerie AI ships (frames 100..106)
RACE3_SHIP_DB = [
    [100, "Aerie Scout",    20000,  55, 6.2, 4.1, 0, "", 42, "ship", [], 1, 0, 0],
    [101, "Aerie Striker",  24000,  80, 6.4, 4.4, 0, "", 46, "ship", [], 1, 0, 0],
    [102, "Aerie Hunter",   28000, 110, 6.0, 4.1, 0, "", 50, "ship", [], 2, 0, 0],
    [103, "Aerie Bomber",   32000, 150, 5.2, 3.7, 0, "", 56, "ship", [], 2, 0, 0],
    [104, "Aerie Ravager",  36000, 185, 5.4, 3.9, 0, "", 58, "ship", [], 3, 0, 0],
    [105, "Aerie Brood",    40000, 230, 4.9, 3.5, 0, "", 64, "ship", [], 4, 0, 0],
    [106, "Aerie Queen",    45000, 300, 4.7, 3.2, 0, "", 70, "ship", [], 5, 0, 0],
]

# Archival primary weapons (cannons) — original stat ranges (speed <= 22, damage <= 90, energy <= 1200)
WEAPON1_DATABASE = [
    [["Machine Gun",        "Laser Cannon",     "Flame Spitter"], [1,  50, 101], 10, 1400, 2.0, 16, 0,  0, 180,
     [["sfx_general_incorruptus_machinegun_01", "sfx_general_incorruptus_machinegun_02"], ["sfx_general_omni_laser_gun_01", "sfx_general_omni_laser_gun_02", "sfx_general_omni_laser_gun_03"], ["sfx_general_aerie_flamegun_01", "sfx_general_aerie_flamegun_02"]],
     190, 0, 0,    0, "",            ["", "", ""],         0],
    [["Twin Autocannon",    "Dual Laser",       "Acid Spit"],     [2,  51, 101], 13, 1450, 3.5, 17, 0,  0, 230,
     [["sfx_general_incorruptus_machinegun_01", "sfx_general_incorruptus_machinegun_02"], ["sfx_general_omni_laser_gun_01", "sfx_general_omni_laser_gun_02"], ["sfx_general_aerie_flamegun_01"]],
     210, 0, 0,   60, "",            ["", "", "acid"],     0],
    [["Subcannon",          "Plasma Bolt",      "Bio-Bolt"],      [3,  52, 102], 18, 1600, 2.2, 18, 0,  0, 300,
     [["sfx_general_incorruptus_subcannon"], ["sfx_general_omni_plasma_bolt"], ["sfx_general_aerie_flamegun_02"]],
     290, 0, 0,  150, "",            ["", "", ""],         0],
    [["Coilgun",            "Railgun",          "Spine Lance"],   [4,  53, 102], 28, 1800, 1.0, 21, 0,  0, 420,
     [["sfx_general_incorruptus_coilgun"], ["sfx_general_omni_railgun"], ["sfx_general_aerie_flamegun_02"]],
     420, 1, 0,  320, "",            ["", "", ""],         0],
    [["Microwave Beam",     "Positron Gun",     "Venom Ray"],     [5,  54, 101], 22, 1500, 1.8, 19, 0,  0, 360,
     [["sfx_general_incorruptus_microwave"], ["sfx_general_omni_positron"], ["sfx_general_aerie_flamegun_01"]],
     310, 0, 0,  500, "",            ["", "", "acid"],     0],
    [["Starlight Condenser","Positron Field",   "Spore Burst"],   [6,  55, 102], 34, 1700, 2.0, 19, 0, 24, 520,
     [["sfx_general_incorruptus_starlight_condenser"], ["sfx_general_omni_positron_field"], ["sfx_general_aerie_flamegun_02"]],
     460, 1, 0,  850, "",            ["", "", ""],         0],
    [["Tesla Arc",          "Ion Disruptor",    "Shock Tendril"], [7,  56, 101], 24, 1550, 2.5, 20, 0, 18, 440,
     [["sfx_general_incorruptus_coilgun"], ["sfx_general_omni_positron"], ["sfx_general_aerie_flamegun_01"]],
     370, 1, 0,    0, "tesla",       ["emp", "emp", ""],   0],
    [["Stealth Blaster",    "Phase Pulse",      "Shadow Dart"],   [8,  57, 101], 22, 1600, 1.2, 20, 0,  0, 330,
     [["sfx_general_incorruptus_subcannon"], ["sfx_general_omni_laser_gun_03"], ["sfx_general_aerie_flamegun_01"]],
     265, 0, 0,    0, "infiltrator", ["stealth", "stealth", ""], 0],
    [["Storm Repeater",     "Flux Gatling",     "Swarm Needle"],  [9,  58, 102], 14, 1350, 4.2, 19, 0,  0, 220,
     [["sfx_general_incorruptus_machinegun_01", "sfx_general_incorruptus_machinegun_02"], ["sfx_general_omni_plasma_bolt"], ["sfx_general_aerie_flamegun_02"]],
     145, 0, 0,    0, "stormer",     ["", "", ""],         0],
    [["Quantum Lance",      "Tachyon Beam",     "Void Spike"],    [10, 59, 102], 42, 1900, 0.7, 22, 0, 18, 600,
     [["sfx_general_incorruptus_starlight_condenser"], ["sfx_general_omni_railgun"], ["sfx_general_aerie_flamegun_02"]],
     510, 1, 0,    0, "quantum",     ["", "", ""],         0],
]

# Archival secondary weapons (missiles / ordnance)
WEAPON2_DATABASE = [
    [["Homing Missile",     "Seeker Torpedo",   "Spore Missile"], [16, 65, 103], 34, 3400, 0.0, 14, 0,  45,  550,
     [["sfx_general_incorruptus_nova_missile"], ["sfx_general_omni_implosion_missile"], ["sfx_general_aerie_spore_missile"]],
     1200, 1, 6.5,    0, "",            ["", "", ""],             0],
    [["Swift Rocket",       "Dart Missile",     "Stinger Pod"],   [17, 66, 103], 28, 3000, 1.5, 17, 0,  35,  480,
     [["sfx_general_incorruptus_nova_missile"], ["sfx_general_omni_implosion_missile"], ["sfx_general_aerie_spore_missile"]],
     950,  1, 7.5,   80, "",            ["", "", ""],             0],
    [["Nova Missile",       "Implosion Missile","Blight Bomb"],   [18, 67, 104], 54, 3800, 1.0, 13, 0,  75,  780,
     [["sfx_general_incorruptus_nova_missile"], ["sfx_general_omni_implosion_missile"], ["sfx_general_aerie_spore_missile"]],
     1650, 1, 5.5,  240, "",            ["", "", "acid"],         0],
    [["Cluster Torpedo",    "Splitter Pod",     "Brood Cluster"], [19, 68, 104], 42, 3500, 1.5, 14, 0,  60,  720,
     [["sfx_general_incorruptus_nova_missile"], ["sfx_general_omni_implosion_missile"], ["sfx_general_aerie_spore_missile"]],
     1500, 1, 6.0,  450, "",            ["cluster", "cluster", "cluster"], 0],
    [["Magnetic Mine",      "Mag-Pulse Orb",    "Spore Mine"],    [20, 69, 103], 50, 4500, 0.5, 10, 0,  70,  650,
     [["sfx_general_incorruptus_nova_missile"], ["sfx_general_omni_implosion_missile"], ["sfx_general_aerie_spore_missile"]],
     1600, 1, 4.5,  650, "",            ["magnetic", "magnetic", ""], 0],
    [["EMP Warhead",        "Arc Torpedo",      "Bio-EMP"],       [21, 70, 104], 38, 3600, 1.0, 14, 0,  80,  750,
     [["sfx_general_incorruptus_nova_missile"], ["sfx_general_omni_implosion_missile"], ["sfx_general_aerie_spore_missile"]],
     1750, 1, 5.5,    0, "tesla",       ["emp", "emp", "emp"],    0],
    [["Nuke Missile",       "Antimatter Bomb",  "Hive Nova"],     [22, 71, 104], 86, 4200, 0.5, 12, 0, 115, 1120,
     [["sfx_general_incorruptus_nuke_missile"], ["sfx_general_omni_implosion_missile"], ["sfx_general_aerie_spore_missile"]],
     2400, 1, 4.5,    0, "devastator",  ["", "", ""],             0],
    [["Stealth Torpedo",    "Ghost Missile",    "Shade Pod"],     [23, 72, 103], 46, 3600, 0.8, 15, 0,  55,  680,
     [["sfx_general_incorruptus_nova_missile"], ["sfx_general_omni_implosion_missile"], ["sfx_general_aerie_spore_missile"]],
     1400, 1, 6.5,    0, "infiltrator", ["stealth", "stealth", ""], 0],
]

# Class modules per specialization (frames 1..9 Incorruptus, 50..58 Omnitron)
# Field [7] is required by open_selection_menu("class_module"): up to 4 [label, prop_key] pairs for text_gui_stat0..3.
CLASS_MODULE_ENFORCER_DB = [
    ["Auto Turret",     [1, 50, 1], "turret",       "Automatically fires at nearby enemies",
     "weapon_type:1-weapon_id:0-targeting_range:340-fire_count_max:5-pause_duration:2200", 0, "",
     [["RANGE", "targeting_range"], ["BURST", "fire_count_max"], ["COOLDOWN MS", "pause_duration"], ["AUTO TARGET", ""]]],
    ["Stern Shield",    [2, 51, 2], "stern_shield", "Deploys a rear energy shield",
     "sternshield_active_duration:4500-sternshield_hp_max:90-sternshield_reload_duration:9000", 120, "",
     [["SHIELD HP", "sternshield_hp_max"], ["DURATION MS", "sternshield_active_duration"], ["RELOAD MS", "sternshield_reload_duration"], ["REAR DEFENSE", ""]]],
]

CLASS_MODULE_GHOST_DB = [
    ["Cloaking Field",  [3, 52, 3], "cloak",        "Renders your ship invisible temporarily",
     "cloak_duration:5000-cloak_reload_duration:11000", 0, "",
     [["DURATION MS", "cloak_duration"], ["RELOAD MS", "cloak_reload_duration"], ["STEALTH FIELD", ""], ["", ""]]],
    ["EMP Blast",       [4, 53, 4], "emp",          "Disables nearby enemy ships with an EMP pulse",
     "emp_charge_duration:700-emp_radius:230-emp_reload_duration:10000", 120, "",
     [["RADIUS", "emp_radius"], ["CHARGE MS", "emp_charge_duration"], ["RELOAD MS", "emp_reload_duration"], ["DISABLES FOES", ""]]],
]

CLASS_MODULE_MECHANIC_DB = [
    ["Energy Pack",     [5, 54, 5], "energy_pack",  "Restores energy to nearby allies",
     "bonuspack_range:260-bonuspack_reload_duration:9000-bonuspack_type:1-bonuspack_type_self:1", 0, "",
     [["RANGE", "bonuspack_range"], ["RELOAD MS", "bonuspack_reload_duration"], ["RESTORES ENERGY", ""], ["", ""]]],
    ["Shield Pack",     [6, 55, 6], "shield_pack",  "Restores shield to nearby allies",
     "bonuspack_range:260-bonuspack_reload_duration:10000-bonuspack_type:2-bonuspack_type_self:2", 120, "",
     [["RANGE", "bonuspack_range"], ["RELOAD MS", "bonuspack_reload_duration"], ["RESTORES SHIELD", ""], ["", ""]]],
    ["Combo Pack",      [7, 56, 7], "combo_pack",   "Restores shield and energy to nearby allies",
     "bonuspack_range:260-bonuspack_reload_duration:12000-bonuspack_type:3-bonuspack_type_self:3", 280, "",
     [["RANGE", "bonuspack_range"], ["RELOAD MS", "bonuspack_reload_duration"], ["SHIELD + ENERGY", ""], ["", ""]]],
]

CLASS_MODULE_HYPERJUMPER_DB = [
    ["Hyperjump Drive", [8, 57, 8], "ftl",          "Charges and performs a short FTL jump",
     "ftl_charge_duration:600-ftl_jump_duration:350-ftl_jump_speed:18-ftl_reload_duration:7000", 0, "",
     [["JUMP SPEED", "ftl_jump_speed"], ["CHARGE MS", "ftl_charge_duration"], ["DURATION MS", "ftl_jump_duration"], ["RELOAD MS", "ftl_reload_duration"]]],
    ["Long Range Radar",[9, 58, 9], "radar",        "Extends tactical radar and detection range",
     "radar_range:950", 120, "",
     [["RADAR RANGE", "radar_range"], ["PASSIVE MODULE", ""], ["", ""], ["", ""]]],
]

# Bot spawn databases: [name, ship_id, fire_range, aggro_range, weapon_type, weapon_id, attack_rate, maneuver_timer, reserved, burst_timer_max]
SHIP_ARRAY_AERIE = [
    ["take_from_ship_db", 0, 260, 450, 1, 0, 700, 1800, 0, 2500],
    ["take_from_ship_db", 1, 290, 500, 1, 1, 650, 1600, 0, 2800],
    ["take_from_ship_db", 2, 320, 550, 1, 2, 600, 1500, 0, 3000],
    ["take_from_ship_db", 3, 350, 600, 2, 0, 900, 1800, 0, 3200],
    ["take_from_ship_db", 4, 380, 650, 2, 2, 850, 1600, 0, 3400],
    ["take_from_ship_db", 5, 400, 700, 2, 3, 800, 1500, 0, 3600],
    ["take_from_ship_db", 6, 420, 750, 2, 6, 750, 1400, 0, 4000],
]

SHIP_ARRAY_DRONE = [
    ["take_from_ship_db", 0, 280, 480, 1, 0, 650, 1700, 0, 2500],
    ["take_from_ship_db", 1, 300, 520, 1, 1, 600, 1600, 0, 2800],
    ["take_from_ship_db", 2, 320, 560, 1, 2, 550, 1500, 0, 3000],
    ["take_from_ship_db", 3, 340, 600, 2, 0, 850, 1600, 0, 3200],
]

# coffee_pack_string_to_array_unescaped(..., "[", "]", "~") expects tilde-separated tokens inside one bracket pair
ALL_EXPANSIONS_LIST = (
    "[expansion_devastator~expansion_tesla~expansion_infiltrator"
    "~expansion_stormer~expansion_quantum~expansion_specialist]"
)


def apply_ship_balance(db: list, cfg: BalanceConfig, for_human_client: bool = True) -> list:
    """Apply BalanceConfig ship multipliers (non-mutating copy)."""
    out = []
    hp_scale = cfg.ship_hp_mult * (cfg.player_hp_mult if for_human_client else cfg.bot_hp_mult)
    for row in db:
        r = copy.deepcopy(row)
        r[2] = max(5000, int(round(r[2] * cfg.ship_energy_mult)))
        r[3] = max(10, int(round(r[3] * hp_scale)))
        r[4] = round(r[4] * cfg.ship_rot_mult, 2)
        r[5] = round(r[5] * cfg.ship_speed_mult, 2)
        if cfg.unlock_all_kp:
            r[6] = 0
        out.append(r)
    return out


def apply_weapon_balance(db: list, cfg: BalanceConfig) -> list:
    """Apply BalanceConfig weapon multipliers (non-mutating copy)."""
    out = []
    for row in db:
        r = copy.deepcopy(row)
        r[2] = round(r[2] * cfg.weapon_damage_mult, 1)
        r[5] = max(6, int(round(r[5] * cfg.weapon_speed_mult)))
        r[8] = max(50, int(round(r[8] * cfg.weapon_energy_mult)))
        r[10] = max(90, int(round(r[10] * cfg.weapon_firerate_mult)))
        if cfg.unlock_all_kp:
            r[13] = 0
        out.append(r)
    return out


def apply_module_balance(db: list, cfg: BalanceConfig) -> list:
    """Apply BalanceConfig class module unlock/balance settings (non-mutating copy)."""
    out = []
    for row in db:
        r = copy.deepcopy(row)
        if cfg.unlock_all_kp:
            r[5] = 0
        out.append(r)
    return out


def build_client_config(cfg: Optional[BalanceConfig] = None) -> dict[str, str]:
    """Return all client_config key/value pairs sent during get_session."""
    if cfg is None:
        cfg = BalanceConfig.from_env()

    r1 = apply_ship_balance(RACE1_SHIP_DB, cfg, for_human_client=True)
    r2 = apply_ship_balance(RACE2_SHIP_DB, cfg, for_human_client=True)
    r3 = apply_ship_balance(RACE3_SHIP_DB, cfg, for_human_client=False)
    w1 = apply_weapon_balance(WEAPON1_DATABASE, cfg)
    w2 = apply_weapon_balance(WEAPON2_DATABASE, cfg)
    cm_enf = apply_module_balance(CLASS_MODULE_ENFORCER_DB, cfg)
    cm_gho = apply_module_balance(CLASS_MODULE_GHOST_DB, cfg)
    cm_mec = apply_module_balance(CLASS_MODULE_MECHANIC_DB, cfg)
    cm_hyp = apply_module_balance(CLASS_MODULE_HYPERJUMPER_DB, cfg)

    price_label = "FREE" if cfg.free_shop else "$0.99"
    price_reset = "FREE" if cfg.free_shop else "$1.99"

    return {
        "client_min_version": "0",
        "client_admob_enabled": "0",
        "client_ping_lock_limit": "2000",
        "client_release_buckets_interval": "500",
        "client_mothership_mega_weapon_damage": str(cfg.mothership_mega_weapon_damage),
        "client_capture_the_orb_kp_prize": str(cfg.capture_the_orb_kp_prize),
        "client_speedhack_local_sensitivity": "100",
        "client_fpshack_local_sensitivity": "10000",
        "client_server_speedhack_diff_limit": "0",
        "client_server_speedhack_repeat_limit": "9999",
        "client_ghost_missile_lock_enabled": "1" if cfg.ghost_missile_lock else "0",
        "client_class_selection_rank": str(cfg.class_selection_rank),
        "client_class_selection_time": "86400",
        "client_beginner_match_level_limit": str(cfg.beginner_rank_limit),
        "client_assist_point_multiplier": "0.5",
        "client_assist_point_mechanic_multiplier": "0.75",
        "client_shockwave_max_push": str(cfg.shockwave_push),
        "client_cluster_prt_amount": str(cfg.cluster_count),
        "client_chat_spam_ban_duration": "10",
        "client_chat_spam_timer": "3000",
        "client_chat_spam_limit": "8",
        "client_asteroid_max_amount": str(cfg.asteroid_count),
        "client_ast_amount_map_array": json.dumps([
            cfg.asteroid_count,
            cfg.asteroid_count,
            min(16, cfg.asteroid_count + 2) if cfg.asteroid_count > 0 else 0,
            cfg.asteroid_count,
            min(16, cfg.asteroid_count + 2) if cfg.asteroid_count > 0 else 0,
            cfg.asteroid_count,
            cfg.asteroid_count,
            cfg.asteroid_count,
        ]),
        "client_match_won_prize_1": str(max(1, round((2 if cfg.mode == "archival" else 8) * cfg.match_won_kp_mult))),
        "client_match_won_prize_2": str(max(1, round((4 if cfg.mode == "archival" else 5) * cfg.match_won_kp_mult))),
        "client_match_won_prize_3": str(max(1, round((4 if cfg.mode == "archival" else 5) * cfg.match_won_kp_mult))),
        "client_match_won_prize_4": str(max(1, round((6 if cfg.mode == "archival" else 5) * cfg.match_won_kp_mult))),
        "client_match_won_prize_5": str(max(1, round((6 if cfg.mode == "archival" else 2) * cfg.match_won_kp_mult))),
        "client_match_won_prize_6": str(max(1, round(4 * cfg.match_won_kp_mult))),
        "client_respawn_timer": str(cfg.respawn_sec),
        "client_my_weapon1_cooldown_timer": str(cfg.weapon1_cooldown_ms),
        "client_my_weapon1_cooldown_refresh_timer": str(cfg.weapon1_overheat_ms),
        # Weapon 2 uses gui_ammo_bar_weapon2 (no gui_cooldown_weapon2 exists in SWF);
        # non-zero timer here crashes check_my_disabled_weapons() in EnterFrame every frame!
        "client_my_weapon2_cooldown_timer": "0",
        "client_my_weapon2_cooldown_refresh_timer": "0",
        "client_transfertimer_high": "65",
        "client_transfertimer_low": "110",
        "client_price_android_devastator": price_label,
        "client_price_android_tesla": price_label,
        "client_price_android_infiltrator": price_label,
        "client_price_android_stormer": price_label,
        "client_price_android_quantum": price_label,
        "client_price_android_specialist": price_label,
        "client_price_android_classreset": price_reset,
        "client_race1_ship_db_array_json": json.dumps(r1),
        "client_race2_ship_db_array_json": json.dumps(r2),
        "client_race3_ship_db_array_json": json.dumps(r3),
        "client_weapon1_database_array_json": json.dumps(w1),
        "client_weapon2_database_array_json": json.dumps(w2),
        "client_class_module_enforcer_database_json": json.dumps(cm_enf),
        "client_class_module_ghost_database_json": json.dumps(cm_gho),
        "client_class_module_mechanic_database_json": json.dumps(cm_mec),
        "client_class_module_hyperjumper_database_json": json.dumps(cm_hyp),
        "client_ship_array_aerie_array_json": json.dumps(SHIP_ARRAY_AERIE),
        "client_ship_array_drone_array_json": json.dumps(SHIP_ARRAY_DRONE),
    }
