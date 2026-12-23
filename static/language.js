/* Nepali Jyotish — Shared multilingual language engine */
(() => {
  "use strict";

  const KEY = "nepaliJyotish_language";
  const OLD_KEYS = [
    "nepaliJyotish_calendar_language",
    "nepaliJyotish_kundali_language"
  ];

  const LANGUAGES = [
    ["ne", "नेपाली"],
    ["hi", "हिन्दी"],
    ["en", "English"],
    ["sa", "संस्कृतम्"]
  ];

  const SELECTORS = [
    "#calendarLanguage",
    "#kundaliLanguage",
    "#matchingLanguage",
    "#dailyLanguage",
    "#sharedLanguage"
  ].join(",");

  const WORDS = {
    "स्थानअनुसार दैनिक पञ्चाङ्ग": ["स्थान के अनुसार दैनिक पंचांग", "Daily Panchanga by Location", "स्थानानुसारं दैनिकपञ्चाङ्गम्"],
  "स्थानीय सूर्योदयको समयका आधारमा वार, तिथि, नक्षत्र, योग र करण हेर्नुहोस्।": ["स्थानीय सूर्योदय के समय के आधार पर वार, तिथि, नक्षत्र, योग और करण देखें।", "View weekday, tithi, nakshatra, yoga and karana based on local sunrise.", "स्थानीयसूर्योदयसमयानुसारं वासरं तिथिं नक्षत्रं योगं करणं च पश्यन्तु।"],
  "मिति र स्थान": ["तिथि और स्थान", "Date and Location", "तिथिः स्थानं च"],
  "अक्षांश": ["अक्षांश", "Latitude", "अक्षांशः"],
  "देशान्तर": ["देशांतर", "Longitude", "देशान्तरम्"],
  "समय क्षेत्र (वैकल्पिक)": ["समय क्षेत्र (वैकल्पिक)", "Time Zone (optional)", "कालक्षेत्रम् (वैकल्पिकम्)"],
  "गणना Swiss Ephemeris र लाहिरी अयनांशमा आधारित छ। स्थानीय क्षितिज/उचाइका कारण सूर्योदयको समय केही फरक हुन सक्छ।": ["गणना Swiss Ephemeris और लाहिड़ी अयनांश पर आधारित है। स्थानीय क्षितिज/ऊँचाई के कारण सूर्योदय के समय में थोड़ा अंतर हो सकता है।", "Calculations use Swiss Ephemeris and Lahiri ayanamsa. Sunrise may vary slightly due to the local horizon and elevation.", "गणना Swiss Ephemeris तथा लाहिरी-अयनांशयोः आधारेण क्रियते। स्थानीयक्षितिजस्य उन्नतेः च कारणात् सूर्योदयसमये किञ्चित् भेदः सम्भवति।"],
    "जस्तै: Kathmandu, Delhi, Kuala Lumpur": ["जैसे: Kathmandu, Delhi, Kuala Lumpur", "e.g. Kathmandu, Delhi, Kuala Lumpur", "यथा— Kathmandu, Delhi, Kuala Lumpur"],
  "जस्तै: Pokhara, Mumbai, London": ["जैसे: Pokhara, Mumbai, London", "e.g. Pokhara, Mumbai, London", "यथा— Pokhara, Mumbai, London"],
"जन्मस्थान खोजेर सूचीबाट चयन गर्नुहोस्।": ["जन्मस्थान खोजकर सूची से चुनें।", "Search for your birthplace and select it from the list.", "जन्मस्थानम् अन्विष्य सूचीतः चिनुत।"],
  "सही जन्मस्थान चयन गरेपछि अक्षांश, देशान्तर र समय क्षेत्र स्वतः भरिनेछन्।": ["सही जन्मस्थान चुनने के बाद अक्षांश, देशांतर और समय क्षेत्र अपने आप भर जाएँगे।", "Latitude, longitude and time zone will be filled automatically after selecting the correct birthplace.", "सम्यक् जन्मस्थानस्य चयनानन्तरम् अक्षांशः देशान्तरं समयक्षेत्रं च स्वयमेव पूरितानि भविष्यन्ति।"],
  "वरको विवरण": ["वर का विवरण", "Groom’s Details", "वरस्य विवरणम्"],
  "वधूको विवरण": ["वधू का विवरण", "Bride’s Details", "वध्वाः विवरणम्"],
  "वर र वधूको सही जन्ममिति, जन्मसमय र जन्मस्थान राखेर अष्टकूट गुण मिलान गर्नुहोस्।": ["वर और वधू की सही जन्मतिथि, जन्मसमय और जन्मस्थान दर्ज करके अष्टकूट गुण मिलान करें।", "Enter the correct birth date, time and birthplace for both people to calculate Ashtakoota compatibility.", "वरस्य वध्वाश्च जन्मतिथिं जन्मसमयं जन्मस्थानं च प्रविश्य अष्टकूटगुणमेलनं कुर्वन्तु।"],
  "गुण मिलान गर्नुहोस्": ["गुण मिलान करें", "Calculate Compatibility", "गुणमेलनं कुर्वन्तु।"],
  "मिलानको नतिजा": ["मिलान का परिणाम", "Matching Results", "मेलनस्य परिणामः"],
  "कुनै स्थान भेटिएन। अर्को नाम प्रयोग गर्नुहोस्।": ["कोई स्थान नहीं मिला। दूसरा नाम आज़माएँ।", "No location found. Try another name.", "स्थानं न प्राप्तम्। अन्यं नाम प्रयतन्ताम्।"],
  "कम्तीमा २ अक्षर लेखेर जन्मस्थान खोज्नुहोस्।": ["जन्मस्थान खोजने के लिए कम से कम २ अक्षर लिखें।", "Enter at least 2 characters to search for a birthplace.", "जन्मस्थानान्वेषणाय न्यूनातिन्यूनं २ अक्षराणि लिखन्तु।"],
  "स्थान खोजिँदैछ...": ["स्थान खोजा जा रहा है...", "Searching for location...", "स्थानम् अन्विष्यते..."],
  "सूचीबाट आफ्नो सही जन्मस्थान चयन गर्नुहोस्।": ["सूची से अपना सही जन्मस्थान चुनें।", "Select your correct birthplace from the list.", "सूचीतः स्वस्य सम्यक् जन्मस्थानं चिनुत।"],
  "स्थान भेटिएन। नाम फेरि जाँच गर्नुहोस्।": ["स्थान नहीं मिला। नाम फिर से जाँचें।", "Location not found. Check the name and try again.", "स्थानं न प्राप्तम्। नाम पुनः परीक्ष्यताम्।"],
  "स्थान खोज्न समस्या भयो।": ["स्थान खोजने में समस्या हुई।", "There was a problem searching for the location.", "स्थानान्वेषणे समस्या जाता।"],
  "स्थान खोज्न समस्या: ": ["स्थान खोजने में समस्या: ", "Location search failed: ", "स्थानान्वेषणे समस्या: "],
  "यस स्थानको निर्देशाङ्क वा समय क्षेत्र उपलब्ध छैन। अर्को परिणाम चयन गर्नुहोस्।": ["इस स्थान के निर्देशांक या समय क्षेत्र उपलब्ध नहीं हैं। कोई दूसरा परिणाम चुनें।", "Coordinates or time zone are unavailable for this location. Select another result.", "अस्य स्थानस्य निर्देशाङ्काः कालक्षेत्रं वा अनुपलब्धम्। अन्यं परिणामं चिनुत।"],
  "स्थान चयन भयो: ": ["स्थान चुना गया: ", "Location selected: ", "स्थानं चयनितम्: "],
  "चयन गरिएको स्थान: ": ["चयनित स्थान: ", "Selected location: ", "चयनितं स्थानम्: "],
  " | समय क्षेत्र: ": [" | समय क्षेत्र: ", " | Time zone: ", " | कालक्षेत्रम्: "],
  " | टाइमजोन: ": [" | समय क्षेत्र: ", " | Time zone: ", " | कालक्षेत्रम्: "],
  "जन्म मिति, जन्म समय र जन्मस्थान सबै भर्नुहोस्।": ["जन्मतिथि, जन्मसमय और जन्मस्थान सभी भरें।", "Enter the birth date, birth time and birthplace.", "जन्मतिथिं जन्मसमयं जन्मस्थानं च सर्वाणि पूरयन्तु।"],
  " को जन्मस्थान सूचीबाट चयन गर्नुहोस्।": [" का जन्मस्थान सूची से चुनें।", "'s birthplace must be selected from the list.", "स्य जन्मस्थानं सूचीतः चिनुत।"],
  "जन्मस्थानको अक्षांश वा देशान्तर सही छैन।": ["जन्मस्थान का अक्षांश या देशांतर सही नहीं है।", "The birthplace latitude or longitude is invalid.", "जन्मस्थानस्य अक्षांशः देशान्तरं वा अशुद्धम्।"],
  "जन्मस्थानको टाइमजोन उपलब्ध छैन।": ["जन्मस्थान का समय क्षेत्र उपलब्ध नहीं है।", "The birthplace time zone is unavailable.", "जन्मस्थानस्य कालक्षेत्रम् अनुपलब्धम्।"],
  "भाषा": ["भाषा", "Language", "भाषा"],
    "नेपाली ज्योतिष": ["नेपाली ज्योतिष", "Nepali Jyotish", "नेपाली ज्योतिषम्"],
  "ज्योतिष तथा जन्मकुण्डली | नेपाली ज्योतिष": ["ज्योतिष तथा जन्मकुंडली | नेपाली ज्योतिष", "Astrology and Birth Chart | Nepali Jyotish", "ज्योतिषं जन्मकुण्डली च | नेपाली ज्योतिषम्"],
  "वैदिक ज्योतिष तथा जन्मकुण्डली": ["वैदिक ज्योतिष तथा जन्मकुंडली", "Vedic Astrology and Birth Chart", "वैदिकज्योतिषं जन्मकुण्डली च"],
  "नेपालको प्रशासनिक स्थान": ["नेपाल का प्रशासनिक स्थान", "Nepal Administrative Locations", "नेपालस्य प्रशासनिकस्थानानि"],
  "१२ भाव विश्लेषण": ["१२ भावों का विश्लेषण", "12-House Analysis", "द्वादशभावविश्लेषणम्"],
  "भाव आरम्भ अंश": ["भाव आरंभ अंश", "House Cusp Degree", "भावारम्भांशः"],
  "योग र दोष विश्लेषण": ["योग और दोष विश्लेषण", "Yoga and Dosha Analysis", "योगदोषविश्लेषणम्"],
  "जन्म समयमा पञ्चाङ्ग": ["जन्म समय का पंचांग", "Birth-Time Panchanga", "जन्मकाले पञ्चाङ्गम्"],
  "यो विवरण जन्मको ठीक समयमा आधारित छ। तलको दैनिक पञ्चाङ्ग स्थानीय सूर्योदयमा आधारित हुन्छ।": ["यह विवरण जन्म के सटीक समय पर आधारित है। नीचे दिया गया दैनिक पंचांग स्थानीय सूर्योदय पर आधारित है।", "This section uses the exact birth time. The daily Panchanga below is based on local sunrise.", "इदं विवरणं जन्मस्य यथार्थसमये आधारितम्। अधः प्रदत्तं दैनिकपञ्चाङ्गं स्थानीयसूर्योदयाधारितम्।"],
  "जन्मदिनको सूर्योदय पञ्चाङ्ग": ["जन्मदिन का सूर्योदय पंचांग", "Birth-Date Sunrise Panchanga", "जन्मदिनस्य सूर्योदयपञ्चाङ्गम्"],
  "जन्ममिति र जन्मसमय भर्नुहोस्।": ["जन्मतिथि और जन्मसमय भरें।", "Enter the birth date and birth time.", "जन्मतिथिं जन्मसमयं च प्रविशतु।"],
  "कुण्डली गणना हुँदैछ...": ["कुंडली की गणना हो रही है...", "Calculating birth chart...", "जन्मकुण्डलीगणना प्रचलति..."],
  "कुण्डली गणना असफल भयो।": ["कुंडली की गणना विफल हुई।", "Birth chart calculation failed.", "जन्मकुण्डलीगणना विफला अभवत्।"],
  "जन्मकुण्डली गणना असफल भयो।": ["जन्मकुंडली की गणना विफल हुई।", "Birth chart calculation failed.", "जन्मकुण्डलीगणना विफला अभवत्।"],
  "सूर्योदय पञ्चाङ्ग लोड हुँदैछ...": ["सूर्योदय पंचांग लोड हो रहा है...", "Loading sunrise Panchanga...", "सूर्योदयपञ्चाङ्गम् आनीयते..."],
  "वर्ग कुण्डली छान्नुहोस्": ["वर्ग कुंडली चुनें", "Select Divisional Chart", "वर्गकुण्डलीं चिनुत"],
  "गणना जानकारी": ["गणना की जानकारी", "Calculation Information", "गणनाविवरणम्"],
  "१२ भावको विस्तृत तथ्य विश्लेषण": ["१२ भावों का विस्तृत तथ्य विश्लेषण", "Detailed 12-House Analysis", "द्वादशभावानां विस्तृततथ्यविश्लेषणम्"],
  "सबै भाव समावेश छन्। ग्रहविहीन भावलाई निष्फल मानिएको छैन; भावेश, दृष्टि र कारकसमेत देखाइएका छन्।": ["सभी भाव शामिल हैं। ग्रहों से रहित भाव को निष्फल नहीं माना गया है; भावेश, दृष्टि और कारक भी दिखाए गए हैं।", "All houses are included. An unoccupied house is not treated as ineffective; its lord, aspects and significators are also shown.", "सर्वे भावाः समाविष्टाः। ग्रहशून्यः भावः निष्फलः न मन्यते; भावेशः दृष्टयः कारकाश्च प्रदर्शिताः।"],
  "यो विवरण गणना गरिएको छैन": ["यह विवरण गणना नहीं किया गया है", "This detail has not been calculated", "एतद्विवरणं न गणितम्"],
  "भावको विषय": ["भाव का विषय", "House Theme", "भावविषयः"],
  "भावेशको स्थिति": ["भावेश की स्थिति", "House Lord Status", "भावेशस्थितिः"],
  "भावेशको स्थिति उपलब्ध छैन।": ["भावेश की स्थिति उपलब्ध नहीं है।", "House-lord status is unavailable.", "भावेशस्य स्थितिः नोपलभ्यते।"],
  "राशि अज्ञात": ["अज्ञात राशि", "Unknown Sign", "अज्ञातराशिः"],
  "भाव गणना गरिएको छैन": ["भाव की गणना नहीं हुई है", "House has not been calculated", "भावः न गणितः"],
  "गणना गरिएको छैन": ["गणना नहीं की गई है", "Not calculated", "न गणितम्"],
  "अवस्था गणना गरिएको छैन": ["स्थिति की गणना नहीं हुई है", "Status has not been calculated", "अवस्था न गणिता"],
  "यस भावमा ग्रह छैनन्; यसको अर्थ भाव निष्फल भन्ने होइन।": ["इस भाव में कोई ग्रह नहीं है; इसका अर्थ यह नहीं कि भाव निष्फल है।", "There are no planets in this house; this does not mean the house is ineffective.", "अस्मिन् भावे ग्रहाः न सन्ति; इत्यस्य अर्थः भावः निष्फलः इति न।"],
  "भावस्थित ग्रह": ["भाव में स्थित ग्रह", "Planets in the House", "भावस्थाः ग्रहाः"],
  "भावमाथिका दृष्टि": ["भाव पर दृष्टियाँ", "Aspects on the House", "भावे दृष्टयः"],
  "दिइएको पराशरी दृष्टि नियमअनुसार दृष्टि भेटिएन।": ["दिए गए पाराशरी दृष्टि नियमों के अनुसार कोई दृष्टि नहीं मिली।", "No aspect was found under the specified Parashari aspect rules.", "निर्दिष्टपराशरीदृष्टिनियमानुसारं का अपि दृष्टिः न प्राप्ता।"],
  "भावभित्रका युति": ["भाव के भीतर की युतियाँ", "Conjunctions in the House", "भावस्थाः युतयः"],
  "यस भावका ग्रहहरूबीच सूचीबद्ध युति छैन।": ["इस भाव के ग्रहों के बीच कोई सूचीबद्ध युति नहीं है।", "No listed conjunction exists between the planets in this house.", "अस्मिन् भावे ग्रहाणां मध्ये सूचीबद्धा युतिः नास्ति।"],
  "प्राकृतिक कारक": ["प्राकृतिक कारक", "Natural Significators", "नैसर्गिककारकाः"],
  "सम्बन्धित वर्ग": ["संबंधित वर्ग", "Related Divisional Charts", "सम्बद्धवर्गाः"],
  "यस भावका लागि छुट्टै सम्बन्धित वर्गीय विवरण जोडिएको छैन।": ["इस भाव के लिए अलग संबंधित वर्गीय विवरण नहीं जोड़ा गया है।", "No separate related divisional-chart details are attached to this house.", "अस्य भावस्य कृते पृथक् सम्बद्धवर्गविवरणं न योजितम्।"],
  "परम्परागत सन्दर्भ": ["पारंपरिक संदर्भ", "Traditional Context", "पारम्परिकसन्दर्भः"],
  "सीमा": ["सीमा", "Limitations", "सीमा"],
  "षड्बल र दशा-आधारित समयफल गणना गरिएको छैन; यो निश्चित भविष्यवाणी होइन।": ["षड्बल और दशा-आधारित समयफल की गणना नहीं की गई है; यह निश्चित भविष्यवाणी नहीं है।", "Shadbala and dasha-based timing have not been calculated; this is not a definitive prediction.", "षड्बलं दशाधारितं समयफलञ्च न गणितम्; एषा निश्चितभविष्यवाणी नास्ति।"],
  "दृष्टिको राशि देखिएको छ, तर व्यक्तिगत विश्लेषणका लागि आवश्यक गणना उपलब्ध छैन।": ["दृष्टि की राशि दिखाई गई है, लेकिन व्यक्तिगत विश्लेषण के लिए आवश्यक गणना उपलब्ध नहीं है।", "The aspect sign is shown, but the calculations required for individual analysis are unavailable.", "दृष्टिराशिः प्रदर्शिता, किन्तु व्यक्तिगतविश्लेषणाय आवश्यकं गणनं नोपलभ्यते।"],
  "दृष्टि दिने ग्रहको राशि": ["दृष्टि देने वाले ग्रह की राशि", "Aspecting Planet's Sign", "दृष्टिदातुः ग्रहस्य राशिः"],
  "दृष्टि दिने ग्रहको भाव": ["दृष्टि देने वाले ग्रह का भाव", "Aspecting Planet's House", "दृष्टिदातुः ग्रहस्य भावः"],
  "दृष्टि दिने ग्रहको अंश": ["दृष्टि देने वाले ग्रह का अंश", "Aspecting Planet's Degree", "दृष्टिदातुः ग्रहस्य अंशः"],
  "दृष्टि दिने ग्रहको अवस्था": ["दृष्टि देने वाले ग्रह की स्थिति", "Aspecting Planet's Status", "दृष्टिदातुः ग्रहस्य अवस्था"],
  "दृष्टि पर्ने भाव": ["दृष्टि पड़ने वाला भाव", "Aspected House", "दृष्टिगोचरः भावः"],
  "राशि स्वामी": ["राशि स्वामी", "Sign Lord", "राश्यधिपतिः"],
  "भावेशको वास्तविक स्थिति": ["भावेश की वास्तविक स्थिति", "Actual House-Lord Status", "भावेशस्य वास्तविकस्थितिः"],
  "पराशरी दृष्टिको गणना विवरण उपलब्ध छैन।": ["पाराशरी दृष्टि की गणना का विवरण उपलब्ध नहीं है।", "Parashari aspect calculation details are unavailable.", "पराशरीदृष्टेः गणनाविवरणं नोपलभ्यते।"],
  "पराशरी राशि-आधारित ग्रह दृष्टि": ["पाराशरी राशि-आधारित ग्रह दृष्टि", "Parashari Sign-Based Planetary Aspects", "पराशरीराश्याधारितग्रहदृष्टिः"],
  "ग्रह दृष्टिको विवरण देखाउन पर्याप्त ग्रह-स्थिति उपलब्ध भएन।": ["ग्रह दृष्टि का विवरण दिखाने के लिए पर्याप्त ग्रह स्थिति उपलब्ध नहीं हुई।", "Insufficient planetary positions are available to show aspect details.", "ग्रहदृष्टिविवरणप्रदर्शनाय पर्याप्ता ग्रहस्थितिः नोपलब्धा।"],
  "राशि उपलब्ध छैन": ["राशि उपलब्ध नहीं है", "Sign unavailable", "राशिः नोपलभ्यते"],
  "भाव गणना उपलब्ध छैन": ["भाव की गणना उपलब्ध नहीं है", "House calculation unavailable", "भावगणना नोपलभ्यते"],
  "परस्पर दृष्टि छ": ["पारस्परिक दृष्टि है", "Mutual aspect is present", "परस्परदृष्टिः अस्ति"],
  "परस्पर दृष्टि छैन": ["पारस्परिक दृष्टि नहीं है", "No mutual aspect", "परस्परदृष्टिः नास्ति"],
  "ग्रह युति गणनाको विवरण उपलब्ध छैन।": ["ग्रह युति गणना का विवरण उपलब्ध नहीं है।", "Planetary conjunction calculation details are unavailable.", "ग्रहयुतिगणनाविवरणं नोपलभ्यते।"],
  "गणना विधि:": ["गणना विधि:", "Calculation Method:", "गणनाविधिः:"],
  "ग्रहहरूको देशान्तर दूरी": ["ग्रहों की देशांतर दूरी", "Planetary Longitude Separation", "ग्रहाणां देशान्तरान्तरम्"],
  "देखाउने सीमा:": ["प्रदर्शन सीमा:", "Display Limit:", "प्रदर्शनसीमा:"],
  "भेटिएका जोडी:": ["मिले हुए युग्म:", "Pairs Found:", "प्राप्तयुग्मानि:"],
  "निर्धारित प्रदर्शन सीमाभित्र कुनै ग्रह युति भेटिएन।": ["निर्धारित प्रदर्शन सीमा के भीतर कोई ग्रह युति नहीं मिली।", "No planetary conjunctions were found within the specified display limit.", "निर्धारितप्रदर्शनसीमायां कापि ग्रहयुतिः न प्राप्ता।"],
  "कोणीय दूरी:": ["कोणीय दूरी:", "Angular Separation:", "कोणीयान्तरम्:"],
  "युति अंश:": ["युति अंश:", "Conjunction Orb:", "युत्यंशः:"],
  "भावेश: ": ["भावेश:", "House Lord: ", "भावेशः: "],
  "ग्रहविहीन": ["ग्रहों से रहित", "Unoccupied", "ग्रहशून्यः"],
  "ग्रहस्थित": ["ग्रह स्थित", "Planet(s) placed", "ग्रहस्थिताः"],
  "औँ भाव": ["वाँ भाव", "th House", "तमः भावः"],
  "ग्रह १": ["ग्रह १", "Planet 1", "ग्रहः १"],
  "ग्रह २": ["ग्रह २", "Planet 2", "ग्रहः २"],
  "कुनै अन्य ग्रह छैन / विवरण छैन": ["कोई अन्य ग्रह नहीं / विवरण नहीं", "No other planets / no details", "अन्ये ग्रहाः न सन्ति / विवरणं नास्ति"],
  "ग्रह दृष्टिको विवरण उपलब्ध छैन।": ["ग्रह दृष्टि का विवरण उपलब्ध नहीं है।", "Planetary aspect details are unavailable.", "ग्रहदृष्टिविवरणं नोपलभ्यते।"],
  "अवस्था:": ["स्थिति:", "Status:", "अवस्था:"],
  "अज्ञात": ["अज्ञात", "Unknown", "अज्ञातम्"],
  "उपलब्ध छैन": ["उपलब्ध नहीं है", "Unavailable", "नोपलभ्यते"],
  "अवस्था": ["स्थिति", "Status", "अवस्था"],
  "उच्च": ["उच्च", "Exalted", "उच्चः"],
  "स्वगृही": ["स्वगृही", "Own sign", "स्वक्षेत्री"],
  "मूलत्रिकोण": ["मूलत्रिकोण", "Moolatrikona", "मूलत्रिकोणस्थः"],
  "नीच": ["नीच", "Debilitated", "नीचः"],
  "तटस्थ": ["तटस्थ", "Neutral", "समः"],
  "अन्य": ["अन्य", "Other", "अन्यः"],
  "अतिमित्र": ["अतिमित्र", "Great friend", "अतिमित्रः"],
  "मित्र": ["मित्र", "Friend", "मित्रः"],
  "शत्रु": ["शत्रु", "Enemy", "शत्रुः"],
  "अतिशत्रु": ["अतिशत्रु", "Great enemy", "अतिशत्रुः"],
  "राशिमा": ["राशि में", "in the sign", "राशौ"],
  " को ": [" का ", " of ", "स्य "] ,
  "औँ दृष्टि": ["वीं दृष्टि", "th aspect", "तमदृष्टिः"],
  "विस्तृत विवरण": ["विस्तृत विवरण", "Detailed Information", "विस्तृतविवरणम्"],
  "लक्ष्य राशि:": ["लक्ष्य राशि:", "Target Sign:", "लक्ष्यराशिः:"],
  "त्यहाँ रहेका ग्रह:": ["वहाँ स्थित ग्रह:", "Planets Present:", "तत्रस्थाः ग्रहाः:"],
  "राहु–केतु नियम:": ["राहु–केतु नियम:", "Rahu–Ketu Convention:", "राहुकेतुनियमः:"],
  "दशा गणना हुँदैछ...": ["दशा की गणना हो रही है...", "Calculating Dasha...", "दशागणना प्रचलति..."],
  "गणना आधार:": ["गणना का आधार:", "Calculation Basis:", "गणनाधारः:"],
  "वर्षको विम्शोत्तरी चक्र, ": ["वर्ष के विंशोत्तरी चक्र, ", "-year Vimshottari cycle, ", "वर्षीयविंशोत्तरीचक्रम्, "],
  "को प्रत्यन्तरदशा हेर्नुहोस्": ["की प्रत्यंतरदशा देखें", "View Pratyantardasha", "प्रत्यन्तरदशां पश्यन्तु"],
  "अवधि:": ["अवधि:", "Duration:", "अवधिः:"],
  "अष्टकवर्ग गणना हुँदैछ...": ["अष्टकवर्ग की गणना हो रही है...", "Calculating Ashtakavarga...", "अष्टकवर्गगणना प्रचलति..."],
  "मूल सर्वाष्टकवर्ग विश्लेषण": ["मूल सर्वाष्टकवर्ग विश्लेषण", "Original Sarvashtakavarga Analysis", "मूलसर्वाष्टकवर्गविश्लेषणम्"],
  "सात ग्रहको छुट्टाछुट्टै बिन्दु विवरण।": ["सात ग्रहों के अलग-अलग बिंदुओं का विवरण।", "Separate point details for the seven planets.", "सप्तग्रहाणां पृथक् बिन्दुविवरणम्।"],
  "त्रिकोण शोधनपछिको परिणाम।": ["त्रिकोण शोधन के बाद का परिणाम।", "Result after Trikona Shodhana.", "त्रिकोणशोधनानन्तरं परिणामः।"],
  "एकाधिपत्य शोधन गरिएको परिणाम।": ["एकाधिपत्य शोधन का परिणाम।", "Result after Ekadhipatya Shodhana.", "एकाधिपत्यशोधनस्य परिणामः।"],
  "शोधन पिण्ड (Shodhya Pinda)": ["शोधन पिंड", "Shodhya Pinda", "शोध्यपिण्डः"],
  "एकाधिपत्य शोधनपछिको BAV बाट राशि पिण्ड, ग्रह पिण्ड र शोधन पिण्डको गणना।": ["एकाधिपत्य शोधन के बाद BAV से राशि पिंड, ग्रह पिंड और शोधन पिंड की गणना।", "Rashi Pinda, Graha Pinda and Shodhya Pinda calculated from BAV after Ekadhipatya Shodhana.", "एकाधिपत्यशोधनानन्तरं BAVतः राशिपिण्डः ग्रहपिण्डः शोध्यपिण्डश्च गणिताः।"],
  "राशि पिण्ड": ["राशि पिंड", "Rashi Pinda", "राशिपिण्डः"],
  "ग्रह पिण्ड": ["ग्रह पिंड", "Graha Pinda", "ग्रहपिण्डः"],
  "शोधन पिण्ड": ["शोधन पिंड", "Shodhya Pinda", "शोध्यपिण्डः"],
  "बिन्दु": ["बिंदु", "Bindu", "बिन्दुः"],
  "तालिकाको जोड:": ["तालिका का योग:", "Table Total:", "सारण्याः योगः:"],
  "गणना उपलब्ध": ["गणना उपलब्ध", "Calculation Available", "गणना उपलब्धा"],
  "मूल भिन्नाष्टकवर्ग": ["मूल भिन्नाष्टकवर्ग", "Original Bhinnashtakavarga", "मूलभिन्नाष्टकवर्गः"],
  "त्रिकोण शोधनपछिको BAV": ["त्रिकोण शोधन के बाद BAV", "BAV after Trikona Shodhana", "त्रिकोणशोधनानन्तरं BAV"],
  "त्रिकोण शोधनपछिको SAV": ["त्रिकोण शोधन के बाद SAV", "SAV after Trikona Shodhana", "त्रिकोणशोधनानन्तरं SAV"],
  "अष्टकवर्गको नतिजा अपूर्ण छ।": ["अष्टकवर्ग का परिणाम अधूरा है।", "Ashtakavarga result is incomplete.", "अष्टकवर्गस्य परिणामः अपूर्णः।"],
  "अष्टकवर्ग विवरण उपलब्ध भएन।": ["अष्टकवर्ग का विवरण उपलब्ध नहीं हुआ।", "Ashtakavarga details are unavailable.", "अष्टकवर्गविवरणं नोपलभ्यते।"],
  "ग्रहगत मूल भिन्नाष्टकवर्ग": ["ग्रहवार मूल भिन्नाष्टकवर्ग", "Planet-wise Original Bhinnashtakavarga", "ग्रहानुसारं मूलभिन्नाष्टकवर्गः"],
  "कुल सर्वाष्टकवर्ग बिन्दु": ["कुल सर्वाष्टकवर्ग बिंदु", "Total Sarvashtakavarga Points", "सर्वाष्टकवर्गस्य कुलबिन्दवः"],
  "कुल गुण": ["कुल गुण", "Total Score", "कुलगुणाः"],
  "ज्योतिषीय गणना परम्परागत नियममा आधारित छ।": ["ज्योतिषीय गणना पारंपरिक नियमों पर आधारित है।", "Astrological calculations follow traditional rules.", "ज्योतिषीयगणना पारम्परिकनियमान् अनुसरति।"],
  "ज्योतिषीय गणनालाई आफ्नो परम्परागत पञ्चाङ्गसँग जाँच्नुहोस्।": ["ज्योतिषीय गणना को अपने पारंपरिक पंचांग से जाँचें।", "Compare astrological calculations with your traditional Panchanga.", "ज्योतिषीयगणनां स्वपरम्परागतपञ्चाङ्गेन सह परीक्षध्वम्।"],
  "विवाह मिलान (३६ गुण)": ["विवाह मिलान (३६ गुण)", "Marriage Matching (36 Points)", "विवाहमेलनम् (३६ गुणाः)"],
  "पात्रो लोड हुँदैछ...": ["पंचांग लोड हो रहा है...", "Loading calendar...", "पञ्चाङ्गम् आनीयते..."],
  "जस्तै: Kathmandu, Nepal": ["जैसे: Kathmandu, Nepal", "e.g. Kathmandu, Nepal", "यथा— Kathmandu, Nepal"],
    "नेपाली पात्रो": ["नेपाली पंचांग", "Nepali Calendar", "नेपाली पञ्चाङ्गम्"],
    "जन्मकुण्डली": ["जन्मकुंडली", "Birth Chart", "जन्मकुण्डली"],
    "विवाह मिलान": ["विवाह मिलान", "Marriage Matching", "विवाहमेलनम्"],
    "दैनिक पञ्चाङ्ग": ["दैनिक पंचांग", "Daily Panchanga", "दैनिकपञ्चाङ्गम्"],
    "जन्म मिति": ["जन्म तिथि", "Birth Date", "जन्मतिथिः"],
    "जन्म समय": ["जन्म समय", "Birth Time", "जन्मसमयः"],
    "जन्मस्थान": ["जन्मस्थान", "Birth Place", "जन्मस्थानम्"],
    "अक्षांश": ["अक्षांश", "Latitude", "अक्षांशः"],
    "देशान्तर": ["देशांतर", "Longitude", "देशान्तरम्"],
    "समय क्षेत्र": ["समय क्षेत्र", "Time Zone", "कालक्षेत्रम्"],
    "पञ्चाङ्ग निकाल्नुहोस्": ["पंचांग निकालें", "Calculate Panchanga", "पञ्चाङ्गं गणयतु"],
    "मेरो स्थान प्रयोग गर्नुहोस्": ["मेरी लोकेशन उपयोग करें", "Use My Location", "मम स्थानं उपयुज्यताम्"],
    "पञ्चाङ्ग गणना हुँदैछ…": ["पंचांग की गणना हो रही है…", "Calculating Panchanga…", "पञ्चाङ्गगणना प्रचलति…"],
    "पञ्चाङ्ग तयार भयो।": ["पंचांग तैयार है।", "Panchanga is ready.", "पञ्चाङ्गं सिद्धम्।"],
    "सूर्योदय": ["सूर्योदय", "Sunrise", "सूर्योदयः"],
    "सूर्यास्त": ["सूर्यास्त", "Sunset", "सूर्यास्तः"],
    "वार": ["वार", "Weekday", "वासरः"],
    "तिथि": ["तिथि", "Tithi", "तिथिः"],
    "नक्षत्र": ["नक्षत्र", "Nakshatra", "नक्षत्रम्"],
    "योग": ["योग", "Yoga", "योगः"],
    "करण": ["करण", "Karana", "करणम्"],
    "समाप्ति": ["समाप्ति", "Ends", "समाप्तिः"],
    "स्थानीय सूर्योदयको वार": ["स्थानीय सूर्योदय का वार", "Weekday at local sunrise", "स्थानीयसूर्योदयस्य वासरः"],
    "पाद": ["चरण", "Pada", "पादः"],
    "शुक्ल पक्ष": ["शुक्ल पक्ष", "Shukla Paksha", "शुक्लपक्षः"],
    "कृष्ण पक्ष": ["कृष्ण पक्ष", "Krishna Paksha", "कृष्णपक्षः"],
    "मिति": ["तिथि", "Date", "तिथिः"],
    "गणना": ["गणना", "Calculation", "गणना"],
    "अयनांश": ["अयनांश", "Ayanamsa", "अयनांशः"],
    "स्थान भरियो। अब पञ्चाङ्ग निकाल्नुहोस्।": ["स्थान भर गया। अब पंचांग निकालें।", "Location filled. Calculate Panchanga now.", "स्थानं पूरितम्। अधुना पञ्चाङ्गं गणयतु।"],
    "स्थान अनुमति दिइएन; अक्षांश र देशान्तर आफैं भर्नुहोस्।": ["स्थान की अनुमति नहीं मिली; अक्षांश और देशांतर स्वयं भरें।", "Location permission denied; enter latitude and longitude manually.", "स्थानानुमतिः न प्राप्ता; अक्षांशं देशान्तरं च स्वयम् पूरयतु।"],
    "स्थान पत्ता लगाउन सकिएन; अक्षांश र देशान्तर आफैं भर्नुहोस्।": ["स्थान नहीं मिला; अक्षांश और देशांतर स्वयं भरें।", "Could not determine location; enter latitude and longitude manually.", "स्थानं ज्ञातुं न शक्यते; अक्षांशं देशान्तरं च स्वयम् पूरयतु।"],
    "यो ब्राउजरले स्थान सेवा समर्थन गर्दैन।": ["यह ब्राउज़र स्थान सेवा का समर्थन नहीं करता।", "This browser does not support geolocation.", "अयं ब्राउजरः स्थानसेवां न समर्थयति।"],
    "तपाईंको स्थान अनुमति पर्खँदैछ…": ["आपकी स्थान अनुमति की प्रतीक्षा है…", "Waiting for location permission…", "स्थानानुमतिं प्रतीक्षते…"],
    "स्थान खोज्दै...": ["स्थान खोजा जा रहा है...", "Searching location...", "स्थानम् अन्विष्यते..."],
    "स्थान भेटिएन। अर्को नाम प्रयास गर्नुहोस्।": ["स्थान नहीं मिला। दूसरा नाम आज़माएँ।", "Location not found. Try another name.", "स्थानं न प्राप्तम्। अन्यं नाम प्रयतन्ताम्।"],
    "पञ्चाङ्ग गणना गर्न सकिएन।": ["पंचांग की गणना नहीं हो सकी।", "Unable to calculate Panchanga.", "पञ्चाङ्गगणना कर्तुं न शक्यते।"],
    "सर्भरमा समस्या आयो।": ["सर्वर में समस्या हुई।", "A server error occurred.", "सेवकदोषः उत्पन्नः।"],
    "आजको विक्रम संवत् मिति प्राप्त भएन।": ["आज की विक्रम संवत तिथि प्राप्त नहीं हुई।", "Could not retrieve today's Bikram Sambat date.", "अद्यतनं विक्रमसंवत्-दिनाङ्कं प्राप्तुं न शक्यते।"],
    "आजको नेपाली मिति प्राप्त भएन।": ["आज की नेपाली तिथि प्राप्त नहीं हुई।", "Could not retrieve today's Nepali date.", "अद्यतननेपालीतिथिं प्राप्तुं न शक्यते।"],
    "जन्मदिनको सूर्योदय पञ्चाङ्ग निकालिँदैछ...": ["जन्मदिन का सूर्योदय पंचांग निकाला जा रहा है...", "Loading the birth-date sunrise Panchanga...", "जन्मदिवसस्य सूर्योदयपञ्चाङ्गं गणयति..."],
    "पञ्चाङ्ग उपलब्ध भएन।": ["पंचांग उपलब्ध नहीं हुआ।", "Panchanga is unavailable.", "पञ्चाङ्गं नोपलभ्यते।"],
    "सूर्योदय पञ्चाङ्ग निकाल्न सकिएन": ["सूर्योदय पंचांग नहीं निकाला जा सका", "Unable to calculate sunrise Panchanga", "सूर्योदयपञ्चाङ्गं गणयितुं न शक्यते"],
  "नेपाली ज्योतिष, जन्मकुण्डली, ग्रहस्थिति, दशा र अष्टकवर्ग गणना।": ["नेपाली ज्योतिष, जन्मकुंडली, ग्रह स्थिति, दशा और अष्टकवर्ग गणना।", "Nepali Jyotish: birth charts, planetary positions, dashas and Ashtakavarga.", "नेपालीज्योतिषम्, जन्मकुण्डली, ग्रहस्थितिः, दशाः अष्टकवर्गगणना च।"],
  "नक्षत्र पाद": ["नक्षत्र चरण", "Nakshatra Pada", "नक्षत्रपादः"],
  "नक्षत्र चरण": ["नक्षत्र चरण", "Nakshatra Pada", "नक्षत्रपादः"],
  "स्थान खोज्न सकिएन।": ["स्थान नहीं खोजा जा सका।", "Could not find the location.", "स्थानं अन्वेष्टुं न शक्यते।"],
  "दृष्टि पर्ने राशि": ["दृष्टि की राशि", "Aspected Sign", "दृष्टिगोचरा राशिः"],
  "राशिको तत्व / स्वभाव": ["राशि का तत्व / स्वभाव", "Sign Element / Modality", "राशेः तत्त्वं स्वभावश्च"],
  "पराशरी ग्रह दृष्टि": ["पाराशरी ग्रह दृष्टि", "Parashari Planetary Aspects", "पाराशरीग्रहदृष्टिः"],
  "ग्रह युति तथा अंश दूरी": ["ग्रह युति और अंशीय दूरी", "Planetary Conjunctions and Angular Separation", "ग्रहयुतयः अंशान्तरं च"],
  "एउटै राशिमा": ["एक ही राशि में", "In the same sign", "एकस्मिन् राशौ"],
  "फरक राशिमा": ["अलग-अलग राशियों में", "In different signs", "भिन्नराशिषु"],
  "प्रदर्शन सीमाभित्र": ["प्रदर्शन सीमा के भीतर", "Within the display limit", "प्रदर्शनसीमायाम्"],
  "एउटै राशि भएकाले समावेश": ["एक ही राशि में होने के कारण शामिल", "Included because both are in the same sign", "एकस्मिन् राशौ स्थितत्वात् समाविष्टम्"],
  "Orb सीमा प्रदर्शनका लागि मात्र हो; यसलाई सार्वभौमिक युति नियम वा बलको वर्गीकरण मानिएको छैन।": ["Orb सीमा केवल प्रदर्शन के लिए है; इसे सार्वभौमिक युति नियम या बल का वर्गीकरण नहीं माना गया है।", "The orb limit is for display only; it is not a universal conjunction rule or a strength classification.", "अंशान्तरसीमा केवलं प्रदर्शनार्थम्; सा सार्वत्रिकयुतिनियमः अथवा बलवर्गीकरणं नास्ति।"],
  "मांगलिक दोष": ["मांगलिक दोष", "Manglik Dosha", "माङ्गलिकदोषः"],
  "गजकेसरी योग": ["गजकेसरी योग", "Gajakesari Yoga", "गजकेसरीयोगः"],
  "कालसर्प दोष": ["कालसर्प दोष", "Kaal Sarpa Dosha", "कालसर्पदोषः"],
  "पितृ दोष": ["पितृ दोष", "Pitru Dosha", "पितृदोषः"],
  "उपस्थित": ["उपस्थित", "Present", "विद्यमानः"],
  "उपस्थित छैन": ["उपस्थित नहीं है", "Not present", "न विद्यमानः"],
  "योग–दोषको विवरण उपलब्ध छैन।": ["योग-दोष का विवरण उपलब्ध नहीं है।", "Yoga and dosha details are unavailable.", "योगदोषविवरणं नोपलभ्यते।"],
  "अवधि उपलब्ध छैन।": ["अवधि उपलब्ध नहीं है।", "Duration is unavailable.", "अवधिः नोपलभ्यते।"],
  "दशाको नतिजा उपलब्ध भएन।": ["दशा का परिणाम उपलब्ध नहीं हुआ।", "Dasha results are unavailable.", "दशाफलं नोपलब्धम्।"],
  "महादशा विवरण उपलब्ध भएन।": ["महादशा का विवरण उपलब्ध नहीं हुआ।", "Mahadasha details are unavailable.", "महादशाविवरणं नोपलब्धम्।"],
  "विम्शोत्तरी दशा गणना हुँदैछ...": ["विंशोत्तरी दशा की गणना हो रही है...", "Calculating Vimshottari Dasha...", "विंशोत्तरीदशागणना प्रचलति..."],
  "दशा गणना असफल भयो।": ["दशा की गणना विफल हुई।", "Dasha calculation failed.", "दशागणना विफला अभवत्।"],
  "दशा गणना गर्न समस्या भयो: ": ["दशा की गणना में समस्या हुई: ", "Error calculating Dasha: ", "दशागणनायां समस्या जाता: "],
  "विवरण उपलब्ध छैन।": ["विवरण उपलब्ध नहीं है।", "Details are unavailable.", "विवरणं नोपलभ्यते।"],
  "शोधन पिण्डको विवरण उपलब्ध छैन।": ["शोधन पिंड का विवरण उपलब्ध नहीं है।", "Shodhya Pinda details are unavailable.", "शोध्यपिण्डविवरणं नोपलभ्यते।"],
  "शोधन पिण्डको गणना परिणाम उपलब्ध छैन।": ["शोधन पिंड की गणना का परिणाम उपलब्ध नहीं है।", "Shodhya Pinda calculation results are unavailable.", "शोध्यपिण्डगणनापरिणामः नोपलभ्यते।"],
  "त्रिकोण शोधनको विवरण उपलब्ध छैन।": ["त्रिकोण शोधन का विवरण उपलब्ध नहीं है।", "Trikona Shodhana details are unavailable.", "त्रिकोणशोधनविवरणं नोपलभ्यते।"],
  "एकाधिपत्य शोधनपछिको BAV": ["एकाधिपत्य शोधन के बाद का BAV", "BAV after Ekadhipatya Shodhana", "एकाधिपत्यशोधनानन्तरं BAV"],
  "एकाधिपत्य शोधनपछिको SAV": ["एकाधिपत्य शोधन के बाद का SAV", "SAV after Ekadhipatya Shodhana", "एकाधिपत्यशोधनानन्तरं SAV"],
  "एकाधिपत्य शोधनको विवरण उपलब्ध छैन।": ["एकाधिपत्य शोधन का विवरण उपलब्ध नहीं है।", "Ekadhipatya Shodhana details are unavailable.", "एकाधिपत्यशोधनविवरणं नोपलभ्यते।"],
  "अष्टकवर्ग गणना असफल भयो।": ["अष्टकवर्ग की गणना विफल हुई।", "Ashtakavarga calculation failed.", "अष्टकवर्गगणना विफला अभवत्।"],
  "अष्टकवर्ग गणना गर्न समस्या भयो: ": ["अष्टकवर्ग की गणना में समस्या हुई: ", "Error calculating Ashtakavarga: ", "अष्टकवर्गगणनायां समस्या जाता: "],
  };

  const TITHI = {
    "प्रतिपदा": ["प्रतिपदा", "Pratipada", "प्रतिपदा"],
    "द्वितीया": ["द्वितीया", "Dvitiya", "द्वितीया"],
    "तृतीया": ["तृतीया", "Tritiya", "तृतीया"],
    "चतुर्थी": ["चतुर्थी", "Chaturthi", "चतुर्थी"],
    "पञ्चमी": ["पंचमी", "Panchami", "पञ्चमी"],
    "षष्ठी": ["षष्ठी", "Shashthi", "षष्ठी"],
    "सप्तमी": ["सप्तमी", "Saptami", "सप्तमी"],
    "अष्टमी": ["अष्टमी", "Ashtami", "अष्टमी"],
    "नवमी": ["नवमी", "Navami", "नवमी"],
    "दशमी": ["दशमी", "Dashami", "दशमी"],
    "एकादशी": ["एकादशी", "Ekadashi", "एकादशी"],
    "द्वादशी": ["द्वादशी", "Dwadashi", "द्वादशी"],
    "त्रयोदशी": ["त्रयोदशी", "Trayodashi", "त्रयोदशी"],
    "चतुर्दशी": ["चतुर्दशी", "Chaturdashi", "चतुर्दशी"],
    "पूर्णिमा": ["पूर्णिमा", "Purnima", "पूर्णिमा"],
    "औंसी": ["अमावस्या", "Amavasya", "अमावस्या"],
    "अमावस्या": ["अमावस्या", "Amavasya", "अमावस्या"]
  };

  const NAKSHATRA = {
    "अश्विनी": ["अश्विनी", "Ashwini", "अश्विनी"],
    "भरणी": ["भरणी", "Bharani", "भरणी"],
    "कृत्तिका": ["कृत्तिका", "Krittika", "कृत्तिका"],
    "रोहिणी": ["रोहिणी", "Rohini", "रोहिणी"],
    "मृगशिरा": ["मृगशिरा", "Mrigashira", "मृगशिरा"],
    "आर्द्रा": ["आर्द्रा", "Ardra", "आर्द्रा"],
    "पुनर्वसु": ["पुनर्वसु", "Punarvasu", "पुनर्वसुः"],
    "पुष्य": ["पुष्य", "Pushya", "पुष्यः"],
    "आश्लेषा": ["आश्लेषा", "Ashlesha", "आश्लेषा"],
    "मघा": ["मघा", "Magha", "मघा"],
    "पूर्वाफाल्गुनी": ["पूर्वाफाल्गुनी", "Purva Phalguni", "पूर्वाफाल्गुनी"],
    "उत्तराफाल्गुनी": ["उत्तराफाल्गुनी", "Uttara Phalguni", "उत्तराफाल्गुनी"],
    "हस्त": ["हस्त", "Hasta", "हस्तः"],
    "चित्रा": ["चित्रा", "Chitra", "चित्रा"],
    "स्वाती": ["स्वाती", "Swati", "स्वाती"],
    "विशाखा": ["विशाखा", "Vishakha", "विशाखा"],
    "अनुराधा": ["अनुराधा", "Anuradha", "अनुराधा"],
    "ज्येष्ठा": ["ज्येष्ठा", "Jyeshtha", "ज्येष्ठा"],
    "मूल": ["मूल", "Mula", "मूलम्"],
    "पूर्वाषाढा": ["पूर्वाषाढ़ा", "Purva Ashadha", "पूर्वाषाढा"],
    "उत्तराषाढा": ["उत्तराषाढ़ा", "Uttara Ashadha", "उत्तराषाढा"],
    "श्रवण": ["श्रवण", "Shravana", "श्रवणम्"],
    "धनिष्ठा": ["धनिष्ठा", "Dhanishta", "धनिष्ठा"],
    "शतभिषा": ["शतभिषा", "Shatabhisha", "शतभिषा"],
    "पूर्वाभाद्रपदा": ["पूर्वाभाद्रपदा", "Purva Bhadrapada", "पूर्वाभाद्रपदा"],
    "उत्तराभाद्रपदा": ["उत्तराभाद्रपदा", "Uttara Bhadrapada", "उत्तराभाद्रपदा"],
    "रेवती": ["रेवती", "Revati", "रेवती"]
  };

  const YOGA = {
    "विष्कम्भ": ["विष्कम्भ", "Vishkambha", "विष्कम्भ"],
    "प्रीति": ["प्रीति", "Priti", "प्रीति"],
    "आयुष्मान": ["आयुष्मान", "Ayushman", "आयुष्मान"],
    "सौभाग्य": ["सौभाग्य", "Saubhagya", "सौभाग्य"],
    "शोभन": ["शोभन", "Shobhana", "शोभन"],
    "अतिगण्ड": ["अतिगण्ड", "Atiganda", "अतिगण्ड"],
    "सुकर्मा": ["सुकर्मा", "Sukarma", "सुकर्मा"],
    "धृति": ["धृति", "Dhriti", "धृति"],
    "शूल": ["शूल", "Shula", "शूल"],
    "गण्ड": ["गण्ड", "Ganda", "गण्ड"],
    "वृद्धि": ["वृद्धि", "Vriddhi", "वृद्धि"],
    "ध्रुव": ["ध्रुव", "Dhruva", "ध्रुव"],
    "व्याघात": ["व्याघात", "Vyaghata", "व्याघात"],
    "हर्षण": ["हर्षण", "Harshana", "हर्षण"],
    "वज्र": ["वज्र", "Vajra", "वज्र"],
    "सिद्धि": ["सिद्धि", "Siddhi", "सिद्धि"],
    "व्यतीपात": ["व्यतीपात", "Vyatipata", "व्यतीपात"],
    "वरीयान": ["वरीयान", "Variyana", "वरीयान"],
    "परिघ": ["परिघ", "Parigha", "परिघ"],
    "शिव": ["शिव", "Shiva", "शिव"],
    "सिद्ध": ["सिद्ध", "Siddha", "सिद्ध"],
    "साध्य": ["साध्य", "Sadhya", "साध्य"],
    "शुभ": ["शुभ", "Shubha", "शुभ"],
    "शुक्ल": ["शुक्ल", "Shukla", "शुक्ल"],
    "ब्रह्म": ["ब्रह्म", "Brahma", "ब्रह्म"],
    "इन्द्र": ["इन्द्र", "Indra", "इन्द्र"],
    "वैधृति": ["वैधृति", "Vaidhriti", "वैधृति"]
  };

  const KARANA = {
    "किंस्तुघ्न": ["किंस्तुघ्न", "Kimstughna", "किंस्तुघ्न"],
    "बव": ["बव", "Bava", "बव"],
    "बालव": ["बालव", "Balava", "बालव"],
    "कौलव": ["कौलव", "Kaulava", "कौलव"],
    "तैतिल": ["तैतिल", "Taitila", "तैतिल"],
    "गर": ["गर", "Gara", "गर"],
    "वणिज": ["वणिज", "Vanija", "वणिज"],
    "विष्टि": ["विष्टि", "Vishti", "विष्टि"],
    "शकुनि": ["शकुनि", "Shakuni", "शकुनि"],
    "चतुष्पद": ["चतुष्पद", "Chatushpada", "चतुष्पद"],
    "नाग": ["नाग", "Naga", "नाग"]
  };

  const WEEKDAYS = {
    "आइतबार": ["रविवार", "Sunday", "रविवासरः"],
    "सोमबार": ["सोमवार", "Monday", "सोमवासरः"],
    "मङ्गलबार": ["मंगलवार", "Tuesday", "मङ्गलवासरः"],
    "मंगलबार": ["मंगलवार", "Tuesday", "मङ्गलवासरः"],
    "बुधबार": ["बुधवार", "Wednesday", "बुधवासरः"],
    "बिहीबार": ["गुरुवार", "Thursday", "गुरुवासरः"],
    "शुक्रबार": ["शुक्रवार", "Friday", "शुक्रवासरः"],
    "शनिबार": ["शनिवार", "Saturday", "शनिवासरः"]
  };

  function valid(code) {
    return LANGUAGES.some(([id]) => id === code);
  }

  function get() {
    try {
      const saved = localStorage.getItem(KEY);
      if (valid(saved)) return saved;
      const old = localStorage.getItem(OLD_KEYS[1])
        || localStorage.getItem(OLD_KEYS[0]);
      return valid(old) ? old : "ne";
    } catch (_) {
      return "ne";
    }
  }

  let current = get();
  let busy = false;

  // सबै मोड्युलका अतिरिक्त शब्दकोश।
  const registeredDictionaries = new Map();

  function registerDictionary(name, dictionary) {
    if (!name || !dictionary || typeof dictionary !== "object") return;
    registeredDictionaries.set(name, dictionary);
  }

  function digits(value, language = current) {
    const devanagari = "०१२३४५६७८९";
    const english = "0123456789";
    const useDevanagari = language !== "en";

    return String(value ?? "").replace(/[0-9०-९]/g, digit => {
      const number = digit >= "०" && digit <= "९"
        ? devanagari.indexOf(digit)
        : english.indexOf(digit);

      return useDevanagari ? devanagari[number] : english[number];
    });
  }

  function pick(ne, hi, en, sa, language = current) {
    return ({ ne, hi, en, sa })[language] ?? ne;
  }

  function translate(value, language = current) {
    const text = String(value ?? "");

    if (language === "ne") return text;

    const index = { hi: 0, en: 1, sa: 2 }[language];
    if (index === undefined) return text;

    const dictionaries = [
      WORDS, TITHI, NAKSHATRA, YOGA, KARANA, WEEKDAYS,
      ...registeredDictionaries.values()
    ];

    const translations = new Map();

    dictionaries.forEach(dict => {
      Object.entries(dict).forEach(([source, values]) => {
        const replacement = values[index];
        if (source && replacement !== undefined) {
          translations.set(source, replacement);
        }
      });
    });

    const sources = [...translations.keys()]
      .sort((a, b) => b.length - a.length);

    if (!sources.length) return text;

    const escapeRegex = value =>
      value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

    // देवनागरी वा अन्य Unicode शब्दको बीचमा प्रतिस्थापन नगर्ने।
    // उदाहरण: "द्वारा" भित्रको "वार" लाई बदल्नु हुँदैन।
    // स्रोतको पहिलो/अन्तिम अक्षर शब्द-अक्षर भए मात्र त्यही छेउमा
    // Unicode शब्द-सीमा लागू गर्ने। खाली ठाउँमा अन्त्य हुने पूरा
    // वाक्यांश (जस्तै "स्थान चयन भयो: ") पनि अनुवाद हुनुपर्छ।
    const alternatives = sources.map(source => {
      const leftBoundary = /^[\p{L}\p{M}\p{N}]/u.test(source)
        ? "(?<![\\p{L}\\p{M}\\p{N}])"
        : "";
      const rightBoundary = /[\p{L}\p{M}\p{N}]$/u.test(source)
        ? "(?![\\p{L}\\p{M}\\p{N}])"
        : "";
      return leftBoundary + escapeRegex(source) + rightBoundary;
    });

    const pattern = new RegExp(alternatives.join("|"), "gu");

    // मूल पाठमा एकपटक मात्र प्रतिस्थापन हुन्छ।
    // शब्दको बीचमा प्रतिस्थापन हुँदैन र पूरा वाक्यांश पनि अनुवाद हुन्छ।
    return text.replace(pattern, match => translations.get(match));
  }

  function set(language) {
    if (!valid(language) || busy) return;
    busy = true;
    current = language;

    try {
      localStorage.setItem(KEY, language);
      OLD_KEYS.forEach(key => localStorage.setItem(key, language));
    } catch (_) {}

    document.documentElement.lang = language;
    translatePageStatic();

    document.querySelectorAll(SELECTORS).forEach(select => {
      if (select.value !== language) {
        select.value = language;
      }
    });

    document.dispatchEvent(new CustomEvent("jyotishLanguageChanged", {
      detail: { language, type: "shared" }
    }));

    busy = false;
  }

  function createSelector() {
    if (document.querySelector(SELECTORS)) return;

    const wrapper = document.createElement("div");
    wrapper.className = "shared-language-settings";
    wrapper.style.cssText =
      "display:flex;justify-content:flex-end;align-items:center;gap:8px;padding:8px 12px";

    const label = document.createElement("label");
    label.htmlFor = "sharedLanguage";
    label.textContent = "भाषा";

    const select = document.createElement("select");
    select.id = "sharedLanguage";
    select.setAttribute("aria-label", "भाषा चयन");

    LANGUAGES.forEach(([code, name]) => {
      const option = document.createElement("option");
      option.value = code;
      option.textContent = name;
      select.appendChild(option);
    });

    wrapper.append(label, select);
    const header = document.querySelector("header");
    if (header) header.appendChild(wrapper);
    else document.body.insertBefore(wrapper, document.body.firstChild);
  }

  function initialize() {
    createSelector();

    document.querySelectorAll(SELECTORS).forEach(select => {
      select.value = current;
      select.addEventListener("change", () => set(select.value));
    });

    document.documentElement.lang = current;
    translatePageStatic();
    try {
      localStorage.setItem(KEY, current);
      OLD_KEYS.forEach(key => localStorage.setItem(key, current));
    } catch (_) {}
  }


  const pageOriginalText = new WeakMap();
  const pageOriginalAttributes = new WeakMap();
  let pageOriginalTitle = null;

  function translatePageStatic() {
    const isDaily = !!document.getElementById("dailyPanchangaForm");
    const isMatching = !!document.getElementById("matchForm");
    if (!isDaily && !isMatching) return;

    if (pageOriginalTitle === null) {
      pageOriginalTitle = document.title;
    }

    const walker = document.createTreeWalker(
      document.body,
      NodeFilter.SHOW_TEXT,
      {
        acceptNode(node) {
          if (node.parentElement?.closest("script, style, noscript, textarea, code, pre")) {
            return NodeFilter.FILTER_REJECT;
          }
          return NodeFilter.FILTER_ACCEPT;
        }
      }
    );

    while (walker.nextNode()) {
      const node = walker.currentNode;
      const original = pageOriginalText.has(node)
        ? pageOriginalText.get(node)
        : node.nodeValue;

      if (!pageOriginalText.has(node)) {
        pageOriginalText.set(node, original);
      }

      const trimmed = original.trim();
      if (!trimmed) continue;

      const translated = digits(translate(trimmed, current), current);
      const leading = original.match(/^\s*/)?.[0] || "";
      const trailing = original.match(/\s*$/)?.[0] || "";
      node.nodeValue = leading + translated + trailing;
    }

    document.querySelectorAll("[placeholder], [title], [aria-label]").forEach(element => {
      let originals = pageOriginalAttributes.get(element);
      if (!originals) {
        originals = {};
        pageOriginalAttributes.set(element, originals);
      }

      ["placeholder", "title", "aria-label"].forEach(attribute => {
        if (!element.hasAttribute(attribute)) return;
        if (!(attribute in originals)) {
          originals[attribute] = element.getAttribute(attribute);
        }
        element.setAttribute(
          attribute,
          digits(translate(originals[attribute], current), current)
        );
      });
    });

    document.title = digits(
      translate(pageOriginalTitle, current),
      current
    );
  }

  window.JyotishLanguage = {
    get,
    set,
    translate,
    digits,
    pick,
    registerDictionary,
    languages: LANGUAGES,
    locale: () => ({ ne: "ne-NP", hi: "hi-IN", en: "en-GB", sa: "sa-IN" }[current] || "ne-NP")
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initialize, { once: true });
  } else {
    initialize();
  }

  window.addEventListener("storage", event => {
    if (event.key === KEY && valid(event.newValue)) set(event.newValue);
  });
})();
