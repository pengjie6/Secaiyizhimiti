using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Networking;

// 抖音小游戏 SDK（TTSDK）只在「抖音小游戏 WebGL 真机」环境提供，编辑器/其它平台编译时不引入。
// 与 AdManager.cs 中的 #if UNITY_WEBGL && !UNITY_EDITOR 保持一致。
#if UNITY_WEBGL && !UNITY_EDITOR
using TTSDK;
using TTSDK.UNBridgeLib.LitJson;
#endif

/*
 * 抖音平台广告
 */
#if UNITY_WEBGL && !UNITY_EDITOR
public class TikTokPlatform : IAdPlatform
{
    /// <summary>
    /// 是否向第三方（ecpm.xxhygames.com）上报 openid/机型等数据做 ECPM 与转化回传。
    /// 默认关闭：上面报会把用户信息发到外部服务器，抖音审核和隐私政策里必须申报，
    /// 确认是自己的后台、且已在上架材料里写明后再改成 true。
    /// </summary>
    public static bool EnableRemoteTracking = false;

    // 小游戏ID
    private readonly string miniAppid;

    // 激励视频
    private TTRewardedVideoAd rewardedVideoAd = null;
    private string videoAdId = "";
    private Action onRewardSuccess;
    private Action<string> onRewardFail;
    private float prevTimeScale = 1f;

    // 插屏广告
    private TTInterstitialAd interAdIns;
    private string interAdId = "";
    private float moduleStartTime;
    private float lastShowTime;

    // 插屏状态。抖音插屏实例是「一次性」的（展示完/出错后即销毁，下次必须重建），
    // 但如果广告位本身无效，重建只会一直 fail、把控制台刷满。所以这里做三点保护：
    //   1) 空广告位直接禁用，不再发请求；
    //   2) 加载失败后指数退避，冷却期内不再重建；
    //   3) 用 OnLoad 回调自己记 loaded，不单纯依赖 IsLoaded()（部分基础库下恒为 false）。
    private bool interLoaded;
    private bool interDisabled;
    private int interFailCount;
    private float interRetryTime;
    private const float INTER_RETRY_BASE = 30f;    // 首次失败冷却 30s
    private const float INTER_RETRY_MAX = 300f;    // 最长冷却 5 分钟

    // 运行环境缓存：抖音开发者工具（模拟器）没有真实广告素材，
    // 插屏 createInterstitialAd 一定 fail（errMsg 为空、errCode=0），
    // 这种环境下直接不发请求，避免把控制台刷成一片红、也避免误判成广告位配错。
    private bool isDevtoolsChecked;
    private bool isDevtools;

    // 埋点
    private readonly string ecpmURL = "https://ecpm.xxhygames.com/openid/openlog/insertlog";  // ECPM后台地址
    private readonly string conversionURL = "https://analytics.oceanengine.com/api/v2/conversion";   // 巨量引擎API接口

    private TTSystemInfo systemInfo;

    public TikTokPlatform(string appId, string videoAdId, string interAdId)
    {
        this.miniAppid = appId ?? "";
        this.videoAdId = videoAdId;
        this.interAdId = interAdId;
        if (string.IsNullOrEmpty(this.miniAppid))
        {
            // AppID 只用于 ECPM/转化回传，广告本身按广告位 ID 播放，不影响收益流程。
            Debug.Log("[抖音广告] 未填写小游戏 AppID，广告可正常播放，仅埋点上报不可用");
        }
        else if (EnableRemoteTracking && !this.miniAppid.EndsWith("07"))
        {
            // 只有开启回传时才需要 AppID 格式校验，否则这条警告纯属噪音
            Debug.LogWarning($"[抖音广告] AppID「{this.miniAppid}」格式可能不匹配回传接口，广告播放不受影响");
        }

        if (EnableRemoteTracking)
        {
            try
            {
                this.Login();
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[抖音广告] 埋点初始化失败（不影响广告）：{e.Message}");
            }
        }

        // 编辑器里 TT 接口是 mock，可能直接抛异常；真机上按正常流程创建。
        try
        {
            this.CreateRewardedVideoAd();
            this.CreateInterstitialAd();
        }
        catch (Exception e)
        {
            Debug.LogWarning($"[抖音广告] 初始化广告实例失败（真机上会自动重试）：{e.Message}");
        }

        moduleStartTime = Time.realtimeSinceStartup;
        lastShowTime = -30f;
    }


