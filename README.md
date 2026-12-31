# Powah! for Marrow

An unofficial, clean-room Blood port of [Powah! (Rearchitected)](https://github.com/Technici4n/Powah) (`7.0.4-alpha`) for Minecraft **26.4.1** and **Marrow 0.3.26**. Generate, store, route, and transmit Forge Energy (FE) across seven progression tiers—from Starter through Nitro—plus a Creative Energy Cell, Energizing Orb crafting, private wireless Ender networks, multiblock Reactors, and a native 49-page in-game Field Manual.

<!-- release-gallery -->
![Four Energizing Rods beaming power into an Energizing Orb around an emerald in a workshop.](docs/media/infusion.png)

[Download 0.1.6](https://github.com/FloorIsGround/marrow-powah/releases/tag/v0.1.6) · Install on both client and server · [Release checks](release/README.md)

<details>
<summary>More gameplay screenshots</summary>

![A Starter Furnator feeding an Energy Cell through a Starter Energy Cable.](docs/media/starter.png)

A Starter Furnator feeding an Energy Cell through a Starter Energy Cable.

![Basic Solar Panel, Blazing Furnator, Hardened Magmator, and Niotic Thermo Generator running side by side.](docs/media/generators.png)

Basic Solar Panel, Blazing Furnator, Hardened Magmator, and Niotic Thermo Generator running side by side.

![All seven craftable tiers of Energy Cells above matching Energy Cables.](docs/media/cells.png)

All seven craftable tiers of Energy Cells above matching Energy Cables.

![Completed Spirited Crystal resting inside the Energizing Orb's glass dome.](docs/media/crystal.png)

Completed Spirited Crystal resting inside the Energizing Orb's glass dome.

![Running 3×4×3 Blazing Reactor multiblock delivering power to Blazing Energy Cells.](docs/media/reactor.png)

Running 3×4×3 Blazing Reactor multiblock delivering power to Blazing Energy Cells.

![Native Blazing Reactor interface showing live output, fuel and coolant bars, water tank, and mode controls.](docs/media/reactor-ui.png)

Native Blazing Reactor interface showing live output, fuel and coolant bars, water tank, and mode controls.

![Native 49-page Powah Field Manual displaying crafting recipes, tier selectors, and machine stats.](docs/media/manual.png)

Native 49-page Powah Field Manual displaying crafting recipes, tier selectors, and machine stats.

</details>

<!-- /release-gallery -->

## Features

- **106 blocks, 144 items, 1 entity, and 157 crafting/smelting recipes** across all seven tiers (`Starter`, `Basic`, `Hardened`, `Blazing`, `Niotic`, `Spirited`, `Nitro`) plus the uncraftable **Creative Energy Cell**.
- **Power generation:**
  - **Furnator** — burns vanilla furnace fuels (`48,000 FE` per coal at every tier, scaling output rate with tier).
  - **Magmator** — consumes lava (`90,000 FE` per bucket) via buckets or fluid ports.
  - **Thermo Generator** — passive generation from adjacent heat blocks (lava, magma, blazing crystal blocks) cooled by water.
  - **Solar Panel** — generates FE under direct skylight, or underground when fitted with a **Lens of Ender**.
  - **Reactor (3×4×3 multiblock)** — place 36 matching Reactor blocks to assemble a multiblock powered by Uraninite, boosted by Carbon and Redstone, and cooled by Water and Dry Ice / Ice / Snow, with six FE output ports and `On` / `Auto` / `Off` modes.
- **Storage, routing & charging:**
  - **Energy Cells**, **Energy Cables**, **Batteries** (sneak-use to toggle inventory charging), **Energy Discharger** (single-tick output buffer), and **Energy Hopper** (charges items inside adjacent containers).
  - **Interoperability:** Uses Marrow's standard FE, item, and fluid port interfaces—verified end-to-end delivering FE into Ranged Pumps, Mining Gadgets, Charging Gadgets, and vanilla hoppers.
- **Energizing Orb & Rods:** All 16 Energizing Orb recipes (Energized Steel, Blazing/Niotic/Spirited/Nitro Crystals, Ender Core, Dry Ice, Charged Snowball, and Uraninite processing) with live multi-rod beam rendering.
- **Wireless & utilities:**
  - **Ender Cell** & **Ender Gate** — per-owner private multi-channel wireless FE networks with protection against unauthorized access and removal.
  - **Player Transmitter** — charges a bound player's inventory in the same dimension (**Binding Card**) or across dimensions (**Dimensional Binding Card**).
  - **Wrench** (rotate, configure, sneak-dismantle preserving stored FE), **Aerial Pearl** & **Player Aerial Pearl** (mob capture with protection for named, owned, and mounted mobs), **Charged Snowball** (lightning impact), and the **Powah Field Manual** (`powah:book`).
- **World generation:** Natural Overworld generation for Poor, Normal, and Dense Uraninite Ore (stone and deepslate) and Dry Ice.
- **Optional offscreen settlement ([Pulse](https://github.com/FloorIsGround/marrow-pulse)):** When installed alongside optional [Pulse](https://github.com/FloorIsGround/marrow-pulse) (`pulse` `0.1.0+`, `0.1.1+` recommended), closed self-contained unloaded Furnators and strictly closed same-chunk **Furnator → Cable → Energy Cell** islands (`OP_ISLAND_UPSERT`/`OP_ISLAND_SETTLE`) settle exact fuel/energy on reload without forcing chunk tickets or minting offline sky/network state. When absent or if a clock provider faults, Powah cleanly pauses unloaded machines.

## Build or install

The mod source root is [mod](mod), and the same pack belongs on both client and server. Only `mod/` is needed for play; [tests](tests) contains separate developer test harnesses and a disposable peer-probe mod (`tests/peer`).

Prerequisites: **Blood 0.0.26**, **Marrow 0.3.26** (`marrow` CLI, SDK, and runtime library), and a Clang 16+ C linker (`BLOOD_CC`). Set `MARROW_SDK` to the Marrow 0.3.26 `sdk` directory and `MARROW_LIB` to its `libmarrow.so`.

```sh
# Check, lint, and run all 47 Blood unit & adversarial tests
scripts/blood.sh

# Strictly validate, pack release layers, fuse with --no-export-content, and inspect
scripts/stage.sh
```

To pack and fuse manually from the checkout root:

```sh
mkdir -p build/dist build/unpacked/powah
marrow check mod --sandbox --strict-wiring --check-textures --check-animations --blood
marrow pack mod --no-shrink -o build/dist
for f in build/dist/*.marrow build/dist/*.zip; do unzip -qo "$f" -d build/unpacked/powah; done
marrow fuse build/unpacked --compile --release --no-export-content --sandbox --check-sides --mc 26.4.1 -o build/powah.clot
marrow inspect build/powah.clot
```

Keep the generated `.marrow` code layer and companion hash-named assets `.zip` together when distributing source layers. Include `LICENSE`, `LICENSE-MIT`, `LICENSE-LGPL`, `LICENSE-GPL`, and `NOTICE` with redistributions.

## Scope and known differences

- Uses Marrow's native UI widgets (`kit_vanilla` / `theme`), high-contrast accessible slot wells, and an independently written 49-page native Field Manual instead of Lollipop / GuideME / JEI / Cloth Config integrations.
- Geometry, block models, worldgen distribution, and Blood implementation are authored independently from public docs and black-box behavior.
- Enforces strict FE conservation (fixes an upstream charging discrepancy where multiple batteries could gain more FE than debited) and protects named, owned, and mounted mobs from aerial-pearl capture.
- `assets/powah/textures/item/ender_core.png` is shipped as a static 16×16 texture because the upstream animation sidecar references out-of-bounds frame indices rejected by Marrow's strict animation validator (see [docs/provenance.md](docs/provenance.md)).
- Targets fresh Marrow 0.3.26 / Minecraft 26.4.1 worlds; NeoForge save migration and third-party loader APIs are out of scope.

## Credits & License

This repository uses a **split license** (`MIT AND LGPL-3.0-only`, effective combined distribution / Marrow registry license: **`LGPL-3.0-only`**):

- **Clean-room Blood implementation** (`mod/lib.blood`, `mod/src/`, `mod/tests/`, build/test scripts, release tooling, and docs): **MIT License** ([LICENSE-MIT](LICENSE-MIT)).
- **Bundled upstream Powah! textures & animation metadata** (companion asset layer under `mod/assets/powah/textures/`, listed in [docs/artwork.tsv](docs/artwork.tsv)): **GNU Lesser General Public License v3.0 only (`LGPL-3.0-only`)** ([LICENSE-LGPL](LICENSE-LGPL), [LICENSE-GPL](LICENSE-GPL)).
- **Combined mod distribution / Marrow registry metadata:** **`LGPL-3.0-only`**.

- Original Powah! © **owmii**, **Technici4n**, **shartte**, and contributors.
- Original textures © their respective creators, including **Cyn** and **SammySemicolon**.
- Marrow Blood port © 2026 **FloorIsGround** and Powah! for Marrow contributors.

This project is an independent community port and has no affiliation with the original developers, Mojang, or Microsoft.

[License Overview](LICENSE) · [MIT License](LICENSE-MIT) · [LGPLv3 License](LICENSE-LGPL) · [GPLv3 License](LICENSE-GPL) · [Notice](NOTICE) · [Provenance](docs/provenance.md) · [Artwork Inventory](docs/artwork.tsv) · [Verification](docs/verification.md)
