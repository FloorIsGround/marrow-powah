# Verification and Known Differences

## Target and Reference

- **Target runtime:** Minecraft **26.4.1**, **Marrow 0.3.26**, **Blood 0.0.26**.
- **Reference behavior:** Powah! (Rearchitected) `7.0.4-alpha` (NeoForge 26.1.2, archive SHA-256 `c91523449abef54d76f7f01ef6dd2b7ac7060524a49b524beb781617b7340fed`), observed strictly through isolated black-box game tests using public block, item, inventory, recipe, mining, and FE interfaces.
- See [docs/provenance.md](provenance.md) for license terms, artwork provenance, and exceptions.

## Local Build and Unit Suite

Run from the repository root with Blood 0.0.26, Marrow 0.3.26 (`MARROW_SDK`, `MARROW_LIB`), and `BLOOD_CC` configured:

```sh
scripts/blood.sh
scripts/stage.sh
```

- **`scripts/blood.sh`:** `blood check` passed, `blood lint` reported **0 findings**, and `blood test powah` passed **47 / 47** unit and adversarial tests (energy/fuel conservation, save snapshot byte-corruption and truncation fuzzing, Creative Energy Cell isolation, finite portable single-use conservation across all tiers, cable rings/splits/chunk seams, redstone modes, manual trackpad wheel & history, reactor math, and wireless account isolation).
- **`scripts/stage.sh`:**
  - `marrow check --sandbox --strict-wiring --check-textures --check-animations --blood`: 0 DAG cycles, 0 strict-wiring violations, 0 sandbox violations, 0 asset reference errors.
  - `marrow pack --no-shrink`: produces two release layers:
    - Code layer (`powah-<version>.marrow`, 47 entries, includes `content.mcnt`, `LICENSE`, `LICENSE-MIT`, `LICENSE-LGPL`, `LICENSE-GPL`, and `NOTICE`).
    - Companion assets layer (`powah-assets-<hash>.zip`, 1,267 entries, 845.4 KiB unpacked).
  - Unpacks both release layers into a clean consumer directory, verifies `LICENSE`, `LICENSE-MIT`, `LICENSE-LGPL`, `LICENSE-GPL`, and `NOTICE` byte-for-byte against the repository root, fuses with `marrow fuse --compile --release --no-export-content --sandbox --check-sides --mc 26.4.1`, and verifies the resulting `.clot` via `marrow inspect` (BLAKE3-256 verified, **106 blocks**, **144 items**, **1 entity**, **157 recipes**, `mcnt=259`, `mtag=553`, `mrcp2=157`, `mmdl=663`, `mloc2=146`, `349 c:*` tags).

## Multi-Host Game Verification

All live scenarios below ran against the unpacked release-layer build (`--no-export-content`) on Marrow 0.3.26 / Minecraft 26.4.1 across three hardware/OS targets: Linux `x86-64-v3`, Linux `x86-64-v2` (hardware GPU), and Windows `x86-64` (RTX GPU). Every run enforced zero traps, zero mod quarantines, zero command failures, and zero unhandled exceptions.

| Suite | Script | Platforms Verified | Key Checks Passed |
| --- | --- | --- | --- |
| Fuzz harness | `marrow-fleet run --kind fuzz` | Linux `x86-64-v2` | Strict fuzz pass (`rc=0`, 0 traps, 0 violations) |
| Server core, conservation, cable rebuild, machine removal & restart | `tests/server.sh` | Linux `x86-64-v3` (standalone), Windows `x86-64` (with Pulse) | Slot/fluid/FE filters, coal/lava/thermal/solar generation, `24,000 + 24,000 FE` split cable conservation, Energizing Orb conservation, simulated extraction, 2nd-JVM restart persistence, duplicate extraction prevention, live cable break (0 cross-break transfer + exact local Furnator conservation), live cable rebuild (resumed conservation), live machine removal (immediate port teardown, 0 ghost power) |
| Offscreen mixed unload & Pulse switching | `tests/offscreen.sh` (`present`, `absent`, `failed`) | Linux `x86-64-v3` (`present`), Windows `x86-64` (`absent`), Linux `x86-64-v2` (`failed`) | 161-block 11-chunk route, tick freeze (`POWAH_FREEZE_OK`), mixed unload isolation, closed Furnator exact settlement with Pulse, solar panel never mints offline sky time, faulty clock (`tests/fault`) immediate pause fallback, clean 2nd-JVM provider switch |
| Full 7-tier progression, Creative Cell & 16 Orb recipes | `tests/progression.sh` | Linux `x86-64-v2` | Creative Energy Cell endless output (`9e18 FE`), Discharger single-tick buffer, all 7 tiers of Furnator/Magmator/Thermo/Solar, all 16 Energizing Orb recipes with exact FE accounting |
| 7-tier Reactor multiblock & restart | `tests/reactor.sh` | Windows `x86-64` | All 7 reactor tiers at 20 and 100 ticks, 36-position port audit (6 FE outlets), partial shell retirement, JVM restart, and clean reassembly |
| Cross-mod FE interoperability | `tests/compat.sh` | Linux `x86-64-v3` | Live FE delivery into Ranged Pumps (`32,000 + 15,900 FE`, 1 bucket pumped for `100 FE`), Mining Gadgets (`48,000 FE` via Charging Station and Energy Hopper, `990 FE` direct), Charging Gadgets, and vanilla hoppers on Furnators and Energizing Orbs |
| Recipes, smelting & ore drops | `tests/crafters.py` | Linux `x86-64-v3` | All 155 crafting recipes through vanilla Crafters, Furnace & Blast Furnace smelting, bucket remainder, all 6 Uraninite ore variants with and without Silk Touch |
| Natural Overworld ore worldgen | `tests/ores.sh` | Linux `x86-64-v3` | Natural placement of stone and deepslate Uraninite ore variants in a default Overworld (`seed 7893520`) |
| Client menus | `tests/play.sh` | Linux `x86-64-v2` (hardware GPU) | Native menus for Furnator, Side Configuration, Redstone Pause, Thermo Generator, Magmator, Solar Panel, Energy Cell, and Energy Discharger |
| Client workshop, generators, infusion & reactor hall | `tests/client.sh` (`starter`, `generators`, `infusion`, `hall`) | Linux `x86-64-v3`, Windows `x86-64` | Lit Starter line + cable + cell + battery tooltip, 4 running generator families, all 7 cell/cable tiers, 4-rod Energizing Orb beam infusion to Spirited Crystal, 3×4×3 Blazing Reactor hall & `On`/`Auto`/`Off` modes |
| Client Field Manual (standard & High Contrast) | `tests/client.sh` (`starter`, `guide 2 hc`) | Windows `x86-64` | 49-page manual in mainhand & offhand, clickable recipe/variant links, keyboard & back navigation, High-Contrast dark-icon legibility on light slot wells and emblem tiles |
| Client portable conservation & world objects | `tests/handling.sh`, `tests/objects.sh` | Linux `x86-64-v3`, Windows `x86-64` | Exact `48,000 FE` conservation across carry/place/wrench/pick harvest; aerial pearl mob capture & named-mob protection; shaded solar `0 FE` -> Lens of Ender generation; bound Player Transmitter; Charged Snowball lightning |
| Dedicated 2-client multiplayer + restart | `tests/multiplayer.py` (`LabOne`, `LabTwo`) | Linux `x86-64-v3`, Windows `x86-64` | Unprivileged survival clients: mainhand/offhand manual, private Ender Cell isolation, denied non-owner wrench/pick breaks, channel switching, full server restart & reconnect, simultaneous single-battery extraction race (exact conservation), cursor item recovery on machine removal, Ender Gate face attachment, Player Transmitter normal vs. Dimensional card across Overworld and Nether |