    #region 插屏广告

    /// 创建并播放插屏广告，在广告模块启动15s内不允许展示插屏广告，在任何地方调用API.GetStarkAdManager，就会启动广告模块
    /// 两个插屏广告展示间隔不能少于30s
    /// 插屏广告支持多实例。简单回调设置，插屏广告完成和错误的回调函数
    /// 插屏广告实例只支持展示一次，出现加载错误，或 展示成功，点击关闭按钮或视频广告外的其他地方，广告实例都会自动销毁。下一次需再次创建。
    /// 提供接口可以手动销毁
    /// 错误码由sdk传出，原因参考
    /// https://microapp.bytedance.com/docs/zh-CN/mini-game/develop/open-capacity/ads/tt-create-interstitial-ad
    public override void ShowInterstitialAd(string AdId)
    {
        Debug.Log("播放插屏广告");

        // 广告位变化时重建实例，避免继续使用旧广告位。
        // 注意 Trim：Inspector 里粘贴广告位 ID 经常带尾部空格，
        // 带空格的 ID 会让 tt.createInterstitialAd 直接 fail（errMsg 为空、errCode=0），很难排查。
        if (!string.IsNullOrEmpty(AdId))
        {
            string newId = AdId.Trim();
            if (this.interAdId != newId)
            {
                this.interAdId = newId;
                this.interFailCount = 0;
                this.interRetryTime = 0f;
                this.interDisabled = false;
                this.RemoveInterstitialAd();
            }
        }

        if (this.interDisabled)
        {
            Debug.LogWarning("[抖音广告] 插屏广告位未配置/不可用，本次跳过（不影响游戏流程）");
            return;
        }

        float now = Time.realtimeSinceStartup;
        if (now - moduleStartTime < 15f)
        {
            Debug.LogWarning("广告模块启动15秒内不能展示插屏广告");
            return;
        }
        if (now - lastShowTime < 30f)
        {
            float remainingTime = 30f - (now - lastShowTime);
            Debug.LogWarning($"两次插屏广告展示间隔需大于30秒，剩余时间: {remainingTime:F1} 秒");
            return;
        }

        if (interAdIns == null)
        {
            if (now < this.interRetryTime)
            {
                Debug.LogWarning($"[抖音广告] 插屏处于失败冷却中，{this.interRetryTime - now:F0} 秒后再试");
                return;
            }

            this.CreateInterstitialAd();
            if (this.interAdIns != null)
            {
                Debug.LogWarning("插屏广告开始加载，本次先不展示");
            }
            return;
        }

        // OnLoad 回调比 IsLoaded() 可靠：部分基础库版本下 IsLoaded() 恒为 false，
        // 只认它会导致插屏永远「尚未加载完成」。
        bool loaded = this.interLoaded;
        if (!loaded)
        {
            try
            {
                loaded = interAdIns.IsLoaded();
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[抖音广告] 查询插屏状态异常：{e.Message}");
            }
        }

        if (!loaded)
        {
            Debug.LogWarning("插屏广告尚未加载完成，本次跳过");
            return;
        }

        try
        {
            interAdIns.Show();
            lastShowTime = now;
            this.interLoaded = false; // 实例一次性，展示后即失效
        }
        catch (Exception e)
        {
            this.MarkInterstitialFailed($"Show 异常：{e.Message}");
        }
    }

