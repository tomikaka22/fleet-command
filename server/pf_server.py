#!/usr/bin/env python3
"""Fleet Command — Private Server Emulator for Pocket Fleet 1.5.7 (HTTP API + Lobby XML + TCP Match Servers + M3 WebUI).

Zero external dependencies (Python 3.10+ standard library only).
Designed for OCI containers (Podman / Docker / Compose), rootless systemd Quadlets, and bare metal.

Environment variables:
  PF_BIND_HOST            Bind address (default: 0.0.0.0)
  PF_PUBLIC_HOST          Public IP/hostname advertised in XML (default: auto from HTTP Host header)
  PF_HTTP_PORT            HTTP API, XML & Admin WebUI port (default: 8480)
  PF_GAME_PORT            Primary Quick-Select TCP match port (default: 8485)
  PF_ARCHIVAL_GAME_PORT   Secondary 2012 Classic TCP match port; 0 disables (default: 8486)
  PF_ARCHIVAL_RI_DELAY_MS Room-list RI sort offset for secondary server in ms (default: 35)
  PF_DATA_DIR             Persistent directory for SQLite DB, servers.json & presets.json (default: ./data)
  PF_ADMIN_TOKEN          Optional bearer token to protect /api/admin/* and the Admin WebUI
  PF_UNLOCK_EXPANSIONS    "1" to pre-activate all expansion packs by default (default: 1)
  PF_STARTING_KP          Initial Kill Points for newly registered accounts (default: 0)
  PF_AUTO_REGISTER        "1" to auto-create accounts on login if username doesn't exist (default: 0)
  PF_LOG_LEVEL            Logging level: DEBUG, INFO, WARNING, ERROR (default: INFO)
"""

import asyncio
import hashlib
import json
import logging
import os
import re
import secrets
import signal
import sqlite3
import time
from collections import deque
from dataclasses import dataclass, field
from http import HTTPStatus
from pathlib import Path
from typing import Optional
from urllib.parse import parse_qs, urlencode, urlparse

from admin_ui import ADMIN_HTML
from ai_fleet import RoomFleetAI
from balance import BalanceConfig
from game_data import ALL_EXPANSIONS_LIST, build_client_config
from server_manager import RoomSpec, ServerManager, _encode_room_args

__version__ = "1.0.0"
API_SECRET = "r8%nGQ7smTF@j0xu"
MAX_HTTP_BODY_BYTES = 2 * 1024 * 1024  # 2 MiB safety cap

