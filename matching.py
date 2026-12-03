"""Ashtakoota Marriage Matching (36 Gunas) Engine."""

def calculate_matching(boy_moon_nak, boy_moon_sign, girl_moon_nak, girl_moon_sign):
    # 1. Varna (1 Point)
    varna_map = {0:0, 1:0, 2:0, 3:0, 4:1, 5:1, 6:1, 7:1, 8:2, 9:2, 10:2, 11:2}
    boy_varna = varna_map.get(boy_moon_sign, 0)
    girl_varna = varna_map.get(girl_moon_sign, 0)
    varna_score = 1 if boy_varna >= girl_varna else 0
    
    # 2. Vashya (2 Points)
    vashya_map = {0:0, 1:0, 2:1, 3:1, 4:2, 5:2, 6:3, 7:3, 8:4, 9:4, 10:4, 11:3}
    boy_vashya = vashya_map.get(boy_moon_sign, 0)
    girl_vashya = vashya_map.get(girl_moon_sign, 0)
    vashya_score = 2 if boy_vashya == girl_vashya else (1 if abs(boy_vashya - girl_vashya) == 1 else 0)

    # 3. Tara (3 Points)
    tara_diff_boy = (girl_moon_nak - boy_moon_nak) % 27
    tara_diff_girl = (boy_moon_nak - girl_moon_nak) % 27
    boy_tara = tara_diff_boy % 9
    girl_tara = tara_diff_girl % 9
    tara_score = 3
    if boy_tara in [2, 4, 6, 8] or girl_tara in [2, 4, 6, 8]:
        tara_score = 0
    elif (boy_tara == 0 or girl_tara == 0):
        tara_score = 1.5

    # 4. Yoni (4 Points)
    yoni_map = [0, 1, 2, 3, 4, 5, 6, 7, 8, 8, 7, 6, 5, 4, 3, 2, 1, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8]
    boy_yoni = yoni_map[boy_moon_nak]
    girl_yoni = yoni_map[girl_moon_nak]
    yoni_score = 4 if boy_yoni == girl_yoni else (2 if boy_yoni != girl_yoni else 0)

    # 5. Graha Maitri (5 Points)
    lords = [1, 6, 3, 2, 0, 3, 6, 1, 4, 7, 7, 4]
    boy_lord = lords[boy_moon_sign]
    girl_lord = lords[girl_moon_sign]
    maitri_score = 5 if boy_lord == girl_lord else 3 

    # 6. Gana (6 Points)
    gana_map = [0, 1, 1, 2, 0, 1, 0, 0, 2, 2, 1, 1, 0, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 0]
    boy_gana = gana_map[boy_moon_nak]
    girl_gana = gana_map[girl_moon_nak]
    if boy_gana == girl_gana:
        gana_score = 6
    elif boy_gana == 0 or girl_gana == 0:
        gana_score = 0
    else:
        gana_score = 3

    # 7. Bhakoot (7 Points)
    rashi_diff = (boy_moon_sign - girl_moon_sign) % 12
    if rashi_diff in [1, 5, 7, 11]:
        bhakoot_score = 0
    else:
        bhakoot_score = 7

    # 8. Nadi (8 Points)
    nadi_map = [0, 1, 2, 0, 1, 2, 0, 1, 2, 0, 1, 2, 0, 1, 2, 0, 1, 2, 0, 1, 2, 0, 1, 2, 0, 1, 2]
    boy_nadi = nadi_map[boy_moon_nak]
    girl_nadi = nadi_map[girl_moon_nak]
    nadi_score = 8 if boy_nadi != girl_nadi else 0

    total_score = varna_score + vashya_score + tara_score + yoni_score + maitri_score + gana_score + bhakoot_score + nadi_score

    return {
        "total_score": total_score,
        "max_score": 36,
        "details": {
            "varna": varna_score,
            "vashya": vashya_score,
            "tara": tara_score,
            "yoni": yoni_score,
            "graha_maitri": maitri_score,
            "gana": gana_score,
            "bhakoot": bhakoot_score,
            "nadi": nadi_score
        },
        "suggestion": "उत्कृष्ट मिलान" if total_score >= 28 else ("राम्रो मिलान" if total_score >= 18 else "सामान्य मिलान")
    }
