using AppsFlyerSDK;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;

/// <summary>
/// 广告控制器（抖音小游戏适配层）
///
/// 本项目已移除其他平台广告 SDK（MaxSdk / AppLovin、GoogleMobileAds），
/// 统一使用抖音小游戏广告（Assets/AdSDK(1) 中的 AdManager + TikTokPlatform）。
///
/// 为保持原有游戏业务逻辑零改动，此类保留原有类名与全部 public 方法签名，
/// 内部把广告请求转发给抖音 AdManager。
/// 抖音广告仅提供激励视频与插屏：Banner / 开屏(AOA) 已移除。
/// 编辑器 / 非 WebGL 真机环境下激励广告直接发放奖励，便于调试。
/// </summary>
public class AppLovinController : MonoBehaviour
{
    public static AppLovinController instance;

    public const string AF_LEVEL = "af_level";
    public const float INTER_COUNTDOWN_TIME = 20f;
    public const float AOA_COUNTDOWN_TIME = 10f;

    [Header("抖音小游戏ID")]
    public string douyinAppId = "";
    [Header("抖音激励视频广告位")]
    public string douyinRewardAdId = "13a9ij4f853g9a1abm";
    [Header("抖音插屏广告位")]
    public string douyinInterAdId = "267opbvkyti6chi55t";

    /// <summary>兼容旧代码的广告位字段，实际返回抖音激励视频广告位</summary>
    [HideInInspector] public string AndroidRewardID = "13a9ij4f853g9a1abm";

    /// <summary>
    /// 兼容旧代码的"激励广告是否就绪"判断。
    /// 抖音小游戏广告无需预加载就绪检查，恒为 true，
    /// 让原有的 loading 等待分支直接跳过、广告立即展示。
    /// </summary>
    public static bool IsRewardedAdReady
    {
        get { return true; }
    }

    private placement interPlacement;
    private placement rewardPlacement;
    private readonly Dictionary<string, string> evenParams = new Dictionary<string, string>();
    private float countdownInterTime;
    private UnityAction rewardSuccessCallback;
    private UnityAction rewardCloseCallback;
    private UnityAction rewardFailCallback;
    private bool rewardAdShowing;

    private void Awake()
    {
        instance = this;
        DontDestroyOnLoad(gameObject);
        AndroidRewardID = douyinRewardAdId;
        EnsureDouyinAdManager();
    }

    private void Update()
    {
        if (countdownInterTime > 0f)
        {
            countdownInterTime -= Time.deltaTime;
        }
    }

