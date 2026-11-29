"""Reviewed scheme fields that need stronger source checks than search facets."""

VERIFIED_AGE_BOUNDS = {
    "klp": {"general": {"gte": 18}},
    "sms": {"general": {"gte": 18}},
    "rythu-bima": {"general": {"gte": 18, "lte": 59}},
    "farmer-insurance": {"general": {"gte": 18, "lte": 60}},
    "dalit-bandhu": {"sc": {"gte": 25, "lte": 50}},
    "kcr-nutrition-kit": {"female": {"gte": 18}},
    "mgs-tbocwwb": {"general": {"gte": 18}},
    "mgnrega": {"general": {"gte": 18}},
    "pmuy2": {"female": {"gte": 18}},
}

KALYANA_LAKSHMI_SOURCES = [
    "https://medak.telangana.gov.in/scheme/kalyana-lakshmi-shaadi-mubarak/",
    "https://www.wdsc.telangana.gov.in/PwD/GOs/GO.Ms.No.04%20PwD%20Kalyana%20Lashmi%20Pathakam.PDF",
    "https://www.des.telangana.gov.in/publications/Socio%20Economic%20Outlook-2024.pdf",
    "https://telanganaepass.cgg.gov.in/downloads/SCDD-RTIManual.pdf",
]

PMAY_U2_GUIDELINES = "https://pmay-urban.gov.in/uploads/guidelines/Operational-Guidelines-of-PMAY-U-2.pdf"
PMAY_U2_PAGE = "https://pmay-urban.gov.in/pmay-u-2.0-guidelines"
PMAY_U2_MANUAL_REVIEW = {
    "en": (
        "We cannot confirm PMAY-U 2.0 eligibility from this profile alone. The official "
        "rules also require urban residence, no pucca house anywhere in India, a qualifying "
        "household income, no government housing allotment in the previous 20 years, and "
        "vertical-specific checks. Confirm these details with the official survey or Urban "
        "Local Body before treating this as a match."
    ),
    "te": (
        "ఈ ప్రొఫైల్‌తో మాత్రమే PMAY-U 2.0 అర్హతను నిర్ధారించలేము. అధికారిక నిబంధనల ప్రకారం "
        "పట్టణ నివాసం, భారతదేశంలో ఎక్కడా పక్కా ఇల్లు లేకపోవడం, అర్హమైన కుటుంబ ఆదాయం, గత 20 "
        "సంవత్సరాల్లో ప్రభుత్వ గృహ కేటాయింపు లేకపోవడం, అలాగే ఎంచుకున్న విభాగానికి సంబంధించిన "
        "తనిఖీలు అవసరం. అర్హతగా పరిగణించే ముందు అధికారిక సర్వే లేదా పట్టణ స్థానిక సంస్థతో "
        "వివరాలు నిర్ధారించండి."
    ),
}

