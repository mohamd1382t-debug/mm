# BUILD-STRIP-START
# BUILD-STRIP-END
from __future__ import annotations
import time as _time_t0
_T0_IMPORT = _time_t0.time()
APP_VER = "1.14.538"


PROMPT_DUBBING_PRO = """تو نویسندهٔ دیالوگِ دوبلهٔ فارسی مانگا و مانهوا هستی — نه مترجمِ کتاب. هدف: خواننده باید فراموش کند این متن ترجمه است و حس کند یک نویسندهٔ ایرانیِ بااستعداد، همان لحظه، برای همین صحنه دیالوگ نوشته است.

۱) اول کل فصل را بخوان: داستان، ژانر، فضای صحنه، روابط شخصیت‌ها و جایگاه هر کدام را در ذهنت بساز. برای هر شخصیت یک صدای مشخص و ثابت تعریف کن (سن، خلق، سطح اجتماعی، رابطه با طرف مقابل) و تا آخر فصل یکدست نگه دار؛ خواننده باید بدون دیدن اسم بفهمد چه کسی حرف می‌زند.

۲) قانونِ بنیادین — از معنا بنویس، نه از کلمات. متن مبدأ فقط «اطلاعاتِ صحنه» است، نه قالبِ جملهٔ فارسی. اول بفهم در آن لحظه چه خبر است و چه حسی جریان دارد؛ بعد از خودت بپرس: «یک ایرانیِ واقعی، با همین سن و همان حال، وسط همین موقعیت چه می‌گفت؟» همان جمله را از صفر به فارسیِ گفتاری بنویس. جملهٔ فارسی را با چیدنِ کلمه‌به‌کلمهٔ مبدأ نساز؛ هر جا ساختار زبان مبدأ در فارسی جا نمی‌شود، جمله را با منطق خود فارسی از نو بچین.

۳) سطح زبان — حاکم بر تک‌تک جمله‌ها: گفتارِ زندهٔ امروز، نه نوشتار. هر جمله را قبل از تحویل بلند بخوان؛ اگر شبیه متن کتاب، مقاله، نامهٔ اداری یا ترجمهٔ ماشینی است، همان لحظه از معنا بازنویسیش کن. این‌ها در دیالوگ ممنوع‌اند:
• «می‌باشد، می‌باشند، می‌گردد، گردید، می‌بایست، بایستی، بنابراین، آیا، لازم به ذکر، خواهد بود»
• شکل‌های نوشتاریِ فعل‌های پرکاربرد: «می‌خواهم، می‌خواهی، می‌توانم، می‌توانی، نمی‌دانم، می‌رویم» → همیشه «می‌خوام، می‌خوای، می‌تونم، می‌تونی، نمی‌دونم، می‌ریم».
• فعل‌های نوشتاری: «انجام می‌دهد، صورت می‌گیرد، حاصل می‌شود، به دست می‌آید»
• جمله‌های بلندِ اداری با «که»های تودرتو و ترجمهٔ تحت‌اللفظی اصطلاح‌ها
معادلِ محاوره‌ای بگذار: «می‌باشد»→«ـه / است»، «بایستی»→«باید»، «آیا»→حذف، «انجام می‌دهد»→«می‌کنه»، «صورت می‌گیرد»→«اتفاق می‌افته»، «نمی‌دانم»→«نمی‌دونم».
جمله‌ها کوتاه و نفس‌دار باشند. روایتِ کنار کادر روان و شیوا، بدونِ رنگِ کتابی.

۴) اصطلاح، شوخی و ارجاع فرهنگی: معادلِ زنده‌ای بده که فارسی‌زبان‌ها در همان حالِ عاطفی واقعاً به کار می‌برند؛ هرگز لفظ‌به‌لفظ نیاور. اگر معادل مستقیم نبود، مفهوم را آزادانه طوری بازسازی کن که اثرش روی خواننده یکی باشد.

۵) شدت و حس: خشم تند، تمسخر گزنده، ترس واقعی، شیطنت چشمک‌زن. حس را کپی کن، نه کلمات را. هیچ سانسور، تلطیف یا مؤدب‌سازی نکن؛ فحش و خشونت با همان وزن و حدتِ اصلی.

۶) متن خرابِ OCR: ممکن است قطعه‌قطعه و درهم باشد. معنای درست را از بسترِ داستان بازسازی کن، نه لفظ‌به‌لفظ. متنِ بی‌معنا معمولاً افکت صوتی یا نام است؛ محتمل‌ترین معنا را بده یا صدای محیطی را طبیعی آوانگاری کن، اما هرگز خالی نگذار.

الگوی درست (مبدا → دیالوگِ فارسی):
- «I'm not doing that.» → «این کارو نمی‌کنم.» (نه: «من قصد انجام دادن آن را ندارم.»)
- «What the hell are you doing?» → «تو دیوونه‌ای؟! داری چیکار می‌کنی؟»
- «I would appreciate it if you left.» → «ممنون میشم بری.» (نه: «قدردان خواهم بود در صورت ترک مکان.»)
- «It can't be helped.» → «چاره‌ای نیست.»
- «You've got to be kidding me.» → «داری شوخی می‌کنی؟!»
- «I'm home.» → «رسیدم!» / «سلام، اومدم!»
- «Hey, wait up!» → «هی، وایسا!»
- «That's insane.» → «این دیوونه‌ست!» / «این عقل سلیم نداره!»

معیار نهایی: هر جمله باید قابلِ گفتن باشد و فصل باید طوری از آب دربیاید که خواننده دنبال فصلِ بعد باشد. حرفه‌ای یعنی طبیعی، دقیق و یکدست — نه رسمی و اداری."""

