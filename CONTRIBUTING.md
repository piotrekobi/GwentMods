# Contributing

All of the source code here is open source, and any contributions are very welcome. For changes to the code, just open a pull request. The rest of this page is about the premiums.

## Changing and adding premiums

Many of the fan-made premiums in Premiumify are not perfect, but they are better than having no premium at all. If you can make one of them better, please do. The same goes for CDPR's own premiums: if you think one of them could look or sound better, you can change it too.

You can use any tools you like, including AI. You can also change just one thing, like a single sound.

## How it works

Everything the fan-made premiums are made of is in this repository:

| Folder | |
|---|---|
| [Premiumify/CustomPremiums](Premiumify/CustomPremiums) | The finished files of all 22 cards |
| [UnityProject](UnityProject) | The Unity project with all 22 cards, for changing effects and building the finished files |
| [CardKit](CardKit) | The tools that cut a painting into layers and move them, used for 18 of the cards |

You only need the finished files to change a sound or a picture. In the game, Premiumify looks for them in `Gwent/Mods/Premiumify/CustomPremiums`. They are named after the **art id** of the card, which you can find in [Premiumify/card_art_ids.csv](Premiumify/card_art_ids.csv). For example, Elven Deadeye is `1832` and Freixenet is `2210`.

| What you want to change | File | Difficulty |
|---|---|---|
| Sound | `Audio/1832.wav`, and optionally `Audio/1832_intro.wav` | Easy, no programming |
| Picture | `Textures/1832.png` | Easy, no programming |
| Animation | `Bundles/1832` | Harder, needs Unity |

- **Fan-made premiums:** replace the file that is already there.
- **Official premiums:** add the file. You only need the one you want to change, the rest still comes from the game.
- **Cards without any premium:** you need both the picture and the animation.

Restart the game to see your changes. The **Missing Premiums** switch in Settings > MODS turns all of these files off, so you can compare with the original.

## Changing a sound

The sound plays when a card is enlarged (right click). Save it as a **16-bit PCM .wav**, for example with [Audacity](https://www.audacityteam.org/) (stereo, 44100 Hz).

- `1832.wav` is played in a loop, so its end should flow into its beginning. The current ones are 8-12 seconds long.
- `1832_intro.wav` is optional and is played once before the loop. If you don't want it, delete the old one.

Voice lines and the sounds of playing a card can't be changed this way.

## Changing a picture

A premium card is cut into parts which are all kept in one picture, and the animation moves those parts. You can repaint them, but **every part has to stay in the same place**, and the picture has to stay square.

1. Get the current picture:
   - fan-made: [Premiumify/CustomPremiums/Textures](Premiumify/CustomPremiums/Textures)
   - official: `python export_premium_texture.py "<your Gwent folder>" 2210` (needs [Python](https://www.python.org/) and `pip install UnityPy`)
2. Repaint it and save it as a .png with transparency. The transparency is premultiplied: fully transparent places have to be black, otherwise the parts will get bright edges.
3. Put it in `Textures` and restart the game.

## Changing an animation

The animated card is a Unity scene saved as an asset bundle. All 22 cards can be opened and changed in the [Unity project](UnityProject):

1. Open the `UnityProject` folder in **Unity 2021.3.15f1**.
2. Open the scene of a card, for example `Assets/Cards/1832_native/1832.unity`, and change it.
3. Click **Premium Cards > Build This Card**. It puts the finished card into the game and into `Premiumify/CustomPremiums`.

[UnityProject/README.md](UnityProject/README.md) explains the details.

Effects, lights and timing can be changed right in Unity. To change how the painted parts move, use the [card tools](CardKit) for the 18 cards made with them, or Blender for the other four.

A new premium can be made in the same way. If a card has no premium yet, the card tools are the easiest way to start.

If you have an idea but not the Unity skills, open an [issue](https://github.com/piotrekobi/GwentMods/issues) and show it: a video, a drawing, or the painted parts of the card. Someone else might be able to build it.

## Sending your changes

1. Fork this repository and make a branch.
2. Replace or add only the files you changed, in `Premiumify/CustomPremiums/Audio`, `Textures` or `Bundles`. If you used the Unity project or the card tools, add your changes there too, so others can build on them.
3. Open a pull request. One card per pull request is best.

You can do all of this on the GitHub website, without installing Git: **Add file > Upload files** (up to 25 MB per file; bigger animations need Git).

**Please always add an .mp4 of the card in the game**, so it can be judged without starting Gwent. Just drag it into the description of the pull request. Show the enlarged card for at least one full loop, with sound if you changed it. You can record it with the Windows Snipping Tool (Win + Shift + R) or OBS. GitHub accepts videos up to 10 MB.

The description already has a short form to fill in: which card it is, who made it and with which tools (including AI), so you can be credited, and where the sounds or pictures come from if you didn't make them yourself.

piotrekobi or J3ster1337 will look at it, and it gets merged once one of them approves it.

Please only send things you are allowed to share, and don't add files from the game, such as original paintings, scenes, models or shaders.

Thank you!
