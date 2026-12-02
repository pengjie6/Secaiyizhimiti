# -*- coding: utf-8 -*-
"""停用旧「跳过本关」小图标（Button - Skip）：
1) 挂 HideLegacySkipIcon 组件（每次 OnEnable 压掉显示与交互）
2) 清空它 Button 的 onClick 持久化回调，彻底断开 CanvasGamePlay.Btn_Skip

用「按文档块切片 + 精确字符串替换」的方式，避免正则跨文档吃掉内容。
"""
import io
import os

ROOT = r"D:\unitystudy\project\Unity2022_益智色彩谜题\Unity2022_益智色彩谜题"
PREFAB = os.path.join(ROOT, "Assets", "_Game", "Resources", "UI", "Gameplay.prefab")
GUID = "a5edd96d87753adc66b7fde87c1eb174"

GO_ID = "6870908014849370800"        # Button - Skip
BTN_COMP = "7980468973255440386"     # 它的 Button 组件
NEW_COMP = "7850000000000000101"

text = io.open(PREFAB, "r", encoding="utf-8", newline="").read()
assert "guid: " + GUID not in text, "已经挂过组件"
assert "&" + NEW_COMP not in text, "fileID 冲突"

# --- 1) 组件列表追加：精确锚定那一条 component 行 ---
anchor = "  - component: {fileID: %s}\n" % BTN_COMP
assert text.count(anchor) == 1, text.count(anchor)
text = text.replace(anchor, anchor + "  - component: {fileID: %s}\n" % NEW_COMP, 1)

# --- 2) 清空 onClick（只在该 Button 文档块内改）---
head = "--- !u!114 &" + BTN_COMP + "\n"
i = text.index(head)
j = text.find("\n--- !u!", i)
assert j > i
block = text[i:j]
k = block.index("  m_OnClick:")
new_block = block[:k] + "  m_OnClick:\n    m_PersistentCalls:\n      m_Calls: []\n"
text = text[:i] + new_block + text[j:]

# --- 3) 追加新组件文档 ---
doc = """
--- !u!114 &%s
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {fileID: 0}
  m_PrefabInstance: {fileID: 0}
  m_PrefabAsset: {fileID: 0}
  m_GameObject: {fileID: %s}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {fileID: 11500000, guid: %s, type: 3}
  m_Name: 
  m_EditorClassIdentifier: 
""" % (NEW_COMP, GO_ID, GUID)
text = text.rstrip("\n") + "\n" + doc

io.open(PREFAB, "w", encoding="utf-8", newline="").write(text)
print("patched, docs =", text.count("\n--- !u!") + (1 if text.startswith("--- !u!") else 0))
