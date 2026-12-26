using HarmonyLib;
using Il2CppGwentGameplay;
using Il2CppGwentUnity;
using Il2CppGwentUnity.Audio;
using Il2CppGwentVisuals;
using System.Reflection;

namespace Premiumify;

/// <summary>
/// The parts of the game that read a card's premium mark to draw or animate it, or to play its sounds. Each one sees the mark
/// chosen by <see cref="CardFinishes"/>, and the card has its real mark back as soon as it is done.
/// </summary>
internal static class DrawingPatches
{
    private static bool Before(Card card)
    {
        try { return CardFinishes.Borrow(card); }
        catch (Exception e)
        {
            PremiumifyMod.ReportOnce("Showing a card", e);
            return false;
        }
    }

    private static void After(Card card, bool borrowed)
    {
        if (borrowed) CardFinishes.GiveBack(card);
    }

    /// <summary>Every card on screen is a CardView, and each view starts here with the card it shows.</summary>
    [HarmonyPatch(typeof(CardView), nameof(CardView.Initialize))]
    private static class NewView
    {
        private static void Prefix(Card card, out bool __state) => __state = Before(card);
        private static void Finalizer(Card card, bool __state) => After(card, __state);
    }

    /// <summary>A view calls this when its card may have changed: revealed, transformed or hidden. The game then reloads the artwork by itself.</summary>
    [HarmonyPatch(typeof(CardViewAssetComponent), nameof(CardViewAssetComponent.Flush))]
    private static class RefreshedView
    {
        private static void Prefix(CardViewAssetComponent __instance, out Card __state)
        {
            Card card = PremiumifyMod.InMatch ? __instance.m_CardView?.Card : null;
            __state = Before(card) ? card : null;
        }

        private static void Finalizer(Card __state) => After(__state, __state != null);
    }

    /// <summary>The shine of a paused premium card, and pausing it or not.</summary>
    [HarmonyPatch]
    private static class AnimatedView
    {
        private static IEnumerable<MethodBase> TargetMethods() => new[]
        {
            nameof(CardView.SetPremiumShine), nameof(CardView.OnSelection), nameof(CardView.HandleOnAllAssetsLoaded),
            nameof(CardView.ForceAnimationOnPauseUnselected), nameof(CardView.StopForcingAnimationOnPauseUnselected),
        }.Select(name => AccessTools.Method(typeof(CardView), name));

        private static void Prefix(CardView __instance, out Card __state)
        {
            Card card = PremiumifyMod.InMatch ? __instance.Card : null;
            __state = Before(card) ? card : null;
        }

        private static void Finalizer(Card __state) => After(__state, __state != null);
    }

    /// <summary>
    /// Some premium cards move in their own way and have their own effects and sounds when they are used, attack or leave the
    /// board. The game chooses them when it puts the card into a match, with a built-in copy of the question patched below, so
    /// for the other cards it is done here.
    /// </summary>
    [HarmonyPatch(typeof(CardBattleView), nameof(CardBattleView.Initialize))]
    private static class SpecialEffectsSetup
    {
        private static void Postfix(CardBattleView __instance)
        {
            if (!PremiumifyMod.InMatch) return;
            Card card = __instance.Card;
            if (!Before(card)) return; // It has its real look, so the game has already done it.
            try
            {
                if (__instance.CanUsePremiumBehaviour) __instance.InitialisePremiumBehaviour();
            }
            catch (Exception e) { PremiumifyMod.ReportOnce("Preparing the effects of a card", e); }
            finally { After(card, true); }
        }
    }

    /// <summary>The game asks this each time it is about to show one of those effects.</summary>
    [HarmonyPatch(typeof(CardBattleView), nameof(CardBattleView.CanUsePremiumBehaviour), MethodType.Getter)]
    private static class SpecialEffects
    {
        private static void Prefix(CardBattleView __instance, out Card __state)
        {
            Card card = PremiumifyMod.InMatch ? __instance.Card : null;
            __state = Before(card) ? card : null;
        }

        private static void Finalizer(Card __state) => After(__state, __state != null);
    }

