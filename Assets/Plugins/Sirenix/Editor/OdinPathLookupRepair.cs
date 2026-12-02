#if UNITY_EDITOR
// -----------------------------------------------------------------------------
// OdinPathLookupRepair.cs
// 用途：当 Odin 的标记资源 OdinPathLookup.asset 丢失后，Odin 会在启动时报
//       "Odin was not found in it's default location: 'Assets/Plugins/Sirenix/'"
//       "No SirenixPathLookupScriptableObject with the Guid: '08379cce...' was found"
//       本脚本在编辑器域加载后自动重建该资源：
//        1) 用真实类型 SirenixPathLookupScriptableObject 创建实例（fileID 由 Unity 自动生成，最可靠）
//        2) 保存到 Assets/Plugins/Sirenix/OdinPathLookup.asset（Odin 的默认位置标记）
//        3) 将其 .meta 的 guid 修正为 Odin 硬编码的值 08379ccefc05200459f90a1c0711a340
//       脚本是幂等的：资源已存在且 guid 正确时不做任何事。
// -----------------------------------------------------------------------------
using System;
using System.IO;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEngine;

[InitializeOnLoad]
internal static class OdinPathLookupRepair
{
    private const string LookupAssetPath = "Assets/Plugins/Sirenix/OdinPathLookup.asset";
    private const string ExpectedGuid = "08379ccefc05200459f90a1c0711a340";
    private const string TypeName = "Sirenix.OdinInspector.Editor.SirenixPathLookupScriptableObject, Sirenix.OdinInspector.Editor";

    static OdinPathLookupRepair()
    {
        // 延迟到编辑器资源数据库就绪后再执行，避免在导入过程中创建资源
        EditorApplication.delayCall += EnsureLookupAsset;
    }

    private static void EnsureLookupAsset()
    {
        try
        {
            bool assetExists = File.Exists(LookupAssetPath);
            bool guidOk = assetExists && HasGuid(LookupAssetPath + ".meta", ExpectedGuid);

            if (assetExists && guidOk)
                return; // 已修复，幂等退出

            Type lookupType = Type.GetType(TypeName, false);
            if (lookupType == null)
            {
                Debug.LogWarning("[OdinPathLookupRepair] 未能找到类型 " + TypeName + "，请确认 Sirenix.OdinInspector.Editor.dll 已正确导入。");
                return;
            }

            ScriptableObject so;
            if (assetExists)
            {
                so = AssetDatabase.LoadAssetAtPath<ScriptableObject>(LookupAssetPath);
                if (so == null)
                {
                    AssetDatabase.DeleteAsset(LookupAssetPath);
                    so = ScriptableObject.CreateInstance(lookupType);
                    AssetDatabase.CreateAsset(so, LookupAssetPath);
                }
            }
            else
            {
                so = ScriptableObject.CreateInstance(lookupType);
                AssetDatabase.CreateAsset(so, LookupAssetPath);
            }

            // 修正 meta 的 guid 为 Odin 硬编码值
            SetGuid(LookupAssetPath + ".meta", ExpectedGuid);
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();

            Debug.Log("[OdinPathLookupRepair] 已重建 OdinPathLookup.asset（guid=" + ExpectedGuid + "），Odin 路径错误应已消除。");
        }
        catch (Exception e)
        {
            Debug.LogWarning("[OdinPathLookupRepair] 修复失败: " + e.Message);
        }
    }

    private static bool HasGuid(string metaPath, string guid)
    {
        if (!File.Exists(metaPath)) return false;
        string text = File.ReadAllText(metaPath);
        return Regex.IsMatch(text, @"(?m)^guid:\s*" + Regex.Escape(guid) + @"\s*$");
    }

    private static void SetGuid(string metaPath, string guid)
    {
        if (!File.Exists(metaPath))
        {
            Debug.LogWarning("[OdinPathLookupRepair] 未找到 meta: " + metaPath);
            return;
        }
        string text = File.ReadAllText(metaPath);
        if (Regex.IsMatch(text, @"(?m)^guid:\s*[0-9a-fA-F]{32}\s*$"))
        {
            text = Regex.Replace(text, @"(?m)^guid:\s*[0-9a-fA-F]{32}\s*$", "guid: " + guid);
        }
        else
        {
            text = text.TrimEnd('\r', '\n') + "\nguid: " + guid + "\n";
        }
        File.WriteAllText(metaPath, text);
        AssetDatabase.ImportAsset(LookupAssetPath, ImportAssetOptions.ForceUpdate);
    }
}
#endif
