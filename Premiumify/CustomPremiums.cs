using HarmonyLib;
using Il2CppGwentGameplay;
using Il2CppGwentUnity;
using Il2CppGwentUnity.Audio;
using Il2CppGwentVisuals;
using MelonLoader;
using System.Collections;
using System.Reflection;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Premiumify;

/// <summary>
/// Adds animated versions of cards that have no premium in the game, and replaces parts of the ones that do.
///
/// Files in Mods/Premiumify/CustomPremiums, all named after the card's art id:
///   Bundles/1234        a Unity asset bundle with one scene, the animated card
///   Textures/1234.png   the picture atlas used by that scene
///   Audio/1234.wav      the sound of the enlarged card, and 1234_intro.wav played once before it (optional)
///
/// A card without a premium needs a bundle and a texture. For a card that has one, any of the files is enough: the game's own
/// animation, picture or sound is used for the rest.
/// </summary>
internal static class CustomPremiums
{
    private const string IntroSuffix = "_intro";

    private static readonly Dictionary<int, string> BundlePaths = new();
    private static readonly Dictionary<int, string> TexturePaths = new();
    private static readonly Dictionary<int, string> AudioPaths = new();
    private static readonly Dictionary<int, string> AudioIntroPaths = new();

    /// <summary>The cards that have any files.</summary>
    private static readonly Dictionary<int, int> ArtIdByTemplateId = new();

    /// <summary>Those of them that have no premium in the game.</summary>
    private static readonly HashSet<int> MissingTemplateIds = new();

    private static readonly Dictionary<int, Texture2D> Textures = new();
    private static readonly Dictionary<int, AssetBundle> Bundles = new();

    /// <summary>Cards waiting for their scene, by art id. One scene can only be loaded once at a time.</summary>
    private static readonly Dictionary<int, Queue<CardAppearanceRequest>> Waiting = new();
    private static readonly HashSet<IntPtr> PendingRequests = new();

    /// <summary>The card whose artwork the game is putting together at this moment.</summary>
    private static int? _artIdInProgress;

    private static CardViewSfxHandler _audioOwner;
    private static bool _preloadStarted;

    /// <summary>Whether this is a card without a premium in the game, for which there is one here.</summary>
    internal static bool IsMissingPremium(int templateId) => MissingTemplateIds.Contains(templateId);

    internal static void Initialize()
    {
        string root = Path.Combine(Path.GetDirectoryName(Application.dataPath), "Mods", "Premiumify", "CustomPremiums");
        FindFiles(Path.Combine(root, "Bundles"), "", BundlePaths);
        FindFiles(Path.Combine(root, "Textures"), ".png", TexturePaths);
        FindFiles(Path.Combine(root, "Audio"), ".wav", AudioPaths, AudioIntroPaths);
    }

    internal static void Shutdown()
    {
        _audioOwner = null;
        CustomAudioPlayer.ClearCache();
    }

    private static void FindFiles(string folder, string extension, Dictionary<int, string> files, Dictionary<int, string> intros = null)
    {
        if (!Directory.Exists(folder)) return;
        foreach (string file in Directory.GetFiles(folder))
        {
            if (!Path.GetExtension(file).Equals(extension, StringComparison.OrdinalIgnoreCase)) continue;
            string name = Path.GetFileNameWithoutExtension(file);
            if (int.TryParse(name, out int artId)) files[artId] = file;
            else if (intros != null && name.EndsWith(IntroSuffix) && int.TryParse(name[..^IntroSuffix.Length], out artId)) intros[artId] = file;
        }
    }

    #region Loading

