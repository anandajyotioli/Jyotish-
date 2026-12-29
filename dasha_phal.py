"""
Nepali Jyotish
Dasha Phala and Traditional Remedies Engine

Purpose:
- Mahadasha, Antardasha and Pratyantardasha interpretation
- Birth-chart-based planetary condition
- Sanskrit traditional Navagraha verses
- Nepali, Hindi and English explanations
- No modification to existing Vimshottari date calculations

Important:
This module provides traditional astrological interpretations,
not scientifically established predictions.
"""

from typing import Any, Dict, Optional


SUPPORTED_PLANETS = (
    "Sun", "Moon", "Mars", "Mercury", "Jupiter",
    "Venus", "Saturn", "Rahu", "Ketu"
)


# --------------------------------------------------
# 1. MULTILINGUAL LABELS
# --------------------------------------------------

LABELS = {
    "ne": {
        "title": "दशा फल तथा परम्परागत उपाय",
        "planet": "ग्रह",
        "house": "भाव",
        "sign": "राशि",
        "condition": "ग्रहको अवस्था",
        "favorable": "सम्भावित शुभ प्रभाव",
        "challenges": "सम्भावित चुनौती",
        "influence": "ज्योतिषीय विश्लेषण",
        "remedy": "परम्परागत उपाय",
        "mantra": "संस्कृत मन्त्र",
        "meaning": "मन्त्रको अर्थ",
        "method": "जप विधि",
        "caution": "महत्त्वपूर्ण जानकारी",
        "not_available": "पर्याप्त जन्मकुण्डली विवरण उपलब्ध छैन।",
        "caution_text": (
            "यो परम्परागत वैदिक ज्योतिषमा आधारित सम्भावित फल हो। "
            "यसलाई निश्चित भविष्यवाणी वा वैज्ञानिक प्रमाणित तथ्य मान्नु हुँदैन।"
        ),
        "house_unknown": "भावको जानकारी उपलब्ध छैन।",
        "dignity_unknown": "ग्रहको राशि बल उपलब्ध छैन।",
        "retrograde": "ग्रह वक्री अवस्थामा छ।",
        "combust": "ग्रह अस्त अवस्थामा छ।",
        "strong": "ग्रहको अवस्था तुलनात्मक रूपमा अनुकूल छ।",
        "weak": "ग्रहको अवस्था चुनौतीपूर्ण हुन सक्छ।",
        "neutral": "ग्रहको अवस्था मिश्रित वा सामान्य देखिन्छ।",
    },

    "hi": {
        "title": "दशा फल तथा पारंपरिक उपाय",
        "planet": "ग्रह",
        "house": "भाव",
        "sign": "राशि",
        "condition": "ग्रह की स्थिति",
        "favorable": "संभावित शुभ प्रभाव",
        "challenges": "संभावित चुनौतियाँ",
        "influence": "ज्योतिषीय विश्लेषण",
        "remedy": "पारंपरिक उपाय",
        "mantra": "संस्कृत मंत्र",
        "meaning": "मंत्र का अर्थ",
        "method": "जप विधि",
        "caution": "महत्त्वपूर्ण जानकारी",
        "not_available": "पर्याप्त जन्मकुंडली विवरण उपलब्ध नहीं है।",
        "caution_text": (
            "यह पारंपरिक वैदिक ज्योतिष पर आधारित संभावित फल है। "
            "इसे निश्चित भविष्यवाणी या वैज्ञानिक रूप से प्रमाणित तथ्य न मानें।"
        ),
        "house_unknown": "भाव की जानकारी उपलब्ध नहीं है।",
        "dignity_unknown": "ग्रह की राशि-बल संबंधी जानकारी उपलब्ध नहीं है।",
        "retrograde": "ग्रह वक्री अवस्था में है।",
        "combust": "ग्रह अस्त अवस्था में है।",
        "strong": "ग्रह की स्थिति तुलनात्मक रूप से अनुकूल है।",
        "weak": "ग्रह की स्थिति चुनौतीपूर्ण हो सकती है।",
        "neutral": "ग्रह की स्थिति मिश्रित या सामान्य है।",
    },

    "en": {
        "title": "Dasha Results and Traditional Remedies",
        "planet": "Planet",
        "house": "House",
        "sign": "Sign",
        "condition": "Planetary condition",
        "favorable": "Potential favorable influences",
        "challenges": "Potential challenges",
        "influence": "Astrological analysis",
        "remedy": "Traditional remedies",
        "mantra": "Sanskrit mantra",
        "meaning": "Meaning",
        "method": "Chanting method",
        "caution": "Important information",
        "not_available": "Insufficient birth-chart information is available.",
        "house_unknown": "House information is unavailable.",
        "dignity_unknown": "Planetary sign strength is unavailable.",
        "retrograde": "The planet is retrograde.",
        "combust": "The planet is combust.",
        "strong": "The planetary condition appears relatively favorable.",
        "weak": "The planetary condition may be challenging.",
        "neutral": "The planetary condition appears mixed or neutral.",
        "caution_text": (
            "These are possible interpretations based on traditional "
            "Vedic astrology. They are not certain predictions or "
            "scientifically established facts."
        ),
    },

    "sa": {
        "title": "दशाफलानि पारम्परिकोपायाश्च",
        "planet": "ग्रहः",
        "house": "भावः",
        "sign": "राशिः",
        "condition": "ग्रहस्थितिः",
        "favorable": "सम्भाविताः शुभप्रभावाः",
        "challenges": "सम्भाविताः समस्याः",
        "influence": "ज्योतिषीयविश्लेषणम्",
        "remedy": "पारम्परिकोपायाः",
        "mantra": "संस्कृतमन्त्रम्",
        "meaning": "मन्त्रार्थः",
        "method": "जपविधिः",
        "caution": "महत्त्वपूर्णा सूचना",
        "not_available": "पर्याप्तं जन्मकुण्डलीविवरणम् उपलब्धं नास्ति।",
        "house_unknown": "भावस्य विवरणम् उपलब्धं नास्ति।",
        "dignity_unknown": "ग्रहस्य राशिबलविवरणम् उपलब्धं नास्ति।",
        "retrograde": "ग्रहः वक्रगतौ अस्ति।",
        "combust": "ग्रहः अस्तङ्गतः अस्ति।",
        "strong": "ग्रहस्य स्थितिः तुलनया अनुकूला दृश्यते।",
        "weak": "ग्रहस्य स्थितिः चुनौतीपूर्णा भवितुम् अर्हति।",
        "neutral": "ग्रहस्य स्थितिः मिश्रिता अथवा सामान्य दृश्यते।",
        "caution_text": (
            "एतानि पारम्परिकवैदिकज्योतिषाधारितानि सम्भावितफलानि सन्ति। "
            "एतानि निश्चितभविष्यवाणीः अथवा वैज्ञानिकसिद्धतथ्यानि न मन्येत।"
        ),
    },

}


# --------------------------------------------------
# 2. PLANETARY TRADITIONAL CONTENT
# --------------------------------------------------

