"""Build original geometry and block-state resources using the artwork in mod/.

Textures are referenced by identifier. No archive or network access is used.
"""
from catalog import EXTRA, ASSETS, BATTERIES, BLOCKS, DATA, ITEMS, MACHINE_IDS, MACHINES, ORES, ROCKS, TIERS, powah, tag, write

SIDES = ["north", "east", "south", "west"]
FACES = SIDES + ["up", "down"]
ROTATIONS = {"up": {}, "down": {"x": 180}, **{
    side: {"x": 90, "y": i * 90} for i, side in enumerate(SIDES)
}}
ITEM_NAMES = {"book": "Powah Field Manual", "dielectric_rod_horizontal": "Dielectric Rod (Horizontal)", "uraninite_raw": "Raw Uraninite",
              "steel_energized": "Energized Steel", "capacitor_basic_tiny": "Basic Capacitor (Tiny)",
              "capacitor_basic_large": "Basic Capacitor (Large)"}
LANG = {"itemGroup.powah": "Powah!"}
TEXTURES = set()


def tex(name):
    if name.startswith("minecraft:"):
        return name
    path = name if "/" in name else "block/" + name
    TEXTURES.add(path)
    return "powah:" + path


def shape(a, b, texture, uv=None, sides=FACES, **overrides):
    faces = {}
    for side in sides:
        layer = overrides.get(side, texture)
        if not layer:
            continue
        image, region = layer if isinstance(layer, tuple) else (layer, uv)
        faces[side] = {"texture": "#" + image, **({"uv": region} if region else {})}
    return {"from": a, "to": b, "faces": faces}


def assemble(path, images, boxes, particle=None):
    textures = {k: tex(v) for k, v in images.items()}
    textures["particle"] = textures[particle] if particle else next(iter(textures.values()))
    write(ASSETS / f"models/block/{path}.json", {
        "parent": "minecraft:block/block", "textures": textures, "elements": boxes,
    }, compact=True)


def volume(lo, hi, t, uv=None, **kw):
    return shape(lo, hi, t, uv, **kw)


def badge(tier):
    return {"tier": tier + "_ov"}


def strip(side, low, height=1):
    a, b = {
        "north": ([1, low, -0.02], [15, low + height, 0]),
        "south": ([1, low, 16], [15, low + height, 16.02]),
        "west": ([-0.02, low, 1], [0, low + height, 15]),
        "east": ([16, low, 1], [16.02, low + height, 15]),
    }[side]
    return shape(a, b, "tier", [0, 7, 14, 8], [side])


def ref(name, **angles):
    return {"model": f"powah:block/{name}", **angles}


def variants(path, values):
    write(ASSETS / f"blockstates/{path}.json", {"variants": values})


def combustion(path, tier, lava):
    states = {}
    for lit in (False, True):
        key = path + ("_lit" if lit else "")
        mode = "lit" if lit else "unlit"
        if lava:
            img = {"side": "magmator_side", "front": f"magmator_face_{mode}", "cap": "magmator_top",
                   "inner": "magmator_inside", **badge(tier)}
            if lit:
                img["lava"] = "minecraft:block/lava_still"
            base = [
                volume([0, 0, 0], [16, 15, 16], "side", north=("front", [0, 1, 16, 16]),
                       up=("lava" if lit else "inner", [0, 0, 16, 16])),
                volume([0, 15, 0], [16, 16, 16], "side", up="cap", down=None),
                strip("north", 12), strip("west", 12), strip("east", 12), strip("south", 12),
            ]
            if lit:
                base.extend(shape([x, 3, -0.03], [x + 1, 9, 0], "lava", [x, 3, x + 1, 9], ["north"])
                            for x in (4, 6, 9, 11))
        else:
            img = {"side": "furnator_side", "cap": "furnator_top", "front": "furnator_face",
                   "fire": f"furnator_{mode}", **badge(tier)}
            base = [
                volume([0, 0, 0], [16, 16, 16], "side", north="front", up="cap", down="cap"),
                shape([2, 1, -0.03], [14, 10, 0], "fire", [2, 6, 14, 15], ["north"]),
                strip("north", 11), strip("south", 13),
            ]
            for side in ("west", "east"):
                x = -0.03 if side == "west" else 16.03
                base.append(shape([x, 6, 6], [x, 10, 10], "tier", [0, 0, 4, 4], [side]))
        assemble(key, img, base)
        for i, side in enumerate(SIDES):
            states[f"facing={side},lit={str(lit).lower()}"] = ref(key, y=90 * i)
    variants(path, states)


