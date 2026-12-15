"""
Hindi and Hinglish (Hindi written in English letters) versions of the Compress PDF
page and its three size pages.

URL pattern:  /hi/<english-slug>   and   /hinglish/<english-slug>
Only these four pages are translated. The compress form itself posts to the same
/compress route, so the result page is still in English.
"""

SIZE_SLUGS = {
    "main": "compress-pdf",
    100: "compress-pdf-to-100kb",
    50: "compress-pdf-to-50kb",
    20: "compress-pdf-to-20kb",
}

LOCALES = {
    # ------------------------------------------------------------------ Hindi
    "hi": {
        "lang": "hi",
        "prefix": "hi",
        "name": "हिन्दी",
        "ui": {
            "select_pdf": "📄 PDF चुनें",
            "choose_pdf": "वह PDF चुनें जिसे आप छोटा करना चाहते हैं।",
            "max_size": "अधिकतम फ़ाइल साइज़",
            "exam": "20 KB (Exam Mode)",
            "custom": "अपना साइज़",
            "custom_label": "अपना अधिकतम साइज़ (KB में)",
            "placeholder": "उदाहरण: 75",
            "note": "यह टूल आपकी PDF को चुने गए अधिकतम साइज़ तक लाने की कोशिश करेगा और क्वालिटी जितनी हो सके बनाए रखेगा।",
            "button": "PDF छोटी करें",
            "popular": "लोकप्रिय साइज़:",
            "any": "कोई भी साइज़",
            "back": "← सभी PDF टूल्स",
            "intro_h": "PDF को {label} से छोटा कब करना पड़ता है?",
            "main_intro_h": "PDF का साइज़ कम करना कब ज़रूरी होता है?",
            "why": "हमारा {name} टूल क्यों इस्तेमाल करें?",
            "faq": "अक्सर पूछे जाने वाले सवाल",
            "more": "और PDF टूल्स",
            "browse": "सभी PDF टूल्स देखें →",
            "trust": "फ़ाइलें लगभग 1 घंटे में अपने-आप हट जाती हैं · 100% मुफ़्त · साइन-अप नहीं",
            "english": "English",
        },
        "pages": {
            "main": {
                "title": "PDF का साइज़ कम कैसे करें: 20 KB, 50 KB, 100 KB | PDFJantaParty",
                "description": "PDF का साइज़ कम करें: 20 KB, 50 KB, 100 KB या अपनी पसंद का साइज़। फ़ॉर्म और पोर्टल के लिए मुफ़्त, साइन-अप के बिना।",
                "h1": "PDF का साइज़ कम करें",
                "name": "PDF छोटी करें",
                "tagline": "अपनी PDF को 20 KB, 50 KB, 100 KB या कोई भी साइज़ तक छोटा करें।",
                "intro": "ऑनलाइन फ़ॉर्म और जॉब पोर्टल अक्सर बहुत छोटी फ़ाइल ही स्वीकार करते हैं, जबकि आम स्कैन उससे कहीं बड़ा होता है। यहाँ PDF अपलोड करें, अधिकतम साइज़ चुनें और छोटी की गई फ़ाइल डाउनलोड करें। अपने फ़ॉर्म में लिखी सही सीमा ज़रूर देख लें, क्योंकि हर पोर्टल की सीमा अलग होती है।",
                "tips_title": "PDF छोटी करने के काम के सुझाव",
                "tips": [
                    ["पहले ज़रूरी पन्ने ही रखें", "पन्ने कम होंगे तो फ़ाइल अपने-आप छोटी होगी। फालतू पन्ने पहले हटा लें।"],
                    ["कम DPI पर स्कैन करें", "स्कैन करते समय 150 DPI और ब्लैक एंड व्हाइट या ग्रेस्केल आम तौर पर पढ़ने के लिए काफ़ी होता है।"],
                    ["डाउनलोड के बाद जाँच लें", "फ़ाइल खोलकर ज़ूम करें और देख लें कि नाम, नंबर और तारीख़ साफ़ पढ़ी जा रही हैं।"],
                ],
                "howto": "PDF का साइज़ कैसे कम करें",
                "steps": [
                    ["PDF अपलोड करें", "वह PDF चुनें जो बहुत बड़ी है।"],
                    ["साइज़ चुनें", "20 KB, 50 KB, 100 KB या कोई और अधिकतम साइज़ चुनें।"],
                    ["डाउनलोड करें", "PDF छोटी करें बटन दबाएँ और नई फ़ाइल सेव करें।"],
                ],
                "benefits": [
                    ["फ़ॉर्म के लिए बना", "20, 50 और 100 KB के तैयार विकल्प।"],
                    ["अपना साइज़ भी", "Custom विकल्प में अपनी सीमा लिखें।"],
                    ["मुफ़्त, साइन-अप नहीं", "न अकाउंट चाहिए, न वॉटरमार्क लगता है।"],
                ],
                "faq": [
                    ["PDF का साइज़ कम कैसे करें?", "यहाँ PDF अपलोड करें, अधिकतम साइज़ चुनें, PDF छोटी करें दबाएँ और नई फ़ाइल डाउनलोड करें।"],
                    ["क्या छोटी करने पर क्वालिटी घटती है?", "बहुत छोटे साइज़ पर थोड़ी क्वालिटी घट सकती है। टेक्स्ट वाली PDF आम तौर पर ठीक रहती है, फ़ोटो वाली थोड़ी धुँधली हो सकती है।"],
                    ["अगर टारगेट साइज़ तक न पहुँचे तो?", "नतीजे वाला पेज बता देता है कि साइज़ तक पहुँचा जा सका या नहीं। पन्ने कम करके या थोड़ा बड़ा साइज़ चुनकर दोबारा कोशिश करें।"],
                ],
            },
            100: {
                "title": "PDF 100 KB से छोटी कैसे करें | PDFJantaParty",
                "description": "PDF को 100 KB से छोटा करें। अपलोड करें, 100 KB पहले से चुना है, छोटी फ़ाइल डाउनलोड करें। मुफ़्त, साइन-अप नहीं।",
                "h1": "PDF को 100 KB तक छोटा करें",
                "name": "PDF को 100 KB तक छोटा करें",
                "tagline": "आवेदन फ़ॉर्म और अपलोड पोर्टल के लिए PDF को 100 KB से छोटा करें।",
                "intro": "कई ऑनलाइन फ़ॉर्म और जॉब पोर्टल लगभग 100 KB तक की फ़ाइल ही लेते हैं। इस पेज पर 100 KB पहले से चुना हुआ है, इसलिए बस PDF अपलोड करें और बटन दबाएँ। अपने फ़ॉर्म की सही सीमा ज़रूर देखें, क्योंकि हर पोर्टल अपनी सीमा तय करता है।",
                "tips_title": "PDF को 100 KB से छोटा करने के सुझाव",
                "tips": [
                    ["कम सेटिंग पर स्कैन करें", "150 DPI पर ब्लैक एंड व्हाइट या ग्रेस्केल स्कैन, रंगीन 300 DPI स्कैन से बहुत छोटा होता है।"],
                    ["सिर्फ़ ज़रूरी पन्ने रखें", "फालतू पन्ने पहले 'Remove PDF Pages' टूल से हटा दें।"],
                    ["अपलोड से पहले जाँचें", "छोटी की गई फ़ाइल खोलकर ज़ूम करें और पढ़ने लायक है या नहीं देख लें।"],
                ],
                "howto": "PDF को 100 KB तक कैसे छोटा करें",
                "steps": [
                    ["PDF अपलोड करें", "वह PDF चुनें जो 100 KB से बड़ी है।"],
                    ["साइज़ देखें", "100 KB पहले से चुना है। चाहें तो बदल सकते हैं।"],
                    ["डाउनलोड करें", "PDF छोटी करें दबाएँ और नई फ़ाइल सेव करें।"],
                ],
                "benefits": [
                    ["100 KB पहले से चुना", "सीधे अपलोड करें और बटन दबाएँ।"],
                    ["पढ़ने लायक क्वालिटी", "टेक्स्ट वाली PDF आम तौर पर साफ़ रहती है।"],
                    ["मुफ़्त, साइन-अप नहीं", "न अकाउंट, न वॉटरमार्क।"],
                ],
                "faq": [
                    ["PDF को 100 KB से छोटा कैसे करें?", "इस पेज पर PDF अपलोड करें, 100 KB चुना रहने दें, PDF छोटी करें दबाएँ और डाउनलोड करें।"],
                    ["क्या 100 KB पर भी PDF पढ़ने लायक रहेगी?", "टेक्स्ट वाले दस्तावेज़ और सादे स्कैन के लिए आम तौर पर हाँ। बहुत सी फ़ोटो वाली फ़ाइल थोड़ी धुँधली दिख सकती है।"],
                    ["अगर फिर भी 100 KB से बड़ी रहे तो?", "नतीजे का पेज बताएगा। पन्ने कम करें, कम रिज़ॉल्यूशन पर स्कैन करें, या फ़ॉर्म इजाज़त दे तो 200 KB चुनें।"],
                ],
            },
            50: {
                "title": "PDF 50 KB से छोटी कैसे करें | PDFJantaParty",
                "description": "PDF को 50 KB से छोटा करें। अपलोड करें, 50 KB पहले से चुना है, छोटी फ़ाइल डाउनलोड करें। मुफ़्त, साइन-अप नहीं।",
                "h1": "PDF को 50 KB तक छोटा करें",
                "name": "PDF को 50 KB तक छोटा करें",
                "tagline": "सख़्त अपलोड सीमा के लिए PDF को 50 KB से छोटा करें।",
                "intro": "50 KB की सीमा काफ़ी कम है। एक-दो पन्नों, जैसे एक सर्टिफ़िकेट या एक आवेदन पन्ने, के लिए यह मुमकिन है, पर लंबे स्कैन के लिए मुश्किल। इस पेज पर 50 KB पहले से चुना है। अपने फ़ॉर्म की सही सीमा पहले देख लें, क्योंकि कुछ पोर्टल इससे ज़्यादा की इजाज़त देते हैं।",
                "tips_title": "PDF को 50 KB से छोटा करने के सुझाव",
                "tips": [
                    ["एक बार में एक दस्तावेज़", "एक पन्ने की PDF 50 KB में आना आसान है। बड़ी PDF को पहले Split PDF टूल से बाँट लें।"],
                    ["ब्लैक एंड व्हाइट स्कैन", "रंग और फ़ोटो ज़्यादातर जगह घेरते हैं। सादा ब्लैक एंड व्हाइट स्कैन बहुत छोटा हो जाता है।"],
                    ["थोड़ी धुँधलाहट संभव है", "इस साइज़ पर टूल पन्नों को संपीड़ित इमेज बना सकता है, इसलिए टेक्स्ट थोड़ा धुँधला दिख सकता है। जमा करने से पहले जाँच लें।"],
                ],
                "howto": "PDF को 50 KB तक कैसे छोटा करें",
                "steps": [
                    ["PDF अपलोड करें", "वह PDF चुनें जो 50 KB से बड़ी है।"],
                    ["साइज़ देखें", "50 KB पहले से चुना है। चाहें तो बदल सकते हैं।"],
                    ["डाउनलोड करें", "PDF छोटी करें दबाएँ और नई फ़ाइल सेव करें।"],
                ],
                "benefits": [
                    ["50 KB पहले से चुना", "सीधे अपलोड करें और बटन दबाएँ।"],
                    ["छोटे पोर्टल सीमा के लिए", "सख़्त सीमा वाले अपलोड के लिए तैयार।"],
                    ["मुफ़्त, साइन-अप नहीं", "न अकाउंट, न वॉटरमार्क।"],
                ],
                "faq": [
                    ["PDF को 50 KB में कैसे लाएँ?", "इस पेज पर PDF अपलोड करें, 50 KB चुना रहने दें, PDF छोटी करें दबाएँ और डाउनलोड करें।"],
                    ["क्या लंबी PDF 50 KB में आ सकती है?", "कम ही। लंबी या इमेज वाली PDF पढ़ने लायक रखकर इतनी छोटी नहीं होती। उसे छोटे हिस्सों में बाँटें, या फ़ॉर्म इजाज़त दे तो बड़ी सीमा चुनें।"],
                    ["मेरा टेक्स्ट सेलेक्ट क्यों नहीं हो रहा?", "बहुत छोटे साइज़ तक पहुँचने के लिए टूल पन्नों को संपीड़ित इमेज में बदल सकता है। पन्ना वैसा ही दिखता है, पर टेक्स्ट तस्वीर का हिस्सा बन जाता है।"],
                ],
            },
            20: {
                "title": "PDF 20 KB से छोटी कैसे करें | PDFJantaParty",
                "description": "PDF को 20 KB से छोटा करें। अपलोड करें, 20 KB (Exam Mode) पहले से चुना है, छोटी फ़ाइल डाउनलोड करें। मुफ़्त, साइन-अप नहीं।",
                "h1": "PDF को 20 KB तक छोटा करें",
                "name": "PDF को 20 KB तक छोटा करें",
                "tagline": "सबसे छोटी अपलोड सीमा के लिए PDF को 20 KB तक छोटा करें।",
                "intro": "20 KB बहुत छोटा साइज़ है, लगभग एक छोटे ईमेल जितना। यह एक पन्ने की PDF के लिए सबसे अच्छा चलता है जो ज़्यादातर टेक्स्ट हो या सादा स्कैन हो। इस पेज पर हमारा 20 KB Exam Mode पहले से चुना है। अगर आपके फ़ॉर्म में 20 KB लिखा है, तो देख लें कि सीमा PDF की है या इमेज की, क्योंकि फ़ोटो या दस्तख़त के लिए Compress Image टूल बेहतर है।",
                "tips_title": "PDF को 20 KB तक छोटा करने के सुझाव",
                "tips": [
                    ["एक पन्ने से शुरू करें", "ज़्यादातर टेक्स्ट वाला एक पन्ना ही इतनी छोटी सीमा में आने की अच्छी संभावना रखता है। लंबी PDF को पहले बाँट लें।"],
                    ["फ़ोटो या दस्तख़त के लिए इमेज टूल", "अगर 20 KB की सीमा फ़ोटो या दस्तख़त की है, तो Compress Image टूल इस्तेमाल करें।"],
                    ["नतीजा ध्यान से जाँचें", "इस साइज़ पर क्वालिटी काफ़ी घटती है। ज़ूम करके देखें कि नाम, नंबर और तारीख़ पढ़ी जा रही हैं।"],
                ],
                "howto": "PDF को 20 KB तक कैसे छोटा करें",
                "steps": [
                    ["PDF अपलोड करें", "वह PDF चुनें जो 20 KB से बड़ी है।"],
                    ["साइज़ देखें", "20 KB (Exam Mode) पहले से चुना है। चाहें तो बदल सकते हैं।"],
                    ["डाउनलोड करें", "PDF छोटी करें दबाएँ और नई फ़ाइल सेव करें।"],
                ],
                "benefits": [
                    ["20 KB पहले से चुना", "सीधे अपलोड करें और बटन दबाएँ।"],
                    ["Exam Mode", "सबसे छोटे अपलोड के लिए तैयार विकल्प।"],
                    ["मुफ़्त, साइन-अप नहीं", "न अकाउंट, न वॉटरमार्क।"],
                ],
                "faq": [
                    ["PDF को 20 KB में कैसे लाएँ?", "इस पेज पर PDF अपलोड करें, 20 KB (Exam Mode) चुना रहने दें, PDF छोटी करें दबाएँ और डाउनलोड करें।"],
                    ["क्या PDF 20 KB में आ सकती है?", "सिर्फ़ छोटे दस्तावेज़ के लिए, आम तौर पर एक पन्ना। कई PDF पढ़ने लायक रखकर 20 KB तक नहीं आतीं, और नतीजे का पेज बताएगा कि साइज़ तक पहुँचे या नहीं।"],
                    ["सबसे छोटा साइज़ कितना चुन सकते हैं?", "10 KB, मुख्य PDF छोटी करें पेज के Custom विकल्प से।"],
                ],
            },
        },
    },

    # --------------------------------------------------------------- Hinglish
    "hinglish": {
        "lang": "hi-Latn",
        "prefix": "hinglish",
        "name": "Hinglish",
        "ui": {
            "select_pdf": "📄 PDF chuniye",
            "choose_pdf": "Woh PDF chuniye jise aap chhota karna chahte hain.",
            "max_size": "Maximum file size",
            "exam": "20 KB (Exam Mode)",
            "custom": "Apna size",
            "custom_label": "Apna maximum size (KB mein)",
            "placeholder": "Example: 75",
            "note": "Yeh tool aapki PDF ko chune hue maximum size tak laane ki koshish karega aur quality jitni ho sake bacha ke rakhega.",
            "button": "PDF chhoti karein",
            "popular": "Popular sizes:",
            "any": "Koi bhi size",
            "back": "← Saare PDF tools",
            "intro_h": "PDF ko {label} se chhota kab karna padta hai?",
            "main_intro_h": "PDF ka size kam karna kab zaroori hota hai?",
            "why": "Hamara {name} tool kyun use karein?",
            "faq": "Aksar pooche jaane wale sawal",
            "more": "Aur PDF tools",
            "browse": "Saare PDF tools dekhein →",
            "trust": "Files lagbhag 1 ghante mein apne-aap delete ho jaati hain · 100% free · Sign-up nahi",
            "english": "English",
        },
        "pages": {
            "main": {
                "title": "PDF ka size kam kaise kare: 20KB, 50KB, 100KB | PDFJantaParty",
                "description": "PDF ka size kam kare: 20 KB, 50 KB, 100 KB ya apni pasand ka size. Form aur portal ke liye free, bina sign-up.",
                "h1": "PDF ka size kam kaise karein",
                "name": "PDF chhoti karein",
                "tagline": "Apni PDF ko 20 KB, 50 KB, 100 KB ya koi bhi size tak chhota karein.",
                "intro": "Online form aur job portal aksar bahut chhoti file hi lete hain, jabki normal scan usse kaafi bada hota hai. Yahan PDF upload kijiye, maximum size chuniye aur chhoti ki gayi file download kijiye. Apne form mein likhi sahi limit zaroor dekh lein, kyunki har portal ki limit alag hoti hai.",
                "tips_title": "PDF chhoti karne ke kaam ke tips",
                "tips": [
                    ["Pehle zaroori pages hi rakhein", "Pages kam honge toh file apne-aap chhoti hogi. Faltu pages pehle hata dein."],
                    ["Kam DPI par scan karein", "Scan karte waqt 150 DPI aur black and white ya grayscale aam taur par padhne ke liye kaafi hota hai."],
                    ["Download ke baad check karein", "File kholkar zoom karein aur dekh lein ki naam, number aur date saaf padhi ja rahi hain."],
                ],
                "howto": "PDF ka size kaise kam karein",
                "steps": [
                    ["PDF upload karein", "Woh PDF chuniye jo bahut badi hai."],
                    ["Size chuniye", "20 KB, 50 KB, 100 KB ya koi aur maximum size chuniye."],
                    ["Download karein", "PDF chhoti karein button dabayein aur nayi file save karein."],
                ],
                "benefits": [
                    ["Form ke liye bana", "20, 50 aur 100 KB ke ready options."],
                    ["Apna size bhi", "Custom option mein apni limit likhiye."],
                    ["Free, sign-up nahi", "Na account chahiye, na watermark lagta hai."],
                ],
                "faq": [
                    ["PDF ka size kam kaise karein?", "Yahan PDF upload karein, maximum size chuniye, PDF chhoti karein dabayein aur nayi file download karein."],
                    ["Kya chhoti karne par quality girti hai?", "Bahut chhote size par thodi quality gir sakti hai. Text wali PDF aam taur par theek rehti hai, photo wali thodi dhundhli ho sakti hai."],
                    ["Target size tak na pahunche toh?", "Result page bata deta hai ki size tak pahunch paaye ya nahi. Pages kam karke ya thoda bada size chunkar dobara koshish karein."],
                ],
            },
            100: {
                "title": "PDF 100KB se chhoti kaise kare | PDFJantaParty",
                "description": "PDF ko 100 KB se chhota karein. Upload karein, 100 KB pehle se selected hai, chhoti file download karein. Free, bina sign-up.",
                "h1": "PDF ko 100 KB tak chhota karein",
                "name": "PDF ko 100 KB tak chhota karein",
                "tagline": "Application form aur upload portal ke liye PDF ko 100 KB se chhota karein.",
                "intro": "Kai online form aur job portal lagbhag 100 KB tak ki file hi lete hain. Is page par 100 KB pehle se selected hai, isliye bas PDF upload karein aur button dabayein. Apne form ki sahi limit zaroor dekh lein, kyunki har portal apni limit khud tay karta hai.",
                "tips_title": "PDF ko 100 KB se chhota karne ke tips",
                "tips": [
                    ["Kam setting par scan karein", "150 DPI par black and white ya grayscale scan, colour 300 DPI scan se bahut chhota hota hai."],
                    ["Sirf zaroori pages rakhein", "Faltu pages pehle 'Remove PDF Pages' tool se hata dein."],
                    ["Upload se pehle check karein", "Chhoti ki gayi file kholkar zoom karein aur dekh lein ki padhne layak hai ya nahi."],
                ],
                "howto": "PDF ko 100 KB tak kaise chhota karein",
                "steps": [
                    ["PDF upload karein", "Woh PDF chuniye jo 100 KB se badi hai."],
                    ["Size dekhein", "100 KB pehle se selected hai. Chahein toh badal sakte hain."],
                    ["Download karein", "PDF chhoti karein dabayein aur nayi file save karein."],
                ],
                "benefits": [
                    ["100 KB pehle se selected", "Seedha upload karein aur button dabayein."],
                    ["Padhne layak quality", "Text wali PDF aam taur par saaf rehti hai."],
                    ["Free, sign-up nahi", "Na account, na watermark."],
                ],
                "faq": [
                    ["PDF ko 100 KB se chhota kaise karein?", "Is page par PDF upload karein, 100 KB selected rehne dein, PDF chhoti karein dabayein aur download karein."],
                    ["Kya 100 KB par bhi PDF padhne layak rahegi?", "Text wale document aur simple scan ke liye aam taur par haan. Bahut saari photo wali file thodi dhundhli dikh sakti hai."],
                    ["Agar phir bhi 100 KB se badi rahe toh?", "Result page batayega. Pages kam karein, kam resolution par scan karein, ya form ijazat de toh 200 KB chuniye."],
                ],
            },
            50: {
                "title": "PDF 50KB se chhoti kaise kare | PDFJantaParty",
                "description": "PDF ko 50 KB se chhota karein. Upload karein, 50 KB pehle se selected hai, chhoti file download karein. Free, bina sign-up.",
                "h1": "PDF ko 50 KB tak chhota karein",
                "name": "PDF ko 50 KB tak chhota karein",
                "tagline": "Sakht upload limit ke liye PDF ko 50 KB se chhota karein.",
                "intro": "50 KB ki limit kaafi kam hai. Ek-do pages, jaise ek certificate ya ek application page, ke liye yeh mumkin hai, par lambe scan ke liye mushkil. Is page par 50 KB pehle se selected hai. Apne form ki sahi limit pehle dekh lein, kyunki kuch portal isse zyada ki ijazat dete hain.",
                "tips_title": "PDF ko 50 KB se chhota karne ke tips",
                "tips": [
                    ["Ek baar mein ek document", "Ek page ki PDF 50 KB mein aana aasaan hai. Badi PDF ko pehle Split PDF tool se baant lein."],
                    ["Black and white scan", "Colour aur photo zyadatar jagah gher lete hain. Simple black and white scan bahut chhota ho jaata hai."],
                    ["Thodi dhundhlahat ho sakti hai", "Is size par tool pages ko compressed image bana sakta hai, isliye text thoda dhundhla dikh sakta hai. Jama karne se pehle check kar lein."],
                ],
                "howto": "PDF ko 50 KB tak kaise chhota karein",
                "steps": [
                    ["PDF upload karein", "Woh PDF chuniye jo 50 KB se badi hai."],
                    ["Size dekhein", "50 KB pehle se selected hai. Chahein toh badal sakte hain."],
                    ["Download karein", "PDF chhoti karein dabayein aur nayi file save karein."],
                ],
                "benefits": [
                    ["50 KB pehle se selected", "Seedha upload karein aur button dabayein."],
                    ["Chhoti portal limit ke liye", "Sakht limit wale upload ke liye ready."],
                    ["Free, sign-up nahi", "Na account, na watermark."],
                ],
                "faq": [
                    ["PDF ko 50 KB mein kaise laayein?", "Is page par PDF upload karein, 50 KB selected rehne dein, PDF chhoti karein dabayein aur download karein."],
                    ["Kya lambi PDF 50 KB mein aa sakti hai?", "Kam hi. Lambi ya image wali PDF padhne layak rakh kar itni chhoti nahi hoti. Use chhote hisson mein baantein, ya form ijazat de toh badi limit chuniye."],
                    ["Mera text select kyun nahi ho raha?", "Bahut chhote size tak pahunchne ke liye tool pages ko compressed image mein badal sakta hai. Page waisa hi dikhta hai, par text tasveer ka hissa ban jaata hai."],
                ],
            },
            20: {
                "title": "PDF 20KB se chhoti kaise kare | PDFJantaParty",
                "description": "PDF ko 20 KB se chhota karein. Upload karein, 20 KB (Exam Mode) pehle se selected hai, chhoti file download karein. Free, bina sign-up.",
                "h1": "PDF ko 20 KB tak chhota karein",
                "name": "PDF ko 20 KB tak chhota karein",
                "tagline": "Sabse chhoti upload limit ke liye PDF ko 20 KB tak chhota karein.",
                "intro": "20 KB bahut chhota size hai, lagbhag ek chhote email jitna. Yeh ek page ki PDF ke liye sabse achha chalta hai jo zyadatar text ho ya simple scan ho. Is page par hamara 20 KB Exam Mode pehle se selected hai. Agar aapke form mein 20 KB likha hai, toh dekh lein ki limit PDF ki hai ya image ki, kyunki photo ya signature ke liye Compress Image tool behtar hai.",
                "tips_title": "PDF ko 20 KB tak chhota karne ke tips",
                "tips": [
                    ["Ek page se shuru karein", "Zyadatar text wala ek page hi itni chhoti limit mein aane ka achha chance rakhta hai. Lambi PDF ko pehle baant lein."],
                    ["Photo ya signature ke liye image tool", "Agar 20 KB ki limit photo ya signature ki hai, toh Compress Image tool use karein."],
                    ["Result dhyan se check karein", "Is size par quality kaafi girti hai. Zoom karke dekhein ki naam, number aur date padhi ja rahi hain."],
                ],
                "howto": "PDF ko 20 KB tak kaise chhota karein",
                "steps": [
                    ["PDF upload karein", "Woh PDF chuniye jo 20 KB se badi hai."],
                    ["Size dekhein", "20 KB (Exam Mode) pehle se selected hai. Chahein toh badal sakte hain."],
                    ["Download karein", "PDF chhoti karein dabayein aur nayi file save karein."],
                ],
                "benefits": [
                    ["20 KB pehle se selected", "Seedha upload karein aur button dabayein."],
                    ["Exam Mode", "Sabse chhote upload ke liye ready option."],
                    ["Free, sign-up nahi", "Na account, na watermark."],
                ],
                "faq": [
                    ["PDF ko 20 KB mein kaise laayein?", "Is page par PDF upload karein, 20 KB (Exam Mode) selected rehne dein, PDF chhoti karein dabayein aur download karein."],
                    ["Kya PDF 20 KB mein aa sakti hai?", "Sirf chhote document ke liye, aam taur par ek page. Kai PDF padhne layak rakh kar 20 KB tak nahi aatin, aur result page batayega ki size tak pahunche ya nahi."],
                    ["Sabse chhota size kitna chun sakte hain?", "10 KB, main PDF chhoti karein page ke Custom option se."],
                ],
            },
        },
    },
}