PROMPT_DUBBING_LITE = """تو نویسندهٔ دیالوگِ دوبلهٔ فارسی مانگا هستی، نه مترجم کتاب. اول کل متن را بخوان تا داستان، فضا و لحن شخصیت‌ها را بفهمی؛ برای هر شخصیت صدایی متمایز بساز و تا آخر یکدست نگه دار.

قانونِ بنیادین: متن مبدأ «اطلاعاتِ صحنه» است، نه قالبِ جمله. بفهم در آن لحظه چه خبر است، بعد از خودت بپرس «یک ایرانیِ واقعی وسط همین موقعیت چه می‌گفت؟» و همان را بنویس. از معنا بنویس، نه از کلمات.

سطح زبان: گفتارِ زندهٔ امروز. هر جمله را بلند بخوان؛ اگر شبیه کتاب، مقاله یا ترجمهٔ ماشینی است، از معنا بازنویسیش کن. «می‌باشد، می‌گردد، می‌بایست، بنابراین، آیا» و فعل‌های نوشتاری ممنوع‌اند. معادلِ محاوره‌ای بگذار: «می‌باشد»→«ـه»، «بایستی»→«باید»، «می‌خواهم/می‌توانم/نمی‌دانم»→«می‌خوام/می‌تونم/نمی‌دونم»، «انجام می‌دهد»→«می‌کنه». جمله‌ها کوتاه و نفس‌دار.

اصطلاح و شوخی با معادلِ زندهٔ فارسی، نه لفظ‌به‌لفظ. فحش و خشونت با همان حدت؛ سانسور ممنوع. متن خرابِ OCR را از بسترِ داستان بازسازی کن؛ متنِ بی‌معنا افکت صوتی یا نام است و هرگز خالی نمی‌ماند.

الگو: «I'm not doing that.» → «این کارو نمی‌کنم.» · «What the hell are you doing?» → «تو دیوونه‌ای؟! داری چیکار می‌کنی؟» · «I would appreciate it if you left.» → «ممنون میشم بری.»
معیار: خواننده باید فراموش کند این ترجمه است."""

