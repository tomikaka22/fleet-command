#!/usr/bin/env python3
"""Patch hardcoded server URLs and target FPS (default 120fps) in pocketfleet.swf."""

import argparse
import struct
import zlib


def read_u30(buf: bytes, pos: int) -> tuple[int, int]:
    res = 0
    shift = 0
    while True:
        b = buf[pos]
        pos += 1
        res |= (b & 0x7F) << shift
        if not (b & 0x80):
            return res, pos
        shift += 7


def write_u30(val: int) -> bytes:
    out = bytearray()
    while True:
        b = val & 0x7F
        val >>= 7
        if val:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def patch_abc_strings(abc: bytes, replacements: dict[str, str]) -> tuple[bytes, int]:
    pos = 4  # minor + major version
    n, pos = read_u30(abc, pos)
    for _ in range(max(0, n - 1)):
        _, pos = read_u30(abc, pos)
    n, pos = read_u30(abc, pos)
    for _ in range(max(0, n - 1)):
        _, pos = read_u30(abc, pos)
    n, pos = read_u30(abc, pos)
    pos += max(0, n - 1) * 8

    str_start = pos
    n, pos = read_u30(abc, pos)
    new_str_pool = bytearray()
    new_str_pool.extend(write_u30(n))
    replaced = 0

    for _ in range(max(0, n - 1)):
        slen, pos = read_u30(abc, pos)
        raw_s = abc[pos : pos + slen]
        pos += slen
        s = raw_s.decode("utf-8", errors="surrogateescape")
        if s in replacements:
            new_s = replacements[s]
            print(f"  Patched URL: {s!r} -> {new_s!r}")
            raw_s = new_s.encode("utf-8")
            replaced += 1
        new_str_pool.extend(write_u30(len(raw_s)))
        new_str_pool.extend(raw_s)

    new_abc = abc[:str_start] + bytes(new_str_pool) + abc[pos:]
    return new_abc, replaced


def patch_abc_high_fps(abc: bytes, fps: int) -> bytes:
    if fps <= 23:
        return abc

    # 1. Lower time_based clamp floor from 0.5 (double idx 20 = 0x14) to 0.1 (double idx 27 = 0x1b)
    #    so time_based = 20 / 120 = 0.1667 keeps exact original game speed at 120 FPS.
    old_clamp = bytes.fromhex("d066dc302f140c7f0100d02f1468dc30")
    new_clamp = bytes.fromhex("d066dc302f1b0c7f0100d02f1b68dc30")
    assert abc.count(old_clamp) == 1, f"Expected 1 time_based clamp, found {abc.count(old_clamp)}"
    abc = abc.replace(old_clamp, new_clamp, 1)
    print(f"  Patched time_based floor: 0.5 -> 0.1 (for {fps} FPS)")

    # 2. Scale per-frame ship inertia divisor (14 at 23fps) proportionally so ship drift feels authentic.
    scaled_inertia = min(120, max(14, round(14 * fps / 23)))
    old_inertia = bytes.fromhex("d066bc0aa1240ea2756304")
    new_inertia = bytes.fromhex("d066bc0aa124") + bytes([scaled_inertia]) + bytes.fromhex("a2756304")
    assert abc.count(old_inertia) == 1, f"Expected 1 inertia constant, found {abc.count(old_inertia)}"
    abc = abc.replace(old_inertia, new_inertia, 1)
    print(f"  Patched ship inertia divisor: 14 -> {scaled_inertia}")

    return abc