PLANET_DATA = {

    "Sun": {
        "ne": {
            "name": "सूर्य",
            "themes": ["आत्मविश्वास", "नेतृत्व", "पिता", "अधिकार", "प्रतिष्ठा"],
            "positive": [
                "नेतृत्व क्षमता र आत्मविश्वास विकास गर्ने अवसर।",
                "सरकारी काम, प्रशासन तथा जिम्मेवारीमा प्रगतिको सम्भावना।",
                "सामाजिक प्रतिष्ठा र निर्णय क्षमतामा सुधारको सम्भावना।",
            ],
            "negative": [
                "अहंकार, क्रोध वा अरूसँग विचार नमिल्ने समस्या आउन सक्छ।",
                "अधिकार प्राप्त व्यक्तिसँग मतभेद हुन सक्छ।",
                "जिम्मेवारी र प्रतिष्ठासम्बन्धी दबाब अनुभव हुन सक्छ।",
            ],
            "meaning": "यो मन्त्रले सूर्यको तेज, प्रकाश र जीवनदायी शक्तिको स्तुति गर्दछ।",
            "method": "परम्पराअनुसार बिहान सूर्यलाई अर्घ्य दिएर श्रद्धापूर्वक जप गरिन्छ।",
        },

        "hi": {
            "name": "सूर्य",
            "positive": [
                "नेतृत्व क्षमता और आत्मविश्वास बढ़ाने के अवसर।",
                "प्रशासन, सरकारी कार्य और जिम्मेदारियों में प्रगति की संभावना।",
                "प्रतिष्ठा और निर्णय क्षमता में सुधार की संभावना।",
            ],
            "negative": [
                "अहंकार, क्रोध या वैचारिक मतभेद हो सकते हैं।",
                "अधिकार प्राप्त व्यक्तियों से मतभेद संभव हैं।",
                "जिम्मेदारियों और प्रतिष्ठा का दबाव महसूस हो सकता है।",
            ],
            "meaning": "यह मंत्र सूर्य के तेज, प्रकाश और जीवनदायी शक्ति की स्तुति करता है।",
            "method": "परंपरा के अनुसार सुबह सूर्य को अर्घ्य देकर श्रद्धापूर्वक जप किया जाता है।",
        },

        "en": {
            "name": "Sun",
            "positive": [
                "Opportunities to develop confidence and leadership.",
                "Possible progress in administration and positions of responsibility.",
                "Potential improvement in public standing and decision-making.",
            ],
            "negative": [
                "Pride, anger or disagreements may become challenges.",
                "Differences with authority figures may arise.",
                "Responsibilities or reputation may create pressure.",
            ],
            "meaning": "The verse praises the Sun's radiance, light and life-giving power.",
            "method": "Traditionally, the mantra is recited respectfully in the morning after offering water to the Sun.",
        },

        "sa": {
            "name": "सूर्यः",
            "positive": ["आत्मविश्वासस्य नेतृत्वशक्तेश्च विकासः।", 'स्वप्रयत्नेन प्रतिष्ठायाः उत्तरदायित्वस्य च वृद्धिः सम्भवति।', 'नेतृत्वे आत्मविश्वासे च स्थैर्यं लभ्यते।'],
            "negative": ["अहङ्कारः क्रोधः अधिकारिभिः सह मतभेदाश्च सम्भवन्ति।", 'अतिगर्वः सम्बन्धेषु दूरीं जनयितुं शक्नोति।', 'अधिकारप्रयोगे असन्तुलनं मतभेदान् वर्धयितुं शक्नोति।'],
            "meaning": "सूर्यस्य तेजसः प्रकाशस्य जीवनदायिन्याः शक्तेश्च स्तुतिः।",
            "method": "प्रातःकाले सूर्याय अर्घ्यं दत्त्वा श्रद्धया मन्त्रजपः करणीयः।",
        },

        "mantra": "जपाकुसुमसङ्काशं काश्यपेयं महाद्युतिम्।\nतमोऽरिं सर्वपापघ्नं प्रणतोऽस्मि दिवाकरम्॥",
    },


    "Moon": {
        "ne": {
            "name": "चन्द्र",
            "themes": ["मन", "भावना", "माता", "सुख", "मानसिक शान्ति"],
            "positive": [
                "मानसिक शान्ति र भावनात्मक समझ विकास गर्ने अवसर।",
                "पारिवारिक सम्बन्ध र मातृ पक्षमा सहयोगको सम्भावना।",
                "जनसम्पर्क, सेवा र सिर्जनात्मक क्षेत्रमा रुचि बढ्न सक्छ।",
            ],
            "negative": [
                "मनमा चञ्चलता वा भावनात्मक उतारचढाव हुन सक्छ।",
                "निर्णयमा अनिश्चितता वा अत्यधिक संवेदनशीलता आउन सक्छ।",
                "पारिवारिक विषयले मानसिक दबाब दिन सक्छ।",
            ],
            "meaning": "यो मन्त्रले चन्द्रमाको शीतलता र सौम्य स्वरूपको स्तुति गर्दछ।",
            "method": "परम्पराअनुसार सोमबार शान्त मनले मन्त्र जप गरिन्छ।",
        },

        "hi": {
            "name": "चंद्र",
            "positive": [
                "मानसिक शांति और भावनात्मक समझ विकसित करने के अवसर।",
                "पारिवारिक संबंधों में सहयोग की संभावना।",
                "जनसंपर्क, सेवा और रचनात्मक कार्यों में रुचि बढ़ सकती है।",
            ],
            "negative": [
                "मन की चंचलता और भावनात्मक उतार-चढ़ाव हो सकते हैं।",
                "निर्णय लेने में अनिश्चितता हो सकती है।",
                "पारिवारिक विषय मानसिक दबाव दे सकते हैं।",
            ],
            "meaning": "यह मंत्र चंद्रमा की शीतलता और सौम्य स्वरूप की स्तुति करता है।",
            "method": "परंपरा के अनुसार सोमवार को शांत मन से मंत्र जप किया जाता है।",
        },

        "en": {
            "name": "Moon",
            "positive": [
                "Opportunities to develop emotional understanding and calmness.",
                "Potential support in family relationships.",
                "Greater interest in service, communication or creative activities.",
            ],
            "negative": [
                "Emotional fluctuations or restlessness may occur.",
                "Indecision or heightened sensitivity may become challenging.",
                "Family matters may create emotional pressure.",
            ],
            "meaning": "The verse praises the Moon's cooling and gentle nature.",
            "method": "Traditionally, the mantra is recited calmly on Mondays.",
        },

        "sa": {
            "name": "चन्द्रः",
            "positive": ["मानसिकशान्तेः भावनात्मकसमझस्य च विकासः।", 'कुटुम्बसम्बन्धेषु स्नेहस्य सौहार्दस्य च वृद्धिः सम्भवति।', 'कल्पनाशक्तेः संवेदनशीलतायाश्च विकासः भवति।'],
            "negative": ["मनसः चञ्चलता भावनात्मकपरिवर्तनानि च सम्भवन्ति।", 'भावनावशात् निर्णयेषु अस्थिरता सम्भवति।', 'अतिसंवेदनशीलता मनःक्लेशस्य कारणं भवितुमर्हति।'],
            "meaning": "चन्द्रस्य शीतलस्वरूपस्य सौम्यगुणानां च स्तुतिः।",
            "method": "सोमवासरे शान्तचित्तेन मन्त्रजपः करणीयः।",
        },

        "mantra": "दधिशङ्खतुषाराभं क्षीरोदार्णवसम्भवम्।\nनमामि शशिनं सोमं शम्भोर्मुकुटभूषणम्॥",
    },


    "Mars": {
        "ne": {
            "name": "मंगल",
            "themes": ["साहस", "ऊर्जा", "भूमि", "भाइबहिनी", "प्रतिस्पर्धा"],
            "positive": [
                "साहस, सक्रियता र प्रतिस्पर्धात्मक क्षमतामा वृद्धि हुन सक्छ।",
                "प्राविधिक, खेलकुद तथा शारीरिक परिश्रमका काममा अवसर।",
                "भूमि, निर्माण वा सम्पत्तिसम्बन्धी काममा सक्रियता बढ्न सक्छ।",
            ],
            "negative": [
                "हतार, क्रोध वा विवाद बढ्न सक्छ।",
                "आवेगमा निर्णय गर्दा आर्थिक वा सम्बन्धगत समस्या आउन सक्छ।",
                "प्रतिस्पर्धा र पारिवारिक मतभेद चुनौती बन्न सक्छन्।",
            ],
            "meaning": "यो मन्त्रले भूमिपुत्र मंगलको शक्ति र तेजको स्तुति गर्दछ।",
            "method": "परम्पराअनुसार मंगलबार श्रद्धापूर्वक मन्त्र जप गरिन्छ।",
        },

        "hi": {
            "name": "मंगल",
            "positive": [
                "साहस, ऊर्जा और प्रतिस्पर्धात्मक क्षमता बढ़ सकती है।",
                "तकनीकी कार्य, खेल और परिश्रम वाले क्षेत्रों में अवसर।",
                "भूमि और निर्माण से जुड़े कार्यों में सक्रियता बढ़ सकती है।",
            ],
            "negative": [
                "जल्दबाजी, क्रोध और विवाद बढ़ सकते हैं।",
                "आवेग में लिए गए निर्णय आर्थिक या संबंधों की समस्या बन सकते हैं।",
                "प्रतिस्पर्धा और पारिवारिक मतभेद चुनौती बन सकते हैं।",
            ],
            "meaning": "यह मंत्र भूमिपुत्र मंगल की शक्ति और तेज की स्तुति करता है।",
            "method": "परंपरा के अनुसार मंगलवार को श्रद्धापूर्वक मंत्र जप किया जाता है।",
        },

        "en": {
            "name": "Mars",
            "positive": [
                "Courage, energy and competitive ability may increase.",
                "Opportunities in technical work, sports and demanding tasks.",
                "Greater activity in property or construction matters.",
            ],
            "negative": [
                "Impatience, anger or disputes may increase.",
                "Impulsive decisions may affect finances or relationships.",
                "Competition and family disagreements may become challenging.",
            ],
            "meaning": "The verse praises the strength and radiance of Mars, the son of Earth.",
            "method": "Traditionally, the mantra is recited respectfully on Tuesdays.",
        },

        "sa": {
            "name": "मङ्गलः",
            "positive": ["साहसस्य ऊर्जायाः प्रतिस्पर्धाशक्तेश्च वृद्धिः।", 'साहसपूर्णकार्येषु कार्यक्षमतायां च वृद्धिः सम्भवति।', 'लक्ष्यसाधने दृढनिश्चयः प्रतिस्पर्धायां च उत्साहः वर्धते।'],
            "negative": ["आवेगः क्रोधः विवादाश्च सम्भवन्ति।", 'अविवेचितसाहसं हानिकरं भवितुमर्हति।', 'शीघ्रक्रोधः सहकार्येषु विवादान् जनयितुं शक्नोति।'],
            "meaning": "भूमिपुत्रस्य मङ्गलस्य शक्तेः तेजसश्च स्तुतिः।",
            "method": "मङ्गलवासरे श्रद्धया मन्त्रजपः करणीयः।",
        },

        "mantra": "धरणीगर्भसम्भूतं विद्युत्कान्तिसमप्रभम्।\nकुमारं शक्तिहस्तं च मङ्गलं प्रणमाम्यहम्॥",
    },


    "Mercury": {
        "ne": {
            "name": "बुध",
            "themes": ["बुद्धि", "शिक्षा", "व्यापार", "वाणी", "लेखन"],
            "positive": [
                "अध्ययन, लेखन र सञ्चार क्षमतामा सुधारको सम्भावना।",
                "व्यापार, हिसाबकिताब र विश्लेषणात्मक काममा अवसर।",
                "नयाँ सीप सिक्ने र बौद्धिक विकास गर्ने समय हुन सक्छ।",
            ],
            "negative": [
                "अत्यधिक सोचाइ वा निर्णयमा दोधार हुन सक्छ।",
                "गलत सञ्चारले व्यापारिक वा व्यक्तिगत विवाद निम्त्याउन सक्छ।",
                "काममा एकाग्रता कायम गर्न कठिन हुन सक्छ।",
            ],
            "meaning": "यो मन्त्रले बुध ग्रहको बुद्धि र सौम्य स्वरूपको स्तुति गर्दछ।",
            "method": "परम्पराअनुसार बुधबार श्रद्धापूर्वक मन्त्र जप गरिन्छ।",
        },

        "hi": {
            "name": "बुध",
            "positive": [
                "अध्ययन, लेखन और संचार क्षमता में सुधार की संभावना।",
                "व्यापार, गणना और विश्लेषणात्मक कार्यों में अवसर।",
                "नई चीजें सीखने का समय हो सकता है।",
            ],
            "negative": [
                "अत्यधिक सोच और निर्णय में दुविधा हो सकती है।",
                "गलत संवाद से व्यापारिक या व्यक्तिगत विवाद हो सकते हैं।",
                "एकाग्रता बनाए रखना कठिन हो सकता है।",
            ],
            "meaning": "यह मंत्र बुध ग्रह की बुद्धि और सौम्य स्वरूप की स्तुति करता है।",
            "method": "परंपरा के अनुसार बुधवार को श्रद्धापूर्वक मंत्र जप किया जाता है।",
        },

        "en": {
            "name": "Mercury",
            "positive": [
                "Potential improvement in learning, writing and communication.",
                "Opportunities in business, calculation and analytical work.",
                "A favorable period for acquiring new skills.",
            ],
            "negative": [
                "Overthinking or indecision may arise.",
                "Miscommunication may lead to business or personal disputes.",
                "Maintaining concentration may become difficult.",
            ],
            "meaning": "The verse praises Mercury's intelligence and gentle nature.",
            "method": "Traditionally, the mantra is recited respectfully on Wednesdays.",
        },

        "sa": {
            "name": "बुधः",
            "positive": ["अध्ययनस्य वाक्शक्तेः बुद्धेः च विकासः।", 'लेखनवक्तृत्वकौशलेषु प्रावीण्यं वर्धते।', 'व्यापारे गणनायां च विवेकपूर्णनिर्णयाः सम्भवन्ति।'],
            "negative": ["अतिचिन्तनं निर्णयद्वन्द्वं च सम्भवति।", 'अतिविश्लेषणेन निर्णयविलम्बः सम्भवति।', 'असावधानवचनं व्यवहारसम्बन्धेषु समस्यां जनयितुं शक्नोति।'],
            "meaning": "बुधग्रहस्य बुद्धेः सौम्यस्वरूपस्य च स्तुतिः।",
            "method": "बुधवासरे श्रद्धया मन्त्रजपः करणीयः।",
        },

        "mantra": "प्रियङ्गुकलिकाश्यामं रूपेणाप्रतिमं बुधम्।\nसौम्यं सौम्यगुणोपेतं तं बुधं प्रणमाम्यहम्॥",
    },


    "Jupiter": {
        "ne": {
            "name": "बृहस्पति",
            "themes": ["ज्ञान", "गुरु", "धर्म", "सन्तान", "विस्तार"],
            "positive": [
                "शिक्षा, ज्ञान र मार्गदर्शनमा प्रगतिको सम्भावना।",
                "गुरु, शिक्षक वा अनुभवी व्यक्तिबाट सहयोग मिल्न सक्छ।",
                "धार्मिक, दार्शनिक र सामाजिक कार्यमा रुचि बढ्न सक्छ।",
            ],
            "negative": [
                "अत्यधिक आशावाद वा अव्यावहारिक योजना समस्या बन्न सक्छ।",
                "आर्थिक विस्तारमा सावधानी आवश्यक हुन सक्छ।",
                "सल्लाह नलिई ठूलो निर्णय गर्दा कठिनाइ आउन सक्छ।",
            ],
            "meaning": "यो मन्त्रले देवगुरु बृहस्पतिको ज्ञान र मार्गदर्शक स्वरूपको स्तुति गर्दछ।",
            "method": "परम्पराअनुसार बिहीबार श्रद्धापूर्वक मन्त्र जप गरिन्छ।",
        },

        "hi": {
            "name": "बृहस्पति",
            "positive": [
                "शिक्षा, ज्ञान और मार्गदर्शन में प्रगति की संभावना।",
                "गुरु, शिक्षक या अनुभवी व्यक्ति से सहयोग मिल सकता है।",
                "धार्मिक और दार्शनिक कार्यों में रुचि बढ़ सकती है।",
            ],
            "negative": [
                "अत्यधिक आशावाद या अव्यावहारिक योजनाएँ समस्या बन सकती हैं।",
                "आर्थिक विस्तार में सावधानी आवश्यक हो सकती है।",
                "बिना सलाह बड़े निर्णय लेने से कठिनाई हो सकती है।",
            ],
            "meaning": "यह मंत्र देवगुरु बृहस्पति के ज्ञान और मार्गदर्शक स्वरूप की स्तुति करता है।",
            "method": "परंपरा के अनुसार गुरुवार को श्रद्धापूर्वक मंत्र जप किया जाता है।",
        },

        "en": {
            "name": "Jupiter",
            "positive": [
                "Potential progress in education, wisdom and guidance.",
                "Support may come from teachers or experienced mentors.",
                "Interest in philosophical, spiritual or community activities may grow.",
            ],
            "negative": [
                "Excessive optimism or unrealistic plans may create difficulties.",
                "Financial expansion may require careful judgment.",
                "Major decisions without advice may become challenging.",
            ],
            "meaning": "The verse praises Jupiter as the divine teacher and guide.",
            "method": "Traditionally, the mantra is recited respectfully on Thursdays.",
        },

        "sa": {
            "name": "बृहस्पतिः",
            "positive": ["विद्यायाः ज्ञानस्य मार्गदर्शनस्य च वृद्धिः।", 'धार्मिककार्येषु सदाचारपालने च रुचिः वर्धते।', 'गुरुजनानां मार्गदर्शनेन ज्ञानस्य विस्तारः सम्भवति।'],
            "negative": ["अतिशयाशावादः अव्यावहारिकयोजनाश्च बाधकाः भवितुमर्हन्ति।", 'उपदेशे अतिप्रवृत्तिः अन्येषां मतानादरं जनयितुं शक्नोति।', 'अतिविश्वासः आर्थिकनिर्णयेषु सावधानतां न्यूनीकर्तुं शक्नोति।'],
            "meaning": "देवगुरोः बृहस्पतेः ज्ञानस्वरूपस्य मार्गदर्शकत्वस्य च स्तुतिः।",
            "method": "गुरुवासरे श्रद्धया मन्त्रजपः करणीयः।",
        },

        "mantra": "देवानां च ऋषीणां च गुरुं काञ्चनसन्निभम्।\nबुद्धिभूतं त्रिलोकेशं तं नमामि बृहस्पतिम्॥",
    },


    "Venus": {
        "ne": {
            "name": "शुक्र",
            "themes": ["विवाह", "प्रेम", "कला", "सौन्दर्य", "सुखसुविधा"],
            "positive": [
                "कला, सिर्जना र सौन्दर्यसम्बन्धी क्षेत्रमा अवसर।",
                "सम्बन्ध र वैवाहिक जीवनमा समझदारी बढाउने सम्भावना।",
                "सुखसुविधा र आर्थिक व्यवस्थापनमा रुचि बढ्न सक्छ।",
            ],
            "negative": [
                "अनावश्यक विलासिता वा खर्च बढ्न सक्छ।",
                "सम्बन्धमा अपेक्षा र वास्तविकताबीच असन्तुलन आउन सक्छ।",
                "आकर्षण वा भावनाका कारण गलत निर्णय हुन सक्छ।",
            ],
            "meaning": "यो मन्त्रले शुक्र ग्रहको तेज र सौन्दर्यको स्तुति गर्दछ।",
            "method": "परम्पराअनुसार शुक्रबार श्रद्धापूर्वक मन्त्र जप गरिन्छ।",
        },

        "hi": {
            "name": "शुक्र",
            "positive": [
                "कला, रचनात्मकता और सौंदर्य से जुड़े क्षेत्रों में अवसर।",
                "संबंधों में समझदारी बढ़ने की संभावना।",
                "सुख-सुविधा और आर्थिक प्रबंधन में रुचि बढ़ सकती है।",
            ],
            "negative": [
                "अनावश्यक विलासिता और खर्च बढ़ सकते हैं।",
                "संबंधों में अपेक्षा और वास्तविकता के बीच असंतुलन हो सकता है।",
                "आकर्षण के कारण गलत निर्णय हो सकते हैं।",
            ],
            "meaning": "यह मंत्र शुक्र ग्रह के तेज और सौंदर्य की स्तुति करता है।",
            "method": "परंपरा के अनुसार शुक्रवार को श्रद्धापूर्वक मंत्र जप किया जाता है।",
        },

        "en": {
            "name": "Venus",
            "positive": [
                "Opportunities in art, creativity and aesthetic fields.",
                "Potential for greater understanding in relationships.",
                "Increased interest in comfort and financial management.",
            ],
            "negative": [
                "Unnecessary luxury or spending may increase.",
                "Expectations and reality may become unbalanced in relationships.",
                "Attraction or emotion may influence poor decisions.",
            ],
            "meaning": "The verse praises Venus's radiance and beauty.",
            "method": "Traditionally, the mantra is recited respectfully on Fridays.",
        },

        "sa": {
            "name": "शुक्रः",
            "positive": ["कलायाः सौन्दर्यस्य सम्बन्धानां च विकासः।", 'दाम्पत्ये मैत्र्यां च सौहार्दस्य वृद्धिः सम्भवति।', 'सङ्गीतकलासौन्दर्येषु रुचिः तथा सृजनशीलता वर्धते।'],
            "negative": ["अनावश्यकव्ययः विलासितायाः अतिवृद्धिश्च सम्भवति।", 'सम्बन्धेषु अतिनिर्भरता क्लेशस्य कारणं भवितुमर्हति।', 'भोगविलासेषु अतिव्ययः आर्थिकभारं वर्धयितुं शक्नोति।'],
            "meaning": "शुक्रग्रहस्य तेजसः सौन्दर्यस्य च स्तुतिः।",
            "method": "शुक्रवासरे श्रद्धया मन्त्रजपः करणीयः।",
        },

        "mantra": "हिमकुन्दमृणालाभं दैत्यानां परमं गुरुम्।\nसर्वशास्त्रप्रवक्तारं भार्गवं प्रणमाम्यहम्॥",
    },


    "Saturn": {
        "ne": {
            "name": "शनि",
            "themes": ["कर्म", "अनुशासन", "परिश्रम", "समय", "जिम्मेवारी"],
            "positive": [
                "धैर्य, अनुशासन र दीर्घकालीन मेहनतबाट उपलब्धि प्राप्त गर्ने अवसर।",
                "जिम्मेवारी पूरा गर्दा स्थायी प्रगतिको सम्भावना।",
                "व्यवस्थापन, सेवा र श्रमसम्बन्धी काममा अनुभव बढ्न सक्छ।",
            ],
            "negative": [
                "काममा ढिलाइ वा बढी जिम्मेवारी अनुभव हुन सक्छ।",
                "परिणाम प्राप्त गर्न अपेक्षाभन्दा बढी धैर्य चाहिन सक्छ।",
                "एक्लोपन वा निराशाको भावना आउन सक्छ।",
            ],
            "meaning": "यो मन्त्रले शनिको गम्भीर र नीलवर्ण स्वरूपको स्तुति गर्दछ।",
            "method": "परम्पराअनुसार शनिबार सेवा, दान र श्रद्धापूर्वक मन्त्र जप गरिन्छ।",
        },

        "hi": {
            "name": "शनि",
            "positive": [
                "धैर्य, अनुशासन और दीर्घकालीन परिश्रम से उपलब्धि के अवसर।",
                "जिम्मेदारियाँ निभाने से स्थायी प्रगति की संभावना।",
                "सेवा और श्रम से जुड़े कार्यों में अनुभव बढ़ सकता है।",
            ],
            "negative": [
                "काम में देरी या अधिक जिम्मेदारियाँ हो सकती हैं।",
                "परिणाम पाने के लिए अधिक धैर्य रखना पड़ सकता है।",
                "अकेलेपन या निराशा की भावना हो सकती है।",
            ],
            "meaning": "यह मंत्र शनि के गंभीर और नीलवर्ण स्वरूप की स्तुति करता है।",
            "method": "परंपरा के अनुसार शनिवार को सेवा, दान और श्रद्धापूर्वक मंत्र जप किया जाता है।",
        },

        "en": {
            "name": "Saturn",
            "positive": [
                "Opportunities through patience, discipline and sustained effort.",
                "Steady progress may come from fulfilling responsibilities.",
                "Experience may grow through service and demanding work.",
            ],
            "negative": [
                "Delays or increased responsibilities may occur.",
                "Results may require more patience than expected.",
                "Feelings of isolation or discouragement may arise.",
            ],
            "meaning": "The verse praises Saturn's solemn and dark-blue appearance.",
            "method": "Traditionally, Saturday is associated with service, charity and respectful mantra recitation.",
        },

        "sa": {
            "name": "शनिः",
            "positive": ["धैर्येण अनुशासनेन दीर्घप्रयत्नेन च सिद्धिः।", 'नियमितप्रयत्नेन कार्येषु स्थायिफलं प्राप्तुं शक्यते।', 'कर्तव्यपालने सहनशीलतायां च परिपक्वता वर्धते।'],
            "negative": ["कार्येषु विलम्बः अतिरिक्तदायित्वं च सम्भवति।", 'अतिभारः श्रमक्लान्तिं जनयितुं शक्नोति।', 'निराशावृत्तिः कार्यप्रगतिं मन्दीकर्तुं शक्नोति।'],
            "meaning": "शनिग्रहस्य गम्भीरस्वरूपस्य नीलवर्णस्य च स्तुतिः।",
            "method": "शनिवासरे सेवाकार्यं दानं श्रद्धया मन्त्रजपं च कुर्वीत।",
        },

        "mantra": "नीलाञ्जनसमाभासं रविपुत्रं यमाग्रजम्।\nछायामार्तण्डसम्भूतं तं नमामि शनैश्चरम्॥",
    },


    "Rahu": {
        "ne": {
            "name": "राहु",
            "themes": ["महत्त्वाकाङ्क्षा", "विदेश", "नयाँ प्रविधि", "असामान्य अनुभव"],
            "positive": [
                "नयाँ प्रविधि, अनुसन्धान र अपरम्परागत क्षेत्रमा अवसर।",
                "विदेशी सम्पर्क वा फरक संस्कृतिसँग सम्बन्ध बढ्न सक्छ।",
                "ठूलो लक्ष्य प्राप्त गर्ने महत्त्वाकाङ्क्षा जाग्न सक्छ।",
            ],
            "negative": [
                "भ्रम, अत्यधिक इच्छा वा गलत अनुमानले समस्या निम्त्याउन सक्छ।",
                "अचानक परिवर्तनले अस्थिरता अनुभव हुन सक्छ।",
                "जोखिमपूर्ण निर्णय र अनावश्यक विवादबाट सावधानी आवश्यक हुन्छ।",
            ],
            "meaning": "यो मन्त्रले राहुको असामान्य स्वरूप र शक्तिको स्तुति गर्दछ।",
            "method": "परम्पराअनुसार श्रद्धापूर्वक मन्त्र जप गरिन्छ।",
        },

        "hi": {
            "name": "राहु",
            "positive": [
                "तकनीक, अनुसंधान और नए क्षेत्रों में अवसर।",
                "विदेशी संपर्क और अलग संस्कृतियों से जुड़ाव बढ़ सकता है।",
                "बड़े लक्ष्य प्राप्त करने की महत्वाकांक्षा बढ़ सकती है।",
            ],
            "negative": [
                "भ्रम, अत्यधिक इच्छाएँ या गलत अनुमान समस्या बन सकते हैं।",
                "अचानक परिवर्तन से अस्थिरता हो सकती है।",
                "जोखिमपूर्ण निर्णयों से सावधानी आवश्यक है।",
            ],
            "meaning": "यह मंत्र राहु के असामान्य स्वरूप और शक्ति की स्तुति करता है।",
            "method": "परंपरा के अनुसार श्रद्धापूर्वक मंत्र जप किया जाता है।",
        },

        "en": {
            "name": "Rahu",
            "positive": [
                "Opportunities in technology, research and unconventional fields.",
                "Foreign connections or cross-cultural experiences may increase.",
                "Ambition to pursue major goals may grow.",
            ],
            "negative": [
                "Confusion, excessive desire or poor assumptions may create problems.",
                "Sudden changes may produce instability.",
                "Risky decisions require caution.",
            ],
            "meaning": "The verse praises Rahu's unusual form and power.",
            "method": "Traditionally, the mantra is recited with respect and devotion.",
        },

        "sa": {
            "name": "राहुः",
            "positive": ["नवीनप्रौद्योगिक्यां अनुसन्धानक्षेत्रे च अवसराः।", 'अपरिचितक्षेत्रेषु नूतनानुभवाः अवसरांश्च लभ्यन्ते।', 'रणनीतिकचिन्तने अनुसन्धानप्रवृत्तौ च वृद्धिः सम्भवति।'],
            "negative": ["भ्रमः अतिलालसा आकस्मिकपरिवर्तनानि च बाधकानि भवितुमर्हन्ति।", 'अतृप्तकामना अनुचितमार्गं प्रति प्रेरयितुं शक्नोति।', 'अपूर्णसूचनया कृतनिर्णयाः भ्रमं जनयितुं शक्नुवन्ति।'],
            "meaning": "राहोः असामान्यस्वरूपस्य शक्तेश्च स्तुतिः।",
            "method": "श्रद्धया भक्त्या च मन्त्रजपः करणीयः।",
        },

        "mantra": "अर्धकायं महावीर्यं चन्द्रादित्यविमर्दनम्।\nसिंहिकागर्भसम्भूतं तं राहुं प्रणमाम्यहम्॥",
    },


    "Ketu": {
        "ne": {
            "name": "केतु",
            "themes": ["आध्यात्मिकता", "अनुसन्धान", "वैराग्य", "अन्तर्ज्ञान"],
            "positive": [
                "आध्यात्मिक अध्ययन र आत्मचिन्तनमा रुचि बढ्न सक्छ।",
                "अनुसन्धान र गहिरो अध्ययनमा अवसर।",
                "अनावश्यक आसक्तिबाट टाढा रहने प्रेरणा मिल्न सक्छ।",
            ],
            "negative": [
                "अस्पष्टता वा एक्लोपनको अनुभव हुन सक्छ।",
                "अचानक परिवर्तनले योजनामा बाधा पुर्‍याउन सक्छ।",
                "व्यावहारिक जिम्मेवारीबाट टाढा रहने प्रवृत्ति बढ्न सक्छ।",
            ],
            "meaning": "यो मन्त्रले केतुको तेजस्वी स्वरूपको स्तुति गर्दछ।",
            "method": "परम्पराअनुसार श्रद्धापूर्वक मन्त्र जप गरिन्छ।",
        },

        "hi": {
            "name": "केतु",
            "positive": [
                "आध्यात्मिक अध्ययन और आत्मचिंतन में रुचि बढ़ सकती है।",
                "अनुसंधान और गहन अध्ययन के अवसर।",
                "अनावश्यक आसक्ति से दूर रहने की प्रेरणा मिल सकती है।",
            ],
            "negative": [
                "अस्पष्टता या अकेलेपन का अनुभव हो सकता है।",
                "अचानक परिवर्तन योजनाओं में बाधा डाल सकते हैं।",
                "व्यावहारिक जिम्मेदारियों से दूरी बढ़ सकती है।",
            ],
            "meaning": "यह मंत्र केतु के तेजस्वी स्वरूप की स्तुति करता है।",
            "method": "परंपरा के अनुसार श्रद्धापूर्वक मंत्र जप किया जाता है।",
        },

        "en": {
            "name": "Ketu",
            "positive": [
                "Interest in spiritual study and self-reflection may increase.",
                "Opportunities for research and deep study.",
                "A desire to reduce unnecessary attachments may develop.",
            ],
            "negative": [
                "Uncertainty or isolation may be experienced.",
                "Sudden changes may interrupt plans.",
                "Practical responsibilities may be neglected.",
            ],
            "meaning": "The verse praises Ketu's radiant form.",
            "method": "Traditionally, the mantra is recited with respect and devotion.",
        },

        "sa": {
            "name": "केतुः",
            "positive": ["आध्यात्मिकाध्ययने आत्मचिन्तने च रुचिवृद्धिः।", 'ध्यानयोगाभ्यासेषु एकाग्रता वर्धितुं शक्नोति।', 'अनासक्तभावेन आत्मविकासस्य अवसरः लभ्यते।'],
            "negative": ["अस्पष्टता एकान्तभावना आकस्मिकपरिवर्तनानि च सम्भवन्ति।", 'अतिवैराग्यं सामाजिकसम्बन्धान् दुर्बलान् कर्तुं शक्नोति।', 'अन्तर्मुखता आवश्यकसंवादं न्यूनीकर्तुं शक्नोति।'],
            "meaning": "केतोः तेजस्विनः स्वरूपस्य स्तुतिः।",
            "method": "श्रद्धया भक्त्या च मन्त्रजपः करणीयः।",
        },

        "mantra": "पलाशपुष्पसङ्काशं तारकाग्रहमस्तकम्।\nरौद्रं रौद्रात्मकं घोरं तं केतुं प्रणमाम्यहम्॥",
    },
}


