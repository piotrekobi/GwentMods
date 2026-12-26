using UnityEngine;
using UnityEditor;
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;

/// <summary>
/// Binary AssetBundle patcher that rewrites shader references in custom premium
/// card bundles to point to the game's compiled shaders.
///
/// How it works:
///   1. Scans the game's shader dependency bundles (shaderlibrary, shaders) to build
///      a mapping of shader_name → (pathID, CAB_name)
///   2. Scans the dependency bundles built alongside the custom bundle to map
///      our shader pathIDs → shader names
///   3. Patches the custom bundle's material shader references to point to the
///      game's shader bundles instead of our built dependency bundles
///   4. Adds external references to the game's shader CABs
/// </summary>
public static class ShaderPatcher
{
    private const int CLASS_ID_MATERIAL = 21;
    private const int CLASS_ID_SHADER = 48;

    // =====================================================================
    // Public API
    // =====================================================================

    /// <summary>
    /// Patch a built bundle's shader references to point to the game's shaders.
    /// Returns true on success.
    /// </summary>
    public static bool PatchBundle(string bundlePath, string gwentDir)
    {
        if (!File.Exists(bundlePath))
        {
            Debug.LogError($"[ShaderPatcher] Bundle not found: {bundlePath}");
            return false;
        }

        string depsDir = Path.Combine(gwentDir, "Gwent_Data", "StreamingAssets",
            "bundledassets", "dependencies");
        if (!Directory.Exists(depsDir))
        {
            Debug.LogError($"[ShaderPatcher] Game dependencies not found: {depsDir}");
            return false;
        }

        // 1. Scan ALL game dependency bundles for shaders
        var gameShaders = new Dictionary<string, (long pathID, string cabName)>();
        string gwentStdCab = null;
        long gwentStdPid = 0;

        foreach (string path in Directory.GetFiles(depsDir))
        {
            // Skip manifest files (text, not UnityFS bundles)
            if (path.EndsWith(".manifest", StringComparison.OrdinalIgnoreCase))
                continue;

            try
            {
                ScanShaderBundle(File.ReadAllBytes(path), gameShaders, ref gwentStdCab, ref gwentStdPid);
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[ShaderPatcher] Could not scan {Path.GetFileName(path)}: {e.Message}");
            }
        }

        Debug.Log($"[ShaderPatcher] Found {gameShaders.Count} game shaders");

        // Only log shaders relevant to premium cards (skip UI/Environment/PBR/etc.)
        foreach (var kvp in gameShaders)
        {
            string sn = kvp.Key;
            if (sn.Contains("GwentStandard") || sn.Contains("Particle") ||
                sn.Contains("AlphaBlended") || sn.Contains("Additive") ||
                sn.Contains("ImageLayer") || sn.Contains("VFX") ||
                sn.Contains("Cards"))
            {
                Debug.Log($"[ShaderPatcher]   Game shader: '{sn}' in {kvp.Value.cabName}");
            }
        }

        if (gameShaders.Count == 0)
        {
            Debug.LogError("[ShaderPatcher] No shaders found in game bundles!");
            return false;
        }

        // 2. Scan our built dependency bundles
        string bundleDir = Path.GetDirectoryName(bundlePath);
        var depShaders = new Dictionary<string, (long pathID, string cabName)>();
        string dummyStdCab = null;
        long dummyStdPid = 0;

        foreach (string depName in new[] {
            "bundledassets/dependencies/shaderlibrary",
            "bundledassets/dependencies/shaders" })
        {
            string depPath = Path.Combine(bundleDir, depName);
            if (!File.Exists(depPath)) continue;
            ScanShaderBundle(File.ReadAllBytes(depPath), depShaders, ref dummyStdCab, ref dummyStdPid);
        }

        // Build reverse map: (cabName, pathID) → shaderName
        var depReverse = new Dictionary<string, string>(); // "cab|pid" → name
        foreach (var kvp in depShaders)
            depReverse[$"{kvp.Value.cabName}|{kvp.Value.pathID}"] = kvp.Key;

        // 3. Patch the custom bundle
        int patched = PatchBundleFile(bundlePath, depReverse, gameShaders,
            gwentStdCab, gwentStdPid);

        if (patched >= 0)
        {
            Debug.Log($"[ShaderPatcher] Patched {patched} material(s)");

            // 4. Clean up dependency bundles (not needed at runtime)
            CleanupDepBundles(bundleDir);
            return true;
        }

        return false;
    }

    /// <summary>
    /// Try to auto-detect Gwent installation directory.
    /// </summary>
    public static string FindGwentDir()
    {
        string saved = EditorPrefs.GetString("PremiumTemplate_GwentDir", "");
        if (!string.IsNullOrEmpty(saved) && Directory.Exists(saved))
            return saved;

        string[] candidates = {
            @"C:\GOG Galaxy\Games\Gwent",
            @"D:\GOG Galaxy\Games\Gwent",
            @"E:\GOG Galaxy\Games\Gwent",
            @"C:\Program Files (x86)\GOG Galaxy\Games\Gwent",
            @"C:\Program Files\GOG Galaxy\Games\Gwent",
        };

        foreach (string dir in candidates)
        {
            if (Directory.Exists(Path.Combine(dir, "Gwent_Data")))
                return dir;
        }

        return null;
    }

