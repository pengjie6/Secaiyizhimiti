using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
// 抖音小游戏 SDK（TTSDK）只在 WebGL 真机提供，编辑器/其它平台不编译相关代码
#if UNITY_WEBGL && !UNITY_EDITOR
using TTSDK;
using TTSDK.UNBridgeLib.LitJson;
#endif

public class cebian : MonoBehaviour
{
    //前往按钮
    public Button btn_Go;


    private void Start()
    {
        //检查是否支持侧边栏功能
        //CheckSideBarSupport();
        if (btn_Go != null)
        {
            btn_Go.onClick.AddListener(NavigateToSideBar);
        }
    }

    /// <summary>
    /// 跳转到侧边栏
    /// </summary>
    public void NavigateToSideBar()
    {
        NavigateToSideBarStatic();
    }

    /// <summary>
    /// 跳转到抖音侧边栏（静态入口，供 CebianPanel 等复用）
    /// </summary>
    public static void NavigateToSideBarStatic()
    {
#if UNITY_WEBGL && !UNITY_EDITOR
        try
        {
            var data = new JsonData
            {
                ["scene"] = "sidebar",
            };
            TT.NavigateToScene(data, () =>
            {
                Debug.Log("navigate to scene success");
            }, () =>
            {
                Debug.Log("navigate to scene complete");
            }, (errCode, errMsg) =>
            {
                Debug.Log($"navigate to scene error, errCode:{errCode}, errMsg:{errMsg}");
            });
        }
        catch (System.Exception e)
        {
            Debug.LogError("跳转到侧边栏异常: " + e.Message);
        }
#else
        Debug.Log("跳转到侧边栏：当前非抖音小游戏环境，已忽略");
#endif
    }
}
