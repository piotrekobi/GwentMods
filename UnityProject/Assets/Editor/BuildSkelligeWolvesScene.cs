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
/// Generates the Skellige Wolves (ArtId 4133) premium scene from SkelligeWolves.fbx.
///
///   41330100 (CameraValuesChanger, CardAppearance, PremiumCardsMeshMaterialHandler)
///   └── Pivot y=-2 (Animator: WolvesFxIntro/WolvesFxLoop, RotationObjectController)
///       ├── Stage (camera shake)
///       │   ├── Wolves_Model (FBX; Animator: WolvesIntro -> WolvesLoop, 18 skinned layers, two atlases)
///       │   ├── ground_ridge, ground_slope, ground_near (tiling textures, moved by a whole number of tiles per loop)
///       │   └── fx_* dust, stones, breath, spit; eye_* glows on the head bones
///       └── sky
///
/// Both animators use the same lengths (1.8 s intro, 8 s loop) and cut without a blend,
/// because the last intro frame is identical to the first loop frame.
/// The FBX, atlases, skeleton, ground and timing are made outside Unity, in Blender.
/// </summary>
public static class BuildSkelligeWolvesScene
{
    private const string Dir = "Assets/Cards/4133_native";
    private const string Fbx = Dir + "/SkelligeWolves.fbx";
    private const string Atlas = Dir + "/Textures/SkelligeWolves_Atlas.png";
    private const string Rear = Dir + "/Textures/SkelligeWolves_Rear.png";
    private const string ScenePath = Dir + "/4133.unity";
    private const string PreviewShaderGuid = "d20fdbed1dcf2bc4b96946044cb8443e"; // GwentStandard stand-in, swapped for the game's own at build
    private const float Intro = 1.8f, Loop = 8f;

    private static readonly List<Renderer> renderers = new List<Renderer>();
    private static readonly List<ParticleSystem> particles = new List<ParticleSystem>();

    [MenuItem("Premium Cards/Make Again/Create Skellige Wolves Scene")]
    public static void CreateFromMenu() { EditorUtility.DisplayDialog("Skellige Wolves", Create(), "OK"); }

    public static string Create()
    {
        renderers.Clear(); particles.Clear();
        foreach (var d in new[] { "Materials", "Animations", "Meshes" })
            if (!AssetDatabase.IsValidFolder(Dir + "/" + d)) AssetDatabase.CreateFolder(Dir, d);

        ImportTexture(Atlas, true); ImportTexture(Rear, false);
        foreach (var t in new[] { "wolves_ridge", "wolves_slope", "wolves_near", "wolves_sky", "wolves_dust", "wolves_stone", "wolves_glow", "wolves_drop", "wolves_fog" }) ImportTexture(Dir + "/Textures/" + t + ".png", false);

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
            bool loop = c.name.Contains("WolvesLoop");
            c.name = loop ? "WolvesLoop" : "WolvesIntro";
            c.firstFrame = 0; c.lastFrame = loop ? 240 : 54;
            c.loopTime = loop; c.loopPose = false;
        }
        imp.clipAnimations = clips;
        imp.SaveAndReimport();

