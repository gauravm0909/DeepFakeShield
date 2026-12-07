from typing import Dict, Any, List

def generate_bilingual_explanations(
    label: str,
    risk_score: int,
    video_res: Dict[str, Any],
    audio_res: Dict[str, Any],
    lipsync_res: Dict[str, Any],
    is_pure_audio: bool = False
) -> Dict[str, Any]:
    """
    Generates bilingual (English and Hindi) plain-language explanations,
    templated reasons, and cyber safety advisory.
    """
    video_score = video_res.get("video_score", 0.0)
    audio_score = audio_res.get("audio_score", 0.0)
    has_audio = audio_res.get("has_audio", False)
    lipsync_score = lipsync_res.get("lipsync_score", 0.0)
    lipsync_app = lipsync_res.get("applicable", False)

    reasons_en: List[str] = []
    reasons_hi: List[str] = []

    if is_pure_audio:
        if audio_score >= 65:
            reasons_en.append("Acoustic anomalies detected: unnatural pitch transitions and robotic frequency artifacts.")
            reasons_hi.append("ध्वनि में असामान्यताएं मिलीं: अप्राकृतिक पिच बदलाव और रोबोटिक फ़्रीक्वेंसी निशान।")
            reasons_en.append("Voice pattern closely matches synthetic text-to-speech / voice clone profiles.")
            reasons_hi.append("आवाज़ का पैटर्न AI वॉइस क्लोनिंग या टेक्स्ट-टू-स्पीच सॉफ़्टवेयर से मेल खाता है।")
        elif audio_score >= 35:
            reasons_en.append("Inconsistent audio background noise and subtle speech compression artifacts detected.")
            reasons_hi.append("ऑडियो में असामान्य बैकग्राउंड शोर और हल्की वॉयस कम्प्रेशन विकृति पाई गई।")
            reasons_en.append("Speech modulation appears partially altered or enhanced.")
            reasons_hi.append("आवाज़ का प्रवाह आंशिक रूप से संशोधित या कृत्रिम प्रतीत होता है।")
        else:
            reasons_en.append("Natural breathing pauses, acoustic resonance, and authentic human harmonics present.")
            reasons_hi.append("प्राकृतिक सांस लेने के ठहराव, ध्वनि गूंज और असली मानवीय स्वर के लक्षण मौजूद हैं।")
            reasons_en.append("No synthetic speech generation signatures detected.")
            reasons_hi.append("कोई भी कृत्रिम या AI वॉइस क्लोनिंग के संकेत नहीं मिले।")
    else:
        # Video explanations
        if video_score >= 60:
            reasons_en.append("Facial texture inconsistency and synthetic boundary blending artifacts detected around facial contours.")
            reasons_hi.append("चेहरे की त्वचा की बनावट में असंगति और किनारों पर सिंथेटिक ब्लेंडिंग के निशान मिले।")
        elif video_score >= 35:
            reasons_en.append("Minor facial warping or compression blur detected around the eyes and jawline.")
            reasons_hi.append("आंखों और जबड़े के आसपास हल्का विकृत रूप या कम्प्रेशन धुंधलापन देखा गया।")
        else:
            reasons_en.append("Natural facial lighting, authentic micro-expressions, and coherent facial boundary textures.")
            reasons_hi.append("चेहरे पर स्वाभाविक रोशनी, असली सूक्ष्म भाव और प्राकृतिक त्वचा संरचना मौजूद है।")

        # Audio explanations if audio present
        if has_audio:
            if audio_score >= 60:
                reasons_en.append("Synthetic voice signatures detected: artificial spectral envelope and lack of natural vocal tract resonance.")
                reasons_hi.append("सिंथेटिक आवाज़ के संकेत: कृत्रिम स्पेक्ट्रल पैटर्न और प्राकृतिक वोकल कॉर्ड गूंज की कमी।")
            elif audio_score >= 35:
                reasons_en.append("Voice dynamics show subtle synthetic cadence variations.")
                reasons_hi.append("आवाज़ की गति में हल्के कृत्रिम बदलाव देखे गए।")
            else:
                reasons_en.append("Speech audio exhibits authentic human acoustic resonance.")
                reasons_hi.append("ऑडियो में वास्तविक मानवीय ध्वनि और प्राकृतिक स्वर मौजूद हैं।")

        # Lip sync explanations
        if lipsync_app:
            if lipsync_score >= 60:
                reasons_en.append("Lip movement does not match speech phonemes, showing audiovisual temporal desynchronization.")
                reasons_hi.append("होंठों की गति बोले जा रहे शब्दों से मेल नहीं खा रही है (ऑडियो-वीडियो तालमेल का अभाव)।")
            elif lipsync_score >= 40:
                reasons_en.append("Slight timing delay between mouth articulation and spoken syllables.")
                reasons_hi.append("होंठों के हिलने और आवाज के बीच हल्का समय अंतराल (देरी) दर्ज किया गया।")
            else:
                reasons_en.append("Consistent alignment between mouth opening and audio vocal energy.")
                reasons_hi.append("होंठों की हरकत और आवाज़ की तीव्रता में सही तालमेल पाया गया।")

    # Safety Advisory (Indian Cybercrime Advisory)
    safety_en = [
        "DO NOT send money, gift cards, OTPs, or cryptocurrency based on this media.",
        "Verify identity directly via a trusted, known phone number through a secondary channel.",
        "Report suspected fraud immediately at cybercrime.gov.in or dial the National Cyber Helpline 1930."
    ]

    safety_hi = [
        "इस वीडियो या ऑडियो के आधार पर कभी भी पैसे, यूपीआई, ओटीपी या गिफ्ट कार्ड न भेजें।",
        "व्यक्ति की पहचान की पुष्टि उनके पहले से सुरक्षित व्यक्तिगत नंबर पर कॉल करके करें।",
        "धोखाधड़ी की तुरंत शिकायत cybercrime.gov.in पर दर्ज करें या राष्ट्रीय हेल्पलाइन 1930 पर कॉल करें।"
    ]

    verdict_map = {
        "Likely Real": {
            "en_title": "Likely Real",
            "en_desc": "Media analysis shows natural patterns with no strong evidence of AI manipulation.",
            "hi_title": "संभवतः असली (प्रामाणिक)",
            "hi_desc": "विश्लेषण में स्वाभाविक विशेषताएं पाई गईं, AI हेरफेर का कोई पुख्ता प्रमाण नहीं मिला।"
        },
        "Suspicious": {
            "en_title": "Suspicious Media",
            "en_desc": "Unusual visual or acoustic anomalies detected. Exercise caution before trusting this content.",
            "hi_title": "संदिग्ध मीडिया (सावधानी बरतें)",
            "hi_desc": "असामान्य विजुअल या ऑडियो विसंगतियां पाई गईं। इस सामग्री पर विश्वास करने से पहले सावधानी बरतें।"
        },
        "Likely Fake": {
            "en_title": "Likely Fake (Deepfake)",
            "en_desc": "High probability of AI generation or deepfake manipulation detected across modalities.",
            "hi_title": "अत्यधिक संदिग्ध / डीपफेक (नकली)",
            "hi_desc": "इस मीडिया में AI द्वारा तैयार या हेरफेर (डीपफेक) किए जाने की अत्यधिक संभावना पाई गई है।"
        }
    }

    v_info = verdict_map.get(label, verdict_map["Suspicious"])

    return {
        "reasons": reasons_en[:3],
        "language_texts": {
            "en": {
                "verdict_title": v_info["en_title"],
                "verdict_desc": v_info["en_desc"],
                "reasons_label": "Why this verdict was reached:",
                "reasons": reasons_en[:3],
                "safety_label": "What to do (Safety Protocol):",
                "what_to_do": safety_en,
                "helpline_text": "National Cyber Crime Helpline: 1930 | Portal: cybercrime.gov.in"
            },
            "hi": {
                "verdict_title": v_info["hi_title"],
                "verdict_desc": v_info["hi_desc"],
                "reasons_label": "यह निर्णय क्यों दिया गया:",
                "reasons": reasons_hi[:3],
                "safety_label": "क्या करें (सुरक्षा निर्देश):",
                "what_to_do": safety_hi,
                "helpline_text": "राष्ट्रीय साइबर अपराध हेल्पलाइन: 1930 | पोर्टल: cybercrime.gov.in"
            }
        }
    }
