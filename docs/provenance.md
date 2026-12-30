# Source, Artwork Provenance, and Licensing

This repository is an independent, clean-room Blood implementation of **Powah! (Rearchitected)** for **Marrow 0.3.26** and **Minecraft 26.4.1**. It is unofficial and uses a **split license (`MIT AND LGPL-3.0-only`)**: our clean-room Blood implementation, scripts, tests, and documentation are licensed under **`MIT`**, while the bundled upstream gameplay textures and animation metadata (and the combined mod distribution / Marrow registry metadata) are governed by **`LGPL-3.0-only`**.

## Reference Distribution

- **Upstream project:** [Powah! (Rearchitected)](https://github.com/Technici4n/Powah)
- **Target version:** `7.0.4-alpha` for NeoForge 26.1.2
- **CurseForge distribution:** Project `633483`, [file 8025339](https://www.curseforge.com/minecraft/mc-mods/powah-rearchitected/files/8025339) ([license page](https://www.curseforge.com/minecraft/mc-mods/powah-rearchitected/license))
- **Modrinth distribution:** Project [`KZO4S4DO`](https://api.modrinth.com/v2/project/KZO4S4DO), [version `bymXTkIP`](https://modrinth.com/mod/powah/version/bymXTkIP)
- **Reference archive SHA-256:** `c91523449abef54d76f7f01ef6dd2b7ac7060524a49b524beb781617b7340fed`
- **Pinned upstream tag revision:** [`v7.0.4-alpha` (`2adc2e31404c55911e08acbf5a9c4de8052c997a`)](https://github.com/Technici4n/Powah/tree/2adc2e31404c55911e08acbf5a9c4de8052c997a)

## Clean-Room Methodology

All Blood source code (`mod/lib.blood`, `mod/src/*.blood`, `mod/tests/*.blood`), block/item models (`scripts/art.py`), recipe/loot/worldgen generators (`scripts/recipes.py`, `scripts/minerals.py`, `scripts/guide.py`), native menus, the 49-page Field Manual, and the test suite (`tests/`) were written independently.

Only public documentation, cleared runtime texture assets, distribution metadata, and black-box behavior observed from isolated in-game play/testing of the supplied reference archive were used. No upstream Java implementation source, class files, decompiled code, translated logic, or commits with code diffs were read or copied. No original executable, bundled library, or vanilla Minecraft artwork is distributed here; vanilla assets (such as `minecraft:item/book` for `powah:book`) are referenced by identifier only.

## Licensing and Notices

- **Split license:** `MIT AND LGPL-3.0-only`
  - **Clean-room Blood code, build/test scripts, release tooling, and documentation:** **MIT License** ([LICENSE-MIT](../LICENSE-MIT) and [mod/LICENSE-MIT](../mod/LICENSE-MIT)).
  - **Bundled upstream Powah! textures & animation metadata (companion asset layer):** **GNU Lesser General Public License v3.0 only (`LGPL-3.0-only`)** ([LICENSE-LGPL](../LICENSE-LGPL) / [mod/LICENSE-LGPL](../mod/LICENSE-LGPL) and [LICENSE-GPL](../LICENSE-GPL) / [mod/LICENSE-GPL](../mod/LICENSE-GPL)).
  - **Combined distribution / Marrow registry SPDX license:** `MIT AND LGPL-3.0-only` (declared in both `mod/marrow.blood` and the Marrow registry manifest).
- **Distributed license & notice files:** Split-license overview ([LICENSE](../LICENSE) and [mod/LICENSE](../mod/LICENSE)), verbatim MIT ([LICENSE-MIT](../LICENSE-MIT) and [mod/LICENSE-MIT](../mod/LICENSE-MIT)), verbatim standard GNU LGPLv3 ([LICENSE-LGPL](../LICENSE-LGPL) and [mod/LICENSE-LGPL](../mod/LICENSE-LGPL)), verbatim standard GNU GPLv3 ([LICENSE-GPL](../LICENSE-GPL) and [mod/LICENSE-GPL](../mod/LICENSE-GPL)), and [NOTICE](../NOTICE) / [mod/NOTICE](../mod/NOTICE).
- **Upstream credits:** Original Powah! © **owmii**, **Technici4n**, **shartte**, and contributors; original textures © their respective creators, including **Cyn** and **SammySemicolon** per the tagged upstream README.
- **Upstream repository `LICENSE` discrepancy:** The source repository's [`LICENSE` file at `2adc2e31`](https://github.com/Technici4n/Powah/blob/2adc2e31404c55911e08acbf5a9c4de8052c997a/LICENSE) contains two wording substitutions compared to standard LGPLv3 in §§0 and 2 (`powerMode` for `mode` and `gate` for `supply`, plus an `http://` URL). The published CurseForge and Modrinth `7.0.4-alpha` archive (`c9152344...`) contains no altered license file, its `META-INF/neoforge.mods.toml` declares `LGPLv3`, CurseForge links to the standard LGPLv3 text, and Modrinth metadata declares `LGPL-3.0-only`. Accordingly, all shipped artwork is sourced strictly from that published archive and this repository distributes the verbatim standard GNU LGPLv3 and GPLv3 texts while linking and documenting the repository discrepancy in [NOTICE](../NOTICE).

## Artwork Inventory and Exceptions

[docs/artwork.tsv](artwork.tsv) lists every retained upstream texture file and animation metadata sidecar with its exact `assets/powah/textures/...` path, SHA-256 digest, and matching upstream Git blob hash at `2adc2e31404c55911e08acbf5a9c4de8052c997a`:

- **Included:** **164 PNG textures** and **13 `.mcmeta` sidecars** (**177 files total**), all byte-identical to the published `7.0.4-alpha` archive and retained at their original resource paths.
- **Excluded:**
  - All 25 bundled Lollipop library assets (replaced with native Marrow UI widgets).
  - All guidebook screenshots, mod logos, banners, and any unused or unverified assets.
  - All vanilla Minecraft textures (referenced by `minecraft:` identifier only).
- **Sidecar exception — `assets/powah/textures/item/ender_core.png`:**
  - The retained PNG (`SHA-256: 5b31d13ac761bf0d1c6a88f6c58bec0bb1343595e64b62ca0f55caef6d9a3e36`, Git blob `54bd5147d15c553a1a5bb9f56b7a6b9ab2a56ed2`) is a single-frame `16×16` image.
  - Its upstream companion sidecar `assets/powah/textures/item/ender_core.png.mcmeta` (`SHA-256: f890e5b8f85d2a2096e5d4f7ab08196714b3e9a5a03976c28c3370b2977710b4`) lists 31 invalid frame indices (`frames[195] = 8` outside `0..=0`), which fails `marrow check --sandbox --strict-wiring --check-textures --check-animations` with 31 `invalid_texture_meta` errors.
  - Only the unchanged static `ender_core.png` is shipped; the broken `.mcmeta` sidecar is omitted. All other 13 matching `.mcmeta` sidecars are preserved byte-for-byte.