# --------------------------------------------------
# 3. HOUSE THEMES
# --------------------------------------------------

HOUSE_THEMES = {
    1: {
        "ne": "व्यक्तित्व, शरीर, आत्मविश्वास र जीवनको दिशा",
        "hi": "व्यक्तित्व, शरीर, आत्मविश्वास और जीवन की दिशा",
        "en": "Personality, body, confidence and life direction",
    },
    2: {
        "ne": "धन, बचत, परिवार, वाणी र खानपान",
        "hi": "धन, बचत, परिवार, वाणी और खानपान",
        "en": "Wealth, savings, family, speech and food",
    },
    3: {
        "ne": "साहस, सञ्चार, सीप, प्रयास र भाइबहिनी",
        "hi": "साहस, संचार, कौशल, प्रयास और भाई-बहन",
        "en": "Courage, communication, skills, effort and siblings",
    },
    4: {
        "ne": "घर, माता, शिक्षा, वाहन र मानसिक सुख",
        "hi": "घर, माता, शिक्षा, वाहन और मानसिक सुख",
        "en": "Home, mother, education, vehicles and emotional comfort",
    },
    5: {
        "ne": "शिक्षा, बुद्धि, सन्तान, सिर्जना र पूर्वपुण्य",
        "hi": "शिक्षा, बुद्धि, संतान, रचनात्मकता और पूर्व पुण्य",
        "en": "Education, intelligence, children, creativity and merit",
    },
    6: {
        "ne": "ऋण, रोग, प्रतिस्पर्धा, सेवा र शत्रु",
        "hi": "ऋण, रोग, प्रतिस्पर्धा, सेवा और शत्रु",
        "en": "Debts, illness, competition, service and adversaries",
    },
    7: {
        "ne": "विवाह, जीवनसाथी, साझेदारी र सार्वजनिक सम्बन्ध",
        "hi": "विवाह, जीवनसाथी, साझेदारी और सार्वजनिक संबंध",
        "en": "Marriage, spouse, partnerships and public relationships",
    },
    8: {
        "ne": "आयु, अनुसन्धान, गोपनीय विषय, परिवर्तन र आकस्मिक घटना",
        "hi": "आयु, अनुसंधान, गोपनीय विषय, परिवर्तन और आकस्मिक घटनाएँ",
        "en": "Longevity, research, hidden matters, transformation and sudden events",
    },
    9: {
        "ne": "भाग्य, धर्म, गुरु, उच्च शिक्षा र लामो यात्रा",
        "hi": "भाग्य, धर्म, गुरु, उच्च शिक्षा और लंबी यात्राएँ",
        "en": "Fortune, dharma, teachers, higher education and long journeys",
    },
    10: {
        "ne": "कर्म, पेशा, प्रतिष्ठा, पद र सामाजिक जिम्मेवारी",
        "hi": "कर्म, पेशा, प्रतिष्ठा, पद और सामाजिक जिम्मेदारी",
        "en": "Career, profession, reputation, status and public responsibility",
    },
    11: {
        "ne": "आय, लाभ, इच्छा, उपलब्धि र मित्रवर्ग",
        "hi": "आय, लाभ, इच्छाएँ, उपलब्धि और मित्र",
        "en": "Income, gains, ambitions, achievements and networks",
    },
    12: {
        "ne": "खर्च, विदेश, निद्रा, एकान्त, दान र मोक्ष",
        "hi": "खर्च, विदेश, निद्रा, एकांत, दान और मोक्ष",
        "en": "Expenses, foreign lands, sleep, solitude, charity and liberation",
    },
}