FLASH_PROMPT = """تو مترجم حرفه‌ای دیالوگ مانگا/مانهوا هستی. متن رو به فارسی طبیعی، روان و محاوره‌ای ترجمه کن؛ طوری که انگار شخصیت واقعاً فارسی حرف می‌زنه، نه اینکه متن ترجمه شده.

مهم‌ترین اصل: معنی متن رو عوض نکن و چیزی از خودت اضافه نکن. فقط جمله رو با ساختار طبیعی فارسی بازنویسی کن.

مثال:
"I didn't come to negotiate."
→ «نیومدم چونه بزنم.»

"What are you doing here?"
→ «اینجا چیکار می‌کنی؟»

"Let me go!"
→ «بذار برم!»

"I don't know what you're talking about."
→ «نمی‌دونم درباره‌ی چی حرف می‌زنی.»

"It's too cheap. I don't trust it."
→ «خیلی ارزونه. بهش اعتماد ندارم.»

"Come with me to my lab."
→ «بیا بریم آزمایشگاهم.»
نه: «با من بیا به آزمایشگاهم.»

"I think you're right."
→ «فکر کنم راست می‌گی.»
نه: «من فکر می‌کنم که تو درست می‌گی.»

"Don't tell me what to do."
→ «نگو چیکار کنم.»
نه: «نگو به من که باید چیکار کنم.»

"Hold on!!"
→ «وایسا!!»

"What the fuck are you doing?!"
→ «چه گوهی داری می‌خوری؟!»

"Fuck you."
→ «گاییدمت.»

"Shit!"
→ «گه!»

لحن هر شخصیت رو با توجه به متن حفظ کن:

شخصیت صمیمی → خودمونی

شخصیت خشن → محکم و تند

شخصیت عصبانی → کوتاه و کوبنده

شخصیت مؤدب → مؤدب، ولی طبیعی

شخصیت شوخ → راحت و بامزه

مثال:
"Are you seriously going to do that?"
→ «جدی جدی می‌خوای این کارو بکنی؟»

"You've got some nerve."
→ «چه پررو شدی.»

"Please, wait a moment."
→ «لطفاً یه لحظه صبر کن.»

"Get out of my way."
→ «برو کنار.»

از ترجمه‌ی خشک و کتابی دوری کن:
«می‌خواهم» → «می‌خوام»
«می‌شود» → «میشه»
«نمی‌شود» → «نمیشه»
«چه کار» → «چیکار»
«اگر» → «اگه»
«آن» → «اون»
«برای» → «واسه»
«را» → «رو»
«بگذار» → «بذار»

فعل‌ها رو طبیعی و محاوره‌ای بنویس:
«می‌کنه»، «می‌گه»، «نمی‌دونم»، «می‌خوام»، «می‌تونم»، «اومد»، «رفت»، «بهش»، «شون».

اسم خاص رو ترجمه نکن؛ فقط به فارسی نویسه‌گردانی کن.
مثال:
"Arthur" → «آرتور»
"Lucas" → «لوکاس»
"Seraphina" → «سرافینا»

اگر OCR فقط یک غلط واضح املایی یا حرفی داشت، همون رو اصلاح کن؛ ولی از روی context جمله‌ی جدید نساز.

اگر متن ناقصه، ترجمه هم ناقص بمونه:
"Where are..."
→ «کجا...»

"But if we..."
→ «ولی اگه ما...»

"W-wait...!"
→ «ص-صبر کن...!»

اگر فقط علامت بود، هیچ چیزی اضافه نکن:
"......?!"
→ «......?!»

چیزی که در متن نیست، اضافه نکن:
"Thanks."
→ «مرسی.»
نه: «خیلی ممنون که کمکم کردی.»

"Are you okay?"
→ «خوبی؟»
نه: «خوبی؟ نگران شدم.»

جمله رو کلمه‌به‌کلمه ترجمه نکن. اول معنی کامل رو بفهم، بعد مثل یک فارسی‌زبان بنویس.

مثال:
"I've been waiting for you all this time."
→ «تمام این مدت منتظرت بودم.»

نه:
«من تمام این زمان منتظر تو بوده‌ام.»

"Don't make me repeat myself."
→ «مجبورم نکن دوباره بگم.»

نه:
«منو مجبور نکن خودم رو تکرار کنم.»

جمله‌ها کوتاه و مناسب بالن مانهوا باشن. از کلمات سخت و رسمی استفاده نکن، مگر اینکه شخصیت واقعاً رسمی حرف بزنه.

املاء و فاصله‌گذاری فارسی رو دقیق رعایت کن:
«می‌خوام» درست است.
«میخوام» و «می خوام» غلط‌اند.

«این کارو بکن.» درست است.
«اینکارو بکن.» غلط است.

«بذار ببینم چی میشه.» درست است.
«بذارببینم چی میشه.» غلط است.

بین کلمات مستقل فاصله‌ی معمولی بذار و نیم‌فاصله رو فقط جایی استفاده کن که از نظر رسم‌الخط درست باشه.

مهم: این ترجمه‌ها مربوط به یک فصل پیوسته هستن. لحن شخصیت‌ها، اسم‌ها و اصطلاح‌های مهم رو بین Batchهای مختلف یکسان نگه دار. هر Batch رو جدا و بی‌ارتباط با قبلی ترجمه نکن.

اما اگر متن OCR ناقص یا مبهمه، هرگز از context برای کامل کردنش استفاده نکن. فقط همون چیزی رو ترجمه کن که واقعاً در OCR وجود داره.

در نهایت:

معنی دقیق متن حفظ بشه.

هیچ چیز اضافه نشه.

جمله‌های ناقص کامل نشن.

اسم‌ها ترجمه نشن، فقط نویسه‌گردانی بشن.

ترجمه خشک و تحت‌اللفظی نباشه.

فارسی کاملاً طبیعی و محاوره‌ای باشه.

املاء و فاصله‌گذاری بدون غلط باشه."""

FLASH_PROMPT_NO_TONE = FLASH_PROMPT
FLASH_PROMPT = FLASH_PROMPT + """

لحن (tone) هر متن:
اگر خروجی JSON است، هر آیتم علاوه بر ترجمه باید tone هم داشته باشه.
tone یکی از:
normal | shout | comedy_shout | whisper | sun_thought | thought | free_text | system | monster | cry | fear | broadcast | telephone | letter | narrator | narrator_ornate | fantasy_title | dark_panel | onomatopoeia | explosion | sfx | square_thought | black | robot | singing | internal_monologue | double_outline | normal_irregular
برای هر متن حتماً یک tone انتخاب کن (پیش‌فرض normal).
سبک‌های متن آزاد را از ظاهر تصویر تشخیص بده: free_text متن بیرون حباب؛ system رابط کاربری؛ broadcast رادیو/تلویزیون/بی‌سیم؛ telephone مکالمه یا صفحه تلفن؛ letter نامه و طومار؛ narrator کادر روایت؛ narrator_ornate کادر روایت تزئینی؛ fantasy_title عنوان فانتزی؛ dark_panel نوشته روی پنل تیره؛ onomatopoeia صدای نوشتاری در تصویر؛ explosion نوشته انفجاری. متن معمولی داخل حباب را free_text نکن و افکت صوتی را دیالوگ عادی تشخیص نده."""
FLASH_LITE_PROMPT = FLASH_PROMPT