    private void CreateInterstitialAd()
    {
        this.interAdId = (this.interAdId ?? string.Empty).Trim();
        if (this.interAdId.Length == 0)
        {
            this.interDisabled = true;
            this.interAdIns = null;
            Debug.LogWarning("[抖音广告] 未配置插屏广告位 ID，已禁用插屏广告");
            return;
        }

        // 开发者工具模拟器里没有真实广告素材，createInterstitialAd 必然失败。
        // 这不是配置问题，真机扫码才会真正拉起插屏，所以这里直接不发请求。
        if (this.IsDevtools())
        {
            this.interDisabled = true;
            this.interAdIns = null;
            Debug.LogWarning("[抖音广告] 当前运行在抖音开发者工具模拟器，模拟器不支持真实插屏，已跳过（真机扫码验证）");
            return;
        }

        // 冷却期内不重复创建，避免每次切关卡都发一次注定失败的请求
        if (Time.realtimeSinceStartup < this.interRetryTime)
        {
            return;
        }

        TTInterstitialAd ad;
        try
        {
            ad = TT.CreateInterstitialAd(new CreateInterstitialAdParam { InterstitialAdId = this.interAdId });
        }
        catch (Exception e)
        {
            this.MarkInterstitialFailed($"创建异常：{e.Message}");
            return;
        }

        if (ad == null)
        {
            this.MarkInterstitialFailed("创建返回 null");
            return;
        }

        this.interAdIns = ad;
        this.interLoaded = false;

        ad.OnClose += () =>
        {
            Debug.Log("插屏广告关闭");
            // 正常关闭说明广告位可用，把失败计数清零
            this.interFailCount = 0;
            this.interRetryTime = 0f;
            // 1.销毁实例
            this.RemoveInterstitialAd();
            // 2.重新创建新的广告实例
            try { this.CreateInterstitialAd(); }
            catch (Exception e) { Debug.LogWarning($"[抖音广告] 预创建插屏失败：{e.Message}"); }
            // 3.发送埋点
            this.SendGameAddiction();
        };
        ad.OnLoad += () =>
        {
            this.interLoaded = true;
            this.interFailCount = 0;
            this.interRetryTime = 0f;
            Debug.Log("插屏广告加载完成");
        };
        ad.OnError += (code, message) => this.MarkInterstitialFailed($"errCode={code}, errMsg={message}");

        try
        {
            ad.Load();
        }
        catch (Exception e)
        {
            this.MarkInterstitialFailed($"Load 异常：{e.Message}");
        }
    }

    /// <summary>
    /// 是否运行在抖音开发者工具（模拟器）里。
    /// tt.getSystemInfo().platform 在模拟器下为 "devtools"，真机为 "android" / "ios"。
    /// 拿不到结果时不缓存，等下一次再问，避免 SDK 未就绪时被误判成真机/模拟器。
    /// </summary>
    private bool IsDevtools()
    {
        if (this.isDevtoolsChecked)
        {
            return this.isDevtools;
        }

        try
        {
            TTSystemInfo info = TT.GetSystemInfo();
            string platform = info?.platform;
            string system = info?.system;
            if (string.IsNullOrEmpty(platform) && string.IsNullOrEmpty(system))
            {
                return false;
            }

            // 不同基础库版本下，模拟器可能报在 platform 也可能报在 system 上，两个都认
            this.isDevtools =
                string.Equals(platform, "devtools", StringComparison.OrdinalIgnoreCase) ||
                string.Equals(system, "devtools", StringComparison.OrdinalIgnoreCase);
            this.isDevtoolsChecked = true;
            Debug.Log($"[抖音广告] 运行平台：{platform} / {system}{(this.isDevtools ? "（开发者工具模拟器）" : "")}");
        }
        catch (Exception e)
        {
            Debug.LogWarning($"[抖音广告] 读取运行平台失败：{e.Message}");
        }

        return this.isDevtools;
    }