    [MenuItem("Premium Cards/Set Gwent Folder", priority = 1)]
    public static void SetGwentPath()
    {
        string current = FindGwentDir() ?? "";
        string path = EditorUtility.OpenFolderPanel("Select Gwent Installation Directory", current, "");
        if (!string.IsNullOrEmpty(path))
        {
            if (Directory.Exists(Path.Combine(path, "Gwent_Data")))
            {
                EditorPrefs.SetString("PremiumTemplate_GwentDir", path);
                EditorUtility.DisplayDialog("Success", $"Gwent path set to:\n{path}", "OK");
            }
            else
            {
                EditorUtility.DisplayDialog("Error",
                    "Invalid Gwent directory — Gwent_Data/ not found.\n\n" +
                    "Select the root Gwent folder (containing Gwent.exe).", "OK");
            }
        }
    }

    // =====================================================================
    // Bundle Scanning — finds shader names and pathIDs
    // =====================================================================

    private static void ScanShaderBundle(byte[] fileData,
        Dictionary<string, (long, string)> result,
        ref string gwentStdCab, ref long gwentStdPid)
    {
        var (data, dirs) = ReadUnityFS(fileData);

        foreach (var dir in dirs)
        {
            string cabName = NormalizeCabName(dir.name);

            if ((int)dir.offset + (int)dir.size > data.Length) continue;

            byte[] sfData = new byte[(int)dir.size];
            Buffer.BlockCopy(data, (int)dir.offset, sfData, 0, (int)dir.size);

            var sf = ParseSerializedFile(sfData);
            if (sf == null) continue;

            foreach (var obj in sf.objects)
            {
                if (obj.typeIndex >= sf.typeClassIDs.Count) continue;

                int classID = sf.typeClassIDs[obj.typeIndex];
                if (classID != CLASS_ID_SHADER) continue;

                string name = ExtractShaderName(sfData, sf.dataOffset, obj);
                if (name == null) continue;

                result[name] = (obj.pathID, cabName);

                if (name.Contains("GwentStandard") && gwentStdCab == null)
                {
                    gwentStdCab = cabName;
                    gwentStdPid = obj.pathID;
                }
            }
        }
    }

    /// <summary>
    /// Extract shader name by searching object data for length-prefixed strings
    /// that look like shader paths (e.g., "ShaderLibrary/Generic/GwentStandard").
    /// </summary>
    private static string ExtractShaderName(byte[] sfData, long dataOffset, ObjectInfo obj)
    {
        int start = (int)(dataOffset + obj.byteOffset);
        int size = (int)obj.byteSize;
        if (start + size > sfData.Length) return null;

        // Search for length-prefixed strings that look like shader names
        for (int i = start; i < start + size - 8; i++)
        {
            int strLen = ReadInt32LE(sfData, i);
            if (strLen < 3 || strLen > 200) continue;
            if (i + 4 + strLen > start + size) continue;

            // Quick check: first char should be uppercase letter or slash
            byte first = sfData[i + 4];
            if (first < 'A' || first > 'Z') continue;

            string candidate;
            try { candidate = Encoding.UTF8.GetString(sfData, i + 4, strLen); }
            catch { continue; }

            if (candidate.StartsWith("ShaderLibrary/") ||
                candidate.StartsWith("Custom/") ||
                candidate.StartsWith("VFX/") ||
                candidate.StartsWith("Hidden/") ||
                candidate.StartsWith("UI/") ||
                candidate.StartsWith("Cards/") ||
                candidate.StartsWith("Mobile/") ||
                candidate.StartsWith("Shader Forge/") ||
                candidate == "Standard")
            {
                return candidate;
            }
        }

        return null;
    }

    // =====================================================================
    // Bundle Patching
    // =====================================================================

