using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;

/// <summary>
/// 保证运行时场景中只有一个 EventSystem。
///
/// 某些 SDK（抖音小游戏的输入模拟、调试面板等）会在初始化时自行创建 EventSystem，
/// 与场景里自带的那个同时存在时，Unity 会每帧输出
/// "There are 2 event systems in the scene" 警告。
/// 这里在每次场景加载后检测并禁用多余的实例，并把被禁用对象的路径打印出来，便于定位来源。
/// </summary>
public class EventSystemGuard : MonoBehaviour
{
    private static EventSystemGuard instance;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Create()
    {
        if (instance != null)
            return;

        var go = new GameObject("[EventSystemGuard]");
        go.hideFlags = HideFlags.HideInHierarchy;

        DontDestroyOnLoad(go);

        instance = go.AddComponent<EventSystemGuard>();
    }

    private void OnEnable()
    {
        SceneManager.sceneLoaded -= OnSceneLoaded;
        SceneManager.sceneLoaded += OnSceneLoaded;

        RestartChecks();
    }

    private void OnDisable()
    {
        SceneManager.sceneLoaded -= OnSceneLoaded;
    }

    // 注意：工程里存在自定义的全局 enum Scene（_Linh_Folder/_Lib_Script/Enums.cs），
    // 会遮蔽 UnityEngine.SceneManagement.Scene，因此这里必须写全限定名，
    // 否则签名与 UnityAction<Scene, LoadSceneMode> 不匹配（CS0123）。
    private void OnSceneLoaded(UnityEngine.SceneManagement.Scene scene, UnityEngine.SceneManagement.LoadSceneMode mode)
    {
        RestartChecks();
    }

    private void RestartChecks()
    {
        StopAllCoroutines();
        StartCoroutine(CheckRoutine());
    }

    private IEnumerator CheckRoutine()
    {
        // 场景内脚本与 SDK 初始化可能晚一帧才创建 EventSystem，这里多检查几次。
        yield return null;
        EnsureSingle();

        yield return null;
        EnsureSingle();

        yield return new WaitForSecondsRealtime(0.5f);
        EnsureSingle();
    }

    private static void EnsureSingle()
    {
        var systems = FindObjectsOfType<EventSystem>(true);

        var active = new List<EventSystem>();
        foreach (var system in systems)
        {
            if (system != null && system.isActiveAndEnabled)
                active.Add(system);
        }

        if (active.Count <= 1)
            return;

        var keep = EventSystem.current;
        if (keep == null || !keep.isActiveAndEnabled)
        {
            keep = null;

            foreach (var system in active)
            {
                if (system.gameObject.scene.IsValid())
                {
                    keep = system;
                    break;
                }
            }
        }

        if (keep == null)
            keep = active[0];

        foreach (var system in active)
        {
            if (system == keep)
                continue;

            Debug.LogWarning("[EventSystemGuard] 检测到多余的 EventSystem，已禁用：" + GetPath(system.transform)
                             + "（场景：" + system.gameObject.scene.name + "）");

            system.gameObject.SetActive(false);
        }
    }

    private static string GetPath(Transform target)
    {
        var path = target.name;
        var parent = target.parent;

        while (parent != null)
        {
            path = parent.name + "/" + path;
            parent = parent.parent;
        }

        return path;
    }
}
