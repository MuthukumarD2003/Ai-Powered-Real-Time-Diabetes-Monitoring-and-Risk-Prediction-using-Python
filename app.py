from flask import Flask, render_template, request, jsonify
import random

app = Flask(__name__)

# ═══════════════════════════════════════════════════════════════
#  SUGAR LEVEL CLASSIFIER
# ═══════════════════════════════════════════════════════════════

def classify_sugar(level):
    """Classify the fasting blood sugar level."""
    if level < 70:
        return "low"          # Hypoglycemia
    elif 70 <= level <= 99:
        return "normal"       # Normal
    elif 100 <= level <= 125:
        return "prediabetes"  # Pre-diabetes
    elif 126 <= level <= 199:
        return "type2_mild"   # Type 2 - mild/moderate
    elif 200 <= level <= 299:
        return "type2_high"   # Type 2 - high
    else:
        return "type2_critical"  # Critical / very high

def sugar_label(category):
    labels = {
        "low":           ("🔵 Low Sugar (Hypoglycemia)",     "#2563eb", "#dbeafe"),
        "normal":        ("✅ Normal Blood Sugar",            "#16a34a", "#dcfce7"),
        "prediabetes":   ("⚠️ Pre-Diabetes Stage",           "#d97706", "#fef3c7"),
        "type2_mild":    ("🟠 Type 2 Diabetes - Moderate",   "#ea580c", "#ffedd5"),
        "type2_high":    ("🔴 Type 2 Diabetes - High",       "#dc2626", "#fee2e2"),
        "type2_critical":("🚨 Critical - Very High Sugar",   "#7c3aed", "#ede9fe"),
    }
    return labels.get(category, ("Unknown", "#000", "#fff"))

# ═══════════════════════════════════════════════════════════════
#  KNOWLEDGE BASE
# ═══════════════════════════════════════════════════════════════