def patch_abc_pickups(abc: bytes) -> bytes:
    """Make bonus pack pickups trigger direct magnetic pull immediately on proximity."""
    # bonus_pack_catch_distance: pushbyte 80 (0x50) -> pushbyte 125 (0x7d)
    old_catch = bytes.fromhex("d0245068b23cd2124bedff")
    new_catch = bytes.fromhex("d0247d68b23cd2124bedff")
    assert abc.count(old_catch) == 1, f"Expected 1 bonus_pack_catch_distance, found {abc.count(old_catch)}"
    abc = abc.replace(old_catch, new_catch, 1)

    # bonus_pack_timeout: pushshort 10000 (0x90 0x4e) -> pushshort 16000 (0x80 0x7d)
    old_timeout = bytes.fromhex("d025904e68da2bd212330600")
    new_timeout = bytes.fromhex("d025807d68da2bd212330600")
    assert abc.count(old_timeout) == 1, f"Expected 1 bonus_pack_timeout, found {abc.count(old_timeout)}"
    abc = abc.replace(old_timeout, new_timeout, 1)

    # bonus_pack_pause_after_spawn: pushshort 1000 (0xe8 0x07) -> pushshort 128 (0x80 0x01)
    old_pause = bytes.fromhex("d025e80768d712d212d10200")
    new_pause = bytes.fromhex("d025800168d712d212d10200")
    assert abc.count(old_pause) == 1, f"Expected 1 bonus_pack_pause_after_spawn, found {abc.count(old_pause)}"
    abc = abc.replace(old_pause, new_pause, 1)

    # Direct magnetic pull inside run_bonus_packs (225B -> 225B):
    # Checks pl{plid}hp > 0 && being_pulled == 0 && check_quick_collision(..., 135),
    # then directly sets being_pulled = plid, pull_timer = getTimer() + 5000, and syncs pull_bp.
    old_run_bp = bytes.fromhex(
        "d02c8e0cd066e616a02cb70ba066ca262400af2a120a000029d066f01c66e12f27ab12bb0000"
        "d02c8e0cd066e616a02cb20fa066ca262c0114a5000065016c0166ef062400ab2a1221000029"
        "65016c0166b12e5dc42f46c42f005dfb3dd066da2bd066d712a146fb3d01a0ad12710000d0d0"
        "d066e61646f13d0166b82fd0d066e61646f13d0166d51265016c0166922566b82f65016c0166"
        "922566d512d066b23c46ce120512380000d02c8e0cd066e616a02cb20fa065016c01669a1761"
        "ca26d02c8b19d066e616a02cb827a0d02c8e0cd066e616a02cb20fa066ca26a068f32e"
    )
    new_run_bp = bytes.fromhex(
        "d02c8e0cd066e616a02cb70ba066ca262400af12ca0000"
        "65016c0166ef06240014bd0000"
        "d0d0d066e61646f13d0166b82fd0d066e61646f13d0166d51265016c0166922566b82f65016c0166922566d51225870146ce120512850000"
        "65016c01d066e61661ef06"
        "65016c015dc42f46c42f005dfb3d25882746fb3d01a061c637"
        "d02c8b19d066e616a02cb827a065016c01669a17a068f32e"
    ) + (b"\x02" * 73)
    assert len(old_run_bp) == len(new_run_bp) == 225
    assert abc.count(old_run_bp) == 1, f"Expected 1 run_bonus_packs catch slice, found {abc.count(old_run_bp)}"
    abc = abc.replace(old_run_bp, new_run_bp, 1)

    print("  Patched pickups: direct magnetic pull (radius 135px), timeout 16s")
    return abc


