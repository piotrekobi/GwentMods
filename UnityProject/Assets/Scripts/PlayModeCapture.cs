using UnityEngine;
using System.Collections;
using System.IO;

#if UNITY_EDITOR
using UnityEditor;
#endif

/// <summary>
/// Frame-by-frame play-mode capture of a premium card scene. Unlike the
/// edit-mode preview (which samples clips statically), this runs the scene
/// exactly like the game does: the Animator state machine plays Intro and
/// crossfades into Loop, particle systems emit and burst, material-property
/// animation (matanim) evaluates — so the captures match the in-game look.
///
/// Triggered by AutoBuildWatcher via EditorPrefs + EnterPlaymode:
///   PMC_OutDir, PMC_Duration, PMC_Fps, PMC_Texture
/// Writes frame_0000.png.. to OutDir, then build_result.txt, then exits play mode.
/// </summary>
public class PlayModeCapture : MonoBehaviour
{
#if UNITY_EDITOR
    private const string KEY_OUTDIR = "PMC_OutDir";
    private const string KEY_DURATION = "PMC_Duration";
    private const string KEY_FPS = "PMC_Fps";
    private const string KEY_TEXTURE = "PMC_Texture";
    private const string KEY_TILT_SWEEP = "PMC_TiltSweep";

    private readonly System.Collections.Generic.List<(Material mat, string slot)> boundMats
        = new System.Collections.Generic.List<(Material, string)>();

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void OnPlayStart()
    {
        string outDir = EditorPrefs.GetString(KEY_OUTDIR, "");
        if (string.IsNullOrEmpty(outDir))
            return;

        Application.runInBackground = true;   // record while the user works in another window
        float duration = EditorPrefs.GetFloat(KEY_DURATION, 16f);
        int fps = EditorPrefs.GetInt(KEY_FPS, 3);
        string texPath = EditorPrefs.GetString(KEY_TEXTURE, "");
        int tiltSweep = EditorPrefs.GetInt(KEY_TILT_SWEEP, 0);
        EditorPrefs.DeleteKey(KEY_OUTDIR);
        EditorPrefs.DeleteKey(KEY_DURATION);
        EditorPrefs.DeleteKey(KEY_FPS);
        EditorPrefs.DeleteKey(KEY_TEXTURE);
        EditorPrefs.DeleteKey(KEY_TILT_SWEEP);

        var go = new GameObject("[PlayModeCapture]");
        DontDestroyOnLoad(go);
        var cap = go.AddComponent<PlayModeCapture>();
        cap.StartCoroutine(cap.Capture(outDir, duration, fps, texPath, tiltSweep));
    }

    IEnumerator Capture(string outDir, float duration, int fps, string texPath, int tiltSweep)
    {
        Directory.CreateDirectory(outDir);
        string resultFile = Path.GetFullPath(Path.Combine(Application.dataPath, "..", "build_result.txt"));

        // Find rig pieces in the loaded scene
        GwentUnity.CameraValuesChanger camVals = null;
        Transform pivotTransform = null;
        foreach (var root in UnityEngine.SceneManagement.SceneManager.GetActiveScene().GetRootGameObjects())
        {
            if (root.name == "[PlayModeCapture]") continue;
            root.SetActive(true);
            if (camVals == null) camVals = root.GetComponentInChildren<GwentUnity.CameraValuesChanger>(true);
            if (pivotTransform == null) pivotTransform = root.transform.Find("Pivot");

            // Manual cam.Render() doesn't mark renderers visible — turn off
            // culling, otherwise the animation would stand still.
            foreach (var anim in root.GetComponentsInChildren<Animator>(true))
                anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            foreach (var smr in root.GetComponentsInChildren<SkinnedMeshRenderer>(true))
                smr.updateWhenOffscreen = true;

            // Hook-5 emulation: bind the atlas to handler-declared material slots
            if (!string.IsNullOrEmpty(texPath))
            {
                var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(texPath);
                foreach (var handler in root.GetComponentsInChildren<GwentVisuals.PremiumCardsMeshMaterialHandler>(true))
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
                if (boundMats.Count == 0 && tex != null)
                {
                    var seen = new System.Collections.Generic.HashSet<Material>();
                    foreach (var r in root.GetComponentsInChildren<Renderer>(true))
                    foreach (var m in r.sharedMaterials)
                    {
                        if (m == null || !seen.Add(m)) continue;
                        if (m.HasProperty("_MainTex") && m.GetTexture("_MainTex") == null)
                        {
                            m.SetTexture("_MainTex", tex);
                            boundMats.Add((m, "_MainTex"));
                        }
                    }
                }
            }
        }

        var camGO = new GameObject("__captureCam");
        var cam = camGO.AddComponent<Camera>();
        // y=-2 reproduces the game rig: appearance attached at (0,+2,0), camera at y=0
        cam.transform.position = new Vector3(0, -2f, camVals != null ? camVals.camDistance : -29.87f);
        cam.fieldOfView = camVals != null ? camVals.fov : 25f;
        cam.nearClipPlane = camVals != null ? camVals.nearClippingPlane : 20f;
        cam.farClipPlane = camVals != null ? camVals.farClippingPlane : 110f;
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = Color.black;
        cam.cullingMask = ~0;
        cam.enabled = false; // manual Render() only

        int w = 736, h = 1056;
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32);
        var tex2d = new Texture2D(w, h, TextureFormat.RGB24, false);