    private static int PatchBundleFile(string bundlePath,
        Dictionary<string, string> depReverse,
        Dictionary<string, (long pathID, string cabName)> gameShaders,
        string gwentStdCab, long gwentStdPid)
    {
        byte[] fileData = File.ReadAllBytes(bundlePath);
        var (data, dirs) = ReadUnityFS(fileData);

        // Find the main SerializedFile (typically named "sharedassets0" or "CAB-...")
        int mainDirIdx = -1;
        for (int i = 0; i < dirs.Count; i++)
        {
            string dirName = dirs[i].name.ToLower();
            if (dirName.Contains("sharedassets") || dirName.StartsWith("cab-"))
            {
                mainDirIdx = i;
                break;
            }
        }
        if (mainDirIdx == -1) mainDirIdx = 0;

        var dir = dirs[mainDirIdx];
        byte[] sfData = new byte[(int)dir.size];
        Buffer.BlockCopy(data, (int)dir.offset, sfData, 0, (int)dir.size);

        var sf = ParseSerializedFile(sfData);
        if (sf == null)
        {
            Debug.LogError("[ShaderPatcher] Failed to parse SerializedFile");
            return -1;
        }

        // Cache: game CAB name → fileID in externals
        var cabToFid = new Dictionary<string, int>();
        bool externalsModified = false;
        int patched = 0;

        // Process each material
        foreach (var obj in sf.objects)
        {
            int classID = sf.typeClassIDs[obj.typeIndex];
            if (classID != CLASS_ID_MATERIAL) continue;

            string matName = ReadAlignedString(sfData, (int)(sf.dataOffset + obj.byteOffset));
            var pptr = ReadShaderPPtr(sfData, sf.dataOffset, obj);
            if (pptr == null) continue;

            int fid = pptr.Value.fileID;
            long pid = pptr.Value.pathID;

            if (fid == 0 && pid == 0)
            {
                // Null shader → GwentStandard
                if (gwentStdCab == null) continue;
                int newFid = EnsureExternal(sf, gwentStdCab, cabToFid, ref externalsModified);
                WriteShaderPPtr(sfData, sf.dataOffset, obj, newFid, gwentStdPid);
                patched++;
            }
            else if (fid > 0)
            {
                // External ref — resolve to shader name via dep bundle
                string depCab = "";
                if (fid - 1 < sf.externals.Count)
                    depCab = NormalizeCabName(ExtractCabFromPath(sf.externals[fid - 1].path));

                string key = $"{depCab}|{pid}";
                string shaderName;
                if (!depReverse.TryGetValue(key, out shaderName))
                {
                    // Try without CAB matching (fallback)
                    shaderName = null;
                    foreach (var kvp in depReverse)
                    {
                        if (kvp.Key.EndsWith($"|{pid}"))
                        {
                            shaderName = kvp.Value;
                            break;
                        }
                    }
                }

                if (shaderName != null && gameShaders.ContainsKey(shaderName))
                {
                    var game = gameShaders[shaderName];
                    int newFid = EnsureExternal(sf, game.cabName, cabToFid, ref externalsModified);
                    WriteShaderPPtr(sfData, sf.dataOffset, obj, newFid, game.pathID);
                    patched++;
                    Debug.Log($"[ShaderPatcher]   {matName}: exact match → {shaderName}");
                }
                else if (shaderName != null)
                {
                    // Try fuzzy matching — normalize names by extracting key words
                    var fuzzyMatch = FuzzyMatchShader(shaderName, gameShaders);
                    if (fuzzyMatch != null)
                    {
                        int newFid = EnsureExternal(sf, fuzzyMatch.Value.cabName, cabToFid, ref externalsModified);
                        WriteShaderPPtr(sfData, sf.dataOffset, obj, newFid, fuzzyMatch.Value.pathID);
                        patched++;
                        Debug.Log($"[ShaderPatcher]   {matName}: fuzzy match '{shaderName}' → game shader");
                    }
                    else if (gwentStdCab != null)
                    {
                        int newFid = EnsureExternal(sf, gwentStdCab, cabToFid, ref externalsModified);
                        WriteShaderPPtr(sfData, sf.dataOffset, obj, newFid, gwentStdPid);
                        patched++;
                        Debug.LogWarning($"[ShaderPatcher]   {matName}: no match for '{shaderName}', falling back to GwentStandard");
                    }
                }
                else if (gwentStdCab != null)
                {
                    int newFid = EnsureExternal(sf, gwentStdCab, cabToFid, ref externalsModified);
                    WriteShaderPPtr(sfData, sf.dataOffset, obj, newFid, gwentStdPid);
                    patched++;
                    Debug.LogWarning($"[ShaderPatcher]   {matName}: shader not found in dep bundles (fid={fid}, pid={pid}), falling back to GwentStandard");
                }
            }
        }

        if (patched == 0 && !externalsModified)
        {
            Debug.Log("[ShaderPatcher] No materials needed patching.");
            return 0;
        }

        // Reconstruct and save
        byte[] newSfData;
        if (externalsModified)
            newSfData = ReconstructSerializedFile(sf, sfData);
        else
            newSfData = sfData;

        byte[] newFileData = ReconstructUnityFS(fileData, newSfData, dirs, mainDirIdx);
        File.WriteAllBytes(bundlePath, newFileData);
        Debug.Log($"[ShaderPatcher] Bundle saved ({newFileData.Length} bytes)");

        return patched;
    }

    // =====================================================================
    // PPtr reading/writing for Materials
    // =====================================================================

    private struct PPtrValue { public int fileID; public long pathID; }

    /// <summary>
    /// Find and read the m_Shader PPtr in a Material's serialized data.
    /// Material layout: m_Name (aligned string), then m_Shader (PPtr).
    /// </summary>
    private static PPtrValue? ReadShaderPPtr(byte[] sfData, long dataOffset, ObjectInfo obj)
    {
        int start = (int)(dataOffset + obj.byteOffset);
        if (start + 16 > sfData.Length) return null;

        // Skip m_Name (length-prefixed aligned string)
        int p = start;
        int nameLen = ReadInt32LE(sfData, p);
        p += 4;
        if (nameLen < 0 || nameLen > 1000) return null;
        p += nameLen;
        p = Align4(p);

        if (p + 12 > start + obj.byteSize) return null;

        int fileID = ReadInt32LE(sfData, p);
        long pathID = ReadInt64LE(sfData, p + 4);
        return new PPtrValue { fileID = fileID, pathID = pathID };
    }

    private static void WriteShaderPPtr(byte[] sfData, long dataOffset, ObjectInfo obj,
        int fileID, long pathID)
    {
        int start = (int)(dataOffset + obj.byteOffset);
        int p = start;
        int nameLen = ReadInt32LE(sfData, p);
        p += 4 + nameLen;
        p = Align4(p);

        WriteInt32LE(sfData, p, fileID);
        WriteInt64LE(sfData, p + 4, pathID);
    }

    // =====================================================================
    // Fuzzy shader name matching
    // =====================================================================

