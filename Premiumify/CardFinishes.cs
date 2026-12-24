using Il2CppGwentGameplay;
using Il2CppGwentVisuals;

namespace Premiumify;

/// <summary>
/// Decides whether a card is shown as premium or standard.
///
/// Cards are never changed for good. A card is only marked as premium while the game reads that mark to draw it, and gets its
/// real mark back right after. The rules use the mark too (to tell whether a card started in your deck, for example), so they
/// must always find the real one.
/// </summary>
internal static class CardFinishes
{
    /// <summary>The cards of the player's starting deck, by the id they keep during the match.</summary>
    private static readonly HashSet<ushort> DeckCardIds = new();

    /// <summary>The same cards by template. The cards offered in a choice panel are copies with other ids.</summary>
    private static readonly HashSet<int> DeckTemplateIds = new();

    /// <summary>The cards in a choice panel are copies, numbered from here.</summary>
    private const ushort FirstChoiceCopyId = 1000;

    private static EPlayerId _player;
    private static bool _deckKnown;

    internal static void Reset()
    {
        _deckKnown = false;
        DeckCardIds.Clear();
        DeckTemplateIds.Clear();
    }

    /// <summary>Marks a card the way it should look. If this returns true, <see cref="GiveBack"/> must follow.</summary>
    internal static bool Borrow(Card card)
    {
        if (!IsInMatch(card)) return false;

        CardDefinition definition = card.Definition;
        if (definition.TemplateId == 0) return false; // Face down.
        if (definition.IsPremium == ShouldBePremium(card, definition)) return false;

        definition.IsPremium = !definition.IsPremium;
        card.Definition = definition;
        return true;
    }

    internal static void GiveBack(Card card)
    {
        CardDefinition definition = card.Definition;
        definition.IsPremium = !definition.IsPremium;
        card.Definition = definition;
    }

    /// <summary>Whether the player sees this card as premium. Outside of a match every card has its real look.</summary>
    internal static bool LooksPremium(Card card)
        => card != null && (card.Definition.IsPremium || IsInMatch(card) && ShouldBePremium(card, card.Definition));

    // Menus and tooltips show loose cards without an id, which do not belong to the match. The match history shows copies of the
    // cards that were played; those do have an id.
    private static bool IsInMatch(Card card) => PremiumifyMod.InMatch && card != null && (card.Id != 0 || card.CardManager != null);

    private static bool ShouldBePremium(Card card, CardDefinition definition)
    {
        if (definition.IsPremium) return true;
        if (PremiumifyMod.Mode == PremiumMode.KeepDeckBronzes && IsDeckBronze(card, definition.TemplateId)) return false;
        return IsPremiumByDefault(definition.TemplateId);
    }

    /// <summary>The look of a card that is nobody's in particular. Nobody can own the fan-made premiums, so they have their own switch.</summary>
    internal static bool IsPremiumByDefault(int templateId)
        => CustomPremiums.IsMissingPremium(templateId) ? PremiumifyMod.CustomPremiumsEnabled : PremiumifyMod.Mode != PremiumMode.Off;

    /// <summary>
    /// Whether this is a bronze card from the player's deck, or might be one. When in doubt a card keeps its real look, so that
    /// a standard card from the deck never turns premium.
    /// </summary>
    private static bool IsDeckBronze(Card card, int templateId)
    {
        if (card.Template?.Tier != ECardTier.Bronze) return false;
        if (!_deckKnown) ReadDeck();
        if (!_deckKnown || DeckCardIds.Contains(card.Id)) return true;

        // The same card in the opponent's deck is not meant, unless it is a copy in a choice panel, which could be either.
        return DeckTemplateIds.Contains(templateId) && (card.Id >= FirstChoiceCopyId || card.GetPlayerId() == _player);
    }

    private static void ReadDeck()
    {
        PlayerManager players = BattleHandler.Instance?.GameController?.PlayerManager;
        if (players == null) return;
        RuntimeBattleDeck deck = players.GetPlayer(players.LocalUserId)?.DeckState;
        if (deck == null || deck.Cards.Count == 0 || deck.InitialCards.Count == 0) return;

        for (int i = 0; i < deck.Cards.Count; i++) DeckTemplateIds.Add(deck.Cards[i].TemplateId);
        for (int i = 0; i < deck.InitialCards.Count; i++) DeckCardIds.Add(deck.InitialCards[i]);
        _player = players.LocalUserId;
        _deckKnown = true;
    }
}
