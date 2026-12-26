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
/// Builds the premium scene of a card from Assets/Cards/&lt;id&gt;_native/card.json, card.fbx and Textures.
///
///   &lt;id&gt;0100 (CameraValuesChanger, CardAppearance, PremiumCardsMeshMaterialHandler)
///   └── Pivot y=-2 (Animator: CardFxIntro/CardFxLoop, RotationObjectController)
///       └── Stage (camera shake)
///           ├── Card_Model (FBX; Animator: CardIntro -> CardLoop; painted layers and additive light layers, back to front)
///           └── fx_* particle systems
///
/// Both animators use the same lengths and cut without a blend, because the last intro frame is identical to the first loop frame.
/// </summary>
public static class BuildKitScene
{
    [Serializable] public class LayerInfo { public string name, mode, atlas, track; public float[] tint; }
    [Serializable] public class TrackInfo { public string name; public float[] intro, loop; }
    [Serializable] public class ParticleInfo
    {
        public string name, tex, mode = "add", bone, track, shape = "box"; public int after, max = 40, tx = 1, ty = 1;
        public float[] color, pos, life, size, vx, vy, vz, box, fade, grow, stretch; public float alpha = 1f, rate = 5f, bright = 1.5f, gravity, spin, noise, angle, radius, flip; public bool world, tumble;
    }
    [Serializable] public class CardInfo { public int id, intro, loop; public float tiltX, tiltY; public string shakeX, shakeY; public string[] atlases; public TrackInfo[] tracks; public LayerInfo[] layers; public ParticleInfo[] particles; }

    private const string PreviewShaderGuid = "d20fdbed1dcf2bc4b96946044cb8443e"; // GwentStandard stand-in, swapped for the game's own at build
    private static string Dir, ScenePath;
    private static readonly List<Renderer> renderers = new List<Renderer>();
    private static readonly List<ParticleSystem> particles = new List<ParticleSystem>();

    [MenuItem("Premium Cards/Make Again/Card From CardKit...")]
    private static void CreateChosen()
    {
        string folder = EditorUtility.OpenFolderPanel("Choose the folder of the card", Path.Combine(Application.dataPath, "Cards"), "");
        if (string.IsNullOrEmpty(folder)) return;
        string name = Path.GetFileName(folder);
        if (!name.EndsWith("_native") || !File.Exists(Path.Combine(folder, "card.json"))) { EditorUtility.DisplayDialog("Premium card", "This folder has no card.json. Make the card with CardKit/make.py first.", "OK"); return; }
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        AssetDatabase.Refresh();
        Create(name.Replace("_native", ""));
    }

    public static string Create(string id)
    {
        Dir = $"Assets/Cards/{id}_native"; ScenePath = $"{Dir}/{id}.unity"; renderers.Clear(); particles.Clear();
        string Fbx = Dir + "/card.fbx", Tex = Dir + "/Textures/";
        string Disk(string f) => Path.Combine(Application.dataPath, "..", Dir, f);
        var J = JsonUtility.FromJson<CardInfo>(File.ReadAllText(Disk("card.json")));
        float Intro = J.intro / 30f, Loop = J.loop / 30f;
        foreach (var d in new[] { "Materials", "Animations", "Meshes" }) if (!AssetDatabase.IsValidFolder(Dir + "/" + d)) AssetDatabase.CreateFolder(Dir, d);
        foreach (var a in J.atlases) ImportTexture(Tex + a + ".png", a == "main");
        foreach (var t in J.particles.Select(q => q.tex).Distinct()) ImportTexture(Tex + t + ".png", false);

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
            bool loop = c.name.Contains("CardLoop");
            c.name = loop ? "CardLoop" : "CardIntro"; c.firstFrame = 0; c.lastFrame = loop ? J.loop : J.intro; c.loopTime = loop; c.loopPose = false;
        }
        imp.clipAnimations = clips;
        imp.SaveAndReimport();
        AnimationClip introClip = null, loopClip = null;
        foreach (var c in AssetDatabase.LoadAllAssetsAtPath(Fbx).OfType<AnimationClip>())
            if (c.name == "CardIntro") introClip = c; else if (c.name == "CardLoop") loopClip = c;
        bool hasIntro = J.intro > 0; // cards without an intro start straight in the loop
        if ((hasIntro && introClip == null) || loopClip == null) throw new InvalidDataException("CardIntro/CardLoop missing in FBX");
        if (Mathf.Abs(loopClip.length - Loop) > .02f || (hasIntro && Mathf.Abs(introClip.length - Intro) > .02f))
            throw new InvalidDataException($"Unexpected clip lengths: intro {(hasIntro ? introClip.length : 0f)}, loop {loopClip.length}");

        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var root = new GameObject(J.id + "0100") { layer = 8 };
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
        rot.XRotationStart = -J.tiltY; rot.XRotationEnd = J.tiltY; rot.YRotationStart = -J.tiltX; rot.YRotationEnd = J.tiltX;

