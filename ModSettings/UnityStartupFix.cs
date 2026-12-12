using Il2CppInterop.Runtime.Injection;
using MelonLoader;
using MelonLoader.Utils;
using System.Diagnostics;
using System.Reflection;

namespace ModSettings;

// Gwent on Unity 2022.3 crashes on startup with MelonLoader 0.7.3: its Il2CppInterop library looks for the engine's
// Class::Init with byte patterns made for older Unity versions and ends up in the wrong code. This writes the
// 2022.3 pattern over the first one. It must run before the loader's Il2Cpp support module starts.
internal static class UnityStartupFix
{
    public static void Apply(MelonLogger.Instance log)
    {
        try
        {
            var engine = FileVersionInfo.GetVersionInfo(Path.Combine(MelonEnvironment.GameRootDirectory, "UnityPlayer.dll"));
            if (engine.FileMajorPart != 2022 || engine.FileMinorPart != 3) return; // Older game: nothing to fix.

            var patterns = (Array)typeof(ClassInjector).Assembly
                .GetType("Il2CppInterop.Runtime.Injection.InjectorHelpers")
                .GetField("s_ClassInitSignatures", BindingFlags.NonPublic | BindingFlags.Static)
                .GetValue(null);

            var first = patterns.GetValue(0); // a boxed copy, so its other fields stay as the library set them
            first.GetType().GetField("pattern").SetValue(first, "\xE8\x00\x00\x00\x00\xF6\x83\x36\x01\x00\x00\x01\x74\x00\x0F\xB6\x83\x35\x01\x00\x00");
            first.GetType().GetField("mask").SetValue(first, "x????xxxxxxxx?xxxxxxx");
            patterns.SetValue(first, 0);
            log.Msg("Startup fix applied for Unity 2022.3.");
        }
        catch (Exception e) { log.Warning($"Startup fix failed: {e.Message}"); }
    }
}
