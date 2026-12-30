"""Crafting patterns independently recorded from in-game recipe displays."""
from catalog import DATA, GEMS, ORES, STORAGE, TIERS, powah, tag, write

P, D = powah("dielectric_paste"), powah("dielectric_casing")
V, H = powah("dielectric_rod"), powah("dielectric_rod_horizontal")
BASIC, LARGE, TINY = [powah("capacitor_basic" + end) for end in ("", "_large", "_tiny")]
IRON, BARS, RED = "minecraft:iron_ingot", "minecraft:iron_bars", "minecraft:redstone_block"
COMMON = dict(P=P, D=D, V=V, H=H, I=IRON, J=BARS, R=RED, B=BASIC, T=TINY, L=LARGE)
recipe_keys = set()


def recipe(name, kind, count=1, suffix="", **params):
    dest = name + suffix
    assert dest not in recipe_keys
    recipe_keys.add(dest)
    write(DATA / "recipe" / f"{dest}.json", {
        "type": f"minecraft:{kind}", **params, "result": {"id": powah(name), "count": count}})


def pattern(product, rows, count=1, suffix="", **bindings):
    values = {**COMMON, **bindings}
    chars = sorted(set(rows) - {" ", "/"})
    recipe(product, "crafting_shaped", count, suffix, category="redstone",
           pattern=rows.split("/"), key={ch: values[ch] for ch in chars})


def mix(product, inputs, count=1, suffix=""):
    recipe(product, "crafting_shapeless", count, suffix, category="misc", ingredients=inputs)


def components():
    colors = "white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black".split()
    for glass, extra in (("glass", ["minecraft:tinted_glass"]), ("glass_pane", [])):
        tag("powah", "item", glass, ["minecraft:" + glass, *extra,
            *(f"minecraft:{color}_stained_{glass}" for color in colors)])
    mix("book", [P, "minecraft:book"])
    mix("dielectric_paste", ["#minecraft:coals"] * 3 + ["minecraft:clay_ball"] * 2 + ["minecraft:lava_bucket"], 24)
    mix("dielectric_paste", ["#minecraft:coals"] * 2 + ["minecraft:clay_ball", "minecraft:blaze_powder"], 16, "_blaze")
    pattern("dielectric_rod", "PJP/PJP/PJP", 8)
    pattern("dielectric_rod_horizontal", "PPP/JJJ/PPP", 8)
    mix("dielectric_rod", [H], suffix="_turn")
    mix("dielectric_rod_horizontal", [V], suffix="_turn")
    pattern("dielectric_casing", "IHI/V V/IHI")
    pattern("capacitor_basic", " IP/IRI/PI ", 4)
    mix("capacitor_basic_tiny", [BASIC], 2)
    mix("capacitor_basic_large", [BASIC, BASIC])
    pattern("photoelectric_pane", "PAP/AGA/PAP", A="minecraft:lapis_lazuli", G="#powah:glass_pane")
    pattern("thermoelectric_plate", "AFA/FTF/AFA", A="minecraft:blaze_powder", F="minecraft:redstone")
    pattern("aerial_pearl", "PJP/JAJ/PJP", A="minecraft:ender_pearl")
    pattern("blank_card", "H/H")
    pattern("blank_card", "VV", suffix="_vertical")
    pattern("binding_card", "AF/FZ", A=powah("blank_card"), F="minecraft:redstone", Z="minecraft:rotten_flesh")
    pattern("wrench", " IP/ PI/P  ")
    pattern("energizing_orb", "GGG/GDG/HHH", G="#powah:glass")
    for item, block in STORAGE.items():
        mix(block, [powah(item)] * 9)
        mix(item, [powah(block)], 9, "_split")
    for kind, duration in [("smelting", 200), ("blasting", 100)]:
        recipe("uraninite", kind, suffix="_" + kind, category="misc", ingredient=powah("uraninite_raw"),
               cookingtime=duration, experience=0.7)
    for kind in ("block", "item"):
        tag("c", kind, "ores/uraninite", map(powah, ORES))
        tag("c", kind, "storage_blocks/uraninite", [powah("uraninite_block")])
    tag("c", "item", "raw_materials/uraninite", [powah("uraninite_raw")])
    tag("c", "item", "ingots/energized_steel", [powah("steel_energized")])


def machines(i, tier):
    def prior(family, fallback):
        return fallback if not i else powah(f"{family}_{TIERS[i-1]}")

    cap = TINY if i == 0 else powah("capacitor_" + tier)
    mat = ["minecraft:iron_nugget", IRON, powah("steel_energized"), *map(powah, GEMS)][i]
    case = mat if i else P
    cell, gate = f"ender_cell_{tier}", f"ender_gate_{tier}"
    for item, medium, count in ((cell, mat, 1), (gate, powah(f"energy_cable_{tier}"), 4)):
        pattern(item, "OXO/XEX/OXO", count, O="minecraft:obsidian", E=powah("ender_core"), X=medium)
        mix(item, [powah(item)], suffix="_reset")
    if i >= 2:
        pattern("capacitor_" + tier, "PMP/MLM/PMP", 2 if i < 4 else 1, M=mat)
    for name, base in [("furnator", "furnace"), ("magmator", "bucket")]:
        pattern(f"{name}_{tier}", "MMM/CDC/MUM", M=case, C=cap, U=prior(name, "minecraft:" + base))
    plate = powah("thermoelectric_plate")
    pattern(f"thermo_generator_{tier}", "PMP/CDC/AUA", M=case, A=plate, C=cap, U=prior("thermo_generator", plate))
    pattern(f"solar_panel_{tier}", "UUU/CDC/MMM", U=prior("solar_panel", powah("photoelectric_pane")), C=cap, M=case)
    pattern(f"energizing_rod_{tier}", " Q /CDC/ U ", C=cap, Q="minecraft:quartz_block" if i else "minecraft:quartz",
            U=prior("energizing_rod", V))
    pattern(f"energy_cable_{tier}", "HHH/MCM/HHH", 12, M=mat, C=cap)
    if i:
        pattern(f"energy_cable_{tier}", "HHH/UCU/HHH", 6, "_upgrade", U=prior("energy_cable", ""), C=cap)
    if i < 2:
        pattern(f"energy_cell_{tier}", "ICI/CDC/ICI", C=cap)
    if i:
        pattern(f"energy_cell_{tier}", "III/UDU/III" if i == 1 else "MCM/UDU/MCM",
                suffix="_upgrade", C=cap, M=mat, U=prior("energy_cell", ""))
        pattern(f"battery_{tier}", "PMP/CRC/PUP", C=LARGE if i == 1 else cap, M=mat, U=prior("battery", ""))
    else:
        pattern("battery_starter", "PBP/BRB/PBP")
    if i:
        pattern(f"reactor_{tier}", "UCU/CAC/UCU", 4, A=powah("uraninite"),
                C=LARGE if i == 1 else cap, U=prior("reactor", ""))
    else:
        pattern("reactor_starter", "ACA/CDC/ACA", 4, A=powah("uraninite"), C=cap)
    pattern(f"energy_discharger_{tier}", "PCP/PDP/PCP", C=cap)
    pattern(f"player_transmitter_{tier}", " U /CDC/ V ", C=cap, U=prior("player_transmitter", powah("player_aerial_pearl")))
    pattern(f"energy_hopper_{tier}", "PPP/CDC/PUP", C=cap, U=prior("energy_hopper", "minecraft:hopper"))


if __name__ == "__main__":
    components()
    for idx, name in enumerate(TIERS):
        machines(idx, name)
    print(f"Wrote {len(recipe_keys)} recipes")