KB = {

    # ── ALLOPATHY DRUGS ─────────────────────────────────────────
    "drugs": {
        "low": [],  # No drugs for low sugar
        "normal": [],
        "prediabetes": [
            {"name": "Metformin (Preventive)", "brand": "Glucophage", "dose": "500 mg twice daily with meals",
             "how": "Reduces liver glucose production and improves insulin sensitivity. Studies show it delays progression from pre-diabetes to Type 2 by up to 31%.",
             "side": "Mild nausea, stomach upset (fades in 2 weeks)", "note": "Combine with diet + exercise for best prevention results."},
        ],
        "type2_mild": [
            {"name": "Metformin", "brand": "Glucophage", "dose": "500–1500 mg/day with meals",
             "how": "First-line drug. Tells liver to stop overproducing glucose and makes cells more sensitive to insulin. Does NOT cause weight gain.",
             "side": "Nausea, diarrhea (usually temporary)", "note": "Take with food to reduce stomach issues."},
            {"name": "Glipizide", "brand": "Glucotrol", "dose": "5–10 mg before meals",
             "how": "Stimulates pancreas to release more insulin. Works only if your pancreas still has function.",
             "side": "Low blood sugar, weight gain", "note": "Do NOT skip meals after taking."},
            {"name": "Sitagliptin", "brand": "Januvia", "dose": "100 mg once daily",
             "how": "DPP-4 inhibitor — keeps GLP-1 hormone active longer, boosting insulin after meals and lowering glucagon (sugar-raising hormone).",
             "side": "Stuffy nose, sore throat", "note": "Does not cause weight gain. Very well tolerated."},
        ],
        "type2_high": [
            {"name": "Metformin", "brand": "Glucophage", "dose": "1000–2000 mg/day with meals",
             "how": "Reduces liver glucose production. First-line standard of care for Type 2 diabetes worldwide.",
             "side": "Nausea, diarrhea", "note": "Always take with food."},
            {"name": "Glimepiride", "brand": "Amaryl", "dose": "2–8 mg once daily with breakfast",
             "how": "Sulfonylurea — directly stimulates pancreas to produce more insulin. Works all day with one dose.",
             "side": "Hypoglycemia, weight gain", "note": "Take at same time every day."},
            {"name": "Empagliflozin", "brand": "Jardiance", "dose": "10–25 mg once daily morning",
             "how": "SGLT2 inhibitor — blocks kidneys from reabsorbing glucose, so excess sugar is flushed out in urine. Also protects heart.",
             "side": "UTI, yeast infections, dehydration", "note": "Drink plenty of water. Proven to reduce heart failure risk."},
            {"name": "Liraglutide", "brand": "Victoza", "dose": "0.6–1.8 mg injection daily",
             "how": "GLP-1 agonist — mimics the GLP-1 hormone to boost insulin, slow digestion, reduce appetite. Most patients also lose weight.",
             "side": "Nausea, vomiting (especially at start)", "note": "Excellent if you need to lose weight too."},
        ],
        "type2_critical": [
            {"name": "Insulin (Rapid-acting)", "brand": "NovoLog, Humalog", "dose": "As prescribed — before each meal",
             "how": "Directly provides insulin to control post-meal sugar spikes. Essential when oral medications are not enough.",
             "side": "Hypoglycemia, weight gain, injection site reactions", "note": "ALWAYS eat within 15 minutes of injection."},
            {"name": "Insulin (Long-acting)", "brand": "Lantus, Basaglar", "dose": "Once daily at same time",
             "how": "Provides steady background insulin over 24 hours to keep baseline sugar controlled all day and night.",
             "side": "Low blood sugar, weight gain", "note": "Do not mix with other insulins unless directed."},
            {"name": "Metformin + Insulin (Combo)", "brand": "Glucophage + Lantus", "dose": "As prescribed by doctor",
             "how": "Combined therapy — Metformin reduces liver glucose while insulin directly replaces the missing hormone. Most effective for very high sugar.",
             "side": "Hypoglycemia risk increases with combination", "note": "Monitor blood sugar closely when combining."},
            {"name": "Empagliflozin", "brand": "Jardiance", "dose": "10–25 mg once daily",
             "how": "SGLT2 inhibitor — removes excess glucose through urine. Especially important at high sugar levels to protect kidneys and heart.",
             "side": "UTI, yeast infection", "note": "Critical-level patients must see doctor immediately."},
        ],
    },

    # ── SIDDHA MEDICINES ─────────────────────────────────────────
    "siddha": {
        "low": [
            {"name": "Dry ginger + Jaggery", "tamil": "சுக்கு + வெல்லம்",
             "how": "Ginger stimulates digestion and glucose release. Jaggery provides natural quick sugar to raise low blood sugar safely.",
             "dose": "Small piece of jaggery + ginger tea immediately", "note": "For low sugar emergency — raises levels quickly."},
        ],
        "normal": [
            {"name": "Curry Leaves (daily)", "tamil": "கறிவேப்பிலை",
             "how": "Contains Mahanimbine alkaloids that maintain healthy blood glucose and cholesterol. Daily habit to KEEP sugar normal.",
             "dose": "10 fresh leaves every morning on empty stomach", "note": "Prevention habit — chew raw every day."},
            {"name": "Amla (Indian Gooseberry)", "tamil": "நெல்லிக்காய்",
             "how": "Rich in chromium which maintains healthy insulin response. Powerful antioxidant protecting blood vessels.",
             "dose": "20 ml juice or 1 tsp powder in warm water daily", "note": "Best taken first thing in morning."},
        ],
        "prediabetes": [
            {"name": "Nilavembu Kudineer", "tamil": "நிலவேம்பு குடிநீர்",
             "how": "Powerful blood sugar regulator. Stimulates insulin-like activity in pancreatic cells and reduces glucose absorption in intestines.",
             "dose": "30 ml twice daily on empty stomach", "note": "Available at Siddha dispensaries. Bitter — dilute with warm water."},
            {"name": "Bitter Gourd Juice (Karela)", "tamil": "பாவக்காய் சாறு",
             "how": "Contains Charantin and Polypeptide-P — plant-based insulin-like compounds that improve glucose tolerance and reduce liver glucose.",
             "dose": "30–50 ml fresh juice every morning on empty stomach", "note": "Called 'plant insulin' — very effective for pre-diabetes."},
            {"name": "Gurmar (Sugar Destroyer)", "tamil": "சீமை அகத்தி",
             "how": "Gymnemic Acid blocks sugar absorption in intestines and reduces sugar cravings. Shown to regenerate beta cells over time.",
             "dose": "2–4 g leaf powder with water before meals", "note": "Most scientifically proven Siddha herb for diabetes prevention."},
            {"name": "Amla + Turmeric Combo", "tamil": "நெல்லி + மஞ்சள்",
             "how": "Chromium (Amla) improves insulin sensitivity. Curcumin (Turmeric) reduces inflammation in pancreatic cells and improves insulin resistance.",
             "dose": "20 ml amla juice + pinch of turmeric every morning", "note": "Powerful combination to prevent progression to Type 2."},
        ],
        "type2_mild": [
            {"name": "Nilavembu Kudineer", "tamil": "நிலவேம்பு குடிநீர்",
             "how": "Regulates blood sugar by stimulating insulin-like activity in pancreatic cells. Reduces glucose absorption from intestines after meals.",
             "dose": "60 ml twice daily on empty stomach", "note": "Combine with allopathy medicines — inform your Siddha doctor."},
            {"name": "Bitter Gourd (Karela) Juice", "tamil": "பாவக்காய் சாறு",
             "how": "Contains three active compounds that act like insulin — reduces post-meal sugar spikes significantly.",
             "dose": "50 ml fresh juice every morning", "note": "Take consistently every day for best results."},
            {"name": "Black Cumin (Karunjeeragam)", "tamil": "கருஞ்சீரகம்",
             "how": "Thymoquinone compound regenerates pancreatic beta cells and improves insulin secretion. Lowers both fasting and post-meal sugar.",
             "dose": "1 tsp seeds daily or 2 capsules", "note": "Chew seeds directly or take with warm honey water."},
            {"name": "Gurmar Powder", "tamil": "சீமை அகத்தி சூரணம்",
             "how": "Blocks sugar absorption in intestines and stimulates insulin production. Long-term use regenerates beta cells.",
             "dose": "3–4 g powder before meals with water", "note": "Reduces sugar cravings — great for dietary compliance."},
        ],
        "type2_high": [
            {"name": "Nilavembu Kudineer (high dose)", "tamil": "நிலவேம்பு குடிநீர்",
             "how": "At higher doses provides strong blood sugar regulation, liver detoxification, and anti-inflammatory support to damaged organs.",
             "dose": "60–90 ml twice daily — under Siddha physician supervision", "note": "Must be supervised at this sugar level."},
            {"name": "Bitter Gourd + Black Cumin Combo", "tamil": "பாவக்காய் + கருஞ்சீரகம்",
             "how": "Karela provides plant insulin effects while Black Cumin regenerates beta cells. Combined effect significantly reduces sugar levels.",
             "dose": "50 ml karela juice + 1 tsp black cumin every morning", "note": "Powerful combination for high sugar."},
            {"name": "Kokilaksha Chooranam", "tamil": "கோகிலாக்ஷ சூரணம்",
             "how": "Classical Siddha formulation that reduces liver glucose production and stimulates natural insulin release. Strengthens pancreas function.",
             "dose": "5 g powder with warm water twice daily before meals", "note": "Under Siddha physician guidance only."},
        ],
        "type2_critical": [
            {"name": "⚠️ URGENT: See Doctor First", "tamil": "அவசரமாக மருத்துவரை அணுகவும்",
             "how": "At this critical sugar level (300+ mg/dL), allopathy medication is MANDATORY. Siddha medicines can be used as SUPPORTIVE therapy only after stabilization.",
             "dose": "Only after doctor consultation and sugar stabilized below 250", "note": "Do NOT delay — go to doctor immediately for insulin therapy."},
            {"name": "Nilavembu Kudineer (supportive)", "tamil": "நிலவேம்பு குடிநீர்",
             "how": "As SUPPORTIVE therapy alongside insulin/medication — helps reduce inflammation, protects liver and kidneys from high sugar damage.",
             "dose": "Only under certified Siddha physician supervision", "note": "Supportive only — NOT a replacement for insulin at this level."},
        ],
    },

    # ── DIET PLANS ───────────────────────────────────────────────
    "diet": {
        "low": {
            "early_morning": ["1 glass warm glucose water OR 1 tsp sugar in water IMMEDIATELY", "2 glucose biscuits / 1 small banana"],
            "breakfast":     ["Idli (3) with sambar — slightly higher carbs OK", "Whole wheat bread (2) + peanut butter + milk", "Oats porridge with fruits (banana OK)"],
            "midmorning":    ["1 banana or 1 small mango", "1 cup full cream milk", "Handful of raisins"],
            "lunch":         ["Normal rice (moderate) + dal + vegetables", "Wheat roti (3) + sabzi + curd", "Brown rice + rajma + salad"],
            "evening":       ["1 cup milk + 2 biscuits", "Fruit chaat (banana, apple, dates)", "Small bowl poha with peanuts"],
            "dinner":        ["Normal roti (2) + curry + curd", "Rice + vegetable curry (moderate portion)", "Khichdi with ghee + salad"],
            "bedtime":       ["1 glass warm full cream milk (no sugar needed)", "2–3 dates"],
            "special_note":  "⚠️ LOW SUGAR: Eat more frequent meals. Do NOT skip any meal. Always carry glucose tablets or biscuits."
        },
        "normal": {
            "early_morning": ["Warm water with lemon + 10 curry leaves (chew raw)", "1 tsp amla juice in warm water", "1 glass plain warm water"],
            "breakfast":     ["Ragi porridge with nuts (no sugar)", "2–3 Idli with sambar", "Oats upma with vegetables", "Moong dal chilla (3 pieces)"],
            "midmorning":    ["1 apple + 5 almonds", "1 cup green tea + 2 walnuts", "Cucumber sticks"],
            "lunch":         ["Brown rice + dal + 2 vegetables + salad", "2 wheat roti + rajma + salad", "Quinoa bowl + grilled chicken"],
            "evening":       ["1 cup green tea + roasted chana", "Carrot + cucumber sticks", "1 boiled egg"],
            "dinner":        ["Vegetable soup + 2 roti + salad", "Palak dal + 1 roti + raita", "Grilled fish + steamed vegetables"],
            "bedtime":       ["Warm turmeric milk (no sugar)", "5 soaked almonds"],
            "special_note":  "✅ NORMAL SUGAR: Maintain this with a balanced diet. Focus on prevention."
        },
        "prediabetes": {
            "early_morning": ["30 ml bitter gourd juice on empty stomach", "Fenugreek (methi) seed water — soak overnight", "Warm water + 1/4 tsp cinnamon + lemon"],
            "breakfast":     ["Ragi porridge with nuts — no sugar", "Moong dal chilla (3) with green chutney", "Oats upma with vegetables", "Kambu (pearl millet) porridge"],
            "midmorning":    ["1 small apple (not juice) + 5 almonds", "1 cup green tea + 2 walnuts", "Handful roasted chickpeas"],
            "lunch":         ["1 cup brown rice + dal + vegetables + salad", "2 jowar roti + palak curry + raita", "Millets bowl + grilled chicken + salad"],
            "evening":       ["Green tea + roasted groundnuts", "Carrot and cucumber sticks", "1 boiled egg + cucumber"],
            "dinner":        ["Vegetable soup + 1 roti", "Moong dal khichdi (small) + salad", "Palak dal + 1 roti + raita"],
            "bedtime":       ["Warm turmeric milk (no sugar)", "Warm fenugreek tea"],
            "special_note":  "⚠️ PRE-DIABETES: Strictly low-carb diet. Avoid all white rice, white bread, sweets, juices."
        },
        "type2_mild": {
            "early_morning": ["50 ml bitter gourd juice (MUST)", "Fenugreek water (soak overnight, drink water)", "Warm water + cinnamon + turmeric"],
            "breakfast":     ["Ragi porridge — no sugar, with nuts", "2 Idli + sambar (no coconut chutney)", "Oats upma with lots of vegetables", "Sprouts salad + 1 boiled egg white"],
            "midmorning":    ["1 small apple + 5 almonds", "Cucumber sticks + hummus", "1 cup green tea (no sugar)"],
            "lunch":         ["Small portion brown rice + dal + 2 vegetables + salad", "2 ragi roti + palak dal + raita", "Jowar roti (2) + mixed vegetable curry + salad"],
            "evening":       ["Green tea (no sugar) + roasted chana", "Carrot + beetroot sticks", "1 boiled egg + cucumber"],
            "dinner":        ["Vegetable clear soup + 1 roti", "Palak dal + 1 roti (no rice)", "Grilled fish 100g + steamed vegetables"],
            "bedtime":       ["Warm turmeric milk (no sugar)", "Cinnamon tea"],
            "special_note":  "🟠 TYPE 2 MILD: Strictly limit carbs. Portion control is critical. No white rice, no sweets."
        },
        "type2_high": {
            "early_morning": ["50 ml bitter gourd juice MANDATORY", "Nilavembu kashayam or methi water", "Warm water + cinnamon"],
            "breakfast":     ["Ragi porridge (small portion) — no sugar", "2 egg whites + cucumber (no bread)", "Moong dal chilla (2) — no rice", "Oats (small) with nuts — no fruit"],
            "midmorning":    ["5 almonds + 2 walnuts only", "Cucumber or carrot sticks", "1 cup plain green tea"],
            "lunch":         ["1 small jowar/ragi roti + dal + 2 vegetables (NO RICE)", "Millets bowl (small) + grilled chicken + salad", "Lentil soup + 1 roti + green salad"],
            "evening":       ["Plain green tea only", "5 almonds or 2 walnuts", "Cucumber sticks"],
            "dinner":        ["Vegetable soup only (no roti if sugar very high)", "1 roti + palak curry + salad", "Grilled chicken/fish 100g + steamed vegetables (no carbs)"],
            "bedtime":       ["Warm water with cinnamon ONLY", "No milk — milk raises sugar slightly"],
            "special_note":  "🔴 HIGH SUGAR: VERY LOW carb diet. No rice at all. Small meals every 3 hours. Monitor sugar after every meal."
        },
        "type2_critical": {
            "early_morning": ["Only warm water or bitter gourd juice — NOTHING ELSE", "Nilavembu kashayam 60 ml"],
            "breakfast":     ["2–3 egg whites ONLY (no bread, no rice)", "Small bowl of sprouts", "Cucumber + carrot sticks only"],
            "midmorning":    ["5 almonds only", "Plain green tea — NO sugar"],
            "lunch":         ["Only dal soup + 1 small roti (NO RICE AT ALL)", "Grilled chicken/fish 100g + boiled vegetables", "Salad bowl only (cucumber, tomato, leafy greens)"],
            "evening":       ["Plain water or green tea only", "5 almonds maximum"],
            "dinner":        ["Only vegetable soup — NO carbs at all", "Boiled egg (2) + cucumber", "Grilled fish 100g + steamed broccoli/beans"],
            "bedtime":       ["Only warm water", "Nothing else"],
            "special_note":  "🚨 CRITICAL: GO TO DOCTOR IMMEDIATELY. This diet is emergency support only. Nearly zero carb — only protein and vegetables. Insulin may be required urgently."
        },
    },

    # ── EXERCISE PLANS ───────────────────────────────────────────
    "exercise": {
        "low": {
            "warning": "⚠️ DO NOT EXERCISE when blood sugar is below 70 mg/dL. Eat first and raise sugar to at least 100 before any activity.",
            "allowed": ["Light walking inside house (5–10 min) ONLY AFTER eating", "Gentle stretching while seated", "No jogging or intense exercise until sugar is corrected"],
            "yoga":    ["Only Shavasana (Corpse Pose) — lie down, rest", "Slow pranayama breathing (seated, gentle)"],
            "note":    "Rest is the priority. Exercise only AFTER sugar is corrected above 100 mg/dL."
        },
        "normal": {
            "morning_routine": [
                {"time": "6:00 AM", "activity": "Brisk Walking (arms swinging)", "duration": "20 min"},
                {"time": "6:20 AM", "activity": "Jogging (moderate pace)", "duration": "15 min"},
                {"time": "6:35 AM", "activity": "Cool down walk + stretching", "duration": "10 min"},
                {"time": "6:45 AM", "activity": "Yoga for maintenance", "duration": "15 min"},
            ],
            "yoga": [
                {"name": "Surya Namaskar (Sun Salutation)", "benefit": "Full body workout — burns calories, maintains insulin sensitivity", "duration": "5–10 rounds"},
                {"name": "Vrikshasana (Tree Pose)", "benefit": "Balance and neuromuscular control", "duration": "30 sec each side × 2"},
                {"name": "Kapalbhati Pranayama", "benefit": "Reduces stress hormones, maintains blood sugar", "duration": "5 minutes"},
            ],
            "weekly": [
                {"day": "Mon", "morning": "20 min walk + 15 min jog", "evening": "20 min yoga"},
                {"day": "Tue", "morning": "40 min brisk walk", "evening": "15 min stretching"},
                {"day": "Wed", "morning": "20 min walk + 20 min jog", "evening": "25 min yoga"},
                {"day": "Thu", "morning": "40 min brisk walk", "evening": "Rest"},
                {"day": "Fri", "morning": "20 min walk + 15 min jog", "evening": "20 min yoga"},
                {"day": "Sat", "morning": "45 min jog or cycling", "evening": "Swimming (optional)"},
                {"day": "Sun", "morning": "30 min leisure walk", "evening": "Full rest + meditation"},
            ],
            "jog_tips": ["Check sugar before jogging", "Carry glucose tablets", "Drink water every 15 min", "Best time: 6–7 AM"]
        },
        "prediabetes": {
            "morning_routine": [
                {"time": "5:45 AM", "activity": "Warm water + stretching", "duration": "10 min"},
                {"time": "6:00 AM", "activity": "Brisk Walking (fast pace)", "duration": "25 min"},
                {"time": "6:25 AM", "activity": "Jogging (moderate — can talk but breathe hard)", "duration": "20 min"},
                {"time": "6:45 AM", "activity": "Cool down + deep breathing", "duration": "10 min"},
                {"time": "7:00 AM", "activity": "Yoga poses for pancreas", "duration": "15 min"},
            ],
            "yoga": [
                {"name": "Mandukasana (Frog Pose)", "benefit": "Directly compresses pancreas → stimulates insulin production", "duration": "Hold 30 sec × 3 sets"},
                {"name": "Paschimottanasana (Forward Bend)", "benefit": "Massages abdominal organs, improves glucose metabolism", "duration": "Hold 30 sec × 3 sets"},
                {"name": "Kapalbhati Pranayama", "benefit": "Reduces cortisol (stress hormone that raises sugar)", "duration": "5–10 minutes daily"},
                {"name": "Bhujangasana (Cobra Pose)", "benefit": "Strengthens pancreas and liver, improves circulation", "duration": "Hold 20 sec × 3 sets"},
            ],
            "weekly": [
                {"day": "Mon", "morning": "25 min walk + 20 min jog", "evening": "20 min yoga"},
                {"day": "Tue", "morning": "45 min brisk walk", "evening": "15 min stretching"},
                {"day": "Wed", "morning": "25 min walk + 25 min jog", "evening": "25 min yoga"},
                {"day": "Thu", "morning": "45 min walk", "evening": "Rest"},
                {"day": "Fri", "morning": "25 min walk + 20 min jog", "evening": "20 min yoga"},
                {"day": "Sat", "morning": "50 min jog or cycling", "evening": "Swimming"},
                {"day": "Sun", "morning": "30 min leisure walk", "evening": "Meditation + rest"},
            ],
            "jog_tips": [
                "Check sugar BEFORE jogging — do not jog if below 100 mg/dL",
                "Carry glucose tablets or banana while jogging",
                "Start slow: walk 5 min → jog 3 min → walk 3 min → repeat",
                "Best time: 6:00–7:30 AM (before breakfast)",
                "Drink 2 glasses water before starting",
                "After jogging, check sugar again and log in diary",
            ]
        },
        "type2_mild": {
            "morning_routine": [
                {"time": "5:30 AM", "activity": "Wake up + drink bitter gourd juice", "duration": "5 min"},
                {"time": "5:45 AM", "activity": "Light stretching + yoga warm-up", "duration": "10 min"},
                {"time": "6:00 AM", "activity": "Brisk Walking (energetic pace)", "duration": "30 min"},
                {"time": "6:30 AM", "activity": "Jogging (moderate pace, consistent)", "duration": "20 min"},
                {"time": "6:50 AM", "activity": "Cool down walk + breathing", "duration": "10 min"},
                {"time": "7:00 AM", "activity": "Diabetes yoga routine", "duration": "20 min"},
            ],
            "yoga": [
                {"name": "Mandukasana (Frog Pose)", "benefit": "Compresses and stimulates pancreas — boosts insulin", "duration": "Hold 30 sec × 4 sets"},
                {"name": "Dhanurasana (Bow Pose)", "benefit": "Stimulates pancreas and kidneys, burns belly fat", "duration": "Hold 20 sec × 3 sets"},
                {"name": "Paschimottanasana", "benefit": "Massages pancreas and liver, improves metabolism", "duration": "Hold 30 sec × 3 sets"},
                {"name": "Kapalbhati Pranayama", "benefit": "Reduces cortisol and stress-induced blood sugar spikes", "duration": "10 minutes daily"},
                {"name": "Bhujangasana (Cobra)", "benefit": "Strengthens pancreas, improves blood flow", "duration": "Hold 20 sec × 3 sets"},
            ],
            "weekly": [
                {"day": "Mon", "morning": "30 min walk + 20 min jog", "evening": "25 min yoga"},
                {"day": "Tue", "morning": "50 min brisk walk", "evening": "20 min stretching"},
                {"day": "Wed", "morning": "30 min walk + 25 min jog", "evening": "30 min yoga"},
                {"day": "Thu", "morning": "50 min brisk walk", "evening": "Light yoga or rest"},
                {"day": "Fri", "morning": "30 min walk + 20 min jog", "evening": "25 min yoga"},
                {"day": "Sat", "morning": "55 min jog or cycling", "evening": "Swimming 30 min"},
                {"day": "Sun", "morning": "30 min walk", "evening": "Full rest + meditation"},
            ],
            "jog_tips": [
                "ALWAYS check sugar before jogging — stop if below 100 mg/dL",
                "Carry glucose tablets or 1 banana ALWAYS while jogging",
                "Start: walk 5 min → jog 3 min → walk 2 min → repeat for 30 min total",
                "Best time: 6:00–7:00 AM before breakfast OR 4:30–5:30 PM (before evening snack)",
                "Wear proper diabetic footwear — foot injuries heal slowly in diabetics",
                "Check sugar again after jogging and log the change",
                "If dizzy or shaky during jog — STOP, eat glucose immediately",
                "Drink water every 15 minutes during jogging",
            ]
        },
        "type2_high": {
            "morning_routine": [
                {"time": "5:30 AM", "activity": "Wake up + drink bitter gourd juice", "duration": "5 min"},
                {"time": "5:40 AM", "activity": "Light stretching only (no intense warm-up)", "duration": "10 min"},
                {"time": "6:00 AM", "activity": "Brisk Walking (NO jogging yet — sugar too high)", "duration": "35–40 min"},
                {"time": "6:40 AM", "activity": "Cool down + deep breathing (Pranayama)", "duration": "10 min"},
                {"time": "6:50 AM", "activity": "Diabetes yoga routine (pancreas poses)", "duration": "20 min"},
            ],
            "yoga": [
                {"name": "Mandukasana", "benefit": "Most important — directly activates pancreas to release insulin", "duration": "Hold 30 sec × 5 sets"},
                {"name": "Dhanurasana (Bow Pose)", "benefit": "Strong pancreas and kidney stimulation, burns abdominal fat", "duration": "Hold 20 sec × 4 sets"},
                {"name": "Paschimottanasana", "benefit": "Massages liver and pancreas deeply", "duration": "Hold 30 sec × 4 sets"},
                {"name": "Kapalbhati Pranayama", "benefit": "CRITICAL — reduces cortisol and directly lowers blood sugar", "duration": "15 minutes daily without fail"},
                {"name": "Setu Bandhasana (Bridge Pose)", "benefit": "Stimulates thyroid and pancreas, improves metabolism", "duration": "Hold 20 sec × 3 sets"},
            ],
            "weekly": [
                {"day": "Mon", "morning": "40 min brisk walk only", "evening": "30 min yoga"},
                {"day": "Tue", "morning": "40 min brisk walk", "evening": "20 min stretching"},
                {"day": "Wed", "morning": "40 min walk + 10 min SLOW jog (if sugar < 200)", "evening": "30 min yoga"},
                {"day": "Thu", "morning": "45 min brisk walk", "evening": "Rest"},
                {"day": "Fri", "morning": "40 min walk + 10 min slow jog", "evening": "30 min yoga"},
                {"day": "Sat", "morning": "45 min walk or gentle cycling", "evening": "Swimming (low impact)"},
                {"day": "Sun", "morning": "30 min leisure walk", "evening": "Full rest + meditation"},
            ],
            "jog_tips": [
                "⚠️ At HIGH sugar (200+): Walk only — NO jogging until sugar drops below 180",
                "Once sugar is below 180: Start with 10 min slow jog only",
                "ALWAYS check sugar before any exercise",
                "If sugar is above 250 mg/dL: DO NOT exercise — consult doctor",
                "Carry glucose tablets AND your medication ID card",
                "Walk in the early morning before meals for maximum benefit",
                "Foot care is critical — inspect feet after every walk/jog",
            ]
        },
        "type2_critical": {
            "morning_routine": [
                {"time": "5:30 AM", "activity": "URGENT: Check blood sugar — if above 300, call doctor", "duration": "Immediate"},
                {"time": "6:00 AM", "activity": "ONLY: Slow walking inside house or garden", "duration": "15–20 min MAX"},
                {"time": "6:20 AM", "activity": "Seated yoga + pranayama ONLY", "duration": "15 min"},
            ],
            "yoga": [
                {"name": "Kapalbhati Pranayama (CRITICAL)", "benefit": "Most important — reduces stress hormones that spike sugar. Do this even when bedridden.", "duration": "10–15 minutes"},
                {"name": "Shavasana (Rest Pose)", "benefit": "Reduces cortisol, calms nervous system, lowers blood pressure", "duration": "10 minutes"},
                {"name": "Anulom Vilom (Alternate Nostril Breathing)", "benefit": "Balances nervous system, reduces stress-induced sugar spikes", "duration": "10 minutes"},
            ],
            "weekly": [
                {"day": "ALL DAYS", "morning": "15–20 min SLOW walk only indoors/garden", "evening": "10 min seated yoga + breathing"},
            ],
            "jog_tips": [
                "🚨 ABSOLUTELY NO JOGGING at sugar levels above 300 mg/dL",
                "🚨 GO TO HOSPITAL IMMEDIATELY — this is a medical emergency",
                "Only slow walking (15–20 min) is permitted after doctor consultation",
                "Exercise will be prescribed by doctor after sugar stabilizes",
                "Insulin therapy likely required before exercise is safe",
            ]
        },
    },

    # ── TIPS PER LEVEL ───────────────────────────────────────────
    "tips": {
        "low":            ["Eat immediately — glucose tablets, juice, or sugar", "Carry glucose tablets everywhere", "Never exercise on empty stomach", "Eat small meals every 2–3 hours", "Tell family members about your low sugar symptoms"],
        "normal":         ["Maintain your current healthy habits", "Check sugar monthly", "Exercise 30–40 min daily", "Keep a food and exercise diary", "Annual doctor check-up for prevention"],
        "prediabetes":    ["Exercise 45 min daily — this can REVERSE pre-diabetes", "Lose 5–7% body weight if overweight", "Strictly avoid sugar, white rice, maida", "Check HbA1c every 6 months", "Stress management is critical — cortisol raises sugar"],
        "type2_mild":     ["Take medicines consistently at same time daily", "Exercise 45–60 min every day without fail", "Monitor sugar daily — fasting and post-meal", "HbA1c test every 3 months", "Foot inspection daily — diabetes slows healing", "Eye check-up annually"],
        "type2_high":     ["Take ALL medicines exactly as prescribed", "Exercise daily even if just walking", "Check sugar 3–4 times per day", "Strictly zero sweets, rice, maida", "See doctor every 6–8 weeks", "Watch for numbness in feet — sign of nerve damage", "Kidney function test every 6 months"],
        "type2_critical": ["🚨 GO TO HOSPITAL NOW — this is an emergency", "Do NOT delay insulin therapy if doctor recommends it", "Zero sugar, zero carbs until stabilized", "Check sugar every 2–3 hours", "Drink plenty of water — flushes some glucose through kidneys", "Call a family member to accompany you to hospital"],
    },
}