def patch_abc_shop(abc: bytes) -> bytes:
    """Fix Shop close button on AIR 51.5 and route expansion purchases to free local server unlock."""
    # 1. open_gui_powerup_store: skip premature gui_purchase_shield.visible = false before frame1 runs
    #    so TypeError #1010 doesn't abort before powerup_store_open_flag = true is set.
    old_open_store = bytes.fromhex("09d02c1a66ca2666fe162761e12fd212d7ffff")
    new_open_store = bytes.fromhex("09") + (b"\x02" * 13) + bytes.fromhex("d212d7ffff")
    assert len(old_open_store) == len(new_open_store) == 19
    assert abc.count(old_open_store) == 1, f"Expected 1 open_gui_powerup_store slice, found {abc.count(old_open_store)}"
    abc = abc.replace(old_open_store, new_open_store, 1)

    # 2. gui_powerup_store.frame1: instantiate gui_purchase_shield_holder without addChild overlay
    #    so it never covers the CLOSE button or expansion item rows.
    old_store_f1 = bytes.fromhex("d05daa2c5d454a450046aa2c0168952f")
    new_store_f1 = bytes.fromhex("d00202025d454a45000202020268952f")
    assert len(old_store_f1) == len(new_store_f1) == 16
    assert abc.count(old_store_f1) == 1, f"Expected 1 gui_powerup_store.frame1 slice, found {abc.count(old_store_f1)}"
    abc = abc.replace(old_store_f1, new_store_f1, 1)

    # 3. test_server_before_purchase: bypass payment_is_disabled_on_device != 0 Play Market check
    old_test_purch = bytes.fromhex("d066883c2400142c0000")
    new_test_purch = b"\x02" * 10
    assert len(old_test_purch) == len(new_test_purch) == 10
    assert abc.count(old_test_purch) == 1, f"Expected 1 test_server_before_purchase slice, found {abc.count(old_test_purch)}"
    abc = abc.replace(old_test_purch, new_test_purch, 1)

    # 4. execute_purchase_item: replace dead AndroidIAB.androidIAB.purchaseItem("expansion_" + param1)
    #    with direct free server unlock: this.player_set_purchase("android", "expansion_" + param1, ...)
    old_exec_purch = bytes.fromhex("60f93466833b2c8b24d1a04fd93d012ceb302cff1e14b60000")
    new_exec_purch = bytes.fromhex("d02ceb302c8b24d1a02ceb302ceb302ceb304ff23105020247")
    assert len(old_exec_purch) == len(new_exec_purch) == 25
    assert abc.count(old_exec_purch) == 1, f"Expected 1 execute_purchase_item slice, found {abc.count(old_exec_purch)}"
    abc = abc.replace(old_exec_purch, new_exec_purch, 1)

    # 5. AndroidIAB_consume_everything: return immediately instead of calling dead Play Billing inventory
    old_consume = bytes.fromhex("60f93466833b4f912b00")
    new_consume = bytes.fromhex("47") + (b"\x02" * 9)
    assert len(old_consume) == len(new_consume) == 10
    assert abc.count(old_consume) == 1, f"Expected 1 AndroidIAB_consume_everything slice, found {abc.count(old_consume)}"
    abc = abc.replace(old_consume, new_consume, 1)

    # 6. gui_expansion_buy_button_297.frame1: remove fragile 6x .parent chain and set
    #    mouseEnabled = false & mouseChildren = false on the BUY button itself so tapping directly
    #    on BUY hits the parent item_<name>_expansion card and triggers expansion_item_clicked.
    old_buy_btn = bytes.fromhex(
        "d030d066eb0a60ec3066ec3066ec3066ec3066ec3066ec302ca802466f0161b43cd066eb0a2761862c4747"
    )
    new_buy_btn = bytes.fromhex(
        "d030"
        "d066eb0a2ca80261b43c"
        "d066eb0a2761862c"
        "d02761862c"
        "d027619106"
        "47"
    ) + (b"\x02" * 12)
    assert len(old_buy_btn) == len(new_buy_btn) == 43
    assert abc.count(old_buy_btn) == 1, f"Expected 1 gui_expansion_buy_button_297.frame1 slice, found {abc.count(old_buy_btn)}"
    abc = abc.replace(old_buy_btn, new_buy_btn, 1)

    # 7. gui_powerup_store.execute_close_powerup_store: skip init_gameControllerFocusScreen_previous()
    #    so stale controller focus history can never throw TypeError #1009 before removeChild(this).
    old_close_store = bytes.fromhex("5dd30b60fd1a46d30b014f801a00")
    new_close_store = b"\x02" * 14
    assert len(old_close_store) == len(new_close_store) == 14
    assert abc.count(old_close_store) == 1, f"Expected 1 execute_close_powerup_store slice, found {abc.count(old_close_store)}"
    abc = abc.replace(old_close_store, new_close_store, 1)

    # 8. gui_powerup_store button_return: use MouseEvent.MOUSE_UP (c0 19) instead of CLICK (a0 39)
    #    so slight finger drift on high-DPI touchscreens never swallows CLOSE taps.
    old_ret_add = bytes.fromhex("d066a916608d3e66a039d0668e224f854502")
    new_ret_add = bytes.fromhex("d066a916608d3e66c019d0668e224f854502")
    assert abc.count(old_ret_add) == 1, f"Expected 1 button_return addEventListener, found {abc.count(old_ret_add)}"
    abc = abc.replace(old_ret_add, new_ret_add, 1)

    old_ret_rem = bytes.fromhex("d066a916608d3e66a039d0668e224f880702")
    new_ret_rem = bytes.fromhex("d066a916608d3e66c019d0668e224f880702")
    assert abc.count(old_ret_rem) == 1, f"Expected 1 button_return removeEventListener, found {abc.count(old_ret_rem)}"
    abc = abc.replace(old_ret_rem, new_ret_rem, 1)

    print("  Patched shop: fixed CLOSE/back button, BUY tap target & free instant purchases")
    return abc


