# -*- coding: utf-8 -*-
"""Generate all used UI/art assets in the new clay theme -> staging folder."""
import sys, os, math, random, glob
sys.path.insert(0, os.path.dirname(__file__))
from theme_lib import *
from clay_draw import *
from gen_logo import make_logo

OUT = os.path.join(ROOT, ".workbuddy/theme/out")

def emit(rel, im):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if p.lower().endswith((".jpg", ".jpeg")):
        im.convert("RGB").save(p, quality=94)
    else:
        im.save(p)
    return rel

def src(rel):
    return load(rel)

def recolor(rel, dh=0.0, ds=1.0, dv=1.0, tint=MUSTARD, mix=0.06, mt=0.16, outline=None, ow=3):
    im = src(rel)
    out = hsv_shift(im, dh, ds, dv, tint, mix)
    out = matte(out, mt)
    if outline:
        out = add_outline(out, outline, ow, 210)
    return emit(rel, out.resize(im.size, Image.LANCZOS))

TEXT = {
    "start": "开局",
    "hint": "灵感",
    "skip": "跳过",
    "done": "完成",
    "next": "下一关",
    "newgame": "新旅程",
    "newhammer": "新黏土锤",
    "newblock": "新彩块",
    "newtheme": "新场景",
    "unlocktheme": "解锁新场景！",
    "special": "奇趣关卡",
    "explore": "探索",
    "bonus": "彩蛋关卡",
    "reward": "领取黏土礼包",
    "tap": "轻触开局",
    "equip": "装配",
}

