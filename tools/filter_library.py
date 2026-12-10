"""Tduc filter library: 120 effects in the six groups of the specification.

Each new effect: (id, Vietnamese name, colors, sfSymbol, prompt). Local camera
looks (ids in backend/filters.py LOCAL_FILTERS) never call AI; their prompt is
only a description. AI effects use one shared image model with many prompts.

Only effects whose live test result in tools/filter_status.json is PASS are
shown in the Locket menu (spec 15.4: "chỉ bật mẫu đã test").
"""
from __future__ import annotations

KEEP = ("Keep the person's face, identity, expression, pose, framing and background unchanged. "
        "Do not add new people.")
KEEP_FACE = ("Keep the same people with the same faces, identities, expressions and poses, "
             "photorealistic, natural lighting that matches the photo. Do not add new people.")
STYLE = ("Keep the same people, faces, poses, clothing and composition, only change the rendering style.")


def _pet(animal: str) -> str:
    return (f"Add {animal} next to the person, close to them as if posing together for the photo, "
            f"with realistic fur or feathers, lighting and shadows that match the photo. {KEEP}")


def _scene(place: str) -> str:
    return (f"Replace the background with {place}. Place the person naturally in the new scene with "
            f"matching light, perspective and shadows, as a real travel photo. {KEEP_FACE}")


CAMERA = [  # all local, free
    ("tduc_cam_disposable", "Disposable", ["#F59E0B", "#78350F"], "camera", "Disposable film camera look with flash, grain and date stamp."),
    ("tduc_cam_ccd", "CCD", ["#22D3EE", "#E0F2FE"], "camera.aperture", "Early 2000s CCD compact camera look."),
    ("tduc_cam_digicam", "Digicam Y2K", ["#EC4899", "#FDE68A"], "camera.fill", "Y2K digital camera look with flash and date stamp."),
    ("tduc_cam_retro70", "Retro 70s", ["#C2410C", "#FDBA74"], "sun.haze", "Faded warm 1970s print."),
    ("tduc_cam_polaroid", "Polaroid Fade", ["#FEF3C7", "#67E8F9"], "photo", "Soft instant film colours."),
    ("tduc_cam_film_warm", "Film Vàng", ["#D97706", "#FEF3C7"], "film", "Warm golden film stock."),
    ("tduc_cam_film_green", "Film Xanh", ["#15803D", "#D1FAE5"], "film", "Cool film stock with green shadows."),
    ("tduc_cam_cinematic", "Điện Ảnh", ["#0F766E", "#F97316"], "film.stack", "Teal and orange movie grade with letterbox bars."),
    ("tduc_cam_sepia", "Sepia Xưa", ["#92400E", "#FDE68A"], "clock.arrow.circlepath", "Old sepia photograph."),
    ("tduc_cam_vhs", "VHS", ["#7C3AED", "#22D3EE"], "tv", "VHS tape look with colour bleed and scanlines."),
    ("tduc_cam_lomo", "Lomo", ["#BE123C", "#FACC15"], "circle.circle", "Saturated lomography with heavy vignette."),
    ("tduc_cam_cross", "Cross Process", ["#84CC16", "#1D4ED8"], "arrow.triangle.swap", "Cross-processed slide film colours."),
    ("tduc_cam_pastel", "Pastel Dịu", ["#F9A8D4", "#C4B5FD"], "cloud", "Soft pastel airy look."),
    ("tduc_cam_matte", "Matte", ["#78716C", "#E7E5E4"], "square.dashed", "Matte faded look."),
    ("tduc_cam_bright", "Trong Trẻo", ["#FDE68A", "#E0F2FE"], "sun.max", "Bright clean high-key look."),
    ("tduc_cam_moody", "Moody", ["#1F2937", "#0F766E"], "moon", "Dark moody desaturated look."),
    ("tduc_cam_infrared", "Hồng Infrared", ["#DB2777", "#FBCFE8"], "leaf", "Pink infrared foliage."),
    ("tduc_cam_nightflash", "Flash Đêm", ["#111827", "#F9FAFB"], "bolt", "Night party flash photo."),
]