    /// <summary>
    /// 确保抖音广告管理器存在并注入配置。
    /// AdManager 原本没有挂载到任何场景，这里在运行时动态创建，保证广告链路可用。
    ///
    /// 注意：这里只在 Inspector 真正填了值时才覆盖，留空代表「沿用场景里 AdManager 的配置」。
    /// 之前是无条件覆盖，结果脚本里写死的默认插屏 ID 把场景里配好的广告位冲掉了，
    /// 而那个默认 ID 并不属于当前小游戏，导致 tt.createInterstitialAd 每次都 fail。
    /// </summary>
    private void EnsureDouyinAdManager()
    {
        AdManager mgr = AdManager.Instance;
        if (mgr == null)
        {
            GameObject go = new GameObject("AdManager");
            mgr = go.AddComponent<AdManager>();
            DontDestroyOnLoad(go);
        }

        // 广告位 ID 一律 Trim：Inspector 里从后台复制粘贴很容易带尾部空格，
        // 带空格的 ID 会让抖音侧直接判定参数非法（errMsg 为空、errCode=0）。
        if (!string.IsNullOrEmpty(this.douyinAppId))
        {
            mgr.AppId = this.douyinAppId.Trim();
        }

        if (!string.IsNullOrEmpty(this.douyinRewardAdId))
        {
            string reward = this.douyinRewardAdId.Trim();
            // 两个地方都能配广告位时，静默覆盖最容易出问题：
            // 广告位 ID 是绑定在当前小游戏 AppId 下的，拿别的小游戏的 ID 会直接报
            // createVideoAd:fail ... adUnitId is not exist in this microgame（errCode 1002）。
            if (mgr.videoAdIdList != null && mgr.videoAdIdList.Count > 0
                && !string.IsNullOrEmpty(mgr.videoAdIdList[0])
                && mgr.videoAdIdList[0].Trim() != reward)
            {
                Debug.LogWarning($"[广告] 激励视频广告位被 AppLovinController 覆盖：{mgr.videoAdIdList[0].Trim()} → {reward}，请确认该 ID 属于当前小游戏（AppId={mgr.AppId}）");
            }

            mgr.videoAdIdList = new List<string> { reward };
        }

        if (!string.IsNullOrEmpty(this.douyinInterAdId))
        {
            string inter = this.douyinInterAdId.Trim();
            if (mgr.interAdIdList != null && mgr.interAdIdList.Count > 0
                && !string.IsNullOrEmpty(mgr.interAdIdList[0])
                && mgr.interAdIdList[0].Trim() != inter)
            {
                Debug.LogWarning($"[广告] 插屏广告位被 AppLovinController 覆盖：{mgr.interAdIdList[0].Trim()} → {inter}，请确认该 ID 属于当前小游戏（AppId={mgr.AppId}）");
            }

            mgr.interAdIdList = new List<string> { inter };
        }
    }

    public void SetInterPlacement(placement p)
    {
        interPlacement = p;
    }

    public void SetRewardPlacement(placement p)
    {
        rewardPlacement = p;
    }

    /// <summary>插屏广告（抖音）。抖音无预加载概念，点击即展示；编辑器/非 WebGL 下不展示。</summary>
    public void ShowInterstitial()
    {
        // 激励视频还在播时不叠加插屏，避免抖音侧「已有广告在展示」报错
        if (rewardAdShowing)
        {
            return;
        }

        if (countdownInterTime > 0f)
        {
            return;
        }

        if (GameManager.Instance != null && GameManager.Instance.IsNoAds)
        {
            return;
        }

#if UNITY_EDITOR
        // 编辑器里没有抖音运行时，真实广告接口调不到。用一个占位面板模拟插屏，
        // 让「打开设置 → 出插屏 → 关闭 → 回到设置」这条交互能在编辑器里验收。
        // 冷却照常计时，保证连续开关设置不会重复弹。
        Debug.Log("[广告] 编辑器环境：展示模拟插屏（仅占位，不产生收益；真机走抖音真实插屏）");
        countdownInterTime = INTER_COUNTDOWN_TIME;
        InterstitialMock.Show();
        return;
#elif !UNITY_WEBGL
        Debug.Log("[广告] 非抖音小游戏环境，跳过插屏广告");
        return;
#else
        try
        {
            AppsFlyer.sendEvent(AppsFlyer.af_inters_ad_eligible, evenParams);
            FirebaseManager.Instance?.LogAnalyticsEvent(EventName.ad_inter_click, Parameter.placement, interPlacement);
            countdownInterTime = INTER_COUNTDOWN_TIME;
            AdManager.Instance?.ShowInterstitialAd();
        }
        catch (System.Exception e)
        {
            Debug.LogWarning("[广告] 插屏广告异常：" + e.Message);
        }
#endif
    }