        // Deterministic frame stepping: every engine frame advances exactly 1/fps
        Time.captureFramerate = fps;
        int frameCount = Mathf.CeilToInt(duration * fps);
        float sweepDur = Mathf.Min(6f, duration);
        float sweepStart = Mathf.Max(0f, duration - sweepDur);

        yield return null; // let Animators/particles initialize their first state

        try
        {
            foreach (var root in UnityEngine.SceneManagement.SceneManager.GetActiveScene().GetRootGameObjects())
            {
                if (root.name == "[PlayModeCapture]") continue;
                foreach (var smr in root.GetComponentsInChildren<SkinnedMeshRenderer>(true))
                {
                    var m = smr.sharedMesh;
                    var mat = smr.sharedMaterial;
                    string rbPos = smr.rootBone != null ? smr.rootBone.position.ToString() : "null";
                    string rbScale = smr.rootBone != null ? smr.rootBone.lossyScale.ToString() : "null";
                    string matName = mat != null ? mat.name : "null";
                    Texture texObj = (mat != null && mat.HasProperty("_MainTex")) ? mat.GetTexture("_MainTex") : null;
                    string texName = texObj != null ? texObj.name : "null";
                    int boneCount = smr.bones != null ? smr.bones.Length : 0;
                    Debug.Log($"[PlayModeCapture] SMR {smr.name}: active={smr.gameObject.activeInHierarchy} bounds={smr.bounds} rootBone={(smr.rootBone ? smr.rootBone.name : "null")} rbPos={rbPos} rbScale={rbScale} bones={boneCount} verts={(m ? m.vertexCount : -1)} meshBounds={(m ? m.bounds.ToString() : "na")} mat={matName} tex={texName}");
                }
                foreach (var anim in root.GetComponentsInChildren<Animator>(true))
                {
                    string avName = anim.avatar != null ? anim.avatar.name : "null";
                    string avValid = anim.avatar != null ? anim.avatar.isValid.ToString() : "na";
                    string ctrlName = anim.runtimeAnimatorController != null ? anim.runtimeAnimatorController.name : "null";
                    Debug.Log($"[PlayModeCapture] Anim {anim.name}: avatar={avName} valid={avValid} ctrl={ctrlName}");
                }
            }
            for (int i = 0; i < frameCount; i++)
            {
                yield return new WaitForEndOfFrame();

                if (tiltSweep > 0 && pivotTransform != null)
                {
                    float tSec = i / (float)fps;
                    if (tSec >= sweepStart)
                    {
                        float u = Mathf.Clamp01((tSec - sweepStart) / Mathf.Max(0.1f, sweepDur));
                        float env = Mathf.Sin(Mathf.PI * u); // smooth 0 -> 1 -> 0 envelope
                        float rx = 6f * Mathf.Sin(2f * Mathf.PI * u) * env;
                        float ry = 2f * Mathf.Sin(4f * Mathf.PI * u) * env;
                        pivotTransform.localRotation = Quaternion.Euler(rx, ry, 0f);
                    }
                    else
                    {
                        pivotTransform.localRotation = Quaternion.identity;
                    }
                }

                cam.targetTexture = rt;
                cam.Render();
                RenderTexture.active = rt;
                tex2d.ReadPixels(new Rect(0, 0, w, h), 0, 0);
                tex2d.Apply();
                RenderTexture.active = null;
                cam.targetTexture = null;

                File.WriteAllBytes(Path.Combine(outDir, $"frame_{i:0000}.png"), tex2d.EncodeToPNG());
            }

            File.WriteAllText(resultFile,
                $"OK: {frameCount} frames at {fps} fps -> {outDir}\ntime: {System.DateTime.Now:o}");
        }
        finally
        {
            Time.captureFramerate = 0;
            // CRITICAL: un-bind the preview texture — material assets keep play
            // mode changes, and a later bundle build would embed the 4096 atlas.
            foreach (var (m, slot) in boundMats)
                if (m != null) m.SetTexture(slot, null);
            Destroy(rt);
            Destroy(tex2d);
            EditorApplication.isPlaying = false;
        }
    }
#endif
}
