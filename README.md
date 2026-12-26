# GwentMods

A collection of [MelonLoader](https://github.com/LavaGang/MelonLoader) mods for **Gwent: The Witcher Card Game** (retail/GOG version).

**All of the source code is open source, and any contributions are very welcome**: code, translations, new premiums, or better looks and sounds for the existing ones, including the official ones. You don't need to know how to program to change a sound or a picture. [CONTRIBUTING.md](CONTRIBUTING.md) explains how to do it and how to send your changes.

## Mods

| Mod | Description |
|-----|-------------|
| [**Premiumify**](#premiumify) | Makes cards premium during matches, and adds 22 fan-made premiums for cards that never had one |
| [**ModSettings**](#modsettings) | Framework for adding a "MODS" tab to the in-game Settings panel |
| [**ModSettingsTest**](#modsettingstest) | Example mod that demonstrates the ModSettings API |
| [**Boardify**](#boardify) | Allows you to use any board with any deck |

## Prerequisites

- **Gwent** (GOG retail version, with MelonLoader installed)
- **[MelonLoader 0.7.x](https://github.com/LavaGang/MelonLoader)** (net6 branch) — provides Harmony patching and Il2Cpp interop
- **.NET 6.0 SDK** — for building the C# mods (`dotnet build`)
- **Python 3.10+** — only needed for building fan-made premiums
- **Unity 2021.3.15f1** — only needed if building AssetBundles for fan-made premiums

### Project References

All `.csproj` files reference assemblies from the local MelonLoader installation. You'll need to add Directory.Build.props file to root folder with such content:
```
<Project>
  <PropertyGroup>
    <-- Your Gwent path here -->
    <GwentRoot>C:\Program Files (x86)\GOG Galaxy\Games\Gwent</GwentRoot>
  </PropertyGroup>
</Project>
```

Built DLLs are automatically copied to `{GameDir}\Mods\` via PostBuild targets in each `.csproj`.

---

## Premiumify

Makes the cards in your matches premium (animated), and adds fan-made premiums for cards that never had one. Only the look of cards on your own screen changes: your deck, your collection and what the other player sees stay untouched. In menus, the cards themselves keep their real look; the only difference there is that the related cards shown next to an enlarged premium card are animated too.

Settings (Settings > MODS, requires ModSettings):

| Setting | Options |
|---------|---------|
| **Premiumify** | **Enabled**: every card is premium. **Keep my deck's bronzes**: bronze cards from your deck look the way you have them, so one premium and one standard copy can be told apart; everything else is premium. **Disabled**: cards look the way their owners have them |
| **Missing Premiums** | Turns the 22 new premiums on or off, together with any other files in `CustomPremiums` |

### How It Works

| File | Purpose |
|------|---------|
| `PremiumifyMod.cs` | Preferences, settings, and knowing whether a match is on |
| `CardFinishes.cs` | Decides whether a card is shown as premium or standard |
| `MatchPatches.cs` | Hooks into the parts of the game that draw cards |
| `CustomPremiums.cs`, `CustomAudioPlayer.cs` | Load and play the fan-made premiums |

Every card on screen is a `CardView`. The mod changes the finish of a card only for the moment a view reads it, then puts the real one back. The rules of the game compare finishes too (for example to tell whether a card was in the starting deck), so they must never see the changed one:

| Hook | Purpose |
|------|---------|
| `CardView.Initialize`, `CardViewAssetComponent.Flush` | Artwork is loaded or reloaded |
| `CardView` (`SetPremiumShine`, `OnSelection`, `HandleOnAllAssetsLoaded`, ...), `CardBattleView.CanUsePremiumBehaviour` | Shine, and playing and pausing the animation |
| `UISidePreviewCardSoundHandler.StartCardSounds` | Sound of an enlarged card |
| `PlayCardHandlerComponent.SetupCardBeingPlayed` | Animates the see-through card shown while choosing a place |
| `ConnectedCardsPreview.ShowConnectedCards`, `ConnectedCardPreviewDisplay.DisplayInfoForTemplate` | Related cards next to an enlarged premium card are premium too |
| `CardRTRenderer.Initialize`, `CardViewAssetComponent.HandleCardAppearanceLoaded` | Fix a bug in the game that sometimes leaves premium cards on the battlefield frozen and blurry |
| `GwentApp.HandleDefinitionsLoaded`, `CardDefinition.IsPremiumDisabled`, `CardAppearanceRequest.HandleTextureRequestsFinished` | Load the fan-made premiums |
| `CardAppearanceRequest.OnSceneLoaded` / `OnAppearanceObjectLoaded`, `CardAppearance.InitializeAppearance` | Put the picture from the mod's files on a card |
| `CardViewSfxHandler.PlayPremiumPreview` / `StopPremiumPreview` | Play their sound when a card is enlarged |

### Fan-Made Premiums

The files are found by name, so adding or changing a card needs no code. Official premiums can be changed the same way, and need only the file that is different:

```
Gwent/Mods/
├── Premiumify.dll
└── Premiumify/CustomPremiums/
    ├── Bundles/{ArtId}             # AssetBundle with the animated scene, no extension
    ├── Textures/{ArtId}.png        # Texture of the card, premultiplied alpha
    └── Audio/{ArtId}.wav           # Optional sound loop; {ArtId}_intro.wav plays once before it
```

**Want to improve a premium?** See **[CONTRIBUTING.md](CONTRIBUTING.md)**. Every improvement is welcome, even a single sound. [GUIDE_CustomPremiums.md](GUIDE_CustomPremiums.md) describes how to build the animations.

---

## Boardify

A gameplay mod that allows you to pick any existing field and use it with any of your decks.

Can be toggled on/off via the in-game Settings panel (requires ModSettings).
Fields should be changed via in-game Settings panel (requires ModSettings).

### How It Works

The mod hooks into the board loading process and overrides the active board based on the user’s saved preference:

| Hook | Purpose |
|------|---------|
| `BoardLoader.LoadBoard (Prefix)` | Checks the saved CurrentBoard preference and, if the mod is enabled, forces the BoardArtDefinition.ArtId to match the selected board. |

The mod works for both main menu and gameplay scenes. Reloading a board requires getting into the game, changing deck board, or closing and reopening current main menu scene.

---

## ModSettings

A framework mod that adds a **"MODS"** tab to Gwent's in-game Settings panel. Other mods can register settings (currently switcher/dropdown controls) that appear in this tab, with full localization support, save/revert behavior, and integration with the game's existing UI flow.

### Features

- Adds a "MODS" button to the settings panel category bar
- Creates a scrollable settings container cloned from the game's own UI
- Supports the game's save/revert flow (settings apply on Save, revert on Back/Cancel)
- Full localization: all 12 game languages required for each translation key
- Multiple mods can register settings independently — they all appear in the same MODS tab
- Persists settings via MelonLoader's `MelonPreferences` system

### How to Add Settings to Your Mod

Your mod needs to:
1. Reference `ModSettings.dll` as a project dependency
2. Register translations for your setting labels and option labels
3. Register each setting with callbacks for get/set/apply/revert
4. Read the saved preference values in your mod's logic

#### Step 1: Add Project Reference

In your `.csproj`:
```xml
<ItemGroup>
  <ProjectReference Include="..\ModSettings\ModSettings.csproj" />
</ItemGroup>
```

#### Step 2: Set Up Preferences

Create a `MelonPreferences` category and entries for your settings. These persist to disk automatically.

```csharp
public class MyMod : MelonMod
{
    internal static MelonPreferences_Entry<string> difficultyPref = null!; // Preference storage

    public override void OnInitializeMelon()
    {
        // Create preferences (saved to UserData/MelonPreferences.cfg)
        difficultyPref = MelonPreferences.CreateCategory("MyMod").CreateEntry("Difficulty", "normal");
        // difficultyPref.Value is now "normal" on first run, or whatever the user saved last

        RegisterSettings();
    }
}
```

#### Step 3: Register a Switcher Setting

Every visible string needs translations for all 12 supported languages. Call `RegisterTranslationKey` during `OnInitializeMelon`:

```csharp
static Dictionary<string, string> T(string text) => // Helper for quick translations (uses same text for all languages)
    new[] { "en-us", "pl-pl", "de-de", "ru-ru", "fr-fr", "it-it",
            "es-es", "es-mx", "pt-br", "zh-cn", "ja-jp", "ko-kr" }
    .ToDictionary(l => l, l => text); // All languages are required

static void RegisterSettings()
{
    // Define list of options
    var options = new List<string>
    {
        ModSettingsMod.RegisterTranslationKey("MyMod", "Easy",   T("Easy")),
        ModSettingsMod.RegisterTranslationKey("MyMod", "Normal", T("Normal")),
        ModSettingsMod.RegisterTranslationKey("MyMod", "Hard",   T("Hard")),
    };

    string? pendingDifficulty = null; // Pending value (tracks unsaved UI changes)
	
    ModSettingsMod.RegisterSwitcherSetting(
        modId:            "MyMod",
        settingTranslationKey:   ModSettingsMod.RegisterTranslationKey("MyMod", "Difficulty", T("Difficulty")), // localization key for setting label
        switcherOptions:  options,
        getCurrentValue:  () => difficultyPref.Value,  // what's currently saved
        onValueChangedCallback: (val) =>            // user changed the switcher in UI
        {
            string newVal = val as string;
            // Only mark as pending if different from saved value
            pendingDifficulty = (newVal != difficultyPref.Value) ? newVal : null;
        },
        hasPendingChangesCallback:    () => pendingDifficulty != null,
        applyPendingChangesCallback:  () =>          // user clicked Save
        {
            if (pendingDifficulty != null)
            {
                difficultyPref.Value = pendingDifficulty;
                pendingDifficulty = null;
                // MelonPreferences.Save() is called automatically by ModSettings
            }
        },
        revertPendingChangesCallback: () => { pendingDifficulty = null; } // user clicked Back/Cancel
    );
}
```

#### Step 4: Use the Saved Value in Your Mod

The value persists across game restarts — MelonLoader saves it to UserData/MelonPreferences.cfg automatically.
The preference value is available anywhere in your mod via the `MelonPreferences_Entry`:

```csharp
// Read the current saved value at any time
// Use it in your mod logic
if (MyMod.difficultyPref.Value == "hard")
{
    // Apply hard mode behavior
}
```

#### Callback Flow

| Event | What Happens |
|-------|-------------|
| User opens Settings | `HandleShowing` fires — MODS button is created, UI is populated |
| User changes a switcher | `onValueChangedCallback` fires — store pending value, Save button enables |
| User clicks Save | `applyPendingChangesCallback` fires — write to preference, `MelonPreferences.Save()` called |
| User clicks Back | `revertPendingChangesCallback` fires — discard pending value |
| Settings panel closes | `HandleHiding` fires — all UI is cleaned up, pending changes reverted |

### Harmony Patches Used

| Patch | Purpose |
|-------|---------|
| `UISettingsPanel.HandleShowing` | Creates MODS button and initializes mod UI |
| `UISettingsPanel.OnCategoryButtonToggled` | Handles switching between MODS and game categories |
| `UISettingsPanel.SaveSettings` / `OnSave` | Applies pending mod changes when user saves |
| `UISettingsPanel.HandleHiding` | Cleans up mod UI and reverts pending changes |
| `UISettingsPanel.OnBack` | Reverts pending mod changes |

---

## ModSettingsTest

A test/example mod that demonstrates the ModSettings API. Registers 13 switcher settings (3 main + 10 scroll-test) to verify the UI works correctly with many entries and scrolling.

Use this as a reference implementation when creating your own mod settings. See [ModSettingsTest/Core.cs](ModSettingsTest/Core.cs).

---

## Project Structure

```
GwentMods/
├── Premiumify/               # Premium cards in matches + fan-made premiums
│   ├── CustomPremiums/       #   Files of the fan-made premiums: Bundles, Textures, Audio
│   └── Premiumify.csproj
├── CustomPremiums/           # Older separate mod, replaced by Premiumify 1.3.0 (do not use both)
├── ModSettings/              # In-game mod settings framework
│   ├── Core.cs               #   Settings panel UI + public API
│   └── ModSettings.csproj
├── ModSettingsTest/          # Example mod using ModSettings
│   ├── Core.cs
│   └── ModSettingsTest.csproj
├── UnityAssets/              # Old Elven Deadeye texture, only used by the example in build.py
├── UnityScripts/             # Unity Editor scripts (for build pipeline)
│   ├── AutoBuildOnLoad.cs    #   File-watcher build trigger
│   ├── BuildPremiumBundle.cs #   AssetBundle builder
│   ├── TrimCardSkins.cs      #   Makes the cards light, runs by itself during a build
│   └── CreateElvenDeadeyePrefab.cs  # From-scratch asset generator
├── build.py                  # Unified build pipeline
├── prepare_source.py         # Prepares the Gwent source project for Unity
├── patch_bundle_shaders.py   # Shader reference patcher
├── compare_bundles.py        # Debug: compare two AssetBundles side by side
├── GwentMods.sln             # Visual Studio solution
└── GUIDE_CustomPremiums.md   # Detailed guide for creating custom premiums
```

## Building

```bash
# Build all mods (just the C# DLLs):
dotnet build GwentMods.sln

# Build fan-made premiums with the full pipeline (requires Unity Editor running):
python build.py

# Build a specific card:
python build.py 1832
```

## License

This project is for personal/educational use with a legally owned copy of Gwent.