def panel(path, tier):
    top = "solar_panel_starter_top" if tier == "starter" else "solar_panel_top"
    assemble(path, {"frame": path + "_frame", "photo": top, **badge(tier)}, [
        volume([0, 0, 0], [16, 3.75, 16], "frame", [0, 12, 16, 16], up=("frame", [0, 0, 16, 16]),
               down=("frame", [0, 0, 16, 16])),
        volume([1, 3.75, 1], [15, 4, 15], "photo", [1, 1, 15, 15], down=None),
        *(strip(side, 2) for side in SIDES),
    ])
    variants(path, {"": ref(path)})


def thermal(path, tier):
    heater = "thermo_generator_starter_heater" if tier == "starter" else "thermo_generator_heater"
    images = {"top": path + "_top", "core": path + "_core", "hot": heater, **badge(tier)}
    base = [
        volume([0, 13, 0], [16, 16, 16], "top", [0, 0, 16, 3], up=("top", [0, 0, 16, 16])),
        volume([0, 0, 0], [16, 3, 16], "hot", [0, 0, 16, 5], down=("top", [0, 0, 16, 16])),
        volume([2, 3, 2], [14, 13, 14], "core", [1, 1, 15, 15]),
        *(volume([x, 3, z], [x + 2, 13, z + 2], "top", [0, 3, 2, 13])
          for x in (0, 14) for z in (0, 14)),
        *(strip(side, 13) for side in SIDES),
    ]
    assemble(path, images, base)
    variants(path, {"": ref(path)})


def conductor(path):
    images = {"wire": path}
    hub = volume([5, 5, 5], [11, 11, 11], "wire", [0, 0, 4, 4])
    arm = volume([6, 11, 6], [10, 16, 10], "wire", [0, 5, 3, 10.5], up=("wire", [4, 4, 8, 8]), down=None)
    assemble(path + "_joint", images, [hub])
    assemble(path + "_arm", images, [arm])
    assemble(path, images, [hub, arm, volume([6, 0, 6], [10, 5, 10], "wire", [0, 5, 3, 10.5])])
    write(ASSETS / f"blockstates/{path}.json", {
        "multipart": [{"apply": ref(path + "_joint")}] + [
            {"when": {side: "true"}, "apply": ref(path + "_arm", **rot)} for side, rot in ROTATIONS.items()
        ]})


def wand(path):
    images = {"case": "energizing_rod", "gem": path + "_gem"}
    assemble(path, images, [
        volume([4, 0, 4], [12, 2, 12], "case", [0, 0, 3.5, 3]),
        volume([5, 2, 5], [11, 4, 11], "case", [3.5, 1.5, 6.5, 4.5]),
        volume([6, 4, 6], [10, 5, 10], "case", [7, 7, 16, 16]),
        volume([6.5, 5, 6.5], [9.5, 11, 9.5], "gem", [0, 0, 3, 6]),
        volume([6, 11, 6], [10, 12, 10], "case", [7, 7, 16, 16]),
        volume([6.5, 12, 6.5], [9.5, 14, 9.5], "gem", [0, 0, 3, 2]),
    ])
    variants(path, {f"facing={side}": ref(path, **rot) for side, rot in ROTATIONS.items()})


def sphere(path):
    images = {"base": "energizing_orb_base", "orb": path, "glass": "energizing_orb_glass"}
    assemble(path, images, [
        volume([2, 0, 2], [14, 2, 14], "base", [0, 0, 11, 3], up=("base", [0, 0, 11, 11])),
        volume([3, 2, 3], [13, 3, 13], "base", [1, 2, 10, 11]),
        volume([4, 3, 4], [12, 6, 12], "orb", [0, 8, 8, 13], up=("orb", [0, 0, 8, 8])),
        volume([3, 8, 3], [13, 14, 13], "glass", [0, 3, 16, 13], up=None, down=None),
        volume([4, 7, 4], [12, 8, 12], "glass", [2, 13, 14, 15], up=None, down=("glass", [1, 1, 15, 15])),
        volume([4, 14, 4], [12, 15, 12], "glass", [2, 1, 14, 3], up=("glass", [1, 1, 15, 15]), down=None),
        volume([5, 15, 5], [11, 16, 11], "glass", [3, 0, 13, 1], up=("glass", [3, 3, 13, 13]), down=None),
        volume([5, 6, 5], [11, 7, 11], "orb", [8, 8, 14, 14]),
    ])
    variants(path, {"": ref(path)})


