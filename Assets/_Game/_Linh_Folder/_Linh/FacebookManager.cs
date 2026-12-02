using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Facebook.Unity;

public class FacebookManager : MonoBehaviour
{
    // TODO: +++++ Change AppName In FacebookSetting
    private string m_FacebookID;

    private void Awake()
    {
        DontDestroyOnLoad(gameObject);
    }

    private void Start()
    {
#if UNITY_WEBGL && !UNITY_EDITOR
        // 抖音/微信小游戏没有真实的浏览器 DOM。
        // Facebook SDK 的 FBUnity.init() 内部会执行：
        //   var body = document.getElementsByTagName("body")[0];
        //   body.insertBefore(fbroot, body.children[0]);
        // 小游戏的模拟 DOM 里 createElement 返回的不是合法 Node，
        // 于是抛 "Failed to execute 'insertBefore' on 'Node': parameter 1 is not of type 'Node'"，
        // 随后 UnityPlugin 以 quit: status 1 结束引擎。
        // 小游戏平台不使用 Facebook 登录，这里直接跳过初始化。
        Debug.Log("[Facebook] 小游戏/WebGL 平台跳过 Facebook 初始化（无浏览器 DOM）");
#else
        if (!FB.IsInitialized)
        {
            // Initialize the Facebook SDK
            FB.Init(InitCallback, OnHideUnity);
        }
        else
        {
            // Already initialized, signal an app activation App Event
            FB.ActivateApp();
        }
#endif
    }
    private void InitCallback()
    {
        if (FB.IsInitialized)
        {
            // Signal an app activation App Event
            FB.ActivateApp();
            Debug.Log("INIT success");
            if (FB.IsLoggedIn)
            {
                Debug.Log("FB is LoggedIn");
                Authenticate(false);
            }
        }
        else
        {
            Debug.Log("Failed to Initialize the Facebook SDK");
        }
    }

    private void OnHideUnity(bool isGameShown)
    {
        if (!isGameShown)
        {
            // Pause the game - we will need to hide
            Time.timeScale = 0;
        }
        else
        {
            // Resume the game - we're getting focus again
            Time.timeScale = 1;
        }
    }
    void Authenticate(bool showLoading = true)
    {
        if (showLoading)
        {
            //ShowFBLoading();
        }
        m_FacebookID = Facebook.Unity.AccessToken.CurrentAccessToken.UserId;
        //GetMyInfo();
    }

}
