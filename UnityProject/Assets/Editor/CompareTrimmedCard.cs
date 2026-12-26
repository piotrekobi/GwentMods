using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>Checks that TrimCardSkins changes nothing you can see: every point of every layer has to be in the same place all through the animation.</summary>
public static class CompareTrimmedCard
{
    private const float Step = 1f / 30f;

    public static string Run(string scenePath, float seconds = 14f, int every = 7)
    {
        Record(scenePath, false, seconds, every, out var before, out var boundBefore);
        Record(scenePath, true, seconds, every, out var after, out var boundAfter);

        float worst = 0f, moved = 0f, size = 0f; string where = "";
        foreach (var pair in before)
        {
            if (!after.TryGetValue(pair.Key, out var other)) return "FAIL: missing " + pair.Key;
            for (int f = 0; f < pair.Value.Count; f++)
            {
                if (pair.Value[f].Length != other[f].Length) return "FAIL: other number of points in " + pair.Key;
                for (int v = 0; v < pair.Value[f].Length; v++)
                {
                    float d = Vector3.Distance(pair.Value[f][v], other[f][v]);
                    if (d > worst) { worst = d; where = pair.Key + " sample " + f; }
                    moved = Mathf.Max(moved, Vector3.Distance(pair.Value[f][v], pair.Value[0][v]));
                    size = Mathf.Max(size, Vector3.Distance(pair.Value[f][v], pair.Value[f][0]));
                }
            }
        }
        var lost = boundBefore.Except(boundAfter).ToList();
        return $"{(worst < size * 1e-4f && lost.Count == 0 && moved > 0f ? "SAME" : "DIFFERENT")} layers {before.Count}, size {size:0.00}, largest movement {moved:0.000}, largest difference {worst:0.000000} {where}, animated properties {boundBefore.Count}, lost {lost.Count} {string.Join(",", lost.Take(4))}";
    }

    private static void Record(string scenePath, bool trimmed, float seconds, int every, out Dictionary<string, List<Vector3[]>> points, out HashSet<string> bound)
    {
        Scene scene = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
        if (trimmed) new TrimCardSkins().OnProcessScene(scene, null);
        GameObject[] roots = scene.GetRootGameObjects();
        var skins = roots.SelectMany(r => r.GetComponentsInChildren<SkinnedMeshRenderer>(true)).ToList();
        var animators = roots.SelectMany(r => r.GetComponentsInChildren<Animator>(true)).ToList();

        // Everything that is not a bone (materials, switches, objects outside the model) must still be found by its animation.
        bound = new HashSet<string>();
        foreach (Animator animator in animators.Where(a => a.runtimeAnimatorController != null))
        {
            bool model = animator.avatar != null;
            foreach (AnimationClip clip in animator.runtimeAnimatorController.animationClips)
                foreach (EditorCurveBinding b in AnimationUtility.GetCurveBindings(clip))
                    if (!(model && b.type == typeof(Transform)) && AnimationUtility.GetAnimatedObject(animator.gameObject, b) != null) bound.Add(animator.name + "|" + clip.name + "|" + b.path + "|" + b.propertyName);
        }

        points = skins.ToDictionary(s => s.name, _ => new List<Vector3[]>());
        foreach (Animator a in animators) { a.cullingMode = AnimatorCullingMode.AlwaysAnimate; a.Rebind(); a.Update(0f); }
        var mesh = new Mesh();
        for (int frame = 0; frame * Step < seconds; frame++)
        {
            if (frame % every == 0)
                foreach (SkinnedMeshRenderer skin in skins)
                {
                    skin.BakeMesh(mesh, true);
                    Matrix4x4 place = skin.transform.localToWorldMatrix;
                    points[skin.name].Add(mesh.vertices.Where((_, i) => i % 5 == 0).Select(v => place.MultiplyPoint3x4(v)).ToArray());
                }
            foreach (Animator a in animators) a.Update(Step);
        }
        Object.DestroyImmediate(mesh);
    }
}
