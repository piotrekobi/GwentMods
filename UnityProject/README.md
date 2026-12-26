# Unity project of the premiums

All 22 fan-made premiums, ready to be opened and changed.

## What you need

- **Unity 2021.3.15f1**, exactly this version ([Unity archive](https://unity.com/releases/editor/archive)). A free Personal license is enough.
- **Gwent**, because the finished card is connected to the game's own shaders. If it isn't found by itself, use **Premium Cards > Set Gwent Folder**.

In Unity Hub choose **Add project from disk** and select this folder. The first start takes a few minutes, because Unity has to import all the cards.

## Changing a card

1. Open the scene of the card, for example `Assets/Cards/1832_native/1832.unity`. The number is the art id, see [card_art_ids.csv](../Premiumify/card_art_ids.csv).
2. Change what you want: particles, colors, lights, timing, materials.
3. Press **Play** to see it move.
4. Click **Premium Cards > Build This Card**. The card is put into the game and into `Premiumify/CustomPremiums` of this repository. Restart the game to see it.

The parts of the picture may look too dark or empty in the editor while nothing is playing. That's normal: the game puts the main picture on the card, so it isn't stored in the scene.

The movement of the painted parts is in `card.fbx`. It can be changed in Blender, but for most of the cards it's much easier with the [card tools](../CardKit).

## What is where

| Folder | |
|---|---|
| `Assets/Cards/<art id>_native` | One card: scene, model, pictures, materials, animations |
| `Assets/Editor` | Building the cards. The menu **Premium Cards** is made here |
| `Assets/Scripts` | Empty components with the names that the game looks for in a card |
| `Assets/Shaders` | Previews of the game's shaders, so that a card can be seen in Unity. In the game, the game's own shader with the same name is used |

The biggest animations are saved in Unity's compact format, because as text they would be too big for GitHub. Unity keeps them that way by itself.

When a card is built, it's also made lighter for the game without changing how it looks (`TrimCardSkins.cs`).

`Premium Cards > Make Again` makes the whole scene of a card from its files. Anything you changed in the scene by hand is lost then.
