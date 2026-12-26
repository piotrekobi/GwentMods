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
/// Generates the Elven Deadeye (ArtId 1832) premium scene from ElvenDeadeye.fbx.
///
///   18320100 (CameraValuesChanger, CardAppearance, PremiumCardsMeshMaterialHandler)
///   └── Pivot y=-2 (Animator: DeadeyeFxIntro/DeadeyeFxLoop, RotationObjectController)
///       ├── Deadeye_Model (FBX; Animator: DeadeyeIntro -> DeadeyeLoop, 19 skinned layers sharing one atlas)
///       └── fx_* sunbeams, pollen, leaves
///
/// Both animators use the same lengths (2.5 s intro, 12 s loop) and cut without a blend,
/// because the last intro frame is identical to the first loop frame.
/// Intro: a paper puppet of the painting itself, following a short animation frame by frame. There is no second drawing of the archer:
/// body, sash, head, arms and bow are the painted ones from the first frame to the last, and the trunk (layer root) covers his leg.
/// The FBX, atlas and skeleton are made outside Unity, in Blender.
/// </summary>
public static class BuildElvenDeadeyeScene
{
    private const string Dir = "Assets/Cards/1832_native";
    private const string Fbx = Dir + "/ElvenDeadeye.fbx";
    private const string Atlas = Dir + "/Textures/ElvenDeadeye_Atlas.png";
    private const string ScenePath = Dir + "/1832.unity";
    private const string PreviewShaderGuid = "d20fdbed1dcf2bc4b96946044cb8443e"; // GwentStandard stand-in, swapped for the game's own at build
    private const float Intro = 2.5f, Loop = 12f;

    private static readonly List<Renderer> renderers = new List<Renderer>();
    private static readonly List<ParticleSystem> particles = new List<ParticleSystem>();

    [MenuItem("Premium Cards/Make Again/Create Elven Deadeye Scene")]
    public static void CreateFromMenu() { EditorUtility.DisplayDialog("Elven Deadeye", Create(), "OK"); }

    public static string Create()
    {
        renderers.Clear(); particles.Clear();
        foreach (var d in new[] { "Materials", "Animations", "Meshes" })
            if (!AssetDatabase.IsValidFolder(Dir + "/" + d)) AssetDatabase.CreateFolder(Dir, d);

        ImportTexture(Atlas, true);
        foreach (var t in new[] { "deadeye_mote", "deadeye_beam", "deadeye_leaves" }) ImportTexture(Dir + "/Textures/" + t + ".png", false);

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
            bool loop = c.name.Contains("DeadeyeLoop");
            c.name = loop ? "DeadeyeLoop" : "DeadeyeIntro";
            c.firstFrame = 0; c.lastFrame = loop ? 360 : 75;
            c.loopTime = loop; c.loopPose = false;
        }
        imp.clipAnimations = clips;
        imp.SaveAndReimport();

