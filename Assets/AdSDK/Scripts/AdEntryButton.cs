using UnityEngine;
using UnityEngine.UI;

public enum AdEntryMode
{
    /// <summary>侧边栏引导面板（cebianPanel）</summary>
    SidePanel = 0,

    /// <summary>看广告领奖励弹窗（AdConfirm）</summary>
    RewardAd = 1,
}

/// <summary>
/// 主菜单广告入口按钮：挂在按钮上，按 mode 打开对应面板。
/// </summary>
[RequireComponent(typeof(Button))]
public class AdEntryButton : MonoBehaviour
{
    public AdEntryMode mode = AdEntryMode.SidePanel;

    private void Awake()
    {
        Button btn = GetComponent<Button>();
        if (btn == null)
        {
            Debug.LogWarning("[广告入口] " + name + " 上没有 Button 组件");
            return;
        }

        btn.onClick.AddListener(OnClick);
    }

    public void OnClick()
    {
        if (mode == AdEntryMode.SidePanel)
        {
            Debug.Log("[广告入口] 打开侧边栏引导面板");
            CebianPanel.Show();
        }
        else
        {
            Debug.Log("[广告入口] 打开激励视频确认框");
            AdConfirm.Show(() =>
            {
                // 需求：目前只打通「弹窗 -> 激励视频」链路，奖励内容后续再配置
                Debug.Log("[广告入口] 激励视频已看完（奖励内容待配置）");
            });
        }
    }
}
