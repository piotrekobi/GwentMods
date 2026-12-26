using Il2CppGwentUnity;
using MelonLoader;
using ModSettings;

[assembly: MelonInfo(typeof(Premiumify.PremiumifyMod), "Premiumify", "1.3.1", "piotrekobi", "https://www.nexusmods.com/gwent/mods/9")]
[assembly: MelonGame("CDProjektRED", "Gwent")]

namespace Premiumify;

/// <summary>What Premiumify does with cards during a match.</summary>
internal enum PremiumMode
{
    /// <summary>Cards look the way their owner has them.</summary>
    Off,

    /// <summary>Every card is premium.</summary>
    All,

    /// <summary>The bronze cards of the player's deck look the way they really are. Everything else is premium.</summary>
    KeepDeckBronzes,
}

public class PremiumifyMod : MelonMod
{
    internal const string ModId = "Premiumify";
    private const string GameplayScene = "Gameplay";

    private static readonly HashSet<string> ReportedErrors = new();
    private static MelonLogger.Instance _logger;
    private static MelonPreferences_Entry<bool> _enabled;
    private static MelonPreferences_Entry<bool> _keepDeckBronzes;
    private static MelonPreferences_Entry<bool> _customPremiums;
    private static MelonPreferences_Entry<float> _customAudioVolume;

    /// <summary>True from the moment a match starts loading until it is left.</summary>
    internal static bool InMatch { get; private set; }

    internal static PremiumMode Mode
    {
        get => !_enabled.Value ? PremiumMode.Off : _keepDeckBronzes.Value ? PremiumMode.KeepDeckBronzes : PremiumMode.All;
        private set
        {
            _enabled.Value = value != PremiumMode.Off;
            _keepDeckBronzes.Value = value == PremiumMode.KeepDeckBronzes;
        }
    }

    internal static bool CustomPremiumsEnabled
    {
        get => _customPremiums.Value;
        private set => _customPremiums.Value = value;
    }

    internal static float CustomAudioVolume => Math.Clamp(_customAudioVolume.Value, 0f, 1f);

    public override void OnInitializeMelon()
    {
        _logger = LoggerInstance;

        var category = MelonPreferences.CreateCategory(ModId);
        _enabled = category.CreateEntry("EnablePremiumify", true);
        _keepDeckBronzes = category.CreateEntry("KeepDeckBronzes", false);
        _customPremiums = category.CreateEntry("EnableCustomPremiums", true);
        _customAudioVolume = category.CreateEntry("CustomAudioVolume", 0.60f);

        RegisterSettings();
        CustomPremiums.Initialize();
    }

    public override void OnUpdate() => CustomPremiums.UpdateAudio();

    public override void OnSceneWasLoaded(int buildIndex, string sceneName)
    {
        if (sceneName != GameplayScene) return;
        CardFinishes.Reset();
        InMatch = true;
    }

    public override void OnSceneWasUnloaded(int buildIndex, string sceneName)
    {
        if (sceneName != GameplayScene) return;
        InMatch = false;
        CardFinishes.Reset();
    }

    public override void OnApplicationQuit() => CustomPremiums.Shutdown();

    /// <summary>Reports a problem once, so that a failing hook can never flood the log or slow a match down.</summary>
    internal static void ReportOnce(string where, Exception exception)
    {
        if (ReportedErrors.Add(where)) _logger.Error($"{where}: {exception}");
    }

    internal static void ReportOnce(string where, string problem)
    {
        if (ReportedErrors.Add(where + problem)) _logger.Warning($"{where}: {problem}");
    }

    internal static void Report(string message) => _logger.Msg(message);

