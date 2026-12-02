using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 侧边栏引导面板（Resources/cebianPanel）。
/// 主菜单的 cebianBtn 点击后由 CebianPanel.Show() 打开。
/// </summary>
public class CebianPanel : MonoBehaviour
{
    private static CebianPanel instance;
    private bool bound;

    /// <summary>打开面板（首次调用时从 Resources 加载并实例化）。</summary>
    public static void Show()
    {
        if (instance == null)
        {
            GameObject prefab = Resources.Load<GameObject>("cebianPanel");
            if (prefab == null)
            {
                Debug.LogError("[侧边栏] 未找到 Resources/cebianPanel 预制体");
                return;
            }

            GameObject go = Instantiate(prefab);
            instance = go.GetComponent<CebianPanel>();
            if (instance == null)
            {
                // 预制体上没有挂脚本时自动补上
                instance = go.AddComponent<CebianPanel>();
            }
        }

        if (instance == null) return;
        instance.gameObject.SetActive(true);
        instance.transform.SetAsLastSibling();
        instance.BindButtons();
    }

    /// <summary>关闭面板。</summary>
    public static void Hide()
    {
        if (instance != null)
        {
            instance.gameObject.SetActive(false);
        }
    }

    private void Awake()
    {
        if (instance != null && instance != this)
        {
            Destroy(gameObject);
            return;
        }

        instance = this;
        BindButtons();
    }

    /// <summary>绑定关闭按钮与「前往侧边栏」按钮（只绑一次）。</summary>
    private void BindButtons()
    {
        if (bound) return;
        bound = true;

        Button close = FindButton("box/close");
        if (close != null) close.onClick.AddListener(Hide);
        else Debug.LogWarning("[侧边栏] 面板中未找到关闭按钮 box/close");

        Button go = FindButton("box/go");
        if (go != null) go.onClick.AddListener(OnGoSidebar);
        else Debug.LogWarning("[侧边栏] 面板中未找到前往按钮 box/go");
    }

    private Button FindButton(string path)
    {
        Transform t = transform.Find(path);
        return t != null ? t.GetComponent<Button>() : null;
    }

    private void OnGoSidebar()
    {
        if (AdManager.Instance != null)
        {
            AdManager.Instance.NavigateToScene(
                () => Debug.Log("[侧边栏] 已跳转到抖音侧边栏"),
                err => Debug.LogWarning("[侧边栏] 跳转失败：" + err));
        }
        else
        {
            // 没有广告管理器时退回原 cebian 脚本的实现（编辑器下只打日志）
            cebian.NavigateToSideBarStatic();
        }
    }
}