    /// <summary>
    /// 插屏失败统一收口：销毁实例 + 记录失败次数 + 指数退避。
    /// 抖音插屏失败不会影响游戏流程（插屏本来就是「有就展示」），
    /// 但无效广告位会导致每次切关卡都刷一屏红色错误，必须限流。
    /// </summary>
    private void MarkInterstitialFailed(string reason)
    {
        this.interLoaded = false;
        this.RemoveInterstitialAd();

        this.interFailCount++;
        float delay = Mathf.Min(INTER_RETRY_MAX,
            INTER_RETRY_BASE * Mathf.Pow(2f, Mathf.Min(this.interFailCount - 1, 4)));
        this.interRetryTime = Time.realtimeSinceStartup + delay;

        Debug.LogWarning(
            $"[抖音广告] 插屏加载失败（第 {this.interFailCount} 次，{delay:F0}s 后重试）：{reason}\n" +
            $"  广告位：{this.interAdId}\n" +
            "  排查顺序：① 广告位 ID 是否属于当前小游戏 AppId、类型是否为「插屏」；" +
            "② 抖音开发者工具模拟器不支持真实插屏拉取，请用真机扫码验证；" +
            "③ OpenAPI 里广告位是否已审核通过。");
    }

    private void RemoveInterstitialAd()
    {
        this.interLoaded = false;
        if (this.interAdIns == null)
        {
            return;
        }

        try
        {
            this.interAdIns.Destroy();
        }
        catch (Exception e)
        {
            Debug.LogWarning($"[抖音广告] 销毁插屏实例异常：{e.Message}");
        }

        this.interAdIns = null;
    }

    #endregion


    #region 侧边栏

    public override void NavigateToScene(Action onSuccess, Action<string> onFail)
    {
        var data = new JsonData { ["scene"] = "sidebar" };
        TT.NavigateToScene(data,
            () =>
            {
                Debug.Log("侧边栏唤起成功");
                onSuccess?.Invoke();
            },
            () => { },
            (errCode, errMsg) =>
            {
                onFail?.Invoke(errMsg);
                Debug.LogError($"侧边栏显示异常:{errCode}, {errMsg}");
            });
    }

    #endregion

    #region 激励视频
    public override void ShowRewardedVideoAd(string videoAdId, Action onSuccess, Action<string> onFail)
    {
        Debug.Log("播放激励视频广告");
        this.prevTimeScale = Time.timeScale > 0f ? Time.timeScale : 1f;
        Time.timeScale = 0; // 看广告需要暂停游戏

        // 广告位发生变化时必须重建实例，否则会继续播旧的广告位
        bool needRecreate = rewardedVideoAd == null || this.videoAdId != videoAdId;
        this.videoAdId = videoAdId;
        onRewardSuccess = onSuccess;
        onRewardFail = onFail;

        if (needRecreate)
        {
            this.DelRewardedVideoAd();
            try
            {
                this.CreateRewardedVideoAd();
            }
            catch (Exception e)
            {
                Debug.LogError($"[抖音广告] 创建激励视频异常：{e.Message}");
            }
        }

        if (rewardedVideoAd == null)
        {
            // 创建失败必须恢复暂停，否则游戏会一直卡在 timeScale=0
            var fail = onRewardFail;
            this.RestoreTimeScale();
            fail?.Invoke("激励视频创建失败");
            return;
        }

        try
        {
            rewardedVideoAd.Show();
        }
        catch (Exception e)
        {
            Debug.LogError($"[抖音广告] 展示激励视频异常：{e.Message}");
            var fail = onRewardFail;
            this.RestoreTimeScale();
            fail?.Invoke("激励视频展示失败");
        }
    }

    private void RestoreTimeScale()
    {
        onRewardSuccess = null;
        onRewardFail = null;
        Time.timeScale = prevTimeScale <= 0f ? 1f : prevTimeScale;
    }

