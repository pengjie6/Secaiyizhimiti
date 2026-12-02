#if UNITY_EDITOR
using System.Collections;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 编辑器专用的插屏占位面板。
///
/// 抖音插屏只在 WebGL 真机运行时存在，编辑器里调不到任何广告 SDK，
/// 所以 AppLovinController 在 UNITY_EDITOR 下原本是直接 return 的。
/// 这里画一个全屏占位，让「打开设置 → 出插屏 → 关闭 → 回到设置」这条交互
/// 能够在编辑器里完整验收，不必每次都打包上真机。
///
/// 整份文件被 #if UNITY_EDITOR 包裹，不会进入任何构建包。
/// </summary>
public class InterstitialMock : MonoBehaviour
{
    private const int SortingOrder = 30000;   // 盖在所有游戏 UI 之上
    private const float ReferenceWidth = 1080f;
    private const float ReferenceHeight = 1920f;

    private static InterstitialMock instance;

    private GameObject panelRoot;
    private Text hintText;
    private Button closeButton;
    private Coroutine countdown;

    /// <summary>弹出一个模拟插屏。lockSeconds 内不能关闭，模拟真实插屏的强制观看时长。</summary>
    public static void Show(float lockSeconds = 3f)
    {
        if (instance == null)
        {
            // 带 RectTransform：Canvas 下的子节点要按 anchor 布局，宿主自己也必须是 RectTransform
            GameObject host = new GameObject("[InterstitialMock]", typeof(RectTransform));
            DontDestroyOnLoad(host);
            instance = host.AddComponent<InterstitialMock>();
            instance.BuildCanvas();
        }

        instance.gameObject.SetActive(true);
        instance.BuildPanel();

        if (instance.countdown != null)
        {
            instance.StopCoroutine(instance.countdown);
        }

        instance.countdown = instance.StartCoroutine(instance.CountdownRoutine(lockSeconds));
    }

    private void BuildCanvas()
    {
        Canvas canvas = gameObject.GetComponent<Canvas>();
        if (canvas == null)
        {
            canvas = gameObject.AddComponent<Canvas>();
        }

        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        canvas.sortingOrder = SortingOrder;

        CanvasScaler scaler = gameObject.GetComponent<CanvasScaler>();
        if (scaler == null)
        {
            scaler = gameObject.AddComponent<CanvasScaler>();
        }

        scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(ReferenceWidth, ReferenceHeight);
        scaler.matchWidthOrHeight = 0.5f;

        if (gameObject.GetComponent<GraphicRaycaster>() == null)
        {
            gameObject.AddComponent<GraphicRaycaster>();
        }
    }

    private void BuildPanel()
    {
        if (panelRoot != null)
        {
            // 复用上一次的面板：关闭按钮要重新锁上，否则第二次弹出时倒计时形同虚设
            panelRoot.SetActive(true);
            if (closeButton != null)
            {
                closeButton.gameObject.SetActive(false);
            }

            if (hintText != null)
            {
                hintText.text = string.Empty;
            }

            return;
        }

        // 全屏遮罩
        panelRoot = CreateRect("Mask", transform, Vector2.zero, Vector2.one);
        Image mask = panelRoot.AddComponent<Image>();
        mask.color = new Color(0f, 0f, 0f, 0.88f);

        // 广告内容框
        GameObject box = CreateRect("Box", panelRoot.transform, new Vector2(0.08f, 0.28f), new Vector2(0.92f, 0.72f));
        Image boxImage = box.AddComponent<Image>();
        boxImage.color = new Color(0.17f, 0.19f, 0.24f, 1f);

        Font font = LoadFont();

        // 标题
        Text title = CreateText("Title", box.transform, font, 64, FontStyle.Bold);
        title.text = "插屏广告（编辑器模拟）";
        title.color = Color.white;
        RectTransform titleRt = title.rectTransform;
        titleRt.anchorMin = new Vector2(0f, 0.62f);
        titleRt.anchorMax = new Vector2(1f, 0.88f);
        titleRt.offsetMin = Vector2.zero;
        titleRt.offsetMax = Vector2.zero;

        // 说明
        Text desc = CreateText("Desc", box.transform, font, 34, FontStyle.Normal);
        desc.text = "真机（抖音小游戏）运行时这里会拉起真实插屏\n编辑器下只用于验收交互流程，不产生任何收益";
        desc.color = new Color(0.75f, 0.78f, 0.85f, 1f);
        RectTransform descRt = desc.rectTransform;
        descRt.anchorMin = new Vector2(0.06f, 0.34f);
        descRt.anchorMax = new Vector2(0.94f, 0.60f);
        descRt.offsetMin = Vector2.zero;
        descRt.offsetMax = Vector2.zero;

        // 倒计时 / 关闭
        hintText = CreateText("Hint", box.transform, font, 36, FontStyle.Normal);
        hintText.color = new Color(0.85f, 0.85f, 0.9f, 1f);
        RectTransform hintRt = hintText.rectTransform;
        hintRt.anchorMin = new Vector2(0f, 0.04f);
        hintRt.anchorMax = new Vector2(1f, 0.22f);
        hintRt.offsetMin = Vector2.zero;
        hintRt.offsetMax = Vector2.zero;

        closeButton = CreateCloseButton(box.transform, font);
        closeButton.gameObject.SetActive(false);
        closeButton.onClick.AddListener(Close);
    }

