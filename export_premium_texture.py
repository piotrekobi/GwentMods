"""Saves the picture of an official premium card as a PNG, so that it can be repainted.

    pip install UnityPy
    python export_premium_texture.py "C:\\Program Files (x86)\\GOG Galaxy\\Games\\Gwent" 2210

The number is the art id of the card, see Premiumify/card_art_ids.csv.
"""
import sys
from pathlib import Path

import UnityPy

game, art_id = Path(sys.argv[1]), sys.argv[2]
folder = game / "Gwent_Data/StreamingAssets/bundledassets/cardassets/textures/premium"
bundle = next((b for quality in ("uber", "high", "medium") if (b := folder / quality / f"{art_id}0100").exists()), None)
if bundle is None:
    sys.exit(f"The game has no premium picture for card {art_id}.")

for obj in UnityPy.load(str(bundle)).objects:
    if obj.type.name == "Texture2D":
        image = obj.read().image
        image.save(f"{art_id}.png")
        print(f"Saved {art_id}.png ({image.width}x{image.height}) from {bundle.parent.name}")