    /// <summary>Once the card list is known, finds the cards the files belong to and starts loading them.</summary>
    [HarmonyPatch(typeof(GwentApp), nameof(GwentApp.HandleDefinitionsLoaded))]
    private static class GwentApp_HandleDefinitionsLoaded_Patch
    {
        private static void Postfix()
        {
            try
            {
                GameSharedData sharedData = GwentApp.Instance?.SharedData;
                var templates = sharedData?.SharedRuntimeTemplates;
                if (templates == null) return;

                foreach (var entry in templates)
                {
                    var template = entry.Value;
                    if (template?.Template == null || template.ArtDefinition == null) continue;
                    int artId = template.ArtDefinition.ArtId, templateId = template.Template.Id;
                    bool hasScene = BundlePaths.ContainsKey(artId), hasTexture = TexturePaths.ContainsKey(artId);
                    if (!hasScene && !hasTexture && !AudioPaths.ContainsKey(artId)) continue;

                    if (!IsMissingPremium(templateId) && new CardDefinition(templateId, true).IsPremiumDisabled(sharedData))
                    {
                        if (!hasScene || !hasTexture)
                        {
                            PremiumifyMod.ReportOnce("Missing premiums", $"card {artId} was skipped because it has no premium in the game and its {(hasScene ? "texture" : "bundle")} file is missing");
                            continue;
                        }
                        MissingTemplateIds.Add(templateId);
                    }
                    ArtIdByTemplateId[templateId] = artId;
                }

                int all = ArtIdByTemplateId.Values.Distinct().Count(), missing = MissingTemplateIds.Select(id => ArtIdByTemplateId[id]).Distinct().Count();
                PremiumifyMod.Report($"Found {missing} missing premiums and {all - missing} changed ones.");

                if (_preloadStarted || !PremiumifyMod.CustomPremiumsEnabled) return;
                _preloadStarted = true;
                MelonCoroutines.Start(Preload());
            }
            catch (Exception e) { PremiumifyMod.ReportOnce("Matching missing premiums to cards", e); }
        }
    }

    /// <summary>Loads everything while the main menu is open, so that no card causes a hitch when it first appears in a match.</summary>
    private static IEnumerator Preload()
    {
        yield return new WaitForSeconds(2f);

        foreach (var (artId, path) in AudioPaths) _ = Task.Run(() => CustomAudioPlayer.Preload(artId, path, out _));
        foreach (var (artId, path) in AudioIntroPaths) _ = Task.Run(() => CustomAudioPlayer.Preload(artId, path, out _, isIntro: true));

        foreach (int artId in ArtIdByTemplateId.Values.Distinct().ToList())
        {
            if (TexturePaths.TryGetValue(artId, out string texture))
            {
                Task<byte[]> file = Task.Run(() => File.ReadAllBytes(texture));
                while (!file.IsCompleted) yield return null;
                if (file.IsCompletedSuccessfully) CreateTexture(artId, file.Result);
                yield return null;
            }

            if (!BundlePaths.ContainsKey(artId)) continue;
            var bundle = LoadBundle(artId);
            while (bundle.MoveNext()) yield return bundle.Current;
        }
    }

    private static Texture2D GetTexture(int artId)
        => Textures.TryGetValue(artId, out Texture2D texture) && texture != null
            ? texture
            : CreateTexture(artId, File.ReadAllBytes(TexturePaths[artId]));

    private static Texture2D CreateTexture(int artId, byte[] png)
    {
        if (Textures.TryGetValue(artId, out Texture2D existing) && existing != null) return existing;

        // No mipmaps, like the game's own card textures. The copy in main memory is dropped once the graphics card has it.
        var texture = new Texture2D(2, 2, TextureFormat.RGBA32, false);
        if (!ImageConversion.LoadImage(texture, png, true)) PremiumifyMod.ReportOnce("Missing premiums", $"the texture of card {artId} is damaged");
        texture.wrapMode = TextureWrapMode.Clamp;
        texture.filterMode = FilterMode.Bilinear;
        texture.hideFlags |= HideFlags.DontUnloadUnusedAsset;
        return Textures[artId] = texture;
    }

    private static IEnumerator LoadBundle(int artId)
    {
        if (Bundles.TryGetValue(artId, out AssetBundle loaded) && loaded != null) yield break;
        AssetBundleCreateRequest request = AssetBundle.LoadFromFileAsync(BundlePaths[artId]);
        while (!request.isDone) yield return null;

        // Null if it was loaded twice at the same time; then the first one is already in the list.
        if (request.assetBundle != null) Bundles[artId] = request.assetBundle;
    }

    #endregion

    #region Showing

    /// <summary>The game marks these cards as having no premium.</summary>
    [HarmonyPatch(typeof(CardDefinition), nameof(CardDefinition.IsPremiumDisabled))]
    private static class CardDefinition_IsPremiumDisabled_Patch
    {
        private static bool Prefix(ref CardDefinition __instance, ref bool __result)
        {
            if (!PremiumifyMod.CustomPremiumsEnabled || !IsMissingPremium(__instance.TemplateId)) return true;
            __result = false;
            return false;
        }
    }