    private Button CreateCloseButton(Transform parent, Font font)
    {
        GameObject go = CreateRect("BtnClose", parent, new Vector2(0.32f, 0.06f), new Vector2(0.68f, 0.20f));
        Image image = go.AddComponent<Image>();
        image.color = new Color(0.25f, 0.62f, 1f, 1f);

        Button button = go.AddComponent<Button>();
        button.targetGraphic = image;

        Text label = CreateText("Label", go.transform, font, 40, FontStyle.Bold);
        label.text = "关闭";
        label.color = Color.white;
        RectTransform labelRt = label.rectTransform;
        labelRt.anchorMin = Vector2.zero;
        labelRt.anchorMax = Vector2.one;
        labelRt.offsetMin = Vector2.zero;
        labelRt.offsetMax = Vector2.zero;

        return button;
    }

    private IEnumerator CountdownRoutine(float lockSeconds)
    {
        float remain = Mathf.Max(0f, lockSeconds);
        while (remain > 0f)
        {
            if (hintText != null)
            {
                hintText.text = $"{Mathf.CeilToInt(remain)} 秒后可关闭";
            }

            yield return new WaitForSecondsRealtime(0.2f);
            remain -= 0.2f;
        }

        if (hintText != null)
        {
            hintText.text = string.Empty;
        }

        if (closeButton != null)
        {
            closeButton.gameObject.SetActive(true);
        }

        this.countdown = null;
    }

    public void Close()
    {
        if (this.countdown != null)
        {
            StopCoroutine(this.countdown);
            this.countdown = null;
        }

        if (panelRoot != null)
        {
            panelRoot.SetActive(false);
        }

        gameObject.SetActive(false);
    }

    private static GameObject CreateRect(string name, Transform parent, Vector2 anchorMin, Vector2 anchorMax)
    {
        GameObject go = new GameObject(name, typeof(RectTransform));
        go.transform.SetParent(parent, false);

        RectTransform rt = go.GetComponent<RectTransform>();
        rt.anchorMin = anchorMin;
        rt.anchorMax = anchorMax;
        rt.offsetMin = Vector2.zero;
        rt.offsetMax = Vector2.zero;
        rt.localScale = Vector3.one;

        return go;
    }

    private static Text CreateText(string name, Transform parent, Font font, int size, FontStyle style)
    {
        GameObject go = CreateRect(name, parent, Vector2.zero, Vector2.one);

        Text text = go.AddComponent<Text>();
        text.font = font;
        text.fontSize = size;
        text.fontStyle = style;
        text.alignment = TextAnchor.MiddleCenter;
        text.horizontalOverflow = HorizontalWrapMode.Wrap;
        text.verticalOverflow = VerticalWrapMode.Overflow;
        text.raycastTarget = false;

        return text;
    }

    /// <summary>优先用系统中文字体，避免默认 Arial 渲染成方块。</summary>
    private static Font LoadFont()
    {
        Font font = Font.CreateDynamicFontFromOSFont(
            new[] { "Microsoft YaHei", "微软雅黑", "PingFang SC", "Heiti SC", "Arial" }, 40);

        return font != null ? font : Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
    }
}
#endif
