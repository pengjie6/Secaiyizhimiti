using UnityEngine;

public static class Vibration
{

#if UNITY_ANDROID && !UNITY_EDITOR
    public static AndroidJavaClass unityPlayer = new AndroidJavaClass("com.unity3d.player.UnityPlayer");
    public static AndroidJavaObject currentActivity = unityPlayer.GetStatic<AndroidJavaObject>("currentActivity");
    public static AndroidJavaObject vibrator = currentActivity.Call<AndroidJavaObject>("getSystemService", "vibrator");
#else
    public static AndroidJavaClass unityPlayer;
    public static AndroidJavaObject currentActivity;
    public static AndroidJavaObject vibrator;
#endif

    public static void Vibrate()
    {
        if (isAndroid())
            vibrator.Call("vibrate");
        else
            FallbackVibrate(30);
    }


    public static void Vibrate(long milliseconds)
    {
        if (isAndroid())
            vibrator.Call("vibrate", milliseconds);
        else
            FallbackVibrate(milliseconds);
    }

    public static void Vibrate(long[] pattern, int repeat)
    {
        if (isAndroid())
            vibrator.Call("vibrate", pattern, repeat);
        else
            FallbackVibrate(pattern != null && pattern.Length > 0 ? pattern[0] : 30);
    }

    public static bool HasVibrator()
    {
        return isAndroid();
    }

    public static void Cancel()
    {
        if (isAndroid())
            vibrator.Call("cancel");
    }

    /// <summary>
    /// 非 Android 平台（iOS / 抖音小游戏 WebGL）的兜底震动。
    /// 注意：UnityEngine.Handheld 在 WebGL 平台不存在，必须用条件编译隔离，否则打包报 CS0103。
    /// </summary>
    private static void FallbackVibrate(long milliseconds)
    {
#if UNITY_IOS && !UNITY_EDITOR
        Handheld.Vibrate();
#elif UNITY_WEBGL && !UNITY_EDITOR
        // 抖音小游戏只支持「短震动 / 长震动」：数值小于 1000 视为短震动，否则长震动。
        try
        {
            TTSDK.TT.Vibrate(new long[] { milliseconds <= 0 ? 30 : milliseconds }, -1);
        }
        catch (System.Exception)
        {
            // 宿主不支持震动时忽略，不影响游戏流程
        }
#endif
    }

    private static bool isAndroid()
    {
#if UNITY_ANDROID && !UNITY_EDITOR
	return true;
#else
        return false;
#endif
    }
}
