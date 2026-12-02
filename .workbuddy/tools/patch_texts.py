# -*- coding: utf-8 -*-
import os, re, glob, io

ROOT = r"D:/unitystudy/project/Unity2022_益智色彩谜题/Unity2022_益智色彩谜题"

MAP = [
    ("给图画上色", "捏出同色"),
    ("关卡完成！", "闯关成功！"),
    ("关卡完成", "闯关成功"),
    ("关卡失败", "闯关失败"),
    ("加载中", "捏土中…"),
    ("特别优惠", "黏土礼包"),
    ("立即游玩", "马上开捏"),
    ("以后再说", "暂不需要"),
    ("不用了", "再想想"),
    ("空投道具", "空投好物"),
    ("需要更多步数吗？", "步数不够啦？"),
    ("点击继续", "轻触继续"),
    ("用锤子敲击彩色方块，把整块板涂成同一种颜色", "用黏土锤敲碎彩块，让整块板变成同一种颜色"),
    ("装备", "装配"),
    ("锤子", "黏土锤"),
    ("方块", "彩块"),
    ("跳过关卡", "跳过本关"),
    ("重玩", "重来"),
    ("重试", "再试一次"),
    ("排序关卡", "关卡整理"),
    ("主线关卡", "闯关地图"),
    ("给我们评分", "给我们好评"),
    ("解锁新主题！", "解锁新场景！"),
    ("特殊关卡", "奇趣关卡"),
    ("新锤子", "新黏土锤"),
    ("新游戏", "新旅程"),
    ("点击开始", "轻触开局"),
    ("特别优惠", "黏土礼包"),
    ("评分", "好评"),
    ("设置", "设置"),
    ("全部完成", "全部通关"),
]

def patch_texts():
    files = glob.glob(os.path.join(ROOT, "Assets/_Game/Resources/UI/*.prefab"))
    total = 0
    for f in files:
        s = open(f, encoding="utf-8", errors="ignore").read()
        orig = s
        for a, b in MAP:
            # only replace values on m_text lines
            s = re.sub(r"(m_[Tt]ext: )" + re.escape(a) + r"(\s*\n)", r"\1" + b + r"\2", s)
        if s != orig:
            open(f, "w", encoding="utf-8", newline="\n").write(s)
            total += 1
    print("prefabs patched:", total, "of", len(files))

def patch_project():
    p = os.path.join(ROOT, "ProjectSettings/ProjectSettings.asset")
    s = open(p, encoding="utf-8", errors="ignore").read()
    s2 = s.replace("productName: HappyColor", "productName: 乐捏智取闯关")
    if s2 != s:
        open(p, "w", encoding="utf-8", newline="\n").write(s2)
        print("productName updated")

    p2 = os.path.join(ROOT, "project.config.json")
    s = open(p2, encoding="utf-8", errors="ignore").read()
    s2 = s.replace('"projectname":"HappyColor"', '"projectname":"LeNieZhiQuChuangGuan"')
    if s2 != s:
        open(p2, "w", encoding="utf-8", newline="\n").write(s2)
        print("project.config.json updated")

if __name__ == "__main__":
    patch_texts()
    patch_project()
