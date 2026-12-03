"""Yogas and Doshas calculation module."""

def calculate_yogas_doshas(positions):
    """
    Calculate basic Yogas and Doshas based on planetary positions.
    positions: dict containing 'house' and 'sign_index' for each planet.
    """
    result = {}

    # 1. Manglik Dosha (मांगलिक दोष) check
    # Mars in 1, 4, 7, 8, or 12th house from Ascendant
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

    # 2. Gajakesari Yoga (गजकेसरी योग) check
    # Jupiter in Kendra (1, 4, 7, 10) from Moon
    moon_sign = positions.get("Moon", {}).get("sign_index", 0)
    jupiter_sign = positions.get("Jupiter", {}).get("sign_index", 0)
    
    # Calculate distance from Moon to Jupiter (1-based)
    distance = (jupiter_sign - moon_sign) % 12 + 1
    
    if distance in [1, 4, 7, 10]:
        result["gajakesari_yoga"] = {
            "is_present": True,
            "description": "बृहस्पति चन्द्रमाबाट केन्द्र (१, ४, ७, वा १०) भावमा रहेको हुनाले गजकेसरी योग (Gajakesari Yoga) बनेको छ। यसले बुद्धि, प्रतिष्ठा र भाग्यमा वृद्धि गराउँछ।"
        }
    else:
        result["gajakesari_yoga"] = {
            "is_present": False,
            "description": "गजकेसरी योग (Gajakesari Yoga) छैन।"
        }

    return result
