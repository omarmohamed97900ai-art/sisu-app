#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SISU - lang.py
Language strings (EN/AR), the multi-stage assessment questionnaire,
safety-screening rules, and the local fallback chatbot replies.

(The internet-connected AI chatbot itself lives in ai_chat.py; this file
just holds the text strings and the crisis-keyword safety net it shares
with the rule-based fallback.)
"""

from database import HOTLINE_NUMBER

# --------------------------------------------------------------------------
# Language strings
# --------------------------------------------------------------------------

APP_NAME = "SISU"
APP_SLOGAN_EN = "UNDERSTAND . HEAL . GROW"
APP_SLOGAN_AR = "افهم . اشفِ . انمُ"

TEXT = {
    "app_title": {"en": APP_NAME, "ar": "سيسو"},
    "app_slogan": {"en": APP_SLOGAN_EN, "ar": APP_SLOGAN_AR},
    "welcome": {"en": f"Welcome to {APP_NAME}", "ar": "أهلاً بك في سيسو"},
    "tagline": {"en": APP_SLOGAN_EN, "ar": APP_SLOGAN_AR},
    "login": {"en": "Log In", "ar": "تسجيل الدخول"},
    "signup": {"en": "Sign Up", "ar": "إنشاء حساب"},
    "username": {"en": "Username", "ar": "اسم المستخدم"},
    "password": {"en": "Password", "ar": "كلمة المرور"},
    "submit": {"en": "Submit", "ar": "إرسال"},
    "back": {"en": "Back", "ar": "رجوع"},
    "next": {"en": "Next", "ar": "التالي"},
    "choose_role": {"en": "I am signing up as a...", "ar": "أنا أسجل كـ..."},
    "patient": {"en": "Patient", "ar": "مريض"},
    "doctor": {"en": "Doctor", "ar": "طبيب"},
    "religious": {"en": "Religious Counselor (Sheikh / Priest / Other)", "ar": "رجل دين (شيخ / كاهن / آخر)"},
    "full_name": {"en": "Full Name", "ar": "الاسم الكامل"},
    "clinic_address": {"en": "Clinic Address", "ar": "عنوان العيادة"},
    "cv": {"en": "CV / Biography", "ar": "السيرة الذاتية"},
    "religion_of_practice": {"en": "Religion", "ar": "الديانة"},
    "patient_religion": {"en": "Religion", "ar": "الديانة"},
    "muslim": {"en": "Muslim", "ar": "مسلم"},
    "christian": {"en": "Christian", "ar": "مسيحي"},
    "other_religion": {"en": "Other", "ar": "أخرى"},
    "emergency_contact_name": {"en": "Emergency Contact Name (Friend / Parent / Close Person)", "ar": "اسم جهة الاتصال في حالات الطوارئ (صديق / والد / شخص مقرب)"},
    "emergency_contact_phone": {"en": "Emergency Contact Phone", "ar": "رقم هاتف جهة الاتصال"},
    "create_account": {"en": "Create Account", "ar": "إنشاء الحساب"},
    "start_assessment": {"en": "Start Mental Health Assessment", "ar": "بدء التقييم النفسي"},
    "hotline_label": {
        "en": f"Mental health hotline: {HOTLINE_NUMBER}",
        "ar": f"الخط الساخن للصحة النفسية: {HOTLINE_NUMBER}"
    },
    "dashboard": {"en": "Dashboard", "ar": "لوحة التحكم"},
    "logout": {"en": "Log Out", "ar": "تسجيل الخروج"},
    "my_answers": {"en": "My Assessment Answers", "ar": "إجابات التقييم الخاصة بي"},
    "browse_helpers": {"en": "Browse Doctors & Religious Counselors", "ar": "تصفح الأطباء ورجال الدين"},
    "chat_with_bot": {"en": "Chat with SISU AI", "ar": "الدردشة مع مساعد سيسو الذكي"},
    "request_chat": {"en": "Request Chat", "ar": "طلب دردشة"},
    "rating": {"en": "Rating", "ar": "التقييم"},
    "view_patients": {"en": "View Patients", "ar": "عرض المرضى"},
    "add_question": {"en": "Add Custom Question", "ar": "إضافة سؤال مخصص"},
    "chat_requests": {"en": "Chat Requests", "ar": "طلبات الدردشة"},
    "accept": {"en": "Accept", "ar": "قبول"},
    "decline": {"en": "Decline", "ar": "رفض"},
    "pending": {"en": "Pending", "ar": "قيد الانتظار"},
    "accepted": {"en": "Accepted", "ar": "مقبول"},
    "send": {"en": "Send", "ar": "إرسال"},
    "type_message": {"en": "Type your message...", "ar": "اكتب رسالتك..."},
    "language": {"en": "Language", "ar": "اللغة"},
    "invalid_login": {"en": "Invalid username or password.", "ar": "اسم المستخدم أو كلمة المرور غير صحيحة."},
    "user_exists": {"en": "This username already exists.", "ar": "اسم المستخدم موجود بالفعل."},
    "fill_all_fields": {"en": "Please fill in all fields.", "ar": "يرجى ملء جميع الحقول."},
    "account_created": {"en": "Account created successfully!", "ar": "تم إنشاء الحساب بنجاح!"},
    "assessment_saved": {"en": "Your assessment has been saved. Thank you.", "ar": "تم حفظ التقييم الخاص بك. شكرًا لك."},
    "high_risk_warning": {
        "en": "Some of your answers suggest you may be going through a very difficult time. "
              "Please reach out to your doctor or contact the hotline below right away.",
        "ar": "تشير بعض إجاباتك إلى أنك قد تمر بوقت صعب للغاية. "
              "من فضلك تواصل مع طبيبك أو اتصل بالخط الساخن أدناه فورًا."
    },
    "no_helpers": {"en": "No helpers available yet.", "ar": "لا يوجد مساعدون متاحون بعد."},
    "question_text_en": {"en": "Question (English)", "ar": "السؤال (بالإنجليزية)"},
    "question_text_ar": {"en": "Question (Arabic)", "ar": "السؤال (بالعربية)"},
    "saved": {"en": "Saved.", "ar": "تم الحفظ."},
    "custom_questions_title": {"en": "Additional Questions From Your Doctor", "ar": "أسئلة إضافية من طبيبك"},
    "stage": {"en": "Stage", "ar": "المرحلة"},
    "no_patients_yet": {"en": "No patients yet.", "ar": "لا يوجد مرضى بعد."},
    "select_patient": {"en": "Select a patient to view their data", "ar": "اختر مريضًا لعرض بياناته"},

    # ---- new: presence / online status ----
    "online": {"en": "Online", "ar": "متصل الآن"},
    "offline": {"en": "Offline", "ar": "غير متصل"},

    # ---- new: AI chatbot ----
    "ai_connected": {"en": "🌐 Connected to SISU AI", "ar": "🌐 متصل بمساعد سيسو الذكي"},
    "ai_offline_mode": {"en": "💬 Offline mode (no internet / no API key)", "ar": "💬 وضع بدون اتصال (لا يوجد إنترنت / مفتاح API)"},
    "ai_typing": {"en": "SISU AI is typing...", "ar": "مساعد سيسو الذكي يكتب..."},
    "ai_settings": {"en": "AI Settings", "ar": "إعدادات الذكاء الاصطناعي"},
    "ai_api_key_label": {"en": "OpenAI API Key (optional, enables internet-powered replies)",
                          "ar": "مفتاح OpenAI API (اختياري، يفعّل الردود عبر الإنترنت)"},
    "save_key": {"en": "Save Key", "ar": "حفظ المفتاح"},
    "key_saved": {"en": "API key saved.", "ar": "تم حفظ المفتاح."},
    "ai_first_run_prompt": {
        "en": "SISU AI isn't connected to the internet yet, so I'm running in offline mode "
              "with simpler pre-written replies. Would you like to add an API key now for "
              "richer, internet-powered conversations? (You can always do this later from "
              "AI Settings, and the offline chat works fine without it.)",
        "ar": "لست متصلاً بالإنترنت بعد، لذا أعمل الآن في وضع بدون اتصال بردود جاهزة أبسط. "
              "هل تريد إضافة مفتاح API الآن لمحادثات أغنى عبر الإنترنت؟ (يمكنك دائماً "
              "القيام بذلك لاحقاً من إعدادات الذكاء الاصطناعي، والمحادثة بدون اتصال تعمل جيداً أيضاً.)",
    },
    "test_connection": {"en": "Test Connection", "ar": "اختبار الاتصال"},
    "testing_connection": {"en": "Testing...", "ar": "جارٍ الاختبار..."},
    "connection_ok": {"en": "✅ Connected! The AI replied successfully.",
                       "ar": "✅ متصل! ردّ الذكاء الاصطناعي بنجاح."},
    "connection_failed": {"en": "❌ Couldn't connect. Reason:",
                           "ar": "❌ تعذّر الاتصال. السبب:"},
    "no_key_entered": {"en": "Please enter an API key first.",
                        "ar": "الرجاء إدخال مفتاح API أولاً."},
    "chat_intro_bot": {
        "en": "Hi, I'm the SISU AI companion. I'm here to listen — what's on your mind today?",
        "ar": "أهلاً، أنا مساعد سيسو الذكي. أنا هنا لأستمع إليك — بماذا تفكر اليوم؟",
    },
    "crisis_chat_reply": {
        "en": "It sounds like you might be in a lot of pain right now, and I want you to be safe. "
              "Please contact the hotline below immediately, or reach out to a trusted person or your doctor on SISU.",
        "ar": "يبدو أنك تمر بألم كبير الآن، وأريدك أن تكون بأمان. "
              "من فضلك تواصل مع الخط الساخن أدناه فورًا، أو تحدث مع شخص تثق به أو طبيبك على سيسو."
    },

    # ---- new: doctor/religious note when opening a chat ----
    "chat_with": {"en": "Chat with", "ar": "الدردشة مع"},
}


def T(key, lang):
    return TEXT.get(key, {}).get(lang, key)


# --------------------------------------------------------------------------
# Assessment questions (verbatim from the clinical questionnaire supplied)
# --------------------------------------------------------------------------

LIKERT_OPTIONS = [
    {"en": "Never", "ar": "أبدًا"},
    {"en": "Rarely", "ar": "نادرًا"},
    {"en": "Sometimes", "ar": "أحيانًا"},
    {"en": "Often", "ar": "غالبًا"},
    {"en": "Always", "ar": "دائمًا"},
]

STAGES = [
    {
        "id": "stage1",
        "title": {"en": "Stage 1: General Screening", "ar": "المرحلة 1: الفحص العام"},
        "questions": [
            {
                "id": "q1",
                "text": {"en": "How many hours do you sleep daily?", "ar": "كم ساعة تنام يوميًا؟"},
                "options": [
                    {"en": "Less than 4 hours", "ar": "أقل من 4 ساعات"},
                    {"en": "4-6 hours", "ar": "من 4 إلى 6 ساعات"},
                    {"en": "6-8 hours", "ar": "من 6 إلى 8 ساعات"},
                    {"en": "More than 8 hours", "ar": "أكثر من 8 ساعات"},
                ],
            },
            {
                "id": "q2",
                "text": {"en": "How often do you spend time with friends or family?",
                         "ar": "كم مرة تقضي وقتًا مع العائلة أو الأصدقاء؟"},
                "options": [
                    {"en": "Daily", "ar": "يوميًا"},
                    {"en": "Several times a week", "ar": "عدة مرات أسبوعيًا"},
                    {"en": "Rarely", "ar": "نادرًا"},
                    {"en": "Almost never", "ar": "تقريبًا أبدًا"},
                ],
            },
            {
                "id": "q3",
                "text": {"en": "Do you still enjoy activities you used to like?",
                         "ar": "هل ما زلت تستمتع بالأنشطة التي كنت تحبها سابقًا؟"},
                "options": LIKERT_OPTIONS[::-1],
            },
            {
                "id": "q4",
                "text": {"en": "Do you feel overwhelmed by study or work responsibilities?",
                         "ar": "هل تشعر بضغط كبير بسبب الدراسة أو العمل؟"},
                "options": LIKERT_OPTIONS,
            },
            {
                "id": "q5",
                "text": {"en": "Have you recently experienced a major emotional event?",
                         "ar": "هل مررت مؤخرًا بحدث مؤثر نفسيًا؟"},
                "options": [
                    {"en": "Relationship Breakup", "ar": "انفصال عاطفي"},
                    {"en": "Family Problems", "ar": "مشاكل أسرية"},
                    {"en": "Loss of a Loved One", "ar": "فقدان شخص عزيز"},
                    {"en": "Academic or Work Stress", "ar": "ضغوط الدراسة أو العمل"},
                    {"en": "None of the Above", "ar": "لا شيء مما سبق"},
                ],
            },
            {
                "id": "q6",
                "text": {"en": "Do you have someone you trust and talk to when upset?",
                         "ar": "هل يوجد شخص تثق به وتتحدث معه عندما تشعر بالضيق؟"},
                "options": [
                    {"en": "Yes", "ar": "نعم"},
                    {"en": "Sometimes", "ar": "أحيانًا"},
                    {"en": "No", "ar": "لا"},
                ],
            },
        ],
    },
    {
        "id": "stage2",
        "title": {"en": "Stage 2: Emotional Attachment Assessment", "ar": "المرحلة 2: تقييم التعلق العاطفي"},
        "questions": [
            {"id": "q7", "text": {"en": "I feel comfortable depending on people close to me.",
                                   "ar": "أشعر بالراحة عند الاعتماد على الأشخاص المقربين مني."}, "options": LIKERT_OPTIONS},
            {"id": "q8", "text": {"en": "I worry about being abandoned by people I care about.",
                                   "ar": "أشعر بالقلق من أن يتركني الأشخاص الذين أهتم بهم."}, "options": LIKERT_OPTIONS},
            {"id": "q9", "text": {"en": "I find it easy to trust others.",
                                   "ar": "أجد أنه من السهل الثقة بالآخرين."}, "options": LIKERT_OPTIONS},
            {"id": "q10", "text": {"en": "I often need reassurance that people care about me.",
                                    "ar": "أحتاج كثيرًا إلى تأكيد من الآخرين أنهم يهتمون بي."}, "options": LIKERT_OPTIONS},
            {"id": "q11", "text": {"en": "I feel uncomfortable when people get emotionally close to me.",
                                    "ar": "أشعر بعدم الارتياح عندما يقترب مني الآخرون عاطفيًا."}, "options": LIKERT_OPTIONS},
            {"id": "q12", "text": {"en": "My happiness depends heavily on one specific person.",
                                    "ar": "تعتمد سعادتي بشكل كبير على شخص معين في حياتي."}, "options": LIKERT_OPTIONS},
        ],
    },
    {
        "id": "stage3",
        "title": {"en": "Stage 3: Depression & Hopelessness", "ar": "المرحلة 3: الاكتئاب واليأس"},
        "questions": [
            {"id": "q13", "text": {"en": "I often feel that the future looks hopeless.",
                                    "ar": "أشعر كثيرًا أن المستقبل يبدو بلا أمل."}, "options": LIKERT_OPTIONS},
            {"id": "q14", "text": {"en": "I have lost interest in activities I used to enjoy.",
                                    "ar": "فقدت الاهتمام بالأنشطة التي كنت أستمتع بها سابقًا."}, "options": LIKERT_OPTIONS},
            {"id": "q15", "text": {"en": "I often feel emotionally exhausted.",
                                    "ar": "أشعر بالإرهاق النفسي بشكل متكرر."}, "options": LIKERT_OPTIONS},
            {"id": "q16", "text": {"en": "I feel that nothing I do can improve my situation.",
                                    "ar": "أشعر أن أي شيء أفعله لن يحسن وضعي."}, "options": LIKERT_OPTIONS},
            {"id": "q17", "text": {"en": "I frequently feel sad or empty.",
                                    "ar": "أشعر بالحزن أو الفراغ بشكل متكرر."}, "options": LIKERT_OPTIONS},
        ],
    },
    {
        "id": "stage4",
        "title": {"en": "Stage 4: Anxiety Assessment", "ar": "المرحلة 4: تقييم القلق"},
        "questions": [
            {"id": "q18", "text": {"en": "I often worry excessively about my relationships.",
                                    "ar": "أقلق كثيرًا وبشكل مبالغ فيه بشأن علاقاتي."}, "options": LIKERT_OPTIONS},
            {"id": "q19", "text": {"en": "I find it difficult to relax.",
                                    "ar": "أجد صعوبة في الاسترخاء."}, "options": LIKERT_OPTIONS},
            {"id": "q20", "text": {"en": "I overthink situations and conversations.",
                                    "ar": "أفكر بشكل زائد في المواقف والمحادثات."}, "options": LIKERT_OPTIONS},
            {"id": "q21", "text": {"en": "I frequently fear rejection.",
                                    "ar": "أشعر بالخوف المتكرر من الرفض."}, "options": LIKERT_OPTIONS},
        ],
    },
    {
        "id": "stage5",
        "title": {"en": "Stage 5: Social Support", "ar": "المرحلة 5: الدعم الاجتماعي"},
        "questions": [
            {"id": "q22", "text": {"en": "I have someone I can talk to when I feel upset.",
                                    "ar": "يوجد شخص يمكنني التحدث معه عندما أشعر بالضيق."}, "options": LIKERT_OPTIONS},
            {"id": "q23", "text": {"en": "I feel supported by my family or friends.",
                                    "ar": "أشعر أن عائلتي أو أصدقائي يقدمون لي الدعم."}, "options": LIKERT_OPTIONS},
            {"id": "q24", "text": {"en": "I feel alone even when surrounded by people.",
                                    "ar": "أشعر بالوحدة حتى عندما أكون محاطًا بالناس."}, "options": LIKERT_OPTIONS},
        ],
    },
    {
        "id": "stage6",
        "title": {"en": "Stage 6: Wellbeing & Safety Screening", "ar": "المرحلة 6: تقييم السلامة والعافية"},
        "questions": [
            {"id": "q25", "text": {"en": "Sometimes I feel that life is not worth living.",
                                    "ar": "أشعر أحيانًا أن الحياة لا تستحق أن تُعاش."}, "options": LIKERT_OPTIONS},
            {"id": "q26", "text": {"en": "I often wish I could disappear or escape from everything.",
                                    "ar": "أتمنى أحيانًا أن أختفي أو أهرب من كل شيء."}, "options": LIKERT_OPTIONS},
            {"id": "q27", "text": {"en": "I feel like a burden to others.",
                                    "ar": "أشعر أنني عبء على الآخرين."}, "options": LIKERT_OPTIONS},
            {"id": "q28", "text": {"en": "I have thought about hurting myself.",
                                    "ar": "فكرت في إيذاء نفسي."}, "options": LIKERT_OPTIONS},
            {"id": "q29", "text": {"en": "I have had thoughts about ending my life.",
                                    "ar": "راودتني أفكار حول إنهاء حياتي."}, "options": LIKERT_OPTIONS},
        ],
    },
]

# Questions whose two highest-severity Likert answers should trigger the
# safety / hotline banner immediately after submission.
SAFETY_QUESTION_IDS = {"q25", "q26", "q27", "q28", "q29"}
HIGH_SEVERITY_LABELS = {"Often", "Always"}


# --------------------------------------------------------------------------
# Crisis-language safety net shared by the AI chatbot (ai_chat.py) and the
# offline fallback below. This is intentionally simple keyword matching -
# it is NOT a clinical detector, just a safety net that always prefers to
# show the hotline over sending a risky message to an external API.
# --------------------------------------------------------------------------

CRISIS_KEYWORDS_EN = [
    "suicide", "kill myself", "end my life", "want to die", "self harm",
    "self-harm", "hurt myself", "no reason to live", "better off dead",
]
CRISIS_KEYWORDS_AR = [
    "انتحار", "اقتل نفسي", "أنهي حياتي", "اؤذي نفسي", "أريد أن أموت",
    "لا فائدة من حياتي", "أفضل أن أموت",
]


# --------------------------------------------------------------------------
# Local, offline, rule-based chatbot - used automatically whenever the
# internet-connected AI (ai_chat.py) is unavailable (no API key set, no
# internet connection, or the request failed/timed out).
# --------------------------------------------------------------------------

BOT_RESPONSES_EN = [
    "I hear you. Can you tell me a bit more about how you're feeling?",
    "That sounds difficult. You're not alone in this.",
    "Thank you for sharing that with me. What usually helps you feel a little better?",
    "It's okay to feel this way. Have you been able to talk to your doctor about it?",
    "I'm running in offline mode right now, but a real doctor or counselor on SISU can help you further.",
]
BOT_RESPONSES_AR = [
    "أفهم شعورك. هل يمكنك أن تخبرني أكثر عن شعورك الآن؟",
    "يبدو هذا صعبًا. أنت لست وحدك في هذا.",
    "شكرًا لمشاركتي هذا. ما الذي يساعدك عادة على الشعور بتحسن؟",
    "من الطبيعي أن تشعر بهذا. هل تحدثت مع طبيبك بشأن ذلك؟",
    "أنا أعمل الآن في وضع بدون اتصال، لكن يمكن لطبيب أو مستشار حقيقي على سيسو مساعدتك أكثر.",
]


def bot_reply(lang, turn_index):
    pool = BOT_RESPONSES_EN if lang == "en" else BOT_RESPONSES_AR
    return pool[turn_index % len(pool)]