    /// <summary>
    /// Normalizes a shader name to key words for fuzzy matching.
    /// Strips path prefixes, brackets, underscores, spaces, and lowercases.
    /// e.g. "Custom/Particle/[CustomParticles]AlphaBlendedCC_ColorControl"
    ///    → "alphablendedcccolorcontrol"
    /// </summary>
    private static string NormalizeShaderName(string name)
    {
        // Take the last path component
        int lastSlash = name.LastIndexOf('/');
        string leaf = lastSlash >= 0 ? name.Substring(lastSlash + 1) : name;

        // Strip bracket prefixes like [CustomParticles]
        int closeBracket = leaf.IndexOf(']');
        if (closeBracket >= 0)
            leaf = leaf.Substring(closeBracket + 1);

        // Remove separators and lowercase
        var sb = new StringBuilder();
        foreach (char c in leaf)
        {
            if (char.IsLetterOrDigit(c))
                sb.Append(char.ToLowerInvariant(c));
        }
        return sb.ToString();
    }

    /// <summary>
    /// Try to find a game shader that fuzzy-matches the given project shader name.
    /// </summary>
    private static (long pathID, string cabName)? FuzzyMatchShader(
        string projectName,
        Dictionary<string, (long pathID, string cabName)> gameShaders)
    {
        string normalized = NormalizeShaderName(projectName);
        if (string.IsNullOrEmpty(normalized)) return null;

        foreach (var kvp in gameShaders)
        {
            string gameNorm = NormalizeShaderName(kvp.Key);
            if (gameNorm == normalized)
                return kvp.Value;
        }

        // Also try matching if one contains the other (for partial names)
        foreach (var kvp in gameShaders)
        {
            string gameNorm = NormalizeShaderName(kvp.Key);
            if (gameNorm.Contains(normalized) || normalized.Contains(gameNorm))
            {
                if (gameNorm.Length > 5 && normalized.Length > 5) // avoid short false matches
                    return kvp.Value;
            }
        }

        return null;
    }

    // =====================================================================
    // External references management
    // =====================================================================

    private static int EnsureExternal(SerializedFile sf, string cabName,
        Dictionary<string, int> cache, ref bool modified)
    {
        if (cache.ContainsKey(cabName))
            return cache[cabName];

        // Check existing externals
        for (int i = 0; i < sf.externals.Count; i++)
        {
            if (sf.externals[i].path.ToLower().Contains(cabName.ToLower()))
            {
                int fid = i + 1;
                cache[cabName] = fid;
                return fid;
            }
        }

        // Add new external
        sf.externals.Add(new ExternalRef
        {
            tempEmpty = "",
            guid = new byte[16],
            type = 0,
            path = $"archive:/{cabName}/{cabName}",
        });
        modified = true;

        int newFid = sf.externals.Count;
        cache[cabName] = newFid;
        return newFid;
    }

    // =====================================================================
    // UnityFS Container Parser
    // =====================================================================

    internal struct DirectoryInfo
    {
        public long offset;
        public long size;
        public uint flags;
        public string name;
    }

    internal static (byte[] data, List<DirectoryInfo> dirs) ReadUnityFS(byte[] file)
    {
        int p = 0;

        // Header
        string sig = ReadCString(file, ref p);
        if (sig != "UnityFS")
            throw new Exception($"Not a UnityFS bundle (got '{sig}')");

        int version = ReadInt32BE(file, ref p);
        string unityVer = ReadCString(file, ref p);
        string unityRev = ReadCString(file, ref p);
        long fileSize = ReadInt64BE(file, ref p);
        int compBISize = ReadInt32BE(file, ref p);
        int uncompBISize = ReadInt32BE(file, ref p);
        int flags = ReadInt32BE(file, ref p);

        // Format version >= 7 requires 16-byte alignment after header
        if (version >= 7)
            p = (p + 15) & ~15;

        int headerEnd = p;

        // Read blocks info
        int biStart;
        if ((flags & 0x80) != 0)
            biStart = (int)(fileSize - compBISize);
        else
            biStart = headerEnd;

        byte[] biComp = new byte[compBISize];
        Buffer.BlockCopy(file, biStart, biComp, 0, compBISize);

        int biCompType = flags & 0x3F;
        byte[] biData;
        if (biCompType == 0) biData = biComp;
        else if (biCompType == 2 || biCompType == 3)
            biData = DecompressLZ4(biComp, compBISize, uncompBISize);
        else
            throw new Exception($"Unsupported blocks info compression: {biCompType}");

        // Parse blocks info
        int bp = 16; // skip hash
        int blockCount = ReadInt32BE(biData, ref bp);
        var blocks = new (uint uncompSize, uint compSize, ushort flags)[blockCount];
        for (int i = 0; i < blockCount; i++)
        {
            blocks[i].uncompSize = ReadUInt32BE(biData, ref bp);
            blocks[i].compSize = ReadUInt32BE(biData, ref bp);
            blocks[i].flags = ReadUInt16BE(biData, ref bp);
        }

        int dirCount = ReadInt32BE(biData, ref bp);
        var dirs = new List<DirectoryInfo>();
        for (int i = 0; i < dirCount; i++)
        {
            dirs.Add(new DirectoryInfo
            {
                offset = ReadInt64BE(biData, ref bp),
                size = ReadInt64BE(biData, ref bp),
                flags = ReadUInt32BE(biData, ref bp),
                name = ReadCString(biData, ref bp),
            });
        }

        // Data start position in the file
        int dataStart;
        if ((flags & 0x80) != 0)
        {
            dataStart = headerEnd;
        }
        else
        {
            dataStart = headerEnd + compBISize;
            // Flag 0x200 (BlockInfoNeedPaddingAtStart) requires alignment after blocks info too
            if ((flags & 0x200) != 0)
                dataStart = (dataStart + 15) & ~15;
        }

        // Decompress data blocks
        int totalUncomp = 0;
        foreach (var b in blocks) totalUncomp += (int)b.uncompSize;

        byte[] data = new byte[totalUncomp];
        int srcOff = dataStart;
        int dstOff = 0;

        for (int i = 0; i < blockCount; i++)
        {
            int cs = (int)blocks[i].compSize;
            int us = (int)blocks[i].uncompSize;
            int bc = blocks[i].flags & 0x3F;

            if (bc == 0)
            {
                Buffer.BlockCopy(file, srcOff, data, dstOff, cs);
            }
            else if (bc == 2 || bc == 3)
            {
                byte[] blockSrc = new byte[cs];
                Buffer.BlockCopy(file, srcOff, blockSrc, 0, cs);
                byte[] blockDst = DecompressLZ4(blockSrc, cs, us);
                Buffer.BlockCopy(blockDst, 0, data, dstOff, us);
            }
            else
            {
                throw new Exception($"Unsupported block compression: {bc}");
            }

            srcOff += cs;
            dstOff += us;
        }

        return (data, dirs);
    }