    private static void RegisterSettings()
    {
        string enabled = ModSettingsMod.RegisterTranslationKey(ModId, "premiumify_option_enabled", new Dictionary<string, string> {
            { "en-us", "ENABLED" }, { "pl-pl", "WŁĄCZONE" }, { "de-de", "AKTIVIERT" }, { "ru-ru", "ВКЛЮЧЕНО" }, { "fr-fr", "ACTIVÉ" }, { "it-it", "ABILITATO" },
            { "es-es", "ACTIVADO" }, { "es-mx", "ACTIVADO" }, { "pt-br", "ATIVADO" }, { "zh-cn", "已启用" }, { "ja-jp", "有効" }, { "ko-kr", "활성화됨" } });

        string keepDeckBronzes = ModSettingsMod.RegisterTranslationKey(ModId, "premiumify_option_keep_deck_bronzes", new Dictionary<string, string> {
            { "en-us", "KEEP MY DECK'S BRONZES" }, { "pl-pl", "ZACHOWAJ BRĄZOWE Z TALII" }, { "de-de", "BRONZEKARTEN BEHALTEN" }, { "ru-ru", "СОХРАНИТЬ БРОНЗУ КОЛОДЫ" }, { "fr-fr", "GARDER MES CARTES BRONZE" }, { "it-it", "MANTIENI LE MIE BRONZO" },
            { "es-es", "CONSERVAR MIS BRONCES" }, { "es-mx", "CONSERVAR MIS BRONCES" }, { "pt-br", "MANTER MINHAS BRONZE" }, { "zh-cn", "保留牌组铜卡原样" }, { "ja-jp", "デッキのブロンズはそのまま" }, { "ko-kr", "내 덱의 브론즈 유지" } });

        string disabled = ModSettingsMod.RegisterTranslationKey(ModId, "premiumify_option_disabled", new Dictionary<string, string> {
            { "en-us", "DISABLED" }, { "pl-pl", "WYŁĄCZONE" }, { "de-de", "DEAKTIVIERT" }, { "ru-ru", "ОТКЛЮЧЕНО" }, { "fr-fr", "DÉSACTIVÉ" }, { "it-it", "DISABILITATO" },
            { "es-es", "DESACTIVADO" }, { "es-mx", "DESACTIVADO" }, { "pt-br", "DESATIVADO" }, { "zh-cn", "已禁用" }, { "ja-jp", "無効" }, { "ko-kr", "비활성화됨" } });

        string premiumify = ModSettingsMod.RegisterTranslationKey(ModId, "Premiumify_Enabled_Switch", new Dictionary<string, string> {
            { "en-us", "Premiumify" }, { "pl-pl", "Premiumify" }, { "de-de", "Premiumify" }, { "ru-ru", "Премиумификация" }, { "fr-fr", "Premiumify" }, { "it-it", "Premiumify" },
            { "es-es", "Premiumify" }, { "es-mx", "Premiumify" }, { "pt-br", "Premiumify" }, { "zh-cn", "闪卡化" }, { "ja-jp", "プレミアム化" }, { "ko-kr", "프리미엄화" } });

        string missingPremiums = ModSettingsMod.RegisterTranslationKey(ModId, "Premiumify_CustomPremiums_Switch", new Dictionary<string, string> {
            { "en-us", "Missing Premiums" }, { "pl-pl", "Brakujące karty premium" }, { "de-de", "Fehlende Premium-Karten" }, { "ru-ru", "Недостающие премиум-карты" }, { "fr-fr", "Cartes premium manquantes" }, { "it-it", "Carte premium mancanti" },
            { "es-es", "Cartas premium que faltan" }, { "es-mx", "Cartas premium faltantes" }, { "pt-br", "Cartas premium ausentes" }, { "zh-cn", "缺失的闪卡" }, { "ja-jp", "未実装のプレミアムカード" }, { "ko-kr", "누락된 프리미엄 카드" } });

        RegisterSwitcher(premiumify,
            new() { (enabled, PremiumMode.All), (keepDeckBronzes, PremiumMode.KeepDeckBronzes), (disabled, PremiumMode.Off) },
            () => Mode, value => Mode = value);

        RegisterSwitcher(missingPremiums,
            new() { (enabled, true), (disabled, false) },
            () => CustomPremiumsEnabled, value => CustomPremiumsEnabled = value);
    }

    private static void RegisterSwitcher<T>(string titleKey, List<(string Key, T Value)> options, Func<T> get, Action<T> set) where T : struct
    {
        T? pending = null;
        ModSettingsMod.RegisterSwitcherSetting(
            ModId,
            titleKey,
            options.Select(option => option.Key).ToList(),
            getCurrentValue: () => options.First(option => option.Value.Equals(get())).Key,
            onValueChangedCallback: selected =>
            {
                int index = options.FindIndex(option => option.Key == selected as string);
                if (index < 0) return;
                T value = options[index].Value;
                pending = value.Equals(get()) ? null : value;
            },
            hasPendingChangesCallback: () => pending.HasValue,
            applyPendingChangesCallback: () =>
            {
                if (!pending.HasValue) return;
                set(pending.Value);
                pending = null;
                MelonPreferences.Save();
            },
            revertPendingChangesCallback: () => pending = null);
    }
}
