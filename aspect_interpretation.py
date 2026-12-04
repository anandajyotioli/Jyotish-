"""Evidence-led Parashari aspect context for Nepali Jyotish.

Only derives facts from the chart data passed by app.py. It does not calculate
Shadbala or Vimshottari periods; those remain explicitly unavailable here.
Interpretations are traditional astrological symbolism, not certain predictions.
"""

SIGNS = ["मेष", "वृष", "मिथुन", "कर्कट", "सिंह", "कन्या", "तुला", "वृश्चिक", "धनु", "मकर", "कुम्भ", "मीन"]
SIGN_LORDS = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
SIGN_ELEMENTS = ["अग्नि", "पृथ्वी", "वायु", "जल", "अग्नि", "पृथ्वी", "वायु", "जल", "अग्नि", "पृथ्वी", "वायु", "जल"]
SIGN_MODES = ["चर", "स्थिर", "द्विस्वभाव", "चर", "स्थिर", "द्विस्वभाव", "चर", "स्थिर", "द्विस्वभाव", "चर", "स्थिर", "द्विस्वभाव"]
PLANET_NP = {"Sun":"सूर्य", "Moon":"चन्द्र", "Mars":"मंगल", "Mercury":"बुध", "Jupiter":"बृहस्पति", "Venus":"शुक्र", "Saturn":"शनि", "Rahu":"राहु", "Ketu":"केतु"}
PLANET_THEMES = {
 "Sun":"आत्मविश्वास, नेतृत्व, अधिकार, पिता/प्रशासन र प्रतिष्ठा",
 "Moon":"मन, भावना, माता, पोषण, लोकप्रियता र मानसिक अनुकूलन",
 "Mars":"साहस, ऊर्जा, प्रतिस्पर्धा, भूमि, प्राविधिक काम र कार्यवाही",
 "Mercury":"बुद्धि, अध्ययन, लेखन, संवाद, व्यापार र विश्लेषण",
 "Jupiter":"ज्ञान, गुरु, नीति, सन्तान, विस्तार र संरक्षण",
 "Venus":"सम्बन्ध, कला, सौन्दर्य, सुविधा, सम्झौता र भौतिक सुख",
 "Saturn":"अनुशासन, श्रम, ढिलाइ, जिम्मेवारी, दीर्घकालीन संरचना",
 "Rahu":"असामान्य चाहना, महत्वाकांक्षा, नवीनता र तीव्र भौतिक आकर्षण",
 "Ketu":"वैराग्य, अनुसन्धान, अलगाव, सूक्ष्मता र आध्यात्मिक खोज"
}
HOUSE_THEMES = {
 1:"शरीर, व्यक्तित्व, स्वभाव र जीवनदृष्टि", 2:"धन, परिवार, वाणी र सञ्चित स्रोत", 3:"साहस, सीप, सञ्चार, प्रयास र सहोदर", 4:"माता, घर, भूमि, वाहन, शिक्षा र आन्तरिक सुख", 5:"बुद्धि, अध्ययन, सिर्जना, सन्तान र पूर्वपुण्य", 6:"ऋण, रोग, प्रतिस्पर्धा, सेवा र दैनिक काम", 7:"विवाह, साझेदारी, व्यापारिक सम्झौता र सार्वजनिक सम्बन्ध", 8:"आयु, अनुसन्धान, गोप्य विषय, परिवर्तन र साझा सम्पत्ति", 9:"भाग्य, धर्म, उच्च शिक्षा, गुरु र लामो यात्रा", 10:"कर्म, पेशा, प्रतिष्ठा, अधिकार र सार्वजनिक भूमिका", 11:"आय, लाभ, लक्ष्य, मित्र र नेटवर्क", 12:"व्यय, निद्रा, एकान्त, विदेश, मोक्ष र त्याग"
}
ASPECT_RULES = {"Sun":[7],"Moon":[7],"Mars":[4,7,8],"Mercury":[7],"Jupiter":[5,7,9],"Venus":[7],"Saturn":[3,7,10],"Rahu":[5,7,9],"Ketu":[5,7,9]}

def _valid_int(value, low=0, high=11):
    try:
        n=int(value)
        return n if low <= n <= high else None
    except (TypeError, ValueError):
        return None

def _dignity(planet):
    return planet.get("dignity") or "यो विवरण गणना गरिएको छैन"

def _lord_state(lord, planets):
    p=planets.get(lord)
    if not isinstance(p,dict):
        return {"available":False,"message":"भावेशको ग्रहस्थिति उपलब्ध छैन।"}
    return {"available":True,"planet":lord,"sign":p.get("sign"),"sign_index":p.get("sign_index"),"house":p.get("house"),"degree":p.get("degree_in_sign"),"dignity":_dignity(p),"retrograde":p.get("retrograde"),"combust":p.get("combust"),"nakshatra":p.get("nakshatra"),"pada":p.get("pada")}