# ═══════════════════════════════════════════════════════════════
#  MULTILINGUAL UI STRINGS
# ═══════════════════════════════════════════════════════════════

UI = {
    "en": {
        "ask_sugar":   "👋 Welcome! Please enter your **fasting blood sugar level** (mg/dL) to get your personalized plan.\n\nFor example, type: **140** or **210** or **95**\n\n📌 *Fasting means: measured in the morning before eating.*",
        "invalid":     "Please enter a valid number. For example: 140 or 95",
        "result_intro": "Based on your sugar level of **{level} mg/dL**, here is your complete personalized plan:",
        "sections":    {"drugs": "💊 Recommended Medicines", "siddha": "🌿 Siddha Herbal Medicines", "diet": "🥗 Complete Diet Plan", "exercise": "🏃 Exercise & Jogging Plan", "tips": "💡 Important Tips"},
        "disclaimer":  "⚠️ Always consult your doctor before taking any medication.",
        "another":     "Type another sugar level anytime to get a new plan!",
        "low_alert":   "🔵 Your sugar is LOW (Hypoglycemia). Eat or drink something sweet IMMEDIATELY before anything else!",
        "critical_alert": "🚨 CRITICAL SUGAR LEVEL! Please go to a hospital or call your doctor RIGHT NOW!",
    },
    "ta": {
        "ask_sugar":   "👋 வணக்கம்! உங்கள் **இரத்தத்தில் சர்க்கரை அளவை** (mg/dL) தட்டச்சு செய்யுங்கள் — உங்களுக்கான திட்டம் கிடைக்கும்.\n\nஉதாரணம்: **140** அல்லது **210**\n\n📌 *காலையில் சாப்பிடுவதற்கு முன்பு அளந்த அளவை கொடுங்கள்.*",
        "invalid":     "சரியான எண்ணை உள்ளிடவும். உதாரணம்: 140 அல்லது 95",
        "result_intro": "உங்கள் சர்க்கரை அளவு **{level} mg/dL** — இதோ உங்கள் முழுமையான திட்டம்:",
        "sections":    {"drugs": "💊 மருந்துகள்", "siddha": "🌿 சித்த மருத்துவம்", "diet": "🥗 உணவு திட்டம்", "exercise": "🏃 உடற்பயிற்சி திட்டம்", "tips": "💡 முக்கியமான குறிப்புகள்"},
        "disclaimer":  "⚠️ மருந்து எடுப்பதற்கு முன் மருத்துவரை அணுகவும்.",
        "another":     "மற்றொரு சர்க்கரை அளவை தட்டச்சு செய்து புதிய திட்டம் பெறலாம்!",
        "low_alert":   "🔵 சர்க்கரை குறைவாக உள்ளது! உடனே இனிப்பு எதாவது சாப்பிடுங்கள்!",
        "critical_alert": "🚨 மிகவும் அதிகமான சர்க்கரை! உடனே மருத்துவரை அணுகவும்!",
    },
    "ml": {
        "ask_sugar":   "👋 നമസ്കാരം! നിങ്ങളുടെ **രക്തത്തിലെ പഞ്ചസാര നില** (mg/dL) ടൈപ്പ് ചെയ്യൂ.\n\nഉദാ: **140** അല്ലെങ്കിൽ **210**\n\n📌 *രാവിലെ ഭക്ഷണത്തിന് മുമ്പ് അളന്ന നില നൽകൂ.*",
        "invalid":     "ശരിയായ നമ്പർ നൽകൂ. ഉദാ: 140 അല്ലെങ്കിൽ 95",
        "result_intro": "നിങ്ങളുടെ ഷുഗർ **{level} mg/dL** — ഇതാ നിങ്ങളുടെ പൂർണ്ണ പ്ലാൻ:",
        "sections":    {"drugs": "💊 മരുന്നുകൾ", "siddha": "🌿 സിദ്ധ ഔഷധം", "diet": "🥗 ഭക്ഷണ പദ്ധതി", "exercise": "🏃 വ്യായാമ പദ്ധതി", "tips": "💡 പ്രധാന നുറുങ്ങുകൾ"},
        "disclaimer":  "⚠️ ഏതെങ്കിലും മരുന്ന് കഴിക്കുന്നതിന് മുമ്പ് ഡോക്ടറോട് ആലോചിക്കുക.",
        "another":     "മറ്റൊരു ഷുഗർ നില ടൈപ്പ് ചെയ്ത് പുതിയ പ്ലാൻ നേടൂ!",
        "low_alert":   "🔵 ഷുഗർ കുറവാണ്! ഉടൻ ഇനിപ്പുള്ളത് കഴിക്കൂ!",
        "critical_alert": "🚨 അതീവ അപകടകരമായ ഷുഗർ! ഉടൻ ഡോക്ടറെ കാണൂ!",
    },
    "te": {
        "ask_sugar":   "👋 నమస్కారం! మీ **రక్తంలో చక్కెర స్థాయి** (mg/dL) టైప్ చేయండి.\n\nఉదా: **140** లేదా **210**\n\n📌 *ఉదయం అల్పాహారానికి ముందు కొలిచిన స్థాయి ఇవ్వండి.*",
        "invalid":     "సరైన సంఖ్య నమోదు చేయండి. ఉదా: 140 లేదా 95",
        "result_intro": "మీ చక్కెర స్థాయి **{level} mg/dL** — ఇదిగో మీ పూర్తి ప్రణాళిక:",
        "sections":    {"drugs": "💊 మందులు", "siddha": "🌿 సిద్ధ ఔషధాలు", "diet": "🥗 ఆహార ప్రణాళిక", "exercise": "🏃 వ్యాయామ ప్రణాళిక", "tips": "💡 ముఖ్యమైన చిట్కాలు"},
        "disclaimer":  "⚠️ ఏదైనా మందు తీసుకోవడానికి ముందు వైద్యుడిని సంప్రదించండి.",
        "another":     "మరో చక్కెర స్థాయి టైప్ చేసి కొత్త ప్రణాళిక పొందండి!",
        "low_alert":   "🔵 చక్కెర తక్కువగా ఉంది! వెంటనే తీపి ఏదైనా తినండి!",
        "critical_alert": "🚨 అత్యంత అధిక చక్కెర! వెంటనే వైద్యుడిని చూడండి!",
    },
    "hi": {
        "ask_sugar":   "👋 नमस्ते! अपना **खाली पेट ब्लड शुगर लेवल** (mg/dL) टाइप करें — आपका पूरा प्लान मिलेगा।\n\nउदाहरण: **140** या **210**\n\n📌 *सुबह खाने से पहले मापा गया लेवल दर्ज करें।*",
        "invalid":     "कृपया सही नंबर दर्ज करें। उदाहरण: 140 या 95",
        "result_intro": "आपका शुगर लेवल **{level} mg/dL** है — यह रहा आपका पूरा प्लान:",
        "sections":    {"drugs": "💊 दवाइयाँ", "siddha": "🌿 सिद्ध दवाइयाँ", "diet": "🥗 आहार योजना", "exercise": "🏃 व्यायाम योजना", "tips": "💡 ज़रूरी सुझाव"},
        "disclaimer":  "⚠️ कोई भी दवा लेने से पहले डॉक्टर से सलाह लें।",
        "another":     "कोई और शुगर लेवल टाइप करें और नया प्लान पाएं!",
        "low_alert":   "🔵 शुगर बहुत कम है! तुरंत कुछ मीठा खाएं!",
        "critical_alert": "🚨 बहुत ज़्यादा शुगर! अभी डॉक्टर के पास जाएं!",
    },
    "kn": {
        "ask_sugar":   "👋 ನಮಸ್ಕಾರ! ನಿಮ್ಮ **ರಕ್ತದ ಸಕ್ಕರೆ ಮಟ್ಟ** (mg/dL) ಟೈಪ್ ಮಾಡಿ — ನಿಮ್ಮ ಸಂಪೂರ್ಣ ಯೋಜನೆ ಸಿಗುತ್ತದೆ.\n\nಉದಾ: **140** ಅಥವಾ **210**\n\n📌 *ಬೆಳಿಗ್ಗೆ ಊಟಕ್ಕಿಂತ ಮೊದಲು ಅಳೆದ ಮಟ್ಟ ನೀಡಿ.*",
        "invalid":     "ದಯವಿಟ್ಟು ಸರಿಯಾದ ಸಂಖ್ಯೆ ನಮೂದಿಸಿ. ಉದಾ: 140 ಅಥವಾ 95",
        "result_intro": "ನಿಮ್ಮ ಸಕ್ಕರೆ ಮಟ್ಟ **{level} mg/dL** — ಇಲ್ಲಿದೆ ನಿಮ್ಮ ಸಂಪೂರ್ಣ ಯೋಜನೆ:",
        "sections":    {"drugs": "💊 ಔಷಧಿಗಳು", "siddha": "🌿 ಸಿದ್ಧ ಔಷಧಿ", "diet": "🥗 ಆಹಾರ ಯೋಜನೆ", "exercise": "🏃 ವ್ಯಾಯಾಮ ಯೋಜನೆ", "tips": "💡 ಮುಖ್ಯ ಸಲಹೆಗಳು"},
        "disclaimer":  "⚠️ ಯಾವುದೇ ಔಷಧ ತೆಗೆದುಕೊಳ್ಳುವ ಮೊದಲು ವೈದ್ಯರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
        "another":     "ಮತ್ತೊಂದು ಸಕ್ಕರೆ ಮಟ್ಟ ಟೈಪ್ ಮಾಡಿ ಹೊಸ ಯೋಜನೆ ಪಡೆಯಿರಿ!",
        "low_alert":   "🔵 ಸಕ್ಕರೆ ಕಡಿಮೆ ಇದೆ! ಈಗಲೇ ಸಿಹಿ ಏನಾದರೂ ತಿನ್ನಿ!",
        "critical_alert": "🚨 ಅತಿ ಹೆಚ್ಚು ಸಕ್ಕರೆ! ತಕ್ಷಣ ವೈದ್ಯರನ್ನು ಕಾಣಿ!",
    },
}

