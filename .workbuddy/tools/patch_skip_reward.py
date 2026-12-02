# -*- coding: utf-8 -*-
"""把 RewardSkipLevelButton 挂到 Gameplay.prefab 的 jiliBtn 上，并停用旧的 AdEntryButton。
- 只在 jiliBtn 的 m_Component 列表末尾追加一个组件引用
- 追加完整的 MonoBehaviour 文档块
- 旧 AdEntryButton 实例置 m_Enabled: 0（顺带兜底，脚本 Awake 里也会摘监听）
"""
import io
import os
import re
import sys

ROOT = r"D:\unitystudy\project\Unity2022_益智色彩谜题\Unity2022_益智色彩谜题"
PREFAB = os.path.join(ROOT, "Assets", "_Game", "Resources", "UI", "Gameplay.prefab")
SCRIPT_GUID = "dd9991ab0bc25b3eb762c5b8ba0ac023"

GO_ID = "7830000000000000101"          # jiliBtn GameObject
ENTRY_COMP = "7830000000000000106"     # AdEntryButton 实例
NEW_COMP = "7830000000000000107"

text = io.open(PREFAB, "r", encoding="utf-8", newline="").read()

assert "guid: " + SCRIPT_GUID not in text, "组件已经挂过了"
assert "&" + NEW_COMP not in text, "fileID 冲突"

# 1) 组件列表追加
go_doc_re = re.compile(
    r"(--- !u!1 &" + GO_ID + r"\nGameObject:\n(?:.*?\n)*?  m_Component:\n(?:  - component: \{[^\n]*\n)+)",
)
m = go_doc_re.search(text)
assert m, "找不到 jiliBtn 的 GameObject 文档"
block = m.group(1)
new_block = block + "  - component: {fileID: %s}\n" % NEW_COMP
text = text[:m.start(1)] + new_block + text[m.end(1):]

# 2) 旧 AdEntryButton 停用
m2 = re.search(r"(--- !u!114 &" + ENTRY_COMP + r"\nMonoBehaviour:\n(?:.*?\n)*?  m_Enabled: )1(\n)", text)
assert m2, "找不到 AdEntryButton 实例"
text = text[:m2.start(1)] + m2.group(1) + "0" + m2.group(2) + text[m2.end(2):]

# 3) 追加新组件文档（放到文件末尾空行之前）
new_doc = """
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
  rewardPlacement: 3
""" % (NEW_COMP, GO_ID, SCRIPT_GUID)

text = text.rstrip("\n") + "\n" + new_doc
io.open(PREFAB, "w", encoding="utf-8", newline="").write(text)
print("patched", PREFAB)
