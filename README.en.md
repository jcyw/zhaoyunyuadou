# Zhao Yun & A Dou — Local Migration Project

**English** | [简体中文](README.md)

A migration project that runs the **original client logic** of the Android game *Zhao Yun & A Dou* (赵云与阿斗) entirely offline in a browser. Gameplay is not rewritten: the original **LayaAir 3.3.10** engine, original assets and the original obfuscated business bundle are kept as-is, and only the environment boundaries (HTTP requests, platform SDK, ad callbacks) are replaced through reproducible text patches.

Engine `LayaAir 3.3.10` · Extracted assets `314` files / `15.1 MB` · Business patches `3` · Browser test scripts `5`

<p align="center">
  <img src="original-logic-probe/battle.png" alt="Wave 1 at Julu, before recruiting" width="280">
  <img src="original-logic-probe/recruit.png" alt="After recruiting: shovels and unit cards in hand" width="280">
  <img src="original-logic-probe/deployed.png" alt="Unit cards dragged onto the board" width="280">
</p>

---

## Contents

- [What this is](#what-this-is)
- [Quick start](#quick-start)
- [Repository layout](#repository-layout)
- [How it works](#how-it-works)
- [Build & verification](#build--verification)
- [Verification status](#verification-status)
- [Confirmed original values](#confirmed-original-values)
- [FAQ](#faq)
- [Documentation index](#documentation-index)
- [License & boundaries](#license--boundaries)

---

## What this is

*Zhao Yun & A Dou* is a Three-Kingdoms **card-merge tower defense**: spend grain to recruit cards, drag them onto the board, merge identical characters at identical levels, and stop enemies before they drain your hearts (3 per side). A match costs 5 stamina, capped at 30.

The original package `com.mihuan.zyyad.mi_pjb.apk` (156 MB, published by 北京蜜獾工坊) is a LayaAir **Conch native shell**: `libconch.so` plus `assets/scripts/apploader.js`, a DCC2 asset cache, and Ijiami hardening. This project does not unpack or re-sign that shell. Instead it statically extracts the **game assets and business script** out of the DCC2 store and layers a browser adapter on top.

So the deliverable here is a **playable web build** used to verify original gameplay and persistence locally. It is not the full original game, and it contains no account, payment, ad, cloud-save or leaderboard integration.

**Why this route**: an earlier hand-written Canvas rewrite (`rebuild-1to1/`) could not reach fidelity — the simplified scene interpreter dropped layout constraints, nine-slice scaling, script-driven layout and animation, while enemy formulas, recruit costs and weapon effects lacked evidence. Switching to "copy of the original bundle + minimal patches" means gameplay is driven by the original code, with far better fidelity and maintainability. See [Rebuild deviations and recovery](docs/rebuild-problems-and-recovery.md) (Chinese).

## Quick start

### Requirements

| Purpose | Requirement |
|---|---|
| Running the game | Python 3.8+ (standard library `http.server` only) |
| Rebuilding the patches | Python 3.8+ |
| Running the test scripts | Python + `playwright` (with Chromium; scripts use headless + SwiftShader) |

### One-click launch (Windows)

Double-click [重启游戏.vbs](重启游戏.vbs): it kills any old server on port 4178, starts the static server silently in the background, waits for it to be ready and opens the game in a browser — **no window appears at any point**.

- URL: <http://127.0.0.1:4178/original-logic-probe/>
- Server log: `.server.log`; PID: `.server.pid` (both are runtime artifacts, safe to delete)
- Stop the server: run `重启游戏.bat stop` from the project root (this mode shows a window and prints results)

### Manual launch

```sh
python -m http.server 4178 --bind 127.0.0.1
```

If you loaded the page before, press **Ctrl+F5** — otherwise you keep the cached old bundle.

### First run

Accept the privacy dialog, start a game (costs 5 stamina), recruit, then drag a card onto a white cell. The right-hand "Game guide" panel explains rules and saves; the left-hand "GM console" can add gold, refill stamina, unlock the day-3 backpack, grant fragments, configure item slots, wipe or roll back the save (every operation backs up the previous save first).

## Repository layout

| Path | Purpose |
|---|---|
| [com.mihuan.zyyad.mi_pjb.apk](com.mihuan.zyyad.mi_pjb.apk) | The preserved original APK (excluded by `.gitignore`, not distributed with the repo) |
| [apk-analysis/](apk-analysis/README.md) | Extraction output and tooling. [extract.py](apk-analysis/extract.py) decodes DCC2 into `decoded/` (314 files); also `unit-analysis/`, `recruit-analysis/`, `layout-analysis/`, `readable/` and `filemap.txt` (path + Git object id + size) |
| [original-logic-probe/](original-logic-probe/README.md) | **The only current, runnable project**: build script, offline bundle, page, test scripts, screenshots and result JSON |
| [rebuild-1to1/](rebuild-1to1/index.html) | Early hand-written Canvas prototype, abandoned, kept as history |
| [docs/](docs/apk-local-migration-playbook.md) | Reverse-engineering evidence, rules, post-mortems, progress; includes a reusable [general migration playbook](docs/apk-local-migration-playbook.md) |
| [破解相关文档/](破解相关文档/README.md) | Reading-only copy of the docs above (no code or assets) |
| [apk-migration-kit/](apk-migration-kit/HANDOFF.md) | Handoff kit for the next APK |
| [重启游戏.vbs](重启游戏.vbs) / [重启游戏.bat](重启游戏.bat) | Windowless launcher and stop script (GBK encoded) |

## How it works

### 1. Static extraction (`apk-analysis/extract.py`)

Reads the DCC2 asset blocks inside the APK, parses the 24-byte object header, restores the payload with an 8-byte key XOR, then walks Git-style tree objects and writes 314 files with their original bytes. **The APK is never run, modified, or allowed to contact game servers.**

### 2. Patching (`original-logic-probe/build.py`)

Three **exact text replacements** on `decoded/js/bundle.js`. Each must match exactly once or the build aborts; every replacement plus input/output SHA256 goes into `patches.json`:

| Patch | Effect | Rationale |
|---|---|---|
| `local-ad-completion` | Reward ad `Dn` and interstitial `Tn` call their completion callback directly | No ad is played locally; ad counts, inventory and stamina caps still follow original rules |
| `offline-request` | The `Laya.HttpRequest` wrapper records to `window.offlineRequests` and invokes the **real failure callback** | Nothing fakes a successful login, cloud save or leaderboard; the original code takes its own failure path |
| `desktop-platform` | Platform selection is pinned to the original desktop branch `new j` | The Android branch requires `demo.JSBridge` login/callAd; the desktop branch initializes immediately and skips cloud sync when not logged in |

Two more steps:

- Generate `startup.offline.js`, changing the launch config from `fixedwidth,top/left` to `showall,middle/center` while keeping the 640×1386 logical stage. Reason: on a wide desktop window `fixedwidth` shrinks the stage height, and business scenes scale their boxes by height, which clipped the stamina dialog.
- Append [gm-bridge.js](original-logic-probe/gm-bridge.js) (`window.localGM`) so the GM panel can read and write the save through the game's own objects.

`decoded/` and the APK stay read-only; every adaptation happens in copies.

### 3. Page loading (`original-logic-probe/index.html`)

```
laya.core → libs/laya.webgl_2D.js → laya.ui → trailCommon → trail2D
→ spine-core-3.7 → laya.spine → bundle.offline.js → Laya.URL.basePath → startup.offline.js
```

CSP is `default-src 'self'` with `connect-src 'self'`; the test scripts add a second layer that only allows `http://127.0.0.1:4178/`.

## Build & verification

```sh
python original-logic-probe/build.py     # rebuild bundle.offline.js / startup.offline.js / patches.json
python original-logic-probe/run.py       # startup → main → battle → recruit → drag-deploy
python original-logic-probe/lifecycle.py # natural loss → claim → refresh → restart → pause/resume → surrender → home
python original-logic-probe/ad-reward.py # claim, then "double gold", exercising the ad reward path
python original-logic-probe/viewport.py  # layout at 640×1386 / 1432×909 / 390×844
python original-logic-probe/gm-test.py   # GM console operations
```

The scripts use the already-running server on port 4178, always open a clean browser context (no injected save), and write results next to the project:

| Script | Result files | Screenshots |
|---|---|---|
| `run.py` | `run-log.json`, `latest-run.json`, `startup-state.json` | `startup.png`, `battle.png`, `recruit.png`, `deployed.png` |
| `lifecycle.py` | `lifecycle-result.json` | `lifecycle-*.png` |
| `ad-reward.py` | `ad-result.json` | `ad-*.png` |
| `viewport.py` | `viewport-result.json` | `viewport-*.png` |
| `gm-test.py` | `gm-result.json` | `gm-*.png` |

`latest-run.json` records success or failure for every run, so an old success cannot be mistaken for current state.

## Verification status

### Verified (JSON + screenshot evidence)

- **Startup and core interaction**: original loading screen → main screen → Julu level → recruit (grain 20→10, five cards, next cost shown as 12) → drag-deploy (570 nodes at the deploy stage, log line "放置指引结束，开始出怪"). `run.py` exits 0 with 0 page errors, 0 HTTP failures, 0 blocked external requests.
- **Real lifecycle**: natural loss (lose 0→1) → normal claim (gold 0→5) → refresh restores field by field (gold 5 / lose 1 / stamina 25) → restart costs 5 stamina and resets grain to 20 and wave to 1 → pause/resume → voluntary surrender (lose 1→2, no reward) → close back to the main screen. The main session re-ran it independently: 122.47 s, exit 0.
- **Local ads**: the reward-ad double-gold path measured 0→10 and persisted after refresh; the interstitial patch was verified by code inspection to call its completion callback exactly once.
- **Viewport**: canvas and key stamina-dialog buttons stay in bounds at 640×1386, 1432×909 and 390×844; landscape settings/start/recruit/deploy plus mid-battle resize pass.
- **GM console**: add gold, refill stamina, unlock day-3 backpack, grant fragments, configure item slots, wipe and roll back.
- **Reproducibility**: re-running `build.py` reproduces the `sourceSHA256` / `outputSHA256` recorded in `patches.json`.

### Not verified (do not treat as done)

- A full **victory** and progression past the first level (evidence stops at loss and voluntary surrender).
- **Real touch input**: phone-sized cases are driven with mouse coordinates, which is not touch acceptance.
- Full regression of equipment / generals / shop; per-weapon special effects and general skills (skills have no evidence at all).
- 6 of the 7 reward entries besides double-gold.
- Save recovery in a **brand-new browser context** (same-context refresh passes).
- Cross-device saves and server leaderboards — explicitly **out of scope**.

## Confirmed original values

All taken from literals in `decoded/js/bundle.js` and `decoded/data/*.json`, not inferred:

| Item | Value |
|---|---|
| Stamina | Cap 30; recovery interval 300000 ms; stage entry costs 5 |
| Per-match resources | 3 hearts per side; `ui/yi=20`; `fi/gi=10` |
| Unit types | `["刀","弓","枪","骑"]` (saber, bow, spear, cavalry) |
| Level multipliers | `[1, 1.5, 2.1, 2.73, 3.4125]` (normal units level 1–5) |
| Merge rule | same character, same level, different id, neither locked, target below level 5 |
| Levels | `rank.json` 54 entries (id 0–53), e.g. id=0 "军士·一" / level 5 / map Julu |
| Equipment | `weapon.json` 44 items, `weaponTxt.json` 134 characters |
| General recipes | 黄忠, 张飞, 赵云, 关羽, 黄盖, 忠平, 张辽, 马超, 华雄, 吕布, 董卓, 关平 |

**The recruit cost has no charge call site in the bundle.** 20 grain and 10→12 are measured values, not configured ones — do not cite them as fixed rules (see [recruit cost conclusion](docs/unit-config-evidence.md), Chinese).

## FAQ

**Why is the weapon backpack locked?**
Original rule: (local calendar-day difference from registration date) + 1 ≥ 3. Not consecutive sign-ins, and not a 72-hour wait. The GM button "unlock day-3 backpack" backdates the registration date to two days ago.

**Why is gold 0?**
A new account starts at 0. A natural loss pays 5, the double-ad pays 10 (no ad is played — it is granted directly). GM can add 1000.

**Where is the save?**
The `playerData` key in browser `localStorage`, scoped by **site origin**. Changing port, browser or device does not migrate it; clearing site data wipes it.

**Blank page or stuck loading?**
Usually a WebGL problem — some bundled Chinese browsers (e.g. SLBrowser) do not support it. Use Edge or Chrome; the launcher prefers them. Or you are serving a cached old bundle: press Ctrl+F5.

**Port 4178 is taken?**
Run `重启游戏.bat stop` first, or just use `重启游戏.vbs`, which kills whatever holds the port. Do not start the server twice manually.

**Can it be packaged as an Android app?**
Yes, but not as a one-click build: wrap the site as a WebView shell (you must map assets through `WebViewAssetLoader` to an https origin — Laya's XHR fails under `file://`), adjust `Laya.URL.basePath` and the CSP, and drop the desktop GM/help sidebars. Repacking the original APK is not worth it: it is Ijiami-hardened and carries the Pangle SDK, so a re-signature fails verification. The zero-cost option is to open `http://<PC LAN IP>:4178/original-logic-probe/` from a phone on the same network.

## Documentation index

The project documentation is written in Chinese.

- [General migration playbook](docs/apk-local-migration-playbook.md) — order of operations and pitfalls for the next APK
- [Reverse-engineering method](docs/apk-reverse-engineering-method.md)
- [Rebuild deviations and recovery](docs/rebuild-problems-and-recovery.md) — why the hand-written prototype was dropped, fixes per phase
- [Rules reference](docs/rules-reference.md) / [unit config evidence](docs/unit-config-evidence.md) / [recruit flow evidence](docs/recruit-flow-evidence.md) / [map layout evidence](docs/map-layout-evidence.md) / [merge evidence](docs/merge-recruit-evidence.md)
- [Feasibility report](docs/还原可行性报告.md)
- [Progress table](docs/plans/2026-11-12-apk-rebuild-progress.md)
- Current build notes: [original-logic-probe/README.md](original-logic-probe/README.md)
- Cleanup record: [cleanup-record.json](docs/cleanup-record.json)

## License & boundaries

- Scripts and documentation in this repository are licensed under the **Mulan Permissive Software License, Version 2 (MulanPSL-2.0)**; see [LICENSE](LICENSE).
- The **engine, assets, business code and artwork of the original game remain the property of its publisher** and are not covered by that license. Artifacts such as `apk-analysis/decoded/` are included for local reverse-engineering research and migration verification only, and grant no redistribution rights. The original APK is excluded by `.gitignore` and is not part of the repository.
- This project does **not** integrate or fake real login, payment, ad views, cloud saves, leaderboards or anti-cheat; it does not modify or upload the APK; network access is restricted to same-origin. Holding an APK does not imply permission to modify or redistribute it — confirm your own authorization first.
- Do not move the project and copy only `original-logic-probe/`: it still depends on the sibling `apk-analysis/decoded/`.