        AnimationClip introClip = null, loopClip = null;
        foreach (var c in AssetDatabase.LoadAllAssetsAtPath(Fbx).OfType<AnimationClip>())
            if (c.name == "WolvesIntro") introClip = c; else if (c.name == "WolvesLoop") loopClip = c;
        if (introClip == null || loopClip == null) throw new InvalidDataException("WolvesIntro/WolvesLoop missing in FBX");
        if (Mathf.Abs(loopClip.length - Loop) > .02f || Mathf.Abs(introClip.length - Intro) > .02f)
            throw new InvalidDataException($"Unexpected clip lengths: intro {introClip.length}, loop {loopClip.length}");

        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var root = new GameObject("41330100") { layer = 8 };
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
        model.name = "Wolves_Model";
        var stage = new GameObject("Stage") { layer = 8 }.transform; stage.SetParent(pivot, false);
        model.transform.SetParent(stage, false);
        var bone = model.GetComponentsInChildren<Transform>(true).GroupBy(t => t.name).ToDictionary(g => g.Key, g => g.First());
        // Unity stores the first frame of the first clip as the default pose, so put every joint back where the painting has it.
        // Rest rotations and scales are identical for all bones; the file is ordered parents first.
        var inv = System.Globalization.CultureInfo.InvariantCulture;
        var rest = File.ReadAllLines(Path.Combine(Application.dataPath, "..", Dir, "SkelligeWolves_rest.txt")).Where(l => l.Length > 0).Select(l => l.Split(' '))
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
        if (skins.Count != 18) throw new InvalidDataException("Expected 18 layers, got " + skins.Count);
        var mats = new List<Material>(); var fronts = new List<bool>();
        for (int i = 0; i < skins.Count; i++)
        {
            var m = new Material(shader) { name = "Wolves_" + skins[i].name.Substring(5) };
            m.SetFloat("_Mode", 3f); m.SetFloat("_SrcBlend", 1f); m.SetFloat("_DstBlend", 10f); m.SetFloat("_ZWrite", 0f);
            m.SetFloat("_Cull", 0f); m.SetFloat("_Glossiness", 0f); m.SetFloat("_Metallic", 0f);
            m.EnableKeyword("_ALPHAPREMULTIPLY_ON");
            m.renderQueue = 2900 + i * 10;
            bool front = new[] { "w1", "w4", "w6" }.Contains(skins[i].name.Substring(8, 2)); fronts.Add(front);
            if (!front) m.SetTexture("_MainTex", AssetDatabase.LoadAssetAtPath<Texture2D>(Rear)); // the front wolves use the texture the mod assigns
            mats.Add(Save(m, Dir + "/Materials/" + m.name + ".mat"));
            var s = skins[i];
            s.sharedMaterial = mats[i]; s.updateWhenOffscreen = true; s.quality = SkinQuality.Bone4;
            Plain(s);
        }

        // ---------------------------------------------------------------- the world that rushes past
        const string Tex = Dir + "/Textures/wolves_";
        const string Blend = "VFX/Common/AlphaBlended", Add = "VFX/Common/AdditiveAlpha";
        var quad = Quad(Dir + "/Meshes/wolves_quad.asset");
        Color Half(float r, float g, float b, float a) => new Color(r * .5f, g * .5f, b * .5f, a); // AlphaBlended doubles the tint
        Vector3 Px(float x, float y, float z) { float k = 29.87103f / 1424f * 2f * Mathf.Tan(12.5f * Mathf.Deg2Rad) * 1.014f * (29.87103f + z) / 29.87103f; return new Vector3((x - 496f) * k, -(y - 714f) * k, z); } // painting pixel -> pivot space
        Renderer Sheet(string n, Transform parent, float[] v, Material m)
        {
            var me = new Mesh { name = "wolves_" + n, vertices = Enumerable.Range(0, 4).Select(i => new Vector3(v[i * 5], v[i * 5 + 1], v[i * 5 + 2])).ToArray(), uv = Enumerable.Range(0, 4).Select(i => new Vector2(v[i * 5 + 3], v[i * 5 + 4])).ToArray(), colors = Enumerable.Repeat(Color.white, 4).ToArray(), triangles = new[] { 0, 2, 1, 0, 3, 2 } };
            me.RecalculateBounds(); me = Save(me, Dir + "/Meshes/wolves_" + n + ".asset");
            var g = new GameObject(n) { layer = 8 }; g.transform.SetParent(parent, false); g.AddComponent<MeshFilter>().sharedMesh = me; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = m; Plain(r); renderers.Add(r); return r;
        }
        var sheets = File.ReadAllLines(Path.Combine(Application.dataPath, "..", Dir, "SkelligeWolves_ground.txt")).Where(l => l.Length > 0).Select(l => l.Split('|')).ToDictionary(l => l[0], l => (tiles: float.Parse(l[1], inv), v: l[2].Split(' ').Select(q => float.Parse(q, inv)).ToArray()));
        var sky = Sheet("sky", pivot, sheets["sky"].v, Fx("Wolves_sky", Blend, Tex + "sky.png", Half(1, 1, 1, 1), 2870));
        var ground = new List<(Renderer r, float tiles)>();
        foreach (var (n, q) in new[] { ("ridge", 2880), ("slope", 2888), ("near", 3090) }) ground.Add((Sheet("ground_" + n, stage, sheets[n].v, Fx("Wolves_" + n, Blend, Tex + n + ".png", Half(1, 1, 1, 1), q)), sheets[n].tiles));