    // =====================================================================
    // SerializedFile Parser
    // =====================================================================

    internal struct ObjectInfo
    {
        public long pathID;
        public long byteOffset;
        public uint byteSize;
        public int typeIndex;
    }

    internal struct ExternalRef
    {
        public string tempEmpty;
        public byte[] guid;
        public int type;
        public string path;
    }

    internal class SerializedFile
    {
        public int version;
        public long metadataSize;
        public long fileSize;
        public long dataOffset;
        public byte endianness;

        public List<int> typeClassIDs;
        public List<ObjectInfo> objects;
        public List<ExternalRef> externals;

        // For reconstruction: raw bytes of sections we don't modify
        public int headerSize;
        public byte[] preExternalsBytes;  // metadata from start to externals
        public byte[] postExternalsBytes; // metadata after externals to end
        public byte[] originalExternalsBytes; // original externals section
    }

    internal static SerializedFile ParseSerializedFile(byte[] data)
    {
        try { return ParseSerializedFileInner(data); }
        catch (Exception e)
        {
            Debug.LogWarning($"[ShaderPatcher] ParseSerializedFile failed: {e.Message}\n{e.StackTrace}");
            return null;
        }
    }

    private static SerializedFile ParseSerializedFileInner(byte[] data)
    {
        var sf = new SerializedFile();
        int p = 0;

        // Header (big-endian)
        uint metaSizeBE = ReadUInt32BE(data, ref p);
        uint fileSizeBE = ReadUInt32BE(data, ref p);
        sf.version = (int)ReadUInt32BE(data, ref p);
        uint dataOffBE = ReadUInt32BE(data, ref p);
        sf.endianness = data[p++];
        p += 3; // reserved

        if (sf.version >= 22)
        {
            sf.metadataSize = (long)ReadUInt32BE(data, ref p); // uint32 BE
            sf.fileSize = ReadInt64BE(data, ref p);
            sf.dataOffset = ReadInt64BE(data, ref p);
            p += 8; // unknown
        }
        else
        {
            sf.metadataSize = metaSizeBE;
            sf.fileSize = fileSizeBE;
            sf.dataOffset = dataOffBE;
        }

        sf.headerSize = p;
        int metaStart = p;

        // Unity version string
        ReadCString(data, ref p);

        // Target platform
        p += 4;

        // Enable type tree
        bool enableTypeTree = data[p++] != 0;

        // Types
        int typeCount = ReadInt32LE(data, ref p);
        sf.typeClassIDs = new List<int>();

        for (int i = 0; i < typeCount; i++)
        {
            int classID = ReadInt32LE(data, ref p);
            sf.typeClassIDs.Add(classID);

            p++; // isStrippedType
            p += 2; // scriptTypeIndex
            if (classID == 114) p += 16; // scriptID
            p += 16; // oldTypeHash

            if (enableTypeTree)
            {
                int nodeCount = ReadInt32LE(data, ref p);
                int strBufSize = ReadInt32LE(data, ref p);
                p += nodeCount * 32;
                p += strBufSize;
            }

            if (sf.version >= 21)
            {
                int depCount = ReadInt32LE(data, ref p);
                p += depCount * 4;
            }
        }

        // Objects
        int objectCount = ReadInt32LE(data, ref p);
        sf.objects = new List<ObjectInfo>();

        for (int i = 0; i < objectCount; i++)
        {
            p = Align4(p);
            var obj = new ObjectInfo();
            obj.pathID = ReadInt64LE(data, ref p);
            obj.byteOffset = (sf.version >= 22) ? ReadInt64LE(data, ref p) : ReadUInt32LE(data, ref p);
            obj.byteSize = ReadUInt32LE(data, ref p);
            obj.typeIndex = ReadInt32LE(data, ref p);
            sf.objects.Add(obj);
        }

        // Scripts
        int scriptCount = ReadInt32LE(data, ref p);
        for (int i = 0; i < scriptCount; i++)
        {
            p += 4; // localSerializedFileIndex
            p = Align4(p);
            p += 8; // localIdentifierInFile
        }

        // Save pre-externals bytes
        sf.preExternalsBytes = new byte[p - metaStart];
        Buffer.BlockCopy(data, metaStart, sf.preExternalsBytes, 0, p - metaStart);

        // Externals
        int externalsStart = p;
        int externalsCount = ReadInt32LE(data, ref p);
        sf.externals = new List<ExternalRef>();

        for (int i = 0; i < externalsCount; i++)
        {
            var ext = new ExternalRef();
            ext.tempEmpty = ReadCString(data, ref p);
            ext.guid = new byte[16];
            Buffer.BlockCopy(data, p, ext.guid, 0, 16);
            p += 16;
            ext.type = ReadInt32LE(data, ref p);
            ext.path = ReadCString(data, ref p);
            sf.externals.Add(ext);
        }

        // Save original externals bytes
        sf.originalExternalsBytes = new byte[p - externalsStart];
        Buffer.BlockCopy(data, externalsStart, sf.originalExternalsBytes, 0, p - externalsStart);

        // Save post-externals bytes (ref types, user info, etc.)
        int postStart = p;
        int metaEnd = metaStart + (int)sf.metadataSize;
        if (metaEnd > postStart && metaEnd <= data.Length)
        {
            sf.postExternalsBytes = new byte[metaEnd - postStart];
            Buffer.BlockCopy(data, postStart, sf.postExternalsBytes, 0, metaEnd - postStart);
        }
        else
        {
            sf.postExternalsBytes = new byte[0];
        }

        return sf;
    }