def hopper(path, tier):
    assemble(path, {"wall": "energy_hopper_side", "back": "energy_hopper_back",
                    "tip": "energy_hopper_pointer", **badge(tier)}, [
        volume([0, 0, 0], [16, 12, 16], "wall", [0, 0, 12, 16],
               up=("back", [0, 0, 16, 16]), down=("back", [0, 0, 16, 16])),
        volume([4, 12, 4], [12, 14, 12], "wall", [0, 0, 8, 2]),
        volume([5, 14, 5], [11, 16, 11], "tier", [4, 0, 10, 6], up=("tip", [4, 4, 10, 10])),
        *(strip(side, 9) for side in SIDES),
    ])
    variants(path, {f"facing={side}": ref(path, **rot) for side, rot in ROTATIONS.items()})


def discharger(path, tier):
    assemble(path, {"wall": "energy_discharger_side", "ends": "energy_discharger_comps", **badge(tier)}, [
        volume([0, 0, 0], [16, 16, 16], "wall"),
        shape([4, 16.02, 4], [12, 16.02, 12], "ends", [0, 0, 8, 8], ["up"]),
        *(strip(side, 13) for side in SIDES),
    ])
    variants(path, {"": ref(path)})


def solid(path):
    write(ASSETS / f"models/block/{path}.json",
          {"parent": "minecraft:block/cube_all", "textures": {"all": tex(path)}})
    variants(path, {"": ref(path)})


def gate(path, tier):
    assemble(path, {"wall": "ender_gate", **badge(tier)}, [
        volume([3, 0, 3], [13, 2, 13], "wall", [0, 0, 8, 8], up=("wall", [8, 0, 16, 8])),
        volume([5, 2, 5], [11, 3, 11], "tier", [0, 0, 4, 4], up=("tier", [4, 0, 10, 6])),
    ])
    variants(path, {f"facing={side}": ref(path, **rot) for side, rot in ROTATIONS.items()})


def transmitter(path):
    body = "player_transmitter"
    textures = {"shell": body, "casing": body + "_wall", "tier": path + "_var", "coil": body + "_core"}
    elements = [
        volume([0, 0, 0], [16, 3, 16], "shell", [0, 0, 8, 1.5],
               up=("casing", [0, 0, 8, 8]), down=("coil", [0, 0, 16, 16])),
        volume([4, 3, 4], [12, 6, 12], "casing", [0, 0, 4, 2]),
        volume([5, 6, 5], [11, 12, 11], "coil"),
        volume([5, 12, 5], [11, 13, 11], "tier", [2, 2, 6, 6]),
    ]
    for x in (1, 12):
        for z in (1, 12):
            elements.append(volume([x, 3, z], [x+3, 13, z+3], "shell", [2, 1, 3.5, 6]))
            elements.append(volume([x, 13, z], [x+3, 15, z+3], "tier", [2, 2, 6, 6]))
    assemble(path, textures, elements)
    variants(path, {"": ref(path)})


def reactor(path, tier):
    """Project one continuous outer skin onto a solid 3 × 4 × 3 shell."""
    base = "model/tile/reactor"
    dye = f"{base}_block_{tier}"
    unit = {"metal": base, "dye": dye}
    assemble(path, unit, [volume([0, 0, 0], [16, 16, 16], "metal", [1, 6, 2, 8]),
                          volume([-0.01] * 3, [16.01] * 3, "dye", [0, 8, 4, 16])])
    versions = {"section=0": ref(path)}
    for frame in range(1, 55):
        part = frame - 1 if frame <= 36 else (frame - 1) % 9
        x, z, y = part % 3, part // 3 % 3, part // 9
        edge = {"north": z == 0, "east": x == 2, "south": z == 2, "west": x == 0,
                "up": y == 3, "down": y == 0}
        coords = {"north": (5 - x, 6 - y), "east": (8 - z, 6 - y), "south": (9 + x, 6 - y),
                  "west": (z, 6 - y), "up": (3 + x, z), "down": (6 + x, 2 - z)}
        visible = [s for s in FACES if edge[s]]
        uv = {s: [a, 2*b, a+1, 2*b+2] for s, (a, b) in coords.items() if edge[s]}
        # Catch the gaps in the shell with dark metal behind the coolant windows.
        boxes = [volume([0.06]*3, [15.94]*3, "metal", [1, 6, 2, 8])]
        textures = {"metal": base}
        layers = [("metal", base)]
        if y == 0 and any(s in SIDES for s in visible):
            if tier != "starter":
                layers.append(("ring", f"{base}_{tier}"))
            if frame > 36:
                layers.append(("fuel", base + "_filled"))
            if 36 < frame <= 45:
                layers.append(("lamp", base + "_on"))
        for k, (layer, image) in enumerate(layers):
            textures[layer] = image
            offset = round(0.01 * k, 3)
            faces = {side: (layer, uv[side]) for side in visible}
            if faces:
                boxes.append(volume([-offset]*3, [16+offset]*3, layer, sides=visible, **faces))
        key = f"{path}_{frame}"
        assemble(key, textures, boxes)
        versions[f"section={frame}"] = ref(key)
    variants(path, versions)


