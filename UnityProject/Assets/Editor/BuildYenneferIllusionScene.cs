using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using GwentUnity;
using GwentVisuals;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;

/// <summary>
/// Generates the Yennefer's Illusion (ArtId 4087) premium scene from YenneferIllusion.fbx.
///
///   40870100 (CameraValuesChanger, CardAppearance, PremiumCardsMeshMaterialHandler)
///   └── Pivot y=-2 (Animator: YenFxIntro/YenFxLoop, RotationObjectController)
///       ├── Yen_Model (FBX; Animator: YenIntro -> YenLoop, 19 skinned layers sharing one atlas)
///       └── light_* (the same meshes again, additive), glow_*, prism_*, fx_* mist, flakes, sparks, wisps
///
/// Both animators use the same lengths (2.8 s intro, 12 s loop) and cut without a blend,
/// because the last intro frame is identical to the first loop frame.
/// The FBX, atlas and skeleton are made outside Unity, in Blender.
/// </summary>
public static class BuildYenneferIllusionScene
{
    private const string Dir = "Assets/Cards/4087_native";
    private const string Fbx = Dir + "/YenneferIllusion.fbx";
    private const string Atlas = Dir + "/Textures/YenneferIllusion_Atlas.png";
    private const string ScenePath = Dir + "/4087.unity";
    private const string PreviewShaderGuid = "d20fdbed1dcf2bc4b96946044cb8443e"; // GwentStandard stand-in, swapped for the game's own at build
    private const float Intro = 2.8f, Loop = 12f;

    private static readonly List<Renderer> renderers = new List<Renderer>();
    private static readonly List<ParticleSystem> particles = new List<ParticleSystem>();

    [MenuItem("Premium Cards/Make Again/Create Yennefer's Illusion Scene")]
    public static void CreateFromMenu() { EditorUtility.DisplayDialog("Yennefer's Illusion", Create(), "OK"); }

