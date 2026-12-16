"""Automated unit and integration tests for Fleet Command Server."""

from __future__ import annotations

import asyncio
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "server"))

from balance import BalanceConfig
from pf_server import (
    Database,
    GameRoom,
    GameSocketServer,
    PocketFleetHTTPServer,
    __version__,
)
from server_manager import ServerManager


class BalanceConfigTests(unittest.TestCase):
    def test_factory_presets_and_clamping(self):
        custom = BalanceConfig.preset("custom")
        archival = BalanceConfig.preset("archival")

        self.assertEqual(custom.mode, "custom")
        self.assertEqual(custom.ship_hp_mult, 3.0)
        self.assertEqual(custom.ship_speed_mult, 1.25)
        self.assertEqual(custom.bot_count, 13)
        self.assertEqual(custom.weapon1_cooldown_ms, 0)
        self.assertEqual(custom.weapon1_overheat_ms, 0)
        self.assertTrue(custom.unlock_all_kp and custom.free_shop and custom.unlock_expansions)

        self.assertEqual(archival.mode, "archival")
        self.assertEqual(archival.ship_hp_mult, 1.0)
        self.assertEqual(archival.ship_speed_mult, 1.0)
        self.assertEqual(archival.bot_count, 0)
        self.assertEqual(archival.room_player_limit, 12)
        self.assertEqual(archival.weapon1_cooldown_ms, 0)
        self.assertEqual(archival.shockwave_push, 20)
        self.assertEqual(archival.cluster_count, 5)
        self.assertEqual(archival.asteroid_count, 5)
        self.assertEqual(archival.capture_the_orb_kp_prize, 4)
        self.assertTrue(archival.unlock_all_kp and archival.free_shop and archival.unlock_expansions)

        clamped = custom.with_updates({"room_player_limit": 999, "bot_count": -5, "bot_skill": 5.0})
        self.assertEqual(clamped.room_player_limit, 19)
        self.assertEqual(clamped.bot_count, 0)
        self.assertEqual(clamped.bot_skill, 1.0)


class ServerIntegrationTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self.data_dir = self._tmpdir.name
        self.db = Database(data_dir=self.data_dir, starting_kp=0, unlock_expansions=True)
        self.mgr = ServerManager(
            bind_host="127.0.0.1",
            data_dir=self.data_dir,
            default_game_port=0,
            default_archival_port=0,
            archival_ri_delay_ms=35,
            game_server_factory=GameSocketServer,
            game_room_cls=GameRoom,
        )
        # Assign ephemeral-safe high ports for test isolation
        self.mgr.servers["custom_balance"].port = 19485
        self.mgr.servers["custom_balance"].game_server.port = 19485
        self.http = PocketFleetHTTPServer(
            db=self.db,
            server_manager=self.mgr,
            public_host="127.0.0.1",
            http_port=19480,
            admin_token="secret-test-token",
        )
        await self.mgr.start_all_desired()

    async def asyncTearDown(self):
        await self.mgr.shutdown_all()
        self.db.close()
        self._tmpdir.cleanup()

    async def _req(self, method: str, path: str, body=None, headers=None, query=None):
        raw = json.dumps(body).encode("utf-8") if isinstance(body, dict) else (body or b"")
        return await self.http._route_async(
            method, path, query or {}, {}, "127.0.0.1", headers or {}, raw
        )

    async def test_health_and_xml_endpoints(self):
        st, _, body = await self._req("GET", "/health")
        self.assertEqual(st.value, 200)
        payload = json.loads(body.decode("utf-8"))
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["version"], __version__)
        self.assertEqual(payload["running_servers"], 1)

        st, _, xml = await self._req("GET", "/xml/pocketfleet.xml")
        self.assertEqual(st.value, 200)
        self.assertIn('port="19485"', xml.decode("utf-8"))

    async def test_admin_auth_and_preset_crud(self):
        # Unauthenticated admin request rejected
        st, _, _ = await self._req("GET", "/api/admin/overview")
        self.assertEqual(st.value, 401)

        auth = {"authorization": "Bearer secret-test-token"}
        st, _, body = await self._req("GET", "/api/admin/overview", headers=auth)
        self.assertEqual(st.value, 200)
        ov = json.loads(body.decode("utf-8"))
        self.assertEqual([p["id"] for p in ov["presets_list"]], ["custom_balance", "classic_2012"])

        # Create preset
        st, _, body = await self._req(
            "POST",
            "/api/admin/presets/save",
            headers=auth,
            body={
                "name": "Turbo Test",
                "badge_color": "rose",
                "template": "dogfight",
                "balance": {"ship_speed_mult": 1.6, "bot_count": 10},
            },
        )
        self.assertEqual(st.value, 200)
        saved = json.loads(body.decode("utf-8"))
        self.assertEqual(saved["preset"]["id"], "turbo_test")
        self.assertEqual(saved["preset"]["balance"]["ship_speed_mult"], 1.6)

        # Spin up server from custom preset
        st, _, body = await self._req(
            "POST",
            "/api/admin/servers/create",
            headers=auth,
            body={"blueprint": "turbo_test", "port": 19487, "auto_start": True},
        )
        self.assertEqual(st.value, 200)
        created = json.loads(body.decode("utf-8"))
        self.assertTrue(created["running"])
        self.assertEqual(self.mgr.servers[created["server_id"]].balance.ship_speed_mult, 1.6)

        # Clone existing server
        st, _, body = await self._req(
            "POST",
            "/api/admin/servers/create",
            headers=auth,
            body={
                "label": "Turbo Clone",
                "preset": f"server:{created['server_id']}",
                "port": 19488,
                "save_as_preset": True,
                "auto_start": True,
            },
        )
        self.assertEqual(st.value, 200)
        self.assertIn("turbo_clone", self.mgr.presets)

        # Delete user preset
        st, _, body = await self._req(
            "POST", "/api/admin/presets/delete", headers=auth, body={"preset_id": "turbo_test"}
        )
        self.assertEqual(st.value, 200)
        self.assertNotIn("turbo_test", self.mgr.presets)

        # Add & edit a room live
        st, _, body = await self._req(
            "POST",
            "/api/admin/room/add",
            headers=auth,
            body={"server_id": "custom_balance", "name": "Temp Arena", "gametype": 2, "map_id": 1, "player_limit": 12, "allow_bots": True},
        )
        self.assertEqual(st.value, 200)
        rid = json.loads(body)["room_id"]
        st, _, body = await self._req(
            "POST",
            "/api/admin/room/edit",
            headers=auth,
            body={"server_id": "custom_balance", "room_id": rid, "name": "Solar Rift", "gametype": 3, "map_id": 4, "player_limit": 14, "allow_bots": False},
        )
        self.assertEqual(st.value, 200)
        self.assertTrue(json.loads(body)["ok"])
        edited = self.mgr.servers["custom_balance"].game_server.rooms[rid]
        meta = edited.display_meta()
        self.assertEqual(meta["name"], "Solar Rift")
        self.assertEqual(meta["map_id"], 4)
        self.assertEqual(edited.gametype, 3)
        self.assertEqual(edited.player_limit, 14)
        self.assertFalse(edited.allow_bots)

    async def test_game_api_register_and_login(self):
        uid, err = self.db.create_user("AcePilot", "hunter2")
        self.assertIsNotNone(uid)
        self.assertIsNone(err)

        resp = self.http._handle_api("get_session", {"username": "AcePilot", "password": "hunter2"}, "127.0.0.1")
        self.assertEqual(resp["ok"], "1")
        self.assertIn("session_key", resp)

        pdata = self.http._handle_api("player_get_data", {"session_key": resp["session_key"]}, "127.0.0.1")
        self.assertEqual(pdata["ok"], "1")
        self.assertEqual(pdata["username"], "AcePilot")
        self.assertIn("expansion_devastator", pdata["expansion_list"])


class AdminUISyntaxTests(unittest.TestCase):
    def test_embedded_js_syntax(self):
        node = subprocess.run(["which", "node"], capture_output=True, text=True)
        if node.returncode != 0:
            self.skipTest("node not installed")
        html = (ROOT / "server" / "admin_ui.py").read_text("utf-8")
        m = re.search(r"<script>(.*)</script>", html, re.S)
        self.assertIsNotNone(m)
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
            f.write(m.group(1))
            js_path = Path(f.name)
        try:
            res = subprocess.run(["node", "--check", str(js_path)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, msg=res.stderr)
        finally:
            js_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