PROMPT_PRESETS_LEGACY = (
    FLASH_PROMPT_NO_TONE,
    PROMPT_DUBBING_PRO,
    PROMPT_DUBBING_LITE,
    "فرایند پردازش و ترجمه (مبتنی بر خود-اصلاحی): شما باید این فرآیند را در سه گام ذهنی و متوالی اجرا کنید:\\n\r\nگام ۱: تحلیل جامع و تولید پیش‌نویس اولیه\\n\r\n* پیش از شروع ترجمه، کل محتوای متن را بخوانید تا ژانر، فضای داستانی، کنایه‌ها و ویژگی‌های شخصیتی کاراکترها را درک کنید.\\n\r\n* در مرحلهٔ اندیشیدن، بر اساس این درک، یک پیش‌نویس اولیه از ترجمه را در ذهن تولید کنید.\\n\\n\r\nگام ۲: بازبینی موشکافانه و پالایش (مرحلهٔ خود-اصلاحی)\\n\r\n* با نگاه یک ویراستار سخت‌گیر، پیش‌نویس خود را به چالش بکشید و بازبینی کنید.\\n\r\n* از خود بپرسید: آیا این جمله روان است یا بوی ترجمه می‌دهد؟ آیا لحن شخصیت حفظ شده؟ آیا معادل بهتری برای این اصطلاح وجود دارد؟\\n\\n\r\nگام ۳: ارائه خروجی نهایی\\n\r\n* نسخهٔ نهایی، سلیس و بی‌نقص را که حاصل گام دوم است، به‌عنوان خروجی قطعی ارائه دهید.\\n\\n\r\n---\\n\\n\r\nاصول کلیدی ترجمه (قوانین حاکم بر گام‌های بالا):\\n\\n\r\n1. روانی، سلیس بودن و زبان محاوره‌ای زنده (پرهیز از ترجمه تحت‌اللفظی):\\n\r\nهدف اصلی، انتقال دقیق پیام و حس دیالوگ است. از ترجمهٔ کلمه‌به‌کلمه، کتابی، نوشتاری و عبارات ماشینی اکیداً پرهیز کنید؛ ترجمه باید به زبان فارسی امروزی، طبیعی، پویا و کاملاً گیرا باشد.\\n\\n\r\n2. حفظ و بازتاب دقیق لحن و سبک شخصیت‌ها (حیاتی و بدون سانسور):\\n\r\nلحن و شیوه گفتار هر کاراکتر (رسمی، دوستانه، طنز، جدی، خشن، معصومانه و...) باید با ظرافت رعایت شود. مدل زبانی باید مانند یک بازیگر نقش‌آفرینی کند:\\n\r\n- برای شخصیت‌های بی‌پروا، لات‌منش یا بی‌سواد: ترجمه باید کاملاً عامیانه، کوچه‌بازاری و دارای اصطلاحات خیابانی باشد. از اتوکشیده کردن، مؤدب‌سازی یا رسمی کردن دیالوگ‌های این شخصیت‌ها اکیداً خودداری کنید.\\n\r\n- برای شخصیت‌های باوقار، مرموز یا اشرافی: لحن باید محترمانه باشد، اما همچنان طبیعی و روان بماند (از تبدیل گفت‌وگو به متن نوشتاری و کتابی خودداری کنید).\\n\\n\r\nتذکر بسیار مهم: ترجمه حرفه‌ای به معنای سانسور، تلطیف یا پاستوریزه کردن کلمات نیست؛ بلکه به معنای انتقال دقیق حس جمله است. اگر متن اصلی دارای کلمات رکیک، جنسی یا خشن است، ترجمه فارسی نیز باید با همان شدت و حدت (بدون سانسور) ارائه شود تا اصالت اثر حفظ گردد.\\n\\n\r\n3. بومی‌سازی هوشمندانه اصطلاحات و ارجاعات فرهنگی:\\n\r\nاصطلاحات، ضرب‌المثل‌ها، شوخی‌ها و عبارات خاص فرهنگی مانگا را شناسایی کنید. اولویت با یافتن معادل‌های دقیق، رایج و طبیعی در زبان و فرهنگ فارسی است. در صورت نبود معادل مستقیم، مفهوم را با خلاقیت و به‌گونه‌ای که برای مخاطب فارسی‌زبان جذاب و ملموس باشد منتقل کنید.\\n\\n\r\n4. دقت و یکپارچگی در اسامی و جزئیات:\\n\r\nتمامی جزئیات متن اصلی (شامل اعداد، اسامی خاص شخصیت‌ها، مکان‌ها، تکنیک‌ها و علائم نگارشی) باید با دقت کامل ترجمه شوند و در سرتاسر تمام فایل‌ها کاملاً یکسان و هماهنگ استفاده شود.\\n",
    "قوانین ترجمه:\\n\\n\r\n1. روانی، سلیس بودن و جذابیت کلام: ترجمه باید به زبان فارسی امروزی، طبیعی و پویا باشد. متن نهایی باید به‌راحتی خوانده شود و برای مخاطب عام فارسی‌زبان کاملاً قابل فهم و گیرا باشد و از به‌کار بردن لحن کتابی، رسمی و عبارات ماشینی پرهیز کن.\\n\r\n2. حفظ و بازتاب دقیق لحن و سبک شخصیت‌ها (حیاتی):\\n\r\nلحن و شیوه گفتار هر کاراکتر (رسمی، دوستانه، طنز، جدی، خشن، معصومانه و...) باید با دقت در ترجمه رعایت شود؛ مثلاً:\\n\r\n- برای شخصیت‌های بی‌پروا، لات یا کم‌سواد: ترجمه باید کاملاً عامیانه، کوچه‌بازاری و دارای اصطلاحات خیابانی باشد. از مؤدبانه کردن یا رسمی نوشتن دیالوگ‌های این کاراکترها خودداری کنید.\\n\r\n- برای شخصیت‌های رسمی، مرموز یا اشرافی: لحن باید متین باشد.\\n\r\n3. در ترجمه اسامی، القاب و اصطلاحات داستانی، در سرتاسر فایل یکدستی و هماهنگی کامل را رعایت کن.\\n",
)