STUDIO = [
    ("tduc_st_portrait", "Chân Dung Studio", ["#1F2937", "#D1D5DB"], "person.crop.square",
     "Turn the photo into a professional studio portrait with soft key light, a clean seamless grey backdrop "
     "and gentle background blur. " + KEEP_FACE),
    ("tduc_st_clay", "Búp Bê Đất Sét", ["#F59E0B", "#FDE68A"], "hand.raised",
     "Recreate the photo as a handmade claymation figure scene: the people become cute clay figures with "
     "visible fingerprint texture and soft studio lighting. " + STYLE),
    ("tduc_st_oil", "Sơn Dầu", ["#92400E", "#FCD34D"], "paintbrush",
     "Repaint the photo as a classical oil painting on canvas with rich visible brush strokes and warm "
     "gallery lighting. " + STYLE),
    ("tduc_st_3d_toon", "Hoạt Hình 3D", ["#3B82F6", "#FDE68A"], "cube",
     "Recreate the photo as a high quality 3D animated movie still with soft global illumination, big "
     "expressive eyes and smooth stylised skin. " + STYLE),
    ("tduc_st_chibi", "Chibi", ["#F472B6", "#FDE68A"], "face.smiling",
     "Redraw the people as adorable chibi characters with big heads and small bodies in a clean pastel "
     "illustration, same outfits and colors. " + STYLE),
    ("tduc_st_popart", "Pop Art", ["#EF4444", "#FACC15"], "circle.grid.cross",
     "Turn the photo into bold 1960s pop art with halftone dots, thick black outlines and flat bright "
     "primary colors. " + STYLE),
    ("tduc_st_ukiyoe", "Tranh Khắc Gỗ Nhật", ["#1E3A8A", "#FDE68A"], "water.waves",
     "Repaint the photo as a traditional Japanese ukiyo-e woodblock print with flat colors, fine outlines "
     "and textured paper. " + STYLE),
    ("tduc_st_figurine", "Mô Hình Figure", ["#6366F1", "#E0E7FF"], "figure.stand",
     "Turn each person into a detailed collectible figurine standing on a round clear base, glossy painted "
     "plastic, photographed on a desk. " + STYLE),
    ("tduc_st_plush", "Búp Bê Len", ["#FB7185", "#FFE4E6"], "teddybear",
     "Recreate the people as soft knitted wool dolls with yarn texture and button details, cozy lighting. "
     + STYLE),
    ("tduc_st_papercut", "Giấy Cắt Lớp", ["#0EA5E9", "#FEF3C7"], "square.stack.3d.up",
     "Recreate the photo as layered paper-cut art with stacked colored paper layers and soft drop shadows. "
     + STYLE),
    ("tduc_st_sticker", "Sticker Dễ Thương", ["#A855F7", "#FDE68A"], "seal",
     "Turn the people into a cute die-cut sticker illustration with a thick white border, clean flat "
     "colors, on a plain light background. " + STYLE),
    ("tduc_st_korean_profile", "Ảnh Profile Hàn", ["#FBCFE8", "#F5F5F4"], "camera.macro",
     "Make it a Korean photo studio profile shot: bright soft even lighting, clean pastel backdrop, "
     "flawless natural retouching while keeping real skin texture. " + KEEP_FACE),
    ("tduc_st_yearbook", "Kỷ Yếu 90s", ["#2563EB", "#BFDBFE"], "book.closed",
     "Make it a 1990s school yearbook portrait with a mottled blue studio backdrop, soft flash and slight "
     "film grain. " + KEEP_FACE),
    ("tduc_st_bw_studio", "Studio Đen Trắng", ["#000000", "#E5E5E5"], "circle.lefthalf.filled",
     "Make it a dramatic black and white fine-art studio portrait with deep shadows and a single soft "
     "light. " + KEEP_FACE),
    ("tduc_st_renaissance", "Tranh Phục Hưng", ["#7C2D12", "#FDE68A"], "building.columns",
     "Repaint the photo as a Renaissance oil portrait with soft sfumato shading, dark background and "
     "period-style clothing. Keep the same faces and poses."),
    ("tduc_st_ink", "Thủy Mặc", ["#111827", "#F5F5F4"], "drop",
     "Repaint the photo as an East Asian ink wash painting with flowing black ink, soft grey washes and "
     "rice paper texture. " + STYLE),
]

