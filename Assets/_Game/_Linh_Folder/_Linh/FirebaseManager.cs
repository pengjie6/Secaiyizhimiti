// Firebase 的托管 DLL 在 PluginImporter 里不勾选 WebGL（无 WebGL 原生库），
// 构建 WebGL 时程序集会被排除，这里必须把 Firebase 相关代码编译掉，否则报 CS0246。
#if !UNITY_WEBGL
using Firebase.Analytics;
using Firebase.RemoteConfig;
#endif
using UnityEngine;
using UnityEngine.Events;
using System;
using System.Globalization;
using System.Collections;

public enum EventName
{
    checkpoint_start_,
    checkpoint_end_,

    checkpoint_bonus_start_,
    checkpoint_bonus_end_,

    ads_reward_offer,
    ads_reward_click,
    ads_reward_show,
    ads_reward_fail, 
    ads_reward_complete,

    ad_inter_fail,
    ad_inter_load,
    ad_inter_show,
    ad_inter_click,

    level_start,
    level_complete,
    level_fail,

    level_start_bonus,
    level_complete_bonus,

    level_bonus_offer,
    level_bonus_click,
    level_bonus_complete,

    skip_level_click,
    skip_level_show,
    skip_level_complete,

    hint_bonus_level_offer,
    hint_bonus_level_show,
    hint_bonus_level_complete,

    skip_bonus_level_offer,
    skip_bonus_level_show,
    skip_bonus_level_complete,

    ad_impression_abi,
    ads_impression,

    //new Logic
    g_checkpoint_start_,
    g_checkpoint_end_,

    g_gameplay_sort_offer_,
    g_gameplay_sort_skip_,
    g_gameplay_sort_click_,
    g_gameplay_sort_show_,
    g_gameplay_sort_complete_,

    g_level_start,
    g_level_fail,
    g_level_complete,


    g_sortgame_level_start_,
    g_sortgame_level_complete_,

    g_gameplay_booster,

    g_rewarded_ads_offers,
    g_rewarded_ads_clicks,
    g_rewarded_ads_show,
    g_rewarded_ads_completed,

    g_special_offers_show,
    g_special_offers_click,
    g_special_offers_completed,
}

public enum PropertyName
{
    days_played,
    paying_type,
    level_played,
    level_played_1stday,
}

public enum Parameter
{
    level,
    placement,

    ad_platform,
    ad_source,
    ad_unit_name,
    currency,
    country_code,
    ad_format,
    ads,
    value,
    type,
    time,
    booster,
    item_ID,
}

public enum levelType
{
    normal, 
    paint, 
    sort,
}

public enum Booster
{
    skip,
    hint,
}

//reward placement
public enum placement
{
    Bonus_level_offer,
    Bonus_level_hint,
    Bonus_level_skip,
    Level_skip,
    Endgame_Level_Skip,
    Bonus_level_victory,
    Level_Complete,
    Level_Failed,
    Popup_Bonus_Level_Sellect,
    Btn_replay_ingame,
    Sort_level_complete,
    Receive_item_EndGame,
    Receive_Special_item,
    Receive_Explode_item,
    Setting_open,       // 打开设置面板时展示的插屏广告
}

public enum value
{
    yes,
    no,
}

public class FirebaseManager : MonoBehaviour 
{
    private static FirebaseManager m_Instance = null;
    private bool IsLoaded = false;
    public static FirebaseManager Instance {
        get {
            return m_Instance;
        }
    }
    private FirebaseAnalytics m_FirebaseAnalyticsManager;
    private FirebaseRemoteConfigManager m_FirebaseRemoteConfig;
#if !UNITY_WEBGL
    Firebase.DependencyStatus dependencyStatus = Firebase.DependencyStatus.UnavailableOther;
#endif
    // 配置缺失 / 解析失败时置位，避免原生层每次创建 App 都刷错误日志
    private bool m_FirebaseUnavailable = false;