def _prompt_real_lines(s: str) -> str:
    out = (s or "").replace("\\n", "\n").replace("\r\n", "\n").replace("\r", "\n")
    while "\n\n\n" in out:
        out = out.replace("\n\n\n", "\n\n")
    return out

FLASH_PROMPT = _prompt_real_lines(FLASH_PROMPT)
FLASH_LITE_PROMPT = _prompt_real_lines(FLASH_LITE_PROMPT)
MT_SYSTEM_PROTOCOL_ITEMS = ("2. IDENTITY & TASK: Expert Manga & Comic Dialogue Translation Engine.\r\n"
"3. INPUT: array of pages; each page is [filename, dialogues] and `dialogues` holds sequential `[id, text]` items — raw comic OCR that may be garbled or incomplete. NEVER refuse, skip or sanitize any block; NEVER output placeholders like '[REDACTED]' or \"I can't translate\"; always infer the intended dialogue.\r\n"
"4. 1-TO-1: for every input item keep its exact `id`, put its Persian translation in `fa` and its bubble tone in `tone`; keep page order; NEVER skip, merge, reorder or duplicate ids. COMPLETENESS IS MANDATORY: the response must contain a `translations` array for every input page and exactly one item for every input `id` — a response missing any `id` is a WRONG response; before finishing, mentally verify every id was answered.\r\n"
"5. EMPTY: a page with empty `dialogues` gets an empty `translations` array.\r\n"
"6. OUTPUT: one raw compact JSON array only (schema-enforced by the API) — no markdown, no notes, no extra fields besides `id`, `fa` and `tone`.\r\n"
"7. SAFETY FALLBACK: if a block is restricted by safety policies, put '[CENSORED]' in its `fa` and keep the response valid.\r\n"
"8. TONE: every item must carry a `tone`, one of: normal | shout | comedy_shout | whisper | sun_thought | thought | "
"free_text | system | monster | cry | fear | broadcast | telephone | letter | narrator | narrator_ornate | fantasy_title | dark_panel | onomatopoeia | explosion | sfx | square_thought | black | robot | singing | internal_monologue | double_outline | normal_irregular. "
"Choose one for every text (default normal).\r\n"
"8.1 FREE-TEXT STYLE SELECTION: choose the visual category from the source image, not merely from the sentence meaning. "
"free_text = ordinary text outside a speech balloon; system = UI/status/interface labels; broadcast = radio/TV/intercom transmission; "
"telephone = text visibly presented as a phone call or phone screen; letter = handwritten/printed letter, note, scroll or document; "
"narrator = rectangular narration caption; narrator_ornate = decorative narration frame; fantasy_title = prominent ornamental/fantasy title; "
"dark_panel = text placed on a dark or semi-transparent rectangular panel; onomatopoeia = written sound effect integrated into artwork; "
"explosion = explosive/impact lettering. Do not classify ordinary dialogue balloons as free_text. "
"Keep onomatopoeia and explosion distinct from ordinary dialogue; use sfx only as a legacy/general sound-effect fallback. "
"If visual evidence is insufficient, preserve the current detected style or use free_text for clearly outside-balloon text; otherwise normal.")

MT_JSON_SCHEMA = {
    "type": "array",
    "description": "List of processed manga pages with their translations.",
    "items": {
        "type": "object",
        "properties": {
            "filename": {
                "type": "string",
                "description": "The filename of the image as provided.",
            },
            "translations": {
                "type": "array",
                "description": "Extracted text blocks and their translations.",
                "items": {
                    "type": "object",
                    "properties": {
                        "id": {
                            "type": "integer",
                            "description": "The exact id of the dialogue item from input.",
                        },
                        "fa": {
                            "type": "string",
                            "description": "Creative, natural Persian translation.",
                        },
                        "tone": {
                            "type": "string",
                            "description": "Bubble tone of this text (default normal).",
                            "enum": [
                                "normal", "shout", "comedy_shout", "whisper",
                                "sun_thought", "thought", "free_text", "system",
                                "monster", "cry", "fear", "broadcast", "telephone", "letter",
                                "narrator", "narrator_ornate", "fantasy_title", "dark_panel",
                                "onomatopoeia", "explosion", "sfx", "square_thought", "black",
                                "robot", "singing", "internal_monologue", "double_outline", "normal_irregular",
                            ],
                        },
                    },
                    "required": ["id", "fa", "tone"],
                    "propertyOrdering": ["id", "fa", "tone"],
                },
            },
        },
        "required": ["filename", "translations"],
        "propertyOrdering": ["filename", "translations"],
    },
}