        // ---------------------------------------------------------------- what they kick up. Everything loose is left behind: up the slope, to the right
        ParticleSystem Puffs(string n, Transform on, Vector3 p, float radius, Color c0, Color c1, float alpha, int queue, int max, Vector2 life, Vector2 size, Vector2 vx, Vector2 vy)
        {
            var f = Sys(stage, n, p, Fx("Wolves_" + n, Blend, Tex + "dust.png", Half(1, 1, 1, 1), queue), max, life, size, 1f, 2, 2, stage);
            if (on != null) f.transform.SetParent(on, true);
            Ball(f, radius); Vel(f, vx, vy, Vector2.zero); Fade(f, .16f, .35f); Turn(f, 30f); Still(f); Grow(f, .45f, 1.5f);
            var m = f.main; m.startColor = new ParticleSystem.MinMaxGradient(new Color(c0.r, c0.g, c0.b, alpha * .6f), new Color(c1.r, c1.g, c1.b, alpha)); return f;
        }
        Color cold = new Color(.27f, .36f, .36f), pale = new Color(.52f, .58f, .50f), warm = new Color(.86f, .70f, .42f), dark = new Color(.16f, .20f, .20f);
        // haze that hangs in the air between the wolves
        void Haze(string n, Vector3 p, Vector3 box, Color c, float alpha, int queue, int max, float rate, Vector2 size, Vector2 vx, Vector2 vy)
        {
            var f = Sys(stage, n, p, Fx("Wolves_" + n, Blend, Tex + "fog.png", Half(c.r, c.g, c.b, 1f), queue), max, new Vector2(1.6f, 2.6f), size, alpha, 2, 2);
            Rate(f, rate); Box(f, box); { var h = f.shape; h.rotation = new Vector3(0f, 0f, 31f); } Vel(f, vx, vy, Vector2.zero); Fade(f, .35f, .6f); Turn(f, 12f); Still(f);
        }
        Haze("fx_haze_far", Px(420, 1290, 7f), new Vector3(18f, 1.6f, 1f), new Color(.80f, .66f, .42f), .34f, 2889, 26, 11f, new Vector2(4f, 7f), new Vector2(3f, 5.5f), new Vector2(1.7f, 3.1f));
        Haze("fx_haze_mid", Px(560, 1330, 2.2f), new Vector3(15f, 1.4f, .5f), new Color(.36f, .47f, .44f), .20f, 2945, 22, 9f, new Vector2(3f, 5.5f), new Vector2(3.5f, 6.5f), new Vector2(2f, 3.6f));