PETS = [
    ("tduc_pet_puppy", "Cún Con Bên Cạnh", ["#D97706", "#FEF3C7"], "pawprint", _pet("one fluffy puppy")),
    ("tduc_pet_kitten_arms", "Ôm Mèo Con", ["#F97316", "#FFEDD5"], "pawprint.fill",
     "Place one small fluffy kitten in the person's arms, held gently against the chest, with realistic fur "
     "and lighting. " + KEEP),
    ("tduc_pet_bunny", "Thỏ Trắng", ["#F5F5F4", "#FBCFE8"], "hare", _pet("one fluffy white bunny")),
    ("tduc_pet_hamster", "Hamster", ["#F59E0B", "#FEF3C7"], "circle.hexagongrid", "Add one tiny cute hamster sitting on the person's shoulder. " + KEEP),
    ("tduc_pet_teddy", "Gấu Bông", ["#A16207", "#FDE68A"], "teddybear", _pet("one big soft brown teddy bear")),
    ("tduc_pet_corgi", "Corgi", ["#EA580C", "#FFEDD5"], "pawprint", _pet("one happy corgi dog")),
    ("tduc_pet_shiba", "Shiba", ["#C2410C", "#FED7AA"], "pawprint", _pet("one smiling shiba inu dog")),
    ("tduc_pet_golden", "Golden Retriever", ["#CA8A04", "#FEF9C3"], "pawprint", _pet("one friendly golden retriever dog")),
    ("tduc_pet_parrot", "Vẹt Màu", ["#16A34A", "#FACC15"], "bird", "Add one colorful parrot perched on the person's shoulder. " + KEEP),
    ("tduc_pet_duckling", "Vịt Con", ["#FACC15", "#FEF9C3"], "bird.fill", _pet("two tiny yellow ducklings")),
    ("tduc_pet_panda", "Gấu Trúc Con", ["#111827", "#F5F5F4"], "circle.circle", _pet("one baby panda")),
    ("tduc_pet_hedgehog", "Nhím Con", ["#78716C", "#FDE68A"], "leaf", "Place one tiny hedgehog in the person's open hand. " + KEEP),
    ("tduc_pet_fox", "Cáo Con", ["#EA580C", "#FFF7ED"], "pawprint", _pet("one fluffy red fox cub")),
    ("tduc_pet_penguin", "Chim Cánh Cụt", ["#0F172A", "#E0F2FE"], "snowflake", _pet("one small baby penguin")),
]

SCENES = [
    ("tduc_sc_supercar", "Lái Siêu Xe", ["#DC2626", "#111827"], "car.fill",
     "Place the person sitting in the driver's seat of a sleek red sports car with no logos, on a coastal "
     "road at golden hour, as a real photo. " + KEEP_FACE),
    ("tduc_sc_jet", "Chuyên Cơ Riêng", ["#1E293B", "#E2E8F0"], "airplane",
     "Replace the background with the cream leather cabin of a luxury private jet with oval windows "
     "showing clouds. " + KEEP_FACE),
    ("tduc_sc_paris", "Check-in Paris", ["#1D4ED8", "#FDE68A"], "building.2", _scene("a Paris street with the Eiffel Tower behind at sunset")),
    ("tduc_sc_tokyo", "Đêm Tokyo", ["#7C3AED", "#F472B6"], "moon.stars", _scene("a neon-lit Tokyo street at night after rain")),
    ("tduc_sc_seoul", "Seoul", ["#0EA5E9", "#FBCFE8"], "building", _scene("a traditional palace courtyard in Seoul in autumn")),
    ("tduc_sc_beach", "Biển Nhiệt Đới", ["#06B6D4", "#FEF3C7"], "beach.umbrella", _scene("a tropical white sand beach with turquoise water and palm trees")),
    ("tduc_sc_snow_mountain", "Núi Tuyết", ["#38BDF8", "#F8FAFC"], "mountain.2", _scene("snowy alpine mountains under a clear blue sky")),
    ("tduc_sc_sunset", "Hoàng Hôn", ["#F97316", "#7C3AED"], "sunset", _scene("a glowing orange and purple sunset over the sea")),
    ("tduc_sc_halong", "Vịnh Hạ Long", ["#0D9488", "#CCFBF1"], "water.waves", _scene("Ha Long Bay in Vietnam with limestone islands and emerald water")),
    ("tduc_sc_hoian", "Phố Cổ Hội An", ["#F59E0B", "#B91C1C"], "lamp.ceiling", _scene("Hoi An ancient town in Vietnam at night with colorful silk lanterns")),
    ("tduc_sc_dalat", "Đà Lạt Rừng Thông", ["#166534", "#DCFCE7"], "tree", _scene("a misty pine forest in Da Lat, Vietnam in the morning")),
    ("tduc_sc_newyork", "New York", ["#F59E0B", "#1E293B"], "building.2.fill", _scene("a busy New York City avenue with yellow taxis and skyscrapers")),
    ("tduc_sc_santorini", "Santorini", ["#2563EB", "#F8FAFC"], "house", _scene("white houses with blue domes in Santorini above the Aegean sea")),
    ("tduc_sc_sakura", "Hoa Anh Đào Kyoto", ["#F9A8D4", "#FDF2F8"], "camera.macro", _scene("a Kyoto temple path under blooming cherry blossoms")),
    ("tduc_sc_aurora", "Bắc Cực Quang", ["#22C55E", "#1E1B4B"], "sparkles", _scene("a snowy night landscape under green northern lights")),
    ("tduc_sc_desert", "Sa Mạc", ["#D97706", "#FDE68A"], "sun.dust", _scene("golden sand dunes in a desert at sunset")),
    ("tduc_sc_swiss", "Thụy Sĩ", ["#16A34A", "#E0F2FE"], "tram", _scene("a green Swiss alpine valley with a red train and snowy peaks")),
    ("tduc_sc_venice", "Venice", ["#0EA5E9", "#FDE68A"], "ferry", _scene("a Venice canal with gondolas and old colorful buildings")),
    ("tduc_sc_yacht", "Du Thuyền", ["#0369A1", "#F8FAFC"], "sailboat", _scene("the deck of a white luxury yacht on deep blue sea")),
    ("tduc_sc_sunflower", "Cánh Đồng Hướng Dương", ["#EAB308", "#166534"], "sun.min", _scene("a wide sunflower field under a blue summer sky")),
    ("tduc_sc_lavender", "Đồi Oải Hương", ["#8B5CF6", "#EDE9FE"], "leaf.fill", _scene("rows of purple lavender fields in Provence at golden hour")),
    ("tduc_sc_saigon", "Sài Gòn Về Đêm", ["#F59E0B", "#1E3A8A"], "building.columns.fill", _scene("the Saigon skyline at night by the river with city lights")),
]

