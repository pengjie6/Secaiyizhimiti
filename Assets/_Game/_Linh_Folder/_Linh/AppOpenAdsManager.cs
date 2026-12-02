using UnityEngine;

/// <summary>
/// 开屏广告管理器（空实现）
///
/// 本项目已移除 GoogleMobileAds 广告 SDK，统一使用抖音小游戏广告。
/// 抖音小游戏不提供开屏(AOA)广告，因此此类保留原有类名与 public 调用签名，
/// 内部全部改为空实现，保证 FirebaseManager 等既有调用点编译与运行不报错。
/// </summary>
public class AppOpenAdsManager : MonoBehaviour
{
    public const float AOA_RELOAD_TIME = 15f;

    private static AppOpenAdsManager instance;

    private bool isCanOpen = false;

    public bool IsCanOpenAOA
    {
        get { return isCanOpen; }
        set { isCanOpen = value; }
    }

    public static AppOpenAdsManager Instance
    {
        get
        {
            if (instance == null)
            {
                instance = FindObjectOfType<AppOpenAdsManager>();
            }

            if (instance == null)
            {
                GameObject go = new GameObject("AppOpenAdsManager");
                instance = go.AddComponent<AppOpenAdsManager>();
            }

            return instance;
        }
    }

    /// <summary>抖音小游戏无开屏广告，始终不可用</summary>
    public bool IsAdAvailable
    {
        get { return false; }
    }

    private void Awake()
    {
        DontDestroyOnLoad(gameObject);
    }

    public void LoadAd()
    {
        // 抖音小游戏无开屏广告：空实现
    }

    public void ResetTimeAOA()
    {
        // 空实现
    }

    public void WaitShowAOAInSecond(float seconds)
    {
        // 抖音小游戏无开屏广告：空实现
    }
}