        var dust = new List<(ParticleSystem p, string track, float k)>
        {
            (Puffs("fx_dust_w2", bone["w2_body"], Px(900, 900, 2.4f), 1.3f, cold, pale, .46f, 2925, 110, new Vector2(.7f, 1.2f), new Vector2(1.6f, 3.0f), new Vector2(3f, 7f), new Vector2(1.6f, 4.4f)), "step_w2", 46f),
            (Puffs("fx_dust_w4", bone["w4_body"], Px(860, 1010, 1.6f), 1.2f, cold, pale, .50f, 2968, 110, new Vector2(.7f, 1.2f), new Vector2(1.5f, 2.8f), new Vector2(3f, 7f), new Vector2(1.6f, 4.4f)), "step_w4", 60f),
            (Puffs("fx_dust_w7", bone["w7_body"], Px(210, 1480, 1.1f), .55f, pale, warm, .62f, 2976, 110, new Vector2(.55f, 1.1f), new Vector2(1.0f, 2.2f), new Vector2(2.5f, 7f), new Vector2(1.6f, 4.8f)), "step_w7", 80f),
            (Puffs("fx_dust_w7h", bone["w7_hip"], Px(740, 1260, 1.3f), .8f, cold, pale, .55f, 2976, 110, new Vector2(.55f, 1.1f), new Vector2(1.1f, 2.4f), new Vector2(3f, 7f), new Vector2(1.6f, 5f)), "step_w7", 64f),
            (Puffs("fx_dust_w6", bone["w6_chest"], Px(420, 1480, .2f), .6f, cold, pale, .62f, 3012, 110, new Vector2(.5f, 1.0f), new Vector2(.9f, 2.1f), new Vector2(2.5f, 7f), new Vector2(1.4f, 4.6f)), "step_w6", 80f),
            (Puffs("fx_dust_w6h", bone["w6_hip"], Px(900, 1240, .3f), .8f, dark, cold, .60f, 3012, 110, new Vector2(.5f, 1.1f), new Vector2(1.1f, 2.4f), new Vector2(3f, 7f), new Vector2(1.6f, 5f)), "step_w6", 74f),
            (Puffs("fx_dust_w1", bone["w1_body"], Px(900, 1240, -1.6f), .7f, cold, pale, .58f, 3078, 110, new Vector2(.5f, 1.0f), new Vector2(1.0f, 2.3f), new Vector2(1.5f, 6.5f), new Vector2(1.2f, 4.4f)), "step_w1", 66f),
            (Puffs("fx_dust_slam", null, Px(660, 1340, -1.7f), 2.4f, cold, pale, .42f, 3079, 40, new Vector2(.5f, 1.1f), new Vector2(1.4f, 3.4f), new Vector2(-5f, 8f), new Vector2(.5f, 6f)), "slam", 150f),
        };
        ParticleSystem Stones(string n, Transform on, Vector3 p, float radius, int queue, int max, Vector2 size, Vector2 vx, Vector2 vy, float gravity, float shade)
        {
            var f = Sys(stage, n, p, Fx("Wolves_" + n, Blend, Tex + "stone.png", Half(shade, shade, shade, 1f), queue), max, new Vector2(.6f, 1.25f), size, 1f, 4, 4, stage);
            if (on != null) f.transform.SetParent(on, true);
            Ball(f, radius); Vel(f, vx, vy, new Vector2(-1f, 1f)); Fade(f, .04f, .82f); Turn(f, 520f); Still(f); Fall(f, gravity); var m = f.main; m.startColor = Color.white; return f;
        }
        dust.Add((Stones("fx_stones_w7", bone["w7_body"], Px(230, 1490, 1.0f), .5f, 2977, 150, new Vector2(.05f, .29f), new Vector2(2f, 9f), new Vector2(3f, 9f), 1.5f, .95f), "step_w7", 153f));
        dust.Add((Stones("fx_stones_w6", bone["w6_chest"], Px(450, 1480, .1f), .6f, 3013, 150, new Vector2(.05f, .32f), new Vector2(2f, 9f), new Vector2(3f, 9.5f), 1.5f, .95f), "step_w6", 161f));
        dust.Add((Stones("fx_stones_w4", bone["w4_body"], Px(900, 960, 1.4f), .9f, 2969, 150, new Vector2(.05f, .29f), new Vector2(1f, 7f), new Vector2(3f, 8f), 1.4f, 1.0f), "step_w4", 187f));
        dust.Add((Stones("fx_stones_w1", bone["w1_body"], Px(930, 1230, -1.7f), .6f, 3080, 150, new Vector2(.07f, .45f), new Vector2(-1f, 7f), new Vector2(3f, 10f), 1.6f, .85f), "step_w1", 187f));
        dust.Add((Stones("fx_stones_slam", null, Px(600, 1320, -1.8f), 1.2f, 3080, 60, new Vector2(.07f, .36f), new Vector2(-4f, 7f), new Vector2(4f, 11f), 1.6f, .85f), "slam", 330f));

        // breath torn away by the speed, spit from the jaws
        void Breath(string w, Vector3 p, int queue, float bright, Vector2 size)
        {
            var f = Sys(stage, "fx_breath_" + w, p, Fx("Wolves_fx_breath_" + w, Add, Tex + "fog.png", new Color(.62f, .74f, .70f) * bright, queue, 1.5f), 24, new Vector2(.35f, .7f), size, .9f, 2, 2, stage);
            f.transform.SetParent(bone[w + "_nose"], true); Ball(f, .08f); Vel(f, new Vector2(2.4f, 5f), new Vector2(.6f, 2.2f), Vector2.zero); Fade(f, .2f, .4f); Turn(f, 60f); Still(f); Grow(f, .4f, 1.6f); dust.Add((f, "breath_" + w, 20f));
        }
        Breath("w1", Px(470, 560, -2.1f), 3056, .20f, new Vector2(.6f, 1.2f)); Breath("w4", Px(330, 700, .2f), 3024, .20f, new Vector2(.6f, 1.2f)); Breath("w6", Px(200, 1210, -.4f), 3014, .16f, new Vector2(.45f, .9f)); Breath("w5", Px(80, 835, 1.4f), 2946, .16f, new Vector2(.4f, .8f)); Breath("w2", Px(230, 390, 1.9f), 2926, .15f, new Vector2(.5f, .9f));
        void Spit(string w, Vector3 p, int queue, float k)
        {
            var f = Sys(stage, "fx_spit_" + w, p, Fx("Wolves_fx_spit_" + w, Add, Tex + "drop.png", new Color(.80f, .92f, .95f) * .50f, queue, 1.6f), 40, new Vector2(.25f, .6f), new Vector2(.03f, .10f), 1f, 1, 1, stage);
            f.transform.SetParent(bone[w + "_jaw"], true); Ball(f, .22f); Vel(f, new Vector2(-1.5f, 5f), new Vector2(-1.5f, 3f), Vector2.zero); Fade(f, .1f, .6f); Fall(f, .9f); var r = f.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Stretch; r.lengthScale = 1.1f; r.velocityScale = .022f; dust.Add((f, "spit_" + w, k));
        }
        Spit("w1", Px(505, 590, -2.0f), 3057, 60f); Spit("w4", Px(400, 740, .2f), 3025, 60f); Spit("w6", Px(215, 1235, -.4f), 3015, 45f);