    /// <summary>
    /// 激励视频广告（抖音）。
    /// 编辑器 / 非 WebGL 真机下直接发放奖励，保持原有调试体验；真机走抖音激励视频。
    /// </summary>
    public void ShowRewardedAd(UnityAction callback, UnityAction closeCallback = null, UnityAction failCallback = null)
    {
        if (GameManager.Instance != null && GameManager.Instance.IsNoAds)
        {
            callback?.Invoke();
            closeCallback?.Invoke();
            return;
        }

#if UNITY_EDITOR || !UNITY_WEBGL
        Debug.Log("[广告] 非抖音小游戏真机环境，直接发放激励奖励（调试模式）");
        callback?.Invoke();
        closeCallback?.Invoke();
        return;
#else
        // 上一次激励视频还没结束（用户连点按钮），直接拒绝本次请求，
        // 否则会覆盖掉上一次的回调，导致前一个奖励丢失。
        if (rewardAdShowing)
        {
            Debug.LogWarning("[广告] 激励视频正在播放，忽略本次请求");
            failCallback?.Invoke();
            return;
        }

        rewardAdShowing = true;
        rewardSuccessCallback = callback;
        rewardCloseCallback = closeCallback;
        rewardFailCallback = failCallback;

        try
        {
            AppsFlyer.sendEvent(AppsFlyer.af_rewarded_ad_eligible, evenParams);
            FirebaseManager.Instance?.LogAnalyticsEvent(EventName.ads_reward_click, Parameter.placement, rewardPlacement);

            AdManager.Instance?.ShowRewardedVideoAd(
                () =>
                {
                    // 先结算奖励，再统计与上报，避免回调里抛异常导致后续逻辑丢失
                    FinishRewardAd(true, null);
                    FirebaseManager.Instance?.LogAnalyticsEvent(EventName.ads_reward_complete, Parameter.placement, rewardPlacement);
                    DataManager.Instance.gameData.reward_ads_watched++;
                    DataManager.Instance.SaveGame();
                    AppsFlyer.sendEvent(AppsFlyer.af_rewarded_ad_completed, evenParams);
                },
                (err) => FinishRewardAd(false, err));
        }
        catch (System.Exception e)
        {
            Debug.LogWarning("[广告] 激励视频异常：" + e.Message);
            FinishRewardAd(false, e.Message);
        }
#endif
    }

    /// <summary>
    /// 统一收尾：保证「成功发奖 / 失败提示 / 关闭回调」三者只触发一次，
    /// 且任意一个回调内部抛异常都不会让广告状态卡在“播放中”。
    /// </summary>
    private void FinishRewardAd(bool success, string error)
    {
        rewardAdShowing = false;

        UnityAction successCb = rewardSuccessCallback;
        UnityAction closeCb = rewardCloseCallback;
        UnityAction failCb = rewardFailCallback;
        rewardSuccessCallback = null;
        rewardCloseCallback = null;
        rewardFailCallback = null;

        if (success)
        {
            try { successCb?.Invoke(); }
            catch (System.Exception e) { Debug.LogError("[广告] 发放奖励回调异常：" + e); }
        }
        else
        {
            Debug.LogWarning("[广告] 激励视频未看完/失败，不发放奖励：" + error);
            try { failCb?.Invoke(); }
            catch (System.Exception e) { Debug.LogError("[广告] 激励失败回调异常：" + e); }
        }

        try { closeCb?.Invoke(); }
        catch (System.Exception e) { Debug.LogError("[广告] 广告关闭回调异常：" + e); }
    }

    public void AppsflyerSentEventLevelAchieve()
    {
        evenParams.Add(AF_LEVEL, DataManager.Instance.gameData.levels_played.ToString());
        AppsFlyer.sendEvent(AppsFlyer.af_level_achieved, evenParams);
        evenParams.Clear();
    }
}

/// <summary>
/// 广告展示收入数据。
/// 原定义在旧版 AppLovinController 中，FirebaseManager.Log_ADS_RevenuePain 依赖此类型，
/// 故保留定义以维持引用完整（抖音小游戏收入上报可继续复用此结构）。
/// </summary>
[System.Serializable]
public class ImpressionData
{
    public string CountryCode;
    public string NetworkName;
    public string AdUnitIdentifier;
    public string Placement;
    public double Revenue;
    public string AdFormat;
}
