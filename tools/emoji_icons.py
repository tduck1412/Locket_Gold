"""Emoji icons for the filter menu (replaces the letter tiles).

Glyphs come from Noto Color Emoji (SIL Open Font License), rendered locally to PNG.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

EMOJI = {
    # reference / Locket effects
    "stk_rose_flower": "🌹", "stk_spooky_ghost": "👻", "stk_pirate_hat": "🏴‍☠️", "stk_volcano_lava": "🌋",
    "stk_rain_storm": "⛈️", "stk_fortnite_llama": "🦙", "stk_watercolor_art": "🎨", "stk_golden_hour": "🌇",
    "stk_jungle_leaf": "🌴", "stk_cute_zombie": "🧟", "stk_fireworks": "🎆", "stk_new_year_2026": "🎊",
    "stk_harry_potter": "🧙", "stk_minecraft": "🧱", "stk_fire_flame": "🔥", "stk_giant_spider": "🕷️",
    "stk_ocean_underwater": "🐠", "stk_ufo_alien": "🛸", "stk_dio_pm2": "🔮", "stk_dio_looksmaxing": "😎",
    "stk_dio_influencer": "🤳", "stk_dio_toothless": "😁", "stk_dio_orange_wig": "👩‍🦰", "stk_dio_bye_brows": "🤨",
    "stk_dio_braces": "😬", "stk_dio_tatted": "🐉", "stk_dio_bearded": "🧔", "stk_dio_buns": "🍡",
    "stk_dio_mohawk": "🤘", "stk_dio_bob": "💇", "stk_dio_bowling_ball": "🎳", "stk_dio_bleached_hair": "👱",
    "stk_dio_princess": "👸", "stk_dio_cash": "💸", "stk_dio_slimed": "🟢", "stk_dio_happy_birthday": "🎂",
    "disco_lights": "🪩", "stk_dio_flower_crown": "🌼", "stk_dio_cutesy": "🥰", "stk_dio_sticker_face": "🤪",
    "stk_dio_love_bug": "🐞", "stk_dio_cowboy": "🤠", "stk_dio_giraffe": "🦒", "stk_dio_wedding": "💍",
    "stk_dio_clown": "🤡", "stk_dio_sweat_hearts": "💕", "stk_dio_bearded_holiday": "🎅", "stk_dio_frosty": "⛄",
    "stk_dio_elf": "🧝", "stk_dio_santa": "🎅", "stk_dio_easter_bunny": "🐰", "stk_dio_leprechaun": "☘️",
    "stk_dio_easter_chick": "🐣", "stk_dio_lucky_face": "🍀",
    # Tduc originals
    "tduc_film_vintage": "🎞️", "tduc_bw_noir": "🎬", "tduc_pencil_sketch": "✏️", "tduc_neon_glow": "💜",
    "tduc_snow_fall": "❄️", "tduc_ao_dai": "👘", "tduc_non_la": "👒", "tduc_tet_lixi": "🧧",
    "tduc_christmas_sweater": "🧶", "tduc_cat_buddy": "🐱", "tduc_anime_style": "🌸",
    # Camera filters
    "tduc_cam_disposable": "📸", "tduc_cam_ccd": "📷", "tduc_cam_digicam": "📱", "tduc_cam_retro70": "🕺",
    "tduc_cam_polaroid": "🖼️", "tduc_cam_film_warm": "🌅", "tduc_cam_film_green": "🌿", "tduc_cam_cinematic": "🎥",
    "tduc_cam_sepia": "📜", "tduc_cam_vhs": "📼", "tduc_cam_lomo": "🔆", "tduc_cam_cross": "🌈",
    "tduc_cam_pastel": "🍬", "tduc_cam_matte": "🌫️", "tduc_cam_bright": "☀️", "tduc_cam_moody": "🌒",
    "tduc_cam_infrared": "🌺", "tduc_cam_nightflash": "⚡",
    # Studio AI
    "tduc_st_portrait": "🧑‍🎨", "tduc_st_clay": "🧸", "tduc_st_oil": "🖌️", "tduc_st_3d_toon": "🎠",
    "tduc_st_chibi": "🍥", "tduc_st_popart": "💥", "tduc_st_ukiyoe": "🌊", "tduc_st_figurine": "🗿",
    "tduc_st_plush": "🧶", "tduc_st_papercut": "✂️", "tduc_st_sticker": "🏷️", "tduc_st_korean_profile": "💫",
    "tduc_st_yearbook": "🎓", "tduc_st_bw_studio": "🖤", "tduc_st_renaissance": "🖼️", "tduc_st_ink": "🖋️",
    # Pets
    "tduc_pet_puppy": "🐶", "tduc_pet_kitten_arms": "🐈", "tduc_pet_bunny": "🐇", "tduc_pet_hamster": "🐹",
    "tduc_pet_teddy": "🧸", "tduc_pet_corgi": "🐕", "tduc_pet_shiba": "🦊", "tduc_pet_golden": "🦮",
    "tduc_pet_parrot": "🦜", "tduc_pet_duckling": "🐥", "tduc_pet_panda": "🐼", "tduc_pet_hedgehog": "🦔",
    "tduc_pet_fox": "🦊", "tduc_pet_penguin": "🐧",
    # Scenes
    "tduc_sc_supercar": "🏎️", "tduc_sc_jet": "🛩️", "tduc_sc_paris": "🗼", "tduc_sc_tokyo": "🌃",
    "tduc_sc_seoul": "🏙️", "tduc_sc_beach": "🏝️", "tduc_sc_snow_mountain": "🏔️", "tduc_sc_sunset": "🌅",
    "tduc_sc_halong": "⛵", "tduc_sc_hoian": "🏮", "tduc_sc_dalat": "🌲", "tduc_sc_newyork": "🗽",
    "tduc_sc_santorini": "🏛️", "tduc_sc_sakura": "🌸", "tduc_sc_desert": "🐫", "tduc_sc_swiss": "🚠",
    "tduc_sc_venice": "🛶", "tduc_sc_yacht": "🛥️", "tduc_sc_sunflower": "🌻", "tduc_sc_lavender": "💐",
    "tduc_sc_saigon": "🛵", "tduc_sc_aurora": "🌌",
    # Art
    "tduc_art_flowers": "🌷", "tduc_art_pastel_dream": "🦄", "tduc_art_comic": "💬", "tduc_art_fantasy": "🐉",
    "tduc_art_galaxy": "🌌", "tduc_art_butterfly": "🦋", "tduc_art_cherry_rain": "🌸", "tduc_art_stained": "🪟",
    "tduc_art_mosaic": "🧩", "tduc_art_starry": "🌠", "tduc_art_bokeh": "✨", "tduc_art_rainbow": "🌈",
    "tduc_art_gold_glitter": "🌟", "tduc_art_double": "👥",
    # Looks
    "tduc_look_glasses": "👓", "tduc_look_sunglasses": "🕶️", "tduc_look_wavy_hair": "💁‍♀️", "tduc_look_pink_hair": "🎀",
    "tduc_look_hanbok": "👘", "tduc_look_suit": "🤵", "tduc_look_pearls": "🦪", "tduc_look_beret": "👒",
    "tduc_look_hoodie": "🧥", "tduc_look_flower_crown": "💮",
}

_font = None


def render(emoji: str, px: int) -> Image.Image:
    """Emoji as an RGBA image, px wide (Noto bitmaps are 136x128 at size 109)."""
    global _font
    if _font is None:
        _font = ImageFont.truetype(FONT, 109)
    canvas = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(canvas).text((80, 80), emoji, font=_font, embedded_color=True, anchor="mm")
    box = canvas.getbbox()
    if not box:
        raise ValueError("emoji not in font: %r" % emoji)
    g = canvas.crop(box)
    scale = px / max(g.size)
    return g.resize((max(1, round(g.width * scale)), max(1, round(g.height * scale))), Image.LANCZOS)


def make_emoji_icon(path: Path, emoji: str) -> None:
    size = 240
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    g = render(emoji, 196)
    img.alpha_composite(g, ((size - g.width) // 2, (size - g.height) // 2))
    img.save(path, format="PNG", optimize=True)


def emoji_for(fid: str, name: str = "") -> str:
    if fid in EMOJI:
        return EMOJI[fid]
    for prefix, e in (("tduc_cam_", "📷"), ("tduc_pet_", "🐾"), ("tduc_sc_", "🌍"), ("tduc_art_", "🎨"),
                      ("tduc_st_", "✨"), ("tduc_look_", "💄")):
        if fid.startswith(prefix):
            return e
    return "✨"
