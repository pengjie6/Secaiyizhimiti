using System.Collections;
using UnityEngine;

/// <summary>
/// 游戏暂停后延时3秒展示插屏广告
/// </summary>
public class DelayShowInterAd : MonoBehaviour
{
    public float delayTime = 3f;
    private Coroutine delay;

    private void OnEnable()
    {
        if (delay != null)
        {
            StopCoroutine(delay);
        }
        Debug.Log($"游戏结束，{delayTime}秒后展示插屏广告");
        delay = StartCoroutine(ShowInterAd());
    }

    private void OnDisable()
    {
        if (delay != null)
        {
            Debug.Log("游戏继续，取消插屏广告展示");
            StopCoroutine(delay);
            delay = null;
        }
    }

   private IEnumerator ShowInterAd()
    {
        yield return new WaitForSecondsRealtime(delayTime);
        Debug.Log("计时结束，展示插屏广告");

        // AdManager 可能还没创建（初始场景尚未走到 AdManager.Start），
        // 直接 Instance.ShowInterstitialAd() 会空引用；插屏只是可选的收益点，空引用不应打断暂停流程。
        AdManager mgr = AdManager.Instance;
        if (mgr == null)
        {
            Debug.LogWarning("[插屏] 场景中没有 AdManager，跳过本次插屏");
            yield break;
        }

        mgr.ShowInterstitialAd();
    }
}