        AnimationClip introClip = null, loopClip = null;
        foreach (var c in AssetDatabase.LoadAllAssetsAtPath(Fbx).OfType<AnimationClip>())
            if (c.name == "DeadeyeIntro") introClip = c; else if (c.name == "DeadeyeLoop") loopClip = c;
        if (introClip == null || loopClip == null) throw new InvalidDataException("DeadeyeIntro/DeadeyeLoop missing in FBX");
        if (Mathf.Abs(loopClip.length - Loop) > .02f || Mathf.Abs(introClip.length - Intro) > .02f)
            throw new InvalidDataException($"Unexpected clip lengths: intro {introClip.length}, loop {loopClip.length}");

        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var root = new GameObject("18320100") { layer = 8 };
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
        model.name = "Deadeye_Model";
        model.transform.SetParent(pivot, false);
        var bone = model.GetComponentsInChildren<Transform>(true).GroupBy(t => t.name).ToDictionary(g => g.Key, g => g.First());
        // Unity stores the first frame of the first clip as the default pose, so put every joint back where the painting has it.
        // Rest rotations and scales are identical for all bones; the file is ordered parents first.
        var inv = System.Globalization.CultureInfo.InvariantCulture;
        var rest = File.ReadAllLines(Path.Combine(Application.dataPath, "..", Dir, "ElvenDeadeye_rest.txt")).Where(l => l.Length > 0).Select(l => l.Split(' '))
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
            var m = new Material(shader) { name = "Deadeye_" + skins[i].name.Substring(5) };
            m.SetFloat("_Mode", 3f); m.SetFloat("_SrcBlend", 1f); m.SetFloat("_DstBlend", 10f); m.SetFloat("_ZWrite", 0f);
            m.SetFloat("_Cull", 0f); m.SetFloat("_Glossiness", 0f); m.SetFloat("_Metallic", 0f);
            m.EnableKeyword("_ALPHAPREMULTIPLY_ON");
            m.renderQueue = 2900 + i * 10;
            mats.Add(Save(m, Dir + "/Materials/" + m.name + ".mat"));
            var s = skins[i];
            s.sharedMaterial = mats[i]; s.updateWhenOffscreen = true; s.quality = SkinQuality.Bone4;
            Plain(s);
        }

        introClip = Save(Copy(introClip), Dir + "/Animations/DeadeyeIntro.anim"); loopClip = Save(Copy(loopClip), Dir + "/Animations/DeadeyeLoop.anim");

        // ---------------------------------------------------------------- effects (positions are painting space: x right, y up, z away)
        const string Tex = Dir + "/Textures/deadeye_";
        var quad = Quad(Dir + "/Meshes/deadeye_quad.asset");
        Renderer Beam(string n, Vector3 p, Vector2 size, float angle, Color c, int queue)
        {
            var r = Card(pivot, n, Vector3.zero, 1f, quad, Fx("Deadeye_" + n, "VFX/Common/AdditiveAlpha", Tex + "beam.png", c, queue, 1.5f), pivot);
            r.transform.localPosition = p; r.transform.localScale = new Vector3(size.x, size.y, 1f); r.transform.localRotation = Quaternion.Euler(0f, 0f, angle); return r;
        }
        var warm = new Color(1f, .92f, .62f);
        var beams = new[]
        {
            Beam("beam_far_a", new Vector3(3.6f, 3.2f, 5.5f), new Vector2(6.0f, 15f), -24f, warm * .46f, 2905),
            Beam("beam_far_b", new Vector3(1.2f, 3.6f, 5.2f), new Vector2(4.2f, 14f), -20f, warm * .36f, 2906),
            Beam("beam_trunk", new Vector3(-2.6f, 2.7f, 1.2f), new Vector2(5.2f, 14f), -23f, warm * .30f, 2915),
            Beam("beam_near", new Vector3(1.0f, 2.8f, -4.2f), new Vector2(5.0f, 14f), -25f, warm * .10f, 3095),
        };
        var moteFar = Sys(pivot, "fx_pollen_far", new Vector3(1.4f, 1.0f, 2.6f), Fx("Deadeye_PollenFar", "VFX/Common/AdditiveAlpha", Tex + "mote.png", warm * .9f, 2916, 3f), 90, new Vector2(5f, 9f), new Vector2(.09f, .24f), .9f, 1, 1);
        Rate(moteFar, 12f); Box(moteFar, new Vector3(12f, 13f, 2f)); Vel(moteFar, new Vector2(-.22f, .12f), new Vector2(-.16f, .14f), Vector2.zero); Fade(moteFar, .25f, .7f); Noise(moteFar, .3f);
        var moteNear = Sys(pivot, "fx_pollen_near", new Vector3(0f, .5f, -4.4f), Fx("Deadeye_PollenNear", "VFX/Common/AdditiveAlpha", Tex + "mote.png", warm * .8f, 3096, 3f), 40, new Vector2(4f, 7f), new Vector2(.08f, .22f), .8f, 1, 1);
        Rate(moteNear, 6f); Box(moteNear, new Vector3(9f, 11f, 1.5f)); Vel(moteNear, new Vector2(-.35f, .15f), new Vector2(-.2f, .18f), Vector2.zero); Fade(moteNear, .25f, .7f); Noise(moteNear, .4f);

        ParticleSystem Leaves(string n, Vector3 p, Vector3 box, float bright, int queue, int max, Vector2 life, Vector2 size)
        {
            var f = Sys(pivot, n, p, Fx("Deadeye_" + n, "VFX/Common/AlphaBlended", Tex + "leaves.png", new Color(bright, bright, bright, .5f), queue), max, life, size, 1f, 2, 2);
            Box(f, box); Fade(f, .06f, .85f); Noise(f, .55f); Turn(f, 110f); Still(f); Tumble(f); return f;
        }
        var leafFar = Leaves("fx_leaves_far", new Vector3(2.0f, 7.6f, 2.8f), new Vector3(9f, .5f, 1f), .46f, 2917, 14, new Vector2(7f, 10f), new Vector2(.36f, .60f));
        Rate(leafFar, 1.5f); Vel(leafFar, new Vector2(-.9f, -.1f), new Vector2(-1.8f, -1.1f), Vector2.zero);
        var leafNear = Leaves("fx_leaves_near", new Vector3(1.0f, 7.0f, -4.6f), new Vector3(8f, .5f, .6f), .50f, 3092, 8, new Vector2(5f, 7f), new Vector2(.50f, .80f));
        Rate(leafNear, .6f); Vel(leafNear, new Vector2(-1.1f, -.2f), new Vector2(-2.3f, -1.6f), Vector2.zero);
        // shaken out of the branch above the archer by the leap in the intro, and by the breath of wind in the loop
        var leafShot = Leaves("fx_leaves_shot", new Vector3(.3f, 6.7f, -1.2f), new Vector3(2.6f, .4f, .6f), .50f, 3086, 20, new Vector2(3.2f, 4.6f), new Vector2(.42f, .70f));
        Rate(leafShot, 0f); Vel(leafShot, new Vector2(-1.3f, .7f), new Vector2(-2.4f, -1.2f), Vector2.zero);
        var hood = Leaves("fx_leaves_hood", bone["head"].position - pivot.position + new Vector3(-.2f, .9f, -.7f), new Vector3(1.3f, .5f, .2f), .44f, 3087, 14, new Vector2(1.6f, 2.6f), new Vector2(.26f, .42f));
        Rate(hood, 0f); Vel(hood, new Vector2(-1.4f, 1.0f), new Vector2(.1f, .9f), new Vector2(-.6f, 0f)); Fall(hood, .16f);

        // ---------------------------------------------------------------- timing of the effects
        string P(Component c) => AnimationUtility.CalculateTransformPath(c.transform, pivot);
        const string rate = "EmissionModule.rateOverTime.scalar";
        var fxIntro = new AnimationClip { name = "DeadeyeFxIntro", frameRate = 30 };
        var fxLoop = new AnimationClip { name = "DeadeyeFxLoop", frameRate = 30 };
        void Track(Component c, Type t, string prop, (float, float)[] intro, (float, float)[] loop)
        {
            AnimationUtility.SetEditorCurve(fxIntro, EditorCurveBinding.FloatCurve(P(c), t, prop), Line(intro));
            AnimationUtility.SetEditorCurve(fxLoop, EditorCurveBinding.FloatCurve(P(c), t, prop), Line(loop));
        }
        void Glow(Renderer r, (float, float)[] intro, (float, float)[] loop)
        {
            var c = r.sharedMaterial.GetColor("_TintColor");
            Track(r, typeof(MeshRenderer), "material._TintColor.a", new[] { (0f, 1f), (Intro, 1f) }, new[] { (0f, 1f), (Loop, 1f) });   // all four channels, or the missing one plays as 0
            Track(r, typeof(MeshRenderer), "material._TintColor.r", intro.Select(k => (k.Item1, k.Item2 * c.r)).ToArray(), loop.Select(k => (k.Item1, k.Item2 * c.r)).ToArray());
            Track(r, typeof(MeshRenderer), "material._TintColor.g", intro.Select(k => (k.Item1, k.Item2 * c.g)).ToArray(), loop.Select(k => (k.Item1, k.Item2 * c.g)).ToArray());
            Track(r, typeof(MeshRenderer), "material._TintColor.b", intro.Select(k => (k.Item1, k.Item2 * c.b)).ToArray(), loop.Select(k => (k.Item1, k.Item2 * c.b)).ToArray());
        }
        int last = Mathf.RoundToInt(Intro / .25f);
        for (int b = 0; b < beams.Length; b++)   // clouds and branches drift through the light; every beam closes its own cycle
        {
            float W(float t) => .72f + .20f * Mathf.Sin(2f * Mathf.PI * (t * (1 + b % 2) / Loop + b * .27f)) + .10f * Mathf.Sin(2f * Mathf.PI * (t * 3f / Loop + b * .4f));
            Glow(beams[b], Enumerable.Range(0, last + 1).Select(k => (k * .25f, W(Loop - Intro + k * .25f) * Mathf.Lerp(.5f, 1f, k / 6f))).ToArray(), Enumerable.Range(0, 25).Select(k => (k * .5f, W(k * .5f))).ToArray());
        }
        Track(leafShot, typeof(ParticleSystem), rate, new[] { (0f, 0f), (1.1f, 0f), (1.3f, 7f), (1.8f, 0f), (Intro, 0f) }, new[] { (0f, 0f), (5.7f, 0f), (6.4f, 5f), (7.4f, 4f), (8.6f, 0f), (Loop, 0f) });
        Track(hood, typeof(ParticleSystem), rate, new[] { (0f, 0f), (.9f, 0f), (1.1f, 6f), (1.5f, 0f), (Intro, 0f) }, new[] { (0f, 0f), (6.1f, 0f), (6.7f, 2.2f), (7.8f, 1.5f), (8.4f, 0f), (Loop, 0f) });
        var set = AnimationUtility.GetAnimationClipSettings(fxLoop); set.loopTime = true; AnimationUtility.SetAnimationClipSettings(fxLoop, set);
        fxIntro = Save(fxIntro, Dir + "/Animations/DeadeyeFxIntro.anim"); fxLoop = Save(fxLoop, Dir + "/Animations/DeadeyeFxLoop.anim");

        pivotAnim.runtimeAnimatorController = Machine("DeadeyeFx", fxIntro, fxLoop);
        var modelAnim = model.GetComponent<Animator>(); if (modelAnim == null) modelAnim = model.AddComponent<Animator>();
        modelAnim.avatar = AssetDatabase.LoadAllAssetsAtPath(Fbx).OfType<Avatar>().First();
        modelAnim.runtimeAnimatorController = Machine("DeadeyeModel", introClip, loopClip);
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
    private static AnimationClip Copy(AnimationClip src)
    {
        var clip = UnityEngine.Object.Instantiate(src); clip.name = src.name;
        var s = AnimationUtility.GetAnimationClipSettings(clip); s.loopTime = src.name.Contains("Loop"); AnimationUtility.SetAnimationClipSettings(clip, s);
        return clip;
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
        var m = new Mesh { name = "deadeye_quad", vertices = new[] { new Vector3(-.5f, -.5f), new Vector3(.5f, -.5f), new Vector3(-.5f, .5f), new Vector3(.5f, .5f) }, uv = new[] { Vector2.zero, Vector2.right, Vector2.up, Vector2.one }, colors = Enumerable.Repeat(Color.white, 4).ToArray(), triangles = new[] { 0, 2, 1, 2, 3, 1 } };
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