logging.basicConfig(
    level=os.environ.get("PF_LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("fleetcommand")


class RingLogHandler(logging.Handler):
    """Captures recent server logs in memory for the Admin WebUI console."""

    def __init__(self, maxlen: int = 150):
        super().__init__()
        self.records: deque[dict[str, str]] = deque(maxlen=maxlen)

    def emit(self, record: logging.LogRecord):
        try:
            ts = time.strftime("%H:%M:%S", time.localtime(record.created))
            self.records.append({
                "time": ts,
                "level": record.levelname,
                "message": record.getMessage(),
            })
        except Exception:
            pass


LOG_RING = RingLogHandler(maxlen=150)
logging.getLogger().addHandler(LOG_RING)

START_MONO = time.monotonic()


def server_tms() -> int:
    """Server monotonic uptime in milliseconds (used by client ping & buff timers)."""
    return int((time.monotonic() - START_MONO) * 1000) + 1000


def sign_api_response(params: dict) -> bytes:
    """Encode OdcafApi URLVariables payload and append SHA-1 integrity hash."""
    clean = [(k, str(v)) for k, v in params.items() if v is not None]
    body = urlencode(clean)
    sig = hashlib.sha1((API_SECRET + body).encode("utf-8")).hexdigest()
    return f"{body}&hash={sig}".encode("utf-8")


def hash_password(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()


VALID_EXPANSIONS = (
    "expansion_devastator",
    "expansion_tesla",
    "expansion_infiltrator",
    "expansion_stormer",
    "expansion_quantum",
    "expansion_specialist",
)
VALID_EXPANSION_SET = set(VALID_EXPANSIONS)


def parse_expansion_list(raw: str) -> list[str]:
    """Parse both '[a~b~c]' and legacy '[a][b]' expansion_list strings into deduplicated valid tokens."""
    if not raw:
        return []
    seen: set[str] = set()
    out: list[str] = []
    for tok in re.split(r"[\[\]~,\s]+", raw.strip()):
        tok = tok.strip().lower()
        if tok in VALID_EXPANSION_SET and tok not in seen:
            seen.add(tok)
            out.append(tok)
    return out


def format_expansion_list(items: list[str]) -> str:
    """Format owned expansions for coffee_pack_string_to_array_unescaped(..., '[', ']', '~')."""
    if not items:
        return ""
    return "[" + "~".join(items) + "]"


def format_cp_list(rows: list[list[str]]) -> str:
    """Format 2D array for coffee_pack_string_to_array_unescaped(..., '[', ']', '~')."""
    if not rows:
        return ""
    return "[" + "~".join("[" + "~".join(str(x) for x in r) + "]" for r in rows) + "]"


class Database:
    def __init__(self, data_dir: str, starting_kp: int = 0, unlock_expansions: bool = False):
        os.makedirs(data_dir, exist_ok=True)
        self.data_dir = data_dir
        self.db_path = os.path.join(data_dir, "pocketfleet.db")
        self.starting_kp = starting_kp
        self.unlock_expansions = unlock_expansions
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.execute("PRAGMA synchronous=NORMAL;")
        self.conn.execute("PRAGMA busy_timeout=5000;")
        self._init_schema()

    def close(self) -> None:
        try:
            self.conn.close()
        except Exception:
            pass

    def _init_schema(self):
        cur = self.conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE COLLATE NOCASE NOT NULL,
                password_hash TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                email TEXT DEFAULT '',
                last_side TEXT DEFAULT 'none',
                player_class TEXT DEFAULT 'none',
                first_class_selection_date INTEGER DEFAULT 0,
                class_selection_locked INTEGER DEFAULT 0,
                kill_points INTEGER DEFAULT 0,
                death_points INTEGER DEFAULT 0,
                player_kill INTEGER DEFAULT 0,
                bot_kill INTEGER DEFAULT 0,
                tutorial_seen INTEGER DEFAULT 0,
                team_id INTEGER DEFAULT 0,
                expansion_list TEXT DEFAULT '',
                created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS sessions (
                session_key TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                created_at INTEGER NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS teams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE COLLATE NOCASE NOT NULL,
                tag TEXT UNIQUE COLLATE NOCASE NOT NULL,
                leader_id INTEGER NOT NULL,
                description TEXT DEFAULT '',
                min_score INTEGER DEFAULT 0,
                created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS friends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                friend_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                UNIQUE(user_id, friend_id)
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_id INTEGER NOT NULL,
                receiver_id INTEGER NOT NULL,
                subject TEXT DEFAULT '',
                body TEXT DEFAULT '',
                is_read INTEGER DEFAULT 0,
                created_at INTEGER NOT NULL
            );
            """
        )
        # Migrate any legacy unprefixed "[devastator]..." or multi-bracket "[a][b]" expansion_list rows
        # into the tilde-separated "[a~b]" format required by coffee_pack_string_to_array_unescaped.
        cur.execute(
            "UPDATE users SET expansion_list = '' WHERE expansion_list LIKE '[devastator]%'"
        )
        rows = cur.execute("SELECT id, expansion_list FROM users WHERE expansion_list != ''").fetchall()
        for r in rows:
            normalized = format_expansion_list(parse_expansion_list(r["expansion_list"] or ""))
            if normalized != (r["expansion_list"] or ""):
                cur.execute(
                    "UPDATE users SET expansion_list = ? WHERE id = ?",
                    (normalized, r["id"]),
                )
        self.conn.commit()

    def create_user(self, username: str, password: str, email: str = "") -> tuple[Optional[int], Optional[str]]:
        username = username.strip()
        if len(username) < 3 or len(username) > 20:
            return None, "Username must be between 3 and 20 characters."
        if not re.match(r"^[A-Za-z0-9_.\-]+$", username):
            return None, "Username contains invalid characters."
        if len(password) < 3:
            return None, "Password must be at least 3 characters."

        salt = secrets.token_hex(16)
        pw_hash = hash_password(password, salt)
        exp_list = ALL_EXPANSIONS_LIST if self.unlock_expansions else ""
        try:
            cur = self.conn.execute(
                """INSERT INTO users (username, password_hash, password_salt, email, kill_points, expansion_list, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (username, pw_hash, salt, email.strip(), self.starting_kp, exp_list, int(time.time())),
            )
            self.conn.commit()
            return cur.lastrowid, None
        except sqlite3.IntegrityError:
            return None, "This username is already taken."

    def authenticate(self, username: str, password: str, auto_register: bool = False) -> tuple[Optional[sqlite3.Row], Optional[str]]:
        row = self.conn.execute("SELECT * FROM users WHERE username = ?", (username.strip(),)).fetchone()
        if not row:
            if auto_register:
                uid, err = self.create_user(username, password)
                if err:
                    return None, err
                row = self.conn.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
                return row, None
            return None, "Invalid username or password."
        if hash_password(password, row["password_salt"]) != row["password_hash"]:
            return None, "Invalid username or password."
        return row, None

    def create_session(self, user_id: int) -> str:
        key = secrets.token_hex(20)
        self.conn.execute(
            "INSERT INTO sessions (session_key, user_id, created_at) VALUES (?, ?, ?)",
            (key, user_id, int(time.time())),
        )
        self.conn.commit()
        return key

    def get_session_user(self, session_key: str) -> Optional[sqlite3.Row]:
        if not session_key:
            return None
        row = self.conn.execute(
            """SELECT u.*, COALESCE(t.tag, '') AS team_tag
               FROM sessions s
               JOIN users u ON u.id = s.user_id
               LEFT JOIN teams t ON t.id = u.team_id
               WHERE s.session_key = ?""",
            (session_key,),
        ).fetchone()
        return row

    def get_user_by_id(self, user_id: int) -> Optional[sqlite3.Row]:
        return self.conn.execute(
            """SELECT u.*, COALESCE(t.tag, '') AS team_tag
               FROM users u
               LEFT JOIN teams t ON t.id = u.team_id
               WHERE u.id = ?""",
            (user_id,),
        ).fetchone()

    def get_balanced_side(self) -> str:
        c1 = self.conn.execute("SELECT COUNT(*) FROM users WHERE last_side = 'incorruptus'").fetchone()[0]
        c2 = self.conn.execute("SELECT COUNT(*) FROM users WHERE last_side = 'omnitron'").fetchone()[0]
        return "incorruptus" if c1 <= c2 else "omnitron"

    def set_side(self, user_id: int, side: str):
        if side in ("incorruptus", "omnitron"):
            self.conn.execute("UPDATE users SET last_side = ? WHERE id = ?", (side, user_id))
            self.conn.commit()

    def set_class(self, user_id: int, new_class: str, is_final: int) -> tuple[int, int]:
        row = self.conn.execute(
            "SELECT first_class_selection_date, class_selection_locked FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        first_date = row["first_class_selection_date"] if row else 0
        if first_date == 0:
            first_date = int(time.time())
        locked = 1 if is_final else 0
        self.conn.execute(
            "UPDATE users SET player_class = ?, first_class_selection_date = ?, class_selection_locked = ? WHERE id = ?",
            (new_class, first_date, locked, user_id),
        )
        self.conn.commit()
        return first_date, locked

    def increment_counter(self, user_id: int, counter_name: str, count: int):
        col_map = {
            "kill": "kill_points",
            "death": "death_points",
            "player_kill": "player_kill",
            "bot_kill": "bot_kill",
        }
        col = col_map.get(counter_name)
        if not col:
            return
        self.conn.execute(f"UPDATE users SET {col} = {col} + ? WHERE id = ?", (count, user_id))
        self.conn.commit()

    def set_tutorial_seen(self, user_id: int):
        self.conn.execute("UPDATE users SET tutorial_seen = 1 WHERE id = ?", (user_id,))
        self.conn.commit()

    def purchase_expansion(self, user_id: int, item: str) -> str:
        """Unlock a free Shop expansion pack (or execute free classreset) and return expansion_list."""
        item = item.strip().lower()
        if not item.startswith("expansion_"):
            item = f"expansion_{item}"

        row = self.conn.execute("SELECT expansion_list FROM users WHERE id = ?", (user_id,)).fetchone()
        current = (row["expansion_list"] or "") if row else ""

        if item == "expansion_classreset":
            self.conn.execute(
                "UPDATE users SET player_class = 'none', first_class_selection_date = 0, class_selection_locked = 0 WHERE id = ?",
                (user_id,),
            )
            self.conn.commit()
            return format_expansion_list(parse_expansion_list(current))

        owned = parse_expansion_list(current)
        if item in VALID_EXPANSION_SET and item not in owned:
            owned.append(item)
        updated = format_expansion_list(owned)
        if updated != current:
            self.conn.execute(
                "UPDATE users SET expansion_list = ? WHERE id = ?",
                (updated, user_id),
            )
            self.conn.commit()
        return updated

    def get_highscores(self, limit: int = 50) -> list[list[str]]:
        rows = self.conn.execute(
            "SELECT username, kill_points FROM users ORDER BY kill_points DESC, id ASC LIMIT ?",
            (limit,),
        ).fetchall()
        return [[r["username"], str(r["kill_points"])] for r in rows]

    def get_admin_stats(self) -> dict[str, int]:
        total = self.conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        inc = self.conn.execute("SELECT COUNT(*) FROM users WHERE last_side = 'incorruptus'").fetchone()[0]
        omn = self.conn.execute("SELECT COUNT(*) FROM users WHERE last_side = 'omnitron'").fetchone()[0]
        return {
            "registered_users": int(total),
            "incorruptus_count": int(inc),
            "omnitron_count": int(omn),
        }

    def list_users(self, limit: int = 100) -> list[dict]:
        rows = self.conn.execute(
            "SELECT id, username, last_side, player_class, kill_points, death_points, player_kill, bot_kill, expansion_list "
            "FROM users ORDER BY kill_points DESC, id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]


@dataclass(eq=False)
class ClientConn:
    reader: asyncio.StreamReader
    writer: asyncio.StreamWriter
    peer: str
    plid: int = 0
    uid: int = 0
    username: str = ""
    room_id: Optional[int] = None

    def send_line(self, line: str):
        if self.writer.is_closing():
            return
        try:
            self.writer.write((line + "\n").encode("utf-8"))
        except Exception:
            pass


@dataclass
class GameRoom:
    room_id: int
    encoded_args: str
    player_limit: int = 16
    dyn_args: str = ""
    gametype: int = 2
    persistent: bool = False
    list_in_lobby: bool = True
    allow_bots: bool = True
    players: dict[int, ClientConn] = field(default_factory=dict)
    ai: Optional[RoomFleetAI] = None

    def occupied_slots(self) -> set[int]:
        used = set(self.players.keys())
        if self.ai:
            used.update(self.ai.bots.keys())
        return used

    def alloc_plid(self, max_slot: int = 19) -> Optional[int]:
        # Humans always allocate from 1 upward so a real human is guaranteed lowest plid (current_master!)
        used = self.occupied_slots()
        for slot in range(1, min(max_slot, 19) + 1):
            if slot not in used:
                return slot
        return None

    def alloc_bot_plid(self, max_slot: int = 19) -> Optional[int]:
        # AI pilots allocate from 19 downward so they never steal current_master (lowest plid) from humans!
        used = self.occupied_slots()
        for slot in range(min(max_slot, 19), 0, -1):
            if slot not in used:
                return slot
        return None

    def set_player_limit(self, new_limit: int) -> None:
        """Update room player_limit and synchronize d2playerlimit= inside encoded_args."""
        clamped = max(2, min(19, int(new_limit)))
        self.player_limit = clamped
        if "d2playerlimit=" in self.encoded_args:
            self.encoded_args = re.sub(r"d2playerlimit=\d+", f"d2playerlimit={clamped}", self.encoded_args)
        elif self.encoded_args:
            self.encoded_args = f"{self.encoded_args}&d2playerlimit={clamped}"

    def display_meta(self) -> dict:
        decoded = self.encoded_args.replace("%", " ")
        meta: dict = {"name": f"Room {self.room_id}", "map_id": 1, "map_name": "Map_1", "gametype_name": f"Mode {self.gametype}"}
        for part in decoded.split("&"):
            if "=" in part:
                k, v = part.split("=", 1)
                if k == "d2roomname" and v:
                    meta["name"] = v
                elif k == "d2mapid" and v.isdigit():
                    meta["map_id"] = int(v)
                elif k == "d2mapname" and v:
                    meta["map_name"] = v
                elif k == "d2gametype_name" and v:
                    meta["gametype_name"] = v
        return meta

    def format_ri_entry(self) -> str:
        # Advertise human count so rooms stay joinable even when filled with AI pilots
        base = f"{self.room_id} {len(self.players)} {self.encoded_args}"
        if self.dyn_args:
            return f"{base} {self.dyn_args}"
        return base


class GameSocketServer:
    """Coffee Pack line-delimited TCP relay, room manager, and server-side AI fleet."""

    HASH_SUFFIX_RE = re.compile(r"\|[0-9a-fA-F]{32}$")
    SEQ_SUFFIX_RE = re.compile(r"\|S\d+$")

    def __init__(
        self,
        bind_host: str,
        port: int,
        balance: BalanceConfig,
        profile_key: str = "custom",
        label: str = "Custom Balance",
        ri_delay_ms: int = 0,
        include_lobby_chat: bool = True,
        include_benchmark: bool = True,
        human_damage_scale: float = 1.0,
        custom_room_specs: Optional[list[RoomSpec]] = None,
    ):
        self.bind_host = bind_host
        self.port = port
        self.balance = balance
        self.profile_key = profile_key
        self.label = label
        self.ri_delay_ms = max(0, int(ri_delay_ms))
        self.human_damage_scale = max(0.1, min(5.0, float(human_damage_scale)))
        self.bot_count = balance.bot_count

        self.rooms: dict[int, GameRoom] = {}
        if include_lobby_chat:
            self.rooms[999] = GameRoom(
                room_id=999,
                encoded_args="d2roomname=Global%Chat",
                player_limit=50,
                gametype=0,
                persistent=True,
                list_in_lobby=False,
                allow_bots=False,
            )

        if custom_room_specs is not None:
            for rs in custom_room_specs:
                self.rooms[rs.room_id] = GameRoom(
                    room_id=rs.room_id,
                    encoded_args=_encode_room_args(rs.name, rs.gametype, rs.map_id, rs.player_limit),
                    player_limit=rs.player_limit,
                    gametype=rs.gametype,
                    persistent=True,
                    list_in_lobby=True,
                    allow_bots=rs.allow_bots if rs.gametype != 100 else False,
                )
        else:
            is_archival = profile_key == "archival"
            id_base = 200 if is_archival else 100
            tag = "%[2012]" if is_archival else "%[New]"
            self.rooms[id_base + 1] = GameRoom(
                room_id=id_base + 1,
                encoded_args=(
                    f"d2mapid=1&d2mapname=Map_1&d2playerlimit={balance.room_player_limit}"
                    f"&d2roomname=Sector%Alpha{tag}&d2gametype=2"
                    f"&d2gametype_name=Team%Match"
                ),
                player_limit=balance.room_player_limit,
                gametype=2,
                persistent=True,
                list_in_lobby=True,
                allow_bots=True,
            )
            self.rooms[id_base + 2] = GameRoom(
                room_id=id_base + 2,
                encoded_args=(
                    f"d2mapid=2&d2mapname=Map_2&d2playerlimit={balance.room_player_limit}"
                    f"&d2roomname=Nebula%Core{tag}&d2gametype=3"
                    f"&d2gametype_name=Capture%the%Orb"
                ),
                player_limit=balance.room_player_limit,
                gametype=3,
                persistent=True,
                list_in_lobby=True,
                allow_bots=True,
            )
            self.rooms[id_base + 3] = GameRoom(
                room_id=id_base + 3,
                encoded_args=(
                    f"d2mapid=3&d2mapname=Map_3&d2playerlimit={balance.room_player_limit}"
                    f"&d2roomname=Hive%Front{tag}&d2gametype=1"
                    f"&d2gametype_name=Aerie%Invasion"
                ),
                player_limit=balance.room_player_limit,
                gametype=1,
                persistent=True,
                list_in_lobby=True,
                allow_bots=True,
            )
            self.rooms[id_base + 4] = GameRoom(
                room_id=id_base + 4,
                encoded_args=(
                    f"d2mapid=4&d2mapname=Map_4&d2playerlimit={balance.room_player_limit}"
                    f"&d2roomname=Asteroid%Belt{tag}&d2gametype=4"
                    f"&d2gametype_name=Dogfight"
                ),
                player_limit=balance.room_player_limit,
                gametype=4,
                persistent=True,
                list_in_lobby=True,
                allow_bots=True,
            )
            self.rooms[id_base + 5] = GameRoom(
                room_id=id_base + 5,
                encoded_args=(
                    f"d2mapid=5&d2mapname=Map_5&d2playerlimit={balance.beginner_player_limit}"
                    f"&d2roomname=Training%Sector{tag}&d2gametype=6"
                    f"&d2gametype_name=Beginner%Match"
                ),
                player_limit=balance.beginner_player_limit,
                gametype=6,
                persistent=True,
                list_in_lobby=True,
                allow_bots=True,
            )
            if include_benchmark:
                self.rooms[100] = GameRoom(
                    room_id=100,
                    encoded_args=(
                        "d2mapid=1&d2mapname=Map_1&d2playerlimit=8"
                        "&d2roomname=Benchmark%Arena&d2gametype=100"
                        "&d2gametype_name=Benchmark%Test%Room"
                    ),
                    player_limit=8,
                    gametype=100,
                    persistent=True,
                    list_in_lobby=True,
                    allow_bots=False,
                )

        self.next_room_id = 1
        self.active_clients: set[ClientConn] = set()

    def _strip_envelope(self, line: str) -> str:
        line = line.rstrip("\r\n")
        line = self.HASH_SUFFIX_RE.sub("", line)
        line = self.SEQ_SUFFIX_RE.sub("", line)
        return line

    def _parse_player_limit(self, encoded_args: str) -> int:
        decoded = encoded_args.replace("%", " ")
        m = re.search(r"d2playerlimit=(\d+)", decoded)
        if m:
            return max(1, min(19, int(m.group(1))))
        return 16

    def _parse_gametype(self, encoded_args: str) -> int:
        decoded = encoded_args.replace("%", " ")
        m = re.search(r"d2gametype=(\d+)", decoded)
        return int(m.group(1)) if m else 2

    def _broadcast_room(self, room: GameRoom, line: str, exclude_plid: Optional[int] = None):
        for plid, c in list(room.players.items()):
            if exclude_plid is not None and plid == exclude_plid:
                continue
            c.send_line(line)

    def _activate_room_ai(self, room: GameRoom):
        """Lazily create a mode-specific RoomFleetAI when the first human enters a room."""
        if not room.allow_bots or self.bot_count <= 0 or room.ai is not None:
            return
        room.ai = RoomFleetAI(
            room_id=room.room_id,
            gametype=room.gametype,
            target_bot_count=self.bot_count,
            tms_fn=server_tms,
            balance=self.balance,
            human_damage_scale=self.human_damage_scale,
        )

    def _ensure_room_bots(self, room: GameRoom) -> list[int]:
        """Top up server-side AI pilots in human slots (plid < 20) up to target count."""
        if not room.allow_bots or not room.players or self.bot_count <= 0:
            return []
        self._activate_room_ai(room)
        if room.ai is None:
            return []
        max_total = min(18, max(2, room.player_limit))  # Respect room limit & stay below bot_player_id_start=20
        target_bots = min(self.bot_count, max(0, max_total - len(room.players)))
        created_plids: list[int] = []
        while len(room.ai.bots) < target_bots:
            slot = room.alloc_bot_plid(max_slot=19)
            if slot is None:
                break
            tmid = room.ai.desired_team_for_new_bot()
            bot = room.ai.create_bot(slot, tmid)
            created_plids.append(bot.plid)
            self._broadcast_room(room, f"J {bot.plid} {bot.uid} {bot.name}")
            self._broadcast_room(room, f"{room.ai.format_bot_full_state(bot, spawned_flag=1)}&tms={server_tms()}")
        if created_plids:
            log.info(
                "AI: spawned %d fleet pilots in room %d (total=%d humans + %d AI)",
                len(created_plids), room.room_id, len(room.players), len(room.ai.bots),
            )
        return created_plids

    def apply_balance(self, new_balance: BalanceConfig, human_damage_scale: Optional[float] = None) -> None:
        """Hot-reload balance config into all rooms (player caps, RI delay, live AI fleets)."""
        old_std_cap = self.balance.room_player_limit
        old_beg_cap = self.balance.beginner_player_limit
        self.balance = new_balance
        self.bot_count = new_balance.bot_count
        self.ri_delay_ms = max(0, int(new_balance.ri_delay_ms))
        if human_damage_scale is not None:
            self.human_damage_scale = max(0.1, min(5.0, float(human_damage_scale)))
        for room in list(self.rooms.values()):
            # Sync persistent match room player limits when server default limits change
            if room.persistent and room.list_in_lobby and room.allow_bots:
                if room.gametype == 6 and (room.player_limit == old_beg_cap or old_beg_cap != new_balance.beginner_player_limit):
                    room.set_player_limit(new_balance.beginner_player_limit)
                elif room.gametype != 6 and (room.player_limit == old_std_cap or old_std_cap != new_balance.room_player_limit):
                    room.set_player_limit(new_balance.room_player_limit)
            if not room.allow_bots or not room.players:
                continue
            if self.bot_count <= 0:
                if room.ai:
                    for bplid in list(room.ai.bots.keys()):
                        room.ai.remove_bot(bplid)
                        self._broadcast_room(room, f"P {bplid}")
                    room.ai = None
                continue
            self._activate_room_ai(room)
            if room.ai is None:
                continue
            room.ai.apply_balance(new_balance, human_damage_scale=self.human_damage_scale)
            max_total = min(18, max(2, room.player_limit))
            target_bots = min(self.bot_count, max(0, max_total - len(room.players)))
            while len(room.ai.bots) > target_bots:
                evict = max(room.ai.bots.keys())
                room.ai.remove_bot(evict)
                self._broadcast_room(room, f"P {evict}")
            self._ensure_room_bots(room)
        log.info("BALANCE [%s :%d]: live config updated -> %s", self.profile_key, self.port, new_balance.summary())

    def update_room_config(self, room_id: int, player_limit: Optional[int] = None, allow_bots: Optional[bool] = None) -> bool:
        """Tune an individual room's player limit or bot simulation live."""
        room = self.rooms.get(room_id)
        if not room:
            return False
        if player_limit is not None:
            room.set_player_limit(player_limit)
        if allow_bots is not None and room.gametype != 100:
            room.allow_bots = bool(allow_bots)
        if room.players:
            if not room.allow_bots:
                if room.ai:
                    for bplid in list(room.ai.bots.keys()):
                        room.ai.remove_bot(bplid)
                        self._broadcast_room(room, f"P {bplid}")
                    room.ai = None
            elif self.bot_count > 0:
                self._activate_room_ai(room)
                if room.ai:
                    max_total = min(18, max(2, room.player_limit))
                    target_bots = min(self.bot_count, max(0, max_total - len(room.players)))
                    while len(room.ai.bots) > target_bots:
                        evict = max(room.ai.bots.keys())
                        room.ai.remove_bot(evict)
                        self._broadcast_room(room, f"P {evict}")
                    self._ensure_room_bots(room)
        log.info("ADMIN [%s]: room #%d updated (player_limit=%d, allow_bots=%s)", self.profile_key, room_id, room.player_limit, room.allow_bots)
        return True

    def reset_room_ai(self, room_id: int) -> bool:
        """Reset AI fleet in a room cleanly (respawning immediately if humans are present)."""
        room = self.rooms.get(room_id)
        if not room:
            return False
        if room.ai:
            for bplid in list(room.ai.bots.keys()):
                room.ai.remove_bot(bplid)
                self._broadcast_room(room, f"P {bplid}")
            room.ai = None
        if room.players and room.allow_bots and self.bot_count > 0:
            self._activate_room_ai(room)
            if room.ai:
                for hplid in room.players:
                    room.ai.register_human(hplid)
            self._ensure_room_bots(room)
        log.info("ADMIN: reset AI fleet in room %d", room_id)
        return True

    def _send_existing_bots_to_client(self, room: GameRoom, client: ClientConn):
        if not room.ai:
            return
        tms = server_tms()
        for bot in list(room.ai.bots.values()):
            client.send_line(f"J {bot.plid} {bot.uid} {bot.name}")
            client.send_line(f"{room.ai.format_bot_full_state(bot, spawned_flag=1)}&tms={tms}")

    def _alloc_slot_for_human(self, room: GameRoom, preferred: Optional[int] = None) -> Optional[int]:
        used = room.occupied_slots()
        if preferred is not None and 1 <= preferred <= 19 and preferred not in used:
            return preferred
        slot = room.alloc_plid(max_slot=19)
        if slot is not None:
            return slot
        # Room full of AI bots: evict one bot to make room for the real human!
        if room.ai and room.ai.bots:
            evict_plid = max(room.ai.bots.keys())
            room.ai.remove_bot(evict_plid)
            self._broadcast_room(room, f"P {evict_plid}")
            return evict_plid
        return None

    async def run_ai_loop(self):
        """20 Hz simulation loop for all active match rooms with server-side AI fleets."""
        while True:
            await asyncio.sleep(0.05)
            for room in list(self.rooms.values()):
                if not room.ai or not room.players:
                    continue
                try:
                    lines = room.ai.step()
                    if lines:
                        tms = server_tms()
                        for payload in lines:
                            sep = "" if payload.endswith("&") else "&"
                            self._broadcast_room(room, f"{payload}{sep}tms={tms}")
                except Exception as e:
                    log.exception("AI step error in room %d: %s", room.room_id, e)

    def _leave_room(self, client: ClientConn):
        if client.room_id is None:
            return
        room = self.rooms.get(client.room_id)
        old_plid = client.plid
        client.room_id = None
        client.plid = 0
        if not room:
            return
        if room.players.get(old_plid) is client:
            del room.players[old_plid]
            if room.ai:
                room.ai.unregister_human(old_plid)
            log.info("TCP: %s (plid=%d) left room %d (remaining=%d)", client.username, old_plid, room.room_id, len(room.players))
            self._broadcast_room(room, f"P {old_plid}")
            if not room.players:
                if room.persistent:
                    if room.ai is not None:
                        room.ai = None
                        room.dyn_args = ""
                        log.info("AI: stopped simulation in idle persistent room %d", room.room_id)
                else:
                    del self.rooms[room.room_id]
                    log.info("TCP: closed empty room %d", room.room_id)

    async def handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        peer = str(writer.get_extra_info("peername"))
        client = ClientConn(reader=reader, writer=writer, peer=peer)
        self.active_clients.add(client)
        log.debug("TCP connect from %s", peer)

        try:
            client.send_line("R?")
            await writer.drain()

            buf = b""
            while True:
                chunk = await reader.read(4096)
                if not chunk:
                    break

                # Handle Flash socket policy file request if sent
                if b"<policy-file-request/>" in chunk:
                    policy = (
                        b'<?xml version="1.0"?>'
                        b'<cross-domain-policy>'
                        b'<allow-access-from domain="*" to-ports="*" />'
                        b'</cross-domain-policy>\x00'
                    )
                    writer.write(policy)
                    await writer.drain()
                    chunk = chunk.replace(b"<policy-file-request/>\x00", b"").replace(b"<policy-file-request/>", b"")
                    if not chunk:
                        continue

                buf += chunk
                while b"\n" in buf:
                    raw_line, buf = buf.split(b"\n", 1)
                    line = self._strip_envelope(raw_line.decode("utf-8", errors="replace"))
                    if not line:
                        continue
                    # Apply optional RI-only ping offset (0ms on New Balance, ~35ms on 2012 Classic)
                    # so client Quick Select and room sorting always prioritize New Balance rooms
                    # without adding any latency during live gameplay!
                    if line == "RI" and self.ri_delay_ms > 0:
                        await asyncio.sleep(self.ri_delay_ms / 1000.0)
                    should_close = self._process_line(client, line)
                    await writer.drain()
                    if should_close:
                        return
        except (ConnectionResetError, BrokenPipeError, asyncio.IncompleteReadError):
            pass
        except Exception as e:
            log.exception("TCP error for %s: %s", peer, e)
        finally:
            self._leave_room(client)
            self.active_clients.discard(client)
            try:
                writer.close()
                await writer.wait_closed()
            except Exception:
                pass
            log.debug("TCP disconnect %s", peer)

    def _process_line(self, client: ClientConn, line: str) -> bool:
        # Quit command
        if line == "Q":
            self._leave_room(client)
            return True

        # Heartbeat
        if line == "/HB":
            return False

        # Version handshake
        if line.startswith("V "):
            client.send_line("R?")
            return False

        # Room list request (all joinable D2 rooms, including persistent Benchmark Arena)
        if line == "RI":
            entries = "|".join(r.format_ri_entry() for r in self.rooms.values() if r.list_in_lobby)
            client.send_line(f"RI D2 {entries}")
            return False

        # Single room check: RI <room_id>
        if line.startswith("RI "):
            parts = line.split()
            rid = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else -1
            room = self.rooms.get(rid)
            if not room:
                client.send_line("ER No such room")
                return False
            count = len(room.players)
            client.send_line(f"RR {rid} {count}")
            client.send_line("R?")
            return False

        # Create room: C <encoded_args> <uid> <username...>
        if line.startswith("C ") and client.room_id is None:
            parts = line.split(" ", 3)
            if len(parts) < 4:
                client.send_line("ER Invalid room request")
                return False
            _, encoded_args, uid_str, username = parts
            rid = self.next_room_id
            while rid in self.rooms:
                rid += 1
            self.next_room_id = rid + 1
            limit = self._parse_player_limit(encoded_args)
            gametype = self._parse_gametype(encoded_args)
            allow_bots = gametype != 100
            room = GameRoom(
                room_id=rid,
                encoded_args=encoded_args,
                player_limit=limit,
                gametype=gametype,
                allow_bots=allow_bots,
            )
            plid = room.alloc_plid()
            client.plid = plid
            client.uid = int(uid_str) if uid_str.isdigit() else 0
            client.username = username.strip()
            client.room_id = rid
            room.players[plid] = client
            self._activate_room_ai(room)
            if room.ai:
                room.ai.register_human(plid)
            self.rooms[rid] = room
            log.info("TCP: %s created room %d (limit=%d, gametype=%d, args=%s)", client.username, rid, limit, gametype, encoded_args)
            client.send_line(f"OK {plid}")
            client.send_line(f"J {plid} {client.uid} {client.username}")
            self._ensure_room_bots(room)
            return False

        # Reconnect: J <room_id> <plid> <uid> <username...>
        if line.startswith("J ") and client.room_id is None:
            parts = line.split(" ", 4)
            if len(parts) < 5:
                client.send_line("ER Invalid reconnect")
                return False
            _, rid_str, plid_str, uid_str, username = parts
            rid = int(rid_str) if rid_str.isdigit() else -1
            req_plid = int(plid_str) if plid_str.isdigit() else 1
            room = self.rooms.get(rid)
            if not room:
                client.send_line("ER No such room")
                return False
            plid = self._alloc_slot_for_human(room, preferred=req_plid)
            if plid is None:
                client.send_line("ER Room full")
                return False
            client.plid = plid
            client.uid = int(uid_str) if uid_str.isdigit() else 0
            client.username = username.strip()
            client.room_id = rid
            room.players[plid] = client
            self._activate_room_ai(room)
            if room.ai:
                room.ai.register_human(plid)
            client.send_line(f"OK {plid}")
            for p in list(room.players.values()):
                if p is not client:
                    client.send_line(f"J {p.plid} {p.uid} {p.username}")
            self._send_existing_bots_to_client(room, client)
            self._broadcast_room(room, f"J {plid} {client.uid} {client.username}")
            self._ensure_room_bots(room)
            return False

        # Join existing room: <room_id> <uid> <username...>
        if client.room_id is None:
            parts = line.split(" ", 2)
            if len(parts) >= 3 and parts[0].isdigit():
                rid = int(parts[0])
                uid_str, username = parts[1], parts[2].strip()
                room = self.rooms.get(rid)
                if not room:
                    client.send_line("ER No such room")
                    return False
                plid = self._alloc_slot_for_human(room)
                if plid is None:
                    client.send_line("ER Room full")
                    return False
                client.plid = plid
                client.uid = int(uid_str) if uid_str.isdigit() else 0
                client.username = username
                client.room_id = rid
                room.players[plid] = client
                self._activate_room_ai(room)
                if room.ai:
                    room.ai.register_human(plid)
                log.info("TCP: %s joined room %d as plid=%d (players=%d)", username, rid, plid, len(room.players))
                client.send_line(f"OK {plid}")
                for p in list(room.players.values()):
                    if p is not client:
                        client.send_line(f"J {p.plid} {p.uid} {p.username}")
                self._send_existing_bots_to_client(room, client)
                self._broadcast_room(room, f"J {plid} {client.uid} {client.username}")
                self._ensure_room_bots(room)
                return False

        # In-room commands
        room = self.rooms.get(client.room_id) if client.room_id is not None else None
        if not room:
            return False

        # Dynamic room arguments update: /DRA <args>&
        if line.startswith("/DRA "):
            raw_dyn = line[5:].strip().strip("&")
            room.dyn_args = raw_dyn.replace(" ", "%")
            return False

        # Whisper to specific player: /W <target_plid> <payload>
        if line.startswith("/W "):
            parts = line.split(" ", 2)
            if len(parts) == 3 and parts[1].isdigit():
                target = room.players.get(int(parts[1]))
                if target:
                    payload = parts[2]
                    sep = "" if payload.endswith("&") else "&"
                    target.send_line(f"{payload}{sep}tms={server_tms()}")
            return False

        # Log pickup traffic for diagnosing pickup behavior
        if "pull_bp=" in line or "new_bp_" in line:
            bp_parts = [p for p in line.split("&") if "bp" in p]
            log.info("PICKUP CLIENT->SERVER plid=%d: %s", client.plid, "&".join(bp_parts))

        # Feed human position/team/projectiles into server-side AI fleet
        if room.ai:
            extra = room.ai.ingest_human_packet(client.plid, line)
            if extra:
                tms = server_tms()
                for ev in extra:
                    self._broadcast_room(room, f"{ev}&tms={tms}")

        # Standard state broadcast to OTHER players in room (never echo sender's
        # own pl{id}x/y/rot back to sender; ping & tms sync uses /W <self> whispers)
        sep = "" if line.endswith("&") else "&"
        relayed = f"{line}{sep}tms={server_tms()}"
        self._broadcast_room(room, relayed, exclude_plid=client.plid)
        return False


class PocketFleetHTTPServer:
    """Minimal asyncio HTTP/1.1 server for lobby XML, wordfilter, OdcafApi, and Material You Server Manager."""

    def __init__(
        self,
        db: Database,
        server_manager: ServerManager,
        public_host: str,
        http_port: int,
        auto_register: bool = False,
        admin_token: str = "",
    ):
        self.db = db
        self.manager = server_manager
        self.public_host = public_host.strip()
        self.http_port = http_port
        self.auto_register = auto_register
        self.admin_token = admin_token.strip()
        self.started_at = time.time()
        primary = self.manager.get_primary_server()
        self.balance = primary.balance if primary else BalanceConfig.preset("custom")
        self.client_config = build_client_config(self.balance)
        self.auto_register = self.auto_register or self.balance.auto_register
        self.db.unlock_expansions = self.db.unlock_expansions or self.balance.unlock_expansions
        if self.db.starting_kp == 0:
            self.db.starting_kp = self.balance.starting_kp
        self.manager.on_primary_balance_change = self._on_primary_balance_change

    def _on_primary_balance_change(self, new_cfg: BalanceConfig) -> None:
        self.balance = new_cfg
        self.client_config = build_client_config(new_cfg)
        self.auto_register = new_cfg.auto_register
        self.db.unlock_expansions = new_cfg.unlock_expansions
        self.db.starting_kp = new_cfg.starting_kp

    def _check_admin_auth(self, headers: dict[str, str], query: dict[str, str]) -> bool:
        if not self.admin_token:
            return True
        auth = headers.get("authorization", "")
        if auth.startswith("Bearer ") and secrets.compare_digest(auth[7:].strip(), self.admin_token):
            return True
        tok = query.get("token", "")
        if tok and secrets.compare_digest(tok, self.admin_token):
            return True
        return False

    def _serialize_server_rooms(self, ms, srv: GameSocketServer) -> tuple[list[dict], int, int, int]:
        rooms_out = []
        humans_cnt = 0
        bots_cnt = 0
        active_cnt = 0
        for r in srv.rooms.values():
            if not r.list_in_lobby:
                continue
            meta = r.display_meta()
            humans = [
                {"plid": c.plid, "uid": c.uid, "username": c.username, "peer": c.peer}
                for c in sorted(r.players.values(), key=lambda x: x.plid)
            ]
            ai_snap = r.ai.snapshot() if r.ai else None
            humans_cnt += len(humans)
            if ai_snap:
                bots_cnt += ai_snap["bot_count"]
            if humans or (ai_snap and ai_snap["bot_count"] > 0):
                active_cnt += 1
            rooms_out.append({
                "room_id": r.room_id,
                "server_id": ms.server_id,
                "profile": ms.server_id,
                "server_label": ms.label,
                "server_port": ms.port,
                "server_running": ms.running,
                "quick_select": ms.quick_select,
                "badge_color": ms.badge_color,
                "balance_mode": ms.balance.mode,
                "name": meta["name"],
                "map_id": meta["map_id"],
                "map_name": meta["map_name"],
                "gametype": r.gametype,
                "gametype_name": meta["gametype_name"],
                "player_limit": r.player_limit,
                "persistent": r.persistent,
                "allow_bots": r.allow_bots,
                "humans": humans,
                "ai": ai_snap,
            })
        return rooms_out, humans_cnt, bots_cnt, active_cnt

    def _build_overview_payload(self) -> dict:
        all_rooms: list[dict] = []
        servers_out: list[dict] = []
        balances_out: dict[str, dict] = {}
        total_humans = 0
        total_bots = 0
        active_rooms = 0
        total_tcp = 0
        running_servers = 0
        running_ports: list[int] = []

        ordered = sorted(
            self.manager.servers.values(),
            key=lambda s: (0 if s.quick_select else 1, 0 if s.running else 1, s.port),
        )
        for ms in ordered:
            srv = ms.game_server
            rooms_out, h_cnt, b_cnt, a_cnt = self._serialize_server_rooms(ms, srv) if srv else ([], 0, 0, 0)
            all_rooms.extend(rooms_out)
            total_humans += h_cnt
            total_bots += b_cnt
            active_rooms += a_cnt
            tcp_c = len(srv.active_clients) if srv else 0
            total_tcp += tcp_c
            if ms.running:
                running_servers += 1
                running_ports.append(ms.port)
            balances_out[ms.server_id] = ms.balance.to_dict()
            servers_out.append({
                "server_id": ms.server_id,
                "profile": ms.server_id,
                "label": ms.label,
                "port": ms.port,
                "template": ms.template,
                "tag": ms.tag,
                "badge_color": ms.badge_color,
                "running": ms.running,
                "quick_select": ms.quick_select,
                "include_lobby_chat": ms.include_lobby_chat,
                "ri_delay_ms": ms.balance.ri_delay_ms,
                "last_error": ms.last_error,
                "tcp_clients": tcp_c,
                "humans": h_cnt,
                "bots": b_cnt,
                "active_rooms": a_cnt,
                "balance": ms.balance.to_dict(),
                "rooms": rooms_out,
            })

        db_stats = self.db.get_admin_stats()
        primary = self.manager.get_primary_server()
        primary_bal = primary.balance if primary else self.balance
        presets_list = [p.to_dict() for p in self.manager.presets.values()]
        presets_map = {p.id: p.balance.to_dict() for p in self.manager.presets.values()}
        return {
            "server": {
                "version": __version__,
                "http_port": self.http_port,
                "game_port": primary.port if primary else self.manager.default_game_port,
                "running_ports": running_ports,
                "public_host": self.public_host,
                "uptime_sec": round(time.time() - self.started_at, 1),
                "auth_required": bool(self.admin_token),
            },
            "stats": {
                "running_servers": running_servers,
                "total_servers": len(self.manager.servers),
                "total_humans": total_humans,
                "total_bots": total_bots,
                "active_rooms": active_rooms,
                "tcp_clients": total_tcp,
                **db_stats,
            },
            "balance": primary_bal.to_dict(),
            "balances": balances_out,
            "presets": presets_map,
            "presets_list": presets_list,
            "servers": servers_out,
            "blueprints": presets_list,
            "rooms": all_rooms,
            "pilots": self.db.list_users(100),
            "logs": list(LOG_RING.records),
        }

    def _resolve_host(self, headers: dict[str, str]) -> str:
        if self.public_host:
            return self.public_host
        host_hdr = headers.get("host", f"127.0.0.1:{self.http_port}")
        if ":" in host_hdr:
            return host_hdr.rsplit(":", 1)[0]
        return host_hdr

    async def handle_http(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        try:
            raw_req = await asyncio.wait_for(reader.readuntil(b"\r\n\r\n"), timeout=15)
        except Exception:
            writer.close()
            return

        try:
            header_text = raw_req.decode("utf-8", errors="replace")
            header_lines = header_text.split("\r\n")
            req_line = header_lines[0].split(" ")
            if len(req_line) < 2:
                return
            method, target = req_line[0].upper(), req_line[1]

            headers: dict[str, str] = {}
            for hl in header_lines[1:]:
                if ":" in hl:
                    k, v = hl.split(":", 1)
                    headers[k.strip().lower()] = v.strip()

            try:
                content_len = int(headers.get("content-length", "0") or "0")
            except ValueError:
                content_len = -1
            if content_len < 0 or content_len > MAX_HTTP_BODY_BYTES:
                err_body = b"Payload Too Large" if content_len > MAX_HTTP_BODY_BYTES else b"Bad Request"
                err_status = HTTPStatus.REQUEST_ENTITY_TOO_LARGE if content_len > MAX_HTTP_BODY_BYTES else HTTPStatus.BAD_REQUEST
                writer.write(
                    f"HTTP/1.1 {err_status.value} {err_status.phrase}\r\n"
                    f"Content-Type: text/plain\r\nContent-Length: {len(err_body)}\r\nConnection: close\r\n\r\n".encode("utf-8")
                    + err_body
                )
                await writer.drain()
                return
            body_bytes = b""
            if content_len > 0:
                body_bytes = await asyncio.wait_for(reader.readexactly(content_len), timeout=15)

            parsed = urlparse(target)
            path = parsed.path
            query = {k: v[-1] for k, v in parse_qs(parsed.query, keep_blank_values=True).items()}
            form = {k: v[-1] for k, v in parse_qs(body_bytes.decode("utf-8", errors="replace"), keep_blank_values=True).items()}

            host = self._resolve_host(headers)
            status, ctype, resp_body = await self._route_async(method, path, query, form, host, headers, body_bytes)

            resp = (
                f"HTTP/1.1 {status.value} {status.phrase}\r\n"
                f"Content-Type: {ctype}\r\n"
                f"Content-Length: {len(resp_body)}\r\n"
                f"Access-Control-Allow-Origin: *\r\n"
                f"Access-Control-Allow-Methods: GET, POST, OPTIONS\r\n"
                f"Access-Control-Allow-Headers: Content-Type, Authorization\r\n"
                f"Connection: close\r\n\r\n"
            ).encode("utf-8") + resp_body
            writer.write(resp)
            await writer.drain()
        except Exception as e:
            log.exception("HTTP error: %s", e)
        finally:
            try:
                writer.close()
                await writer.wait_closed()
            except Exception:
                pass

    def _json_err(self, status: HTTPStatus, msg: str) -> tuple[HTTPStatus, str, bytes]:
        return status, "application/json", json.dumps({"ok": False, "error": msg}).encode("utf-8")

    def _json_ok(self, payload: dict) -> tuple[HTTPStatus, str, bytes]:
        return HTTPStatus.OK, "application/json", json.dumps(payload).encode("utf-8")

    async def _route_async(
        self,
        method: str,
        path: str,
        query: dict[str, str],
        form: dict[str, str],
        host: str,
        headers: Optional[dict[str, str]] = None,
        body_bytes: bytes = b"",
    ) -> tuple[HTTPStatus, str, bytes]:
        headers = headers or {}
        if method == "OPTIONS":
            return HTTPStatus.NO_CONTENT, "text/plain", b""

        if path in ("/", "/admin", "/admin/"):
            return HTTPStatus.OK, "text/html; charset=utf-8", ADMIN_HTML.encode("utf-8")

        if path.startswith("/api/admin/"):
            if not self._check_admin_auth(headers, query):
                return self._json_err(HTTPStatus.UNAUTHORIZED, "Unauthorized")

            if path == "/api/admin/overview" and method == "GET":
                return self._json_ok(self._build_overview_payload())

            if path == "/api/admin/balance" and method == "GET":
                sid = query.get("server_id") or query.get("profile") or ""
                ms = self.manager.servers.get(sid) or self.manager.get_primary_server()
                if not ms:
                    return self._json_err(HTTPStatus.NOT_FOUND, "No servers")
                return self._json_ok({
                    "server_id": ms.server_id,
                    "balance": ms.balance.to_dict(),
                    "balances": {k: s.balance.to_dict() for k, s in self.manager.servers.items()},
                })

            # Parse JSON body for POST admin actions
            if method == "POST":
                try:
                    data = json.loads(body_bytes.decode("utf-8") or "{}")
                    if not isinstance(data, dict):
                        raise ValueError("JSON object expected")
                except Exception as e:
                    return self._json_err(HTTPStatus.BAD_REQUEST, str(e))

                try:
                    if path == "/api/admin/reset_defaults":
                        await self.manager.reset_to_defaults()
                        return self._json_ok({"ok": True})

                    if path == "/api/admin/servers/create":
                        ms = await self.manager.create_server(data)
                        return self._json_ok({"ok": True, "server_id": ms.server_id, "port": ms.port, "running": ms.running})

                    if path == "/api/admin/servers/start":
                        sid = str(data.get("server_id", ""))
                        ms = await self.manager.start_server(sid)
                        return self._json_ok({"ok": True, "server_id": ms.server_id, "running": ms.running})

                    if path == "/api/admin/servers/stop":
                        sid = str(data.get("server_id", ""))
                        ms = await self.manager.stop_server(sid)
                        return self._json_ok({"ok": True, "server_id": ms.server_id, "running": ms.running})

                    if path == "/api/admin/servers/restart":
                        sid = str(data.get("server_id", ""))
                        ms = await self.manager.restart_server(sid)
                        return self._json_ok({"ok": True, "server_id": ms.server_id, "running": ms.running})

                    if path == "/api/admin/servers/delete":
                        sid = str(data.get("server_id", ""))
                        ok = await self.manager.delete_server(sid)
                        return self._json_ok({"ok": ok})

                    if path == "/api/admin/servers/quick_select":
                        sid = str(data.get("server_id", ""))
                        ms = self.manager.set_quick_select(sid)
                        return self._json_ok({"ok": True, "server_id": ms.server_id})

                    if path == "/api/admin/balance":
                        sid = str(data.get("server_id") or data.get("profile") or "")
                        updated = self.manager.apply_balance(sid, data)
                        ms = self.manager.servers.get(sid) or self.manager.get_primary_server()
                        return self._json_ok({
                            "ok": True,
                            "server_id": ms.server_id if ms else sid,
                            "balance": updated.to_dict(),
                            "balances": {k: s.balance.to_dict() for k, s in self.manager.servers.items()},
                        })

                    if path == "/api/admin/preset":
                        sid = str(data.get("server_id") or data.get("profile") or "")
                        preset_name = str(data.get("preset") or data.get("preset_id") or "custom_balance")
                        updated = self.manager.apply_balance(sid, {}, preset=preset_name)
                        ms = self.manager.servers.get(sid) or self.manager.get_primary_server()
                        return self._json_ok({
                            "ok": True,
                            "server_id": ms.server_id if ms else sid,
                            "balance": updated.to_dict(),
                            "balances": {k: s.balance.to_dict() for k, s in self.manager.servers.items()},
                        })

                    if path == "/api/admin/presets/save":
                        preset = self.manager.save_preset(data)
                        return self._json_ok({
                            "ok": True,
                            "preset": preset.to_dict(),
                            "presets_list": [p.to_dict() for p in self.manager.presets.values()],
                        })

                    if path == "/api/admin/presets/delete":
                        pid = str(data.get("preset_id") or data.get("id") or "")
                        ok = self.manager.delete_preset(pid)
                        return self._json_ok({
                            "ok": ok,
                            "presets_list": [p.to_dict() for p in self.manager.presets.values()],
                        })

                    if path == "/api/admin/room/config":
                        sid = str(data.get("server_id") or data.get("profile") or "")
                        rid = int(data.get("room_id", -1))
                        plim = int(data["player_limit"]) if data.get("player_limit") is not None else None
                        abots = bool(data["allow_bots"]) if data.get("allow_bots") is not None else None
                        ok = False
                        ms = self.manager.servers.get(sid)
                        if ms and ms.game_server:
                            ok = ms.game_server.update_room_config(rid, player_limit=plim, allow_bots=abots)
                        else:
                            for m in self.manager.servers.values():
                                if m.game_server and rid in m.game_server.rooms:
                                    ok = m.game_server.update_room_config(rid, player_limit=plim, allow_bots=abots)
                                    break
                        if ok:
                            self.manager.save_state()
                        return self._json_ok({"ok": ok})

                    if path == "/api/admin/room/add":
                        sid = str(data.get("server_id") or data.get("profile") or "")
                        rid = self.manager.add_room(
                            server_id=sid,
                            name=str(data.get("name", "Custom Arena")),
                            gametype=int(data.get("gametype", 2)),
                            map_id=int(data.get("map_id", 1)),
                            player_limit=int(data.get("player_limit", 16)),
                            allow_bots=bool(data.get("allow_bots", True)),
                        )
                        return self._json_ok({"ok": True, "room_id": rid})

                    if path == "/api/admin/room/edit":
                        sid = str(data.get("server_id") or data.get("profile") or "")
                        rid = int(data.get("room_id", -1))
                        ok = self.manager.update_room(
                            server_id=sid,
                            room_id=rid,
                            name=str(data.get("name", f"Room {rid}")),
                            gametype=int(data.get("gametype", 2)),
                            map_id=int(data.get("map_id", 1)),
                            player_limit=int(data.get("player_limit", 16)),
                            allow_bots=bool(data.get("allow_bots", True)),
                        )
                        return self._json_ok({"ok": ok, "room_id": rid})

                    if path == "/api/admin/room/delete":
                        sid = str(data.get("server_id") or data.get("profile") or "")
                        rid = int(data.get("room_id", -1))
                        ok = self.manager.delete_room(sid, rid)
                        return self._json_ok({"ok": ok})

                    if path == "/api/admin/room/reset":
                        sid = str(data.get("server_id") or data.get("profile") or "")
                        rid = int(data.get("room_id", -1))
                        ok = False
                        ms = self.manager.servers.get(sid)
                        if ms and ms.game_server:
                            ok = ms.game_server.reset_room_ai(rid)
                        else:
                            for m in self.manager.servers.values():
                                if m.game_server and rid in m.game_server.rooms:
                                    ok = m.game_server.reset_room_ai(rid)
                                    break
                        return self._json_ok({"ok": ok})
                except (KeyError, ValueError, RuntimeError) as e:
                    return self._json_err(HTTPStatus.BAD_REQUEST, str(e))

            return self._json_err(HTTPStatus.NOT_FOUND, "Not found")

        if path == "/health":
            running = self.manager.get_running_servers()
            human_pilots = 0
            active_bots = 0
            for ms in running:
                srv = ms.game_server
                if srv:
                    for r in srv.rooms.values():
                        human_pilots += len(r.players)
                        if r.ai:
                            active_bots += len(r.ai.bots)
            return self._json_ok({
                "status": "ok",
                "version": __version__,
                "running_servers": len(running),
                "total_servers": len(self.manager.servers),
                "human_pilots": human_pilots,
                "active_bots": active_bots,
                "servers": {s.server_id: {"port": s.port, "running": s.running} for s in self.manager.servers.values()},
            })

        if path == "/crossdomain.xml":
            xml = (
                '<?xml version="1.0"?>\n'
                '<cross-domain-policy>\n'
                '  <allow-access-from domain="*" to-ports="*" />\n'
                '</cross-domain-policy>\n'
            ).encode("utf-8")
            return HTTPStatus.OK, "application/xml", xml

        if path == "/xml2/main.xml":
            proto = headers.get("x-forwarded-proto", "").split(",")[0].strip().lower()
            if proto in ("http", "https"):
                raw_host = headers.get("x-forwarded-host", headers.get("host", "")).split(",")[0].strip()
                explicit_port = ""
                if ":" in raw_host and not raw_host.endswith("]"):
                    p = raw_host.rsplit(":", 1)[1].strip()
                    if p.isdigit() and not ((proto == "http" and p == "80") or (proto == "https" and p == "443")):
                        explicit_port = f":{p}"
                base_url = f"{proto}://{host}{explicit_port}"
            else:
                base_url = f"http://{host}:{self.http_port}"
            xml = (
                f'<setup apiurl="{base_url}/api.php" '
                f'serverxml="{base_url}/xml/" />\n'
            ).encode("utf-8")
            log.info("HTTP: 200 %s (base=%s)", path, base_url)
            return HTTPStatus.OK, "application/xml", xml

        if path == "/xml2/pocketfleet_lobby.xml":
            chat_port = self.manager.get_lobby_chat_port()
            xml = (
                f'<servers>\n'
                f'  <server host="{host}" port="{chat_port}">\n'
                f'    <room roomid="999" name="Global Chat" mapid="1" mapname="Lobby" />\n'
                f'  </server>\n'
                f'</servers>\n'
            ).encode("utf-8")
            log.info("HTTP: 200 %s (host=%s:%d)", path, host, chat_port)
            return HTTPStatus.OK, "application/xml", xml

        if path in ("/xml/pocketfleet.xml", "/xml/room_data.xml"):
            running = self.manager.get_running_servers()
            lines = ["<servers>"]
            for ms in running:
                lines.append(f'  <server host="{host}" port="{ms.port}" />')
            lines.append("</servers>\n")
            xml = "\n".join(lines).encode("utf-8")
            ports = ",".join(str(s.port) for s in running)
            log.info("HTTP: 200 %s (%s:[%s])", path, host, ports)
            return HTTPStatus.OK, "application/xml", xml

        if path == "/wordfilter.json":
            log.info("HTTP: 200 %s", path)
            return HTTPStatus.OK, "application/json", b"[]"

        if path == "/api.php":
            func = query.get("func", "")
            resp_params = self._handle_api(func, form, host)
            log.info("API: func=%s ok=%s", func, resp_params.get("ok", "?"))
            return HTTPStatus.OK, "application/x-www-form-urlencoded; charset=utf-8", sign_api_response(resp_params)

        log.warning("HTTP: 404 %s %s (query=%s)", method, path, query)
        return HTTPStatus.NOT_FOUND, "text/plain", b"Not Found"

    def _handle_api(self, func: str, form: dict[str, str], host: str) -> dict:
        if func == "get_session":
            username = form.get("username", "")
            password = form.get("password", "")
            user, err = self.db.authenticate(username, password, auto_register=self.auto_register)
            if err or not user:
                return {"ok": "0", "error": err or "Login failed."}
            skey = self.db.create_session(user["id"])
            res: dict[str, str] = {
                "ok": "1",
                "session_key": skey,
                "queue": "0",
                "user_id": str(user["id"]),
                "cck_count": str(len(self.client_config)),
            }
            for idx, (k, v) in enumerate(self.client_config.items()):
                res[f"cck_{idx}"] = k
                res[f"ccv_{idx}"] = v
            return res

        if func == "player_register":
            uid, err = self.db.create_user(
                form.get("username", ""),
                form.get("password", ""),
                form.get("email", ""),
            )
            if err:
                return {"ok": "0", "error": err}
            return {"ok": "1", "user_id": str(uid)}

        if func == "get_highscores":
            rows = self.db.get_highscores(50)
            return {"ok": "1", "highscore_list": format_cp_list(rows)}

        if func == "player_reset_password":
            return {"ok": "0", "error": "Password reset email is not configured on this private server."}

        # Authenticated endpoints
        user = self.db.get_session_user(form.get("session_key", ""))
        if not user:
            return {"ok": "0", "error": "Invalid session. Please log in again."}
        uid = int(user["id"])

        if func == "player_get_data":
            exp_list = ALL_EXPANSIONS_LIST if self.db.unlock_expansions else (user["expansion_list"] or "")
            return {
                "ok": "1",
                "username": user["username"],
                "team_tag": user["team_tag"] or "",
                "team_id": str(user["team_id"] or 0),
                "class": user["player_class"] or "none",
                "email": user["email"] or "local@pocketfleet",
                "kill_points": str(user["kill_points"]),
                "death_points": str(user["death_points"]),
                "player_kill": str(user["player_kill"]),
                "bot_kill": str(user["bot_kill"]),
                "last_side": user["last_side"] or "none",
                "expansion_list": exp_list,
                "tutorial_seen": "1" if self.balance.skip_tutorial else str(user["tutorial_seen"]),
                "class_selection_locked": str(user["class_selection_locked"]),
                "first_class_selection_date": str(user["first_class_selection_date"]),
                "server_time": str(int(time.time())),
            }

        if func == "default_side":
            return {"ok": "1", "side": self.db.get_balanced_side()}

        if func == "player_change_side":
            new_side = form.get("new_side", "")
            if new_side not in ("incorruptus", "omnitron"):
                return {"ok": "0", "error": "Invalid side."}
            self.db.set_side(uid, new_side)
            return {"ok": "1"}

        if func == "player_change_class":
            new_class = form.get("new_class", "none")
            is_final = int(form.get("final", "0") or "0")
            first_date, locked = self.db.set_class(uid, new_class, is_final)
            return {
                "ok": "1",
                "first_class_selection_date": str(first_date),
                "class_selection_locked": str(locked),
            }

        if func == "player_tutorial_seen":
            self.db.set_tutorial_seen(uid)
            return {"ok": "1"}

        if func == "player_set_purchase":
            item = form.get("item", "")
            updated_exp = self.db.purchase_expansion(uid, item)
            exp_out = ALL_EXPANSIONS_LIST if self.db.unlock_expansions else updated_exp
            log.info("SHOP: %s (uid=%d) purchased %s for FREE -> %s", user["username"], uid, item, exp_out)
            return {"ok": "1", "expansion_list": exp_out}

        if func == "score_increment_counter":
            counter = form.get("counter_name", "")
            count = int(float(form.get("count", "1") or "1"))
            self.db.increment_counter(uid, counter, count)
            return {"ok": "1"}

        if func == "get_server_createroom_status":
            srvs = self.manager.get_running_servers()
            res = {"ok": "1", "server_cnt": str(len(srvs))}
            for idx, ms in enumerate(srvs):
                res[f"server{idx}_name"] = f"{host}:{ms.port}"
                res[f"server{idx}_enabled"] = "1"
            return res

        if func == "pm_check":
            return {"ok": "1", "friend_pending_count": "0", "unread_count": "0"}

        if func == "player_get_summary":
            target_id = int(form.get("target_user_id", form.get("user_id", str(uid))) or uid)
            t = self.db.get_user_by_id(target_id) or user
            return {
                "ok": "1",
                "username": t["username"],
                "kill_points": str(t["kill_points"]),
                "death_points": str(t["death_points"]),
                "friendship_status": "none",
            }

        if func in ("pm_list", "friend_list", "friend_get_list", "team_get_list", "team_search", "player_search"):
            return {"ok": "1", "list": "", "pm_list": "", "friend_list": "", "team_list": "", "player_list": ""}

        if func in ("ping_log", "log_etherlord_visit", "demo", "player_set_email"):
            return {"ok": "1"}

        log.warning("Unhandled API func: %s (params=%s)", func, {k: v for k, v in form.items() if k != "password"})
        return {"ok": "1"}


async def main():
    bind_host = os.environ.get("PF_BIND_HOST", "0.0.0.0")
    public_host = os.environ.get("PF_PUBLIC_HOST", "")
    http_port = int(os.environ.get("PF_HTTP_PORT", "8480"))
    game_port = int(os.environ.get("PF_GAME_PORT", "8485"))
    archival_game_port = int(os.environ.get("PF_ARCHIVAL_GAME_PORT", "8486"))
    archival_ri_delay_ms = int(os.environ.get("PF_ARCHIVAL_RI_DELAY_MS", "35"))
    data_dir = os.environ.get("PF_DATA_DIR", os.path.join(os.path.dirname(__file__), "data"))
    unlock_exp = os.environ.get("PF_UNLOCK_EXPANSIONS", "1") == "1"
    starting_kp = int(os.environ.get("PF_STARTING_KP", "0"))
    auto_reg = os.environ.get("PF_AUTO_REGISTER", "0") == "1"
    admin_token = os.environ.get("PF_ADMIN_TOKEN", "")

    db = Database(data_dir=data_dir, starting_kp=starting_kp, unlock_expansions=unlock_exp)
    manager = ServerManager(
        bind_host=bind_host,
        data_dir=data_dir,
        default_game_port=game_port,
        default_archival_port=archival_game_port,
        archival_ri_delay_ms=archival_ri_delay_ms,
        game_server_factory=GameSocketServer,
        game_room_cls=GameRoom,
    )
    http_srv = PocketFleetHTTPServer(
        db=db,
        server_manager=manager,
        public_host=public_host,
        http_port=http_port,
        auto_register=auto_reg,
        admin_token=admin_token,
    )

    await manager.start_all_desired()
    web_server = await asyncio.start_server(http_srv.handle_http, bind_host, http_port)

    log.info("Fleet Command Server v%s started!", __version__)
    log.info("  Admin WebUI (M3)        : http://%s:%d/admin", bind_host, http_port)
    log.info("  HTTP API & Lobby XML    : http://%s:%d", bind_host, http_port)
    for ms in manager.servers.values():
        state = "UP" if ms.running else "STOPPED"
        qs = " [Quick Select]" if ms.quick_select else ""
        log.info("  Managed TCP [%s] %-14s : %s:%d%s (%s)", state, ms.label, bind_host, ms.port, qs, ms.balance.summary())
    log.info("  Public Host             : %s", public_host or "(auto-detected from HTTP Host header)")
    log.info("  Servers State           : %s", manager.state_path)
    log.info("  Presets Store           : %s", manager.presets_path)
    log.info("  SQLite DB               : %s", db.db_path)

    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop_event.set)
        except NotImplementedError:
            pass

    serve_task = asyncio.create_task(web_server.serve_forever())
    try:
        await stop_event.wait()
        log.info("Shutdown signal received; stopping servers cleanly...")
    finally:
        serve_task.cancel()
        try:
            await serve_task
        except asyncio.CancelledError:
            pass
        web_server.close()
        try:
            await web_server.wait_closed()
        except Exception:
            pass
        await manager.shutdown_all()
        db.close()
        log.info("Fleet Command Server stopped.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