        // grit racing past close to the camera
        var streak = Sys(stage, "fx_streaks", Px(300, 1150, -3f), Fx("Wolves_fx_streaks", Add, Tex + "drop.png", new Color(.80f, .74f, .56f) * .26f, 3095, 1.5f), 40, new Vector2(.35f, .6f), new Vector2(.04f, .09f), .9f, 1, 1);
        Rate(streak, 26f); Box(streak, new Vector3(16f, 7f, 1f)); Vel(streak, new Vector2(17f, 26f), new Vector2(9f, 14.5f), Vector2.zero); Fade(streak, .3f, .6f); { var r = streak.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Stretch; r.lengthScale = 1f; r.velocityScale = .022f; }

        // eyes that burn
        var glows = new List<(Renderer r, string track)>();
        void Eye(string w, float x, float y, float z, float size, float bright, int queue)
        {
            var r = Card(stage, "eye_" + w, Vector3.zero, 1f, quad, Fx("Wolves_eye_" + w, Add, Tex + "glow.png", new Color(1f, .80f, .38f) * bright, queue, 1.5f), stage);
            r.transform.localPosition = Px(x, y, z); r.transform.localScale = new Vector3(size, size, 1f); r.transform.localRotation = Quaternion.Euler(0f, 0f, 26f); r.transform.SetParent(bone[w + "_eye"], true); glows.Add((r, "eye_" + w));
        }
        Eye("w1", 560, 373, -2.0f, 1.9f, .42f, 3055); Eye("w4", 355, 563, .3f, 1.7f, .40f, 3023); Eye("w6", 218, 1083, -.2f, 1.2f, .38f, 3012); Eye("w5", 169, 746, 1.4f, 1.3f, .38f, 2947); Eye("w2", 281, 263, 2.0f, 1.3f, .36f, 2927); Eye("w3", 154, 476, 3.0f, .7f, .30f, 2901);