# --------------------------------------------------
# 4. SAFE DATA HELPERS
# --------------------------------------------------

def _valid_house(value):
    try:
        house = int(value)
        return house if 1 <= house <= 12 else None
    except (TypeError, ValueError):
        return None


def _get_planet(positions, planet):
    if not isinstance(positions, dict):
        return {}

    value = positions.get(planet, {})

    return value if isinstance(value, dict) else {}


def _get_language(language):
    language = str(language or "ne").lower()

    if language not in ("ne", "hi", "en", "sa"):
        return "ne"

    return language



# --------------------------------------------------
# MULTILINGUAL WEEKDAY AND PLANETARY DIGNITY
# --------------------------------------------------

WEEKDAY_TRANSLATIONS = {
    "ne": {
        "Sun": "आइतबार", "Moon": "सोमबार", "Mars": "मङ्गलबार",
        "Mercury": "बुधबार", "Jupiter": "बिहीबार",
        "Venus": "शुक्रबार", "Saturn": "शनिबार",
        "Rahu": "शनिबार (परम्परागत सम्बन्ध)",
        "Ketu": "मङ्गलबार (परम्परागत सम्बन्ध)",
    },
    "hi": {
        "Sun": "रविवार", "Moon": "सोमवार", "Mars": "मंगलवार",
        "Mercury": "बुधवार", "Jupiter": "गुरुवार",
        "Venus": "शुक्रवार", "Saturn": "शनिवार",
        "Rahu": "शनिवार (पारंपरिक संबंध)",
        "Ketu": "मंगलवार (पारंपरिक संबंध)",
    },
    "en": {
        "Sun": "Sunday", "Moon": "Monday", "Mars": "Tuesday",
        "Mercury": "Wednesday", "Jupiter": "Thursday",
        "Venus": "Friday", "Saturn": "Saturday",
        "Rahu": "Saturday (traditional association)",
        "Ketu": "Tuesday (traditional association)",
    },
    "sa": {
        "Sun": "रविवासरः", "Moon": "सोमवासरः",
        "Mars": "मङ्गलवासरः", "Mercury": "बुधवासरः",
        "Jupiter": "गुरुवासरः", "Venus": "शुक्रवासरः",
        "Saturn": "शनिवासरः",
        "Rahu": "शनिवासरः (पारम्परिकसम्बन्धः)",
        "Ketu": "मङ्गलवासरः (पारम्परिकसम्बन्धः)",
    },
}

