# Card tools

18 of the 22 fan-made premiums are made with these tools. Each card is one file, `cards/<name>/card.py`, which says how the painting is cut into layers and how they move. Change it, run one command, and you get a new card.

The other four (Elven Deadeye, Young Dryad, Yennefer's Illusion, Skellige Wolves) were made by hand, and can be changed in the [Unity project](../UnityProject).

## What you need

- [Python](https://www.python.org/) 3.10 or newer, and `pip install -r requirements.txt`
- [Blender](https://www.blender.org/) 5
- [Unity 2021.3.15f1](../UnityProject)
- [FFmpeg](https://ffmpeg.org/), only for making videos
- Gwent. The paintings aren't in this repository. They are taken from your own copy of the game, and only our changes to them are stored here

If Gwent or Blender isn't found, put its folder into the `GWENT` variable, or the path of `blender.exe` into the `BLENDER` variable.

## Making a card

Run these in this folder:

| | |
|---|---|
| Look at a card, takes a few seconds | `python make.py Cargo look l 0,2,4,6` |
| Make a video of it | `python make.py Cargo video` |
| Make the card | `python make.py Cargo` |

`l` is the loop and `i` the intro, then come the seconds to show. The pictures appear in `cards/Cargo/preview`.

After making the card, open the Unity project and click **Premium Cards > Make Again > Card From CardKit**, then **Premium Cards > Build This Card**.

## How a card is built

A card is a stack of **painted layers**. Each one is cut from the painting, has its own depth, and is pinned to a net of points. A function says where the points are at every moment.

- The **loop** is usually 8 seconds and ends where it began. Use `C.osc(t, k, phase)` with `k` whole waves per loop, or `C.per([(time, value), ...], t)`.
- The **intro** is the end of the loop plus something that dies away: `C.key(u, (time, value), ..., (2.4, 0))`. It always ends at 0, so it flows into the loop. It's optional: `Card(id, 8., 0)` makes a card without one.
- Positions are pixels of the painting (992 x 1424, y goes down). The depth `z` is smaller for things that are nearer.

`C.layer(name, picture, z, move=...)` is for soft things, `pose=...` for stiff ones (move, turn, scale around a point). `mode='add'` is light and `mode='blend'` can fade, both with a `track` that says how strong they are over time. `C.particles(...)` adds sparks, mist, dust and drops.

Useful helpers in `kit.py`: `matte` (a fine cut-out from a rough outline), `plate` (a repainted background only where a part uncovers it), `spread` (continues the colors behind a part), `relief` (curved depth), `turn`, `shift`, `swell`, `near`, `grass`, `tiles`.

`cards/Cargo` is the simplest card and a good one to start with.

## Repainting a part

`make.py` puts the pictures of a card into `cards/<name>/src`: `art.png` is the painting, the others are the same painting with something removed or repainted. Edit one of them, keep its size, and make the card again. When you're happy with it, save your change for the pull request:

```
python make.py Cargo changed low_1
```

This writes `cards/Cargo/changes/low_1.webp`, which holds only the difference from the painting in the game.

## A new card

1. Make a folder `cards/<name>` with a copy of the `card.py` of a similar card, and put the art id of the new card into its `Card(...)`.
2. Add `changes/painting.json` with `{"art": 1234, "painting": [988, 1418]}`, where 1234 is the art id. The two numbers are the part of the game's picture that holds the painting, and they fit almost every card.
3. Run `python make.py <name> look l 0`. The painting appears in `cards/<name>/src/art.png`, and you can start cutting it into layers.