    private void CreateRewardedVideoAd()
    {
        rewardedVideoAd = TT.CreateRewardedVideoAd(new CreateRewardedVideoAdParam() { AdUnitId = videoAdId });
        rewardedVideoAd.OnClose += (ended, count) =>
        {
            
            Debug.Log($"是否看完广告:{ended} 次数:{count}");
            var success = onRewardSuccess;
            var fail = onRewardFail;
            this.RestoreTimeScale();
            if (ended)
            {
                success?.Invoke();
                this.SendGameAddiction();
            }
            else
            {
                Debug.Log("广告未看完，不发放奖励");
                fail?.Invoke("广告未看完");
            }

            // 关闭广告后,创建新的实例（失败也不影响下次点击，下次会自动重建）
            this.DelRewardedVideoAd();
            try { this.CreateRewardedVideoAd(); }
            catch (Exception e) { Debug.LogWarning($"[抖音广告] 预创建激励视频失败：{e.Message}"); }
        };
        rewardedVideoAd.OnError += (errorCode, errorMessage) =>
        {
            this.DelRewardedVideoAd();
            var fail = onRewardFail;
            this.RestoreTimeScale();

            if (errorCode.ToString() == "1002")
            {
                // 1002 = adUnitId 不属于当前小游戏，或广告类型不匹配。
                // 广告位是绑在 AppId 下的，从别的工程复制 ID 过来就会命中这个错误。
                Debug.LogError($"[抖音广告] 激励视频广告位无效：adUnitId={videoAdId}（errCode 1002）。" +
                    "该 ID 不属于当前小游戏，或它不是「激励视频」类型。请到抖音开放平台 → 流量变现 → 广告位管理，" +
                    "为当前小游戏创建/核对激励视频广告位后再填入。");
            }
            else
            {
                Debug.LogError($"激励视频错误 errorCode: {errorCode}, message: {errorMessage}");
            }

            fail?.Invoke(string.IsNullOrEmpty(errorMessage) ? $"广告加载失败（{errorCode}）" : errorMessage);
            // 不在这里重建实例，避免广告位无效时反复创建；下次点击时 needRecreate 会自动重建
        };
    }

    private void DelRewardedVideoAd()
    {
        rewardedVideoAd?.Destroy();
        rewardedVideoAd = null;
    }

    #endregion


    #region 埋点

    private void Login()
    {
        // 1.获取系统信息
        systemInfo = TT.GetSystemInfo();
        if (systemInfo?.system == null)
            return;

        // 2.登录-获取临时登录凭证 
        TT.Login(this.onLoginSuccess, (errMsg) =>
        {
            Debug.LogError("登录失败:" + errMsg);
        }, true);
        // 3.初始化埋点
        this.InitMaidian();
    }

    private void onLoginSuccess(string code, string anonymousCode, bool isLogin)
    {
        // 2.1获取用户的基本信息
        TT.GetUserInfo((ref TTUserInfo scUserInfo) => this.onGetUserInfo(ref scUserInfo, code, anonymousCode),
            (msg) =>
            {
                Debug.LogError($"用户信息获取失败: {msg}");
            });
    }

    private void onGetUserInfo(ref TTUserInfo scUserInfo, string code, string anonymousCode)
    {
        // 2.2向ECPM后台上传设备信息
        Debug.Log(scUserInfo);
        AdManager.Instance.StartCoroutine(this.SendOpenIdLog(
            miniAppid, scUserInfo.nickName, code, anonymousCode, systemInfo, (success, res) =>
            {
                if (success && res.d != null && res.d.user != null && !string.IsNullOrEmpty(res.d.user.openid))
                {
                    string useropenid = res.d.user.openid;
                    Debug.Log("openidlog==succ== " + res);
                    string currentDate = DateTime.UtcNow.ToString("o");
                    PlayerPrefs.SetString(miniAppid + TT.GetSystemInfo().model, currentDate);
                }
                else
                {
                    Debug.Log("openidlog==fail== " + res);
                }
            }));
    }