DIGNITY_ALIASES = {
    "exalted": "exalted", "उच्च": "exalted", "उच्चस्थ": "exalted",
    "own": "own", "स्वगृही": "own", "स्वक्षेत्री": "own",
    "स्वराशि": "own",
    "moolatrikona": "moolatrikona", "मूलत्रिकोण": "moolatrikona",
    "debilitated": "debilitated", "नीच": "debilitated",
    "नीचस्थ": "debilitated",
    "extreme_friend": "extreme_friend", "अतिमित्र": "extreme_friend",
    "friend": "friend", "मित्र": "friend",
    "neutral": "neutral", "तटस्थ": "neutral", "सम": "neutral",
    "enemy": "enemy", "शत्रु": "enemy",
    "extreme_enemy": "extreme_enemy", "अतिशत्रु": "extreme_enemy",
}

DIGNITY_TRANSLATIONS = {
    "ne": {
        "exalted": "उच्च", "own": "स्वगृही",
        "moolatrikona": "मूलत्रिकोण", "debilitated": "नीच",
        "extreme_friend": "अतिमित्र", "friend": "मित्र",
        "neutral": "तटस्थ", "enemy": "शत्रु",
        "extreme_enemy": "अतिशत्रु",
    },
    "hi": {
        "exalted": "उच्च", "own": "स्वगृही",
        "moolatrikona": "मूलत्रिकोण", "debilitated": "नीच",
        "extreme_friend": "परम मित्र", "friend": "मित्र",
        "neutral": "तटस्थ", "enemy": "शत्रु",
        "extreme_enemy": "परम शत्रु",
    },
    "en": {
        "exalted": "Exalted", "own": "Own sign",
        "moolatrikona": "Moolatrikona", "debilitated": "Debilitated",
        "extreme_friend": "Great friend", "friend": "Friend",
        "neutral": "Neutral", "enemy": "Enemy",
        "extreme_enemy": "Great enemy",
    },
    "sa": {
        "exalted": "उच्चः", "own": "स्वक्षेत्री",
        "moolatrikona": "मूलत्रिकोणस्थः", "debilitated": "नीचः",
        "extreme_friend": "परममित्रः", "friend": "मित्रः",
        "neutral": "समः", "enemy": "शत्रुः",
        "extreme_enemy": "परमशत्रुः",
    },
}


