"""Ore placement and loot for new overworld chunks."""
from catalog import BLOCKS, DATA, MACHINE_IDS, ORES, powah, write


def item(name):
    return {"type": "minecraft:item", "name": powah(name)}


def loot(name):
    # Power machines carry their contents on their item. The one and only
    # drop comes from the server's committed break, after a valid harvest.
    if name in MACHINE_IDS and MACHINE_IDS[name][0] not in (6, 10):
        write(DATA / f"loot_table/blocks/{name}.json", {"type": "minecraft:block", "pools": []})
        return
    drop = item(name)
    if name in ORES:
        count = 1 if name.endswith("_poor") else 4 if name.endswith("_dense") else 2
        drop["conditions"] = [{"condition": "minecraft:match_tool", "predicate": {"predicates": {
            "minecraft:enchantments": [{"enchantments": "minecraft:silk_touch", "levels": {"min": 1}}]}}}]
        raw = item("uraninite_raw")
        raw["functions"] = [
            {"function": "minecraft:set_count", "count": count},
            {"function": "minecraft:apply_bonus", "enchantment": "minecraft:fortune", "formula": "minecraft:ore_drops"},
            {"function": "minecraft:explosion_decay"},
        ]
        drop = {"type": "minecraft:alternatives", "children": [drop, raw]}
    pool = {"rolls": 1, "entries": [drop]}
    if name not in ORES:
        pool["conditions"] = [{"condition": "minecraft:survives_explosion"}]
    write(DATA / f"loot_table/blocks/{name}.json", {"type": "minecraft:block", "pools": [pool]})


def veins():
    features = []
    for suffix, bottom, top, size, attempts in (
        ("_poor", -16, 96, 6, 6), ("", -48, 48, 5, 5), ("_dense", -60, 8, 4, 3)
    ):
        name = "uraninite_ore" + suffix
        targets = []
        for material, prefix in [("stone", ""), ("deepslate", "deepslate_")]:
            targets.append({"target": {"predicate_type": "minecraft:tag_match",
                                       "tag": "minecraft:" + material + "_ore_replaceables"},
                            "state": {"Name": powah(prefix + name)}})
        write(DATA / f"worldgen/configured_feature/{name}.json", {
            "type": "minecraft:ore", "config": {"size": size, "discard_chance_on_air_exposure": 0.0,
                                               "targets": targets}})
        write(DATA / f"worldgen/placed_feature/{name}.json", {
            "feature": powah(name),
            "placement": [{"type": "minecraft:count", "count": attempts}, {"type": "minecraft:in_square"},
                          {"type": "minecraft:height_range", "height": {"type": "minecraft:uniform",
                           "min_inclusive": {"absolute": bottom}, "max_inclusive": {"absolute": top}}},
                          {"type": "minecraft:biome"}]})
        features.append(powah(name))
    write(DATA / "marrow_worldgen/biome_modifiers.json", {"add_features": [
        {"biomes": "#minecraft:is_overworld", "step": "underground_ores", "features": features}]})


if __name__ == "__main__":
    for block in BLOCKS:
        loot(block)
    veins()