    /// <summary>The sound of an enlarged premium card.</summary>
    [HarmonyPatch(typeof(UISidePreviewCardSoundHandler), nameof(UISidePreviewCardSoundHandler.StartCardSounds))]
    private static class EnlargedCardSounds
    {
        private static void Prefix(CardView cardView, out Card __state)
        {
            Card card = PremiumifyMod.InMatch && cardView != null ? cardView.Card : null;
            __state = Before(card) ? card : null;
        }

        private static void Finalizer(Card __state) => After(__state, __state != null);
    }

    /// <summary>
    /// The see-through card that shows where a card would be played. The method that makes it can also play the card, which is
    /// a matter of the rules, so its animation is only switched on afterwards, the way the game does it for premium cards.
    /// </summary>
    [HarmonyPatch(typeof(PlayCardHandlerComponent), nameof(PlayCardHandlerComponent.SetupCardBeingPlayed))]
    private static class SeeThroughCard
    {
        private static void Postfix(PlayCardHandlerComponent __instance)
        {
            if (!PremiumifyMod.InMatch) return;
            CardView view = null;
            try
            {
                CardBattleView ghost = __instance.m_GhostBattleView;
                if (ghost != null) view = ghost.CardView;
            }
            catch (Exception e) { PremiumifyMod.ReportOnce("Showing where a card would be played", e); }
            if (view == null || view.PremiumMode != EPremiumMode.PauseUnselected || view.ForceAnimation) return;

            Card card = view.Card;
            if (!Before(card)) return;
            try
            {
                view.ForceAnimation = true;
                view.Paused = false;
                view.AssetComponent.SetPaused(false);
                view.AssetComponent.ReloadAll();
            }
            catch (Exception e) { PremiumifyMod.ReportOnce("Showing where a card would be played", e); }
            finally { After(card, true); }
        }
    }
}

/// <summary>
/// The related cards next to an enlarged card, in matches and in menus. The game always makes them standard. Here they are
/// premium if the enlarged card is, so the standard artworks can still be seen on standard cards.
/// </summary>
internal static class RelatedCardsPatches
{
    private static bool _premium;

    [HarmonyPatch(typeof(ConnectedCardsPreview), nameof(ConnectedCardsPreview.ShowConnectedCards))]
    private static class EnlargedCard
    {
        private static void Prefix(Card parentCard)
        {
            try { _premium = CardFinishes.LooksPremium(parentCard); }
            catch (Exception e) { PremiumifyMod.ReportOnce("Showing related cards", e); }
        }

        private static void Finalizer() => _premium = false;
    }

    [HarmonyPatch(typeof(ConnectedCardPreviewDisplay), nameof(ConnectedCardPreviewDisplay.DisplayInfoForTemplate))]
    private static class RelatedCard
    {
        // The definition is a copy, so changing it would have no effect: a new one has to be passed on.
        private static void Prefix(ref CardDefinition cardDefinition)
        {
            if (_premium && CardFinishes.IsPremiumByDefault(cardDefinition.TemplateId)) cardDefinition = new CardDefinition(cardDefinition.TemplateId, true);
        }
    }
}

/// <summary>
/// Fixes a bug in the game that leaves premium cards on the board frozen and blurry.
/// Card renderers are reused, but the game forgets to clear their "paused" mark. A card that gets a renderer left behind by
/// a paused card is paused before its first picture is drawn, and the game only ever unpauses cards that were drawn once.
/// </summary>
[HarmonyPatch(typeof(CardRTRenderer), nameof(CardRTRenderer.Initialize))]
internal static class CardRTRenderer_Initialize_Patch
{
    private static void Prefix(CardRTRenderer __instance) => __instance.m_ShouldBePaused = false;
}

/// <summary>
/// The same freeze happens when a card reloads its artwork while paused: the new artwork is paused before it was drawn,
/// because the card still counts as drawn from the previous one.
/// </summary>
[HarmonyPatch(typeof(CardViewAssetComponent), nameof(CardViewAssetComponent.HandleCardAppearanceLoaded))]
internal static class CardViewAssetComponent_HandleCardAppearanceLoaded_Patch
{
    private static void Prefix(CardViewAssetComponent __instance, CardAppearance appearance)
    {
        if (appearance != null) __instance.m_FirstRenderOccured = false;
    }
}
