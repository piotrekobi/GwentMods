using System.Collections.Generic;
using System.Linq;
using Unity.Collections;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>
/// Makes cards cheap to draw. An imported model ties every layer to every bone of the card, even if the layer only follows a
/// few of them, and the game then has to work through all of them for every layer, on every card, in every frame.
/// Here each layer keeps only the bones that really move it. Then the bones are packed into the animation, the way the game's own
/// cards have them, instead of being hundreds of separate objects. The card looks exactly the same.
///
/// Runs by itself when a bundle is built and when a scene is played in the editor. The scene file is not changed.
/// </summary>
public class TrimCardSkins : IProcessSceneWithReport
{
    public int callbackOrder => 0;

    public void OnProcessScene(Scene scene, BuildReport report)
    {
        int before = 0, after = 0;
        foreach (GameObject root in scene.GetRootGameObjects())
            foreach (SkinnedMeshRenderer skin in root.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                before += skin.bones.Length;
                Trim(skin);
                after += skin.bones.Length;
            }
        int objects = scene.GetRootGameObjects().Sum(root => root.GetComponentsInChildren<Transform>(true).Length);
        foreach (GameObject root in scene.GetRootGameObjects())
            foreach (Animator animator in root.GetComponentsInChildren<Animator>(true)) Pack(animator);
        int left = scene.GetRootGameObjects().Sum(root => root.GetComponentsInChildren<Transform>(true).Length);
        if (before > 0) Debug.Log($"[TrimCardSkins] {scene.name}: {before} -> {after} bone links, {objects} -> {left} objects");
    }

    /// <summary>Only for models with nothing attached to their bones: other animations find such things by their place among the bones.</summary>
    private static void Pack(Animator animator)
    {
        if (animator.avatar == null || !animator.avatar.isValid || !animator.hasTransformHierarchy) return;
        SkinnedMeshRenderer[] skins = animator.GetComponentsInChildren<SkinnedMeshRenderer>(true);
        if (skins.Length == 0) return;

        var skinObjects = new HashSet<Transform>(skins.Select(skin => skin.transform)) { animator.transform };
        bool somethingAttached = animator.GetComponentsInChildren<Component>(true)
            .Any(component => component == null || !(component is Transform) && !skinObjects.Contains(component.transform));
        if (somethingAttached) return;

        AnimatorUtility.OptimizeTransformHierarchy(animator.gameObject, new string[0]);
    }

    private static void Trim(SkinnedMeshRenderer skin)
    {
        Mesh source = skin.sharedMesh;
        Transform[] bones = skin.bones;
        if (source == null || bones.Length == 0) return;

        var perVertex = new NativeArray<byte>(source.GetBonesPerVertex(), Allocator.Temp);
        var weights = new NativeArray<BoneWeight1>(source.GetAllBoneWeights(), Allocator.Temp);
        List<int> used = weights.Where(w => w.weight > 0f).Select(w => w.boneIndex).Distinct().OrderBy(i => i).ToList();
        if (used.Count == 0 || used.Count == bones.Length) return;

        var newIndex = new Dictionary<int, int>();
        for (int i = 0; i < used.Count; i++) newIndex[used[i]] = i;
        for (int i = 0; i < weights.Length; i++)
        {
            BoneWeight1 w = weights[i];
            w.boneIndex = newIndex.TryGetValue(w.boneIndex, out int index) ? index : 0; // only weights of zero are not in the list
            weights[i] = w;
        }

        Bounds bounds = skin.localBounds;
        Matrix4x4[] bindposes = source.bindposes;
        Mesh mesh = Object.Instantiate(source);
        mesh.name = source.name;
        mesh.bindposes = used.Select(i => bindposes[i]).ToArray();
        mesh.SetBoneWeights(perVertex, weights);

        var data = new SerializedObject(mesh);
        data.FindProperty("m_IsReadable").boolValue = source.isReadable;
        SerializedProperty names = data.FindProperty("m_BoneNameHashes"); // how a packed model finds its bones
        if (names != null && names.arraySize == bones.Length)
        {
            long[] hashes = used.Select(i => names.GetArrayElementAtIndex(i).longValue).ToArray();
            names.arraySize = hashes.Length;
            for (int i = 0; i < hashes.Length; i++) names.GetArrayElementAtIndex(i).longValue = hashes[i];
        }
        else Debug.LogWarning($"[TrimCardSkins] {source.name}: no bone names");
        data.ApplyModifiedPropertiesWithoutUndo();

        skin.sharedMesh = mesh;
        skin.bones = used.Select(i => bones[i]).ToArray();
        skin.localBounds = bounds;
    }
}