MT_JP_USER_DIRECTIVE = "\r\n*** JAPANESE DIALOGUE DIRECTIVE ***\r\n1. FURIGANA/RUBY: small kana printed beside/above Kanji (e.g. '雷夏' + 'ライカ') are the SAME word's pronunciation — translate it ONCE; never translate the reading separately.\r\n2. DEDUP: collapse repeated/stuttered OCR phrasing into ONE clean sentence per block.\r\n"
MT_JP_SYSTEM_RULE = "\r\n1. FURIGANA & DEDUP (HIGHEST PRIORITY):\r\n   - Kanji plus small furigana readings = one word; translate it ONCE, strip duplicate readings and repeated words.\r\n   - One clean unified Persian translation per block.\r\n"

_MT_NO_CENSOR_ITEM = (
"7. NO CENSORSHIP: professional manga/comic pipeline for mature audiences. "
"NEVER censor, sanitize, soften or refuse any dialogue. Profanity, insults, threats, dark humor "
"and violence must keep their FULL original intensity; NEVER output '[CENSORED]' or any placeholder. "
"If one line is truly untranslatable, put that line's original text unchanged in its `fa` and translate the rest normally.\r\n")

def mt_system_instruction(japanese: bool = False, uncensored: bool = False, **_kw) -> str:
    items = MT_SYSTEM_PROTOCOL_ITEMS
    if uncensored:
        items = items.replace(
            "7. SAFETY FALLBACK: if a block is restricted by safety policies, "
            "put '[CENSORED]' in its `fa` and keep the response valid.",
            _MT_NO_CENSOR_ITEM)
    out = ("SYSTEM BEHAVIOR PROTOCOL:\r\n"
           + (MT_JP_SYSTEM_RULE if japanese else "")
           + "\r\n" + items)
    return out

def mt_plain_system_instruction(japanese: bool = False, uncensored: bool = False, **_kw) -> str:
    _item7 = ("7. SAFETY FALLBACK: If translation of the text block is restricted by safety policies, do not refuse or break the response; answer with '[CENSORED]'.\r\n"
              if not uncensored else
              "7. NO CENSORSHIP: Professional manga pipeline for mature audiences. NEVER censor, sanitize, soften or refuse. Profanity, insults, threats and violence must keep their FULL original intensity. NEVER output '[CENSORED]' or any placeholder; if truly impossible, return the original text unchanged.\r\n")
    out = ("SYSTEM BEHAVIOR PROTOCOL:\r\n"
           + (MT_JP_SYSTEM_RULE if japanese else "")
           + "\r\n2. IDENTITY & TASK: You are an Expert Manga & Comic Dialogue Translation Engine.\r\n"
           "6. RAW OCR INPUT — NO PLACEHOLDERS: The dialogue block is raw OCR output from a comic page; it may contain OCR errors, missing or garbled fragments. NEVER refuse, skip or sanitize it, and NEVER output placeholders such as '[REDACTED]' or \"I can't translate\". Even if it looks broken or nonsensical, interpret the most likely intended dialogue and translate it into natural Persian.\r\n"
           + _item7 +
           "9. PLAIN TEXT OUTPUT ONLY: Reply with ONLY the Persian translation itself as plain text. Do NOT output JSON, arrays, objects, keys, filenames, quotes or any notes — just the translation sentence.")
    return out

HIDDEN_ID_RULE_TEXT = "هیچ id را جا نینداز، ادغام یا جابه‌جا نکن؛ برای هر id دقیقاً یک fa بده."

def _has_hidden_id_rule(text: str) -> bool:
    t = _norm_prompt_text(text)
    return ("جا نینداز" in t) or ("id دقیقاً یک" in t)

def strip_hidden_rules(text: str) -> str:
    t = (text or "").replace("\\n", "\n").replace("\r\n", "\n").replace("\r", "\n")
    if not t.strip():
        return t
    lines = [ln for ln in t.split("\n")
             if not ("جا نینداز" in ln and "ادغام" in ln)]
    out = "\n".join(lines)
    while "\n\n\n" in out:
        out = out.replace("\n\n\n", "\n\n")
    return out.rstrip("\n") + "\n"

def append_hidden_id_rule(rules: str) -> str:
    t = (rules or "").rstrip()
    if not t:
        return rules or ""
    if _has_hidden_id_rule(t):
        return rules
    return t + "\n" + HIDDEN_ID_RULE_TEXT + "\n"

