"""Yogas and Doshas calculation module."""

def calculate_yogas_doshas(positions):
    result = {}

    # 1. Manglik Dosha
    manglik_houses = [1, 4, 7, 8, 12]
    mars_house = positions.get("Mars", {}).get("house")
    
    if mars_house in manglik_houses:
        result["manglik_dosha"] = {
            "is_present": True,
            "description": f"मंगल ग्रह {mars_house} भावमा रहेको हुनाले मांगलिक दोष (Manglik Dosha) रहेको छ।"
        }
    else:
        result["manglik_dosha"] = {
            "is_present": False,
            "description": "मांगलिक दोष (Manglik Dosha) छैन।"
        }

    # 2. Gajakesari Yoga
    moon_sign = positions.get("Moon", {}).get("sign_index", 0)
    jupiter_sign = positions.get("Jupiter", {}).get("sign_index", 0)
    distance = (jupiter_sign - moon_sign) % 12 + 1
    
    if distance in [1, 4, 7, 10]:
        result["gajakesari_yoga"] = {
            "is_present": True,
            "description": "बृहस्पति चन्द्रमाबाट केन्द्र (१, ४, ७, वा १०) भावमा रहेको हुनाले गजकेसरी योग (Gajakesari Yoga) बनेको छ।"
        }
    else:
        result["gajakesari_yoga"] = {
            "is_present": False,
            "description": "गजकेसरी योग (Gajakesari Yoga) छैन।"
        }

    # 3. Kaal Sarp Dosha
    rahu_lon = positions.get("Rahu", {}).get("longitude", 0)
    ketu_lon = positions.get("Ketu", {}).get("longitude", 0)
    planets_to_check = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    
    rahu = rahu_lon % 360
    ketu = ketu_lon % 360
    
    count_rahu_to_ketu = 0
    count_ketu_to_rahu = 0
    
    for p in planets_to_check:
        p_lon = positions.get(p, {}).get("longitude", 0) % 360
        if rahu < ketu:
            if rahu < p_lon < ketu:
                count_rahu_to_ketu += 1
            else:
                count_ketu_to_rahu += 1
        else:
            if ketu < p_lon < rahu:
                count_ketu_to_rahu += 1
            else:
                count_rahu_to_ketu += 1
                
    if count_rahu_to_ketu == 7 or count_ketu_to_rahu == 7:
        result["kaal_sarp_dosha"] = {
            "is_present": True,
            "description": "राहु र केतुको बीचमा सबै ७ ग्रहहरू रहेका हुनाले कालसर्प दोष (Kaal Sarp Dosha) रहेको छ।"
        }
    else:
        result["kaal_sarp_dosha"] = {
            "is_present": False,
            "description": "कालसर्प दोष (Kaal Sarp Dosha) छैन।"
        }

    # 4. Pitru Dosha
    sun_sign = positions.get("Sun", {}).get("sign_index")
    moon_sign_val = positions.get("Moon", {}).get("sign_index")
    rahu_sign = positions.get("Rahu", {}).get("sign_index")
    ketu_sign = positions.get("Ketu", {}).get("sign_index")
    
    if sun_sign == rahu_sign or sun_sign == ketu_sign or moon_sign_val == rahu_sign or moon_sign_val == ketu_sign:
        result["pitru_dosha"] = {
            "is_present": True,
            "description": "सूर्य वा चन्द्रमा राहु/केतुसँगै एउटै राशिमा रहेको हुनाले पितृ दोष (Pitru Dosha) रहेको छ।"
        }
    else:
        result["pitru_dosha"] = {
            "is_present": False,
            "description": "पितृ दोष (Pitru Dosha) छैन।"
        }

    return result