    private void Awake() {
        m_Instance = this;
        DontDestroyOnLoad(gameObject);
        Init();
    }
    public void Init() {
        if (m_FirebaseAnalyticsManager == null) {
            m_FirebaseAnalyticsManager = new FirebaseAnalytics();
        }
        if (m_FirebaseRemoteConfig == null) {
            m_FirebaseRemoteConfig = new FirebaseRemoteConfigManager();
        }
        Debug.Log("Start Config");

#if UNITY_WEBGL
        // 抖音小游戏(WebGL) 没有 Firebase 原生库，SDK 不参与编译。
        // 这里直接把 Firebase 标记为不可用：IsFirebaseReady() 恒为 false，所有埋点走空实现，
        // 远程配置保持 FirebaseRemoteConfigManager 里的默认值。
        m_FirebaseUnavailable = true;
        Debug.Log("[Firebase] WebGL 平台跳过 Firebase 初始化（SDK 不支持 WebGL），埋点与远程配置使用默认值");
#else

        // 关键：先用 .NET 读取 google-services 配置，再手动创建默认 App。
        // Firebase 原生层自己读 StreamingAssets 时，工程路径含中文（非 ASCII）会打不开文件，
        // 于每次创建 App 都报 "Unable to load Firebase app options (...)"，并把后续所有埋点刷成错误。
        string createError;
        if (!TryCreateDefaultApp(out createError)) {
            m_FirebaseUnavailable = true;
            Debug.LogWarning("[Firebase] 未找到可用的 google-services 配置，本次运行关闭 Firebase 埋点与远程配置。" +
                (string.IsNullOrEmpty(createError) ? "" : "（" + createError + "）"));
        }

        Firebase.FirebaseApp.CheckAndFixDependenciesAsync().ContinueWith(task => {
            if (task.IsFaulted) {
                m_FirebaseUnavailable = true;
                Debug.LogWarning("[Firebase] 依赖检查异常：" +
                    (task.Exception == null ? "unknown" : task.Exception.GetBaseException().Message));
                return;
            }
            dependencyStatus = task.Result;
            if (dependencyStatus == Firebase.DependencyStatus.Available) {
                if (m_FirebaseUnavailable) return;
                InitializeFirebase();
            }
            else {
                m_FirebaseUnavailable = true;
                Debug.LogWarning("[Firebase] 依赖不可用：" + dependencyStatus);
            }
        });
#endif
    }

    /// <summary>
    /// 用托管代码读配置再交给原生解析，绕开原生层按 ANSI 打开 StreamingAssets 的问题。
    /// 仅编辑器 / PC 平台需要，Android、iOS 的配置由原生资源自行读取。
    /// </summary>
    private bool TryCreateDefaultApp(out string error) {
        error = null;
#if UNITY_EDITOR || UNITY_STANDALONE
        string[] fileNames = { "google-services-desktop.json", "google-services.json" };
        foreach (string fileName in fileNames) {
            string path = System.IO.Path.Combine(Application.streamingAssetsPath, fileName);
            try {
                if (!System.IO.File.Exists(path)) continue;
                string json = System.IO.File.ReadAllText(path, System.Text.Encoding.UTF8);
                Firebase.AppOptions options = Firebase.AppOptions.LoadFromJsonConfig(json);
                if (options == null) {
                    error = "配置解析失败：" + fileName;
                    continue;
                }
                Firebase.FirebaseApp.Create(options);
                Debug.Log("[Firebase] 已按 " + fileName + " 创建默认 App");
                return true;
            }
            catch (Exception e) {
                error = fileName + "：" + e.GetType().Name + " " + e.Message;
            }
        }
        return false;
#else
        return true;
#endif
    }