    /// <summary>At this point the game would open its own file for the animated card. Cards with a bundle are loaded from there instead.</summary>
    [HarmonyPatch(typeof(CardAppearanceRequest), nameof(CardAppearanceRequest.HandleTextureRequestsFinished))]
    private static class CardAppearanceRequest_HandleTextureRequestsFinished_Patch
    {
        private static bool Prefix(CardAppearanceRequest __instance)
        {
            int templateId = __instance.m_CardDefinition.TemplateId;
            if (__instance.m_IsCancelled || !ArtIdByTemplateId.TryGetValue(templateId, out int artId) || !BundlePaths.ContainsKey(artId)) return true;
            if (!PremiumifyMod.CustomPremiumsEnabled && !IsMissingPremium(templateId)) return true;

            __instance.m_EventBinder?.UnBind();
            if (!PendingRequests.Add(__instance.Pointer)) return false;

            if (Waiting.TryGetValue(artId, out var queue))
            {
                queue.Enqueue(__instance);
            }
            else
            {
                Waiting[artId] = queue = new Queue<CardAppearanceRequest>();
                queue.Enqueue(__instance);
                MelonCoroutines.Start(ShowWaitingCards(artId, queue));
            }
            return false;
        }
    }

    private static IEnumerator ShowWaitingCards(int artId, Queue<CardAppearanceRequest> queue)
    {
        var loadBundle = LoadBundle(artId);
        while (loadBundle.MoveNext()) yield return loadBundle.Current;
        // It may still be on its way from the preloading.
        for (int frame = 0; frame < 600 && !Bundles.ContainsKey(artId); frame++) yield return null;

        string scenePath = null;
        if (Bundles.TryGetValue(artId, out AssetBundle bundle) && bundle != null)
        {
            var scenes = bundle.GetAllScenePaths();
            if (scenes.Count > 0) scenePath = scenes[0];
        }
        if (scenePath == null) PremiumifyMod.ReportOnce("Missing premiums", $"the bundle of card {artId} could not be opened");

        while (queue.Count > 0)
        {
            CardAppearanceRequest request = queue.Dequeue();
            AsyncOperation loading = scenePath == null || request.m_IsCancelled ? null : SceneManager.LoadSceneAsync(scenePath, LoadSceneMode.Additive);
            if (loading != null)
            {
                while (!loading.isDone) yield return null;
                Scene scene = SceneManager.GetSceneByPath(scenePath);
                if (!request.m_IsCancelled) ShowScene(artId, scene, request);

                AsyncOperation unloading = scene.IsValid() ? SceneManager.UnloadSceneAsync(scene) : null;
                while (unloading is { isDone: false }) yield return null;
            }

            PendingRequests.Remove(request.Pointer);
            try { request.Finish(); }
            catch (Exception e) { PremiumifyMod.ReportOnce("Finishing a missing premium", e); }
        }

        Waiting.Remove(artId);
    }

    private static void ShowScene(int artId, Scene scene, CardAppearanceRequest request)
    {
        try
        {
            GameObject root = scene.GetRootGameObjects()[0];

            // Cards are drawn by their own small cameras, so nothing may stop animating for being outside the main view.
            foreach (Animator animator in root.GetComponentsInChildren<Animator>(true)) animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            foreach (SkinnedMeshRenderer mesh in root.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                // Outlines this large are always in view. Working out the real ones in every frame would slow the game down.
                Bounds bounds = mesh.localBounds;
                bounds.Expand(1000f);
                mesh.localBounds = bounds;
                mesh.updateWhenOffscreen = false;
            }

            CardAssetManager.Instance.MoveObjectToGlobalScene(root);
            request.OnAppearanceObjectLoaded(root);
        }
        catch (Exception e) { PremiumifyMod.ReportOnce($"Showing missing premium {artId}", e); }
    }

    /// <summary>Tells the patch below which card it is about. The game calls the second method only for some cards, the first for the rest.</summary>
    [HarmonyPatch]
    private static class CardAppearanceRequest_Loaded_Patch
    {
        private static IEnumerable<MethodBase> TargetMethods() => new[]
        {
            nameof(CardAppearanceRequest.OnSceneLoaded), nameof(CardAppearanceRequest.OnAppearanceObjectLoaded),
        }.Select(name => AccessTools.Method(typeof(CardAppearanceRequest), name));

