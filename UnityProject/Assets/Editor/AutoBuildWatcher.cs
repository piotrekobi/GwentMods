using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System;
using System.IO;

/// <summary>
/// Lets scripts use the editor while it stays open. Write a command to build_trigger.txt in the project's folder, and the
/// answer appears in build_result.txt.
///
///   refresh                         look for changed files
///   kit:&lt;art id&gt;              make the scene of a card again from its card.json, card.fbx and Textures
///   create_deadeye_native, create_wolves, create_yennefer, create_young_dryad    the same for the four cards with their own builder
///   build:&lt;scene&gt;             build the bundle of a card into Builds/
///   trimcheck:&lt;scene&gt;         check that TrimCardSkins doesn't change how the card looks
///   preview|&lt;scene&gt;|&lt;folder&gt;|&lt;clip@second,...&gt;[|&lt;picture&gt;]           pictures of the card
///   playcap|&lt;scene&gt;|&lt;folder&gt;|&lt;seconds&gt;|&lt;fps&gt;[|&lt;picture&gt;[|&lt;tilt&gt;]]   the card frame by frame, as it plays
///   quit                            close the editor
/// </summary>
[InitializeOnLoad]
public static class AutoBuildWatcher
{
    private static readonly string ProjectRoot = Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
    private static readonly string TriggerFile = Path.Combine(ProjectRoot, "build_trigger.txt");
    private static readonly string ResultFile = Path.Combine(ProjectRoot, "build_result.txt");
    private static double nextPoll;
    private static bool busy;
    private static double quitAt = double.MaxValue;

    static AutoBuildWatcher()
    {
        EditorApplication.update += Poll;
        Debug.Log("[AutoBuildWatcher] Watching " + TriggerFile);
    }

    private static void Poll()
    {
        if (EditorApplication.timeSinceStartup > quitAt) { quitAt = double.MaxValue; EditorApplication.Exit(0); return; }
        // While a playcap runs, keep the player loop alive even when the editor
        // window is unfocused — otherwise WaitForEndOfFrame stalls and the
        // capture hangs near the end (observed with editor interaction throttling).
        if (EditorApplication.isPlaying)
        {
            Application.runInBackground = true;
            EditorApplication.QueuePlayerLoopUpdate();
            if (File.Exists(TriggerFile) && File.ReadAllText(TriggerFile).Trim() == "stop")   // way out of a stuck recording
            { File.Delete(TriggerFile); WriteResult("OK: play mode stopped"); EditorApplication.ExitPlaymode(); }
            return;
        }
        if (busy || EditorApplication.isCompiling || EditorApplication.isUpdating
            || EditorApplication.isPlayingOrWillChangePlaymode)
            return;
        if (EditorApplication.timeSinceStartup < nextPoll)
            return;
        nextPoll = EditorApplication.timeSinceStartup + 0.5;

        if (!File.Exists(TriggerFile))
            return;

        string command;
        try
        {
            command = File.ReadAllText(TriggerFile).Trim();
            File.Delete(TriggerFile);
        }
        catch (IOException) { return; } // still being written; retry next poll

        busy = true;
        try
        {
            WriteResult("RUNNING: " + command);
            Execute(command);
        }
        catch (Exception e)
        {
            Debug.LogError("[AutoBuildWatcher] " + e);
            WriteResult("FAIL: " + e.Message);
        }
        finally
        {
            busy = false;
        }
    }