    private void InitializeFirebase() {
        IsLoaded = true;
        m_FirebaseRemoteConfig.SetupDefaultConfigs();
        m_FirebaseRemoteConfig.FetchData(
        () => 
        {
            Debug.Log("Fetch Remote Success");
            m_FirebaseRemoteConfig.InitData();

            if (DataManager.Instance?.gameData.isFirstOpen == true && FirebaseRemoteConfigManager.m_AOA_first_open)  // nếu là ng chơi mới và mở lần đầu  
            {
                AppOpenAdsManager.Instance.WaitShowAOAInSecond(3f);
            }
            else if (DataManager.Instance?.gameData.isFirstOpen == false && FirebaseRemoteConfigManager.m_Enable_AOA) // nếu k là ng chơi mới và mở Aoa
            {
                AppOpenAdsManager.Instance.WaitShowAOAInSecond(3f);
            }
        });
    }

    public bool IsFirebaseReady() {
        return IsLoaded && !m_FirebaseUnavailable;
    }
    public void LogAnalyticsEvent(string eventName) {
        if (IsFirebaseReady()) {
            m_FirebaseAnalyticsManager.LogEvent(eventName);
        }
    }
    public void LogAnalyticsEvent(string eventName, string eventParamete, double eventValue) {
        if (IsFirebaseReady()) {
            m_FirebaseAnalyticsManager.LogEvent(eventName, eventParamete, eventValue);
        }
    }    

    public void LogAnalyticsEvent(string eventName, string eventParamete, int eventValue) {
        if (IsFirebaseReady()) {
            m_FirebaseAnalyticsManager.LogEvent(eventName, eventParamete, eventValue);
        }
    }    
    
    public void LogAnalyticsEvent(string eventName, string eventParamete, string eventValue) {
        if (IsFirebaseReady()) {
            m_FirebaseAnalyticsManager.LogEvent(eventName, eventParamete, eventValue);
        }
    }

    public void LogAnalyticsEvent(object eventName, object eventParamete, object eventValue) {
        try
        {
            if (IsFirebaseReady())
            {
                m_FirebaseAnalyticsManager.LogEvent(eventName.ToString(), eventParamete.ToString(), eventValue.ToString());
                Debug.Log(eventName + " | " + eventParamete + " | " + eventValue);
            }
        }catch (System.Exception)
        {

        }
        
    }

#if !UNITY_WEBGL
    public void LogAnalyticsEvent(string eventName, Firebase.Analytics.Parameter[] paramss) {
        try
        {
            if (IsFirebaseReady())
            {
                m_FirebaseAnalyticsManager.LogEvent(eventName, paramss);
            }
        }
        catch(System.Exception)
        {

        }
    }
#endif

    public void LogCheckPoint(string eventname,string level, levelType type)
    {
        try
        {
            if (IsFirebaseReady())
            {
#if !UNITY_WEBGL
                Firebase.Analytics.Parameter[] paramss = new Firebase.Analytics.Parameter[] {
                    new Firebase.Analytics.Parameter(Parameter.level.ToString(), level),
                    new Firebase.Analytics.Parameter(Parameter.type.ToString(), type.ToString()),
                };
                LogAnalyticsEvent(eventname, paramss);
#endif
            }
            Debug.Log(eventname + " | " + Parameter.level.ToString() + level + " | " + Parameter.type.ToString() + type);
        }
        catch (System.Exception)
        {
        }
    }

    public void LogLevelComplete(string eventname,string level, float time)
    {
        try
        {
            if (IsFirebaseReady())
            {
#if !UNITY_WEBGL
                Firebase.Analytics.Parameter[] paramss = new Firebase.Analytics.Parameter[] {
                    new Firebase.Analytics.Parameter(Parameter.level.ToString(), level),
                    new Firebase.Analytics.Parameter(Parameter.time.ToString(), time.ToString()),
                };
                LogAnalyticsEvent(eventname, paramss);
#endif
            }
            Debug.Log(eventname + " | " + Parameter.level.ToString() + level + " | " + Parameter.time.ToString() + time);

        }
        catch (System.Exception)
        {
        }
    }