    public static string Create()
    {
        renderers.Clear(); particles.Clear();
        foreach (var d in new[] { "Materials", "Animations", "Meshes" })
            if (!AssetDatabase.IsValidFolder(Dir + "/" + d)) AssetDatabase.CreateFolder(Dir, d);

        ImportTexture(Atlas, true);
        foreach (var t in new[] { "yen_mote", "yen_glow", "yen_spark", "yen_prism", "yen_wisp", "yen_fog", "yen_speck", "yen_rays", "YenneferIllusion_Light" }) ImportTexture(Dir + "/Textures/" + t + ".png", false);

        // ---------------------------------------------------------------- model
        var imp = (ModelImporter)AssetImporter.GetAtPath(Fbx);
        imp.animationType = ModelImporterAnimationType.Generic;
        imp.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
        imp.optimizeGameObjects = false;
        imp.importAnimation = true;
        imp.animationCompression = ModelImporterAnimationCompression.Off;
        imp.materialImportMode = ModelImporterMaterialImportMode.None;
        imp.importNormals = ModelImporterNormals.None;
        imp.importTangents = ModelImporterTangents.None;
        imp.optimizeMeshPolygons = false;
        imp.optimizeMeshVertices = false;
        imp.importBlendShapes = false;
        imp.SaveAndReimport();
        var clips = imp.defaultClipAnimations;
        foreach (var c in clips)
        {
            bool loop = c.name.Contains("YenLoop");
            c.name = loop ? "YenLoop" : "YenIntro";
            c.firstFrame = 0; c.lastFrame = loop ? 360 : 84;
            c.loopTime = loop; c.loopPose = false;
        }
        imp.clipAnimations = clips;
        imp.SaveAndReimport();

        AnimationClip introClip = null, loopClip = null;
        foreach (var c in AssetDatabase.LoadAllAssetsAtPath(Fbx).OfType<AnimationClip>())
            if (c.name == "YenIntro") introClip = c; else if (c.name == "YenLoop") loopClip = c;
        if (introClip == null || loopClip == null) throw new InvalidDataException("YenIntro/YenLoop missing in FBX");
        if (Mathf.Abs(loopClip.length - Loop) > .02f || Mathf.Abs(introClip.length - Intro) > .02f)
            throw new InvalidDataException($"Unexpected clip lengths: intro {introClip.length}, loop {loopClip.length}");

        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var root = new GameObject("40870100") { layer = 8 };
        var cam = root.AddComponent<CameraValuesChanger>();
        cam.fov = 25f; cam.camDistance = -29.87103f; cam.nearClippingPlane = 20f; cam.farClippingPlane = 110f;
        var appearance = root.AddComponent<CardAppearance>();
        var handler = root.AddComponent<PremiumCardsMeshMaterialHandler>();
        var pivot = new GameObject("Pivot") { layer = 8 }.transform;
        pivot.SetParent(root.transform, false);
        pivot.localPosition = new Vector3(0f, -2f, 0f);
        var pivotAnim = pivot.gameObject.AddComponent<Animator>();
        pivotAnim.cullingMode = AnimatorCullingMode.AlwaysAnimate; pivotAnim.applyRootMotion = false;
        var rot = pivot.gameObject.AddComponent<RotationObjectController>();
        rot.XRotationStart = -6f; rot.XRotationEnd = 6f; rot.YRotationStart = -2f; rot.YRotationEnd = 2f;

        var model = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(Fbx), scene);
        model.name = "Yen_Model";
        model.transform.SetParent(pivot, false);
        var bone = model.GetComponentsInChildren<Transform>(true).GroupBy(t => t.name).ToDictionary(g => g.Key, g => g.First());
        // Unity stores the first frame of the first clip as the default pose, so put every joint back where the painting has it.
        // Rest rotations and scales are identical for all bones; the file is ordered parents first.
        var inv = System.Globalization.CultureInfo.InvariantCulture;
        var rest = File.ReadAllLines(Path.Combine(Application.dataPath, "..", Dir, "YenneferIllusion_rest.txt")).Where(l => l.Length > 0).Select(l => l.Split(' '))
            .Select(q => (name: q[0], pos: new Vector3(float.Parse(q[1], inv), float.Parse(q[2], inv), float.Parse(q[3], inv)))).ToList();
        model.transform.localRotation = Quaternion.Euler(0f, 180f, 0f); // FBX faces +z, the card faces the camera at -z
        foreach (var r in rest)
        {
            var t = bone[r.name];
            t.localScale = Vector3.one; t.localRotation = Quaternion.identity; // same frame as the parent in the rest pose
            t.position = pivot.TransformPoint(r.pos);
        }
        // the skin's own bind pose is the referee
        float best = 0f;
        foreach (var s in model.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            for (int i = 0; i < s.bones.Length; i++)
            {
                var bind = s.transform.localToWorldMatrix * s.sharedMesh.bindposes[i].inverse; var now = s.bones[i].localToWorldMatrix;
                for (int c = 0; c < 4; c++) best = Mathf.Max(best, Vector4.Distance(bind.GetColumn(c), now.GetColumn(c)));
            }
        if (best > .02f)
        {
            var s = model.GetComponentInChildren<SkinnedMeshRenderer>(true);
            throw new InvalidDataException("Rest pose mismatch " + best + " mesh " + s.transform.localEulerAngles + s.transform.localScale + " bone " + s.bones[0].name + "\nbind\n" + (s.transform.localToWorldMatrix * s.sharedMesh.bindposes[0].inverse) + "now\n" + s.bones[0].localToWorldMatrix);
        }

        var shader = AssetDatabase.LoadAssetAtPath<Shader>(AssetDatabase.GUIDToAssetPath(PreviewShaderGuid));
        var skins = model.GetComponentsInChildren<SkinnedMeshRenderer>(true).OrderBy(s => s.name, StringComparer.Ordinal).ToList();
        if (skins.Count != 19) throw new InvalidDataException("Expected 19 layers, got " + skins.Count);
        var mats = new List<Material>();
        for (int i = 0; i < skins.Count; i++)
        {
            var m = new Material(shader) { name = "Yen_" + skins[i].name.Substring(5) };
            m.SetFloat("_Mode", 3f); m.SetFloat("_SrcBlend", 1f); m.SetFloat("_DstBlend", 10f); m.SetFloat("_ZWrite", 0f);
            m.SetFloat("_Cull", 0f); m.SetFloat("_Glossiness", 0f); m.SetFloat("_Metallic", 0f);
            m.EnableKeyword("_ALPHAPREMULTIPLY_ON");
            m.renderQueue = 2900 + i * 10;
            mats.Add(Save(m, Dir + "/Materials/" + m.name + ".mat"));
            var s = skins[i];
            s.sharedMaterial = mats[i]; s.updateWhenOffscreen = true; s.quality = SkinQuality.Bone4;
            Plain(s);
        }

        // the mesh is painted with closed lids; without an animation she should still look at the player
        foreach (var l in File.ReadAllLines(Path.Combine(Application.dataPath, "..", Dir, "YenneferIllusion_open.txt")).Where(l => l.Length > 0).Select(l => l.Split(' '))) bone[l[0]].position += pivot.up * float.Parse(l[1], inv);

        // ---------------------------------------------------------------- effects
        const string Tex = Dir + "/Textures/yen_";
        var quad = Quad(Dir + "/Meshes/yen_quad.asset");
        Vector3 Px(float x, float y, float z) { float k = 29.87103f / 1424f * 2f * Mathf.Tan(12.5f * Mathf.Deg2Rad) * 1.014f * (29.87103f + z) / 29.87103f; return new Vector3((x - 496f) * k, -(y - 714f) * k, z); } // painting pixel -> pivot space
        Renderer Glow(string n, Transform parent, Vector3 p, Vector2 size, float angle, string tex, Color c, int queue)
        {
            var r = Card(pivot, n, Vector3.zero, 1f, quad, Fx("Yen_" + n, "VFX/Common/AdditiveAlpha", Tex + tex + ".png", c, queue, 1.5f), pivot);
            r.transform.localPosition = p; r.transform.localScale = new Vector3(size.x, size.y, 1f); r.transform.localRotation = Quaternion.Euler(0f, 0f, angle); r.transform.SetParent(parent, true); return r;
        }
        Color violet = new Color(.50f, .40f, 1f), lilac = new Color(.74f, .60f, 1f), blue = new Color(.34f, .44f, 1f);

        // light painted on the figure and the ravens: the same meshes once more, added on top of their own layer
        var lit = new List<(Renderer r, string track)>();
        foreach (var s in skins.ToArray())
        {
            string n = s.name.Substring(8); int q = s.sharedMaterial.renderQueue + 1; bool raven = n.Length == 1;
            if (!raven && !new[] { "hair", "head", "body", "armR", "armL" }.Contains(n)) continue;
            var g = new GameObject("light_" + n) { layer = 8 }; g.transform.SetParent(pivot, false); g.transform.SetPositionAndRotation(s.transform.position, s.transform.rotation); g.transform.localScale = s.transform.localScale;
            var c = g.AddComponent<SkinnedMeshRenderer>(); c.sharedMesh = s.sharedMesh; c.bones = s.bones; c.rootBone = s.rootBone; c.localBounds = s.localBounds; c.updateWhenOffscreen = true; c.quality = SkinQuality.Bone4;
            float k = raven ? (n == "H" ? .60f : .85f) : n.StartsWith("arm") ? .62f : 1.15f;
            c.sharedMaterial = Fx("Yen_light_" + n, "VFX/Common/AdditiveAlpha", Dir + "/Textures/YenneferIllusion_Light.png", new Color(k, k, k), q, 1f); Plain(c); renderers.Add(c);
            lit.Add((c, raven ? "raven" + n : n == "armR" ? "handR" : n == "armL" ? "handL" : "yen"));
        }

        Transform hr = bone["palmR"], hl = bone["palmL"];
        var glows = new List<(Renderer r, string track, float k)>
        {
            (Glow("glow_back", pivot, Px(560, 640, 6f), new Vector2(13f, 15f), 0f, "glow", violet * .20f, 2903), "back", 1f),
            (Glow("glow_burst", pivot, Px(550, 760, 1.6f), new Vector2(12f, 13f), 0f, "glow", violet * .42f, 2978), "flash", 1f),
            (Glow("rays_burst", pivot, Px(550, 740, 1.7f), new Vector2(15f, 15f), 12f, "rays", violet * .20f, 2977), "flash", 1f),
            (Glow("glow_handR", hr, Px(762, 185, .2f), new Vector2(5.2f, 5.2f), 0f, "glow", violet * .28f, 2979), "handR", 1f),
            (Glow("core_handR", hr, Px(752, 178, .1f), new Vector2(1.7f, 1.7f), 0f, "glow", lilac * .20f, 2989), "handR", 1f),
            (Glow("glow_handL", hl, Px(190, 1215, .6f), new Vector2(4.4f, 4.4f), 0f, "glow", violet * .30f, 2979), "handL", 1f),
            (Glow("core_handL", hl, Px(182, 1218, .5f), new Vector2(1.4f, 1.4f), 0f, "glow", lilac * .22f, 2979), "handL", 1f),
            // split light, where the painting has it
            (Glow("prism_R1", hr, Px(824, 78, -.4f), new Vector2(1.25f, 1.55f), -26f, "prism", Color.white * .72f, 2988), "prism0", 1f),
            (Glow("prism_R2", hr, Px(698, 306, -.4f), new Vector2(1.45f, 1.85f), -30f, "prism", Color.white * .72f, 2988), "prism1", 1f),
            (Glow("prism_L1", hl, Px(116, 1162, .3f), new Vector2(1.0f, 1.15f), 40f, "prism", Color.white * .66f, 2979), "prism2", 1f),
            (Glow("prism_L2", hl, Px(238, 1290, .3f), new Vector2(1.15f, 1.35f), 42f, "prism", Color.white * .66f, 2979), "prism3", 1f),
        };

        // mist that keeps moving behind and between them
        ParticleSystem Mist(string n, Vector3 p, Vector3 box, Color c, int queue, int max, float rate, Vector2 size, float vx)
        {
            var f = Sys(pivot, n, p, Fx("Yen_" + n, "VFX/Common/AdditiveAlpha", Tex + "fog.png", c, queue, 1.5f), max, new Vector2(9f, 13f), size, .9f, 2, 2);
            Rate(f, rate); Box(f, box); Vel(f, new Vector2(vx, vx * .5f), new Vector2(-.05f, .16f), Vector2.zero); Fade(f, .35f, .65f); Turn(f, 7f); Still(f); return f;
        }
        Mist("fx_mist_far", new Vector3(1f, 0f, 7.5f), new Vector3(15f, 17f, 1f), new Color(.20f, .30f, .48f) * .20f, 2904, 26, 2.2f, new Vector2(6f, 9.5f), -.42f);
        Mist("fx_mist_mid", new Vector3(1f, -2f, 2.8f), new Vector3(13f, 12f, .6f), new Color(.28f, .26f, .66f) * .13f, 2934, 16, 1.4f, new Vector2(5f, 8f), -.60f);
        Mist("fx_mist_low", new Vector3(1f, -6.6f, -1.6f), new Vector3(13f, 1.2f, .4f), new Color(.24f, .30f, .72f) * .20f, 3074, 12, 1.0f, new Vector2(4f, 6f), -.5f);

        // flakes of light adrift in the wind, as painted
        ParticleSystem Flakes(string n, Vector3 p, Vector3 box, Color c, int queue, int max, float rate, Vector2 size)
        {
            var f = Sys(pivot, n, p, Fx("Yen_" + n, "VFX/Common/AdditiveAlpha", Tex + "speck.png", c, queue, 1.5f), max, new Vector2(5f, 9f), size, .85f, 2, 2);
            Rate(f, rate); Box(f, box); Vel(f, new Vector2(-.75f, -.20f), new Vector2(-.05f, .40f), Vector2.zero); Fade(f, .2f, .7f); Noise(f, .35f); Turn(f, 70f); Still(f); return f;
        }
        Flakes("fx_flakes_far", new Vector3(1.4f, 0f, 4f), new Vector3(13f, 15f, 2f), lilac * .62f, 2933, 110, 14f, new Vector2(.06f, .18f));
        Flakes("fx_flakes_near", new Vector3(1.4f, 0f, 1.0f), new Vector3(12f, 14f, .6f), lilac * .75f, 2976, 50, 6.5f, new Vector2(.07f, .20f));
        Flakes("fx_flakes_front", new Vector3(2.2f, -4.6f, -1.8f), new Vector3(9f, 3.6f, .8f), lilac * .55f, 3075, 14, 1.8f, new Vector2(.07f, .16f));

        // sparks: short dashes shooting out of the hands
        ParticleSystem Sparks(string n, Vector3 p, Transform hand, int queue, float radius, Vector2 life, Vector2 speed, Vector2 size, int max, float bright)
        {
            var f = Sys(pivot, n, p, Fx("Yen_" + n, "VFX/Common/AdditiveAlpha", Tex + "spark.png", Color.Lerp(lilac, Color.white, .35f) * bright, queue, 2f), max, life, size, 1f, 1, 1, pivot);
            f.transform.SetParent(hand, true); Ball(f, radius); var m = f.main; m.startSpeed = new ParticleSystem.MinMaxCurve(speed.x, speed.y); Fade(f, .12f, .45f);
            var g = new Gradient(); g.SetKeys(new[] { new GradientColorKey(new Color(1f, .62f, .95f), 0f), new GradientColorKey(new Color(.62f, .60f, 1f), .5f), new GradientColorKey(new Color(.55f, .85f, 1f), 1f) }, new[] { new GradientAlphaKey(1f, 0f), new GradientAlphaKey(1f, 1f) }); m.startColor = new ParticleSystem.MinMaxGradient(g) { mode = ParticleSystemGradientMode.RandomColor };
            var l = f.limitVelocityOverLifetime; l.enabled = true; l.dampen = .06f; l.limit = new ParticleSystem.MinMaxCurve(speed.x * .25f);
            var r = f.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Stretch; r.lengthScale = 2.2f; r.velocityScale = .07f; return f;
        }
        var sparkR = Sparks("fx_sparks_R", Px(756, 180, -.1f), hr, 2988, .30f, new Vector2(.45f, 1.1f), new Vector2(1.2f, 3.4f), new Vector2(.035f, .075f), 60, .9f);
        var sparkL = Sparks("fx_sparks_L", Px(188, 1216, .4f), hl, 2979, .26f, new Vector2(.45f, 1.0f), new Vector2(1.0f, 2.8f), new Vector2(.03f, .065f), 40, .8f);
        var burst = Sparks("fx_burst", Px(560, 760, 1.4f), pivot, 2978, 1.2f, new Vector2(.7f, 1.6f), new Vector2(4f, 9f), new Vector2(.05f, .12f), 90, .9f);

        // the ravens are not quite real: shreds of light stream off them
        void Wisp(string b, float rate, int queue, Vector2 size, float bright, float radius)
        {
            var f = Sys(pivot, "fx_wisp_" + b, Vector3.zero, Fx("Yen_wisp_" + b, "VFX/Common/AdditiveAlpha", Tex + "wisp.png", violet * bright, queue, 1.5f), 24, new Vector2(1.6f, 3.0f), size, .9f, 2, 2, pivot);
            f.transform.position = bone[b + "_b"].position; f.transform.SetParent(bone[b + "_b"], true); f.transform.localScale = Vector3.one;
            Rate(f, rate); Ball(f, radius); Vel(f, new Vector2(.5f, 1.4f), new Vector2(-.2f, .45f), Vector2.zero); Fade(f, .3f, .5f); Turn(f, 40f); Still(f); Grow(f, .6f, 1.3f);
        }
        Wisp("A", 4f, 2932, new Vector2(1.4f, 2.6f), .40f, 1.0f); Wisp("C", 3f, 2942, new Vector2(1.2f, 2.2f), .36f, .9f); Wisp("E", 3.5f, 2952, new Vector2(1.1f, 2.0f), .36f, .8f); Wisp("F", 3f, 2962, new Vector2(1.1f, 2.0f), .36f, .8f); Wisp("H", 4f, 3082, new Vector2(1.3f, 2.4f), .36f, .9f);

        // ---------------------------------------------------------------- timing of the light (YenneferIllusion_tracks.txt follows her hands and the ravens' take-off)
        string P(Component c) => AnimationUtility.CalculateTransformPath(c.transform, pivot);
        const string rateProp = "EmissionModule.rateOverTime.scalar";
        var fxIntro = new AnimationClip { name = "YenFxIntro", frameRate = 30 };
        var fxLoop = new AnimationClip { name = "YenFxLoop", frameRate = 30 };
        (float, float)[] Read(string l) => l.Split(' ').Select((v, i) => (i * .1f, float.Parse(v, inv))).ToArray();
        var tracks = File.ReadAllLines(Path.Combine(Application.dataPath, "..", Dir, "YenneferIllusion_tracks.txt")).Where(l => l.Length > 0).Select(l => l.Split('|')).ToDictionary(l => l[0], l => (intro: Read(l[1]), loop: Read(l[2])));
        if (tracks.Values.Any(q => Mathf.Abs(q.intro.Last().Item1 - Intro) > .01f || Mathf.Abs(q.loop.Last().Item1 - Loop) > .01f)) throw new InvalidDataException("Light tracks do not fit the clips");
        void Track(Component c, Type t, string prop, (float, float)[] intro, (float, float)[] loop, float k)
        {
            AnimationUtility.SetEditorCurve(fxIntro, EditorCurveBinding.FloatCurve(P(c), t, prop), Line(intro.Select(q => (q.Item1, q.Item2 * k)).ToArray()));
            AnimationUtility.SetEditorCurve(fxLoop, EditorCurveBinding.FloatCurve(P(c), t, prop), Line(loop.Select(q => (q.Item1, q.Item2 * k)).ToArray()));
        }
        void Shine(Renderer r, string track)
        {
            var c = r.sharedMaterial.GetColor("_TintColor"); var q = tracks[track]; var one = new[] { (0f, 1f), (Intro, 1f) }; var all = new[] { (0f, 1f), (Loop, 1f) };
            Track(r, r.GetType(), "material._TintColor.a", one, all, 1f);   // all four channels, or the missing one plays as 0
            Track(r, r.GetType(), "material._TintColor.r", q.intro, q.loop, c.r); Track(r, r.GetType(), "material._TintColor.g", q.intro, q.loop, c.g); Track(r, r.GetType(), "material._TintColor.b", q.intro, q.loop, c.b);
        }
        foreach (var l in lit) Shine(l.r, l.track);
        foreach (var g in glows) Shine(g.r, g.track);
        foreach (var (p, n) in new[] { (sparkR, "sparkR"), (sparkL, "sparkL"), (burst, "burst") }) Track(p, typeof(ParticleSystem), rateProp, tracks[n].intro, tracks[n].loop, 1f);
        var set = AnimationUtility.GetAnimationClipSettings(fxLoop); set.loopTime = true; AnimationUtility.SetAnimationClipSettings(fxLoop, set);
        fxIntro = Save(fxIntro, Dir + "/Animations/YenFxIntro.anim"); fxLoop = Save(fxLoop, Dir + "/Animations/YenFxLoop.anim");

        pivotAnim.runtimeAnimatorController = Machine("YenFx", fxIntro, fxLoop);
        var modelAnim = model.GetComponent<Animator>(); if (modelAnim == null) modelAnim = model.AddComponent<Animator>();
        modelAnim.avatar = AssetDatabase.LoadAllAssetsAtPath(Fbx).OfType<Avatar>().First();
        modelAnim.runtimeAnimatorController = Machine("YenModel", introClip, loopClip);
        modelAnim.cullingMode = AnimatorCullingMode.AlwaysAnimate; modelAnim.applyRootMotion = false;
        foreach (var t in model.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = 8;

        // ---------------------------------------------------------------- what the game reads
        var painted = Enumerable.Range(0, skins.Count).ToArray();
        handler.PremiumTextureAssigments = painted.Select(i => new CardAppearanceMaterialAssigments { Renderers = new Renderer[] { skins[i] }, MaterialIndex = new[] { 0 }, Material = mats[i], Assigments = new[] { "_MainTex" } }).ToArray();
        var so = new SerializedObject(handler);
        var ca = so.FindProperty("CardAppearance"); if (ca != null) ca.objectReferenceValue = appearance;
        for (int i = 0; i < painted.Length; i++) { var el = so.FindProperty($"PremiumTextureAssigments.Array.data[{i}].m_CardAppearance"); if (el != null) el.objectReferenceValue = appearance; }
        so.ApplyModifiedPropertiesWithoutUndo();
        so = new SerializedObject(appearance);
        Fill(so, "m_AllRenderers", skins.Cast<UnityEngine.Object>().Concat(renderers)); Fill(so, "m_AllAnimators", new UnityEngine.Object[] { modelAnim, pivotAnim });
        Fill(so, "m_AllParticles", particles); Fill(so, "m_ActiveComponents", new UnityEngine.Object[] { cam });
        so.ApplyModifiedPropertiesWithoutUndo();

        EditorSceneManager.SaveScene(scene, ScenePath);
        AssetDatabase.SaveAssets();
        return $"{ScenePath}: {skins.Count} layers, {skins.Sum(s => s.sharedMesh.vertexCount)} verts, {skins[0].bones.Length}+ bones, {particles.Count} particle systems, joint error {best:0.0000}, bone scale {bone["head"].lossyScale}";
    }

    // =================================================================== helpers
    private static void ImportTexture(string path, bool atlas)
    {
        AssetDatabase.ImportAsset(path);
        var t = (TextureImporter)AssetImporter.GetAtPath(path);
        t.maxTextureSize = 2048; t.alphaIsTransparency = false; t.mipmapEnabled = !atlas; t.wrapMode = TextureWrapMode.Clamp;
        t.textureCompression = atlas ? TextureImporterCompression.Uncompressed : TextureImporterCompression.CompressedHQ;
        t.SaveAndReimport();
    }
    private static T Save<T>(T o, string path) where T : UnityEngine.Object
    {
        var old = AssetDatabase.LoadAssetAtPath<T>(path);
        if (old == null) AssetDatabase.CreateAsset(o, path); else { EditorUtility.CopySerialized(o, old); EditorUtility.SetDirty(old); }
        AssetDatabase.SaveAssets();
        return AssetDatabase.LoadAssetAtPath<T>(path);
    }
    private static AnimatorController Machine(string name, AnimationClip intro, AnimationClip loop)
    {
        string path = Dir + "/Animations/" + name + ".controller";
        AssetDatabase.DeleteAsset(path);
        var ac = AnimatorController.CreateAnimatorControllerAtPath(path);
        var sm = ac.layers[0].stateMachine;
        var a = sm.AddState("Intro"); a.motion = intro; var b = sm.AddState("Loop"); b.motion = loop;
        var tr = a.AddTransition(b); tr.hasExitTime = true; tr.exitTime = 1f; tr.duration = 0f; tr.hasFixedDuration = true;
        sm.defaultState = a;
        return ac;
    }
    private static Material Fx(string name, string shader, string tex, Color tint, int queue, float bright = 0f)
    {
        var sh = Shader.Find(shader); var t = AssetDatabase.LoadAssetAtPath<Texture2D>(tex);
        if (sh == null || t == null) throw new FileNotFoundException(shader + " / " + tex);
        var m = new Material(sh) { name = name, renderQueue = queue };
        m.SetTexture("_MainTex", t); m.SetColor("_TintColor", new Color(tint.r, tint.g, tint.b, shader.Contains("Additive") ? 1f : tint.a)); if (bright > 0f) m.SetFloat("_Brightness", bright);
        return Save(m, Dir + "/Materials/" + name + ".mat");
    }
    private static Mesh Quad(string path)
    {
        var m = new Mesh { name = "yen_quad", vertices = new[] { new Vector3(-.5f, -.5f), new Vector3(.5f, -.5f), new Vector3(-.5f, .5f), new Vector3(.5f, .5f) }, uv = new[] { Vector2.zero, Vector2.right, Vector2.up, Vector2.one }, colors = Enumerable.Repeat(Color.white, 4).ToArray(), triangles = new[] { 0, 2, 1, 2, 3, 1 } };
        m.RecalculateBounds(); return Save(m, path);
    }
    private static void Plain(Renderer r)
    {
        r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false;
        r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off;
    }
    private static Renderer Card(Transform bone, string name, Vector3 offset, float size, Mesh quad, Material mat, Transform pivot)
    {
        var g = new GameObject(name) { layer = 8 };
        g.transform.position = bone.position + offset; g.transform.localScale = new Vector3(size, size, 1f);
        g.transform.SetParent(bone, true);
        g.AddComponent<MeshFilter>().sharedMesh = quad; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; Plain(r); renderers.Add(r); return r;
    }
    private static ParticleSystem Sys(Transform parent, string name, Vector3 pos, Material mat, int max, Vector2 life, Vector2 size, float alpha, int tx, int ty, Transform space = null)
    {
        var g = new GameObject(name) { layer = 8 }; g.transform.SetParent(parent, false); g.transform.localPosition = pos;
        var p = g.AddComponent<ParticleSystem>(); var m = p.main;
        m.loop = true; m.prewarm = space == null; m.duration = 12f; m.maxParticles = max; m.startSpeed = 0f; m.scalingMode = ParticleSystemScalingMode.Shape;
        m.startLifetime = new ParticleSystem.MinMaxCurve(life.x, life.y); m.startSize = new ParticleSystem.MinMaxCurve(size.x, size.y); m.startRotation = new ParticleSystem.MinMaxCurve(-3.14f, 3.14f);
        m.startColor = new ParticleSystem.MinMaxGradient(new Color(1, 1, 1, alpha * .6f), new Color(1, 1, 1, alpha));
        if (space != null) { m.simulationSpace = ParticleSystemSimulationSpace.Custom; m.customSimulationSpace = space; }
        if (tx * ty > 1) { var s = p.textureSheetAnimation; s.enabled = true; s.numTilesX = tx; s.numTilesY = ty; s.startFrame = new ParticleSystem.MinMaxCurve(0f, .999f); s.frameOverTime = new ParticleSystem.MinMaxCurve(0f); }
        var r = g.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = mat; Plain(r); renderers.Add(r); particles.Add(p); return p;
    }
    private static void At(ParticleSystem p, Transform pivot, Vector3 world) { p.transform.position = world; p.transform.rotation = pivot.rotation; }
    private static void Rate(ParticleSystem p, float r) { var e = p.emission; e.rateOverTime = r; }
    private static void Box(ParticleSystem p, Vector3 s) { var h = p.shape; h.shapeType = ParticleSystemShapeType.Box; h.scale = s; }
    private static void Ball(ParticleSystem p, float r) { var h = p.shape; h.shapeType = ParticleSystemShapeType.Sphere; h.radius = r; }
    private static void Vel(ParticleSystem p, Vector2 x, Vector2 y, Vector2 z)
    {
        var v = p.velocityOverLifetime; v.enabled = true; v.space = ParticleSystemSimulationSpace.Local; // all three axes must use the same curve mode
        v.x = new ParticleSystem.MinMaxCurve(x.x, x.y); v.y = new ParticleSystem.MinMaxCurve(y.x, y.y); v.z = new ParticleSystem.MinMaxCurve(z.x, z.y);
    }
    private static void Fade(ParticleSystem p, float a, float b)
    {
        var g = new Gradient(); g.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, a), new GradientAlphaKey(1, b), new GradientAlphaKey(0, 1) });
        var c = p.colorOverLifetime; c.enabled = true; c.color = g;
    }
    private static void Grow(ParticleSystem p, float a, float b) { var s = p.sizeOverLifetime; s.enabled = true; s.size = new ParticleSystem.MinMaxCurve(1f, new AnimationCurve(new Keyframe(0, a, 0, (b - a) * 1.8f), new Keyframe(1, b, 0, 0))); }
    private static void Turn(ParticleSystem p, float deg) { var r = p.rotationOverLifetime; r.enabled = true; r.z = new ParticleSystem.MinMaxCurve(-deg * Mathf.Deg2Rad, deg * Mathf.Deg2Rad); }
    private static void Flip(ParticleSystem p, float cycles) { var s = p.textureSheetAnimation; s.frameOverTime = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.Linear(0, 0, 1, cycles)); }
    private static void Still(ParticleSystem p) { var s = p.textureSheetAnimation; s.frameOverTime = new ParticleSystem.MinMaxCurve(0f); }
    private static void Noise(ParticleSystem p, float s) { var n = p.noise; n.enabled = true; n.strength = s; n.frequency = .35f; n.scrollSpeed = .3f; }
    private static void Tumble(ParticleSystem p)
    {
        var m = p.main; m.startRotation3D = true; m.startRotationX = new ParticleSystem.MinMaxCurve(-1.1f, 1.1f); m.startRotationY = new ParticleSystem.MinMaxCurve(-1.1f, 1.1f); m.startRotationZ = new ParticleSystem.MinMaxCurve(-3.14f, 3.14f);
        var r = p.rotationOverLifetime; r.enabled = true; r.separateAxes = true; r.x = new ParticleSystem.MinMaxCurve(-2.4f, 2.4f); r.y = new ParticleSystem.MinMaxCurve(-1.8f, 1.8f); r.z = new ParticleSystem.MinMaxCurve(-1.2f, 1.2f);
    }
    private static void Fall(ParticleSystem p, float g) { var m = p.main; m.gravityModifier = g; }
    private static void Size3(ParticleSystem p, float x, float y)
    {
        var m = p.main; var s = m.startSize; m.startSize3D = true;
        m.startSizeX = new ParticleSystem.MinMaxCurve(s.constantMin * x, s.constantMax * x); m.startSizeY = new ParticleSystem.MinMaxCurve(s.constantMin * y, s.constantMax * y); m.startSizeZ = new ParticleSystem.MinMaxCurve(1f, 1f); m.startRotation = new ParticleSystem.MinMaxCurve(-.12f, .12f);
    }
    private static AnimationCurve Line((float t, float v)[] k)
    {
        var c = new AnimationCurve(k.Select(q => new Keyframe(q.t, q.v)).ToArray());
        for (int i = 0; i < c.length; i++) { AnimationUtility.SetKeyLeftTangentMode(c, i, AnimationUtility.TangentMode.Linear); AnimationUtility.SetKeyRightTangentMode(c, i, AnimationUtility.TangentMode.Linear); }
        return c;
    }
    private static void Fill(SerializedObject so, string prop, IEnumerable<UnityEngine.Object> list)
    {
        var a = list.ToArray(); var p = so.FindProperty(prop); p.arraySize = a.Length;
        for (int i = 0; i < a.Length; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = a[i];
    }
}
