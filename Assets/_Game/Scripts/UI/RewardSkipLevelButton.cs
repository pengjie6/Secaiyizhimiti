using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 局内「看广告跳过本关」按钮（原激励广告药丸 jiliBtn）。
/// 流程：点击 → 弹出 AdConfirm 确认框 → 玩家点确认 → 播放激励视频 →
///       完整看完后才跳过当前关卡（中途关掉/加载失败则不跳过）。
/// 只调用项目已有的公开接口（AdConfirm / DataManager / UI_Game / CanvasGamePlay），
/// 不修改任何现有脚本。
/// </summary>
[RequireComponent(typeof(Button))]
public class RewardSkipLevelButton : MonoBehaviour
{
    private Button btn;
    private bool busy;
    private float lastClickTime = -10f;

    private void Awake()
    {
        btn = GetComponent<Button>();
        if (btn == null)
        {
            Debug.LogWarning("[跳过本关] " + name + " 上没有 Button 组件");
            return;
        }

        // 旧的 AdEntryButton 只打日志、没有真实奖励，而且会再弹一次确认框。
        // 这里摘掉它的监听并禁用，避免同一次点击触发两条广告链路。
        AdEntryButton legacy = GetComponent<AdEntryButton>();
        if (legacy != null)
        {
            btn.onClick.RemoveListener(legacy.OnClick);
            legacy.enabled = false;
            Destroy(legacy);
        }

        btn.onClick.AddListener(OnClick);
    }

    public void OnClick()
    {
        if (busy) return;
        // 冷却：防止连点重复弹出确认框（不依赖 AdConfirm 是否有遮罩）
        if (Time.unscaledTime - lastClickTime < 0.5f) return;
        if (UI_Game.Instance == null || Control.Instance == null) return;

        CanvasGamePlay gameplay = UI_Game.Instance.GetUI<CanvasGamePlay>(UIID.GamePlay);

        // 与局内既有按钮一致的前置拦截：连击判定 / 阻挡动画 / 重玩冷却中都不响应
        if (Control.Instance.isCheckWave) return;
        if (GameManager.Instance != null && GameManager.Instance.gameState == GameState.BlockAction) return;
        if (gameplay != null && gameplay.isAllowToReplay) return;

        lastClickTime = Time.unscaledTime;

        if (SoundController.Instance != null && SoundController.Instance.sound_Click != null)
            SoundController.Instance.sound_Click.PlaySoundOneShot();

        if (FirebaseManager.Instance != null)
            FirebaseManager.Instance.LogAnalyticsEvent(EventName.skip_level_click, Parameter.level, DataManager.Instance.gameData.currentLevel.ToString());

        // 先弹「看广告跳过本关」确认框；玩家点确认后才播广告，
        // 只有广告完整看完，AdConfirm 才会回调到这里发奖（跳过本关）。
        Debug.Log("[跳过本关] 打开确认弹窗");
        AdConfirm.Show(OnAdConfirmed);
    }

    /// <summary>玩家在确认框点了「确认」且广告看完</summary>
    private void OnAdConfirmed()
    {
        if (busy) return;
        busy = true;

        if (FirebaseManager.Instance != null)
            FirebaseManager.Instance.LogLevelComplete(EventName.g_level_complete.ToString(), DataManager.Instance.gameData.currentLevel.ToString(), Control.Instance.timeCounting);
        Control.Instance.timeCounting = 0;

        GrantSkip();
    }

    /// <summary>激励视频完整播放后的奖励：跳过当前关卡</summary>
    private void GrantSkip()
    {
        int level = DataManager.Instance.gameData.currentLevel;

        if (FirebaseManager.Instance != null)
        {
            FirebaseManager.Instance.LogAnalyticsEvent(EventName.checkpoint_end_ + level.ToString(), Parameter.level, level.ToString());
            FirebaseManager.Instance.LogCheckPoint(EventName.g_checkpoint_end_ + ((level > 9) ? level.ToString() : ("0" + level.ToString())), level.ToString(), levelType.normal);
        }

        DataManager.Instance.gameData.currentLevel = level + 1;
        DataManager.Instance.gameData.allLevelCounting++;
        DataManager.Instance.SaveGame();

        CanvasGamePlay gameplay = UI_Game.Instance != null ? UI_Game.Instance.GetUI<CanvasGamePlay>(UIID.GamePlay) : null;
        if (gameplay != null)
        {
            // 沿用局内已有的下一关流程：重载关卡 → 关掉再打开局内 HUD → 锤子回位
            gameplay.LoadNextLevel();
        }
        else if (LevelManager.Instance != null)
        {
            LevelManager.Instance.LoadLevel();
            if (UI_Game.Instance != null) UI_Game.Instance.OpenUI(UIID.GamePlay);
            if (HammerControl.Instance != null) HammerControl.Instance.MoveToPlayGame();
        }

        busy = false;
    }
}