        // ---------------------------------------------------------------- timing (SkelligeWolves_tracks.txt: one value per frame, taken from the gallop and the bites)
        string P(Component c) => AnimationUtility.CalculateTransformPath(c.transform, pivot);
        const string rateProp = "EmissionModule.rateOverTime.scalar";
        var fxIntro = new AnimationClip { name = "WolvesFxIntro", frameRate = 30 };
        var fxLoop = new AnimationClip { name = "WolvesFxLoop", frameRate = 30 };
        (float, float)[] Read(string l) => l.Split(' ').Select((v, i) => (i / 30f, float.Parse(v, inv))).ToArray();
        var tracks = File.ReadAllLines(Path.Combine(Application.dataPath, "..", Dir, "SkelligeWolves_tracks.txt")).Where(l => l.Length > 0).Select(l => l.Split('|')).ToDictionary(l => l[0], l => (intro: Read(l[1]), loop: Read(l[2])));
        if (tracks.Values.Any(q => Mathf.Abs(q.intro.Last().Item1 - Intro) > .01f || Mathf.Abs(q.loop.Last().Item1 - Loop) > .01f)) throw new InvalidDataException("Tracks do not fit the clips");
        void Track(Component c, Type t, string prop, (float, float)[] intro, (float, float)[] loop, float k)
        {
            AnimationUtility.SetEditorCurve(fxIntro, EditorCurveBinding.FloatCurve(P(c), t, prop), Line(intro.Select(q => (q.Item1, q.Item2 * k)).ToArray()));
            AnimationUtility.SetEditorCurve(fxLoop, EditorCurveBinding.FloatCurve(P(c), t, prop), Line(loop.Select(q => (q.Item1, q.Item2 * k)).ToArray()));
        }
        (float, float)[] Flat(float len, float v) => new[] { (0f, v), (len, v) };
        foreach (var g in glows)
        {
            var c = g.r.sharedMaterial.GetColor("_TintColor"); var q = tracks[g.track];
            Track(g.r, g.r.GetType(), "material._TintColor.a", Flat(Intro, 1f), Flat(Loop, 1f), 1f);   // all four channels, or the missing one plays as 0
            Track(g.r, g.r.GetType(), "material._TintColor.r", q.intro, q.loop, c.r); Track(g.r, g.r.GetType(), "material._TintColor.g", q.intro, q.loop, c.g); Track(g.r, g.r.GetType(), "material._TintColor.b", q.intro, q.loop, c.b);
        }
        foreach (var d in dust) Track(d.p, typeof(ParticleSystem), rateProp, tracks[d.track].intro, tracks[d.track].loop, d.k);
        // the ground slides by a whole number of tiles during the loop; the intro is simply the stretch before it
        foreach (var g in ground)
        {
            Track(g.r, typeof(MeshRenderer), "material._MainTex_ST.x", Flat(Intro, 1f), Flat(Loop, 1f), 1f); Track(g.r, typeof(MeshRenderer), "material._MainTex_ST.y", Flat(Intro, 1f), Flat(Loop, 1f), 1f); Track(g.r, typeof(MeshRenderer), "material._MainTex_ST.w", Flat(Intro, 0f), Flat(Loop, 0f), 1f);
            Track(g.r, typeof(MeshRenderer), "material._MainTex_ST.z", new[] { (0f, g.tiles * Intro / Loop), (Intro, 0f) }, new[] { (0f, 0f), (Loop, -g.tiles) }, 1f);
        }
        Track(stage, typeof(Transform), "m_LocalPosition.x", tracks["shake_x"].intro, tracks["shake_x"].loop, 1f); Track(stage, typeof(Transform), "m_LocalPosition.y", tracks["shake_y"].intro, tracks["shake_y"].loop, 1f); Track(stage, typeof(Transform), "m_LocalPosition.z", Flat(Intro, 0f), Flat(Loop, 0f), 1f);
        var set = AnimationUtility.GetAnimationClipSettings(fxLoop); set.loopTime = true; AnimationUtility.SetAnimationClipSettings(fxLoop, set);
        fxIntro = Save(fxIntro, Dir + "/Animations/WolvesFxIntro.anim"); fxLoop = Save(fxLoop, Dir + "/Animations/WolvesFxLoop.anim");

        pivotAnim.runtimeAnimatorController = Machine("WolvesFx", fxIntro, fxLoop);
        var modelAnim = model.GetComponent<Animator>(); if (modelAnim == null) modelAnim = model.AddComponent<Animator>();
        modelAnim.avatar = AssetDatabase.LoadAllAssetsAtPath(Fbx).OfType<Avatar>().First();
        modelAnim.runtimeAnimatorController = Machine("WolvesModel", introClip, loopClip);
        modelAnim.cullingMode = AnimatorCullingMode.AlwaysAnimate; modelAnim.applyRootMotion = false;
        foreach (var t in model.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = 8;

        // ---------------------------------------------------------------- what the game reads
        var painted = Enumerable.Range(0, skins.Count).Where(i => fronts[i]).ToArray();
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
        return $"{ScenePath}: {skins.Count} layers, {skins.Sum(s => s.sharedMesh.vertexCount)} verts, {skins[0].bones.Length}+ bones, {particles.Count} particle systems, joint error {best:0.0000}, bone scale {bone["w1_head"].lossyScale}";
    }

    // =================================================================== helpers
    private static void ImportTexture(string path, bool atlas)
    {
        AssetDatabase.ImportAsset(path);
        var t = (TextureImporter)AssetImporter.GetAtPath(path);
        t.maxTextureSize = 4096; t.alphaIsTransparency = false; t.mipmapEnabled = !atlas; t.wrapMode = TextureWrapMode.Clamp; if (path.Contains("ridge") || path.Contains("slope") || path.Contains("near")) t.wrapModeU = TextureWrapMode.Repeat; t.npotScale = TextureImporterNPOTScale.None;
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
        var m = new Mesh { name = "wolves_quad", vertices = new[] { new Vector3(-.5f, -.5f), new Vector3(.5f, -.5f), new Vector3(-.5f, .5f), new Vector3(.5f, .5f) }, uv = new[] { Vector2.zero, Vector2.right, Vector2.up, Vector2.one }, colors = Enumerable.Repeat(Color.white, 4).ToArray(), triangles = new[] { 0, 2, 1, 2, 3, 1 } };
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
        m.loop = true; m.prewarm = space == null; m.duration = 8f; m.maxParticles = max; m.startSpeed = 0f; m.scalingMode = ParticleSystemScalingMode.Shape;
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