    // =====================================================================
    // SerializedFile Reconstruction
    // =====================================================================

    internal static byte[] ReconstructSerializedFile(SerializedFile sf, byte[] originalData)
    {
        // Rebuild externals section
        var extBytes = new MemoryStream();
        WriteInt32LE(extBytes, sf.externals.Count);
        foreach (var ext in sf.externals)
        {
            WriteCString(extBytes, ext.tempEmpty ?? "");
            extBytes.Write(ext.guid ?? new byte[16], 0, 16);
            WriteInt32LE(extBytes, ext.type);
            WriteCString(extBytes, ext.path);
        }
        byte[] newExternals = extBytes.ToArray();

        // New metadata = preExternals + newExternals + postExternals
        long newMetaSize = sf.preExternalsBytes.Length + newExternals.Length + sf.postExternalsBytes.Length;

        // New data offset (aligned to 16)
        long newDataOffset = sf.headerSize + newMetaSize;
        newDataOffset = (newDataOffset + 15) & ~15L;

        // Copy object data from original
        int origDataLen = (int)(sf.fileSize - sf.dataOffset);
        long newFileSize = newDataOffset + origDataLen;

        byte[] result = new byte[newFileSize];

        // Copy header
        Buffer.BlockCopy(originalData, 0, result, 0, sf.headerSize);

        // Update header fields (v22 extended header: uint32 BE metadataSize, int64 BE fileSize, int64 BE dataOffset)
        if (sf.version >= 22)
        {
            WriteUInt32BE(result, sf.headerSize - 28, (uint)newMetaSize);
            WriteInt64BE(result, sf.headerSize - 24, newFileSize);
            WriteInt64BE(result, sf.headerSize - 16, newDataOffset);
        }

        // Copy metadata sections
        int wp = sf.headerSize;
        Buffer.BlockCopy(sf.preExternalsBytes, 0, result, wp, sf.preExternalsBytes.Length);
        wp += sf.preExternalsBytes.Length;
        Buffer.BlockCopy(newExternals, 0, result, wp, newExternals.Length);
        wp += newExternals.Length;
        Buffer.BlockCopy(sf.postExternalsBytes, 0, result, wp, sf.postExternalsBytes.Length);

        // Copy object data (already patched in-place in originalData)
        Buffer.BlockCopy(originalData, (int)sf.dataOffset, result, (int)newDataOffset, origDataLen);

        return result;
    }

    // =====================================================================
    // UnityFS Container Reconstruction (uncompressed only)
    // =====================================================================

