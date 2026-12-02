// Firebase 的托管 DLL 在 PluginImporter 里不勾选 WebGL（Firebase 无 WebGL 原生库），
// 构建 WebGL（抖音小游戏）时程序集会被排除。这里整类做平台隔离：
// 非 WebGL 走真实 Firebase Analytics，WebGL 用同签名的空实现，调用方无需改动。
#if !UNITY_WEBGL
using Firebase.Analytics;
#endif
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

#if !UNITY_WEBGL
public class FirebaseAnalytics {
    public void LogEvent(string eventName) {
        try {
            Firebase.Analytics.FirebaseAnalytics.LogEvent(eventName);
        } catch (System.Exception) {
        }
    }
    public void LogEvent(string eventName, string parameterName, int value) {
        try {
            Firebase.Analytics.FirebaseAnalytics.LogEvent(eventName, parameterName, value);
        } catch (System.Exception) {
        }
    }
    public void LogEvent(string eventName, string parameterName, double value) {
        try {
            Firebase.Analytics.FirebaseAnalytics.LogEvent(eventName, parameterName, value);
        } catch (System.Exception) {
        }
    }  
    public void LogEvent(string eventName, string parameterName, string value) {
        try {
            Firebase.Analytics.FirebaseAnalytics.LogEvent(eventName, parameterName, value);
        } catch (System.Exception) {
        }
    }
    public void LogEvent(string eventName, Firebase.Analytics.Parameter[] param) {
        try {
            Firebase.Analytics.FirebaseAnalytics.LogEvent(eventName, param);
        } catch (System.Exception ex) {
            Debug.Log("EX " + ex.Message);
        }
    }
    public void SetUserProperty(string propertyName, string property) {
        try {
            Firebase.Analytics.FirebaseAnalytics.SetUserProperty(propertyName, property);
        } catch (System.Exception) {
        }
    }
}
#else
/// <summary>WebGL 下的空实现：埋点全部丢弃，签名与正式版保持一致。</summary>
public class FirebaseAnalytics {
    public void LogEvent(string eventName) { }
    public void LogEvent(string eventName, string parameterName, int value) { }
    public void LogEvent(string eventName, string parameterName, double value) { }
    public void LogEvent(string eventName, string parameterName, string value) { }
    public void SetUserProperty(string propertyName, string property) { }
}
#endif