def build():
    for name in ROCKS:
        solid(name)
        LANG["block.powah." + name] = name.replace("_", " ").title()
    for name, (kind, level) in MACHINE_IDS.items():
        tier = "creative" if name == "energy_cell_creative" else TIERS[level]
        family = MACHINES[kind - 1] if kind <= len(MACHINES) else EXTRA.get(kind, name)
        title = family.replace("_", " ").title()
        LANG["block.powah." + name] = title if family == name else f"{title} ({tier.title()})"
        if family in ("magmator", "furnator"):
            combustion(name, tier, family == "magmator")
        elif family == "thermo_generator":
            thermal(name, tier)
        elif family == "solar_panel":
            panel(name, tier)
        elif family in ("energy_cell", "ender_cell"):
            solid(name)
        elif family == "player_transmitter":
            transmitter(name)
        elif family == "reactor":
            reactor(name, tier)
        elif family == "ender_gate":
            gate(name, tier)
        elif family == "energy_cable":
            conductor(name)
        elif family == "energizing_rod":
            wand(name)
        elif family == "energizing_orb":
            sphere(name)
        elif family == "energy_hopper":
            hopper(name, tier)
        elif family == "energy_discharger":
            discharger(name, tier)
        else:
            raise ValueError(family)
    for name in ITEMS:
        image = "uraninite_crystal" if name == "uraninite" else name
        label = ITEM_NAMES.get(name, name.replace("_", " ").title())
        if name.startswith(("crystal_", "capacitor_")) and name not in ITEM_NAMES:
            label = " ".join(reversed(label.split()))
        if name in BATTERIES:
            label = f"Battery ({name.split('_')[-1].title()})"
        LANG["item.powah." + name] = label
        write(ASSETS / f"models/item/{name}.json", {
            "parent": "minecraft:item/handheld" if name == "wrench" else "minecraft:item/generated",
            "textures": {"layer0": "minecraft:item/book" if name == "book" else tex("item/" + image)}})
    for name in BLOCKS + ITEMS:
        group = "block" if name in BLOCKS else "item"
        if name.startswith("ender_gate_"):
            group = "item"
            write(ASSETS / f"models/item/{name}.json", {
                "parent": "minecraft:item/generated", "textures": {"layer0": tex("item/" + name)}})
        write(ASSETS / f"items/{name}.json", {"model": {"type": "minecraft:model", "model": f"powah:{group}/{name}"}})
    LANG["entity.powah.charged_snowball"] = "Charged Snowball"
    write(ASSETS / "lang/en_us.json", LANG)
    tag("minecraft", "block", "blocks_motion_no_leaves", map(powah, BLOCKS))
    tag("minecraft", "block", "mineable/pickaxe", map(powah, BLOCKS))
    tag("minecraft", "block", "needs_iron_tool", map(powah, ORES))
    # The renderer ordinarily indexes block/ and item/. Keep reactor
    # textures at their original addresses and stitch just these sprites.
    write(ASSETS.parent / "minecraft/atlases/blocks.json", {
        "sources": [{"type": "minecraft:single", "resource": "powah:" + path}
                    for path in sorted(TEXTURES) if path.startswith("model/")]})
    return sorted(TEXTURES)


if __name__ == "__main__":
    print("\n".join(build()))