ART = [
    ("tduc_art_flowers", "Hoa Nở Quanh Người", ["#EC4899", "#FCE7F3"], "camera.macro",
     "Surround the person with blooming colorful flowers growing around the edges of the frame. " + KEEP),
    ("tduc_art_pastel_dream", "Mộng Pastel", ["#C4B5FD", "#FBCFE8"], "cloud.fill",
     "Turn the photo into a dreamy pastel fantasy with soft clouds, sparkles and a pink-lilac glow. " + STYLE),
    ("tduc_art_comic", "Truyện Tranh", ["#1D4ED8", "#FACC15"], "text.bubble",
     "Redraw the photo as a colorful comic book panel with bold ink lines, halftone shading and dramatic "
     "action lines. " + STYLE),
    ("tduc_art_fantasy", "Fantasy Phép Thuật", ["#7C3AED", "#22D3EE"], "wand.and.rays",
     "Add swirling glowing magic particles and soft light trails around the person, enchanted fantasy "
     "atmosphere. " + KEEP),
    ("tduc_art_galaxy", "Dải Ngân Hà", ["#1E1B4B", "#A855F7"], "moon.stars.fill",
     "Replace the background with a vivid galaxy full of stars and nebula colors. " + KEEP_FACE),
    ("tduc_art_butterfly", "Bướm Bay", ["#3B82F6", "#FBCFE8"], "leaf",
     "Add many delicate colorful butterflies flying around the person. " + KEEP),
    ("tduc_art_cherry_rain", "Mưa Hoa Anh Đào", ["#F472B6", "#FDF2F8"], "wind",
     "Add pink cherry blossom petals falling gently through the air around the person. " + KEEP),
    ("tduc_art_stained", "Kính Màu", ["#B91C1C", "#1D4ED8"], "square.grid.3x3.fill",
     "Recreate the photo as a stained glass window with bright colored glass pieces and dark lead lines. "
     + STYLE),
    ("tduc_art_mosaic", "Tranh Khảm", ["#0F766E", "#F59E0B"], "square.grid.4x3.fill",
     "Recreate the photo as an ancient tile mosaic made of small colored stone tiles. " + STYLE),
    ("tduc_art_starry", "Bầu Trời Xoáy", ["#1E3A8A", "#FACC15"], "sparkles",
     "Repaint the photo in the style of Van Gogh's Starry Night with swirling thick brush strokes in blue "
     "and yellow. " + STYLE),
    ("tduc_art_bokeh", "Đèn Bokeh", ["#F59E0B", "#7C3AED"], "circle.hexagongrid.fill",
     "Replace the background with soft colorful bokeh city lights at night, shallow depth of field. "
     + KEEP_FACE),
    ("tduc_art_rainbow", "Cầu Vồng", ["#EF4444", "#3B82F6"], "rainbow",
     "Add a soft bright rainbow arching across the sky behind the person and a light colorful glow. " + KEEP),
    ("tduc_art_gold_glitter", "Kim Tuyến Vàng", ["#CA8A04", "#FEF3C7"], "sparkle",
     "Add sparkling gold glitter and confetti floating in the air around the person, festive glow. " + KEEP),
    ("tduc_art_double", "Phơi Sáng Kép", ["#0F172A", "#94A3B8"], "square.on.square",
     "Make an artistic double exposure: blend a misty forest landscape inside the person's silhouette "
     "on a clean light background, keep the face clearly visible."),
]