    public void LogGameBooster(Booster booster, string level)
    {
        try
        {
            if (IsFirebaseReady())
            {
#if !UNITY_WEBGL
                Firebase.Analytics.Parameter[] paramss = new Firebase.Analytics.Parameter[] {
                    new Firebase.Analytics.Parameter(Parameter.booster.ToString(), booster.ToString()),
                    new Firebase.Analytics.Parameter(Parameter.type.ToString(), level.ToString()),
                };
                LogAnalyticsEvent(EventName.g_gameplay_booster.ToString(), paramss);
#endif
            }
            Debug.Log(EventName.g_gameplay_booster.ToString() + booster + " | " + Parameter.booster.ToString() + " | " + Parameter.level.ToString() + level );
        }
        catch (System.Exception)
        {
        }
    }

    #region ADS RevenuePain
    /// <summary>
    /// Send theo event của Max Manager (Log doanh thu từ mỗi quảng cáo)
    /// </summary>
    /// <param name="data"></param>
    public void Log_ADS_RevenuePain(ImpressionData data)
    {
        try
        {
            if (IsFirebaseReady())
            {
#if !UNITY_WEBGL
                Firebase.Analytics.Parameter[] AdParameters = {
             new Firebase.Analytics.Parameter(Parameter.ad_platform.ToString(), "applovin"),
             new Firebase.Analytics.Parameter(Parameter.ad_source.ToString(), data.NetworkName),
             new Firebase.Analytics.Parameter(Parameter.ad_unit_name.ToString(), data.AdUnitIdentifier),
             new Firebase.Analytics.Parameter(Parameter.currency.ToString(), "USD"),
             new Firebase.Analytics.Parameter(Parameter.value.ToString(), data.Revenue),
             new Firebase.Analytics.Parameter(Parameter.placement.ToString(), data.Placement),
             new Firebase.Analytics.Parameter(Parameter.country_code.ToString(), data.CountryCode),
             new Firebase.Analytics.Parameter(Parameter.ad_format.ToString(), data.AdFormat),
             };
                LogAnalyticsEvent(EventName.ad_impression_abi.ToString(), AdParameters);
                LogAnalyticsEvent(EventName.ads_impression.ToString(), AdParameters);
#endif
            }
        }
        catch (System.Exception)
        {

        }
        
    }
    #endregion

    public void OnSetUserProperty()
    {
        //Nếu là bản DevelopmentBuild hoặc UnityEditor thì ko bắn UserProperty lên
        if (!Debug.isDebugBuild && !Application.isEditor)
        {

            //int days = (int)DateTime.Now.Subtract(new DateTime(1970, 1, 1)).TotalDays - DataManager.Instance.gameData.timeInstall;

            //Retention của user, 0 tương ứng D0, 7 tương ứng D7
            //SetUserProperty(PropertyName.days_played.ToString(), ((int)days).ToString());

            //Số reward đã hoàn thành
            SetUserProperty(PropertyName.paying_type.ToString(), DataManager.Instance.gameData.reward_ads_watched.ToString());

            //Số ngày user đã chơi, khác với Retention.Nếu user cài ở D0 và 7 ngày sau mới chơi thì retention là D7 còn days_played là 2
            SetUserProperty(PropertyName.days_played.ToString(), (DataManager.Instance.gameData.days_played).ToString());

            //Số level mà người chơi đã chơi
            SetUserProperty(PropertyName.level_played.ToString(), DataManager.Instance.gameData.levels_played.ToString());

            //Số level người chơi đã chơi ở ngày đầu tiên
            if(DataManager.Instance.gameData.days_played==2&& DataManager.Instance.gameData.levels_played_first_day == 0)
            {
                DataManager.Instance.gameData.levels_played_first_day = DataManager.Instance.gameData.levels_played;
                DataManager.Instance.SaveGame();
            }
            if (DataManager.Instance.gameData.days_played > 1)
            {
                SetUserProperty(PropertyName.level_played_1stday.ToString(), DataManager.Instance.gameData.levels_played_first_day.ToString());
            }
        }
    }

    public void SetUserProperty(string propertyName, string property) {
        if (IsFirebaseReady()) {
            m_FirebaseAnalyticsManager.SetUserProperty(propertyName, property);
        }
    }
}