def patch_abc_selection_menu(abc: bytes) -> bytes:
    """Make ship/weapon/module selection menu reliably navigable on Android (direct slide, arrows & Back)."""
    # 1. open_selection_menu: replace Android arrow-hiding check with showing left/right arrows
    #    AND wiring Android Back button to close_selection_menu.
    old_open_sel = bytes.fromhex(
        "2ceb302c950bab962a12090000292ceb302cff1eab96120b0000d0668f2e6694112761e12f"
    )
    new_open_sel = bytes.fromhex(
        "d0668f2e6694112661e12f"  # this.selection_menu.gui_selection_menu_arrows.visible = true;
        "d0d066ba0d4feb0c01"      # this.define_back_button_callback(this.close_selection_menu);
    ) + (b"\x02" * 17)
    assert len(old_open_sel) == len(new_open_sel) == 37
    assert abc.count(old_open_sel) == 1, f"Expected 1 open_selection_menu arrows slice, found {abc.count(old_open_sel)}"
    abc = abc.replace(old_open_sel, new_open_sel, 1)

    # 2. open_selection_menu end: replace dead hide_in_match_ad() with run_selection_menu()
    #    so opening the menu immediately positions selection_menu_slider.x on the active item.
    old_open_end = bytes.fromhex("621112000000d04fed20004747")
    new_open_end = bytes.fromhex("621112000000d04fb733004747")
    assert len(old_open_end) == len(new_open_end) == 13
    assert abc.count(old_open_end) == 1, f"Expected 1 open_selection_menu end slice, found {abc.count(old_open_end)}"
    abc = abc.replace(old_open_end, new_open_end, 1)

    # 3. run_selection_menu: snap slider directly (divisor 3 -> 1) so calling run_selection_menu()
    #    on open centers the selected card and highlights it on frame 0 without waiting for easing.
    old_run_sel = bytes.fromhex("d0668f2e669d0366b82fa12403a3a061b82f")
    new_run_sel = bytes.fromhex("d0668f2e669d0366b82fa12401a3a061b82f")
    assert len(old_run_sel) == len(new_run_sel) == 18
    assert abc.count(old_run_sel) == 1, f"Expected 1 run_selection_menu easing slice, found {abc.count(old_run_sel)}"
    abc = abc.replace(old_run_sel, new_run_sel, 1)

    # 4. selection_menu_slide_item (156B -> 156B): immediately move selection_menu_slider.x and
    #    highlight select_icon_bg.gotoAndStop(2) directly on every tap/swipe, without relying solely
    #    on EnterFrame -> run_selection_menu().
    old_slide = bytes.fromhex(
        "d03028d628d7d066c42566cf2375d6d02cc820d0668f2e66b938a066ca2675d7"
        "5dfb3dd346fb3d015dfb3dd146fb3d01a02400b02a1214000029"
        "5dfb3dd346fb3d015dfb3dd146fb3d01a0d2ad12490000"
        "d066c425d366ca2666fd1824014fd63501"
        "d02cc820d0668f2e66b938a05dfb3dd346fb3d015dfb3dd146fb3d01a061ca26"
        "5d06d0668f2e66b9384606012ceb1e14050000d04f9d2c004747"
    )
    new_slide = bytes.fromhex(
        "d03028d628d7"
        "d066c42566cf2375d6"                                  # _loc2_ = Number(select_item_icon_array.length)
        "d02cc820d0668f2e66b938a066ca2675d7"                  # _loc3_ = Number(this["my_selected_" + which])
        "d3d1a02400b02a1206000029d3d1a0d2ad12600000"          # if (_loc3_ + param1 >= 0 && _loc3_ + param1 < _loc2_)
        "d066c425d366ca2666fd1824014fd63501"                  #   select_item_icon_array[_loc3_].select_icon_bg.gotoAndStop(1)
        "d3d1a075d7"                                          #   _loc3_ = Number(_loc3_ + param1)
        "d02cc820d0668f2e66b938a0d361ca26"                    #   this["my_selected_" + which] = _loc3_
        "d0668f2e669d03d3d0669029a29061b82f"                  #   selection_menu.selection_menu_slider.x = -(_loc3_ * selection_item_gap)
        "d066c425d366ca2666fd1824024fd63501"                  #   select_item_icon_array[_loc3_].select_icon_bg.gotoAndStop(2)
        "5d06d0668f2e66b9384606012ceb1e14050000"              #   if (String(which) == "class_module")
        "d04f9d2c00"                                          #     initiate_my_class_module()
        "47"                                                  # returnvoid
    ) + (b"\x02" * 5) + b"\x47"
    assert len(old_slide) == len(new_slide) == 156
    assert abc.count(old_slide) == 1, f"Expected 1 selection_menu_slide_item slice, found {abc.count(old_slide)}"
    abc = abc.replace(old_slide, new_slide, 1)

    # 5. selection_menu_slider_end_handler: raise tap-vs-swipe threshold from 10px to 30px
    #    so finger jitter on high-DPI screens tapping arrows never triggers a reverse micro-swipe.
    old_tap_thr = bytes.fromhex("60ce22d246d42c01240a0c090000")
    new_tap_thr = bytes.fromhex("60ce22d246d42c01241e0c090000")
    assert len(old_tap_thr) == len(new_tap_thr) == 14
    assert abc.count(old_tap_thr) == 1, f"Expected 1 slider_end_handler threshold slice, found {abc.count(old_tap_thr)}"
    abc = abc.replace(old_tap_thr, new_tap_thr, 1)

    # 6. close_selection_menu: restore Back button callback to open_main_menu (replacing dead ad call).
    old_close_sel = bytes.fromhex("d04fad3e00d112040000d00800d4")
    new_close_sel = bytes.fromhex("d0d06681154feb0c01") + (b"\x02" * 5)
    assert len(old_close_sel) == len(new_close_sel) == 14
    assert abc.count(old_close_sel) == 1, f"Expected 1 close_selection_menu slice, found {abc.count(old_close_sel)}"
    abc = abc.replace(old_close_sel, new_close_sel, 1)

    print("  Patched selection menu: instant carousel scroll, visible arrows, 30px tap zone & Back button")
    return abc