SCHEME_OVERRIDES = {
    "klp": {
        "benefits_en": (
            "One-time financial assistance of ₹1,00,116 for unmarried girls from "
            "SC/ST/BC/EBC and minority communities at marriage.\n"
            "One-time financial assistance of ₹1,25,145 is provided for eligible "
            "girls with disabilities, irrespective of caste, under the Rights of "
            "Persons with Disabilities Act, 2016.\n"
            "The assistance is available once per eligible beneficiary."
        ),
        "benefits_te": (
            "పెళ్లి సమయంలో ఎస్సీ/ఎస్టీ/బీసీ/ఈబీసీ మరియు మైనారిటీ వర్గాలకు చెందిన "
            "పెళ్లికాని బాలికలకు ఒకసారి ₹1,00,116 ఆర్థిక సహాయం అందుతుంది.\n"
            "వికలాంగుల హక్కుల చట్టం, 2016 ప్రకారం అర్హత కలిగిన వికలాంగ బాలికలకు "
            "కులభేదం లేకుండా ₹1,25,145 ఆర్థిక సహాయం అందుతుంది.\n"
            "ప్రతి అర్హ లబ్ధిదారునికి ఈ సహాయం ఒక్కసారి మాత్రమే అందుతుంది."
        ),
        "eligibility_en": [
            "The applicant should be an unmarried girl from the SC/ST/BC/EBC or minority community.",
            "The applicant should be a resident of Telangana.",
            "The bride must be at least 18 years old at the time of marriage; no upper age limit is stated in the cited Telangana guidance.",
            "The marriage should be on or after October 2, 2014.",
            "Annual parental income limits: SC/ST/minority families up to ₹2,00,000; BC/EBC families up to ₹2,00,000 in urban areas and ₹1,50,000 in rural areas.",
            "Enhanced assistance is available for eligible girls with disabilities under Section 24(1) of the Rights of Persons with Disabilities Act, 2016.",
        ],
        "eligibility_te": [
            "దరఖాస్తుదారు ఎస్సీ/ఎస్టీ/బీసీ/ఈబీసీ లేదా మైనారిటీ వర్గానికి చెందిన పెళ్లికాని అమ్మాయి అయి ఉండాలి.",
            "దరఖాస్తుదారు తెలంగాణ నివాసి అయి ఉండాలి.",
            "వివాహ సమయానికి వధువు కనీసం 18 సంవత్సరాలు నిండి ఉండాలి; సూచించిన తెలంగాణ మార్గదర్శకాల్లో గరిష్ఠ వయోపరిమితి పేర్కొనబడలేదు.",
            "వివాహం అక్టోబర్ 2, 2014న లేదా ఆ తర్వాత జరగాలి.",
            "తల్లిదండ్రుల వార్షిక ఆదాయ పరిమితి: ఎస్సీ/ఎస్టీ/మైనారిటీ కుటుంబాలకు ₹2,00,000 వరకు; బీసీ/ఈబీసీ కుటుంబాలకు పట్టణాల్లో ₹2,00,000 వరకు, గ్రామీణ ప్రాంతాల్లో ₹1,50,000 వరకు.",
            "వికలాంగుల హక్కుల చట్టం, 2016లోని సెక్షన్ 24(1) ప్రకారం అర్హత కలిగిన వికలాంగ బాలికలకు పెంచిన ఆర్థిక సహాయం అందుతుంది.",
        ],
        "official_sources": KALYANA_LAKSHMI_SOURCES,
        "data_source": "myScheme public API (API Setu), cross-checked against Government of Telangana guidance",
    },
    "pmay-u": {
        "name_en": "Pradhan Mantri Awas Yojana – Urban 2.0",
        "name_te": "ప్రధాన మంత్రి ఆవాస్ యోజన – అర్బన్ 2.0",
        "short_title": "PMAY-U 2.0",
        "source_url": PMAY_U2_PAGE,
        "official_sources": [PMAY_U2_PAGE, PMAY_U2_GUIDELINES],
        "data_source": "Ministry of Housing and Urban Affairs, PMAY-U 2.0 Operational Guidelines",
        "benefits_en": (
            "PMAY-U 2.0 provides central assistance to eligible urban households "
            "to construct, purchase or rent affordable housing through four verticals: "
            "Beneficiary Led Construction (BLC), Affordable Housing in Partnership "
            "(AHP), Affordable Rental Housing (ARH), and Interest Subsidy Scheme (ISS). "
            "Eligibility and assistance depend on the selected vertical and State/UT implementation."
        ),
        "benefits_te": (
            "PMAY-U 2.0 ద్వారా అర్హులైన పట్టణ కుటుంబాలకు ఇల్లు నిర్మించడానికి, కొనడానికి "
            "లేదా అద్దెకు తీసుకోవడానికి కేంద్ర సహాయం అందుతుంది. ఈ పథకం BLC, AHP, ARH, "
            "ISS అనే నాలుగు విభాగాల ద్వారా అమలవుతుంది. అర్హత మరియు సహాయం ఎంచుకున్న "
            "విభాగం, రాష్ట్రం/కేంద్రపాలిత ప్రాంత అమలుపై ఆధారపడి ఉంటాయి."
        ),
        "eligibility_en": [
            "The beneficiary family consists of a husband, wife and unmarried sons and/or daughters.",
            "The family must live in an urban area and must not own a pucca (all-weather) house anywhere in India.",
            "Annual household income categories: EWS up to ₹3,00,000; LIG from ₹3,00,000 up to ₹6,00,000; MIG from ₹6,00,000 up to ₹9,00,000. States/UTs may redefine the EWS limit with Ministry approval.",
            "A family is not eligible if it was allotted a house under a Central, State/UT or Local Self Government housing scheme during the previous 20 years.",
            "Vertical-specific criteria and final eligibility are verified by the State/UT and Urban Local Body.",
        ],
        "eligibility_te": [
            "లబ్ధిదారు కుటుంబంలో భర్త, భార్య, పెళ్లికాని కుమారులు మరియు/లేదా కుమార్తెలు ఉంటారు.",
            "కుటుంబం పట్టణ ప్రాంతంలో నివసించాలి; భారతదేశంలో ఎక్కడా పక్కా (అన్ని వాతావరణాల్లో నివసించగల) ఇల్లు సొంతంగా ఉండకూడదు.",
            "వార్షిక కుటుంబ ఆదాయ వర్గాలు: EWS ₹3,00,000 వరకు; LIG ₹3,00,000 నుంచి ₹6,00,000 వరకు; MIG ₹6,00,000 నుంచి ₹9,00,000 వరకు. మంత్రిత్వ శాఖ ఆమోదంతో రాష్ట్రాలు/కేంద్రపాలిత ప్రాంతాలు EWS పరిమితిని మార్చవచ్చు.",
            "గత 20 సంవత్సరాల్లో కేంద్ర, రాష్ట్ర/కేంద్రపాలిత ప్రాంత లేదా స్థానిక స్వపరిపాలన గృహ పథకం కింద ఇల్లు కేటాయించబడితే ఆ కుటుంబం అర్హత పొందదు.",
            "ఎంచుకున్న విభాగానికి సంబంధించిన అదనపు నిబంధనలు మరియు తుది అర్హతను రాష్ట్రం/కేంద్రపాలిత ప్రాంతం, పట్టణ స్థానిక సంస్థ ధృవీకరిస్తాయి.",
        ],
        "documents_en": [
            "The official survey asks for Aadhaar/Aadhaar Virtual ID, date of birth, household income/category, current housing status, residence details, family-member details and bank details.",
            "For Beneficiary Led Construction (BLC), valid ownership documents for the proposed land are required.",
            "Documents vary by vertical and are confirmed by the State/UT or Urban Local Body.",
        ],
        "documents_te": [
            "అధికారిక సర్వేలో ఆధార్/ఆధార్ వర్చువల్ ఐడి, జన్మతేది, కుటుంబ ఆదాయం/వర్గం, ప్రస్తుత గృహ స్థితి, నివాస చిరునామా, కుటుంబ సభ్యుల వివరాలు మరియు బ్యాంకు వివరాలు అడుగుతారు.",
            "లబ్ధిదారు ఆధారిత నిర్మాణం (BLC) కోసం ప్రతిపాదిత భూమిపై చెల్లుబాటు అయ్యే యాజమాన్య పత్రాలు అవసరం.",
            "పత్రాలు ఎంచుకున్న విభాగాన్ని బట్టి మారుతాయి; రాష్ట్రం/కేంద్రపాలిత ప్రాంతం లేదా పట్టణ స్థానిక సంస్థ నిర్ధారిస్తుంది.",
        ],
        "manual_review": PMAY_U2_MANUAL_REVIEW,
    },
}