def _interpretation(source, target_sign, house, lord, lord_state):
    # Avoid one-size-fits-all fortune claims. These are conditional traditional themes.
    src_theme=PLANET_THEMES.get(source, "ग्रहको स्वभाव उपलब्ध छैन")
    house_theme=HOUSE_THEMES.get(house)
    sign_element=SIGN_ELEMENTS[target_sign]
    sign_mode=SIGN_MODES[target_sign]
    sign_name=SIGNS[target_sign]
    if lord_state.get("available"):
        lord_text=(f"यस राशिको स्वामी {PLANET_NP.get(lord,lord)} "
                   f"{lord_state.get('sign') or 'अज्ञात'} राशिमा, "
                   f"{lord_state.get('house') or 'अज्ञात'} भावमा छ; अवस्था: {lord_state.get('dignity') or 'अज्ञात'}।")
    else:
        lord_text="राशि स्वामीको वास्तविक स्थिति उपलब्ध छैन; त्यसैले भावेशको फलादेश जोडिएको छैन।"
    return {
      "basis":"परम्परागत वैदिक ज्योतिषीय संकेत; निश्चित घटना/परिणामको दाबी होइन।",
      "planet_theme":src_theme,
      "sign_context":f"{sign_name} {sign_element} तत्व र {sign_mode} स्वभावको राशि हो। यसले दृष्टि परेको विषयमा {sign_element} तत्व र {sign_mode} शैलीको संकेत थप्छ; यसलाई एक्लै शुभ/अशुभ निर्णय मानिएको छैन।",
      "house_context":f"{house}औँ भाव: {house_theme}।",
      "lord_context":lord_text,
      "conditional_reading":f"{PLANET_NP.get(source,source)} को {sign_name} राशिस्थ {house}औँ भावमाथिको दृष्टिमा {src_theme} सम्बन्धी ग्रह-कारकता {house_theme} सँग जोडेर अध्ययन गरिन्छ। वास्तविक निष्कर्षका लागि भावेशको अवस्था, दृष्टि दिने ग्रहको बल, युति/अन्य दृष्टि र दशा एकसाथ जाँच्नुपर्छ।",
      "limitations":["षड्बल गणना यस मोड्युलमा उपलब्ध छैन।","विम्शोत्तरी दशा छुट्टै API बाट आउँछ; यहाँ जोडिएको छैन।","राहु–केतुको दृष्टि नियम परम्पराअनुसार फरक हुन्छ; यहाँ वेबसाइटको हालको ५/७/९ नियम मात्र देखाइएको छ।"]
    }

def build_aspect_analysis(positions, ascendant_sign_index):
    """Build per-aspect facts from calculated D1 whole-sign chart."""
    if not isinstance(positions,dict):
        raise ValueError("positions dictionary आवश्यक छ।")
    asc=_valid_int(ascendant_sign_index)
    if asc is None:
        raise ValueError("लग्न राशि सूचकांक उपलब्ध छैन।")
    output={}
    for source, source_data in positions.items():
        if source not in ASPECT_RULES or not isinstance(source_data,dict):
            continue
        source_sign=_valid_int(source_data.get("sign_index"))
        if source_sign is None:
            continue
        entries=[]
        for ordinal in ASPECT_RULES[source]:
            target=(source_sign+ordinal-1)%12
            house=((target-asc)%12)+1
            lord=SIGN_LORDS[target]
            lord_state=_lord_state(lord,positions)
            entries.append({
              "aspect":ordinal,"source_sign":source_data.get("sign"),"source_house":source_data.get("house"),
              "source_degree":source_data.get("degree_in_sign"),"source_nakshatra":source_data.get("nakshatra"),
              "source_dignity":_dignity(source_data),"source_retrograde":source_data.get("retrograde"),"source_combust":source_data.get("combust"),
              "target_sign":SIGNS[target],"target_sign_index":target,"target_house":house,
              "target_element":SIGN_ELEMENTS[target],"target_mode":SIGN_MODES[target],"house_theme":HOUSE_THEMES[house],
              "sign_lord":lord,"sign_lord_state":lord_state,
              "interpretation":_interpretation(source,target,house,lord,lord_state),
              "calculation_status":{"aspect_rule":"हालको वेबसाइटको दृष्टि नियम","house_method":"Whole Sign","planet_strength":"यो विवरण गणना गरिएको छैन","dasha":"यो विवरण गणना गरिएको छैन"}
            })
        output[source]=entries
    return {"method":"D1 Whole Sign; Lahiri sidereal chart positions supplied by app.py","items":output,"notes":["यो विश्लेषण app.py बाट आएको वास्तविक ग्रहस्थिति र लग्नमा आधारित छ।","षड्बल र दशा यहाँ गणना गरिएको छैन; अनुमान गरेर निष्कर्षमा जोडिएको छैन।","ज्योतिषीय व्याख्या परम्परागत संकेत हो, निश्चित भविष्यवाणी होइन।"]}
