using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

/// <summary>
/// Builds the bundle of a premium card, the file that Premiumify loads in the game.
///
/// Open the scene of a card and click "Premium Cards > Build This Card". The bundle and the card's picture are put into
/// Premiumify/CustomPremiums of this repository, ready for a pull request, and into the game, so you can look at the card.
/// </summary>
public static class BuildPremiumBundle
{
    private static string ProjectDir => Path.GetFullPath(Path.Combine(Application.dataPath, ".."));

    [MenuItem("Premium Cards/Build This Card", priority = 0)]
    public static void BuildCurrentScene()
    {
        var scene = EditorSceneManager.GetActiveScene();
        if (!scene.path.StartsWith("Assets/Cards/")) { Show("Open the scene of a card first, for example Assets/Cards/1832_native/1832.unity."); return; }
        if (scene.isDirty && !EditorSceneManager.SaveScene(scene)) return;
        if (ShaderPatcher.FindGwentDir() == null) { Show("Gwent wasn't found. Choose its folder with Premium Cards > Set Gwent Folder, then build again."); return; }
        try
        {
            string bundle = BuildSceneHeadless(scene.path);
            Show("The card is ready:\n\n" + string.Join("\n", Install(scene.path, bundle)) + "\n\nRestart the game to see it.");
        }
        catch (Exception e) { Debug.LogException(e); Show("The card couldn't be built: " + e.Message); }
    }

    /// <summary>Builds the bundle of a scene into Builds/ and returns its path. Nothing else is changed.</summary>
    public static string BuildSceneHeadless(string scenePath)
    {
        if (!File.Exists(Path.Combine(ProjectDir, scenePath))) throw new FileNotFoundException("Scene not found: " + scenePath);
        string gwent = ShaderPatcher.FindGwentDir();
        if (gwent == null) throw new DirectoryNotFoundException("Gwent wasn't found. Choose its folder with Premium Cards > Set Gwent Folder.");
        EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);

        string name = Path.GetFileNameWithoutExtension(scenePath);
        string temp = Path.Combine(ProjectDir, "Temp", "BundleBuild");
        if (Directory.Exists(temp)) Directory.Delete(temp, true); // otherwise Unity skips a card that was already built
        Directory.CreateDirectory(temp);
        var manifest = BuildPipeline.BuildAssetBundles(temp, BuildList(scenePath, name), BuildAssetBundleOptions.UncompressedAssetBundle, BuildTarget.StandaloneWindows64);
        if (manifest == null) throw new Exception("Unity couldn't build the bundle, see the console.");

        string built = Path.Combine(temp, name);
        if (!ShaderPatcher.PatchBundle(built, gwent)) throw new Exception("The bundle couldn't be connected to the game's shaders, see the console.");
        string result = Path.Combine(ProjectDir, "Builds", name);
        Directory.CreateDirectory(Path.GetDirectoryName(result));
        File.Copy(built, result, true);
        Debug.Log($"[BuildPremiumBundle] {result} ({new FileInfo(result).Length} bytes)");
        return result;
    }

    /// <summary>Copies the bundle and the card's main picture into this repository and into the game.</summary>
    private static List<string> Install(string scenePath, string bundle)
    {
        string name = Path.GetFileName(bundle), pictures = Path.Combine(ProjectDir, Path.GetDirectoryName(scenePath), "Textures");
        string picture = Directory.GetFiles(pictures, "*.png").FirstOrDefault(f => Path.GetFileName(f) == "main.png" || f.EndsWith("_Atlas.png"));
        var copied = new List<string>();
        foreach (string mod in new[] { Path.Combine(ProjectDir, "..", "Premiumify"), Path.Combine(ShaderPatcher.FindGwentDir(), "Mods", "Premiumify") })
        {
            string to = Path.GetFullPath(Path.Combine(mod, "CustomPremiums"));
            if (!Directory.Exists(to)) continue;
            Directory.CreateDirectory(Path.Combine(to, "Bundles"));
            Directory.CreateDirectory(Path.Combine(to, "Textures"));
            File.Copy(bundle, Path.Combine(to, "Bundles", name), true);
            if (picture != null) File.Copy(picture, Path.Combine(to, "Textures", name + ".png"), true);
            copied.Add(to);
        }
        if (copied.Count == 0) copied.Add(bundle);
        return copied;
    }

    /// <summary>The scene, and next to it the preview shaders, so they aren't packed into the card itself.</summary>
    private static AssetBundleBuild[] BuildList(string scenePath, string name)
    {
        var list = new List<AssetBundleBuild> { new AssetBundleBuild { assetBundleName = name, assetNames = new[] { scenePath } } };
        foreach (string shaders in AssetDatabase.GetAllAssetBundleNames().Where(n => n.StartsWith("bundledassets/dependencies/")))
            list.Add(new AssetBundleBuild { assetBundleName = shaders, assetNames = AssetDatabase.GetAssetPathsFromAssetBundle(shaders) });
        return list.ToArray();
    }

    private static void Show(string text) => EditorUtility.DisplayDialog("Premium card", text, "OK");
}