def main():
    made = []

    # ------------------------------------------------ 1. logos
    logo = make_logo((1000, 300))
    for rel in ["_Game/Export/Loading/Gamelogo.png", "_Game/Export/UI/Gamelogo.png"]:
        made.append(emit(rel, logo.copy()))

    # ------------------------------------------------ 2. backgrounds
    made.append(emit("_Game/Export/Loading/LoadingBG.png", loading_bg((1080, 1920)).convert("RGBA")))
    made.append(emit("_Game/Export/UI/BG2.png", clay_wall((765, 1365), CREAM_2, SAND, (TERRA, TEAL_L, MUSTARD, OLIVE), 0.8)))
    made.append(emit("_Game/LevelDesign/Theme/Map2/back.png",
                     scenic_bg((1080, 1920), (255, 246, 228), (246, 214, 176),
                               ((OLIVE, 0.60), (SAND_2, 0.72), (TERRA_D, 0.86)), 1.0).convert("RGB")))
    made.append(emit("_Game/LevelDesign/Theme/Map3/bg_map3.png",
                     scenic_bg((2020, 2880), (255, 248, 232), (232, 226, 196),
                               ((OLIVE_D, 0.58), (OLIVE, 0.70), (TEAL_L, 0.84)), 1.2)))
    made.append(emit("_Game/Export/Explore 2309/Explore_bg.png",
                     clay_wall((884, 1196), (253, 240, 220), SAND, (TERRA, TEAL_L, MUSTARD), 0.7)))
    _mc2 = src("_Game/Export/UI/Mask_Color.png")
    _c2 = Image.new("RGBA", _mc2.size, CREAM + (255,))
    _c2.putalpha(_mc2.getchannel("A"))
    made.append(emit("_Game/Export/UI/Mask_Color.png", _c2))
    _m = src("_Game/Export/UI/Mask.png")
    _mc = Image.new("RGBA", _m.size, (58, 38, 26, 255))
    _mc.putalpha(_m.getchannel("A"))
    made.append(emit("_Game/Export/UI/Mask.png", _mc))

    # ------------------------------------------------ 3. panels
    made.append(emit("_Game/Export/UI/Pop_up.png",
                     panel((884, 652), radius=24, body=(252, 240, 220), header=True, header_h=130,
                           header_color=TEAL, border=12, dots=False)))
    made.append(emit("_Game/Export/UI/Failed_PopUp.png",
                     panel((884, 652), radius=24, body=(252, 240, 220), header=True, header_h=130,
                           header_color=PLUM, border=12, dots=False)))
    made.append(emit("_Game/BonusLevel/Sprites/UI-1608/Failed_PopUp.png",
                     panel((884, 652), radius=24, body=(252, 240, 220), header=True, header_h=130,
                           header_color=PLUM, border=12, dots=False)))
    made.append(emit("_Game/BonusLevel/Sprites/UI/Pop_up.png",
                     panel((884, 652), radius=24, body=(252, 240, 220), header=True, header_h=130,
                           header_color=TEAL, border=12, dots=False)))
    made.append(emit("_Game/Export/Explore 2309/BonusLevel.png",
                     panel((884, 652), radius=24, body=(252, 240, 220), header=True, header_h=130,
                           header_color=MUSTARD_D, title=TEXT["bonus"], border=12, dots=False)))
    made.append(emit("_Game/Export/Explore 2309/UnlockedNewTheme.png",
                     panel((884, 652), radius=24, body=(252, 240, 220), header=True, header_h=130,
                           header_color=TERRA, title=TEXT["unlocktheme"], border=12, dots=False)))
    made.append(emit("_Game/Export/Explore 2309/bg_levelcompleted.png",
                     panel((884, 652), radius=24, body=(252, 240, 220), header=True, header_h=130,
                           header_color=TEAL, title="闯关成功", border=12, dots=False)))
    made.append(emit("_Game/Export/UI/bg_description.png",
                     panel((942, 200), radius=38, body=(253, 243, 226), header=True, header_h=44,
                           header_color=TEAL_L, border=9, dots=False)))
    made.append(emit("_Game/Export/UI/Emoji_BG.png",
                     panel((516, 396), radius=44, body=(253, 243, 226), header=False, header_h=0, border=10)))
    made.append(emit("_Game/BonusLevel/Sprites/UI/board_star.png",
                     panel((725, 285), radius=44, body=(250, 236, 214), border=10)))
    made.append(emit("_Game/Export/UI/bg_Frame.png",
                     panel((884, 1196), radius=12, body=(252, 240, 220), header=True, header_h=140,
                           header_color=TEAL, title=TEXT["special"], border=12, dots=False)))
    made.append(emit("_Game/Export/Explore 2309/NhongBG.png",
                     button((255, 78), SAND, radius=30, outline_col=COCOA, dark_edge=False, gloss=False)))
    made.append(emit("_Game/Export/UI/BG_Level.png",
                     panel((404, 128), radius=40, body=(250, 236, 214), border=9)))
    made.append(emit("_Game/Export/UI/frame-2.png",
                     panel((373, 373), radius=48, body=(253, 243, 226), border=12)))
    made.append(emit("_Game/Export/Explore 2309/boder selection.png", select_border((222, 222))))
    made.append(emit("_Game/Export/UI/BG_Lock.png",
                     panel((216, 221), radius=34, body=(206, 196, 184), header=False, header_h=0,
                           border=9, border_col=COCOA)))
    made.append(emit("_Game/Export/UI/BG_Unlock.png",
                     panel((216, 221), radius=34, body=(236, 216, 188), header=False, header_h=0,
                           border=9, border_col=COCOA)))
    made.append(emit("_Game/Export/Explore 2309/BG_Lock.png",
                     panel((216, 221), radius=34, body=(206, 196, 184), header=False, header_h=0,
                           border=9, border_col=COCOA)))
    made.append(emit("_Game/Export/Explore 2309/BG_Unlock.png",
                     panel((216, 221), radius=34, body=(236, 216, 188), header=False, header_h=0,
                           border=9, border_col=COCOA)))

    # ------------------------------------------------ 4. buttons
    btn_specs = [
        ("_Game/Export/UI/Blue_Button.png", (404, 128), TEAL),
        ("_Game/Export/UI/Green_Button.png", (404, 128), OLIVE_D),
        ("_Game/Export/UI/Orange_Button.png", (404, 128), MUSTARD_D),
        ("_Game/BonusLevel/Sprites/UI/Blue_Button.png", (401, 126), TEAL),
        ("_Game/Export/Bonus UI/Next.png", (401, 126), TEAL),
        ("_Game/Export/Bonus UI/Replay1.png", (401, 126), MUSTARD_D),
        ("_Game/Export/Explore 2309/EQUIP.png", (401, 126), TERRA_D),
        ("_Game/BonusLevel/Sprites/UI/bt_black.png", (423, 133), PLUM),
        ("_Game/BonusLevel/Sprites/UI-1608/LATE.png", (340, 107), TEAL),
        ("_Game/BonusLevel/Sprites/UI-1608/RATE.png", (340, 107), OLIVE_D),
        ("_Game/Export/Explore 2309/image_2022_09_27T11_00_14_946Z.png", (465, 95), TERRA),
        ("_Game/Export/SpecialOffer/bar_special.png", (220, 74), TERRA_D),
        ("_Game/Export/UI/Loading.png", (742, 34), SAND_2),
        ("_Game/Export/UI/bgLoading.png", (750, 44), SAND_2),
        ("_Game/Export/Loading/BG_Loading.png", (833, 63), SAND_2),
        ("_Game/Export/Loading/LoaingProgress.png", (823, 51), MUSTARD),
    ]
    for rel, size, col in btn_specs:
        if "Loading" in rel or "bgLoading" in rel:
            im = progress_bar(size, MUSTARD if "Loaing" in rel else SAND_2, SAND if "Loading" not in rel else (236, 216, 188),
                              radius=size[1] * 0.45, ratio=1.0)
        else:
            im = button(size, col, outline_col=COCOA)
        made.append(emit(rel, im))

    made.append(emit("_Game/Export/UI/bt_Play.png",
                     button((152, 52), TERRA, radius=24, label=TEXT["start"], text_size=0.62)))
    made.append(emit("_Game/Export/UI/btn-play.png",
                     icon_badge((225, 165), TERRA, g_play_big, radius=52)))
    made.append(emit("_Game/Export/UI/btn-hint.png",
                     button((133, 142), MUSTARD_D, radius=34, label=TEXT["hint"], text_size=0.40)))
    made.append(emit("_Game/Export/UI/btn-skip.png",
                     button((133, 142), PLUM, radius=34, label=TEXT["skip"], text_size=0.40)))
    made.append(emit("_Game/Export/UI/btn-done-bonus.png",
                     button((408, 142), TEAL, radius=44, label=TEXT["done"], text_size=0.44)))
    made.append(emit("_Game/Export/UI/btn_cebian.png",
                     icon_badge((512, 502), CREAM, g_hamburger, radius=250, glyph_col=TEAL)))
    made.append(emit("_Game/Export/UI/btn_jili.png", reward_button((512, 372))))
    made.append(emit("_Game/Export/UI/SkipIcon.png",
                     button((107, 63), TERRA, radius=26, label=TEXT["skip"], text_size=0.55)))
    made.append(emit("_Game/BonusLevel/Sprites/UI-1608/ico_Skip.png",
                     icon_badge((99, 104), TERRA, g_skip, radius=30)))
    made.append(emit("_Game/BonusLevel/Sprites/UI-1608/ico_Ads.png",
                     icon_badge((53, 63), TERRA, g_play, radius=16)))
    made.append(emit("_Game/BonusLevel/Sprites/UI/ico_Ads.png",
                     icon_badge((53, 63), TERRA, g_play, radius=16)))
    made.append(emit("_Game/Export/UI/ico_Ads.png", icon_badge((56, 64), TERRA, g_play, radius=16)))
    made.append(emit("_Game/Export/UI/ico_Ads 1.png", icon_badge((53, 63), TERRA, g_play, radius=16)))
    made.append(emit("_Game/Export/UI/ico_Ads 2.png", icon_badge((46, 48), TERRA, g_play, radius=12)))
    made.append(emit("_Game/Export/UI/text.png", text_banner((526, 101), TEXT["tap"], 0.62)))
    made.append(emit("_Game/Export/UI/tap to play.png", text_banner((612, 136), TEXT["tap"], 0.60)))
    made.append(emit("_Game/Export/Explore 2309/NEW GAME.png", text_banner((273, 88), TEXT["newgame"], 0.60)))
    made.append(emit("_Game/Export/Explore 2309/New Hammer.png", text_banner((221, 55), TEXT["newhammer"], 0.62)))
    made.append(emit("_Game/Export/UI update 20-09/New Hammer.png", text_banner((221, 55), TEXT["newhammer"], 0.62)))
    made.append(emit("_Game/Export/UI update 20-09/NewBlock.png", text_banner((273, 88), TEXT["newblock"], 0.60)))
    made.append(emit("_Game/Export/Explore 2309/new theme.png", text_banner((273, 88), TEXT["newtheme"], 0.60)))
    made.append(emit("_Game/Export/Bonus UI/Title.png", text_banner((870, 192), TEXT["bonus"], 0.56)))
    made.append(emit("_Game/BonusLevel/Sprites/UI/title_bonus.png", text_banner((843, 266), TEXT["bonus"], 0.52)))
    made.append(emit("_Game/Export/BonusLevel/Sprites/UI/title_bonus.png" if False else
                     "_Game/Export/Explore 2309/SpecialLevel.png",
                     special_level_img((155, 128))))
    made.append(emit("_Game/BonusLevel/Sprites/UI-1608/SpecialLevel.png", special_level_img((155, 128))))

    # ------------------------------------------------ 5. icons
    made.append(emit("_Game/Export/UI/setting.png", icon_badge((132, 140), CREAM, g_gear, glyph_col=TEAL, radius=40)))
    made.append(emit("_Game/BonusLevel/Sprites/UI/setting.png", icon_badge((132, 138), CREAM, g_gear, glyph_col=TEAL, radius=40)))
    made.append(emit("_Game/Export/UI/Button_X.png", icon_badge((104, 108), TERRA, g_x, radius=32)))
    made.append(emit("_Game/BonusLevel/Sprites/UI/Button_X.png", icon_badge((102, 106), TERRA, g_x, radius=32)))
    made.append(emit("_Game/BonusLevel/Sprites/UI/replay.png", icon_badge((136, 143), CREAM, g_replay, glyph_col=TEAL, radius=40)))
    made.append(emit("_Game/BonusLevel/Sprites/UI-1608/ico_replay1.png", icon_badge((99, 104), CREAM, g_replay, glyph_col=TEAL, radius=30)))
    made.append(emit("_Game/Export/UI/ico_Restry.png", icon_badge((84, 80), CREAM, g_replay, glyph_col=TEAL, radius=24)))
    made.append(emit("_Game/Export/UI/ico_Next.png", icon_badge((84, 48), TEAL, g_arrow, radius=20)))
    made.append(emit("_Game/Export/UI/i_music.png", icon_badge((104, 116), CREAM, g_music, glyph_col=TEAL, radius=30)))
    made.append(emit("_Game/Export/UI/i_music_off.png", icon_badge((116, 116), CREAM,
                     lambda d, w, h, c, o: g_music(d, w, h, c, o, on=False), glyph_col=TEAL, radius=34)))
    made.append(emit("_Game/Export/UI/i_sound_on.png", icon_badge((120, 112), CREAM, g_sound, glyph_col=TEAL, radius=32)))
    made.append(emit("_Game/Export/UI/i_sound_off.png", icon_badge((120, 112), CREAM,
                     lambda d, w, h, c, o: g_sound(d, w, h, c, o, on=False), glyph_col=TEAL, radius=32)))
    made.append(emit("_Game/Export/UI/i_vibration.png", icon_badge((136, 132), CREAM, g_vibrate, glyph_col=TEAL, radius=36)))
    made.append(emit("_Game/Export/UI/i_vibration_off.png", icon_badge((136, 140), CREAM,
                     lambda d, w, h, c, o: g_vibrate(d, w, h, c, o, on=False), glyph_col=TEAL, radius=36)))
    made.append(emit("_Game/Export/Explore 2309/stick.png", icon_badge((61, 61), OLIVE,
                     lambda d, w, h, c, o: (d.line([w*0.28, h*0.52, w*0.44, h*0.68], fill=c+(255,), width=o),
                                            d.line([w*0.44, h*0.68, w*0.72, h*0.34], fill=c+(255,), width=o)),
                     radius=30)))
    made.append(emit("_Game/Export/UI/Checkpoint.png", flat((5, 40), COCOA, radius=2)))
    made.append(emit("_Game/Export/UI update 20-09/CurrentLevel.png",
                     icon_badge((35, 36), TERRA, lambda d, w, h, c, o: d.ellipse([w*0.2, h*0.2, w*0.8, h*0.8], fill=c+(255,)), radius=16, border=None)))
    made.append(emit("_Game/Export/UI update 20-09/NextLevel.png",
                     icon_badge((35, 36), MUSTARD, lambda d, w, h, c, o: d.ellipse([w*0.2, h*0.2, w*0.8, h*0.8], fill=c+(255,)), radius=16, border=None)))
    made.append(emit("_Game/Export/UI update 20-09/PassLevel.png",
                     icon_badge((35, 36), TEAL, lambda d, w, h, c, o: d.ellipse([w*0.2, h*0.2, w*0.8, h*0.8], fill=c+(255,)), radius=16, border=None)))
    made.append(emit("_Game/Export/UI update 20-09/icon_Map1.png",
                     icon_badge((63, 65), SAND, g_cube, glyph_col=TEAL, radius=18)))
    for i, col in enumerate([TEAL, MUSTARD_D, TERRA, PLUM]):
        rel = "_Game/Export/UI update 20-09/bg_TargetMap%s.png" % ("" if i == 0 else str(i))
        made.append(emit(rel, icon_badge((105, 109), col, g_cube, glyph_col=CREAM, radius=30)))

    # pills with icon
    for rel, fn, col in [
        ("_Game/Export/Explore 2309/ico_Hammer.png", g_hammer, TERRA),
        ("_Game/Export/Explore 2309/ico_cube.png", g_cube, TEAL),
    ]:
        made.append(emit(rel, icon_pill((255, 78), col, fn)))
    for rel, fn in [("_Game/Export/Explore 2309/ico_Hammer_grey.png", g_hammer),
                    ("_Game/Export/Explore 2309/ico_cube_grey.png", g_cube)]:
        made.append(emit(rel, icon_pill((255, 78), (188, 176, 162), fn, glyph_col=(120, 108, 96))))

    # ------------------------------------------------ 6. stars
    star_specs = [
        ("_Game/Export/UI/1Star.png", (60, 60)),
        ("_Game/BonusLevel/Sprites/UI/star.png", (119, 114)),
        ("_Game/BonusLevel/Sprites/UI-1608/Star.png", (135, 128)),
        ("_Game/BonusLevel/Sprites/UI-1608/bg_Star.png", (135, 125)),
        ("_Game/Export/Bonus UI/Star2.png", (145, 153)),
        ("_Game/Export/Bonus UI/Star3.png", (145, 153)),
        ("_Game/Export/Bonus UI/star1.png", (218, 217)),
        ("_Game/Export/UI/bgStar.png", (29, 29)),
        ("_Game/BonusLevel/Sprites/UI/bg_star.png", (155, 148)),
    ]
    for rel, size in star_specs:
        made.append(emit(rel, star_rating(size)))
    made.append(emit("_Game/Export/UI/2star.png", star_strip((64, 27), 2)))
    made.append(emit("_Game/Export/UI/2bgStar.png", star_strip((64, 29), 2, empty=True)))
    made.append(emit("_Game/Export/UI/3star.png", star_strip((74, 52), 3)))
    made.append(emit("_Game/Export/UI/3bgStar.png", star_strip((75, 54), 3, empty=True)))

    # ------------------------------------------------ 7. misc
    made.append(emit("_Game/Export/UI/SelectColor.png",
                     panel((117, 117), radius=30, body=(232, 208, 172), border=8)))
    made.append(emit("_Game/Export/UI/UnSelectColor.png",
                     panel((117, 117), radius=30, body=(206, 194, 178), border=8)))
    made.append(emit("_Game/Export/Bonus UI/countdown.png", countdown_ring((360, 360))))
    made.append(emit("_Game/Export/SpecialOffer/specialCircle.png", glow_circle((193, 193))))
    made.append(emit("_Game/Export/UI/handI.png", tutorial_hand((512, 512), 0)))
    made.append(emit("_Game/Export/UI/handII.png", tutorial_hand((512, 512), 1)))
    made.append(emit("_Game/Export/UI/handIII.png", tutorial_hand((512, 512), 2)))

    # 3d-ish renders -> warm palette remap
    warm = [
        ("_Game/Export/Explore 2309/HammerGift1.png", 0.11),
        ("_Game/Export/Explore 2309/HammerGift2.png", 0.04),
        ("_Game/Export/Explore 2309/HammerGift3.png", 0.18),
        ("_Game/Export/Explore 2309/HammerGift4.png", 0.30),
        ("_Game/Export/Explore 2309/HammerGift5.png", 0.42),
        ("_Game/Export/Explore 2309/HammerGift6.png", 0.52),
        ("_Game/Export/Explore 2309/brickGift1.png", 0.10),
        ("_Game/Export/Explore 2309/brickGift2.png", 0.02),
        ("_Game/Export/Explore 2309/brickGift3.png", 0.16),
        ("_Game/Export/Explore 2309/brickGift4.png", 0.26),
        ("_Game/Export/Explore 2309/brickGift5.png", 0.34),
        ("_Game/Export/UI update 20-09/HammerGift01.png", 0.12),
        ("_Game/Export/UI/Hammer_Offer.png", 0.20),
    ]
    for rel, dh in warm:
        made.append(recolor(rel, dh=dh * 2.2, ds=0.72, dv=1.0, tint=(255, 214, 170), mix=0.14, mt=0.32, outline=COCOA, ow=3))
    for i in range(10):
        made.append(recolor("_Game/Export/UI update 20-09/EndGameGift%d.png" % i,
                            dh=0.10 + i * 0.08, ds=0.72, dv=1.0, tint=(255, 218, 178), mix=0.14, mt=0.34,
                            outline=COCOA, ow=3))
    for rel, dh in [("_Game/Export/SpecialOffer/giftBox.png", 0.08),
                    ("_Game/Export/SpecialOffer/bomb_img.png", 0.30),
                    ("_Game/Export/SpecialOffer/firework_imd.png", 0.22),
                    ]:
        made.append(recolor(rel, dh=dh, ds=0.9, dv=1.02, tint=(255, 220, 180), mix=0.08, mt=0.18))
    made.append(emit("_Game/Export/emotion221010/smile/Smile.png", clay_face((448, 305), True)))
    made.append(emit("_Game/Export/emotion221010/cry2/Cry.png", clay_face((392, 299), False)))

    # theme cards
    made.append(emit("_Game/Export/Explore 2309/Theme 2.png", theme_card((747, 406), 2)))
    made.append(emit("_Game/Export/Explore 2309/Theme 3.png", theme_card((747, 406), 3)))

    # vfx / fx textures
    for rel, col in [
        ("Art/Effect/Textures/Star.png", MUSTARD),
        ("Art/Textures/Star.png", MUSTARD),
        ("Game/Materials/Textures/Star.png", MUSTARD),
        ("Art/Effect/Textures/bullet_24.png", TERRA),
        ("Art/Effect/Textures/particle (377).png", CORAL),
        ("Art/Textures/Slash.png", CREAM),
        ("Art/Textures/aura (11).png", MUSTARD),
        ("Art/Textures/flare (101).png", CORAL),
        ("Art/Textures/spark (10).png", MUSTARD),
        ("Art/Textures/text_white.png", CREAM),
        ("Extensions/Epic Toon FX/Textures/glow.png", MUSTARD),
        ("Extensions/Epic Toon FX/Textures/cloud_2x2_hard.png", CREAM),
        ("Game/Materials/Textures/DashWave.png", TERRA),
        ("Game/Materials/Textures/DotLight.png", MUSTARD),
        ("Game/Materials/Textures/Light.png", CORAL),
        ("Game/Materials/Textures/starlight.png", MUSTARD),
        ("TUNGANH/Textures/VoxelWhite.png", CREAM),
        ("_Game/Animator/3.8/fire_1.png", TERRA),
        ("_Game/Animator/fire_2_3.8/fire_2.png", CORAL),
        ("_Game/congrats/Effect_Firework/confetti.png", MUSTARD),
        ("_Game/_Linh_Folder/_Lib_Art/Fill 2.png", CREAM),
        ("_Game/_Linh_Folder/_Lib_Art/Square.png", CREAM),
        ("_Game/_Linh_Folder/_Lib_Art/positionIndicator.png", TERRA),
    ]:
        made.append(tint_vfx(rel, col))

    # 3d model textures
    for rel in ["_Game/3D/Item/Asset/food/tex/food_BaseColor.png",
                "_Game/3D/Item/Asset/food/tex/Food_Texture.png",
                "_Game/3D/Item/Asset/food/tex/Hamegg.png",
                "_Game/3D/Item/Asset/noel/tex/noel_BaseColor.png",
                "_Game/3D/Item/Asset/sport/tex/bi_a_BaseColor.jpg",
                "_Game/3D/Item/Asset/sport/tex/palet texture.png",
                "_Game/3D/Item/Asset/vehicles/tex/01.png",
                "_Game/3D/Item/Asset/vehicles/tex/02.png",
                "_Game/3D/Item/Asset/vehicles/tex/03.png",
                "_Game/3D/Item/Doll Char/text doll.png",
                "_Game/3D/Item/Doll Char/_ext doll.png",
                "_Game/Prefabs/SpecialHammer/M_White_D.tga"]:
        made.append(clay_texture(rel))

    # level thumbnails are produced by build_levels.py from the CSV grids

    print("TOTAL", len(made))
    return made