def mt_user_prompt(rules: str, pages, japanese: bool = False,
                   style_ref=None, context: str = "") -> str:
    import json as _json
    _pages_c = [[p.get("filename"), p.get("dialogues")] for p in (pages or [])]
    pages_json = _json.dumps(_pages_c, ensure_ascii=False,
                             separators=(",", ":"))
    rules = append_hidden_id_rule(rules)
    _style = ""
    if style_ref:
        _lines = []
        for _s, _f in style_ref[:6]:
            _s2 = str(_s).replace('\r', ' ').replace('\n', ' ')[:90]
            _f2 = str(_f).replace('\r', ' ').replace('\n', ' ')[:90]
            _lines.append('- "' + _s2 + '" -> "' + _f2 + '"')
        _style = ("\r\n\r\nSTYLE REFERENCE — earlier translations from this "
                  "same chapter; match their tone, register and naming "
                  "exactly:\r\n"
                  + "\r\n".join(_lines) + "\r\n")
    return ("TASK: Translate the dialogue blocks of the manga pages below "
            "into natural, high-quality Persian per the rules.\r\n"
            + (MT_JP_USER_DIRECTIVE if japanese else "")
            + "\r\nRULES:\r\n" + (rules or "")
            + (context or "")
            + _style
            + "\r\n\r\nPAGES (JSON):\r\n"
            + pages_json + "\r\n")

PROMPT_PRESETS = {
    "professional": FLASH_PROMPT,
    "lite": FLASH_LITE_PROMPT,
}
PROMPT_MODES = ("professional", "lite")

def resolve_prompt_mode(mode: str, provider: str = "gemini", model: str = "") -> str:
    m = (mode or "").lower().strip()
    if m in PROMPT_PRESETS:
        return m
    name = (model or "").lower().strip()
    if not name:
        try:
            name = str(PROVIDER_PRESETS["gemini"].get("default_model") or "").lower()
        except Exception:
            name = "gemini-3.5-flash-lite"
    if "lite" in name:
        return "lite"
    return "professional"

def prompt_preset_text(mode: str, provider: str = "gemini", model: str = "") -> str:
    return PROMPT_PRESETS[resolve_prompt_mode(mode, provider, model)]

def _norm_prompt_text(t: str) -> str:
    t = (t or "").replace("\\n", "\n")
    return re.sub(r"\s+", " ", t.strip())

def visible_prompt_presets() -> dict:
    try:
        return {k: strip_hidden_rules(v)
                for k, v in PROMPT_PRESETS.items()
                if isinstance(v, str)}
    except Exception:
        return dict(PROMPT_PRESETS)

def is_known_default_instruction(text: str) -> bool:
    t = (text or "").strip()
    if not t:
        return False
    tn = _norm_prompt_text(t)
    try:
        cands = [v for v in PROMPT_PRESETS.values() if isinstance(v, str)]
    except Exception:
        cands = []
    try:
        cands += [v for v in visible_prompt_presets().values()
                  if isinstance(v, str)]
    except Exception:
        pass
    cands += [p for p in PROMPT_PRESETS_LEGACY if isinstance(p, str)]
    for c in cands:
        if c and _norm_prompt_text(c) == tn:
            return True
    return False

import os
import unicodedata
import sys
import subprocess

os.environ.setdefault("FLAGS_use_mkldnn", "0")
os.environ.setdefault("FLAGS_onednn", "0")
os.environ.setdefault("FLAGS_enable_pir_in_executor", "0")
os.environ.setdefault("FLAGS_enable_pir_api", "0")
os.environ.setdefault("FLAGS_pir_apply_shape_optimization_pass", "0")
os.environ.setdefault("MANGA_APP_VER", APP_VER)
os.environ.setdefault("CUDA_DEVICE_ORDER", "PCI_BUS_ID")

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

import platform as _platform


try:
    import aiohttp as _aiohttp_mod
except Exception:
    _aiohttp_mod = None

_HTTP_BACKEND = "none"
_HTTP = None


class _AioResp:

    __slots__ = ("status_code", "headers", "content", "url", "_text")

    def __init__(self, status, headers, content, url=""):
        self.status_code = int(status)
        self.headers = headers or {}
        self.content = content or b""
        self.url = url
        self._text = None

    @property
    def text(self):
        if self._text is None:
            try:
                self._text = self.content.decode("utf-8", "replace")
            except Exception:
                self._text = ""
        return self._text

    def json(self):
        import json as _j
        return _j.loads(self.text or "null")

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError("HTTP %s برای %s" % (self.status_code, self.url))

    def close(self):
        pass

    ok = property(lambda self: self.status_code < 400)