def patch_abc_slingshot(abc: bytes, launch_min: int = 10, launch_max_add: int = 42) -> bytes:
    """Tune mothership launch slingshot impulse (original archival values: min=8, max_add=12)."""
    launch_min = max(1, min(127, launch_min))
    launch_max_add = max(1, min(127, launch_max_add))
    if launch_min == 8 and launch_max_add == 12:
        return abc

    old_min = bytes.fromhex("d0240868d30cd212af0a00")
    new_min = bytes.fromhex("d024") + bytes([launch_min]) + bytes.fromhex("68d30cd212af0a00")
    assert abc.count(old_min) == 1, f"Expected 1 dock_launch_speed_min, found {abc.count(old_min)}"
    abc = abc.replace(old_min, new_min, 1)

    old_add = bytes.fromhex("d0240c68c43cd112850800")
    new_add = bytes.fromhex("d024") + bytes([launch_max_add]) + bytes.fromhex("68c43cd112850800")
    assert abc.count(old_add) == 1, f"Expected 1 dock_launch_speed_max_add, found {abc.count(old_add)}"
    abc = abc.replace(old_add, new_add, 1)

    print(f"  Patched launch slingshot: min 8->{launch_min}, max_add 12->{launch_max_add} (full={launch_min + launch_max_add})")
    return abc


