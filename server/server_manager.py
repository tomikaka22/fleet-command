"""Dynamic Multi-Server Manager & Editable Balance Presets for Fleet Command.

Allows spinning up, stopping, restarting, deleting, and persisting any number of
dedicated TCP match servers and editable balance presets live from the Material You WebUI.
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Optional

from balance import BalanceConfig

log = logging.getLogger("fleetcommand")

GAMETYPE_LABELS = {
    1: "Aerie Invasion",
    2: "Team Match",
    3: "Capture the Orb",
    4: "Dogfight",
    6: "Beginner Match",
    100: "Benchmark Test Room",
}


def _encode_room_args(
    name: str,
    gametype: int,
    map_id: int,
    player_limit: int,
    gametype_name: Optional[str] = None,
) -> str:
    gt_label = (gametype_name or GAMETYPE_LABELS.get(gametype, f"Mode {gametype}")).strip()
    enc_name = re.sub(r"\s+", "%", name.strip() or "Match Room").replace("&", "").replace("|", "")
    enc_gt = re.sub(r"\s+", "%", gt_label).replace("&", "").replace("|", "")
    m_id = max(1, min(5, int(map_id)))
    plim = max(2, min(19, int(player_limit)))
    return (
        f"d2mapid={m_id}&d2mapname=Map_{m_id}&d2playerlimit={plim}"
        f"&d2roomname={enc_name}&d2gametype={int(gametype)}"
        f"&d2gametype_name={enc_gt}"
    )


@dataclass
class RoomSpec:
    room_id: int
    name: str
    gametype: int
    map_id: int
    player_limit: int
    allow_bots: bool = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "room_id": self.room_id,
            "name": self.name,
            "gametype": self.gametype,
            "map_id": self.map_id,
            "player_limit": self.player_limit,
            "allow_bots": self.allow_bots,
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "RoomSpec":
        gt = int(d.get("gametype", 2))
        return cls(
            room_id=int(d["room_id"]),
            name=str(d.get("name", "Match Room")),
            gametype=gt,
            map_id=max(1, min(5, int(d.get("map_id", 1)))),
            player_limit=max(2, min(19, int(d.get("player_limit", 16)))),
            allow_bots=bool(d.get("allow_bots", gt != 100)) if gt != 100 else False,
        )


def build_blueprint_rooms(template: str, tag: str, std_cap: int, beg_cap: int, id_base: int) -> list[RoomSpec]:
    suf = f" {tag.strip()}" if tag.strip() else ""
    t = template.strip().lower()
    if t == "single_room":
        return [
            RoomSpec(id_base + 1, f"Sector Alpha{suf}", 2, 1, std_cap, True),
        ]
    if t == "capture_the_orb":
        return [
            RoomSpec(id_base + 1, f"Nebula Core{suf}", 3, 2, std_cap, True),
            RoomSpec(id_base + 2, f"Orb Conduit{suf}", 3, 1, std_cap, True),
            RoomSpec(id_base + 3, f"Solar Relay{suf}", 3, 4, std_cap, True),
        ]
    if t == "aerie_invasion":
        return [
            RoomSpec(id_base + 1, f"Hive Front{suf}", 1, 3, std_cap, True),
            RoomSpec(id_base + 2, f"Brood Spire{suf}", 1, 5, std_cap, True),
            RoomSpec(id_base + 3, f"Swarm Rift{suf}", 1, 2, std_cap, True),
        ]
    if t == "dogfight":
        return [
            RoomSpec(id_base + 1, f"Asteroid Belt{suf}", 4, 4, std_cap, True),
            RoomSpec(id_base + 2, f"Ace Sector{suf}", 4, 1, std_cap, True),
            RoomSpec(id_base + 3, f"Void Furball{suf}", 4, 5, std_cap, True),
        ]
    if t == "team_match":
        return [
            RoomSpec(id_base + 1, f"Sector Alpha{suf}", 2, 1, std_cap, True),
            RoomSpec(id_base + 2, f"Titan Orbit{suf}", 2, 2, std_cap, True),
            RoomSpec(id_base + 3, f"Rim Station{suf}", 2, 4, std_cap, True),
        ]
    if t == "benchmark":
        return [
            RoomSpec(id_base + 1, f"Benchmark Arena{suf}", 100, 1, 8, False),
            RoomSpec(id_base + 2, f"1v1 Test Range{suf}", 4, 1, 4, True),
        ]
    # Default: "full_lobby" (all 5 playable modes + optional benchmark on primary)
    rooms = [
        RoomSpec(id_base + 1, f"Sector Alpha{suf}", 2, 1, std_cap, True),
        RoomSpec(id_base + 2, f"Nebula Core{suf}", 3, 2, std_cap, True),
        RoomSpec(id_base + 3, f"Hive Front{suf}", 1, 3, std_cap, True),
        RoomSpec(id_base + 4, f"Asteroid Belt{suf}", 4, 4, std_cap, True),
        RoomSpec(id_base + 5, f"Training Sector{suf}", 6, 5, beg_cap, True),
    ]
    if t == "full_lobby_bench":
        rooms.append(RoomSpec(100 if id_base == 100 else id_base + 6, "Benchmark Arena", 100, 1, 8, False))
    return rooms


VALID_BADGE_COLORS = ("teal", "amber", "sky", "purple", "emerald", "rose", "indigo")


@dataclass
class BalancePreset:
    id: str
    name: str
    description: str
    tag: str
    badge_color: str
    template: str
    balance: BalanceConfig

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "tag": self.tag,
            "badge_color": self.badge_color,
            "template": self.template,
            "balance": self.balance.to_dict(),
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "BalancePreset":
        pid = str(d.get("id", "custom_balance")).strip() or "custom_balance"
        raw_bal = d.get("balance") if isinstance(d.get("balance"), dict) else {}
        base_mode = str(raw_bal.get("mode", "archival" if "classic" in pid or "2012" in pid else "custom"))
        bal = BalanceConfig.preset(base_mode).with_updates(raw_bal)
        color = str(d.get("badge_color", "teal")).strip().lower()
        if color not in VALID_BADGE_COLORS:
            color = "teal"
        name = str(d.get("name") or pid).strip()
        return cls(
            id=pid,
            name=name,
            description=str(d.get("description", "")).strip(),
            tag=str(d.get("tag", f"[{name}]")).strip(),
            badge_color=color,
            template=str(d.get("template", "single_room")).strip() or "single_room",
            balance=bal,
        )


def default_presets() -> dict[str, BalancePreset]:
    """Out-of-the-box balance presets (only Custom Balance and 2012 Classic)."""
    custom_bal = BalanceConfig.preset("custom").with_updates({"ri_delay_ms": 0})
    arch_bal = BalanceConfig.preset("archival").with_updates({"ri_delay_ms": 35})
    return {
        "custom_balance": BalancePreset(
            id="custom_balance",
            name="Custom Balance",
            description="3x ship HP, 1.25x speed, 1.12x turn & weapon dmg, 13 bots, all unlocked — fully customizable.",
            tag="[Custom Balance]",
            badge_color="teal",
            template="single_room",
            balance=custom_bal,
        ),
        "classic_2012": BalancePreset(
            id="classic_2012",
            name="2012 Classic",
            description="Authentic 2012 1.0x stats, native client Drone/Aerie bots (0 fake players), 12p rooms, no primary overheat.",
            tag="[2012 Classic]",
            badge_color="amber",
            template="single_room",
            balance=arch_bal,
        ),
    }


def _summarize_preset_balance(bal: BalanceConfig) -> str:
    return (
        f"{bal.ship_hp_mult:g}x ship HP, {bal.ship_speed_mult:g}x speed, "
        f"{bal.weapon_damage_mult:g}x dmg, {bal.bot_count} bots."
    )


def _infer_badge_color(server_id: str, mode: str, template: str) -> str:
    sid = server_id.lower()
    if mode == "archival" or "2012" in sid or "classic" in sid:
        return "amber"
    if "orb" in sid or template == "capture_the_orb":
        return "sky"
    if "aerie" in sid or "hive" in sid or template == "aerie_invasion":
        return "purple"
    if "dogfight" in sid or template == "dogfight":
        return "emerald"
    if "chaos" in sid or "turbo" in sid:
        return "rose"
    if "bench" in sid or "lab" in sid or template == "benchmark":
        return "indigo"
    return "teal"


@dataclass
class ManagedServer:
    server_id: str
    label: str
    port: int
    template: str
    tag: str
    quick_select: bool
    include_lobby_chat: bool
    balance: BalanceConfig
    room_specs: list[RoomSpec]
    badge_color: str = "teal"
    desired_running: bool = True
    game_server: Any = None
    tcp_server: Optional[asyncio.AbstractServer] = None
    ai_task: Optional[asyncio.Task] = None
    last_error: str = ""

    @property
    def running(self) -> bool:
        return self.tcp_server is not None and self.tcp_server.is_serving()

    def to_config_dict(self) -> dict[str, Any]:
        # Persist live room_specs from game_server if present
        specs = self.room_specs
        if self.game_server is not None:
            specs = []
            for r in self.game_server.rooms.values():
                if not r.list_in_lobby or not r.persistent:
                    continue
                meta = r.display_meta()
                m_match = re.search(r"d2mapid=(\d+)", r.encoded_args)
                map_id = int(m_match.group(1)) if m_match else 1
                specs.append(
                    RoomSpec(
                        room_id=r.room_id,
                        name=meta["name"],
                        gametype=r.gametype,
                        map_id=map_id,
                        player_limit=r.player_limit,
                        allow_bots=r.allow_bots,
                    )
                )
            self.room_specs = specs
        return {
            "server_id": self.server_id,
            "label": self.label,
            "port": self.port,
            "template": self.template,
            "tag": self.tag,
            "badge_color": self.badge_color,
            "quick_select": self.quick_select,
            "include_lobby_chat": self.include_lobby_chat,
            "desired_running": self.desired_running,
            "balance": self.balance.to_dict(),
            "rooms": [rs.to_dict() for rs in specs],
        }


class ServerManager:
    """Manages lifecycle, persistence, ports, and Quick Select priority for multiple match servers."""

    def __init__(
        self,
        bind_host: str,
        data_dir: str,
        default_game_port: int,
        default_archival_port: int,
        archival_ri_delay_ms: int,
        game_server_factory: Callable[..., Any],
        game_room_cls: Any,
        on_primary_balance_change: Optional[Callable[[BalanceConfig], None]] = None,
    ):
        self.bind_host = bind_host
        self.data_dir = Path(data_dir)
        self.state_path = self.data_dir / "servers.json"
        self.presets_path = self.data_dir / "presets.json"
        self.default_game_port = default_game_port
        self.default_archival_port = default_archival_port
        self.archival_ri_delay_ms = archival_ri_delay_ms
        self.game_server_factory = game_server_factory
        self.game_room_cls = game_room_cls
        self.on_primary_balance_change = on_primary_balance_change
        self.presets: dict[str, BalancePreset] = {}
        self.servers: dict[str, ManagedServer] = {}
        self._load_or_init_presets()
        self._load_or_init()

    def _load_or_init_presets(self) -> None:
        self.presets.clear()
        if self.presets_path.exists():
            try:
                raw = json.loads(self.presets_path.read_text("utf-8"))
                items = raw.get("presets", []) if isinstance(raw, dict) else []
                for item in items:
                    if not isinstance(item, dict):
                        continue
                    p = BalancePreset.from_dict(item)
                    self.presets[p.id] = p
                if self.presets:
                    return
            except Exception as e:
                log.warning("Failed to load %s (%s); initializing default presets", self.presets_path, e)
        self.presets = default_presets()
        self.save_presets()

    def save_presets(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        payload = {"presets": [p.to_dict() for p in self.presets.values()]}
        self.presets_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def resolve_preset(self, preset_key: Optional[str]) -> Optional[BalancePreset]:
        if not preset_key:
            return None
        key = str(preset_key).strip().lower()
        if key in self.presets:
            return self.presets[key]
        aliases = {
            "custom": "custom_balance",
            "archival": "classic_2012",
            "classic": "classic_2012",
            "2012": "classic_2012",
        }
        mapped = aliases.get(key)
        if mapped and mapped in self.presets:
            return self.presets[mapped]
        return None

    def _slugify_preset(self, raw: str) -> str:
        s = re.sub(r"[^a-z0-9_]+", "_", raw.strip().lower()).strip("_") or "preset"
        if s not in self.presets:
            return s
        n = 2
        while f"{s}_{n}" in self.presets:
            n += 1
        return f"{s}_{n}"

    def save_preset(self, spec: dict[str, Any]) -> BalancePreset:
        """Create a new editable balance preset or update an existing one."""
        req_id = str(spec.get("id") or spec.get("preset_id") or "").strip().lower()
        existing = self.presets.get(req_id) if req_id else None

        name = str(spec.get("name") or (existing.name if existing else "")).strip()
        if not name:
            raise ValueError("Preset name is required")

        color = str(spec.get("badge_color") or (existing.badge_color if existing else "teal")).strip().lower()
        if color not in VALID_BADGE_COLORS:
            color = "teal"

        template = str(spec.get("template") or (existing.template if existing else "single_room")).strip() or "single_room"
        tag_raw = spec.get("tag")
        if tag_raw is not None and str(tag_raw).strip() != "":
            tag = str(tag_raw).strip()
        elif existing is not None:
            tag = existing.tag
        else:
            tag = f"[{name}]"

        raw_bal = spec.get("balance")
        if isinstance(raw_bal, dict):
            base = existing.balance if existing else BalanceConfig.preset(str(raw_bal.get("mode", "custom")))
            bal = base.with_updates(raw_bal)
        elif existing is not None:
            bal = existing.balance
        else:
            bal = BalanceConfig.preset("custom")

        desc_raw = spec.get("description")
        if desc_raw is not None and str(desc_raw).strip() != "":
            description = str(desc_raw).strip()
        elif existing is not None and desc_raw is None:
            description = existing.description
        else:
            description = _summarize_preset_balance(bal)

        pid = existing.id if existing else self._slugify_preset(req_id or name)
        preset = BalancePreset(
            id=pid,
            name=name,
            description=description,
            tag=tag,
            badge_color=color,
            template=template,
            balance=bal,
        )
        self.presets[pid] = preset
        self.save_presets()
        log.info("PRESET %s [%s] '%s' (%s)", "UPDATED" if existing else "CREATED", pid, name, bal.summary())
        return preset

    def delete_preset(self, preset_id: str) -> bool:
        pid = str(preset_id or "").strip().lower()
        if pid not in self.presets:
            return False
        if len(self.presets) <= 1:
            raise ValueError("Cannot delete the last remaining preset")
        del self.presets[pid]
        self.save_presets()
        log.info("PRESET DELETED [%s]", pid)
        return True

    def _build_game_server(self, ms: ManagedServer) -> Any:
        srv = self.game_server_factory(
            bind_host=self.bind_host,
            port=ms.port,
            balance=ms.balance,
            profile_key=ms.server_id,
            label=ms.label,
            ri_delay_ms=ms.balance.ri_delay_ms,
            include_lobby_chat=ms.include_lobby_chat,
            include_benchmark=False,
            custom_room_specs=ms.room_specs,
        )
        return srv

    def _load_or_init(self) -> None:
        if self.state_path.exists():
            try:
                raw = json.loads(self.state_path.read_text("utf-8"))
                items = raw.get("servers", []) if isinstance(raw, dict) else []
                for item in items:
                    sid = str(item["server_id"])
                    preset_mode = str(item.get("balance", {}).get("mode", "custom"))
                    bal = BalanceConfig.preset(preset_mode).with_updates(item.get("balance", {}))
                    specs = [RoomSpec.from_dict(r) for r in item.get("rooms", [])]
                    tpl = str(item.get("template", "full_lobby"))
                    ms = ManagedServer(
                        server_id=sid,
                        label=str(item.get("label", sid)),
                        port=int(item.get("port", self.alloc_port())),
                        template=tpl,
                        tag=str(item.get("tag", "")),
                        badge_color=str(item.get("badge_color") or _infer_badge_color(sid, bal.mode, tpl)),
                        quick_select=bool(item.get("quick_select", False)),
                        include_lobby_chat=bool(item.get("include_lobby_chat", False)),
                        balance=bal,
                        room_specs=specs,
                        desired_running=bool(item.get("desired_running", True)),
                    )
                    ms.game_server = self._build_game_server(ms)
                    self.servers[sid] = ms
                if self.servers:
                    self._ensure_one_quick_select()
                    self._sync_damage_scales()
                    return
            except Exception as e:
                log.warning("Failed to load %s (%s); initializing default servers", self.state_path, e)

        # First-run defaults: 1 Custom Balance server (:8485, Quick Select, 1 room)
        # + 1 2012 Classic server (:8486, Archival preset, 1 room) out of the box.
        custom_bal = BalanceConfig.preset("custom").with_updates({"ri_delay_ms": 0})
        custom_ms = ManagedServer(
            server_id="custom_balance",
            label="Custom Balance",
            port=self.default_game_port,
            template="single_room",
            tag="[Custom Balance]",
            badge_color="teal",
            quick_select=True,
            include_lobby_chat=True,
            balance=custom_bal,
            room_specs=build_blueprint_rooms(
                "single_room", "[Custom Balance]", custom_bal.room_player_limit, custom_bal.beginner_player_limit, 100
            ),
            desired_running=True,
        )
        custom_ms.game_server = self._build_game_server(custom_ms)
        self.servers[custom_ms.server_id] = custom_ms

        if self.default_archival_port > 0 and self.default_archival_port != self.default_game_port:
            arch = BalanceConfig.preset("archival").with_updates({"ri_delay_ms": self.archival_ri_delay_ms})
            old_ms = ManagedServer(
                server_id="classic_2012",
                label="2012 Classic",
                port=self.default_archival_port,
                template="single_room",
                tag="[2012 Classic]",
                badge_color="amber",
                quick_select=False,
                include_lobby_chat=False,
                balance=arch,
                room_specs=build_blueprint_rooms(
                    "single_room", "[2012 Classic]", arch.room_player_limit, arch.beginner_player_limit, 200
                ),
                desired_running=True,
            )
            old_ms.game_server = self._build_game_server(old_ms)
            self.servers[old_ms.server_id] = old_ms

        self._sync_damage_scales()
        self.save_state()

    def _ensure_one_quick_select(self) -> None:
        if not self.servers:
            return
        if not any(s.quick_select for s in self.servers.values()):
            first = next(iter(self.servers.values()))
            first.quick_select = True
        if not any(s.include_lobby_chat for s in self.servers.values()):
            primary = self.get_primary_server()
            if primary:
                primary.include_lobby_chat = True

    def get_primary_server(self) -> Optional[ManagedServer]:
        for ms in self.servers.values():
            if ms.quick_select and ms.running:
                return ms
        for ms in self.servers.values():
            if ms.quick_select:
                return ms
        for ms in self.servers.values():
            if ms.running:
                return ms
        return next(iter(self.servers.values()), None)

    def get_running_servers(self) -> list[ManagedServer]:
        # Order Quick Select server first so XML & createroom status list it first!
        running = [ms for ms in self.servers.values() if ms.running]
        running.sort(key=lambda s: (0 if s.quick_select else 1, s.balance.ri_delay_ms, s.port))
        return running

    def get_lobby_chat_port(self) -> int:
        for ms in self.servers.values():
            if ms.include_lobby_chat and ms.running:
                return ms.port
        primary = self.get_primary_server()
        return primary.port if primary else self.default_game_port

    def _sync_damage_scales(self) -> None:
        primary = self.get_primary_server()
        if not primary:
            return
        base_dmg = max(0.1, primary.balance.weapon_damage_mult)
        for ms in self.servers.values():
            scale = max(0.1, ms.balance.weapon_damage_mult) / base_dmg
            if ms.game_server is not None:
                ms.game_server.human_damage_scale = max(0.1, min(5.0, scale))
                for r in ms.game_server.rooms.values():
                    if r.ai:
                        r.ai.human_damage_scale = ms.game_server.human_damage_scale

    def save_state(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        payload = {"servers": [ms.to_config_dict() for ms in self.servers.values()]}
        self.state_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def alloc_port(self) -> int:
        used = {ms.port for ms in self.servers.values()}
        p = max(self.default_game_port, 8485)
        while p in used:
            p += 1
        return p

    def _alloc_id_base(self) -> int:
        used_ids = set()
        for ms in self.servers.values():
            if ms.game_server:
                used_ids.update(ms.game_server.rooms.keys())
            used_ids.update(r.room_id for r in ms.room_specs)
        base = 300
        while any((base + i) in used_ids for i in range(1, 20)):
            base += 100
        return base

    def _slugify(self, raw: str) -> str:
        s = re.sub(r"[^a-z0-9_]+", "_", raw.strip().lower()).strip("_") or "server"
        if s not in self.servers:
            return s
        n = 2
        while f"{s}_{n}" in self.servers:
            n += 1
        return f"{s}_{n}"

    async def start_all_desired(self) -> None:
        for ms in list(self.servers.values()):
            if ms.desired_running:
                try:
                    await self.start_server(ms.server_id, save=False)
                except Exception as e:
                    ms.last_error = str(e)
                    log.error("Failed to start server %s on :%d: %s", ms.server_id, ms.port, e)

    async def start_server(self, server_id: str, save: bool = True) -> ManagedServer:
        ms = self.servers.get(server_id)
        if not ms:
            raise KeyError(f"Unknown server '{server_id}'")
        if ms.running:
            return ms
        if ms.game_server is None:
            ms.game_server = self._build_game_server(ms)
        try:
            ms.tcp_server = await asyncio.start_server(ms.game_server.handle_client, self.bind_host, ms.port)
        except OSError as e:
            ms.last_error = f"Port {ms.port} bind failed: {e}"
            raise RuntimeError(ms.last_error) from e
        ms.last_error = ""
        ms.desired_running = True
        if ms.ai_task is None or ms.ai_task.done():
            ms.ai_task = asyncio.create_task(ms.game_server.run_ai_loop(), name=f"ai-{ms.server_id}")
        self._sync_damage_scales()
        if save:
            self.save_state()
        log.info(
            "SERVER UP   [%s] %s on %s:%d (QuickSelect=%s, RI +%dms)",
            ms.server_id, ms.label, self.bind_host, ms.port, ms.quick_select, ms.balance.ri_delay_ms,
        )
        return ms

    async def stop_server(self, server_id: str, save: bool = True) -> ManagedServer:
        ms = self.servers.get(server_id)
        if not ms:
            raise KeyError(f"Unknown server '{server_id}'")
        ms.desired_running = False
        if ms.ai_task is not None:
            ms.ai_task.cancel()
            try:
                await ms.ai_task
            except asyncio.CancelledError:
                pass
            ms.ai_task = None
        if ms.game_server is not None:
            # Disconnect active clients cleanly & tear down AI rooms
            for c in list(ms.game_server.active_clients):
                try:
                    ms.game_server._leave_room(c)
                    c.writer.close()
                except Exception:
                    pass
            for r in ms.game_server.rooms.values():
                r.ai = None
                r.dyn_args = ""
                r.players.clear()
        if ms.tcp_server is not None:
            ms.tcp_server.close()
            try:
                await ms.tcp_server.wait_closed()
            except Exception:
                pass
            ms.tcp_server = None
        if save:
            self.save_state()
        log.info("SERVER DOWN [%s] %s (:%d stopped)", ms.server_id, ms.label, ms.port)
        return ms

    async def restart_server(self, server_id: str) -> ManagedServer:
        await self.stop_server(server_id, save=False)
        return await self.start_server(server_id, save=True)

    async def create_server(self, spec: dict[str, Any]) -> ManagedServer:
        bp_id = str(spec.get("blueprint") or "").strip().lower()
        bp = self.resolve_preset(bp_id) if bp_id else None

        if bp:
            label = str(spec.get("label") or bp.name).strip()
            template = str(spec.get("template") or bp.template)
            tag = str(spec.get("tag") if spec.get("tag") is not None else bp.tag)
            badge_color = str(spec.get("badge_color") or bp.badge_color or "teal")
            bal = BalanceConfig.preset(bp.balance.mode).with_updates(bp.balance.to_dict())
        else:
            preset_key = str(spec.get("preset") or "custom_balance")
            src_srv = None
            if preset_key.startswith("server:"):
                src_srv = self.servers.get(preset_key.split(":", 1)[1])
            p_obj = None if src_srv else self.resolve_preset(preset_key)
            label = str(spec.get("label") or (p_obj.name if p_obj else (src_srv.label if src_srv else "Custom Server"))).strip()
            template = str(spec.get("template") or (p_obj.template if p_obj else (src_srv.template if src_srv else "single_room")))
            tag = str(spec.get("tag") if spec.get("tag") is not None else (p_obj.tag if p_obj else "[Custom]"))
            if src_srv:
                bal = BalanceConfig.preset(src_srv.balance.mode).with_updates(src_srv.balance.to_dict())
                badge_color = str(spec.get("badge_color") or src_srv.badge_color or _infer_badge_color(label, bal.mode, template))
            elif p_obj:
                bal = BalanceConfig.preset(p_obj.balance.mode).with_updates(p_obj.balance.to_dict())
                badge_color = str(spec.get("badge_color") or p_obj.badge_color or _infer_badge_color(label, bal.mode, template))
            else:
                bal = BalanceConfig.preset(preset_key)
                badge_color = str(spec.get("badge_color") or _infer_badge_color(label, preset_key, template))

        if isinstance(spec.get("balance"), dict):
            bal = bal.with_updates(spec["balance"])
        # Allow flat convenience overrides from Create Server dialog
        flat_keys = (
            "room_player_limit", "beginner_player_limit", "bot_count", "bot_skill",
            "bot_damage_mult", "player_hp_mult", "ship_speed_mult", "weapon_damage_mult",
            "ri_delay_ms", "respawn_sec", "mothership_mega_weapon_damage",
        )
        flat_upd = {k: spec[k] for k in flat_keys if k in spec and spec[k] is not None}
        if flat_upd:
            bal = bal.with_updates(flat_upd)

        quick_select = bool(spec.get("quick_select", False))
        if quick_select:
            bal = bal.with_updates({"ri_delay_ms": 0})
        elif bal.ri_delay_ms == 0 and any(s.quick_select for s in self.servers.values()):
            bal = bal.with_updates({"ri_delay_ms": 35})

        req_port = spec.get("port")
        if req_port is not None and str(req_port).strip() != "":
            port = int(req_port)
            if port < 1024 or port > 65535:
                raise ValueError("Port must be between 1024 and 65535")
            if any(s.port == port for s in self.servers.values()):
                raise ValueError(f"Port {port} is already assigned to another server")
        else:
            port = self.alloc_port()

        server_id = self._slugify(spec.get("server_id") or label)
        id_base = self._alloc_id_base()
        room_specs = build_blueprint_rooms(
            template, tag, bal.room_player_limit, bal.beginner_player_limit, id_base
        )

        ms = ManagedServer(
            server_id=server_id,
            label=label,
            port=port,
            template=template,
            tag=tag,
            badge_color=badge_color,
            quick_select=quick_select,
            include_lobby_chat=False,
            balance=bal,
            room_specs=room_specs,
            desired_running=bool(spec.get("auto_start", True)),
        )
        ms.game_server = self._build_game_server(ms)
        self.servers[server_id] = ms
        if quick_select:
            self.set_quick_select(server_id, save=False)
        if ms.desired_running:
            await self.start_server(server_id, save=False)
        if bool(spec.get("save_as_preset", False)):
            self.save_preset({
                "name": label,
                "tag": tag,
                "badge_color": badge_color,
                "template": template,
                "balance": bal.to_dict(),
            })
        self._sync_damage_scales()
        self.save_state()
        return ms

    async def delete_server(self, server_id: str) -> bool:
        if server_id not in self.servers:
            return False
        if len(self.servers) <= 1:
            raise ValueError("Cannot delete the last remaining server")
        await self.stop_server(server_id, save=False)
        del self.servers[server_id]
        self._ensure_one_quick_select()
        self._sync_damage_scales()
        self.save_state()
        log.info("SERVER DELETED [%s]", server_id)
        return True

    def set_quick_select(self, server_id: str, save: bool = True) -> ManagedServer:
        ms = self.servers.get(server_id)
        if not ms:
            raise KeyError(f"Unknown server '{server_id}'")
        for other in self.servers.values():
            if other.server_id == server_id:
                other.quick_select = True
                other.balance = other.balance.with_updates({"ri_delay_ms": 0})
                if other.game_server:
                    other.game_server.apply_balance(other.balance)
            else:
                other.quick_select = False
                if other.balance.ri_delay_ms < 25:
                    other.balance = other.balance.with_updates({"ri_delay_ms": 35})
                    if other.game_server:
                        other.game_server.apply_balance(other.balance)
        self._sync_damage_scales()
        if self.on_primary_balance_change:
            self.on_primary_balance_change(ms.balance)
        if save:
            self.save_state()
        log.info("QUICK SELECT: promoted [%s] %s (:%d)", ms.server_id, ms.label, ms.port)
        return ms

    def apply_balance(self, server_id: str, updates: dict[str, Any], preset: Optional[str] = None) -> BalanceConfig:
        ms = self.servers.get(server_id) or self.get_primary_server()
        if not ms:
            raise KeyError(f"Unknown server '{server_id}'")
        if preset:
            p_obj = self.resolve_preset(preset)
            if p_obj is not None:
                new_cfg = BalanceConfig.preset(p_obj.balance.mode).with_updates(p_obj.balance.to_dict())
            else:
                new_cfg = BalanceConfig.preset(preset)
            # Preserve Quick Select sort offset unless user explicitly changes it
            if not ms.quick_select and new_cfg.ri_delay_ms == 0:
                new_cfg = new_cfg.with_updates({"ri_delay_ms": 35})
            elif ms.quick_select and new_cfg.ri_delay_ms > 0:
                new_cfg = new_cfg.with_updates({"ri_delay_ms": 0})
        else:
            new_cfg = ms.balance.with_updates(updates)
        ms.balance = new_cfg
        if ms.game_server:
            ms.game_server.apply_balance(new_cfg)
        self._sync_damage_scales()
        if ms.quick_select and self.on_primary_balance_change:
            self.on_primary_balance_change(new_cfg)
        self.save_state()
        return new_cfg

    def add_room(self, server_id: str, name: str, gametype: int, map_id: int, player_limit: int, allow_bots: bool) -> int:
        ms = self.servers.get(server_id)
        if not ms or not ms.game_server:
            raise KeyError(f"Unknown server '{server_id}'")
        srv = ms.game_server
        rid = max([100] + [r for r in srv.rooms.keys() if r != 999]) + 1
        while rid in srv.rooms or rid == 999:
            rid += 1
        gt = int(gametype)
        plim = max(2, min(19, int(player_limit)))
        ab = bool(allow_bots) if gt != 100 else False
        encoded = _encode_room_args(name, gt, map_id, plim)
        srv.rooms[rid] = self.game_room_cls(
            room_id=rid,
            encoded_args=encoded,
            player_limit=plim,
            gametype=gt,
            persistent=True,
            list_in_lobby=True,
            allow_bots=ab,
        )
        self.save_state()
        log.info("ADMIN [%s]: added room #%d '%s' (gt=%d, map=%d, cap=%d)", server_id, rid, name, gt, map_id, plim)
        return rid

    def update_room(
        self,
        server_id: str,
        room_id: int,
        name: str,
        gametype: int,
        map_id: int,
        player_limit: int,
        allow_bots: bool,
    ) -> bool:
        ms = self.servers.get(server_id)
        if not ms or not ms.game_server:
            raise KeyError(f"Unknown server '{server_id}'")
        srv = ms.game_server
        room = srv.rooms.get(int(room_id))
        if not room or int(room_id) == 999:
            return False
        gt = int(gametype)
        mid = max(1, min(5, int(map_id)))
        plim = max(2, min(19, int(player_limit)))
        ab = bool(allow_bots) if gt != 100 else False
        old_gt = room.gametype
        clean_name = name.strip() or f"Room {room_id}"
        room.gametype = gt
        room.player_limit = plim
        room.allow_bots = ab
        room.encoded_args = _encode_room_args(clean_name, gt, mid, plim)
        if old_gt != gt and room.ai is not None:
            srv.reset_room_ai(int(room_id))
        else:
            srv.update_room_config(int(room_id), player_limit=plim, allow_bots=ab)
        self.save_state()
        log.info("ADMIN [%s]: updated room #%d '%s' (gt=%d, map=%d, cap=%d, bots=%s)", server_id, room_id, clean_name, gt, mid, plim, ab)
        return True

    def delete_room(self, server_id: str, room_id: int) -> bool:
        ms = self.servers.get(server_id)
        if not ms or not ms.game_server:
            return False
        srv = ms.game_server
        room = srv.rooms.get(room_id)
        if not room or not room.list_in_lobby:
            return False
        for c in list(room.players.values()):
            srv._leave_room(c)
        room.ai = None
        srv.rooms.pop(room_id, None)
        self.save_state()
        log.info("ADMIN [%s]: deleted room #%d", server_id, room_id)
        return True

    async def shutdown_all(self) -> None:
        for sid in list(self.servers.keys()):
            await self.stop_server(sid, save=False)

    async def reset_to_defaults(self) -> None:
        """Stop all servers, clear saved server/balance overrides, and reboot out-of-the-box defaults."""
        await self.shutdown_all()
        self.servers.clear()
        for fname in ("servers.json", "presets.json", "balance_overrides.json", "balance_rebalanced.json", "balance_archival.json"):
            p = self.data_dir / fname
            if p.exists():
                try:
                    p.unlink()
                except Exception:
                    pass
        self._load_or_init_presets()
        self._load_or_init()
        await self.start_all_desired()
        primary = self.get_primary_server()
        if primary and self.on_primary_balance_change:
            self.on_primary_balance_change(primary.balance)
        log.info("ADMIN: reset all servers and balance settings to out-of-the-box defaults")
