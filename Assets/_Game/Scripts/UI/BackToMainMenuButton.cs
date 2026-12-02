using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 局内「返回主界面」按钮。
/// 挂在 Gameplay 面板右下角的圆形 home 按钮上；点击后关闭本局界面回到主菜单。
/// 只调用已有系统的公开接口（UI_Game / LevelManager / GameManager），不修改任何现有脚本。
/// </summary>
[RequireComponent(typeof(Button))]
public class BackToMainMenuButton : MonoBehaviour
{
    [Tooltip("点击时是否播放按钮音效")]
    public bool playClickSound = true;

    private bool busy;

    private void Awake()
    {
        Button btn = GetComponent<Button>();
        if (btn == null)
        {
            Debug.LogWarning("[返回主界面] " + name + " 上没有 Button 组件");
            return;
        }
        btn.onClick.AddListener(OnClick);
    }

    public void OnClick()
    {
        if (busy) return;
        busy = true;

        if (playClickSound && SoundController.Instance != null && SoundController.Instance.sound_Click != null)
            SoundController.Instance.sound_Click.PlaySoundOneShot();

        // 设置面板可能正开着，先关掉，避免回到菜单后还压在上一层
        if (UI_Game.Instance != null && UI_Game.Instance.IsOpenedUI(UIID.Setting))
            UI_Game.Instance.CloseUI(UIID.Setting);

        // 把当前关卡重置成菜单展示用的初始状态
        // （与设置面板里「选择关卡 → 回主菜单」的既有做法保持一致）
        if (LevelManager.Instance != null) LevelManager.Instance.LoadLevel();

        if (UI_Game.Instance != null && UI_Game.Instance.IsOpenedUI(UIID.GamePlay))
            UI_Game.Instance.CloseUI(UIID.GamePlay);

        if (UI_Game.Instance != null)
            UI_Game.Instance.OpenUI(UIID.MainMenu);   // CanvasMainMenu.Setup() 会把 GameState 切回 MainMenu

        busy = false;
    }
}