# ---------------------------------------------------------------- extra draws
def text_banner(size, text, ratio=0.6, color=TERRA, tcol=CREAM):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pad = max(3, int(h * 0.06))
    m = rounded_mask((w, h), h * 0.28, inset=pad)
    im.alpha_composite(soft_shadow(m, (0, max(2, h // 16)), max(4, h // 10), 90))
    om = rounded_mask((w, h), h * 0.28)
    im.paste(Image.new("RGBA", (w, h), COCOA + (255,)), (0, 0), om)
    body = vgrad((w, h), tuple(min(255, c + 26) for c in color), color)
    im.paste(body, (0, 0), m)
    # top gloss
    gl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(gl)
    d.rounded_rectangle([pad + 4, pad + 3, w - pad - 4, h * 0.46], radius=h * 0.2, fill=(255, 255, 255, 52))
    gl = gl.filter(ImageFilter.GaussianBlur(max(2, h * 0.03)))
    gl.putalpha(ImageChops.multiply(gl.getchannel("A"), m))
    im.alpha_composite(gl)
    t = text_img(text, (int(w * 0.86), int(h * 0.74)), tcol, outline=COCOA, ow=max(2, int(h * 0.03)),
                 shadow=(1, 2, (40, 26, 18)))
    paste_center(im, t)
    return add_noise(im, 3, 77)

def select_border(size):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, w - 7, h - 7], radius=36, outline=TEAL_L + (255,), width=10)
    d.rounded_rectangle([18, 18, w - 19, h - 19], radius=28, outline=CREAM + (170,), width=4)
    for i in range(8):
        a = i * math.tau / 8
        cx, cy = w / 2 + math.cos(a) * (w * 0.40), h / 2 + math.sin(a) * (h * 0.40)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=MUSTARD + (255,), outline=COCOA + (255,), width=2)
    return im

def clay_face(size, happy=True):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = w / 2, h / 2
    r = min(w, h) * 0.40
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 214, 170, 255), outline=COCOA + (255,), width=8)
    # cheeks
    for s in (-1, 1):
        d.ellipse([cx + s * r * 0.62 - r * 0.16, cy + r * 0.10, cx + s * r * 0.62 + r * 0.16, cy + r * 0.34],
                  fill=CORAL + (170,))
    # eyes
    for s in (-1, 1):
        ex = cx + s * r * 0.36
        d.ellipse([ex - r * 0.11, cy - r * 0.30, ex + r * 0.11, cy - r * 0.06], fill=COCOA + (255,))
        d.ellipse([ex - r * 0.04, cy - r * 0.25, ex + r * 0.03, cy - r * 0.18], fill=(255, 255, 255, 210))
    if happy:
        d.arc([cx - r * 0.42, cy - r * 0.02, cx + r * 0.42, cy + r * 0.58], start=10, end=170,
              fill=COCOA + (255,), width=9)
    else:
        # teardrops
        for s in (-1, 1):
            ex = cx + s * r * 0.36
            d.polygon([(ex - r * 0.07, cy + r * 0.02), (ex + r * 0.07, cy + r * 0.02), (ex, cy + r * 0.30)],
                      fill=TEAL_L + (255,))
        d.arc([cx - r * 0.30, cy + r * 0.30, cx + r * 0.30, cy + r * 0.62], start=190, end=350,
              fill=COCOA + (255,), width=9)
    return add_noise(im, 3, 12)