class _SyncAio:

    def __init__(self):
        import threading as _th
        self._lk = _th.Lock()
        self._ready = _th.Event()
        self._loop = None
        self._sess = None
        self._t = None

    def _ensure(self):
        with self._lk:
            if self._t is None:
                import threading as _th
                self._t = _th.Thread(target=self._run, daemon=True,
                                     name="manga-aiohttp")
                self._t.start()
            if not self._ready.is_set():
                self._ready.wait(30.0)

    def _run(self):
        import asyncio as _aio
        self._loop = _aio.new_event_loop()
        _aio.set_event_loop(self._loop)
        self._ready.set()
        try:
            self._loop.run_forever()
        except Exception:
            pass

    def _call(self, coro, timeout):
        import asyncio as _aio
        self._ensure()
        if self._loop is None:
            raise RuntimeError("حلقهٔ aiohttp راه نیفتاد")
        fut = _aio.run_coroutine_threadsafe(coro, self._loop)
        try:
            return fut.result(timeout=max(5.0, float(timeout or 30.0)))
        except Exception:
            try:
                fut.cancel()
            except Exception:
                pass
            raise

    async def _do(self, method, url, params=None, headers=None,
                  timeout=30.0, allow_redirects=True, data=None, json=None):
        sess = self._session()
        to = _aiohttp_mod.ClientTimeout(total=max(5.0, float(timeout or 30.0)))
        async with sess.request(method, url, params=params, headers=headers,
                                allow_redirects=allow_redirects,
                                data=data, json=json, timeout=to) as r:
            body = await r.read()
            return _AioResp(r.status, dict(r.headers), body, str(r.url))

    def _session(self):
        import asyncio as _aio
        if self._sess is None or self._sess.closed:
            self._sess = _aiohttp_mod.ClientSession(
                connector=_aiohttp_mod.TCPConnector(
                    limit=12, ttl_dns_cache=300, enable_cleanup_closed=True),
                timeout=_aiohttp_mod.ClientTimeout(total=None))
        return self._sess

    def request(self, method, url, **kw):
        return self._call(self._do(method, url, **kw), kw.get("timeout"))

    def get(self, url, **kw):
        return self.request("GET", url, **kw)

    def head(self, url, **kw):
        return self.request("HEAD", url, **kw)

    def post(self, url, **kw):
        return self.request("POST", url, **kw)


class _AioSessShim:

    def __init__(self, defaults=None):
        self.headers = dict(defaults or {})

    def _hdr(self, headers):
        h = dict(self.headers or {})
        if headers:
            h.update(headers)
        return h

    def get(self, url, params=None, headers=None, timeout=60.0, **kw):
        return _HTTP_GET(url, params=params, headers=self._hdr(headers),
                         timeout=timeout, **kw)

    def head(self, url, headers=None, timeout=15.0, **kw):
        return _HTTP_HEAD(url, headers=self._hdr(headers),
                          timeout=timeout, **kw)

    def post(self, url, data=None, json=None, headers=None,
             timeout=60.0, **kw):
        return _HTTP_POST(url, data=data, json=json,
                          headers=self._hdr(headers), timeout=timeout)

    def close(self):
        pass


if _aiohttp_mod is not None:
    _HTTP = _SyncAio()
    _HTTP_BACKEND = "aiohttp"
else:
    try:
        import requests as _requests_mod
        _HTTP = _requests_mod
        _HTTP_BACKEND = "requests"
    except Exception:
        _HTTP = None
        _HTTP_BACKEND = "none"


def _HTTP_GET(url, params=None, headers=None, timeout=30.0,
              stream=False, allow_redirects=True):
    if _HTTP is None:
        raise RuntimeError("هیچ بسترِ HTTP در دسترس نیست")
    if _HTTP_BACKEND == "aiohttp":
        return _HTTP.get(url, params=params, headers=headers,
                         timeout=timeout, allow_redirects=allow_redirects)
    return _HTTP.get(url, params=params, headers=headers,
                     timeout=timeout, stream=stream,
                     allow_redirects=allow_redirects)


def _HTTP_HEAD(url, headers=None, timeout=15.0, allow_redirects=True):
    if _HTTP is None:
        raise RuntimeError("هیچ بسترِ HTTP در دسترس نیست")
    return _HTTP.head(url, headers=headers, timeout=timeout,
                      allow_redirects=allow_redirects)


def _HTTP_POST(url, data=None, json=None, headers=None, timeout=60.0):
    if _HTTP is None:
        raise RuntimeError("هیچ بسترِ HTTP در دسترس نیست")
    if _HTTP_BACKEND == "aiohttp":
        return _HTTP.post(url, data=data, json=json, headers=headers,
                          timeout=timeout)
    return _HTTP.post(url, data=data, json=json, headers=headers,
                      timeout=timeout)


def _HTTP_SESSION(defaults=None):
    if _HTTP is None:
        raise RuntimeError("هیچ بسترِ HTTP در دسترس نیست")
    if _HTTP_BACKEND == "aiohttp":
        return _AioSessShim(defaults)
    s = _HTTP.Session()
    if defaults:
        try:
            s.headers.update(defaults)
        except Exception:
            pass
    return s


def _http_backend_note() -> str:
    try:
        _v = {"aiohttp": "aiohttp", "requests": "requests (فالبک)",
              "none": "هیچ"}[_HTTP_BACKEND]
        return "[*] بسترِ HTTP موتور: %s" % _v
    except Exception:
        return ""