    internal static byte[] ReconstructUnityFS(byte[] originalFile, byte[] newSfData,
        List<DirectoryInfo> dirs, int modifiedDirIdx)
    {
        // Parse original header to get strings
        int p = 0;
        ReadCString(originalFile, ref p); // signature
        int version = ReadInt32BE(originalFile, ref p);
        string unityVer = ReadCString(originalFile, ref p);
        string unityRev = ReadCString(originalFile, ref p);
        // Skip rest of original header

        // Update directory size and shift subsequent entries if needed
        long oldEnd = dirs[modifiedDirIdx].offset + dirs[modifiedDirIdx].size;
        dirs[modifiedDirIdx] = new DirectoryInfo
        {
            offset = dirs[modifiedDirIdx].offset,
            size = newSfData.Length,
            flags = dirs[modifiedDirIdx].flags,
            name = dirs[modifiedDirIdx].name,
        };
        long newEnd = dirs[modifiedDirIdx].offset + newSfData.Length;

        // Shift any directory entries that started after the modified one
        for (int i = 0; i < dirs.Count; i++)
        {
            if (i == modifiedDirIdx) continue;
            if (dirs[i].offset >= oldEnd)
            {
                // Maintain 16-byte alignment for the new offset
                long newOffset = (newEnd + 15) & ~15L;
                long shift = newOffset - dirs[i].offset;
                dirs[i] = new DirectoryInfo
                {
                    offset = newOffset,
                    size = dirs[i].size,
                    flags = dirs[i].flags,
                    name = dirs[i].name,
                };
                // Update newEnd for cascading shifts
                newEnd = newOffset + dirs[i].size;
            }
        }

        // Build blocks info (single uncompressed block)
        long totalDataSize = 0;
        foreach (var d in dirs)
            totalDataSize = Math.Max(totalDataSize, d.offset + d.size);

        var biStream = new MemoryStream();
        biStream.Write(new byte[16], 0, 16); // hash
        WriteInt32BE(biStream, 1); // 1 block
        WriteUInt32BE(biStream, (uint)totalDataSize);
        WriteUInt32BE(biStream, (uint)totalDataSize);
        WriteUInt16BE(biStream, 0); // uncompressed
        WriteInt32BE(biStream, dirs.Count);
        foreach (var d in dirs)
        {
            WriteInt64BE(biStream, d.offset);
            WriteInt64BE(biStream, d.size);
            WriteUInt32BE(biStream, d.flags);
            WriteCString(biStream, d.name);
        }
        byte[] blocksInfo = biStream.ToArray();

        // Build the full file
        var result = new MemoryStream();

        // Header
        WriteCString(result, "UnityFS");
        WriteInt32BE(result, version);
        WriteCString(result, unityVer);
        WriteCString(result, unityRev);
        long fileSizePos = result.Position;
        WriteInt64BE(result, 0); // placeholder file size
        WriteInt32BE(result, blocksInfo.Length); // compressed BI size
        WriteInt32BE(result, blocksInfo.Length); // uncompressed BI size
        WriteInt32BE(result, 0x40); // flags: has directory info, no compression, inline

        // Pad header to 16-byte alignment (required for format version >= 7)
        if (version >= 7)
        {
            int pad = (int)((16 - (result.Position % 16)) % 16);
            for (int i = 0; i < pad; i++) result.WriteByte(0);
        }

        // Blocks info
        result.Write(blocksInfo, 0, blocksInfo.Length);

        // Data — reconstruct from original data, placing each entry at its (possibly shifted) offset
        var (origData, origDirs) = ReadUnityFS(originalFile);

        byte[] newData = new byte[totalDataSize];
        for (int i = 0; i < dirs.Count; i++)
        {
            if (i == modifiedDirIdx)
            {
                Buffer.BlockCopy(newSfData, 0, newData, (int)dirs[i].offset, newSfData.Length);
            }
            else
            {
                // Copy from original data at original offset to new offset
                int origOff = (int)origDirs[i].offset;
                int origSize = (int)origDirs[i].size;
                int newOff = (int)dirs[i].offset;
                Buffer.BlockCopy(origData, origOff, newData, newOff, origSize);
            }
        }

        result.Write(newData, 0, newData.Length);

        // Update file size
        long totalFileSize = result.Length;
        result.Seek(fileSizePos, SeekOrigin.Begin);
        WriteInt64BE(result, totalFileSize);

        return result.ToArray();
    }

    // =====================================================================
    // LZ4 Block Decompressor
    // =====================================================================

    private static byte[] DecompressLZ4(byte[] src, int srcSize, int dstSize)
    {
        byte[] dst = new byte[dstSize];
        int si = 0, di = 0;

        while (si < srcSize && di < dstSize)
        {
            byte token = src[si++];

            // Literals
            int litLen = token >> 4;
            if (litLen == 15)
            {
                byte b;
                do
                {
                    if (si >= srcSize) break;
                    b = src[si++];
                    litLen += b;
                } while (b == 255);
            }

            if (litLen > 0)
            {
                int copyLen = Math.Min(litLen, dstSize - di);
                if (si + copyLen > srcSize) copyLen = srcSize - si;
                if (copyLen > 0)
                {
                    Buffer.BlockCopy(src, si, dst, di, copyLen);
                    si += copyLen;
                    di += copyLen;
                }
            }

            if (di >= dstSize || si + 1 >= srcSize) break;

            // Match offset (2 bytes, little-endian)
            int offset = src[si] | (src[si + 1] << 8);
            si += 2;

            int matchLen = (token & 0x0F) + 4;
            if ((token & 0x0F) == 15)
            {
                byte b;
                do
                {
                    if (si >= srcSize) break;
                    b = src[si++];
                    matchLen += b;
                } while (b == 255);
            }

            // Copy match (may overlap, so byte-by-byte)
            if (offset == 0) break;
            int matchPos = di - offset;
            if (matchPos < 0) break;
            int matchCopy = Math.Min(matchLen, dstSize - di);
            for (int i = 0; i < matchCopy; i++)
                dst[di++] = dst[matchPos + i];
        }

        return dst;
    }

    // =====================================================================
    // Cleanup
    // =====================================================================

    private static void CleanupDepBundles(string bundleDir)
    {
        string depsPath = Path.Combine(bundleDir, "bundledassets");
        if (Directory.Exists(depsPath))
        {
            try
            {
                Directory.Delete(depsPath, true);
                Debug.Log("[ShaderPatcher] Cleaned up dependency bundles");
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[ShaderPatcher] Could not clean up dep bundles: {e.Message}");
            }
        }
    }

    // =====================================================================
    // Helpers
    // =====================================================================

    private static string NormalizeCabName(string name)
    {
        string n = name;
        if (n.Contains("/")) n = n.Substring(n.LastIndexOf('/') + 1);
        if (n.StartsWith("cab-")) n = "CAB-" + n.Substring(4);
        return n;
    }