def patch_abc_background_audio(abc: bytes) -> bytes:
    """Mute all audio globally via SoundMixer.soundTransform on Android DEACTIVATE and restore on ACTIVATE."""
    # 1. handleDeactivate (74B -> 74B): always stop music, disable sounds, and mute SoundMixer globally
    #    (silences looping engine_sound_channel & active SFX immediately when app goes to background).
    old_deact = bytes.fromhex(
        "d0302ceb302ceb3014370000d066ae192614200000d066eb3c4fa00600d212130000d20802d609"
        "d04fb40b00d212120000d00800d4d026689227d312e7ffffd20802d647d31200000047"
    )
    new_deact = bytes.fromhex(
        "d030"                                  # getlocal0; pushscope
        "d066ae192614080000"                    # if (this.deactivate_timer_enabled == true)
        "d066eb3c4fa00600"                      #   this.deactivate_timer.start()
        "d026689227"                            # this.all_sounds_disabled = true
        "d04fb40b00"                            # this.main_music_stop()
        "60bf225dd41e24004ad41e0161ca3f"        # SoundMixer.soundTransform = new SoundTransform(0)
        "47"                                    # returnvoid
    ) + (b"\x02" * 28) + b"\x47"
    assert len(old_deact) == len(new_deact) == 74
    assert abc.count(old_deact) == 1, f"Expected 1 handleDeactivate slice, found {abc.count(old_deact)}"
    abc = abc.replace(old_deact, new_deact, 1)

    # 2. handleActivate (89B -> 89B): stop deactivate_timer, restore SoundMixer volume to 1,
    #    show tap-to-resume, and re-enable KEEP_AWAKE.
    old_act = bytes.fromhex(
        "d0302ceb302ceb3014460000d066eb3c4fde1100d3122b0000d00800d409d04ffd0200d312040000"
        "d00800d4609e3a66d80360f43b66ce2461da12d312120000d20802d6d02668ae19d212cfffffd00800d447d21200000047"
    )
    new_act = bytes.fromhex(
        "d030"                                  # getlocal0; pushscope
        "d066eb3c4fde1100"                      # this.deactivate_timer.stop()
        "d02668ae19"                            # this.deactivate_timer_enabled = true
        "d027689227"                            # this.all_sounds_disabled = false
        "60bf225dd41e24014ad41e0161ca3f"        # SoundMixer.soundTransform = new SoundTransform(1)
        "d04ffd0200"                            # this.show_tap_to_resume()
        "609e3a66d80360f43b66ce2461da12"        # NativeApplication.nativeApplication.systemIdleMode = SystemIdleMode.KEEP_AWAKE
        "47"                                    # returnvoid
    ) + (b"\x02" * 32) + b"\x47"
    assert len(old_act) == len(new_act) == 89
    assert abc.count(old_act) == 1, f"Expected 1 handleActivate slice, found {abc.count(old_act)}"
    abc = abc.replace(old_act, new_act, 1)

    print("  Patched background audio: mute SoundMixer on DEACTIVATE, restore on ACTIVATE")
    return abc