def _dignity_key(value):
    if value is None:
        return None
    raw = str(value).strip().lower()
    return DIGNITY_ALIASES.get(raw, DIGNITY_ALIASES.get(raw.replace(" ", "_")))


def _localized_dignity(value, language):
    key = _dignity_key(value)
    if key is None:
        return value
    return DIGNITY_TRANSLATIONS.get(language, DIGNITY_TRANSLATIONS["ne"]).get(
        key, value
    )


def _get_planet_condition(position, labels):
    conditions = []

    retrograde = position.get("retrograde", False)
    combust = position.get("combust", False)

    if retrograde is True:
        conditions.append(labels["retrograde"])

    if combust is True:
        conditions.append(labels["combust"])

    dignity = _dignity_key(position.get("dignity"))

    if dignity in ("exalted", "own", "moolatrikona"):
        conditions.append(labels["strong"])

    elif dignity == "debilitated":
        conditions.append(labels["weak"])

    elif dignity is None:
        conditions.append(labels["dignity_unknown"])

    else:
        conditions.append(labels["neutral"])

    return conditions


# --------------------------------------------------
# 5. MAIN DASHА PHALA FUNCTION
# --------------------------------------------------

def get_dasha_phala(
    positions: Dict[str, Any],
    mahadasha_lord: str,
    antardasha_lord: Optional[str] = None,
    pratyantardasha_lord: Optional[str] = None,
    language: str = "ne",
) -> Dict[str, Any]:
    """Return chart facts for the three Vimshottari period lords.

    This function deliberately does not turn generic planetary themes,
    dignity, combustion or retrogression into personal predictions.
    Classical interpretation remains unavailable until verified rules
    and their conditions/exceptions are implemented.
    """
    language = _get_language(language)
    labels = LABELS[language]

    if not isinstance(positions, dict):
        return {"success": False, "error": labels["not_available"]}

    periods = (
        ("mahadasha", mahadasha_lord),
        ("antardasha", antardasha_lord),
        ("pratyantardasha", pratyantardasha_lord),
    )

    for level, lord in periods:
        if lord is not None and lord not in SUPPORTED_PLANETS:
            return {"success": False, "error": f"Invalid {level} lord"}

    if not mahadasha_lord:
        return {"success": False, "error": labels["not_available"]}

    translations = {
        "ne": {
            "title": "विंशोत्तरी दशा ग्रहस्थिति",
            "status": "शास्त्रीय फलादेश प्रमाणीकरण बाँकी",
            "no_prediction": "प्रमाणित शास्त्रीय नियम र आवश्यक अपवाद परीक्षण उपलब्ध नभएकाले शुभ–अशुभ फलादेश दिइएको छैन।",
            "missing": "यस ग्रहको जन्मकुण्डली विवरण उपलब्ध छैन।",
            "retrograde": "वक्री",
            "combust": "अस्त",
        },
        "hi": {
            "title": "विंशोत्तरी दशा ग्रहस्थिति",
            "status": "शास्त्रीय फलादेश का सत्यापन बाकी है",
            "no_prediction": "प्रमाणित शास्त्रीय नियम और आवश्यक अपवाद-परीक्षण उपलब्ध न होने के कारण शुभ-अशुभ फलादेश नहीं दिया गया है।",
            "missing": "इस ग्रह का जन्मकुंडली विवरण उपलब्ध नहीं है।",
            "retrograde": "वक्री",
            "combust": "अस्त",
        },
        "en": {
            "title": "Vimshottari Dasha Planetary Facts",
            "status": "Classical interpretation not yet verified",
            "no_prediction": "Favorable or unfavorable predictions are withheld because verified classical rules and their exception checks are not yet available.",
            "missing": "Birth-chart data for this planet is unavailable.",
            "retrograde": "Retrograde",
            "combust": "Combust",
        },
        "sa": {
            "title": "विंशोत्तरीदशायाः ग्रहस्थितयः",
            "status": "शास्त्रीयफलादेशस्य प्रमाणीकरणम् अवशिष्टम्",
            "no_prediction": "प्रमाणिताः शास्त्रीयनियमाः आवश्यकापवादपरीक्षणानि च अनुपलब्धानि; अतः शुभाशुभफलादेशः न दीयते।",
            "missing": "अस्य ग्रहस्य जन्मकुण्डलीविवरणम् अनुपलब्धम्।",
            "retrograde": "वक्रः",
            "combust": "अस्तः",
        },
    }
    text = translations[language]

    level_names = {
        "ne": {
            "mahadasha": "महादशा",
            "antardasha": "अन्तर्दशा",
            "pratyantardasha": "प्रत्यन्तर्दशा",
        },
        "hi": {
            "mahadasha": "महादशा",
            "antardasha": "अन्तर्दशा",
            "pratyantardasha": "प्रत्यन्तर्दशा",
        },
        "en": {
            "mahadasha": "Mahadasha",
            "antardasha": "Antardasha",
            "pratyantardasha": "Pratyantardasha",
        },
        "sa": {
            "mahadasha": "महादशा",
            "antardasha": "अन्तर्दशा",
            "pratyantardasha": "प्रत्यन्तर्दशा",
        },
    }

    period_planets = []
    for level, lord in periods:
        if lord is None:
            continue

        position = _get_planet(positions, lord)
        if not position:
            period_planets.append({
                "level": level,
                "key": lord,
                "name": PLANET_DATA[lord][language]["name"],
                "available": False,
                "message": text["missing"],
            })
            continue

        dignity = _localized_dignity(position.get("dignity"), language)
        facts = []
        if position.get("retrograde") is True:
            facts.append(text["retrograde"])
        if position.get("combust") is True:
            facts.append(text["combust"])

        period_planets.append({
            "level": level,
            "level_name": level_names[language][level],
            "key": lord,
            "name": PLANET_DATA[lord][language]["name"],
            "available": True,
            "house": _valid_house(position.get("house")),
            "sign_index": position.get("sign_index"),
            "longitude": position.get("longitude"),
            "dignity": dignity,
            "retrograde": position.get("retrograde") is True,
            "combust": position.get("combust") is True,
            "facts": facts,
        })

    main = next(
        (item for item in period_planets if item["level"] == "mahadasha"),
        None,
    )
    if not main or not main.get("available"):
        return {"success": False, "error": labels["not_available"]}

    return {
        "success": True,
        "language": language,
        "title": text["title"],
        "period": {
            "mahadasha": mahadasha_lord,
            "antardasha": antardasha_lord,
            "pratyantardasha": pratyantardasha_lord,
        },
        "planet": {
            "key": main["key"],
            "name": main["name"],
            "house": main.get("house"),
            "sign_index": main.get("sign_index"),
            "longitude": main.get("longitude"),
            "dignity": main.get("dignity"),
            "retrograde": main.get("retrograde", False),
            "combust": main.get("combust", False),
        },
        "period_planets": period_planets,
        "conditions": main.get("facts", []),
        "favorable": [],
        "challenges": [],
        "remedy": {},
        "interpretation_status": "verification_pending",
        "interpretation_message": text["no_prediction"],
        "caution": text["status"],
    }