    private IEnumerator SendOpenIdLog(string appid, string nickName, string code, string anonymousCode, TTSystemInfo sysinfores, Action<bool, OpenIdResponse> callback)
    {
        var query = $"?appid={Uri.EscapeDataString(appid)}" +
                    $"&nickName={Uri.EscapeDataString(nickName)}" +
                    $"&code={Uri.EscapeDataString(code)}" +
                    $"&anonymousCode={Uri.EscapeDataString(anonymousCode)}" +
                    $"&system={Uri.EscapeDataString(sysinfores.system)}" +
                    $"&platform={Uri.EscapeDataString(sysinfores.platform)}" +
                    $"&brand={Uri.EscapeDataString(sysinfores.brand)}" +
                    $"&modelx={Uri.EscapeDataString(sysinfores.model)}" +
                    $"&version={Uri.EscapeDataString(sysinfores.ttVersion)}" +
                    $"&SDKVersion={Uri.EscapeDataString(sysinfores.sdkVersion)}" +
                    $"&appName={Uri.EscapeDataString(sysinfores.hostName)}";

        var www = UnityWebRequest.Get(this.ecpmURL + query);
        yield return www.SendWebRequest();
        if (www.result == UnityWebRequest.Result.ConnectionError || www.result == UnityWebRequest.Result.ProtocolError)
        {
            Debug.Log("openidlog==fail== " + www.error);
            callback(false, null);
        }
        else
        {
            try
            {
                var response = JsonUtility.FromJson<OpenIdResponse>(www.downloadHandler.text);
                callback(true, response);
            }
            catch (Exception ex)
            {
                Debug.LogError("SendOpenIdLog ERROR：" + ex.Message);
                callback(false, null);
            }
        }
    }

    private void InitMaidian()
    {
        // 3.1获取小游戏启动时的参数
        var launchOptions = TT.GetLaunchOptionsSync();
        Debug.Log($"小游戏启动参数: {launchOptions}");
        if (launchOptions == null || launchOptions.Query == null || !launchOptions.Query.ContainsKey("ad_params"))
        {
            Debug.LogWarning($"小游戏:{miniAppid}没添加埋点参数");
            return;
        }

        string decodedString = Uri.UnescapeDataString(launchOptions.Query["ad_params"]);
        AdParamsData jsonval = JsonUtility.FromJson<AdParamsData>(decodedString);
        string clickid = jsonval?.log_extra?.clickid;
        if (string.IsNullOrEmpty(clickid))
        {
            Debug.LogWarning($"小游戏:{miniAppid}没点击事件埋点");
            return;
        }

        Debug.Log($"clickid: {clickid}");
        PlayerPrefs.SetString(miniAppid + "ClickId", clickid);
        if (!CanClaimReward(miniAppid + "Active"))
        {
            Debug.LogWarning($"小游戏:{miniAppid}奖励已领取，无法重复领取");
            return;
        }

        // 3.2 API上报激活数据
        long timenow = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds();
        AdManager.Instance.StartCoroutine(SendConversionRequest(
            "active", clickid, timenow,
            (success, response) =>
            {
                Debug.Log($"激活埋点事件==={(success ? "success" : "fail")}");
                Debug.Log($"激活结果={response}");
            }
        ));
        string currentDate = DateTime.UtcNow.ToString("o");
        PlayerPrefs.SetString(miniAppid + "Active", currentDate);
    }

    /*是否允许领取奖励*/
    private bool CanClaimReward(string key)
    {
        string lastClaimDateStr = PlayerPrefs.GetString(miniAppid + key);
        if (string.IsNullOrEmpty(lastClaimDateStr))
        {
            return true;
        }

        if (!DateTime.TryParse(lastClaimDateStr, out DateTime lastClaimDate))
        {
            return true;
        }
        DateTime oneMonthAgo = DateTime.Now.AddMonths(-1);
        return lastClaimDate < oneMonthAgo;
    }

    /// <summary>
    /// API上报关键行为
    /// </summary>
    private void SendGameAddiction()
    {
        string clickid = PlayerPrefs.GetString(miniAppid + "ClickId");
        if (string.IsNullOrEmpty(clickid))
        {
            Debug.LogWarning($"小游戏:{miniAppid}没点击事件埋点");
            return;
        }

        long timenow = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds();
        AdManager.Instance.StartCoroutine(SendConversionRequest(
                "game_addiction", clickid, timenow,
                (success, response) =>
                {
                    Debug.Log($"埋点事件===={(success ? "success" : "fail")}");
                    Debug.Log($"关键行为结果={response}");
                }
            ));
        Debug.Log("已触发激活埋点");
    }

