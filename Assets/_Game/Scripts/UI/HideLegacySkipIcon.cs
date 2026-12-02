using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 旧的「跳过本关」小图标（Button - Skip / ico_Skip）。
/// 现在局内跳过统一由「看广告跳过本关」药丸（RewardSkipLevelButton）承担，
/// 这个没写任何广告说明、看起来像“白送跳过”的图标会误导玩家，故停用：
/// 隐藏所有 Graphic、关闭 Button 交互。
///
/// 注意：CanvasGamePlay 会在 OnEnable / 切面板时对它调用 SetActive(true)，
/// 所以不能在预制体里简单关掉物体，必须在每次 OnEnable 时把显示与交互再次压掉。
/// 不修改任何现有脚本，也不删除物体（避免 CanvasGamePlay 里的引用变成 null 报错）。
/// </summary>
[DisallowMultipleComponent]
public class HideLegacySkipIcon : MonoBehaviour
{
    private void OnEnable()
    {
        // 双保险：物体被重新激活时再压一次
        Graphic[] graphics = GetComponentsInChildren<Graphic>(true);
        for (int i = 0; i < graphics.Length; i++)
        {
            if (graphics[i] != null) graphics[i].enabled = false;
        }

        Button btn = GetComponent<Button>();
        if (btn != null)
        {
            btn.interactable = false;   // UnityEvent 不再触发，即使被脚本 SetActive(true)
            btn.transition = Selectable.Transition.None;
        }
    }
}