        private static void Prefix(CardAppearanceRequest __instance)
        {
            int templateId = __instance.m_CardDefinition.TemplateId;
            bool use = PremiumifyMod.CustomPremiumsEnabled || IsMissingPremium(templateId);
            _artIdInProgress = use && ArtIdByTemplateId.TryGetValue(templateId, out int artId) && TexturePaths.ContainsKey(artId) ? artId : null;
        }

        private static void Finalizer() => _artIdInProgress = null;
    }

    /// <summary>The game puts its own picture on the card here, before it is drawn for the first time. The picture from the mod's files goes over it.</summary>
    [HarmonyPatch(typeof(CardAppearance), nameof(CardAppearance.InitializeAppearance))]
    private static class CardAppearance_InitializeAppearance_Patch
    {
        private static void Postfix(CardAppearance __instance)
        {
            if (_artIdInProgress is not int artId) return;
            try
            {
                Texture2D texture = GetTexture(artId);
                foreach (var assignment in __instance.GetComponentInChildren<PremiumCardsMeshMaterialHandler>(true).PremiumTextureAssigments)
                    if (assignment?.Material != null) assignment.AssignTexture(texture);
            }
            catch (Exception e) { PremiumifyMod.ReportOnce($"Changing the picture of card {artId}", e); }
        }
    }

    #endregion

    #region Sound of the enlarged card

    [HarmonyPatch(typeof(CardViewSfxHandler), nameof(CardViewSfxHandler.PlayPremiumPreview))]
    private static class CardViewSfxHandler_PlayPremiumPreview_Patch
    {
        private static bool Prefix(CardViewSfxHandler __instance)
        {
            try
            {
                if (!PremiumifyMod.CustomPremiumsEnabled) return true;
                Card card = __instance.m_CardInstance;
                if (card == null || !ArtIdByTemplateId.TryGetValue(card.Definition.TemplateId, out int artId)) return true;
                if (!AudioPaths.TryGetValue(artId, out string audio)) return true;

                bool playing = AudioIntroPaths.TryGetValue(artId, out string intro)
                    ? CustomAudioPlayer.PlayIntroThenLoop(artId, intro, audio, GetVolume())
                    : CustomAudioPlayer.PlayLoop(artId, audio, GetVolume());
                if (playing) _audioOwner = __instance;
                return !playing;
            }
            catch (Exception e)
            {
                PremiumifyMod.ReportOnce("Playing the sound of a missing premium", e);
                return true;
            }
        }
    }

    [HarmonyPatch(typeof(CardViewSfxHandler), nameof(CardViewSfxHandler.StopPremiumPreview))]
    private static class CardViewSfxHandler_StopPremiumPreview_Patch
    {
        private static void Prefix(CardViewSfxHandler __instance)
        {
            if (_audioOwner != null && _audioOwner.Pointer == __instance.Pointer) StopAudio();
        }
    }

    /// <summary>Runs every frame: follows the game's volume settings and stops when the enlarged card is gone.</summary>
    internal static void UpdateAudio()
    {
        if (!CustomAudioPlayer.IsPlaying) return;
        try
        {
            if (_audioOwner == null || !_audioOwner.gameObject.activeInHierarchy) StopAudio();
            else CustomAudioPlayer.SetVolume(GetVolume());
        }
        catch (Exception e)
        {
            StopAudio();
            PremiumifyMod.ReportOnce("Updating the sound of a missing premium", e);
        }
    }

    private static void StopAudio()
    {
        CustomAudioPlayer.Stop();
        _audioOwner = null;
    }

    private static float GetVolume()
    {
        SettingsRegistry settings = SettingsRegistry.Instance;
        if (settings == null) return PremiumifyMod.CustomAudioVolume;
        if (settings.GetNodeForKey(SettingsKey.MUTE)?.GetValueAsBool() == true) return 0f;
        if (!Application.isFocused && settings.GetNodeForKey(SettingsKey.UNFOCUS_MUTE)?.GetValueAsString() == nameof(UnfocusMuteType.All)) return 0f;
        float effects = settings.GetNodeForKey(SettingsKey.SFX)?.TryCast<AudioNodeWrapper>()?.GetTrueLevel() ?? 1f;
        return PremiumifyMod.CustomAudioVolume * Mathf.Clamp01(effects);
    }

    #endregion
}