    private static void Execute(string command)
    {
        if (command == "quit")
        {
            // Closing the main window from outside crashes the editor during shutdown (it still
            // handles window messages after its own cleanup). Exit() from the update loop is meant to avoid that.
            for (int i = 0; i < UnityEngine.SceneManagement.SceneManager.sceneCount; i++)
                if (UnityEngine.SceneManagement.SceneManager.GetSceneAt(i).isDirty)
                { WriteResult("FAIL: a scene has unsaved changes, not quitting"); return; }
            WriteResult("OK: quitting");
            quitAt = EditorApplication.timeSinceStartup + 0.3;      // done from Poll: a delayCall does not run in an idle background editor
            return;
        }

        if (command == "refresh")
        {
            WriteResult("OK: refresh queued");
            AssetDatabase.Refresh();
            return;
        }

        if (command == "create_deadeye_native")
        {
            GuardDirtyScene();
            AssetDatabase.Refresh();
            WriteResult("OK: " + BuildElvenDeadeyeScene.Create());
            return;
        }

        if (command.StartsWith("kit:"))
        {
            GuardDirtyScene();
            AssetDatabase.Refresh();
            WriteResult("OK: " + BuildKitScene.Create(command.Substring(4).Trim()));
            return;
        }

        if (command == "create_wolves")
        {
            GuardDirtyScene();
            AssetDatabase.Refresh();
            WriteResult("OK: " + BuildSkelligeWolvesScene.Create());
            return;
        }
        if (command == "create_yennefer")
        {
            GuardDirtyScene();
            AssetDatabase.Refresh();
            WriteResult("OK: " + BuildYenneferIllusionScene.Create());
            return;
        }
        if (command == "create_young_dryad")
        {
            GuardDirtyScene();
            AssetDatabase.Refresh();
            WriteResult("OK: " + BuildYoungDryadScene.Create());
            return;
        }

        if (command.StartsWith("build:"))
        {
            string scenePath = command.Substring("build:".Length).Trim();
            GuardDirtyScene();
            AssetDatabase.Refresh();
            string finalPath = BuildPremiumBundle.BuildSceneHeadless(scenePath);
            WriteResult("OK: bundle at " + finalPath);
            return;
        }

        if (command.StartsWith("trimcheck:"))
        {
            GuardDirtyScene();
            WriteResult("OK: " + CompareTrimmedCard.Run(command.Substring("trimcheck:".Length).Trim()));
            return;
        }

        if (command.StartsWith("preview|"))
        {
            string[] parts = command.Split('|');
            if (parts.Length < 4 || parts.Length > 7)
                throw new ArgumentException(
                    "preview|<scenePath>|<outDir>|<clip@t,...>[|<textureAssetPath>][|<fovOverride>][|<rotX,rotY>]");
            GuardDirtyScene();
            var ci = System.Globalization.CultureInfo.InvariantCulture;
            float fovOverride = parts.Length >= 6 && parts[5].Trim().Length > 0
                ? float.Parse(parts[5].Trim(), ci) : -1f;
            float rotX = 0f, rotY = 0f;
            if (parts.Length == 7 && parts[6].Trim().Length > 0)
            {
                string[] r = parts[6].Trim().Split(',');
                rotX = float.Parse(r[0], ci);
                rotY = float.Parse(r[1], ci);
            }
            RenderPreviews(parts[1].Trim(), parts[2].Trim(), parts[3].Trim(),
                parts.Length >= 5 && parts[4].Trim().Length > 0 ? parts[4].Trim() : null,
                fovOverride, rotX, rotY);
            return;
        }

        if (command.StartsWith("playcap|"))
        {
            // playcap|<scenePath>|<outDir>|<durationSec>|<fps>[|<textureAssetPath>[|<tiltSweep>]]
            string[] parts = command.Split('|');
            if (parts.Length < 5 || parts.Length > 7)
                throw new ArgumentException("playcap|<scenePath>|<outDir>|<durationSec>|<fps>[|<textureAssetPath>[|<tiltSweep>]]");
            GuardDirtyScene();
            var ci = System.Globalization.CultureInfo.InvariantCulture;
            EditorSceneManager.OpenScene(parts[1].Trim(), OpenSceneMode.Single);
            EditorPrefs.SetString("PMC_OutDir", parts[2].Trim());
            EditorPrefs.SetFloat("PMC_Duration", float.Parse(parts[3].Trim(), ci));
            EditorPrefs.SetInt("PMC_Fps", (int)float.Parse(parts[4].Trim(), ci));
            EditorPrefs.SetString("PMC_Texture", parts.Length >= 6 ? parts[5].Trim() : "");
            EditorPrefs.SetInt("PMC_TiltSweep", parts.Length >= 7 ? int.Parse(parts[6].Trim(), ci) : 0);
            WriteResult("RUNNING: playcap entering play mode (result written by PlayModeCapture)");
            PlayerSettings.runInBackground = true;   // never needs the window in front
            EditorApplication.EnterPlaymode();
            return;
        }

        throw new ArgumentException("Unknown command: " + command);
    }

