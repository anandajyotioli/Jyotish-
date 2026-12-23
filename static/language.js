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
  "गणना Swiss Ephemeris र लाहिरी अयनांशमा आधारित छ। स्थानीय क्षितिज/उचाइका कारण सूर्योदयको समय केही फरक हुन सक्छ।": ["गणना Swiss Ephemeris और लाहिड़ी अयनांश पर आधारित है। स्थानीय क्षितिज/ऊँचाई के कारण सूर्योदय के समय में थोड़ा अंतर हो सकता है।", "Calculations use Swiss Ephemeris and Lahiri ayanamsa. Sunrise may vary slightly due to the local horizon and elevation.", "गणना Swiss Ephemeris तथा लाहिरी अयनांशे आधारिताः। स्थानीयक्षितिजस्य उन्नतेः च कारणात् सूर्योदयसमये किञ्चित् भेदः सम्भवति।"],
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
  "यस स्थानको Coordinates वा टाइमजोन उपलब्ध छैन। अर्को परिणाम चयन गर्नुहोस्।": ["इस स्थान के निर्देशांक या समय क्षेत्र उपलब्ध नहीं हैं। कोई दूसरा परिणाम चुनें।", "Coordinates or time zone are unavailable for this location. Select another result.", "अस्य स्थानस्य निर्देशाङ्काः कालक्षेत्रं वा अनुपलब्धम्। अन्यं परिणामं चिनुत।"],
  "स्थान चयन भयो: ": ["स्थान चुना गया: ", "Location selected: ", "स्थानं चयनितम्: "],
  " | टाइमजोन: ": [" | समय क्षेत्र: ", " | Time zone: ", " | कालक्षेत्रम्: "],
  "जन्म मिति, जन्म समय र जन्मस्थान सबै भर्नुहोस्।": ["जन्मतिथि, जन्मसमय और जन्मस्थान सभी भरें।", "Enter the birth date, birth time and birthplace.", "जन्मतिथिं जन्मसमयं जन्मस्थानं च सर्वाणि पूरयन्तु।"],
  " को जन्मस्थान सूचीबाट चयन गर्नुहोस्।": [" का जन्मस्थान सूची से चुनें।", "'s birthplace must be selected from the list.", "स्य जन्मस्थानं सूचीतः चिनुत।"],
  "जन्मस्थानको अक्षांश वा देशान्तर सही छैन।": ["जन्मस्थान का अक्षांश या देशांतर सही नहीं है।", "The birthplace latitude or longitude is invalid.", "जन्मस्थानस्य अक्षांशः देशान्तरं वा अशुद्धम्।"],
  "जन्मस्थानको टाइमजोन उपलब्ध छैन।": ["जन्मस्थान का समय क्षेत्र उपलब्ध नहीं है।", "The birthplace time zone is unavailable.", "जन्मस्थानस्य कालक्षेत्रम् अनुपलब्धम्।"],
  "भाषा": ["भाषा", "Language", "भाषा"],
    "नेपाली ज्योतिष": ["नेपाली ज्योतिष", "Nepali Jyotish", "नेपाली ज्योतिषम्"],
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
    "स्थान भेटिएन। अर्को नाम प्रयास गर्नुहोस्।": ["स्थान नहीं मिला। दूसरा नाम आज़माएँ।", "Location not found. Try another name.", "स्थानं न प्राप्तम्। अन्यं नाम प्रयतन्ताम्।"]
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
    const pattern = new RegExp(
      `(^|[^\\p{L}\\p{M}\\p{N}])(${sources.map(escapeRegex).join("|")})(?=$|[^\\p{L}\\p{M}\\p{N}])`,
      "gu"
    );

    // मूल पाठमा एकपटक मात्र प्रतिस्थापन हुन्छ।
    // शब्दको सीमा सुरक्षित राखिन्छ।
    return text.replace(
      pattern,
      (match, prefix, source) => prefix + translations.get(source)
    );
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

      const translated = translate(trimmed, current);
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
          translate(originals[attribute], current)
        );
      });
    });

    document.title = translate(
      pageOriginalTitle,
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
