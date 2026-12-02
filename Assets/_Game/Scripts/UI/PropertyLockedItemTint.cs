using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 皮肤面板（CanvasProperty）里「未解锁道具」的显示优化。
///
/// 原逻辑把未解锁的道具图染成 new Color32(50,50,50,255)，在奶油底上几乎是纯黑剪影，
/// 玩家会误以为图没渲染出来。本脚本只做一件事：把这种"锁死黑"换成浅暖灰，
/// 读起来像"未解锁"，同时保留原有明暗层次。
///
/// 独立脚本，不改 CanvasProperty 的任何代码：CanvasProperty 每次打开面板都会重新染色，
/// 这里在 LateUpdate 里把颜色纠正过来（面板关闭时物体不激活，不会空跑）。
/// </summary>
[DisallowMultipleComponent]
public class PropertyLockedItemTint : MonoBehaviour
{
    [Tooltip("CanvasProperty 用来标记未解锁的染色值")]
    public Color lockedColor = new Color32(50, 50, 50, 255);

    [Tooltip("替换成的浅暖灰（在奶油底上既像未解锁，又能看清轮廓）")]
    public Color unlockedTint = new Color(0.66f, 0.62f, 0.58f, 1f);

    private Image[] images;

    private void OnEnable()
    {
        // 面板内的 Image 是固定的，缓存一次即可（含未激活的子物体）
        if (images == null || images.Length == 0)
            images = GetComponentsInChildren<Image>(true);
    }

    private void LateUpdate()
    {
        if (images == null) return;

        for (int i = 0; i < images.Length; i++)
        {
            Image img = images[i];
            if (img == null) continue;

            Color c = img.color;
            if (Mathf.Abs(c.r - lockedColor.r) < 0.02f &&
                Mathf.Abs(c.g - lockedColor.g) < 0.02f &&
                Mathf.Abs(c.b - lockedColor.b) < 0.02f)
            {
                img.color = unlockedTint;
            }
        }
    }
}

// [wb] compile probe 171033