    private static string ExtractCabFromPath(string archivePath)
    {
        // "archive:/CAB-xxx/CAB-xxx" → "CAB-xxx"
        if (string.IsNullOrEmpty(archivePath)) return "";
        string[] parts = archivePath.Split('/');
        return parts.Length > 0 ? parts[parts.Length - 1] : archivePath;
    }

    internal static string ReadAlignedString(byte[] data, int offset)
    {
        int len = ReadInt32LE(data, offset);
        if (len <= 0 || len > 1000 || offset + 4 + len > data.Length) return "";
        return Encoding.UTF8.GetString(data, offset + 4, len);
    }

    // --- Binary reading (big-endian) ---
    private static int ReadInt32BE(byte[] d, ref int p)
    {
        int v = (d[p] << 24) | (d[p + 1] << 16) | (d[p + 2] << 8) | d[p + 3];
        p += 4; return v;
    }
    private static int ReadInt32BE(byte[] d, int p)
    {
        return (d[p] << 24) | (d[p + 1] << 16) | (d[p + 2] << 8) | d[p + 3];
    }
    private static uint ReadUInt32BE(byte[] d, ref int p) => (uint)ReadInt32BE(d, ref p);
    private static long ReadInt64BE(byte[] d, ref int p)
    {
        long hi = (uint)ReadInt32BE(d, ref p);
        long lo = (uint)ReadInt32BE(d, ref p);
        return (hi << 32) | lo;
    }
    private static ushort ReadUInt16BE(byte[] d, ref int p)
    {
        ushort v = (ushort)((d[p] << 8) | d[p + 1]);
        p += 2; return v;
    }

    // --- Binary reading (little-endian) ---
    internal static int ReadInt32LE(byte[] d, int p)
    {
        return d[p] | (d[p + 1] << 8) | (d[p + 2] << 16) | (d[p + 3] << 24);
    }
    internal static int ReadInt32LE(byte[] d, ref int p)
    {
        int v = ReadInt32LE(d, p); p += 4; return v;
    }
    internal static uint ReadUInt32LE(byte[] d, ref int p)
    {
        uint v = (uint)ReadInt32LE(d, p); p += 4; return v;
    }
    internal static long ReadInt64LE(byte[] d, ref int p)
    {
        long lo = (uint)ReadInt32LE(d, ref p);
        long hi = (uint)ReadInt32LE(d, ref p);
        return lo | (hi << 32);
    }
    internal static long ReadInt64LE(byte[] d, int p)
    {
        long lo = (uint)ReadInt32LE(d, p);
        long hi = (uint)ReadInt32LE(d, p + 4);
        return lo | (hi << 32);
    }

    // --- Binary writing (big-endian, byte array) ---
    internal static void WriteUInt32BE(byte[] d, int p, uint v)
    {
        d[p] = (byte)(v >> 24); d[p + 1] = (byte)(v >> 16);
        d[p + 2] = (byte)(v >> 8); d[p + 3] = (byte)v;
    }
    internal static void WriteInt64BE(byte[] d, int p, long v)
    {
        WriteUInt32BE(d, p, (uint)(v >> 32));
        WriteUInt32BE(d, p + 4, (uint)v);
    }

    // --- Binary writing (little-endian) ---
    internal static void WriteInt32LE(byte[] d, int p, int v)
    {
        d[p] = (byte)v; d[p + 1] = (byte)(v >> 8);
        d[p + 2] = (byte)(v >> 16); d[p + 3] = (byte)(v >> 24);
    }
    internal static void WriteInt64LE(byte[] d, int p, long v)
    {
        WriteInt32LE(d, p, (int)v);
        WriteInt32LE(d, p + 4, (int)(v >> 32));
    }
    internal static void WriteInt32LE(MemoryStream s, int v)
    {
        s.WriteByte((byte)v); s.WriteByte((byte)(v >> 8));
        s.WriteByte((byte)(v >> 16)); s.WriteByte((byte)(v >> 24));
    }

    // --- Binary writing (big-endian) ---
    private static void WriteInt32BE(MemoryStream s, int v)
    {
        s.WriteByte((byte)(v >> 24)); s.WriteByte((byte)(v >> 16));
        s.WriteByte((byte)(v >> 8)); s.WriteByte((byte)v);
    }
    private static void WriteUInt32BE(MemoryStream s, uint v) => WriteInt32BE(s, (int)v);
    private static void WriteUInt16BE(MemoryStream s, ushort v)
    {
        s.WriteByte((byte)(v >> 8)); s.WriteByte((byte)v);
    }
    private static void WriteInt64BE(MemoryStream s, long v)
    {
        WriteInt32BE(s, (int)(v >> 32));
        WriteInt32BE(s, (int)v);
    }

    // --- String I/O ---
    internal static string ReadCString(byte[] d, ref int p)
    {
        int start = p;
        while (p < d.Length && d[p] != 0) p++;
        string s = Encoding.UTF8.GetString(d, start, p - start);
        if (p < d.Length) p++; // skip null
        return s;
    }
    internal static void WriteCString(MemoryStream s, string str)
    {
        byte[] b = Encoding.UTF8.GetBytes(str);
        s.Write(b, 0, b.Length);
        s.WriteByte(0);
    }

    // --- Alignment ---
    internal static int Align4(int v) => (v + 3) & ~3;
}