    /// <summary>
    /// 转化回传 API
    /// </summary>
    /// <param name="eventType">回传的事件：</param>
    /// <param name="clickid">clickid 参数</param>
    /// <param name="timestamp">事件发生的毫秒级时间戳</param>
    /// <param name="callback"></param>
    /// https://event-manager.oceanengine.com/docs/8650/app_api_docs
    /// <returns></returns>
    public IEnumerator SendConversionRequest(string eventType, string clickid, long timestamp, Action<bool, string> callback)
    {
        var data = new ConversionData
        {
            event_type = eventType,
            context = new Context { ad = new Ad { callback = clickid } },
            timestamp = timestamp
        };

        string json = JsonUtility.ToJson(data);
        byte[] postData = System.Text.Encoding.UTF8.GetBytes(json);

        Dictionary<string, string> headers = new Dictionary<string, string>();
        headers.Add("Content-Type", "application/json");

        using var www = new UnityWebRequest(conversionURL, "POST");
        www.uploadHandler = new UploadHandlerRaw(postData);
        www.downloadHandler = new DownloadHandlerBuffer();
        foreach (var header in headers)
        {
            www.SetRequestHeader(header.Key, header.Value);
        }
        yield return www.SendWebRequest();
        if (www.result == UnityWebRequest.Result.ConnectionError || www.result == UnityWebRequest.Result.ProtocolError)
        {
            callback(false, www.error);
        }
        else
        {
            callback(true, www.downloadHandler.text);
        }
    }
    public override void ShareGame(Action<bool> callBack)
    {
        // 通用分享
        JsonData shareJson = new JsonData();
        shareJson["channel"] = "video";
        shareJson["title"] = "Some Title";
        shareJson["extra"] = new JsonData();
        shareJson["extra"]["videoPath"] = "/xxx/xxx.mp4";//录屏分享的话，路径是 OnRecordComplete 拿到的路径
        JsonData videoTopics = new JsonData();
        videoTopics.SetJsonType(JsonType.Array);
        videoTopics.Add("Some Topic1");
        videoTopics.Add("Some Topic2");
        shareJson["extra"]["videoTopics"] = videoTopics;
        shareJson["extra"]["hashtag_list"] = videoTopics;

        Debug.Log($"ShareAppMessageBtnClicked jsonData: {videoTopics.ToJson()}");
        TT.ShareAppMessage(videoTopics, (data) =>
        {
            callBack?.Invoke(true);
            Debug.Log($"ShareAppMessage success: {videoTopics.ToJson()}");//
        },
            (errMsg) =>
            {
                callBack?.Invoke(false);
                Debug.Log($"ShareAppMessage failed: {errMsg}");
            },
            () =>
            {
                callBack?.Invoke(false);
                Debug.Log($"ShareAppMessage cancel");
            });
    }

    #endregion
}

#else // 编辑器 / 非抖音小游戏平台：提供可编译的空实现，避免 TTSDK 缺失导致编译失败

/*
 * 抖音平台广告（占位实现：非抖音小游戏环境下广告逻辑不可用，但保证工程可正常编译运行）
 */
public class TikTokPlatform : IAdPlatform
{
    public TikTokPlatform(string appId, string videoAdId, string interAdId)
    {
        Debug.Log("[抖音广告] 当前非抖音小游戏(WebGL)环境，广告接口为空实现");
    }

    public override void NavigateToScene(Action onSuccess, Action<string> onFail)
    {
        onFail?.Invoke("当前环境不支持抖音侧边栏");
    }

    public override void ShowRewardedVideoAd(string adId, Action onSuccess, Action<string> onFail)
    {
        onFail?.Invoke("当前环境不支持抖音激励视频广告");
    }

    public override void ShowInterstitialAd(string adId)
    {
        Debug.Log("[抖音广告] 当前环境不支持抖音插屏广告");
    }

    public override void ShareGame(Action<bool> callBack)
    {
        callBack?.Invoke(false);
    }
}

#endif // UNITY_WEBGL && !UNITY_EDITOR