LOOKS = [
    ("tduc_look_glasses", "Kính Cận Thời Trang", ["#111827", "#E5E7EB"], "eyeglasses",
     "Put a pair of stylish black rectangular prescription glasses on the person's face, fitted naturally "
     "on the nose and ears. " + KEEP),
    ("tduc_look_sunglasses", "Kính Râm", ["#0F172A", "#FDE68A"], "sunglasses",
     "Put a pair of fashionable dark sunglasses on the person's face, fitted naturally. " + KEEP),
    ("tduc_look_wavy_hair", "Tóc Dài Uốn", ["#78350F", "#FDE68A"], "comb",
     "Change the person's hairstyle to long soft wavy hair of the same natural color. " + KEEP),
    ("tduc_look_pink_hair", "Tóc Hồng Pastel", ["#F472B6", "#FCE7F3"], "paintbrush.pointed",
     "Dye the person's hair a soft pastel pink, keeping the same hairstyle and length. " + KEEP),
    ("tduc_look_hanbok", "Hanbok", ["#DB2777", "#A5F3FC"], "tshirt",
     "Dress the person in an elegant traditional Korean hanbok with a bright jacket and full skirt. " + KEEP),
    ("tduc_look_suit", "Vest Lịch Lãm", ["#1F2937", "#9CA3AF"], "tshirt.fill",
     "Dress the person in a well-tailored dark suit with a crisp white shirt. " + KEEP),
    ("tduc_look_pearls", "Khuyên Ngọc Trai", ["#F5F5F4", "#FDE68A"], "circle.fill",
     "Add elegant pearl drop earrings and a delicate pearl necklace to the person. " + KEEP),
    ("tduc_look_beret", "Mũ Beret", ["#B91C1C", "#FEE2E2"], "hat.widebrim",
     "Put a classic French wool beret on the person's head, worn slightly tilted. " + KEEP),
    ("tduc_look_hoodie", "Hoodie Streetwear", ["#6B7280", "#F3F4F6"], "figure.walk",
     "Dress the person in an oversized streetwear hoodie with no logos or text. " + KEEP),
    ("tduc_look_flower_crown", "Vòng Hoa Đội Đầu", ["#EC4899", "#BBF7D0"], "camera.macro",
     "Put a fresh flower crown of small pink and white blossoms on the person's head. " + KEEP),
]

NEW = CAMERA + STUDIO + PETS + SCENES + ART + LOOKS

# Six groups of the specification. Existing effects are reused where they fit.
GROUPS = [
    ("group_studio_ai", "Studio AI ✨",
     ["stk_watercolor_art", "tduc_anime_style", "tduc_pencil_sketch", "stk_minecraft"] + [e[0] for e in STUDIO]),
    ("group_pet_ai", "AI · Chụp cùng thú cưng 🐾", ["tduc_cat_buddy"] + [e[0] for e in PETS]),
    ("group_scene_ai", "AI · Ghép cảnh Hot 🔥",
     ["stk_volcano_lava", "stk_ocean_underwater", "stk_jungle_leaf"] + [e[0] for e in SCENES]),
    ("group_art_ai", "AI · Nghệ thuật 🎨",
     ["tduc_neon_glow", "tduc_snow_fall", "stk_rose_flower", "stk_golden_hour", "stk_fireworks", "stk_fire_flame"]
     + [e[0] for e in ART]),
    ("group_camera", "Camera Filter 📷", ["tduc_film_vintage", "tduc_bw_noir"] + [e[0] for e in CAMERA]),
    ("group_look_ai", "AI · Diện mạo 💄",
     ["tduc_ao_dai", "tduc_non_la", "tduc_christmas_sweater", "stk_dio_bob", "stk_dio_buns",
      "stk_dio_bleached_hair", "stk_dio_mohawk", "stk_dio_cowboy", "stk_dio_wedding", "stk_pirate_hat"] + [e[0] for e in LOOKS]),
]
