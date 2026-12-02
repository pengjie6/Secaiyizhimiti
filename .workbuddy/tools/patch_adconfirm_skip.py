# -*- coding: utf-8 -*-
"""把 AdConfirm 弹窗从「金币奖励」改成「跳过本关」语义：
- 标题 金币奖励 -> 跳过本关
- 奖励数字 100 -> 跳过
- 确认按钮 看广告领奖励 -> 看广告跳过本关
- 金币图标 ui_coin -> ico_Skip（复用局内跳过图标）
"""
import io

P = r"D:\unitystudy\project\Unity2022_益智色彩谜题\Unity2022_益智色彩谜题\Assets\AdSDK\Resources\AdConfirm.prefab"
t = io.open(P, "r", encoding="utf-8", newline="").read()

pairs = [
    ('m_Text: "金币奖励"', 'm_Text: "跳过本关"'),
    ('m_Text: 100', 'm_Text: "跳过"'),
    ('m_Text: "看广告领奖励"', 'm_Text: "看广告跳过本关"'),
    ('m_Sprite: {fileID: 21300000, guid: 9cd630039ac498b43bec5aa061009136, type: 3}',
     'm_Sprite: {fileID: 21300000, guid: 918984d5e3b6b724e92f66de013eb9c4, type: 3}'),
]
for old, new in pairs:
    assert t.count(old) == 1, (old, t.count(old))
    t = t.replace(old, new, 1)

io.open(P, "w", encoding="utf-8", newline="").write(t)
print("adconfirm patched")