        var model = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(Fbx), scene);
        model.name = "Card_Model";
        var stage = new GameObject("Stage") { layer = 8 }.transform; stage.SetParent(pivot, false);
        model.transform.SetParent(stage, false);
        var bone = model.GetComponentsInChildren<Transform>(true).GroupBy(t => t.name).ToDictionary(g => g.Key, g => g.First());
        // Unity stores the first frame of the first clip as the default pose, so put every joint back where the painting has it.
        // Rest rotations and scales are identical for all bones; the file is ordered parents first.
        var inv = System.Globalization.CultureInfo.InvariantCulture;
        var rest = File.ReadAllLines(Disk("rest.txt")).Where(l => l.Length > 0).Select(l => l.Split(' '))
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
        if (skins.Count != J.layers.Length) throw new InvalidDataException($"Expected {J.layers.Length} layers, got {skins.Count}");
        int step = Mathf.Clamp(190 / J.layers.Length, 2, 10);
        var painted = new List<int>(); var mats = new List<Material>();
        for (int i = 0; i < skins.Count; i++)
        {
            var l = J.layers[i]; var s = skins[i]; if (s.name.Substring(8) != l.name) throw new InvalidDataException(s.name + " is not " + l.name);
            Material m; string mn = "Card_" + s.name.Substring(5); int queue = 2900 + i * step;
            if (l.mode == "std")
            {
                m = new Material(shader) { name = mn };
                m.SetFloat("_Mode", 3f); m.SetFloat("_SrcBlend", 1f); m.SetFloat("_DstBlend", 10f); m.SetFloat("_ZWrite", 0f);
                m.SetFloat("_Cull", 0f); m.SetFloat("_Glossiness", 0f); m.SetFloat("_Metallic", 0f);
                m.EnableKeyword("_ALPHAPREMULTIPLY_ON"); m.renderQueue = queue;
                if (l.atlas == "main") painted.Add(i); else m.SetTexture("_MainTex", AssetDatabase.LoadAssetAtPath<Texture2D>(Tex + l.atlas + ".png")); // the main atlas is assigned by the mod
                m = Save(m, Dir + "/Materials/" + mn + ".mat");
            }
            else if (l.mode == "add") m = Fx(mn, "VFX/Common/AdditiveAlpha", Tex + l.atlas + ".png", new Color(l.tint[0], l.tint[1], l.tint[2]), queue, 1f);
            else m = Fx(mn, "VFX/Common/AlphaBlended", Tex + l.atlas + ".png", new Color(l.tint[0] * .5f, l.tint[1] * .5f, l.tint[2] * .5f, 1f), queue); // AlphaBlended doubles the tint
            mats.Add(m); s.sharedMaterial = m; s.updateWhenOffscreen = true; s.quality = SkinQuality.Bone4; Plain(s);
        }

        // ---------------------------------------------------------------- particles
        var rates = new List<(ParticleSystem p, string track, float k)>();
        foreach (var q in J.particles)
        {
            var c = new Color(q.color[0], q.color[1], q.color[2]); bool add = q.mode == "add"; int queue = 2900 + q.after * step + Mathf.Max(1, step / 2);
            var mat = Fx("Card_fx_" + q.name, add ? "VFX/Common/AdditiveAlpha" : "VFX/Common/AlphaBlended", Tex + q.tex + ".png", add ? c : new Color(c.r * .5f, c.g * .5f, c.b * .5f, 1f), queue, add ? q.bright : 0f);
            bool moving = !string.IsNullOrEmpty(q.track) || q.world;
            var f = Sys(stage, "fx_" + q.name, new Vector3(q.pos[0], q.pos[1], q.pos[2]), mat, q.max, V2(q.life), V2(q.size), q.alpha, q.tx, q.ty, Loop, moving ? stage : null);
            if (!string.IsNullOrEmpty(q.bone)) f.transform.SetParent(bone[q.bone], true);
            Rate(f, q.rate); if (q.shape == "ball") Ball(f, q.radius); else { Box(f, new Vector3(q.box[0], q.box[1], q.box[2])); var h = f.shape; h.rotation = new Vector3(0f, 0f, q.angle); }
            Vel(f, V2(q.vx), V2(q.vy), q.vz != null && q.vz.Length == 2 ? V2(q.vz) : Vector2.zero);
            var fade = q.fade != null && q.fade.Length == 2 ? q.fade : new[] { .2f, .6f }; Fade(f, fade[0], fade[1]);
            if (q.tumble) Tumble(f); else if (q.spin != 0f) Turn(f, q.spin);
            if (q.tx * q.ty > 1) { if (q.flip > 0f) Flip(f, q.flip); else Still(f); }
            if (q.gravity != 0f) Fall(f, q.gravity); if (q.noise > 0f) Noise(f, q.noise);
            if (q.grow != null && q.grow.Length == 2) Grow(f, q.grow[0], q.grow[1]);
            if (q.stretch != null && q.stretch.Length == 2) { var r = f.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Stretch; r.lengthScale = q.stretch[0]; r.velocityScale = q.stretch[1]; }
            if (!string.IsNullOrEmpty(q.track)) rates.Add((f, q.track, q.rate));
        }

        // ---------------------------------------------------------------- values over time
        string P(Component c) => AnimationUtility.CalculateTransformPath(c.transform, pivot);
        var fxIntro = new AnimationClip { name = "CardFxIntro", frameRate = 30 }; var fxLoop = new AnimationClip { name = "CardFxLoop", frameRate = 30 };
        (float, float)[] Keys(float[] v, float k) => v.Select((x, i) => (i / 30f, x * k)).ToArray();
        float[] One(int n) => Enumerable.Repeat(1f, n + 1).ToArray();
        var tracks = J.tracks.ToDictionary(q => q.name, q => (intro: q.intro, loop: q.loop)); tracks[""] = (One(J.intro), One(J.loop));
        if (tracks.Values.Any(q => q.intro.Length != J.intro + 1 || q.loop.Length != J.loop + 1)) throw new InvalidDataException("Tracks do not fit the clips");
        void Track(Component c, Type t, string prop, string track, float k)
        {
            if (hasIntro) AnimationUtility.SetEditorCurve(fxIntro, EditorCurveBinding.FloatCurve(P(c), t, prop), Line(Keys(tracks[track].intro, k)));
            AnimationUtility.SetEditorCurve(fxLoop, EditorCurveBinding.FloatCurve(P(c), t, prop), Line(Keys(tracks[track].loop, k)));
        }
        for (int i = 0; i < skins.Count; i++)
        {
            var l = J.layers[i]; if (l.mode == "std" || string.IsNullOrEmpty(l.track)) continue;
            bool add = l.mode == "add"; float h = add ? 1f : .5f; var ty = typeof(SkinnedMeshRenderer);       // all four channels, or the missing one plays as 0
            Track(skins[i], ty, "material._TintColor.a", add ? "" : l.track, 1f); Track(skins[i], ty, "material._TintColor.r", add ? l.track : "", l.tint[0] * h);
            Track(skins[i], ty, "material._TintColor.g", add ? l.track : "", l.tint[1] * h); Track(skins[i], ty, "material._TintColor.b", add ? l.track : "", l.tint[2] * h);
        }
        foreach (var d in rates) Track(d.p, typeof(ParticleSystem), "EmissionModule.rateOverTime.scalar", d.track, d.k);
        Track(stage, typeof(Transform), "m_LocalPosition.x", J.shakeX, J.shakeX == "" ? 0f : 1f); Track(stage, typeof(Transform), "m_LocalPosition.y", J.shakeY, J.shakeY == "" ? 0f : 1f); Track(stage, typeof(Transform), "m_LocalPosition.z", "", 0f);
        var set = AnimationUtility.GetAnimationClipSettings(fxLoop); set.loopTime = true; AnimationUtility.SetAnimationClipSettings(fxLoop, set);
        if (hasIntro) fxIntro = Save(fxIntro, Dir + "/Animations/CardFxIntro.anim"); else { fxIntro = null; AssetDatabase.DeleteAsset(Dir + "/Animations/CardFxIntro.anim"); } fxLoop = Save(fxLoop, Dir + "/Animations/CardFxLoop.anim");
        pivotAnim.runtimeAnimatorController = Machine("CardFx", fxIntro, fxLoop);
        var modelAnim = model.GetComponent<Animator>(); if (modelAnim == null) modelAnim = model.AddComponent<Animator>();
        modelAnim.avatar = AssetDatabase.LoadAllAssetsAtPath(Fbx).OfType<Avatar>().First();
        modelAnim.runtimeAnimatorController = Machine("CardModel", introClip, loopClip);
        modelAnim.cullingMode = AnimatorCullingMode.AlwaysAnimate; modelAnim.applyRootMotion = false;
        foreach (var t in model.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = 8;

        // ---------------------------------------------------------------- what the game reads
        handler.PremiumTextureAssigments = painted.Select(i => new CardAppearanceMaterialAssigments { Renderers = new Renderer[] { skins[i] }, MaterialIndex = new[] { 0 }, Material = mats[i], Assigments = new[] { "_MainTex" } }).ToArray();
        var so = new SerializedObject(handler);
        var ca = so.FindProperty("CardAppearance"); if (ca != null) ca.objectReferenceValue = appearance;
        for (int i = 0; i < painted.Count; i++) { var el = so.FindProperty($"PremiumTextureAssigments.Array.data[{i}].m_CardAppearance"); if (el != null) el.objectReferenceValue = appearance; }
        so.ApplyModifiedPropertiesWithoutUndo();
        so = new SerializedObject(appearance);
        Fill(so, "m_AllRenderers", skins.Cast<UnityEngine.Object>().Concat(renderers)); Fill(so, "m_AllAnimators", new UnityEngine.Object[] { modelAnim, pivotAnim });
        Fill(so, "m_AllParticles", particles); Fill(so, "m_ActiveComponents", new UnityEngine.Object[] { cam });
        so.ApplyModifiedPropertiesWithoutUndo();
        EditorSceneManager.SaveScene(scene, ScenePath); AssetDatabase.SaveAssets();
        return $"{ScenePath}: {skins.Count} layers, {skins.Sum(s => s.sharedMesh.vertexCount)} verts, {bone.Count} bones, {particles.Count} particle systems, joint error {best:0.0000}";
    }

    // =================================================================== helpers
    private static Vector2 V2(float[] a) => a != null && a.Length == 2 ? new Vector2(a[0], a[1]) : Vector2.zero;
    private static void ImportTexture(string path, bool atlas)
    {
        AssetDatabase.ImportAsset(path);
        var t = (TextureImporter)AssetImporter.GetAtPath(path);
        t.maxTextureSize = 4096; t.alphaIsTransparency = false; t.mipmapEnabled = !atlas; t.wrapMode = TextureWrapMode.Clamp; t.npotScale = TextureImporterNPOTScale.None;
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
        var b = sm.AddState("Loop"); b.motion = loop; if (intro == null) { sm.defaultState = b; return ac; }
        var a = sm.AddState("Intro"); a.motion = intro;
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
        var m = new Mesh { name = "card_quad", vertices = new[] { new Vector3(-.5f, -.5f), new Vector3(.5f, -.5f), new Vector3(-.5f, .5f), new Vector3(.5f, .5f) }, uv = new[] { Vector2.zero, Vector2.right, Vector2.up, Vector2.one }, colors = Enumerable.Repeat(Color.white, 4).ToArray(), triangles = new[] { 0, 2, 1, 2, 3, 1 } };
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
    private static ParticleSystem Sys(Transform parent, string name, Vector3 pos, Material mat, int max, Vector2 life, Vector2 size, float alpha, int tx, int ty, float loop, Transform space = null)
    {
        var g = new GameObject(name) { layer = 8 }; g.transform.SetParent(parent, false); g.transform.localPosition = pos;
        var p = g.AddComponent<ParticleSystem>(); var m = p.main;
        m.loop = true; m.prewarm = space == null; m.duration = loop; m.maxParticles = max; m.startSpeed = 0f; m.scalingMode = ParticleSystemScalingMode.Shape;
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
