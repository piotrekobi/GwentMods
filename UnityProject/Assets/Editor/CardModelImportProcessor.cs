using UnityEditor;

/// <summary>
/// Keeps every bone of a card's model visible in the project, so that effects can be attached to bones and the poses can be checked.
/// TrimCardSkins packs them again when the card is built.
/// </summary>
public class CardModelImportProcessor : AssetPostprocessor
{
    private void OnPreprocessModel()
    {
        if (assetPath.StartsWith("Assets/Cards/") && assetImporter is ModelImporter model) model.optimizeGameObjects = false;
    }
}
