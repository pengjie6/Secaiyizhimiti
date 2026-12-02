using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class CanvasSetting : UICanvas
{
    public GameObject musicOn;
    public GameObject musicOff;
    public GameObject vibrationOn;
    public GameObject vibrationOff;
    public GameObject soundOn;
    public GameObject soundOff;

    public GameObject menuMusicOn;
    public GameObject menuMusicOff;
    public GameObject menuVibrationOn;
    public GameObject menuVibrationOff;
    public GameObject menuSoundOn;
    public GameObject menuSoundOff;

    public GameObject panel_Ingame;
    public GameObject panel_MainMenu;
    public GameObject panel_SellectLevel;
    public Text SellectLevel_Text;

    [Header("打开设置时展示插屏广告")]
    [Tooltip("勾选后打开设置不再弹插屏（默认不勾选 = 打开设置会弹一次抖音插屏）")]
    public bool disableInterstitialOnOpen = false;

    [Tooltip("勾选后不受关卡门槛限制：第 1 关打开设置也会弹插屏。\n" +
             "取消勾选则沿用 FirebaseRemoteConfigManager.m_Inter_from_level（默认第 4 关起才弹）。")]
    public bool ignoreLevelLimitOnOpen = true;

    public override void Setup()
    {
        panel_Ingame.SetActive(GameManager.Instance.gameState == GameState.GamePlay);
        panel_MainMenu.SetActive(GameManager.Instance.gameState != GameState.GamePlay);
        panel_SellectLevel.SetActive(GameManager.Instance.IsBuildMaketing);
        base.Setup();
    }
    public override void Open()
    {
        base.Open();
        UpdateSettingState();
        if(GameManager.Instance.IsState(GameState.GamePlay)) GameManager.Instance.ChangeState(GameState.Pause);
        ShowInterstitialOnOpen();
    }

    /// <summary>
    /// 打开设置面板时展示一次抖音插屏广告。
    /// 关卡门槛（ignoreLevelLimitOnOpen 关闭时才生效）、免广告状态、AppLovinController 的 20 秒冷却，
    /// 以及抖音插屏自身的「模块启动 15 秒内 / 两次展示间隔 30 秒」限制都会在下层生效，
    /// 所以连续开关设置不会反复弹广告。每一道拦截都打了日志，方便对不上效果时定位。
    /// </summary>
    void ShowInterstitialOnOpen()
    {
        if (disableInterstitialOnOpen)
        {
            Debug.Log("[插屏] 设置面板：本面板已关闭插屏（disableInterstitialOnOpen）");
            return;
        }

        if (AppLovinController.instance == null)
        {
            Debug.LogWarning("[插屏] 设置面板：场景里没有 AppLovinController，无法展示");
            return;
        }

        if (GameManager.Instance == null || DataManager.Instance == null)
        {
            Debug.LogWarning("[插屏] 设置面板：GameManager/DataManager 尚未初始化");
            return;
        }

        if (GameManager.Instance.IsNoAds)
        {
            Debug.Log("[插屏] 设置面板：已购买免广告，跳过");
            return;
        }

        if (!ignoreLevelLimitOnOpen &&
            DataManager.Instance.gameData.currentLevel < FirebaseRemoteConfigManager.m_Inter_from_level)
        {
            Debug.Log($"[插屏] 设置面板：当前关卡 {DataManager.Instance.gameData.currentLevel} " +
                      $"低于门槛 {FirebaseRemoteConfigManager.m_Inter_from_level:F0}，跳过（可勾选 ignoreLevelLimitOnOpen 放开）");
            return;
        }

        Debug.Log("[插屏] 设置面板：请求展示插屏");

        AppLovinController.instance.SetInterPlacement(placement.Setting_open);
        AppLovinController.instance.ShowInterstitial();
    }

    public override void Close()
    {
        SoundController.Instance.sound_Click.PlaySoundOneShot();
        base.Close();
        if (GameManager.Instance.IsState(GameState.Pause)) GameManager.Instance.ChangeState(GameState.GamePlay);
    }

    public void RetryButton()
    {
        SoundController.Instance.sound_Click.PlaySoundOneShot();
        base.Close();
        AppLovinController.instance.SetInterPlacement(placement.Btn_replay_ingame);
        if (DataManager.Instance.gameData.currentLevel >= FirebaseRemoteConfigManager.m_Inter_from_level) AppLovinController.instance.ShowInterstitial();
        if (GameManager.Instance.gameMode == GameMode.Normal)
        {
            LevelManager.Instance.LoadLevel();
            HammerControl.Instance.MoveToPlayGame();
            GameManager.Instance.gameState = GameState.GamePlay;
        }else if (GameManager.Instance.gameMode == GameMode.Paint)
        {
            BonusLevelManager.Instance.ResetLevel();
            if (GameManager.Instance.IsState(GameState.Pause)) GameManager.Instance.ChangeState(GameState.GamePlay);
        }
    }

    public void Btn_Music()
    {
        SoundController.Instance.sound_Click.PlaySoundOneShot();
        DataManager.Instance.gameData.isMusic = !DataManager.Instance.gameData.isMusic;
        SoundController.Instance.OnOffMusic(DataManager.Instance.gameData.isMusic);
        DataManager.Instance.SaveGame();
        UpdateSettingState();
    }

    public void Btn_Vibration()
    {
        SoundController.Instance.sound_Click.PlaySoundOneShot();
        DataManager.Instance.gameData.isVibrate = !DataManager.Instance.gameData.isVibrate;
        DataManager.Instance.SaveGame();
        UpdateSettingState();
    }

    public void Btn_Sound()
    {
        SoundController.Instance.sound_Click.PlaySoundOneShot();
        DataManager.Instance.gameData.isSound = !DataManager.Instance.gameData.isSound;
        DataManager.Instance.SaveGame();
        UpdateSettingState();
    }

    void UpdateSettingState()
    {
        musicOn.SetActive(DataManager.Instance.gameData.isMusic);
        musicOff.SetActive(!DataManager.Instance.gameData.isMusic);
        vibrationOn.SetActive(DataManager.Instance.gameData.isVibrate);
        vibrationOff.SetActive(!DataManager.Instance.gameData.isVibrate);
        soundOn.SetActive(DataManager.Instance.gameData.isSound);
        soundOff.SetActive(!DataManager.Instance.gameData.isSound);

        menuMusicOn.SetActive(DataManager.Instance.gameData.isMusic);
        menuMusicOff.SetActive(!DataManager.Instance.gameData.isMusic);
        menuVibrationOn.SetActive(DataManager.Instance.gameData.isVibrate);
        menuVibrationOff.SetActive(!DataManager.Instance.gameData.isVibrate);
        menuSoundOn.SetActive(DataManager.Instance.gameData.isSound);
        menuSoundOff.SetActive(!DataManager.Instance.gameData.isSound);
    }

    public void Btn_SellectLevel()
    {
        int desireLevel = int.Parse(SellectLevel_Text.text);
        if (desireLevel > 0&& desireLevel<=50)
        {
            DataManager.Instance.gameData.allLevelCounting = desireLevel-1;
            if (GameManager.Instance.listGameMode[DataManager.Instance.gameData.allLevelCounting] == GameMode.Normal)
            {
                int normalLevelCount = 0;
                for (int i = 0; i < GameManager.Instance.listGameMode.Length; i++)
                {
                    if (GameManager.Instance.listGameMode[i] == GameMode.Normal)
                    {
                        normalLevelCount++;
                    }
                    if (i == DataManager.Instance.gameData.allLevelCounting)
                    {
                        break;
                    }
                }
                DataManager.Instance.gameData.currentLevel = normalLevelCount;
                DataManager.Instance.SaveGame();
                LevelManager.Instance.LoadLevel();
                UI_Game.Instance.CloseUI(UIID.GamePlay);
                UI_Game.Instance.OpenUI(UIID.MainMenu);
            }
            else
            {
                int paintLevelCount = 0;
                int normalLevelCount = 0;
                for (int i = 0; i < GameManager.Instance.listGameMode.Length; i++)
                {
                    if (GameManager.Instance.listGameMode[i] == GameMode.Paint)
                    {
                        paintLevelCount++;
                    }
                    if (GameManager.Instance.listGameMode[i] == GameMode.Normal)
                    {
                        normalLevelCount++;
                    }
                    if (i == DataManager.Instance.gameData.allLevelCounting)
                    { 
                        break;
                    }
                }
                DataManager.Instance.gameData.currentPaintLevel = paintLevelCount;
                DataManager.Instance.gameData.currentLevel = normalLevelCount;
                DataManager.Instance.SaveGame();
                //UnityEngine.SceneManagement.SceneManager.LoadSceneAsync(Constant.PaintLevelStr);
            }
            Close();
        }
    }

    public void Btn_SellectSortLevel()
    {
        int desireLevel = int.Parse(SellectLevel_Text.text);
        if (desireLevel > 0)
        {
            DataManager.Instance.gameData.currentSortLevel = 1;
            DataManager.Instance.SaveGame();
            //UnityEngine.SceneManagement.SceneManager.LoadSceneAsync(Constant.SortLevelStr);
        }
    }
}