def special_level_img(size):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    card = Image.new("RGBA", (w, int(h * 0.42)), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([2, 2, w - 3, card.height - 3], radius=12, fill=TERRA + (255,),
                        outline=COCOA + (255,), width=4)
    t = text_img(TEXT["special"], (w - 16, card.height - 18), CREAM, outline=COCOA, ow=2)
    card.alpha_composite(t, (8, 8))
    im.alpha_composite(card, (0, 0))
    b = button((int(w * 0.9), int(h * 0.32)), MUSTARD_D, radius=int(h * 0.16), label=TEXT["explore"],
               text_size=0.5)
    im.alpha_composite(b, (int(w * 0.05), int(h * 0.48)))
    return add_noise(im, 3, 5)

def icon_pill(size, col, glyph_fn, glyph_col=CREAM):
    w, h = size
    im = button(size, col, radius=h * 0.46, outline_col=COCOA, dark_edge=False, gloss=True)
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    glyph_fn(ImageDraw.Draw(layer), int(w * 0.9), int(h * 0.9), glyph_col, max(2, h // 16))
    im.alpha_composite(layer, (int(w * 0.04), int(h * 0.05)))
    return im

def reward_button(size):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    card = button((int(w * 0.95), int(h * 0.78)), CREAM, radius=int(h * 0.10), outline_col=COCOA,
                  dark_edge=False, gloss=True)
    im.alpha_composite(card, (int(w * 0.025), int(h * 0.16)))
    # medal
    m = Image.new("RGBA", (int(w * 0.24), int(w * 0.24)), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    r = m.width * 0.36
    d.ellipse([m.width / 2 - r, m.height * 0.30, m.width / 2 + r, m.height * 0.30 + 2 * r],
              fill=MUSTARD + (255,), outline=COCOA + (255,), width=5)
    d.rectangle([m.width * 0.38, 0, m.width * 0.46, m.height * 0.34], fill=TERRA + (255,))
    d.rectangle([m.width * 0.54, 0, m.width * 0.62, m.height * 0.34], fill=TERRA + (255,))
    im.alpha_composite(m, (int(w * 0.38), 0))
    # text two lines
    t1 = text_img("看短片", (int(w * 0.8), int(h * 0.26)), TERRA, outline=CREAM, ow=3)
    t2 = text_img("领黏土", (int(w * 0.8), int(h * 0.24)), TEAL, outline=CREAM, ow=3)
    im.alpha_composite(t1, (int(w * 0.1), int(h * 0.36)))
    im.alpha_composite(t2, (int(w * 0.1), int(h * 0.60)))
    # coins
    d = ImageDraw.Draw(im)
    for i, (cx, cy) in enumerate([(w * 0.30, h * 0.90), (w * 0.38, h * 0.92), (w * 0.46, h * 0.90)]):
        rr = w * 0.035
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=MUSTARD + (255,), outline=COCOA + (255,), width=3)
    return add_noise(im, 3, 88)

def star_strip(size, n, empty=False):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cw = w // n
    for i in range(n):
        s = min(cw, h)
        st = star_rating((s, s), MUSTARD, empty)
        im.alpha_composite(st, (i * cw + (cw - s) // 2, (h - s) // 2))
    return im

def countdown_ring(size):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (w / 2, h / 2)
    for k, col, wd in [(0.98, CREAM, 0.10), (0.88, MUSTARD, 0.055), (0.78, TEAL_L, 0.035)]:
        r = min(w, h) / 2 * k
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=col + (255,), width=int(min(w, h) * wd))
    return add_noise(im, 3, 4)

def glow_circle(size):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(24):
        r = min(w, h) / 2 * (1 - i / 30)
        a = int(14 + i * 3)
        d.ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], fill=MUSTARD + (a,))
    d.ellipse([w * 0.22, h * 0.22, w * 0.78, h * 0.78], fill=(255, 250, 238, 235))
    return im.filter(ImageFilter.GaussianBlur(2))

def tutorial_hand(size, variant):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    off = [0, 30, -20][variant]
    cx = w * 0.5 + off
    col = CREAM
    # palm
    d.ellipse([cx - w * 0.13, h * 0.44, cx + w * 0.13, h * 0.78], fill=col + (240,), outline=COCOA + (255,), width=10)
    d.rounded_rectangle([cx - w * 0.05, h * 0.26, cx + w * 0.04, h * 0.56], radius=w * 0.04,
                        fill=col + (240,), outline=COCOA + (255,), width=10)
    d.rounded_rectangle([cx - w * 0.14, h * 0.48, cx - w * 0.09, h * 0.70], radius=w * 0.03,
                        fill=col + (240,), outline=COCOA + (255,), width=10)
    # tap ripples
    d.arc([cx - w * 0.24, h * 0.14, cx + w * 0.24, h * 0.52], start=200, end=340,
          fill=MUSTARD + (200,), width=8)
    return im

def theme_card(size, idx):
    w, h = size
    if idx == 2:
        base = scenic_bg((w, h), (255, 240, 214), (243, 205, 165), ((OLIVE, 0.62), (SAND, 0.78)), 0.8, blocks=True)
    else:
        base = scenic_bg((w, h), (240, 248, 236), (206, 224, 196), ((OLIVE_D, 0.60), (TEAL_L, 0.76)), 0.8, blocks=True)
    m = rounded_mask((w, h), 34)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(soft_shadow(m, (0, 8), 10, 90))
    out.paste(base, (0, 0), m)
    d = ImageDraw.Draw(out)
    d.rounded_rectangle([4, 4, w - 5, h - 5], radius=34, outline=COCOA + (255,), width=10)
    return out

def tint_vfx(rel, col):
    im = src(rel)
    a = im.getchannel("A")
    arr = np.array(im.convert("RGB")).astype(np.float32)
    m = max(col) or 1
    tint = np.array(col, np.float32) / m
    rgb = np.clip(arr * tint[None, None, :], 0, 255)
    out = Image.fromarray(rgb.astype(np.uint8), "RGB").convert("RGBA")
    out.putalpha(a)
    return emit(rel, out)

def clay_texture(rel):
    im = src(rel)
    w, h = im.size
    base = vgrad((w, h), (255, 249, 238), (243, 226, 202))
    rng = random.Random(3)
    d = ImageDraw.Draw(base)
    n = max(60, (w * h) // 9000)
    for i in range(n):
        cx, cy = rng.uniform(0, w), rng.uniform(0, h)
        r = rng.uniform(w * 0.002, w * 0.006)
        c = rng.choice([(214, 104, 74), (240, 178, 60), (140, 168, 117), (86, 141, 130), (233, 207, 169)])
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c + (40,))
    base = base.filter(ImageFilter.GaussianBlur(0.6))
    base = add_noise(base, 6, 12)
    base.putalpha(255)
    return emit(rel, base)

PAL = [(255, 246, 231), (238, 222, 196), (74, 52, 38), (212, 104, 74), (238, 141, 108),
       (240, 178, 60), (140, 168, 117), (47, 97, 89), (86, 141, 130), (122, 84, 104),
       (255, 252, 244), (233, 207, 169)]

def thumb_recolor(rel):
    im = src(rel)
    w, h = im.size
    rgb = im.convert("RGB")
    nw = max(12, min(44, round(w / 7.0)))
    nh = max(8, round(nw * h / float(w)))
    small = rgb.resize((nw, nh), Image.LANCZOS)
    arr = np.array(small).astype(np.int32)
    pal = np.array(PAL, np.int32)
    idx = ((arr[:, :, None, :] - pal[None, None, :, :]) ** 2).sum(3).argmin(2)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    cw, ch = w / nw, h / nh
    gap = max(0.6, min(cw, ch) * 0.12)
    for y in range(nh):
        for x in range(nw):
            c = PAL[idx[y, x]]
            x0, y0 = x * cw + gap / 2, y * ch + gap / 2
            d.rounded_rectangle([x0, y0, x0 + cw - gap, y0 + ch - gap],
                                radius=min(cw, ch) * 0.3, fill=c + (255,))
    # soft clay sheen
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([-w * 0.2, -h * 0.5, w * 1.1, h * 0.55], fill=(255, 255, 255, 40))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(2, w * 0.02))))
    return emit(rel, out)

if __name__ == "__main__":
    main()