def patch_abc_benchmark(abc: bytes) -> bytes:
    """Auto-enable the hidden Benchmark Arena when joining a game_type==100 (Test Room) match."""
    # 1. run_benchmark_entered_match (105B -> 105B):
    #    When game_type == 100, activate benchmark_mode_enabled, center ship at (1250, 1250),
    #    hide launch menu, reset counters, and start at step 0.5 (runs all 7 benchmark stages!).
    #    For all normal modes (game_type != 100), ensure benchmark_mode_enabled = false.
    old_bench = bytes.fromhex(
        "d030d066d7312614570000d02c8e0cd066e616a02c851ba0240061ca26d02400688f22"
        "d066f90666e12f2614250000d066f9062761e12fd212180000d20802d609"
        "d02f0c2588274fbd1f02d212120000d00800d4d04fb90a00d112e2ffffd00800d447d11200000047"
    )
    new_bench = bytes.fromhex(
        "d030"                                  # getlocal0; pushscope
        "d066c7432464144f0000"                  # if (this.game_type != 100) -> else (offset 91)
        "d02668d731"                            # this.benchmark_mode_enabled = true
        "2c8e0cd066e616a0d5"                    # _loc1_ = "pl" + this.plid
        "d0d12c851ba0240061ca26"                # this[_loc1_ + "docked"] = 0
        "d0d12cb92fa025e20961ca26"              # this[_loc1_ + "target_x"] = 1250
        "d0d12cba2fa025e20961ca26"              # this[_loc1_ + "target_y"] = 1250
        "d02400688f22"                          # this.docking_step = 0
        "d066f9062761e12f"                      # this.gui_launch_menu.visible = false
        "d04fb90a00"                            # this.reset_benchmark_values()
        "d02f1425c4134fbd1f02"                  # this.set_benchmark_step(0.5, 2500)
        "47"                                    # returnvoid
        "d02768d731"                            # this.benchmark_mode_enabled = false
        "47"                                    # returnvoid
    ) + (b"\x02" * 7) + b"\x47"
    assert len(old_bench) == len(new_bench) == 105
    assert abc.count(old_bench) == 1, f"Expected 1 run_benchmark_entered_match slice, found {abc.count(old_bench)}"
    abc = abc.replace(old_bench, new_bench, 1)

    # 2. return_to_room_selection: clear benchmark_mode_enabled = false on leaving a match
    #    (replaces 10-byte dead opaque predicate right before stop_engine_loop()).
    old_ret_bench = bytes.fromhex("620412040000d10801d5d04f920900")
    new_ret_bench = bytes.fromhex("d02768d7310202020202d04f920900")
    assert len(old_ret_bench) == len(new_ret_bench) == 15
    assert abc.count(old_ret_bench) == 1, f"Expected 1 return_to_room_selection slice, found {abc.count(old_ret_bench)}"
    abc = abc.replace(old_ret_bench, new_ret_bench, 1)

    print("  Patched benchmark mode: joining game_type=100 (Test Room) runs all 7 benchmark stages")
    return abc


def patch_abc_enter_match_delay(abc: bytes) -> bytes:
    """Eliminate the 9-second 'ENTERING MATCH' countdown when joining a room (9000ms -> 1ms)."""
    # this.enter_match_delay_timer_add = 9000 -> this.enter_match_delay_timer_add = 1
    # d0 25 a8 46 68 cf 0c  ->  d0 24 01 02 68 cf 0c (exact 7-byte replacement)
    old_delay = bytes.fromhex("d025a84668cf0c")
    new_delay = bytes.fromhex("d024010268cf0c")
    assert len(old_delay) == len(new_delay) == 7
    assert abc.count(old_delay) == 1, f"Expected 1 enter_match_delay_timer_add=9000, found {abc.count(old_delay)}"
    abc = abc.replace(old_delay, new_delay, 1)
    print("  Patched enter-match delay: 9000ms -> 1ms (instant room entry)")
    return abc