## Gallery Captures

All eight 1280×720 (`16:9`) gameplay screenshots in [docs/media](media) were captured directly from passing client runs of the release-layer build with debug HUD, chat, and extra overlays disabled:

| File | Scene Script | Description |
| --- | --- | --- |
| [infusion.png](media/infusion.png) | `tests/infusion.py` | Four Energizing Rods beaming FE into an Energizing Orb around an emerald |
| [crystal.png](media/crystal.png) | `tests/infusion.py` | Finished Spirited Crystal inside the Energizing Orb glass dome |
| [starter.png](media/starter.png) | `tests/starter.py` | Lit Starter Furnator feeding an Energy Cell over a Starter Energy Cable |
| [generators.png](media/generators.png) | `tests/generators.py` | Basic Solar Panel, Blazing Furnator, Hardened Magmator, and Niotic Thermo Generator |
| [cells.png](media/cells.png) | `tests/generators.py` | All seven craftable tiers of Energy Cells above matching Energy Cables |
| [reactor.png](media/reactor.png) | `tests/hall.py` | Running 3×4×3 Blazing Reactor multiblock powering Blazing Energy Cells |
| [reactor-ui.png](media/reactor-ui.png) | `tests/hall.py` | Native Blazing Reactor interface showing output rate, heat, fuel/coolant, and water tank |
| [manual.png](media/manual.png) | `tests/starter.py` | Native 49-page Powah Field Manual showing recipe grid, tier selector, and machine stats |

## Known Scope Boundaries and Differences

- **Native Marrow UI & Field Manual:** Replaces upstream Lollipop widgets, GuideME guidebook, Cloth Config screen, and JEI/EMI plugin hooks with native Marrow `kit_vanilla`/`theme` interfaces and an independently authored 49-page in-game manual (`powah:book`).
- **Independent geometry & worldgen:** Block models, cable/reactor rendering, and Overworld Uraninite/Dry Ice worldgen placement are authored independently for Marrow rather than copied from upstream.
- **Strict energy & entity safety:** Every FE delivered to charging slots is strictly debited from the source (avoiding an observed stock discrepancy where charging two batteries simultaneously could create extra FE). Aerial pearl capture protects named, owned, and mounted mobs.
- **Static Ender Core texture:** `assets/powah/textures/item/ender_core.png` omits the broken upstream `.mcmeta` sidecar (`31` out-of-bounds frame indices on a single-frame `16×16` PNG); see [docs/provenance.md](provenance.md).
- **Save format:** Targets fresh Minecraft 26.4.1 / Marrow 0.3.26 worlds; NeoForge world save migration is not supported.
- **Optional [Pulse](https://github.com/FloorIsGround/marrow-pulse) (`pulse` `0.1.0+`, `0.1.1+` recommended):** Offscreen settlement covers closed, self-contained unloaded Furnators and strictly closed same-chunk **Furnator → Cable → Energy Cell** `AutomationIsland` networks (`op7`/`op8`/`op9`) with exact single-FE conservation; open cross-chunk cables, solar sky checks, and external port interactions never mint elapsed time or force chunk tickets.