    private static void GuardDirtyScene()
    {
        var active = EditorSceneManager.GetActiveScene();
        if (active.isDirty)
            throw new InvalidOperationException(
                "Active scene has unsaved changes — save or discard them in the editor first.");
    }

    private static void RenderPreviews(string scenePath, string outDir, string samples, string texturePath,
        float fovOverride = -1f, float rotX = 0f, float rotY = 0f)
    {
        var scene = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
        Directory.CreateDirectory(outDir);

        // Simulate the runtime mod's texture assignment (Hook 5): temporarily
        // bind the atlas to every handler material slot; restored in finally.
        var boundMats = new System.Collections.Generic.List<(Material mat, string slot)>();
        if (!string.IsNullOrEmpty(texturePath))
        {
            var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(texturePath);
            if (tex == null) throw new FileNotFoundException("Preview texture not found: " + texturePath);
            foreach (var rootGO in scene.GetRootGameObjects())
            {
                foreach (var handler in rootGO.GetComponentsInChildren<GwentVisuals.PremiumCardsMeshMaterialHandler>(true))
                {
                    if (handler.PremiumTextureAssigments == null) continue;
                    foreach (var assignment in handler.PremiumTextureAssigments)
                    {
                        if (assignment?.Material == null || assignment.Assigments == null) continue;
                        foreach (var slot in assignment.Assigments)
                        {
                            assignment.Material.SetTexture(slot, tex);
                            boundMats.Add((assignment.Material, slot));
                        }
                    }
                }
            }
        }

        // Find rig pieces. Sample on every Animator in the scene (master/pivot,
        // model, VFX), not just the Pivot's — cards split Intro/Loop across
        // a master controller (VFX clips) and a model controller (FBX clips).
        GameObject pivot = null;
        GwentUnity.CameraValuesChanger camVals = null;
        var animators = new System.Collections.Generic.List<Animator>();
        var particles = new System.Collections.Generic.List<ParticleSystem>();
        foreach (var rootGO in scene.GetRootGameObjects())
        {
            if (camVals == null) camVals = rootGO.GetComponentInChildren<GwentUnity.CameraValuesChanger>(true);
            var t = rootGO.transform.Find("Pivot");
            if (t != null) pivot = t.gameObject;
            animators.AddRange(rootGO.GetComponentsInChildren<Animator>(true));
            particles.AddRange(rootGO.GetComponentsInChildren<ParticleSystem>(true));
        }
        if (pivot == null) throw new InvalidOperationException("No Pivot found in scene");

        // Fallback texture bind: if no handler-declared slots got the texture
        // 
        // bind to every material whose _MainTex is empty — that's exactly what
        // the runtime mod's Hook 5 ends up doing for the atlas material.
        if (!string.IsNullOrEmpty(texturePath) && boundMats.Count == 0)
        {
            var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(texturePath);
            var seen = new System.Collections.Generic.HashSet<Material>();
            foreach (var rootGO in scene.GetRootGameObjects())
            foreach (var r in rootGO.GetComponentsInChildren<Renderer>(true))
            foreach (var m in r.sharedMaterials)
            {
                if (m == null || !seen.Add(m)) continue;
                if (m.HasProperty("_MainTex") && m.GetTexture("_MainTex") == null)
                {
                    m.SetTexture("_MainTex", tex);
                    boundMats.Add((m, "_MainTex"));
                }
            }
            Debug.Log("[AutoBuildWatcher] Fallback-bound preview texture to " + boundMats.Count + " materials");
        }

        var camGO = new GameObject("__previewCam");
        try
        {
            var cam = camGO.AddComponent<Camera>();
            // y=-2: the game rig parents the appearance at (0,+2,0) relative to
            // its camera; with the scene root at origin that equals camera y=-2.
            cam.transform.position = new Vector3(0, -2f, camVals != null ? camVals.camDistance : -29.87f);
            cam.transform.rotation = Quaternion.identity;
            cam.fieldOfView = fovOverride > 0f ? fovOverride : (camVals != null ? camVals.fov : 25f);
            cam.nearClipPlane = camVals != null ? camVals.nearClippingPlane : 20f;
            cam.farClipPlane = camVals != null ? camVals.farClippingPlane : 110f;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = Color.black;
            cam.cullingMask = ~0;

            int w = 768, h = 1056;
            var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32);
            var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
            var written = new System.Collections.Generic.List<string>();

            foreach (string sample in samples.Split(','))
            {
                string[] ct = sample.Split('@');
                string clipKey = ct[0].Trim();
                float t = ct.Length > 1 ? float.Parse(ct[1], System.Globalization.CultureInfo.InvariantCulture) : 0f;

                int sampled = 0;
                foreach (var anim in animators)
                {
                    if (anim == null || anim.runtimeAnimatorController == null) continue;
                    foreach (var c in anim.runtimeAnimatorController.animationClips)
                    {
                        if (c == null || c.name.IndexOf(clipKey, StringComparison.OrdinalIgnoreCase) < 0) continue;
                        c.SampleAnimation(anim.gameObject, t);
                        sampled++;
                        break; // one clip per animator per sample
                    }
                }
                Debug.Log($"[AutoBuildWatcher] '{clipKey}'@{t}: sampled {sampled} animator clips");

                // Particles: advance each system to time t so leaves/petals/mist
                // appear as they would in-game at that moment.
                foreach (var ps in particles)
                {
                    if (ps == null || !ps.gameObject.activeInHierarchy) continue;
                    // the same particles every time, so that two pictures can be compared
                    ps.Stop(false, ParticleSystemStopBehavior.StopEmittingAndClear); ps.useAutoRandomSeed = false; ps.randomSeed = 1;
                    ps.Simulate(t, false, true);
                }

                // Simulate the in-game hover tilt (RotationObjectController) —
                // applied after clip sampling so the clips can't overwrite it.
                if (rotX != 0f || rotY != 0f)
                    pivot.transform.localRotation = Quaternion.Euler(rotX, rotY, 0f);

                cam.targetTexture = rt;
                cam.Render();
                RenderTexture.active = rt;
                tex.ReadPixels(new Rect(0, 0, w, h), 0, 0);
                tex.Apply();
                RenderTexture.active = null;
                cam.targetTexture = null;

                string file = Path.Combine(outDir, $"preview_{clipKey}_{t:0.00}.png");
                File.WriteAllBytes(file, tex.EncodeToPNG());
                written.Add(Path.GetFileName(file));
            }

            UnityEngine.Object.DestroyImmediate(rt);
            UnityEngine.Object.DestroyImmediate(tex);
            WriteResult("OK: " + string.Join(", ", written.ToArray()) + " -> " + outDir);
        }
        finally
        {
            UnityEngine.Object.DestroyImmediate(camGO);
            // Unbind preview textures so a later build can't embed them
            foreach (var (m, slot) in boundMats)
                if (m != null) { m.SetTexture(slot, null); EditorUtility.ClearDirty(m); } // nothing to save
            // Reload the scene to discard sampled transforms
            EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
        }
    }

    private static void WriteResult(string text)
    {
        File.WriteAllText(ResultFile, text + Environment.NewLine + "time: " + DateTime.Now.ToString("o"));
    }
}