def patch_swf(
    src_swf: str,
    dst_swf: str,
    base_url: str,
    fps: int = 120,
    archival: bool = False,
    launch_min: int = 10,
    launch_max_add: int = 42,
):
    if archival:
        fps = 23
        launch_min = 8
        launch_max_add = 12
    base_url = base_url.rstrip("/")
    replacements = {
        "http://pocketfleet.odcaf.com/xml2/pocketfleet_lobby.xml": f"{base_url}/xml2/pocketfleet_lobby.xml",
        "http://pocketfleet.odcaf.com/wordfilter.json": f"{base_url}/wordfilter.json",
        "http://pocketfleet.odcaf.com/wordfilter.json?v=": f"{base_url}/wordfilter.json?v=",
        "http://pocket.motherfleet.com/": f"{base_url}/",
        "http://pocket.motherfleet.com": base_url,
    }

    raw = open(src_swf, "rb").read()
    assert raw[:3] == b"CWS", f"Expected CWS SWF, got {raw[:3]!r}"
    version = raw[3]
    body = bytearray(zlib.decompress(raw[8:]))

    nbits = body[0] >> 3
    rect_bytes = (5 + 4 * nbits + 7) // 8
    header_end = rect_bytes + 4

    # Update SWF header frame rate (8.8 fixed point little-endian)
    old_fps = body[rect_bytes + 1]
    body[rect_bytes] = 0
    body[rect_bytes + 1] = max(1, min(120, fps))
    print(f"  Patched SWF frameRate: {old_fps} -> {body[rect_bytes + 1]} FPS")

    out_body = bytearray(body[:header_end])
    pos = header_end
    patched_total = 0

    while pos < len(body):
        tag_start = pos
        cl = struct.unpack_from("<H", body, pos)[0]
        pos += 2
        code = cl >> 6
        length = cl & 0x3F
        if length == 0x3F:
            length = struct.unpack_from("<I", body, pos)[0]
            pos += 4
        tag_data = bytes(body[pos : pos + length])
        pos += length

        if code == 82:  # DoABC
            flags_bytes = tag_data[:4]
            nul = tag_data.index(0, 4)
            name_bytes = tag_data[4 : nul + 1]
            abc = tag_data[nul + 1 :]
            new_abc, cnt = patch_abc_strings(abc, replacements)
            if not archival:
                new_abc = patch_abc_high_fps(new_abc, fps)
                new_abc = patch_abc_pickups(new_abc)
                new_abc = patch_abc_slingshot(new_abc, launch_min=launch_min, launch_max_add=launch_max_add)
                new_abc = patch_abc_enter_match_delay(new_abc)
            new_abc = patch_abc_shop(new_abc)
            new_abc = patch_abc_selection_menu(new_abc)
            new_abc = patch_abc_background_audio(new_abc)
            new_abc = patch_abc_benchmark(new_abc)
            patched_total += cnt
            new_tag_data = flags_bytes + name_bytes + new_abc
            out_body.extend(struct.pack("<HI", (code << 6) | 0x3F, len(new_tag_data)))
            out_body.extend(new_tag_data)
        else:
            out_body.extend(body[tag_start:pos])

        if code == 0:
            break

    assert patched_total == len(replacements), f"Expected {len(replacements)} patches, applied {patched_total}"

    uncompressed_len = 8 + len(out_body)
    compressed = zlib.compress(bytes(out_body), level=6)
    final_swf = b"CWS" + bytes([version]) + struct.pack("<I", uncompressed_len) + compressed
    with open(dst_swf, "wb") as f:
        f.write(final_swf)
    print(f"Wrote patched SWF ({len(final_swf):,} bytes) -> {dst_swf}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src_swf")
    ap.add_argument("dst_swf")
    ap.add_argument("base_url")
    ap.add_argument("--fps", type=int, default=120)
    ap.add_argument("--archival", action="store_true", help="Keep original 23 FPS, pickup radius, and slingshot strength (only apply URL/UI compatibility patches)")
    ap.add_argument("--launch-min", type=int, default=10)
    ap.add_argument("--launch-max-add", type=int, default=42)
    args = ap.parse_args()
    patch_swf(
        args.src_swf,
        args.dst_swf,
        args.base_url,
        fps=args.fps,
        archival=args.archival,
        launch_min=args.launch_min,
        launch_max_add=args.launch_max_add,
    )
