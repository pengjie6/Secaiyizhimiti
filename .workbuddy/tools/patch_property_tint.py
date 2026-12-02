# -*- coding: utf-8 -*-
"""给 Property.prefab 根节点挂 PropertyLockedItemTint。按行处理，避免正则踩坑。"""
import io

P = r"D:\unitystudy\project\Unity2022_益智色彩谜题\Unity2022_益智色彩谜题\Assets\_Game\Resources\UI\Property.prefab"
GUID = "8fce583a292102be8577407768367523"
GO = "3794172559876891822"
NEW = "7860000000000000101"

text = io.open(P, "r", encoding="utf-8", newline="").read()
assert GUID not in text, "已经挂过"
assert "&" + NEW not in text, "fileID 冲突"

lines = text.split("\n")
start = lines.index("--- !u!1 &" + GO)
assert lines[start + 1] == "GameObject:"
comp_idx = None
for i in range(start, start + 40):
    if lines[i].strip() == "m_Component:":
        comp_idx = i
        break
assert comp_idx is not None, "找不到 m_Component"

last = comp_idx
while last + 1 < len(lines) and lines[last + 1].startswith("  - component:"):
    last += 1
assert last > comp_idx, "组件列表为空"

lines.insert(last + 1, "  - component: {fileID: %s}" % NEW)
text = "\n".join(lines)

doc = """
--- !u!114 &{new}
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go}}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {guid}, type: 3}}
  m_Name: 
  m_EditorClassIdentifier: 
  lockedColor: {{r: 0.19607843, g: 0.19607843, b: 0.19607843, a: 1}}
  unlockedTint: {{r: 0.7, g: 0.66, b: 0.62, a: 1}}
""".format(new=NEW, go=GO, guid=GUID)

text = text.rstrip("\n") + "\n" + doc
io.open(P, "w", encoding="utf-8", newline="").write(text)
print("patched")