# ═══════════════════════════════════════════════════════════════
#  ROUTES
# ═══════════════════════════════════════════════════════════════

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/welcome', methods=['POST'])
def welcome():
    data = request.json
    lang = data.get('lang', 'en')
    L = UI.get(lang, UI['en'])
    return jsonify({"type": "ask_sugar", "text": L["ask_sugar"]})

@app.route('/chat', methods=['POST'])
def chat():
    data    = request.json
    msg     = data.get('message', '').strip()
    lang    = data.get('lang', 'en')
    L       = UI.get(lang, UI['en'])

    # Try to extract a number from the message
    import re
    numbers = re.findall(r'\d+\.?\d*', msg)
    if not numbers:
        return jsonify({"type": "text", "text": L["invalid"]})

    level    = float(numbers[0])
    category = classify_sugar(level)
    label, color, bg = sugar_label(category)

    # Build complete plan
    drugs    = KB["drugs"].get(category, [])
    siddha   = KB["siddha"].get(category, [])
    diet     = KB["diet"].get(category, {})
    exercise = KB["exercise"].get(category, {})
    tips     = KB["tips"].get(category, [])

    alert = None
    if category == "low":
        alert = L["low_alert"]
    elif category == "type2_critical":
        alert = L["critical_alert"]

    return jsonify({
        "type":     "full_plan",
        "level":    level,
        "category": category,
        "label":    label,
        "color":    color,
        "bg":       bg,
        "intro":    L["result_intro"].replace("{level}", str(int(level))),
        "sections": L["sections"],
        "disclaimer": L["disclaimer"],
        "another":  L["another"],
        "alert":    alert,
        "drugs":    drugs,
        "siddha":   siddha,
        "diet":     diet,
        "exercise": exercise,
        "tips":     tips,
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)