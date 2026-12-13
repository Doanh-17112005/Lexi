"""Beta B1-C2 priority vocabulary expansion (~200 unique headwords with >=2 bilingual examples).

Expands B1 (+90), B2 (+55), C1 (+28), and C2 (+28) comfortably past beta targets
(`B1 >= 200`, `B2 >= 150`, `C1 >= 125`, `C2 >= 125`) with original LexiLingo authored
definitions, IPA, accented Vietnamese meanings, two contextual bilingual examples,
collocations, common mistake diagnostics, synonyms/antonyms, and memory tips.
"""

from __future__ import annotations

from app.data.vocab_expansion_beta_a1 import BetaVocabTuple

BETA_VOCAB_B1_C2: list[BetaVocabTuple] = [
    # === B1 (+90 -> 215 total) ===
    ("B1", "absorb", "/əbˈzɔːb/", "verb", ["science", "general"], "To soak up liquid, energy, or new knowledge deeply and steadily.", "hấp thụ, tiếp thu", ["absorbs", "absorbed", "absorbing"], [
        "Dry cotton kitchen towels absorb spilled water within seconds.",
        "Calm fifteen-minute daily sessions help learners absorb tricky idioms naturally."
    ], [
        "Khăn bếp cotton khô thấm sạch nước bị đổ chỉ trong vài giây.",
        "Các buổi học bình tĩnh mười lăm phút hằng ngày giúp người học tiếp thu thành ngữ tự nhiên."
    ], ["absorb information", "absorb moisture", "fully absorbed"], "Learners absorb to new idioms.", "Learners absorb new idioms.", "'Absorb' là ngoại động từ đi thẳng với tân ngữ ('absorb information'), không thêm 'to'.", ["soak up", "assimilate"], ["emit", "release"], "Liên hệ 2 nghĩa: bông thấm nước ('absorb water') và trí não tiếp thu kiến thức ('absorb ideas')."),
    ("B1", "academic", "/ˌæk.əˈdem.ɪk/", "adjective", ["general"], "Related to school, college study, scholarly essays, and formal learning.", "thuộc học thuật, hàn lâm", [], [
        "Academic essays require balanced evidence rather than casual personal guesses.",
        "Our library keeps quiet academic journals along the sunlit third-floor shelf."
    ], [
        "Bài luận học thuật đòi hỏi dẫn chứng cân bằng thay vì suy đoán cảm tính.",
        "Thư viện đặt các tạp chí học thuật ở dãy kệ tầng ba tràn ngập nắng."
    ], ["academic year", "academic writing", "academic background"], "He writes very academic.", "He writes in an academic style.", "Bổ nghĩa cho động từ 'writes' cần trạng từ 'academically' hoặc cụm 'in an academic style'.", ["scholarly", "educational"], ["informal", "casual"], "Từ cùng gốc: 'academy' (học viện) -> 'academic' (thuộc học thuật)."),
    ("B1", "access", "/ˈæk.ses/", "noun", ["technology", "general"], "The ability, permission, or pathway to enter a place or open digital files.", "quyền truy cập, lối vào", [], [
        "Offline flashcards allow steady study even without mobile internet access.",
        "Check student card badges carefully before granting lab equipment access."
    ], [
        "Thẻ học ngoại tuyến cho phép ôn tập đều đặn ngay cả khi không có kết nối mạng di động.",
        "Kiểm tra kỹ thẻ sinh viên trước khi cấp quyền sử dụng thiết bị phòng thí nghiệm."
    ], ["internet access", "have access to", "gain access"], "I cannot access to the page.", "I cannot access the page. / have access to the page.", "Cảnh báo bẫy: ĐỘNG TỪ 'access' đi thẳng ('access the page'), DANH TỪ mới đi với 'to' ('have access TO the page')!", ["entry", "admission"], ["restriction"], "Luật vàng: Động từ 'access X' (không to) vs Danh từ 'access TO X' (có to)."),
    ("B1", "active", "/ˈæk.tɪv/", "adjective", ["daily", "general"], "Engaged energetically in motion, discussion, or deliberate speaking practice.", "chủ động, năng động", [], [
        "Active speaking practice converts silent vocabulary recognition into confident speech.",
        "Stay physically active during rainy winter weeks with indoor stretching routines."
    ], [
        "Luyện nói chủ động biến việc nhận diện từ thụ động thành khả năng nói tự tin.",
        "Duy trì vận động năng động trong những tuần mưa mùa đông bằng bài giãn cơ trong nhà."
    ], ["active recall", "take an active role", "stay active"], "Passive read is less active.", "Passive reading is less effective than active practice.", "Cần danh động từ làm chủ ngữ ('Passive reading') và phân biệt cặp 'active' vs 'passive'.", ["energetic", "engaged"], ["passive", "inactive"], "Cặp đối nghĩa cốt lõi trong học tập: 'active recall' (chủ động gợi nhớ) vs 'passive exposure'."),
    ("B1", "actual", "/ˈæk.tʃu.əl/", "adjective", ["general"], "Existing in real fact rather than guesses, estimates, or rough plans.", "thực sự, thực tế", [], [
        "Compare your rough study guess with the actual test score recorded below.",
        "Actual bus travel time during Friday evening rain took twenty minutes longer."
    ], [
        "So sánh ước đoán ban đầu của bạn với điểm kiểm tra thực tế ghi bên dưới.",
        "Thời gian xe buýt chạy thực tế trong cơn mưa tối thứ Sáu kéo dài hơn hai mươi phút."
    ], ["actual cost", "actual size", "in actual fact"], "The actually reason was simple.", "The actual reason was simple.", "Trước danh từ 'reason' phải dùng tính từ 'actual'; 'actually' là trạng từ đứng độc lập.", ["real", "genuine"], ["imaginary", "estimated"], "'Actual' (tính từ đứng trước danh từ) khác 'actually' (trạng từ: thực ra thì)."),
    ("B1", "adopt", "/əˈdɒpt/", "verb", ["business", "general"], "To accept and start using a new method, rule, or pet kindly.", "áp dụng, nhận nuôi", ["adopts", "adopted", "adopting"], [
        "Our study team chose to adopt clear checklists before reviewing new articles.",
        "Kind neighbors decided to adopt the gentle brown puppy from the shelter."
    ], [
        "Nhóm học tập chúng tôi quyết định áp dụng danh sách kiểm tra rõ ràng trước khi duyệt bài viết mới.",
        "Hàng xóm tốt bụng quyết định nhận nuôi chú cún nâu hiền lành từ trạm cứu hộ."
    ], ["adopt a policy", "adopt a habit", "adopt a pet"], "Do not confuse adapt and adopt.", "Choose adopt when taking a new rule or pet; adapt when adjusting.", "Phân biệt chữ cái ở giữa: 'adOpt' (chọn áp dụng/nhận nuôi — chữ O), 'adApt' (thích nghi/chỉnh sửa — chữ A).", ["embrace", "implement"], ["reject", "abandon"], "Mẹo nhớ chữ cái: 'adOpt' = lựA chỌn nhận nuôi/áp dụng (chữ O); 'adApt' = điềU chỉnh thích nghi (chữ A)."),
    ("B1", "affect", "/əˈfekt/", "verb", ["science", "general"], "To produce a noticeable change or influence on health, scores, or weather.", "ảnh hưởng, tác động đến", ["affects", "affected", "affecting"], [
        "Skipping sleep directly affects memory consolidation during night study weeks.",
        "Coastal typhoons rarely affect calm central valleys protected by high ridges."
    ], [
        "Thiếu ngủ ảnh hưởng trực tiếp đến quá trình củng cố trí nhớ trong những tuần học đêm.",
        "Bão biển hiếm khi tác động mạnh vào thung lũng miền trung có dãy núi cao che chắn."
    ], ["affect health", "directly affect", "deeply affected"], "Sleep affects to memory.", "Sleep affects memory. / has an effect on memory.", "Cảnh báo bẫy thi: động từ 'affect' KHÔNG đi với 'to/on' ('affect X'), còn danh từ 'effect' mới dùng 'have an effect ON X'!", ["influence", "impact"], [], "Bí kíp vàng: 'Affect' (chữ A) là Động từ không giới từ | 'Effect' (chữ E) là Danh từ đi với 'on'."),
    ("B1", "aim", "/eɪm/", "verb", ["general", "business"], "To point clearly toward a target or set a realistic learning objective.", "nhằm mục tiêu, hướng tới", ["aims", "aimed", "aiming"], [
        "We aim to review twenty balanced flashcards consistently every weekday morning.",
        "Beginner units aim at everyday survival fluency before introducing academic jargon."
    ], [
        "Chúng tôi đặt mục tiêu ôn đều đặn hai mươi thẻ từ cân bằng mỗi sáng ngày thường.",
        "Các bài học sơ cấp hướng tới sự trôi chảy giao tiếp hằng ngày trước khi đưa thuật ngữ học thuật."
    ], ["aim to do", "aim at", "main aim"], "She aims passing B1 soon.", "She aims to pass B1 soon.", "Động từ 'aim' đi với 'TO + V nguyên mẫu' ('aim to pass'), hoặc 'aim AT + V-ing'.", ["target", "intend"], [], "Cặp cấu trúc: 'aim TO + V' và 'aim AT + V-ing/N'."),
    ("B1", "alternative", "/ɔːlˈtɜː.nə.tɪv/", "noun", ["general", "business"], "Another viable choice, phrasing, or transport option you can pick instead.", "lựa chọn thay thế", ["alternatives"], [
        "Seeing two natural alternatives helps speakers avoid repeating identical phrases.",
        "Electric commuter trains provide a clean alternative to congested rush-hour buses."
    ], [
        "Xem hai cách diễn đạt thay thế tự nhiên giúp người nói tránh lặp đi lặp lại cùng một cụm từ.",
        "Tàu điện đô thị mang lại một lựa chọn thay thế sạch sẽ cho xe buýt kẹt cứng giờ cao điểm."
    ], ["natural alternative", "viable alternative", "alternative to"], "Look for an alternative of tea.", "Look for an alternative to tea.", "Danh từ 'alternative' luôn đi với giới từ 'to' ('an alternative TO X'), không dùng 'of' hay 'for'.", ["option", "substitute"], [], "Luật sắt giới từ: 'an alternative TO something' (giống 'solution TO', 'key TO')."),
    ("B1", "amount", "/əˈmaʊnt/", "noun", ["general", "business"], "A measured quantity of uncountable water, time, money, or effort.", "số lượng, lượng (không đếm được)", ["amounts"], [
        "Even a modest daily amount of focused reading compounds over one semester.",
        "Cut the excessive amount of white sugar in homemade lemon iced tea."
    ], [
        "Ngay cả một lượng thời gian đọc tập trung khiêm tốn hằng ngày cũng tích lũy lớn sau một học kỳ.",
        "Giảm bớt lượng đường trắng dư thừa trong trà chanh đá tự pha."
    ], ["a large amount of", "total amount", "small amount"], "A huge amount of students came.", "A large number of students came.", "Phân biệt chuẩn: 'amount OF + không đếm được' ('amount of money/time'), còn đếm được dùng 'number OF + số nhiều' ('number of students')!", ["quantity", "volume"], [], "Quy tắc thi TOEIC/IELTS: 'amount of' + KHÔNG đếm được vs 'number of' + Đếm được số nhiều."),
    ("B1", "annual", "/ˈæn.ju.əl/", "adjective", ["business", "general"], "Occurring reliably once every calendar year.", "hằng năm, thường niên", [], [
        "Our school organizes an annual winter book swap inside the sunny courtyard.",
        "Book your annual dental checkup early before holiday weeks get busy."
    ], [
        "Trường chúng tôi tổ chức ngày hội đổi sách mùa đông thường niên tại sân trường đầy nắng.",
        "Đặt lịch khám răng định kỳ hằng năm sớm trước khi tuần lễ bận rộn."
    ], ["annual report", "annual event", "annual checkup"], "We hold it annual every year.", "We hold it annually. / We hold an annual event.", "Chú ý: 'annual' bản thân đã mang nghĩa 'every year', tránh lặp nghĩa 'annual every year'!", ["yearly"], ["daily", "monthly"], "Thang chu kỳ: 'daily' -> 'weekly' -> 'monthly' -> 'annual/yearly'."),
    ("B1", "anxiety", "/æŋˈzaɪ.ə.ti/", "noun", ["daily", "science"], "A tense uneasy feeling of worry before exams, public speeches, or flights.", "sự lo âu, hồi hộp", ["anxieties"], [
        "Gentle slow breathing lowers speaking anxiety before live classroom presentations.",
        "Friendly low-stakes practice rooms reduce beginner pronunciation anxiety noticeably."
    ], [
        "Hít thở chậm nhẹ nhàng làm dịu sự lo âu trước khi thuyết trình trực tiếp trên lớp.",
        "Phòng luyện nói thân thiện không áp lực điểm số giúp giảm rõ rệt sự lo âu phát âm cho người mới."
    ], ["reduce anxiety", "test anxiety", "feel anxious"], "He has much anxious today.", "He feels anxious today. / has a lot of anxiety today.", "Phân biệt: 'anxiety' là danh từ (/æŋˈzaɪ.ə.ti/), 'anxious' là tính từ (/ˈæŋk.ʃəs/).", ["worry", "nervousness"], ["calmness", "confidence"], "Danh từ 'anxiety' đi với động từ 'reduce/ease anxiety' hoặc 'anxious ABOUT...'."),
    ("B1", "apply", "/əˈplaɪ/", "verb", ["business", "general"], "To formally request a job or scholarship, or put a grammar rule into active use.", "nộp đơn ứng tuyển, áp dụng", ["applies", "applied", "applying"], [
        "Graduating seniors apply for overseas language scholarships before March.",
        "Apply newly learned connectors right away inside two original sentences."
    ], [
        "Sinh viên năm cuối nộp đơn xin học bổng ngoại ngữ nước ngoài trước tháng Ba.",
        "Áp dụng ngay các từ nối vừa học vào hai câu tự đặt."
    ], ["apply for a job", "apply a rule", "apply to"], "I applied a job last week.", "I applied for a job last week.", "Xin việc/học bổng dùng 'apply FOR + vị trí/học bổng', nộp tới công ty dùng 'apply TO + công ty'.", ["request", "utilize"], ["withdraw"], "Cặp giới từ: 'apply FOR a job' (xin việc), 'apply TO a company' (nộp tới đơn vị)."),
    ("B1", "approach", "/əˈprəʊtʃ/", "noun", ["business", "science"], "A thoughtful method of handling a task, or the act of coming physically nearer.", "phương pháp tiếp cận, sự lại gần", ["approaches"], [
        "A balanced four-skill approach trains ear, voice, reading, and writing together.",
        "Train stations announce arriving expresses cleanly as trains approach the platform."
    ], [
        "Phương pháp tiếp cận cân bằng bốn kỹ năng rèn cả tai nghe, giọng nói, đọc và viết cùng lúc.",
        "Nhà ga thông báo tàu tốc hành đang tới rõ ràng khi tàu tiến gần sân ga."
    ], ["practical approach", "approach to learning", "calm approach"], "Find a good approach for teaching.", "Find a good approach to teaching.", "Danh từ 'approach' luôn đi với giới từ 'to' + V-ing/Danh từ ('an approach TO learning')!", ["method", "strategy"], [], "Bẫy giới từ B1: danh từ 'approach TO + V-ing' (có TO), còn động từ 'approach the station' (KHÔNG có to)!"),
    ("B1", "approve", "/əˈpruːv/", "verb", ["business"], "To officially examine and sign off that a staged item or budget meets standards.", "phê duyệt, tán thành", ["approves", "approved", "approving"], [
        "Only verified human editors can approve staged vocabulary records for live release.",
        "City planners voted unanimously to approve new shaded river bicycle lanes."
    ], [
        "Chỉ biên tập viên con người đã xác thực mới có quyền phê duyệt bản ghi từ vựng chờ xuất bản.",
        "Các nhà quy hoạch thành phố nhất trí bỏ phiếu thông qua làn đường xe đạp râm mát ven sông."
    ], ["approve a plan", "officially approve", "approve of"], "Waiters approved the draft automatic.", "Human editors approve drafts manually, not automatically.", "Chính thức phê duyệt hồ sơ/dự án dùng trực tiếp 'approve + vật'; đồng tình đạo đức dùng 'approve OF'.", ["endorse", "authorize"], ["reject", "veto"], "Động từ 'approve' -> danh từ 'approval' ('editorial approval' = phê duyệt biên tập)."),
    ("B1", "article", "/ˈɑː.tɪ.kəl/", "noun", ["general"], "A nonfiction piece inside a newspaper, magazine, or site, or grammar words a/an/the.", "bài báo, mạo từ", ["articles"], [
        "Reading one short technology article daily widens academic phrasing effortlessly.",
        "Choose definite or indefinite articles carefully based on initial spoken vowel sounds."
    ], [
        "Đọc một bài báo công nghệ ngắn hằng ngày mở rộng vốn diễn đạt học thuật nhẹ nhàng.",
        "Chọn mạo từ xác định hay bất định cẩn thận dựa trên âm nguyên âm mở đầu khi đọc."
    ], ["news article", "write an article", "definite article"], "Read article on newspaper.", "Read the article in the newspaper.", "Bài trong báo giấy/tạp chí dùng giới từ 'in' ('article in the newspaper').", ["report", "essay"], [], "Hai nghĩa thiết thực: bài báo ('read an article') và mạo từ ngữ pháp ('a/an/the')."),
    ("B1", "assist", "/əˈsɪst/", "verb", ["business", "daily"], "To help a teammate, customer, or elderly passenger complete a task smoothly.", "hỗ trợ, giúp đỡ", ["assists", "assisted", "assisting"], [
        "Station staff step forward gladly to assist travellers carrying heavy suitcases.",
        "Smart checklists assist junior editors in verifying Vietnamese diacritics."
    ], [
        "Nhân viên nhà ga sẵn sàng bước tới hỗ trợ du khách mang va-li nặng.",
        "Danh sách kiểm tra thông minh hỗ trợ biên tập viên trẻ kiểm tra dấu tiếng Việt."
    ], ["assist with", "assist in doing", "assistant"], "Assist me to carry this.", "Assist me in carrying this. / Help me carry this.", "'Assist' dùng 'assist someone WITH + N' hoặc 'assist someone IN + V-ing' (không dùng 'assist someone to V').", ["help", "support"], ["hinder"], "Khác 'help': 'assist someone IN doing / WITH something'; người phụ tá là 'assistant'."),
    ("B1", "assume", "/əˈsjuːm/", "verb", ["general", "science"], "To accept something as true without complete proof yet.", "giả định, cho rằng", ["assumes", "assumed", "assuming"], [
        "Never assume fast completion speed automatically means genuine long-term recall.",
        "Do not assume everyone speaks slowly—practice alternating 0.9x and 1.0x clips."
    ], [
        "Đừng bao giờ mặc định tốc độ làm bài nhanh đồng nghĩa với khả năng nhớ lâu dài thực sự.",
        "Đừng cho rằng ai cũng nói chậm — hãy luyện luân phiên các đoạn 0.9x và 1.0x."
    ], ["assume that", "widely assumed", "safe to assume"], "Don't assume about my answer.", "Don't assume what my answer is.", "'Assume' đi với mệnh đề 'that...' hoặc danh từ trực tiếp, không dùng 'assume about'.", ["suppose", "presume"], ["prove", "verify"], "Động từ 'assume' -> danh từ 'assumption' (giả định)."),
    ("B1", "attach", "/əˈtætʃ/", "verb", ["technology", "business"], "To join a digital file to an email, or fasten a tag firmly onto baggage.", "đính kèm (tệp), gắn vào", ["attaches", "attached", "attaching"], [
        "Remember to attach the PDF report before hitting Send on your email.",
        "Attach clear name tags securely onto checked suitcases before airport check-in."
    ], [
        "Nhớ đính kèm báo cáo PDF trước khi bấm Gửi trên email của bạn.",
        "Gắn thẻ tên rõ ràng chắc chắn lên va-li ký gửi trước khi làm thủ tục sân bay."
    ], ["attach a file", "attach to", "please find attached"], "Attach file with the email.", "Attach the file to the email.", "Đính kèm tệp vào email luôn dùng giới từ 'to': 'attach A TO B' (không dùng 'with').", ["fasten", "append"], ["detach", "remove"], "Câu email công sở kinh điển: 'Please find the file attached' và giới từ 'attach TO'."),
    ("B1", "attempt", "/əˈtempt/", "verb", ["general", "business"], "To try seriously to accomplish a challenging task or tough speaking prompt.", "nỗ lực, thử sức", ["attempts", "attempted", "attempting"], [
        "Attempt answering every speaking prompt aloud first before peeking at the sample reply.",
        "On her second attempt, she solved all six fill-in-the-blank prepositions cleanly."
    ], [
        "Hãy thử tự trả lời thành tiếng từng câu hỏi nói trước khi xem câu trả lời mẫu.",
        "Ở lần thử thứ hai, cô ấy giải trọn vẹn cả sáu giới từ điền khuyết."
    ], ["attempt to do", "first attempt", "make an attempt"], "He attempted solving the quiz.", "He attempted to solve the quiz.", "Động từ 'attempt' luôn đi với 'TO + V' ('attempt to do'), và làm danh từ cũng dùng 'an attempt to V'.", ["try", "endeavor"], ["quit"], "'Attempt TO V' = nỗ lực thử làm gì; 'on the first attempt' = ngay lần thử đầu."),
    ("B1", "attitude", "/ˈæt.ɪ.tʃuːd/", "noun", ["general", "business"], "The settled way someone thinks and feels about challenges, feedback, or teammates.", "thái độ, quan điểm", ["attitudes"], [
        "A calm curious attitude turns grammar errors into fast learning opportunities.",
        "Positive attitude matters greatly during group problem-solving sessions."
    ], [
        "Thái độ điềm tĩnh ham học hỏi biến lỗi sai ngữ pháp thành cơ hội học nhanh.",
        "Thái độ tích cực đóng vai trò rất lớn trong các buổi giải quyết vấn đề theo nhóm."
    ], ["positive attitude", "attitude toward", "change attitude"], "What is your attitude on this?", "What is your attitude toward / towards this?", "Thái độ đối với điều gì dùng giới từ 'toward(s)' hoặc 'to' ('attitude toward...').", ["mindset", "outlook"], [], "Cụm hay: 'attitude TOWARD(S) learning' (thái độ đối với việc học)."),
    ("B1", "attract", "/əˈtrækt/", "verb", ["business", "travel"], "To draw strong interest, visitors, or attention through appealing quality.", "thu hút, hấp dẫn", ["attracts", "attracted", "attracting"], [
        "Lantern-lit lakeside promenades attract joyful families every weekend evening.",
        "Clear explanations attract dedicated learners far longer than flashy gimmicks."
    ], [
        "Lối dạo bộ ven hồ thắp đèn lồng thu hút nhiều gia đình vui vẻ mỗi tối cuối tuần.",
        "Lời giải thích rõ ràng giữ chân người học nghiêm túc lâu hơn nhiều so với mánh lới hào nhoáng."
    ], ["attract visitors", "attract attention", "tourist attraction"], "Museum attracts to tourists.", "The museum attracts tourists.", "'Attract' là ngoại động từ đi thẳng với đối tượng thu hút, không thêm 'to'.", ["draw", "appeal to"], ["repel"], "Họ từ chuẩn: 'attract' (động từ) -> 'attraction' (điểm thu hút) -> 'attractive' (cuốn hút)."),
    ("B1", "author", "/ˈɔː.θər/", "noun", ["general"], "The writer who originates a book, educational article, or bilingual passage.", "tác giả", ["authors"], [
        "Every original story clearly credits LexiLingo editorial authors without copying textbooks.",
        "The young Vietnamese author signed fifty copies at Sunday's book fair."
    ], [
        "Mỗi câu chuyện nguyên bản đều ghi nhận rõ tác giả biên soạn LexiLingo mà không sao chép sách giáo khoa.",
        "Tác giả trẻ người Việt đã ký tặng năm mươi bản sách tại hội sách Chủ nhật."
    ], ["famous author", "book author", "co-author"], "Who is the author for this book?", "Who is the author of this book?", "Tác giả của tác phẩm dùng giới từ 'of': 'the author OF the book'.", ["writer", "creator"], ["reader"], "Đọc âm 'au' thành /ɔː/: AU-thor /ˈɔː.θər/; dùng 'author OF'."),
    ("B1", "aware", "/əˈweər/", "adjective", ["general", "science"], "Noticing and understanding clearly that a rule, mistake, or risk exists.", "nhận thức rõ, ý thức được", [], [
        "Staying aware of false friends prevents beginners from misusing tricky verbs.",
        "Be aware that draft staging files remain strictly hidden from public learners."
    ], [
        "Ý thức được các từ dễ nhầm nghĩa giúp người mới tránh dùng sai động từ khó.",
        "Lưu ý rằng các tệp dữ liệu nháp vẫn được ẩn nghiêm ngặt khỏi người học đại chúng."
    ], ["be aware of", "fully aware", "raise awareness"], "I was not aware this rule.", "I was not aware of this rule.", "Tính từ 'aware' bắt buộc đi với giới từ 'OF' trước danh từ ('aware OF this rule') hoặc 'aware that...'.", ["conscious", "informed"], ["unaware"], "Cụm vàng B1: 'be aware OF + N/V-ing' và 'raise awareness OF...' (nâng cao nhận thức)."),
    ("B1", "balance", "/ˈbæl.əns/", "noun", ["daily", "business"], "An even, steady, healthy proportion between study, rest, and work.", "sự cân bằng, số dư", ["balances"], [
        "Maintain a steady balance between reading input and active spoken practice.",
        "Healthy evening sleep restores mental balance after demanding coding sprints."
    ], [
        "Duy trì sự cân bằng ổn định giữa lượng đọc nạp vào và thực hành nói chủ động.",
        "Giấc ngủ tối lành mạnh khôi phục sự cân bằng tinh thần sau các chặng lập trình căng thẳng."
    ], ["work-life balance", "keep balance", "balanced diet"], "Keep a balance of study and rest.", "Keep a balance between study and rest.", "Cân bằng giữa hai yếu tố A và B dùng giới từ 'between': 'balance BETWEEN A and B'.", ["equilibrium", "harmony"], ["imbalance"], "'Balanced diet' = chế độ ăn cân bằng; 'lose one's balance' = mất thăng bằng."),
    ("B1", "barrier", "/ˈbær.i.ər/", "noun", ["general", "business"], "An obstacle, wall, or language hurdle making smooth communication or access harder.", "rào cản, thanh chắn", ["barriers"], [
        "Bilingual examples lower the language barrier so shy beginners dare to speak early.",
        "Safety barriers keep pedestrians safely separated from busy express lanes."
    ], [
        "Ví dụ song ngữ hạ thấp rào cản ngôn ngữ để người mới rụt rè dám mở lời từ sớm.",
        "Thanh chắn an toàn giữ người đi bộ tách biệt an toàn khỏi làn xe chạy nhanh."
    ], ["language barrier", "break down barriers", "safety barrier"], "Overcome a barrier in English.", "Overcome a language barrier.", "Nói rào cản ngôn ngữ ghép trực tiếp 'language barrier' cùng động từ 'overcome / break down'.", ["obstacle", "hurdle"], ["bridge"], "Cụm rất hay cho IELTS/giao tiếp: 'break down language barriers' (phá bỏ rào cản ngôn ngữ)."),
    ("B1", "belief", "/bɪˈliːf/", "noun", ["general"], "A strong firm feeling that an idea or principle is true and trustworthy.", "niềm tin, tín ngưỡng", ["beliefs"], [
        "Honest feedback strengthens learners' belief in their steady daily improvement.",
        "Cultural festivals reflect traditional local beliefs across generations."
    ], [
        "Phản hồi trung thực củng cố niềm tin của người học vào sự tiến bộ đều đặn hằng ngày.",
        "Lễ hội văn hóa phản ánh những tín ngưỡng truyền thống địa phương qua nhiều thế hệ."
    ], ["strong belief", "beyond belief", "hold a belief"], "His believe is very strong.", "His belief is very strong.", "Phân biệt chính tả: động từ tin tưởng viết '-ve' ('believe'), danh từ niềm tin viết '-f' ('belief', số nhiều 'beliefs')!", ["conviction", "faith"], ["doubt"], "Cặp V/N đuôi -ve / -f: 'believe' (V) -> 'belief' (N, số nhiều 'beliefs'); 'live' -> 'life'."),
    ("B1", "border", "/ˈbɔː.dər/", "noun", ["travel", "general"], "The official line separating two countries or regions, or a decorative frame edge.", "biên giới, đường viền", ["borders"], [
        "Keep passports handy whenever express coaches approach international border gates.",
        "High-contrast tactile card borders help tired eyes distinguish interactive buttons cleanly."
    ], [
        "Giữ hộ chiếu sẵn trên tay bất cứ khi nào xe khách tiến gần cửa khẩu biên giới quốc tế.",
        "Đường viền thẻ có độ tương phản cao giúp đôi mắt mỏi phân biệt rõ các nút tương tác."
    ], ["cross the border", "border control", "card border"], "Cross across the border line.", "Cross the border.", "Chỉ cần nói gọn 'cross the border' (qua biên giới), không thêm thừa 'across' hay 'line'.", ["boundary", "frontier"], ["interior"], "Vừa dùng trong du lịch ('cross the border') vừa dùng trong thiết kế UI ('button border')."),
    ("B1", "brief", "/briːf/", "adjective", ["business", "general"], "Lasting only a short amount of time or expressed clearly in few crisp words.", "ngắn gọn, vắn tắt", ["briefer", "briefest"], [
        "Post a brief factual status summary listing exact verified counts only.",
        "Rain eased after a brief fifteen-minute afternoon shower."
    ], [
        "Đăng bản tóm tắt trạng thái ngắn gọn chỉ nêu đúng số liệu đã kiểm chứng.",
        "Mưa ngớt sau một cơn rào chiều ngắn mười lăm phút."
    ], ["in brief", "brief summary", "brief pause"], "He spoke very brief.", "He spoke briefly.", "Bổ nghĩa cho động từ 'spoke' dùng trạng từ 'briefly'; 'in brief' = tóm lại.", ["concise", "short"], ["lengthy", "verbose"], "'In brief' = tóm lại ngắn gọn; 'briefing' = buổi họp giao ban nhanh."),
    ("B1", "campaign", "/kæmˈpeɪn/", "noun", ["business", "general"], "An organized series of coordinated activities aimed at a public social or business goal.", "chiến dịch", ["campaigns"], [
        "Schools launched a winter reading campaign encouraging twenty daily study minutes.",
        "Clean ocean campaigns inspired thousands of coastal volunteers."
    ], [
        "Các trường phát động chiến dịch đọc sách mùa đông khuyến khích hai mươi phút học mỗi ngày.",
        "Các chiến dịch làm sạch đại dương đã truyền cảm hứng cho hàng nghìn tình nguyện viên ven biển."
    ], ["launch a campaign", "reading campaign", "public campaign"], "Pronounce the g in campaign.", "Keep g silent in campaign.", "Chữ 'g' trong 'campaign' là âm câm: đọc /kæmˈpeɪn/.", ["drive", "initiative"], [], "Âm 'g' câm trong '-gn': 'campaign' /kæmˈpeɪn/, giống 'sign', 'foreign', 'design'."),
    ("B1", "capable", "/ˈkeɪ.pə.bəl/", "adjective", ["business", "general"], "Having the skill, knowledge, and steadiness required to carry out a task well.", "có năng lực, có khả năng", [], [
        "Consistent learners are completely capable of holding natural B1 interviews.",
        "Ensure automated checkers remain capable of spotting swapped proper-name clones."
    ], [
        "Người học kiên trì hoàn toàn có khả năng thực hiện phỏng vấn B1 tự nhiên.",
        "Bảo đảm bộ kiểm tra tự động luôn đủ khả năng phát hiện các câu nhái chỉ đổi tên riêng."
    ], ["capable of doing", "highly capable", "capable leader"], "She is capable to solve it.", "She is capable of solving it.", "Cảnh báo bẫy thi kinh điển: 'able TO V', nhưng 'capable OF + V-ing'!", ["competent", "able"], ["incapable"], "Công thức vàng B1: 'be able TO V' = 'be capable OF + V-ing'!"),
    ("B1", "cause", "/kɔːz/", "verb", ["science", "general"], "To make an accident, delay, bug, or change happen directly.", "gây ra, dẫn đến", ["causes", "caused", "causing"], [
        "Skipping contrast checks can cause hard-to-read buttons inside dark themes.",
        "Heavy coastal winds caused brief ferry schedule adjustments this morning."
    ], [
        "Bỏ qua kiểm tra tương phản có thể gây ra lỗi nút khó đọc trong giao diện nền tối.",
        "Gió biển mạnh đã gây ra sự điều chỉnh ngắn lịch chạy phà sáng nay."
    ], ["cause a problem", "root cause", "good cause"], "Fog caused us arriving late.", "Fog caused us to arrive late.", "Cấu trúc chuẩn: 'cause + ai + TO + V' ('caused us to arrive late'), không dùng V-ing.", ["trigger", "lead to"], ["prevent"], "Nhớ công thức: 'cause someone TO V' và 'cause + danh từ' ('cause controversy')."),
    ("B1", "ceremony", "/ˈser.ɪ.mə.ni/", "noun", ["general", "daily"], "A formal public or traditional event marking graduations, awards, or holidays.", "buổi lễ, nghi lễ", ["ceremonies"], [
        "Graduating students wore neat gowns during June's joyful award ceremony.",
        "Opening ceremonies greet incoming first-year students warmly every September."
    ], [
        "Sinh viên tốt nghiệp mặc áo lễ gọn gàng trong buổi lễ trao giải vui tươi tháng Sáu.",
        "Lễ khai giảng chào đón các tân sinh viên nồng hậu mỗi tháng Chín."
    ], ["award ceremony", "opening ceremony", "wedding ceremony"], "Attend to the opening ceremony.", "Attend the opening ceremony.", "'Attend' là ngoại động từ đi thẳng với sự kiện ('attend the ceremony'), không dùng 'to'.", ["ritual", "observance"], [], "Phụ âm + '-y' sang số nhiều: 'ceremonies'."),
    ("B1", "charity", "/ˈtʃær.ə.ti/", "noun", ["daily", "business"], "An organization raising money, books, or food generously for people in need.", "tổ chức từ thiện, lòng nhân ái", ["charities"], [
        "Students donated two hundred clean English storybooks to a rural literacy charity.",
        "Local volunteers organized a warm winter coat drive for charity."
    ], [
        "Học sinh quyên tặng hai trăm cuốn truyện tiếng Anh sạch đẹp cho tổ chức xóa mù chữ nông thôn.",
        "Tình nguyện viên địa phương tổ chức đợt gom áo ấm mùa đông làm từ thiện."
    ], ["donate to charity", "charity event", "for charity"], "We raised money for charities goal.", "We raised money for charity.", "Làm từ thiện nói ngắn gọn 'for charity' (không đếm được) hoặc nhắc tên một tổ chức 'a charity'.", ["nonprofit", "philanthropy"], [], "'For charity' = vì mục đích từ thiện."),
    ("B1", "claim", "/kleɪm/", "verb", ["business", "general"], "To state clearly that something is true, or collect checked baggage/rights.", "khẳng định, tuyên bố, nhận (đồ)", ["claims", "claimed", "claiming"], [
        "Never claim full pronunciation accuracy when only evaluating written speech text.",
        "Passengers headed downstairs immediately to claim checked suitcases."
    ], [
        "Không bao giờ khẳng định đo chính xác phát âm âm vị khi mới chỉ đánh giá trên văn bản nhận diện.",
        "Hành khách đi thẳng xuống tầng dưới để nhận lại va-li ký gửi."
    ], ["claim that", "baggage claim", "make a claim"], "He claimed knowing the truth.", "He claimed to know the truth. / claimed that he knew.", "Theo sau 'claim' dùng 'TO V' hoặc mệnh đề 'that...', không dùng V-ing.", ["assert", "state"], ["deny"], "Quy tắc B1: 'claim TO V' (khẳng định làm gì) và 'baggage claim' (khu nhận hành lý sân bay)."),
    ("B1", "clue", "/kluː/", "noun", ["general"], "A small helpful hint or detail leading toward solving a puzzle or guessing meaning.", "manh mối, gợi ý", ["clues"], [
        "Time words like 'yesterday' give learners an instant clue about past tense.",
        "Contextual vocabulary glossaries provide clear clues without spoiling whole stories."
    ], [
        "Các từ chỉ thời gian như 'yesterday' cho người học manh mối ngay lập tức về thì quá khứ.",
        "Bảng từ vựng theo ngữ cảnh cung cấp manh mối rõ ràng mà không làm lộ hết câu chuyện."
    ], ["context clue", "give a clue", "no clue"], "I don't have clue about it.", "I have no clue about it. / don't have a clue.", "Cần mạo từ 'a' hoặc từ phủ định 'no': 'I have no clue' / 'I don't have a clue'.", ["hint", "cue"], [], "Câu giao tiếp tự nhiên khi chịu thua không biết: 'I have no clue!'."),
    ("B1", "comment", "/ˈkɒm.ent/", "noun", ["general", "technology"], "A brief written or spoken remark giving feedback, opinion, or notes.", "lời bình luận, nhận xét", ["comments"], [
        "Leave constructive comments explaining why each edit improves readability.",
        "Readers shared warm encouraging comments beneath the winter short story."
    ], [
        "Để lại nhận xét mang tính xây dựng giải thích vì sao mỗi chỉnh sửa giúp bài dễ đọc hơn.",
        "Độc giả chia sẻ nhiều bình luận động viên ấm áp bên dưới truyện ngắn mùa đông."
    ], ["leave a comment", "comment on", "no comment"], "He commented about my essay.", "He commented on my essay.", "Bình luận về vấn đề gì dùng giới từ 'on': 'comment ON something' (cả danh từ lẫn động từ).", ["remark", "note"], [], "Giới từ chuẩn: 'comment ON' (không dùng 'about' hay 'for')."),
    ("B1", "commit", "/kəˈmɪt/", "verb", ["business", "general"], "To promise sincerely to stick with a habit, or save code cleanly in version control.", "cam kết, dốc lòng, ghi nhận", ["commits", "committed", "committing"], [
        "Commit calmly to fifteen daily minutes rather than promising exhausting three-hour marathons.",
        "Run targeted tests cleanly before you commit final edits to shared branches."
    ], [
        "Cam kết bình tĩnh mười lăm phút mỗi ngày thay vì hứa những chặng học ba tiếng kiệt sức.",
        "Chạy kiểm thử trọng tâm sạch sẽ trước khi lưu các chỉnh sửa cuối cùng lên nhánh chung."
    ], ["commit to", "committed to", "commit changes"], "He is committed to study hard.", "He is committed to studying hard.", "Cảnh báo bẫy thi kinh điển: trong 'be committed TO', chữ 'to' là GIỚI TỪ nên theo sau là V-ing ('committed to studying')!", ["dedicate", "pledge"], ["abandon"], "Gấp đôi chữ 't': 'committed'; nhớ 'be committed TO + V-ing'!"),
    ("B1", "community", "/kəˈmjuː.nə.ti/", "noun", ["daily", "general"], "A supportive group of neighbors, learners, or residents sharing common spaces and care.", "cộng đồng", ["communities"], [
        "Friendly language learning communities encourage shy beginners to practice aloud.",
        "Neighbors gathered cleanly to plant shade trees across the community park."
    ], [
        "Các cộng đồng học ngoại ngữ thân thiện khích lệ người mới rụt rè dám luyện nói thành tiếng.",
        "Hàng xóm tụ họp gọn gàng trồng cây bóng mát khắp công viên cộng đồng."
    ], ["local community", "community center", "online community"], "Our communities helps neighbors.", "Our community helps neighbors.", "Một cộng đồng chia số ít ('Our community helps...'); số nhiều là 'communities'.", ["neighborhood", "society"], [], "Từ gia đình: 'communicate' (giao tiếp) và 'community' (cộng đồng) đều có gốc chung 'commun-' (chia sẻ cùng nhau)."),
    ("B1", "companion", "/kəmˈpæn.jən/", "noun", ["daily", "general"], "A warm trusted friend, pet, or mascot traveling or studying alongside you.", "người bạn đồng hành", ["companions"], [
        "Lexi acts as a warm bilingual companion ready for casual chat or gentle practice.",
        "A loyal pocket notebook serves as an indispensable travel companion."
    ], [
        "Lexi đóng vai trò người bạn đồng hành song ngữ ấm áp, sẵn sàng trò chuyện tự nhiên hay luyện tập nhẹ nhàng.",
        "Cuốn sổ tay bỏ túi trung thành là người bạn đồng hành không thể thiếu khi đi xa."
    ], ["travel companion", "study companion", "loyal companion"], "He is a good companion of me.", "He is a good companion for me. / my good companion.", "Nói 'a companion FOR someone' hoặc 'my companion' tự nhiên hơn 'of me'.", ["partner", "buddy"], ["stranger"], "Nhớ tên vai trò của Lexi: 'AI Learning Companion' (bạn đồng hành học tập)!"),
    ("B1", "complaint", "/kəmˈpleɪnt/", "noun", ["business", "daily"], "A spoken or written message reporting poor service, noise, or faulty products.", "lời phàn nàn, khiếu nại", ["complaints"], [
        "Customer service logged only two minor delivery complaints during holiday week.",
        "Address honest learner complaints about repetitive prompts immediately."
    ], [
        "Bộ phận chăm sóc khách hàng chỉ ghi nhận hai khiếu nại giao hàng nhỏ trong tuần lễ.",
        "Giải quyết ngay những phản ánh chân thành của người học về việc câu hỏi bị lặp."
    ], ["make a complaint", "handle complaints", "valid complaint"], "I wrote a complain letter.", "I wrote a letter of complaint.", "Động từ 'complain' (không t) -> danh từ 'complaint' (có t ở cuối: 'letter of complaint').", ["protest", "grievance"], ["compliment"], "Phân biệt 2 danh từ rất hay nhầm: 'complAInt' (lời phàn nàn) vs 'complIment' (lời khen)!"),
    ("B1", "concentrate", "/ˈkɒn.sən.treɪt/", "verb", ["general"], "To direct all mental attention calmly onto one single reading or listening task.", "tập trung", ["concentrates", "concentrated", "concentrating"], [
        "Quiet study rooms without phone pop-ups help learners concentrate twice as easily.",
        "Concentrate on clear natural phrasing rather than rushing through fifty cards."
    ], [
        "Phòng học yên tĩnh không thông báo điện thoại giúp người học tập trung dễ dàng gấp đôi.",
        "Tập trung vào cách diễn đạt tự nhiên rõ ràng thay vì chạy lướt qua năm mươi thẻ."
    ], ["concentrate on", "hard to concentrate", "deep concentration"], "Concentrate in your pronunciation.", "Concentrate on your pronunciation.", "Tập trung vào điều gì luôn đi với giới từ 'on': 'concentrate ON' (giống 'focus ON').", ["focus", "attend"], ["distract"], "Luật sắt: 'concentrate ON' = 'focus ON'; danh từ là 'concentration'."),
    ("B1", "concept", "/ˈkɒn.sept/", "noun", ["science", "general"], "An abstract general idea, rule, or design principle underlying a subject.", "khái niệm", ["concepts"], [
        "Explain tricky tense concepts in plain everyday Vietnamese before showing exceptions.",
        "Spaced repetition is a simple yet powerful memory concept."
    ], [
        "Giải thích các khái niệm thì khó bằng tiếng Việt đời thường dễ hiểu trước khi nêu ngoại lệ.",
        "Lặp lại ngắt quãng là một khái niệm ghi nhớ đơn giản nhưng rất mạnh mẽ."
    ], ["key concept", "basic concept", "grasp a concept"], "Understand concept of this game.", "Understand the concept of this game.", "Danh từ đếm được số ít 'concept' cần mạo từ 'the/a'.", ["idea", "notion"], [], "Nói khái niệm cốt lõi: 'core concept'."),
    ("B1", "concern", "/kənˈsɜːn/", "noun", ["business", "general"], "A genuine worry about safety or quality, or an important matter of interest.", "mối lo ngại, sự quan tâm", ["concerns"], [
        "Privacy safety remains a top concern whenever syncing learner recordings online.",
        "Thank users warmly when they raise thoughtful accessibility concerns."
    ], [
        "An toàn quyền riêng tư luôn là mối quan tâm hàng đầu khi đồng bộ bản ghi âm lên mạng.",
        "Cảm ơn người dùng chân thành khi họ nêu ra các lo ngại hợp lý về khả năng tiếp cận."
    ], ["main concern", "cause concern", "be concerned about"], "I am concern about the time.", "I am concerned about the time.", "Tính từ mang nghĩa lo lắng phải thêm '-ed': 'be concerned ABOUT' (hoặc dùng danh từ 'have a concern').", ["worry", "matter"], ["indifference"], "Động từ/danh từ 'concern' -> tính từ bị động 'be concerned ABOUT' (lo ngại về)."),
    ("B1", "conclude", "/kənˈkluːd/", "verb", ["general", "science"], "To bring an essay, talk, or meeting to a clear closing point, or decide from facts.", "kết luận, kết thúc", ["concludes", "concluded", "concluding"], [
        "Conclude short C1 presentations cleanly by summarizing one memorable practical takeaway.",
        "Researchers conclude from trials that short spaced reviews beat midnight cramming."
    ], [
        "Kết thúc bài thuyết trình C1 ngắn gọn gàng bằng cách tóm tắt một điểm rút ra thực tế đáng nhớ.",
        "Các nhà nghiên cứu kết luận từ thử nghiệm rằng ôn giãn cách ngắn hiệu quả hơn học nhồi nửa đêm."
    ], ["conclude that", "conclude with", "in conclusion"], "Let me conclude my speech by saying thanks.", "Let me conclude my speech with a thank-you.", "Kết thúc bài nói bằng thứ gì dùng 'conclude WITH'; suy ra kết luận dùng 'conclude that...'.", ["finish", "deduce"], ["begin", "open"], "Động từ 'conclude' -> danh từ 'conclusion' ('in conclusion' = tóm lại, kết luận lại)."),
    ("B1", "condition", "/kənˈdɪʃ.ən/", "noun", ["general", "science"], "The current state of health, weather, or an item, or a required rule in an agreement.", "điều kiện, tình trạng", ["conditions"], [
        "Used textbooks donated to the library must stay in clean readable condition.",
        "Check mountain road weather conditions before booking weekend bus seats."
    ], [
        "Sách giáo khoa cũ tặng thư viện phải giữ ở tình trạng sạch sẽ đọc được.",
        "Kiểm tra điều kiện thời tiết đường núi trước khi đặt vé xe buýt cuối tuần."
    ], ["in good condition", "weather conditions", "on condition that"], "The car is in good conditions.", "The car is in good condition.", "Tình trạng bảo quản đồ vật dùng dạng không đếm được số ít: 'in good condition' (không thêm -s).", ["state", "requirement"], [], "Phân biệt: 'in good condition' (tình trạng tốt — không s) vs 'weather/working conditions' (điều kiện thời tiết/làm việc — có s)."),
    ("B1", "confess", "/kənˈfes/", "verb", ["daily", "general"], "To admit honestly that you made a mistake or forgot an assignment.", "thú nhận, thừa nhận", ["confesses", "confessed", "confessing"], [
        "He laughed and had to confess that he had forgotten his friend's birthday date.",
        "Be honest and confess early whenever a test build breaks rather than hiding errors."
    ], [
        "Anh ấy bật cười và đành thú nhận mình đã quên mất ngày sinh nhật của bạn.",
        "Trung thực thừa nhận sớm bất cứ khi nào bản dựng thử nghiệm bị lỗi thay vì che giấu."
    ], ["confess to", "honestly confess", "confess a mistake"], "He confessed to break the cup.", "He confessed to breaking the cup.", "Trong 'confess TO', chữ 'to' là GIỚI TỪ nên theo sau là V-ing ('confess to breaking')!", ["admit", "acknowledge"], ["deny", "conceal"], "Tận cùng '-ss' chia '-es': 'confesses'; chú ý cấu trúc 'confess TO + V-ing'!"),
    ("B1", "confuse", "/kənˈfjuːz/", "verb", ["general"], "To mix up two similar words or make someone feel uncertain what to do.", "làm nhầm lẫn, gây bối rối", ["confuses", "confused", "confusing"], [
        "Beginners often confuse 'lose' and 'loose' until reading side-by-side examples.",
        "Vague unlabeled icons confuse new users far more than plain concise labels."
    ], [
        "Người mới hay nhầm lẫn giữa 'lose' và 'loose' cho tới khi đọc các ví dụ đối chiếu cạnh nhau.",
        "Biểu tượng mơ hồ không nhãn chữ làm người dùng mới bối rối hơn nhiều so với nhãn chữ súc tích."
    ], ["confuse A with B", "feel confused", "confusing rule"], "Don't confuse lend to borrow.", "Don't confuse lend with borrow.", "Nhầm lẫn cái này với cái kia dùng giới từ 'with': 'confuse A WITH B'.", ["mix up", "puzzle"], ["clarify"], "Phân biệt: 'I am confused' (tôi bị rối) vs 'This rule is confusing' (quy tắc này khó hiểu); 'confuse A WITH B'."),
    ("B1", "congratulate", "/kənˈɡrætʃ.ə.leɪt/", "verb", ["daily", "business"], "To tell someone warmly how proud and happy you feel about their achievement.", "chúc mừng", ["congratulates", "congratulated", "congratulating"], [
        "Friends gathered warmly to congratulate Minh on winning the speaking gold medal.",
        "Let us congratulate our teammate sincerely on launching the clean audio fix."
    ], [
        "Bạn bè tụ họp nồng nhiệt để chúc mừng Minh đã giành huy chương vàng cuộc thi nói.",
        "Hãy chân thành chúc mừng đồng đội của chúng ta vì đã hoàn thành bản vá âm thanh gọn gàng."
    ], ["congratulate someone on", "congratulations on", "warmly congratulate"], "Congratulate him for his success.", "Congratulate him on his success.", "Cảnh báo bẫy thi TOEIC/IELTS: chúc mừng ai về điều gì BẮT BUỘC dùng giới từ 'ON' ('congratulate someone ON + N/V-ing'), KHÔNG dùng 'for'!", ["applaud", "praise"], [], "Luật sắt: 'congratulate someone ON something' (cũng dùng 'ON' cho danh từ 'Congratulations ON...!')!"),
    ("B1", "conscious", "/ˈkɒn.ʃəs/", "adjective", ["science", "general"], "Awake and mentally aware of surroundings, details, or health habits.", "có ý thức, tỉnh táo", [], [
        "Make a conscious effort to pause between clauses instead of rushing syllables.",
        "Health-conscious shoppers inspect nutrition labels carefully before buying snacks."
    ], [
        "Chủ động nỗ lực ngắt nghỉ giữa các mệnh đề thay vì đọc dồn dập các âm tiết.",
        "Người mua sắm có ý thức sức khỏe xem kỹ nhãn dinh dưỡng trước khi mua đồ ăn nhẹ."
    ], ["conscious effort", "be conscious of", "health-conscious"], "Be conscious about safety rules.", "Be conscious of safety rules.", "Tương tự 'aware', tính từ 'conscious' đi với giới từ 'OF': 'be conscious OF'.", ["aware", "mindful"], ["unconscious", "unaware"], "Phát âm đặc biệt: '-sci-' đọc /ʃ/: CON-scious /ˈkɒn.ʃəs/; đi với giới từ 'OF'."),
    ("B1", "consist", "/kənˈsɪst/", "verb", ["general", "science"], "To be made up or formed from several specific parts or stages.", "bao gồm, cấu thành từ", ["consists", "consisted", "consisting"], [
        "Each complete adaptive session consists of sixty percent new items and forty review items.",
        "Balanced meals consist mainly of vegetables, whole grains, and clean protein."
    ], [
        "Mỗi phiên học thích ứng hoàn chỉnh gồm sáu mươi phần trăm mục mới và bốn mươi phần trăm mục ôn tập.",
        "Bữa ăn cân bằng chủ yếu gồm rau xanh, ngũ cốc nguyên hạt và chất đạm sạch."
    ], ["consist of", "consist in", "mainly consist"], "The test is consisted of 5 parts.", "The test consists of 5 parts.", "Cảnh báo lỗi nặng: 'consist OF' KHÔNG BAO GIỜ chia bị động ('is consisted of' -> SAI hoàn toàn; chỉ dùng chủ động 'consists of')!", ["comprise", "contain"], [], "Luật sắt B1: 'consist OF' luôn chia CHỦ ĐỘNG (KHÔNG BAO GIỜ dùng 'be consisted of')!"),
    ("B1", "constant", "/ˈkɒn.stənt/", "adjective", ["science", "general"], "Continuing steadily without pausing or changing unpredictably over time.", "liên tục, không đổi, bền bỉ", [], [
        "Constant small daily improvements achieve far more than sudden weekend bursts.",
        "Keep refrigerator storage temperatures constant so fresh milk lasts longer."
    ], [
        "Những tiến bộ nhỏ liên tục mỗi ngày mang lại kết quả lớn hơn nhiều so với dồn sức đột ngột cuối tuần.",
        "Giữ nhiệt độ ngăn tủ lạnh ổn định không đổi để sữa tươi bảo quản được lâu hơn."
    ], ["constant effort", "constant speed", "remain constant"], "He practices English constant.", "He practices English constantly.", "Bổ nghĩa cho động từ 'practices' dùng trạng từ 'constantly'.", ["steady", "continuous"], ["irregular", "variable"], "'Constant' (liên tục đều đặn) -> 'constantly' (liên tục); đối lập 'occasional'."),
    ("B1", "consume", "/kənˈsjuːm/", "verb", ["science", "daily"], "To eat or drink food, or use up electric energy, fuel, or study time.", "tiêu thụ, sử dụng hết", ["consumes", "consumed", "consuming"], [
        "Idle background listeners consume zero tokens until an active event wakes them.",
        "Athletes consume plenty of clean water and bananas during hot summer races."
    ], [
        "Trạng thái chờ thụ động không tiêu thụ chút tài nguyên nào cho tới khi có thông điệp đánh thức.",
        "Vận động viên tiêu thụ nhiều nước sạch và chuối trong các giải chạy mùa hè nóng."
    ], ["consume energy", "consume time", "time-consuming"], "Old fridges consume much powers.", "Old fridges consume a lot of power.", "'Power' (điện năng) không đếm được, không thêm '-s'.", ["use up", "absorb"], ["save", "conserve"], "Họ từ chuẩn: 'consume' (tiêu thụ) -> 'consumer' (người tiêu dùng) -> 'consumption' (sự tiêu thụ)."),
    ("B1", "contain", "/kənˈteɪn/", "verb", ["general", "science"], "To hold something inside a box, file, or sentence, or hold back emotions.", "chứa đựng, bao gồm", ["contains", "contained", "containing"], [
        "Validated vocabulary entries must never contain broken characters or placeholder text.",
        "Fresh oranges naturally contain generous vitamin C and fiber."
    ], [
        "Mục từ vựng đã kiểm định không bao giờ được chứa ký tự lỗi phông hay văn bản giữ chỗ.",
        "Cam tươi tự nhiên chứa dồi dào vitamin C và chất xơ."
    ], ["contain details", "contain errors", "self-contained"], "This jar is containing honey.", "This jar contains honey.", "'Contain' diễn tả trạng thái chứa sẵn bên trong nên không chia tiếp diễn ('contains').", ["hold", "include"], ["lack", "exclude"], "Không chia tiếp diễn với 'contain'; danh từ là 'container' (vật chứa / thùng hàng)."),
    ("B1", "content", "/ˈkɒn.tent/", "noun", ["technology", "general"], "The ideas, lessons, or audio materials inside a course, book, or webpage.", "nội dung, sự hài lòng", ["contents"], [
        "Original bilingual content deserves careful human QA before reaching public learners.",
        "Check the book's table of contents quickly to locate chapter six."
    ], [
        "Nội dung song ngữ tự biên soạn xứng đáng được kiểm duyệt kỹ bởi con người trước khi đến tay người học.",
        "Xem nhanh mục lục sách để tìm vị trí chương sáu."
    ], ["table of contents", "educational content", "feel content"], "Many contents are missing here.", "A lot of content is missing here.", "Khi chỉ nội dung học liệu nói chung dùng không đếm được 'content'; 'contents' (có s) là mục lục sách hoặc đồ vật bên trong túi.", ["material", "substance"], [], "Lưu ý 2 trọng âm: danh từ 'CON-tent' (/ˈkɒn.tent/: nội dung), tính từ 'con-TENT' (/kənˈtent/: hài lòng)!"),
    ("B1", "control", "/kənˈtrəʊl/", "verb", ["business", "technology"], "To guide, limit, or manage a process, voice volume, or budget steadily.", "kiểm soát, điều khiển", ["controls", "controlled", "controlling"], [
        "Slow controlled breathing keeps nervous voices steady during live interviews.",
        "Quality checks control strictly whether draft cards stay hidden from learners."
    ], [
        "Hít thở chậm có kiểm soát giữ giọng nói bớt run khi phỏng vấn trực tiếp.",
        "Kiểm tra chất lượng kiểm soát chặt chẽ xem thẻ nháp có bị ẩn khỏi người học hay không."
    ], ["under control", "out of control", "control panel"], "She cannot control over anger.", "She cannot control her anger.", "Động từ 'control' đi thẳng với tân ngữ ('control her anger'), chỉ danh từ mới dùng 'control OVER'.", ["manage", "regulate"], ["lose control"], "Gấp đôi chữ 'l': 'controlled', 'controlling'; cụm hay: 'under control' (trong tầm kiểm soát)."),
    ("B1", "cope", "/kəʊp/", "verb", ["daily", "business"], "To deal calmly and successfully with a tough deadline or busy workload.", "đối phó, xoay xở ổn thỏa", ["copes", "coped", "coping"], [
        "Breaking large tasks into short checklists helps students cope with exam pressure.",
        "Resilient teams cope calmly whenever sudden server spikes appear."
    ], [
        "Chia nhỏ nhiệm vụ lớn thành danh sách ngắn giúp học sinh xoay xở ổn thỏa trước áp lực thi cử.",
        "Những đội ngũ vững vàng xử lý bình tĩnh bất cứ khi nào lượng truy cập máy chủ tăng đột biến."
    ], ["cope with", "cope well", "coping strategy"], "How do you cope up with stress?", "How do you cope with stress?", "Cảnh báo lỗi siêu phổ biến: chỉ dùng 'cope WITH' (KHÔNG bao giờ chèn 'up' thành 'cope up with'!).", ["manage", "handle"], ["collapse"], "Luật sắt B1: luôn dùng 'cope WITH + vấn đề' — tuyệt đối không viết 'cope up with'!"),
    ("B1", "courage", "/ˈkʌr.ɪdʒ/", "noun", ["general"], "Calm mental bravery to speak up, admit errors, or try new skills despite fear.", "lòng can đảm, dũng khí", [], [
        "Speaking aloud for the first time in a new language takes genuine courage.",
        "Honest engineering takes courage to highlight open bugs rather than hiding them."
    ], [
        "Mở lời nói thành tiếng lần đầu tiên bằng một ngoại ngữ đòi hỏi sự can đảm thực sự.",
        "Kỹ thuật trung thực cần dũng khí nêu rõ lỗi còn tồn tại thay vì che giấu."
    ], ["have the courage to", "take courage", "show courage"], "He has very courage.", "He has a lot of courage. / He is very courageous.", "'Courage' là danh từ không đếm được nên dùng 'a lot of courage', không ghép 'very + danh từ'.", ["bravery", "nerve"], ["cowardice", "fear"], "Đọc chữ 'ou' thành /ʌ/: CUR-age /ˈkʌr.ɪdʒ/; tính từ là 'courageous' (can đảm), động từ 'encourage' (khích lệ)."),
    ("B1", "crisis", "/ˈkraɪ.sɪs/", "noun", ["business", "science"], "A sudden dangerous turning point requiring calm, urgent, coordinated decisions.", "cuộc khủng hoảng", ["crises"], [
        "Practiced backup drills prepare operations teams smoothly for any database crisis.",
        "Clear public communication calms rumors rapidly during a community health crisis."
    ], [
        "Diễn tập sao lưu định kỳ giúp đội vận hành sẵn sàng bình tĩnh trước mọi khủng hoảng cơ sở dữ liệu.",
        "Truyền thông công khai rõ ràng dập tắt tin đồn nhanh chóng trong cơn khủng hoảng y tế cộng đồng."
    ], ["financial crisis", "health crisis", "manage a crisis"], "Two crisis happened together.", "Two crises happened together.", "Danh từ gốc Hy Lạp tận cùng '-is' sang số nhiều đổi thành '-es': 'crisis -> crises' (/ˈkraɪ.siːz/).", ["emergency", "predicament"], ["stability"], "Số nhiều bất quy tắc học thuật: 'crisis' (/-sɪs/) -> 'crises' (/-siːz/), giống 'analysis -> analyses'."),
    ("B1", "criticize", "/ˈkrɪt.ɪ.saɪz/", "verb", ["general", "business"], "To point out faults or weaknesses sharply, or evaluate literary merit.", "chỉ trích, phê bình", ["criticizes", "criticized", "criticizing"], [
        "Thoughtful mentors criticize flawed sentences constructively while praising learner effort.",
        "Never criticize beginners for small pronunciation slips while they build fluency."
    ], [
        "Người hướng dẫn tinh tế chỉ ra chỗ sai của câu một cách xây dựng trong khi vẫn khen ngợi nỗ lực.",
        "Đừng bao giờ chỉ trích người mới vì lỗi phát âm nhỏ khi họ đang xây dựng độ trôi chảy."
    ], ["criticize for", "harshly criticize", "constructive criticism"], "They criticized me about my draft.", "They criticized me for my draft.", "Phê bình ai vì điều gì dùng giới từ 'for': 'criticize someone FOR something'.", ["fault", "critique"], ["praise", "compliment"], "Họ từ đầy đủ: 'criticize' (V) -> 'criticism' (N: sự phê bình) -> 'critic' (nhà phê bình) -> 'critical' (tính từ)."),
    ("B1", "currency", "/ˈkʌr.ən.si/", "noun", ["business", "travel"], "The official paper and coin money system used across a particular nation.", "tiền tệ", ["currencies"], [
        "Check fair airport currency exchange rates carefully before swapping travel cash.",
        "Digital cards convert local currency automatically during overseas bookstore orders."
    ], [
        "Kiểm tra kỹ tỷ giá quy đổi tiền tệ hợp lý tại sân bay trước khi đổi tiền mặt du lịch.",
        "Thẻ số tự động quy đổi tiền tệ địa phương khi đặt mua sách ở hiệu sách nước ngoài."
    ], ["foreign currency", "local currency", "currency exchange"], "Change Vietnam currencies here.", "Exchange Vietnamese currency here.", "Dùng tính từ quốc tịch 'Vietnamese currency' và động từ 'exchange'.", ["legal tender", "money"], [], "Cụm du lịch quen thuộc: 'foreign currency' (ngoại tệ), 'currency exchange' (quầy đổi tiền)."),
    ("B1", "damage", "/ˈdæm.ɪdʒ/", "noun", ["science", "daily"], "Physical harm, breakage, or loss done to buildings, forests, or trust.", "thiệt hại, sự hư hại", [], [
        "Morning inspections showed zero flood damage inside the riverside bookshop.",
        "Exaggerated metrics cause lasting damage to user trust over time."
    ], [
        "Kiểm tra buổi sáng cho thấy hiệu sách ven sông không bị thiệt hại gì do lũ lụt.",
        "Số liệu thổi phồng gây tổn hại lâu dài cho niềm tin người dùng theo thời gian."
    ], ["cause damage", "minor damage", "repair damage"], "The wind made many damages.", "The wind caused a lot of damage.", "2 lỗi hay gặp nhất với 'damage': luôn KHÔNG đếm được (không thêm '-s') và đi với động từ 'cause/do damage' (không dùng 'make')!", ["harm", "destruction"], ["repair", "benefit"], "Luật sắt B1: 'damage' KHÔNG có '-s' (số ít không đếm được); còn 'damages' có s chỉ tiền bồi thường pháp lý!"),
    ("B1", "deal", "/diːl/", "verb", ["business", "general"], "To handle a tough challenge calmly, or reach a fair trade agreement.", "xử lý, giải quyết, thỏa thuận", ["deals", "dealt", "dealing"], [
        "Experienced engineers deal calmly with flaky clocks before merging test suites.",
        "How do you usually deal with unfamiliar phrasal verbs inside news articles?"
    ], [
        "Kỹ sư giàu kinh nghiệm xử lý bình tĩnh lỗi đồng hồ chập chờn trước khi gộp bộ kiểm thử.",
        "Bạn thường xử lý thế nào khi gặp cụm động từ lạ trong bài báo tiếng Anh?"
    ], ["deal with", "great deal of", "make a deal"], "Let us deal this issue fast.", "Let us deal with this issue fast.", "Khi mang nghĩa giải quyết/xử lý vấn đề, bắt buộc phải có giới từ 'with': 'deal WITH something'.", ["handle", "tackle"], ["ignore"], "Bất quy tắc: 'deal -> dealt -> dealt' (/delt/); luôn nhớ 'deal WITH + vấn đề'!"),
    ("B1", "decrease", "/dɪˈkriːs/", "verb", ["science", "business"], "To drop lower in size, price, noise, or error count gradually.", "giảm xuống", ["decreases", "decreased", "decreasing"], [
        "Acoustic window panels noticeably decrease noisy street traffic inside classrooms.",
        "Daily spelling drills steadily decrease tricky vowel errors."
    ], [
        "Tấm cách âm cửa sổ giảm rõ rệt tiếng xe cộ ồn ào trong phòng học.",
        "Bài tập đánh vần hằng ngày giảm đều đặn các lỗi nguyên âm dễ nhầm."
    ], ["sharply decrease", "decrease by", "gradual decrease"], "Errors decreased down by half.", "Errors decreased by half.", "'Decrease' đã là giảm rồi nên tuyệt đối không ghép thêm 'down' gây dư thừa!", ["reduce", "drop"], ["increase", "rise"], "Cặp trái nghĩa biểu đồ: 'increase' (tăng) vs 'decrease' (giảm) — cả hai KHÔNG đi với 'up/down'!"),
    ("B1", "defeat", "/dɪˈfiːt/", "verb", ["general"], "To win decisively against a rival team, bad habit, or tough challenge.", "đánh bại, vượt qua", ["defeats", "defeated", "defeating"], [
        "Careful preparation helped our school chess team defeat last year's champions.",
        "Steady curiosity will eventually defeat beginner shyness."
    ], [
        "Chuẩn bị kỹ lưỡng giúp đội cờ vua trường chúng tôi đánh bại nhà vô địch năm ngoái.",
        "Sự tò mò bền bỉ cuối cùng sẽ chiến thắng nỗi rụt rè ban đầu."
    ], ["defeat an opponent", "admit defeat", "narrow defeat"], "We defeated against their team.", "We defeated their team.", "'Defeat' là ngoại động từ đi thẳng với đối thủ ('defeat someone'), không thêm 'against'.", ["beat", "overcome"], ["surrender", "lose to"], "Nhớ phân biệt: 'win a match' (thắng trận) vs 'beat / defeat a team' (thắng đối thủ)."),
    ("B1", "defend", "/dɪˈfend/", "verb", ["general", "business"], "To protect someone or argue clearly with evidence supporting a stance.", "bảo vệ, biện hộ", ["defends", "defended", "defending"], [
        "Practice how to defend a balanced debate stance calmly using two clear facts.",
        "Strong automated checks defend learner hubs against broken draft uploads."
    ], [
        "Luyện cách bảo vệ quan điểm tranh biện cân bằng một cách điềm tĩnh bằng hai dẫn chứng rõ.",
        "Các bước kiểm tra tự động vững chắc bảo vệ màn hình học tập khỏi bản nháp lỗi."
    ], ["defend against", "defend a viewpoint", "self-defense"], "Defend the truth from rumors.", "Defend the truth against rumors.", "Bảo vệ chống lại điều xấu dùng 'defend AGAINST/FROM'; danh từ là 'defense/defence'.", ["protect", "justify"], ["attack"], "Động từ 'defend' -> danh từ 'defense' (Mỹ) / 'defence' (Anh) -> tính từ 'defensive'."),
    ("B1", "define", "/dɪˈfaɪn/", "verb", ["general", "science"], "To explain clearly and precisely what a word, rule, or role means.", "định nghĩa, xác định rõ", ["defines", "defined", "defining"], [
        "Define beginner vocabulary using simple everyday English words before adding examples.",
        "Every clean factory stage must define clear pass/fail boundaries."
    ], [
        "Định nghĩa từ vựng sơ cấp bằng từ tiếng Anh đời thường đơn giản trước khi thêm ví dụ.",
        "Mỗi bước trong dây chuyền sản xuất sạch đều phải xác định ranh giới đạt/trượt rõ ràng."
    ], ["define clearly", "define a term", "by definition"], "Define me what 'lemma' means.", "Define what 'lemma' means for me.", "'Define' không nhận tân ngữ người trực tiếp như 'tell me'; dùng 'define X for me'.", ["explain", "specify"], ["confuse"], "Động từ 'define' -> danh từ 'definition' (chú ý chữ i biến đổi: def-i-ni-tion)."),
    ("B1", "delight", "/dɪˈlaɪt/", "noun", ["daily", "general"], "Warm joyful happiness and cheerful wonder.", "niềm vui thích, sự hân hoan", ["delights"], [
        "Glowing winter snowflakes brought cheerful delight to young learners.",
        "To everyone's delight, the outdoor concert cleared up into warm starlight."
    ], [
        "Những bông tuyết mùa đông lung linh mang lại niềm vui thích rạng rỡ cho các bạn nhỏ.",
        "Thật vui mừng cho mọi người, buổi hòa nhạc ngoài trời đã quang mây hiện sao ấm áp."
    ], ["to someone's delight", "take delight in", "delightful evening"], "We were delight with the show.", "We were delighted with the show.", "Cảm thấy hân hoan dùng tính từ '-ed' ('delighted WITH/BY'); 'to someone's delight' = thật vui sướng thay.", ["joy", "pleasure"], ["disappointment"], "Cụm văn hay: 'To my delight, ...' (Thật vui mừng cho tôi là,...)."),
    ("B1", "demand", "/dɪˈmɑːnd/", "noun", ["business", "general"], "Strong consumer need for goods, or an urgent firm request.", "nhu cầu (thị trường), sự đòi hỏi", ["demands"], [
        "High learner demand for realistic speaking practice inspired all twelve studio modes.",
        "Fresh organic fruit remains in steady demand throughout holiday seasons."
    ], [
        "Nhu cầu cao của người học về luyện nói thực tế đã truyền cảm hứng cho cả mười hai chế độ phòng thu.",
        "Trái cây hữu cơ tươi luôn có nhu cầu ổn định suốt các mùa lễ hội."
    ], ["in demand", "meet demand", "high demand"], "There is high demand of apps.", "There is high demand for apps.", "Nhu cầu đối với sản phẩm gì dùng giới từ 'for': 'demand FOR something' (không dùng 'of').", ["need", "requirement"], ["supply"], "Cặp kinh tế kinh điển: 'supply and demand' (cung và cầu); luôn dùng 'demand FOR...'."),
    ("B1", "deny", "/dɪˈnaɪ/", "verb", ["general", "business"], "To declare firmly that an accusation or claim is untrue, or block access.", "phủ nhận, từ chối cấp", ["denies", "denied", "denying"], [
        "Nobody can deny that reading aloud daily builds stronger rhythm.",
        "Strict permission checks deny draft items access to live learner endpoints."
    ], [
        "Không ai có thể phủ nhận rằng việc đọc to hằng ngày giúp rèn nhịp điệu vững hơn.",
        "Kiểm tra quyền nghiêm ngặt từ chối quyền lộ mặt của mục nháp trên API người học thật."
    ], ["deny doing", "cannot deny", "deny access"], "He denied to take the key.", "He denied taking the key.", "Cảnh báo bẫy: 'refuse TO V', nhưng 'deny + V-ing' ('denied taking' = phủ nhận đã lấy)!", ["reject", "contradict"], ["admit", "confirm"], "Luật sắt B1: 'deny + V-ing' (chối đã làm gì), đối lập 'admit + V-ing'!"),
    ("B1", "design", "/dɪˈzaɪn/", "verb", ["technology", "business"], "To plan the clear visual layout, structure, and usability of an app, bridge, or coat.", "thiết kế", ["designs", "designed", "designing"], [
        "Design legible winter palettes where dark and light text stay crisp everywhere.",
        "Engineers design safe idempotent scripts so reruns never create duplicate rows."
    ], [
        "Thiết kế bảng màu mùa đông dễ đọc sao cho chữ nền tối lẫn nền sáng đều sắc nét mọi nơi.",
        "Kỹ sư thiết kế kịch bản chạy lại an toàn để lần chạy thứ hai không tạo bản ghi trùng."
    ], ["design system", "well-designed", "by design"], "Pronounce g in design.", "Keep g silent in design.", "Chữ 'g' trong 'design' câm hoàn toàn (/dɪˈzaɪn/), nhưng đọc rõ trong 'signature'!", ["plan", "craft"], [], "Âm 'g' câm trong '-gn': 'design' /dɪˈzaɪn/."),
    ("B1", "deserve", "/dɪˈzɜːv/", "verb", ["general", "business"], "To earn praise, fair rest, or rewards honestly because of effort or merit.", "xứng đáng", ["deserves", "deserved", "deserving"], [
        "Honest daily effort deserves encouraging feedback rather than inflated synthetic praise.",
        "After solving thirty grammar cards carefully, you certainly deserve a warm tea break."
    ], [
        "Nỗ lực đều đặn trung thực xứng đáng nhận phản hồi khích lệ thay vì lời khen ảo thổi phồng.",
        "Sau khi giải cẩn thận ba mươi thẻ ngữ pháp, bạn hoàn toàn xứng đáng nghỉ ngơi nhấp chén trà ấm."
    ], ["deserve credit", "deserve a break", "well deserved"], "You are deserving a prize.", "You deserve a prize.", "Động từ trạng thái 'deserve' KHÔNG dùng ở thì tiếp diễn ('deserve', không phải 'are deserving').", ["earn", "merit"], [], "Không chia tiếp diễn với 'deserve'; đi với danh từ hoặc 'to V' ('deserve to win')."),
    ("B1", "determine", "/dɪˈtɜː.mɪn/", "verb", ["science", "general"], "To find out exact facts reliably, or decide firmly on a clear goal.", "xác định, quyết tâm", ["determines", "determined", "determining"], [
        "Meaning in full sentence context helps determine which preposition sounds natural.",
        "She remained determined to pass her B2 oral interview before summer."
    ], [
        "Ý nghĩa trong cả câu ngữ cảnh giúp xác định giới từ nào nghe tự nhiên.",
        "Cô ấy giữ vững quyết tâm vượt qua buổi phỏng vấn nói B2 trước mùa hè."
    ], ["determine whether", "be determined to", "determine the cause"], "Determine about the right rule.", "Determine the right rule.", "'Determine' đi thẳng với đối tượng ('determine the cause'), không thêm 'about'.", ["establish", "resolve"], ["hesitate"], "Động từ 'determine' -> danh từ 'determination' (sự quyết tâm)."),
    ("B1", "diagram", "/ˈdaɪ.ə.ɡræm/", "noun", ["science", "technology"], "A simple labeled drawing explaining how parts, steps, or sentences connect.", "biểu đồ, sơ đồ", ["diagrams"], [
        "A clean flowchart diagram clarifies how staged items move through admin review.",
        "Science textbooks pair short paragraphs with clear plant cell diagrams."
    ], [
        "Sơ đồ luồng rõ ràng giúp làm sáng tỏ cách mục chờ duyệt đi qua khâu kiểm định.",
        "Sách giáo khoa khoa học ghép đoạn văn ngắn cùng sơ đồ tế bào thực vật dễ hiểu."
    ], ["draw a diagram", "flow diagram", "labeled diagram"], "Look the diagram below.", "Look at the diagram below.", "Động từ 'look' nhìn vào vật gì phải có giới từ 'at': 'look AT the diagram'.", ["chart", "schematic"], [], "Phát âm 3 âm: DI-a-gram /ˈdaɪ.ə.ɡræm/."),
    ("B1", "diet", "/ˈdaɪ.ət/", "noun", ["daily", "science"], "The daily pattern of meals and drinks a person usually consumes for health.", "chế độ ăn uống", ["diets"], [
        "A balanced daily diet full of green vegetables keeps study stamina steady.",
        "Warm winter soups fit easily into a comforting healthy family diet."
    ], [
        "Chế độ ăn cân bằng giàu rau xanh hằng ngày giúp sức bền học tập ổn định.",
        "Các món súp mùa đông ấm dễ dàng hòa hợp vào chế độ ăn gia đình lành mạnh."
    ], ["balanced diet", "healthy diet", "on a diet"], "She is in a diet now.", "She is on a diet now.", "Đang theo chế độ ăn kiêng/dinh dưỡng luôn dùng giới từ 'on': 'on a diet' (không dùng 'in').", ["nutrition", "regimen"], [], "Nhớ giới từ cố định: 'be ON a balanced diet'."),
    ("B1", "digital", "/ˈdɪdʒ.ɪ.təl/", "adjective", ["technology"], "Using electronic computer data, apps, or screen displays rather than paper.", "kỹ thuật số", [], [
        "Digital spaced flashcards schedule due words automatically before memories fade.",
        "Back up important digital study notes neatly across two secure drives."
    ], [
        "Thẻ nhớ kỹ thuật số lên lịch tự động các từ đến hạn ôn trước khi trí nhớ phai mờ.",
        "Sao lưu gọn gàng các ghi chú học tập số quan trọng trên hai ổ lưu trữ an toàn."
    ], ["digital literacy", "digital tool", "digital age"], "Books are becoming more digitalized.", "Books are becoming more digital.", "Dùng tính từ gốc 'digital' gọn tự nhiên hơn nhiều so với 'digitalized'.", ["electronic", "online"], ["analog", "printed"], "Cụm xu hướng: 'digital literacy' (năng lực số), 'digital native'."),
    ("B1", "disaster", "/dɪˈzɑː.stər/", "noun", ["science", "general"], "A sudden destructive event like floods or earthquakes causing severe loss.", "thảm họa, thiên tai", ["disasters"], [
        "Early weather alerts help coastal fishing villages prepare safely before a storm disaster.",
        "Practicing restore backups turns potential data disasters into calm routine drills."
    ], [
        "Cảnh báo thời tiết sớm giúp làng chài ven biển chuẩn bị an toàn trước thiên tai bão tố.",
        "Diễn tập khôi phục sao lưu biến thảm họa dữ liệu tiềm ẩn thành thao tác kỹ thuật thường ngày."
    ], ["natural disaster", "disaster relief", "avoid disaster"], "A disaster was occurred last week.", "A disaster occurred last week.", "Tương tự 'happen', 'occur' không bao giờ chia thể bị động ('occurred', không phải 'was occurred').", ["catastrophe", "calamity"], ["blessing", "triumph"], "Cụm hay dùng trong bài đọc: 'natural disasters' (thiên tai tự nhiên); tính từ 'disastrous'."),
    ("B1", "discipline", "/ˈdɪs.ə.plɪn/", "noun", ["business", "general"], "Steady self-control to follow healthy study habits even when motivation dips.", "tính kỷ luật, ngành học", ["disciplines"], [
        "Quiet daily discipline—doing ten minutes even on tired evenings—builds real fluency.",
        "Engineering release discipline requires testing builds after final edits."
    ], [
        "Tính kỷ luật nhẹ nhàng hằng ngày — học mười phút ngay cả tối mệt — tạo nên sự lưu loát thật.",
        "Kỷ luật phát hành kỹ thuật đòi hỏi chạy kiểm thử bản dựng sau lần sửa cuối cùng."
    ], ["self-discipline", "strict discipline", "academic discipline"], "He lacks of self-discipline.", "He lacks self-discipline. / has a lack of self-discipline.", "Động từ 'lack' đi thẳng với danh từ ('lack self-discipline'), chỉ danh từ 'a lack OF' mới có 'of'!", ["self-control", "rigor"], ["chaos"], "Cảnh báo bẫy B1: 'lack X' (động từ KHÔNG of) vs 'a lack OF X' (danh từ CÓ of); 'discipline' (chữ c câm sau s: /ˈdɪs.ə.plɪn/)."),
    ("B1", "display", "/dɪˈspleɪ/", "verb", ["technology", "business"], "To show text, scores, badges, or artwork clearly on screens or museum walls.", "hiển thị, trưng bày", ["displays", "displayed", "displaying"], [
        "Explanation cards display only relevant populated sections without empty boxes.",
        "Museums display fragile ancient ceramics inside soft protective glass cases."
    ], [
        "Thẻ giải thích chỉ hiển thị những mục có nội dung liên quan mà không hiện ô trống.",
        "Bảo tàng trưng bày gốm cổ mong manh bên trong tủ kính bảo vệ dịu nhẹ."
    ], ["on display", "display clearly", "screen display"], "Museum displays out old pots.", "The museum displays old pots.", "'Display' không dùng kèm 'out'; cụm danh từ 'on display' = đang được trưng bày.", ["show", "exhibit"], ["hide", "conceal"], "Cụm triển lãm: 'be ON display' (đang trưng bày)."),
    ("B1", "distance", "/ˈdɪs.təns/", "noun", ["travel", "science"], "The measured space stretching between two locations, towns, or speakers.", "khoảng cách", ["distances"], [
        "Keep comfortable reading distance from glowing monitors to avoid tired eyes.",
        "Walking short distances daily instead of riding bikes strengthens legs naturally."
    ], [
        "Giữ khoảng cách đọc thoải mái với màn hình sáng để tránh mỏi mắt.",
        "Đi bộ quãng đường ngắn hằng ngày thay vì đi xe giúp đôi chân khỏe tự nhiên."
    ], ["in the distance", "long-distance", "walking distance"], "What is the distance between A with B?", "What is the distance between A and B?", "Cặp song hành cố định luôn là 'between A AND B', không dùng 'with'.", ["span", "gap"], ["closeness"], "Thành ngữ hữu ích: 'within walking distance' (đủ gần để đi bộ tới)."),
    ("B1", "donate", "/dəʊˈneɪt/", "verb", ["daily", "business"], "To give books, warm winter coats, blood, or funds generously to help others.", "quyên góp, hiến tặng", ["donates", "donated", "donating"], [
        "Students decided to donate clean outgrown coats to mountain community schools.",
        "Alumni donate bilingual audio headsets to expand library listening booths."
    ], [
        "Học sinh quyết định quyên góp áo khoác sạch mặc chật cho trường học cộng đồng vùng núi.",
        "Cựu sinh viên tặng tai nghe song ngữ để mở rộng buồng nghe tại thư viện."
    ], ["donate blood", "donate to charity", "generous donation"], "He donated library some books.", "He donated some books to the library.", "Không nói 'donate someone something'; phải dùng 'donate + VẬT + TO + nơi nhận'.", ["contribute", "give"], ["receive"], "Cấu trúc chuẩn: 'donate something TO someone/charity'; danh từ 'donation'."),
    ("B1", "doubt", "/daʊt/", "noun", ["general"], "A feeling of uncertainty when evidence is missing or unclear.", "sự nghi ngờ, nghi ngại", ["doubts"], [
        "Without a doubt, consistent spaced practice beats last-minute memorization.",
        "If any doubt remains about word stress, tap audio playback once more."
    ], [
        "Không nghi ngờ gì nữa, luyện tập giãn cách đều đặn vượt trội hơn hẳn học vẹt phút chót.",
        "Nếu vẫn còn băn khoăn về trọng âm từ, hãy chạm phát lại âm thanh một lần nữa."
    ], ["no doubt", "without a doubt", "beyond doubt"], "Pronounce the b in doubt.", "Keep the b silent in doubt.", "Chữ 'b' trong 'doubt' là âm câm hoàn toàn: đọc /daʊt/!", ["uncertainty", "skepticism"], ["certainty"], "Âm 'b' câm trước 't': 'doubt' /daʊt/, 'debt' /det/ (khoản nợ)."),
    ("B1", "draft", "/drɑːft/", "noun", ["business", "technology"], "An early unverified version of an essay, email, or lesson awaiting human review.", "bản nháp", ["drafts"], [
        "Every newly staged lesson starts safely as a DRAFT until editors verify accuracy.",
        "Read your written email draft aloud once to spot awkward transitions quickly."
    ], [
        "Mọi bài học mới đưa vào kho chờ đều bắt đầu an toàn ở trạng thái BẢN NHÁP tới khi biên tập viên kiểm chứng.",
        "Đọc to bản nháp email một lần để phát hiện nhanh các đoạn chuyển ý gượng gạo."
    ], ["rough draft", "first draft", "draft status"], "This is a drafting paper.", "This is a rough draft.", "Dùng danh từ ghép chuẩn 'rough draft / first draft' (bản nháp đầu tiên).", ["outline", "sketch"], ["final copy"], "Vừa là bản nháp văn bản ('first draft'), vừa là gió lùa lạnh ('cold draft')."),
    ("B1", "drought", "/draʊt/", "noun", ["science"], "A long dangerous dry period with almost zero rain, drying rivers and farms.", "hạn hán", ["droughts"], [
        "Prolonged summer drought lowers river water levels across southern rice deltas.",
        "Water-saving irrigation channels help village orchards survive seasonal drought."
    ], [
        "Đợt hạn hán mùa hè kéo dài làm mực nước sông hạ thấp khắp đồng bằng lúa phía nam.",
        "Kênh tưới tiêu tiết kiệm nước giúp vườn cây ăn quả của làng vượt qua hạn hán theo mùa."
    ], ["severe drought", "prolonged drought", "drought relief"], "Drought sounds like draft.", "Pronounce drought /draʊt/ (rhymes with out), not /drɑːft/.", "Chú ý phát âm khác nhau hoàn toàn: 'drought' /draʊt/ (hạn hán, vần với 'out') vs 'draft' /drɑːft/ (bản nháp)!", ["dry spell", "aridity"], ["flood"], "Cặp thiên tai đối lập: 'flood' (lũ lụt) vs 'drought' (hạn hán, đọc /draʊt/)."),
    ("B1", "due", "/djuː/", "adjective", ["business", "general"], "Scheduled to arrive, be submitted, or come back for review at a specific time.", "đến hạn, dự kiến, do bởi", [], [
        "Words marked review-due reappear gently right when recall starts fading.",
        "The evening express train from Hue is due at platform four at nine fifteen."
    ], [
        "Những từ đánh dấu đến hạn ôn tập sẽ xuất hiện lại nhẹ nhàng đúng lúc trí nhớ bắt đầu phai.",
        "Chuyến tàu tốc hành buổi tối từ Huế dự kiến tới sân ga số bốn lúc chín giờ mười lăm."
    ], ["due to", "due date", "review due"], "Due to it rained, we stayed.", "Due to the rain, we stayed. / Because it rained, we stayed.", "Cảnh báo bẫy thi: 'due TO + Cụm danh từ' (không đi với mệnh đề S + V); muốn nối mệnh đề dùng 'because'!", ["scheduled", "owed"], ["overdue"], "Luật sắt B1: 'due TO + Noun/V-ing' (giống 'because of'); 'overdue' = quá hạn."),
    ("B1", "duty", "/ˈdjuː.ti/", "noun", ["business", "general"], "A moral or professional responsibility you owe to teammates, students, or society.", "nhiệm vụ, bổn phận, thuế nhập khẩu", ["duties"], [
        "An editor's core duty is verifying every translation carefully before publishing.",
        "Airport duty-free shops sit neatly beyond passport control gates."
    ], [
        "Nhiệm vụ cốt lõi của biên tập viên là kiểm chứng kỹ từng bản dịch trước khi xuất bản.",
        "Các cửa hàng miễn thuế sân bay nằm gọn sau cổng kiểm soát hộ chiếu."
    ], ["on duty", "off duty", "duty-free"], "It is my duty for check.", "It is my duty to check.", "Dùng 'It is someone's duty TO V' ('to check'), không dùng 'for'.", ["obligation", "responsibility"], [], "Cụm hay dùng: 'on duty' (đang trực), 'off duty' (hết ca), 'duty-free' (miễn thuế)."),
    ("B1", "eager", "/ˈiː.ɡər/", "adjective", ["general"], "Enthusiastically keen and impatiently excited to start learning or helping.", "háo hức, thiết tha", [], [
        "Eager beginners often want to jump straight to C1 debates—build A2 foundations first.",
        "Volunteers stood eager to welcome visitors on opening morning."
    ], [
        "Người mới học háo hức thường muốn nhảy thẳng lên tranh biện C1 — hãy xây nền A2 vững trước.",
        "Các tình nguyện viên háo hức đứng chào đón khách vào buổi sáng khai mạc."
    ], ["eager to learn", "eager for", "eagerly await"], "She is eager for learning.", "She is eager to learn.", "Háo hức làm gì luôn dùng 'eager TO + V' ('eager to learn'); mong ngóng danh từ mới dùng 'eager FOR'.", ["keen", "enthusiastic"], ["reluctant"], "Nhớ công thức: 'be eager TO V' (háo hức làm gì), trái nghĩa 'reluctant TO V' (ngần ngại)."),
    ("B1", "earthquake", "/ˈɜːθ.kweɪk/", "noun", ["science"], "A sudden violent shaking of Earth's crust caused by deep underground rock shifts.", "trận động đất", ["earthquakes"], [
        "Schools run calm safety drills teaching students how to shelter during an earthquake.",
        "Flexible wooden temple beams help historic halls absorb mild earthquake tremors."
    ], [
        "Trường học tổ chức diễn tập an toàn bình tĩnh dạy học sinh cách trú ẩn khi xảy ra động đất.",
        "Xà gỗ linh hoạt ở các ngôi đền giúp điện cổ chịu được rung chấn động đất nhẹ."
    ], ["major earthquake", "earthquake drill", "earthquake zone"], "An earthquake happened strong.", "A strong earthquake struck.", "Diễn đạt tự nhiên báo chí: 'An earthquake struck / hit' hoặc 'a strong earthquake occurred'.", ["tremor", "quake"], [], "Ghép 'earth' (đất) + 'quake' (rung chuyển) = động đất."),
    ("B1", "edit", "/ˈed.ɪt/", "verb", ["technology", "business"], "To revise text, translations, or audio clips carefully to remove errors and boost clarity.", "chỉnh sửa, biên tập", ["edits", "edited", "editing"], [
        "Always edit rough writing drafts once more for subject-verb agreement before submitting.",
        "Admins may edit staged definitions directly inside the review modal."
    ], [
        "Luôn rà soát lại bản nháp viết để chỉnh sửa sự hòa hợp chủ-vị trước khi nộp.",
        "Quản trị viên có thể chỉnh sửa trực tiếp định nghĩa chờ duyệt trong hộp thoại rà soát."
    ], ["edit a draft", "editorial review", "copy edit"], "Please edit out this typo cleanly.", "Please edit / fix this typo cleanly.", "'Edit' là sửa chữa nội dung, còn 'edit out' mới mang nghĩa cắt bỏ hẳn một đoạn khỏi phim/bài.", ["revise", "refine"], [], "Họ từ: 'edit' (V) -> 'editor' (biên tập viên) -> 'edition' (ấn bản)."),
    ("B1", "effect", "/ɪˈfekt/", "noun", ["science", "general"], "A real change or outcome produced directly by an action, medicine, or habit.", "tác động, hiệu quả, kết quả", ["effects"], [
        "Consistent evening audio shadowing has a remarkable positive effect on spoken rhythm.",
        "Side effects of non-drowsy throat medicine stay mild and temporary."
    ], [
        "Việc luyện nhại âm thanh đều đặn buổi tối tạo hiệu quả tích cực rõ rệt lên nhịp điệu nói.",
        "Tác dụng phụ của thuốc đau họng không gây buồn ngủ chỉ nhẹ và tạm thời."
    ], ["have an effect on", "side effect", "in effect"], "Reading effects memory well.", "Reading has a good effect on memory. / affects memory well.", "Nhớ phân biệt vĩnh viễn: 'effect' (chữ E) là DANH TỪ đi với 'ON', còn 'affect' (chữ A) là ĐỘNG TỪ!", ["impact", "result"], ["cause"], "Bí kíp không bao giờ nhầm: 'Affect' (Action = Động từ) | 'Effect' (End result = Danh từ + ON)."),
    ("B1", "efficient", "/ɪˈfɪʃ.ənt/", "adjective", ["business", "technology"], "Achieving strong results cleanly without wasting time, energy, or computer tokens.", "hiệu quả, năng suất cao", [], [
        "Indexed lookups make duplicate detection remarkably efficient across thousands of items.",
        "Short focused review sessions prove far more efficient than distracted three-hour scrolling."
    ], [
        "Tra cứu bằng chỉ mục giúp phát hiện trùng lặp cực kỳ hiệu quả trên hàng nghìn mục dữ liệu.",
        "Các phiên ôn ngắn tập trung tỏ ra hiệu quả hơn hẳn ba tiếng lướt màn hình phân tâm."
    ], ["energy-efficient", "highly efficient", "cost-efficient"], "This code runs very efficient.", "This code runs very efficiently.", "Bổ nghĩa cho động từ 'runs' cần trạng từ 'efficiently'; danh từ là 'efficiency'.", ["productive", "streamlined"], ["wasteful", "inefficient"], "Đọc chữ '-ci-' thành /ʃ/: ef-FI-cient /ɪˈfɪʃ.ənt/; phân biệt 'effective' (đạt kết quả) vs 'efficient' (tiết kiệm công/thời gian)."),
    ("B1", "enable", "/ɪˈneɪ.bəl/", "verb", ["technology", "business"], "To give someone or software the capability or permission needed to perform an action.", "cho phép, giúp có thể", ["enables", "enabled", "enabling"], [
        "Checking dark-mode contrast early enables engineers to catch button glare before shipping.",
        "Clear speaking rubrics enable learners to understand exactly what to improve next."
    ], [
        "Kiểm tra tương phản nền tối sớm giúp kỹ sư phát hiện lỗi chói nút bấm trước khi phát hành.",
        "Tiêu chí chấm nói rõ ràng giúp người học biết chính xác cần cải thiện điểm nào tiếp theo."
    ], ["enable someone to", "enable access", "enable feature"], "This tool enables learn faster.", "This tool enables us to learn faster.", "'Enable' bắt buộc có tân ngữ + 'TO V': 'enable someone TO do something'!", ["allow", "empower"], ["disable", "prevent"], "Luật sắt B1: 'enable + AI/CÁI GÌ + TO + V nguyên mẫu'; trái nghĩa 'disable'."),
    ("B1", "enormous", "/ɪˈnɔː.məs/", "adjective", ["general", "science"], "Extremely huge in scale, benefit, or physical size.", "khổng lồ, to lớn", [], [
        "Building an original verified corpus takes enormous patient teamwork.",
        "Warm community encouragement made an enormous difference to shy speakers."
    ], [
        "Xây dựng kho học liệu nguyên bản đã kiểm định đòi hỏi công sức phối hợp kiên trì to lớn.",
        "Sự khích lệ ấm áp của cộng đồng đã tạo ra khác biệt khổng lồ với người nói nhút nhát."
    ], ["enormous impact", "enormous difference", "enormous amount"], "The ocean is very enormous.", "The ocean is enormous.", "'Enormous' bản thân đã mang nghĩa 'rất lớn/khổng lồ', không dùng 'very enormous' (dùng 'truly/absolutely').", ["huge", "vast", "immense"], ["tiny", "minuscule"], "Thuộc nhóm tính từ cực cấp (không dùng 'very'): 'enormous', 'tiny', 'delicious', 'exhausted'."),
    ("B1", "ensure", "/ɪnˈʃʊər/", "verb", ["business", "technology"], "To double-check carefully so something necessary definitely happens safely.", "bảo đảm, chắc chắn", ["ensures", "ensured", "ensuring"], [
        "Automated gates ensure staged drafts never leak silently into live production tables.",
        "Check seat numbers twice to ensure everyone sits beside friends on long trips."
    ], [
        "Cổng kiểm tra tự động bảo đảm bản nháp chờ duyệt không bao giờ lọt âm thầm vào bảng sản phẩm thật.",
        "Kiểm tra số ghế hai lần để bảo đảm mọi người ngồi cạnh bạn bè trong chuyến đi dài."
    ], ["ensure safety", "ensure that", "ensure accuracy"], "Ensure me you lock the gate.", "Ensure that you lock the gate. / Assure me you locked it.", "Phân biệt: 'ensure + sự việc/that...' (bảo đảm điều gì xảy ra), còn 'assure + NGƯỜI' (trấn an ai).", ["guarantee", "verify"], ["neglect"], "Cặp hay nhầm: 'ensure + việc' (không đi với người trực tiếp) vs 'assure + người' ('assure me') vs 'insure' (mua bảo hiểm)."),
    ("B1", "entire", "/ɪnˈtaɪər/", "adjective", ["general"], "Whole and complete with nothing left out.", "toàn bộ, trọn vẹn", [], [
        "Reading the entire short email first prevents falling for single-word traps.",
        "Volunteers cleaned the entire seaside beach trail before noon."
    ], [
        "Đọc trọn vẹn cả email ngắn trước giúp tránh rơi vào bẫy một từ đơn lẻ.",
        "Tình nguyện viên đã dọn sạch toàn bộ đường ven biển trước buổi trưa."
    ], ["entire life", "entire class", "the entire time"], "The all entire class cheered.", "The entire class cheered.", "Không ghép 'all' và 'entire' cạnh nhau ('the entire class' hoặc 'all the class').", ["whole", "complete"], ["partial"], "'The entire world' = 'the whole world' (tránh viết 'all entire')."),
    ("B1", "equal", "/ˈiː.kwəl/", "adjective", ["science", "business"], "Exactly the same in size, value, fairness, or legal rights.", "bằng nhau, bình đẳng, ngang bằng", [], [
        "Cut the holiday cake into twelve equal slices so every classmate receives one.",
        "Two plus three equals five regardless of which order you add them."
    ], [
        "Cắt chiếc bánh ngày lễ thành mười hai lát bằng nhau để mọi bạn học đều nhận được một phần.",
        "Hai cộng ba bằng năm bất kể bạn cộng theo thứ tự nào."
    ], ["equal rights", "equal to", "equal share"], "Is one mile equal with 1.6 km?", "Is one mile equal to 1.6 km?", "Ngang bằng về giá trị dùng giới từ 'to': 'equal TO' (không dùng 'with').", ["identical", "equivalent"], ["unequal", "different"], "Giới từ chuẩn: 'be equal TO...' (bằng với...); danh từ là 'equality' (sự bình đẳng)."),
    ("B1", "essential", "/ɪˈsen.ʃəl/", "adjective", ["general", "business"], "Completely necessary and impossible to skip without breaking quality.", "thiết yếu, cốt lõi", [], [
        "Clear accented Vietnamese explanations are essential for authentic self-study.",
        "Warm wool gloves become essential when northern winter winds drop sharply."
    ], [
        "Lời giải thích tiếng Việt có dấu rõ ràng là yếu tố thiết yếu cho việc tự học chuẩn xác.",
        "Găng tay len ấm trở nên thiết yếu khi gió mùa đông miền Bắc lạnh đột ngột."
    ], ["essential step", "essential for", "it is essential that"], "Water is essential to live.", "Water is essential for life. / to stay alive.", "Dùng 'essential FOR + N' hoặc 'essential THAT + S + V-nguyên thể' (thức giả định!).", ["crucial", "vital"], ["optional", "trivial"], "Từ khóa C1 ngữ pháp: 'It is essential that he CHECK...' (động từ giữ nguyên thể không chia -s!)."),
    ("B1", "estimate", "/ˈes.tɪ.meɪt/", "verb", ["business", "science"], "To calculate an approximate cost, duration, or size roughly before final measurements.", "ước tính, ước lượng", ["estimates", "estimated", "estimating"], [
        "Estimate realistic speaking preparation minutes before promising strict project deadlines.",
        "Meteorologists estimate weekend mountain rainfall at roughly thirty millimeters."
    ], [
        "Ước tính số phút chuẩn bị thực tế trước khi hứa hạn chót dự án khắt khe.",
        "Nhà khí tượng ước tính lượng mưa vùng núi cuối tuần vào khoảng ba mươi mi-li-mét."
    ], ["rough estimate", "estimate cost", "estimate that"], "We estimate it will cost about...", "We estimate that it will cost 20 dollars.", "Tránh lặp 'estimate' với 'approximately/about' cùng nhau vì 'estimate' đã mang nghĩa ước lượng!", ["approximate", "gauge"], ["measure"], "Động từ đọc /-meɪt/ (/ˈes.tɪ.meɪt/), danh từ đọc /-mət/ (/ˈes.tɪ.mət/)."),
    ("B1", "examine", "/ɪɡˈzæm.ɪn/", "verb", ["science", "general"], "To inspect a passage, bug trace, or patient symptom closely and carefully.", "kiểm tra kỹ, xem xét, khám", ["examines", "examined", "examining"], [
        "Examine why each wrong option violated the tense rule before clicking Next.",
        "Doctors examine sore throats gently with clean wooden tongue blades."
    ], [
        "Xem xét kỹ lý do từng phương án sai vi phạm quy tắc thì trước khi bấm Tiếp theo.",
        "Bác sĩ khám cổ họng bị rát nhẹ nhàng bằng que đè lưỡi gỗ sạch."
    ], ["examine closely", "examine evidence", "medical examination"], "Examine carefully about the text.", "Examine the text carefully.", "'Examine' là ngoại động từ đi thẳng với vật kiểm tra ('examine the text'), không thêm 'about'.", ["inspect", "analyze"], ["skim", "ignore"], "Động từ 'examine' -> danh từ 'exam / examination' -> 'examiner' (giám khảo)."),
    ("B1", "exceed", "/ɪkˈsiːd/", "verb", ["business", "science"], "To rise higher than an official speed limit, budget ceiling, or target count.", "vượt quá", ["exceeds", "exceeded", "exceeding"], [
        "Staged beta banks exceed every target category cleanly without template filler.",
        "Never exceed maximum posted highway speeds during foggy mountain mornings."
    ], [
        "Kho dữ liệu thử nghiệm vượt mọi chỉ tiêu danh mục một cách sạch sẽ không dùng câu rập khuôn.",
        "Không bao giờ vượt quá tốc độ tối đa cho phép trên cao tốc trong buổi sáng núi nhiều sương."
    ], ["exceed expectations", "exceed the limit", "far exceed"], "Cars exceeded over 80 km/h.", "Cars exceeded 80 km/h.", "'Exceed' đã mang nghĩa vượt qua mức rồi nên không thêm 'over' phía sau.", ["surpass", "outstrip"], ["fall short"], "Luật: 'exceed + con số/mức' (không thêm 'over')."),
    ("B1", "expand", "/ɪkˈspænd/", "verb", ["business", "science"], "To grow larger in scope, vocabulary size, or physical volume.", "mở rộng, giãn nở", ["expands", "expanded", "expanding"], [
        "Gradually expand active vocabulary through thematic dialogues and real reading.",
        "Hot summer air expands slightly inside tightly sealed bicycle tires."
    ], [
        "Mở rộng dần vốn từ vựng chủ động thông qua hội thoại theo chủ đề và bài đọc thật.",
        "Không khí mùa hè nóng giãn nở nhẹ bên trong lốp xe đạp bơm căng."
    ], ["expand vocabulary", "expand rapidly", "expand into"], "We want expand out our library.", "We want to expand our library.", "Dùng 'want TO expand' và không thêm 'out' sau 'expand'.", ["broaden", "enlarge"], ["shrink", "contract"], "Động từ 'expand' -> danh từ 'expansion' ('vocabulary expansion' = mở rộng từ vựng!)."),
    ("B1", "expense", "/ɪkˈspens/", "noun", ["business"], "Money spent on travel, meals, or equipment; cost required for an activity.", "chi phí, sự tốn kém", ["expenses"], [
        "Visual seasonal polish should never come at the expense of crisp text legibility.",
        "Keep a clear folder of travel receipts before claiming monthly work expenses."
    ], [
        "Sự trau chuốt giao diện theo mùa không bao giờ được đánh đổi bằng việc làm giảm độ rõ chữ đọc.",
        "Giữ gọn gàng một tập hóa đơn công tác trước khi kê khai chi phí làm việc hằng tháng."
    ], ["at the expense of", "living expenses", "spare no expense"], "Travel has many expense.", "Travel involves many expenses.", "Khi đếm các khoản chi phí cụ thể dùng số nhiều 'expenses'; cụm hay: 'at the expense of' (đánh đổi bằng...).", ["cost", "outlay"], ["income", "saving"], "Cụm vàng B1-C1: 'at the expense OF X' (làm phương hại/đánh đổi X)."),
    ("B1", "expert", "/ˈek.spɜːt/", "noun", ["business", "science"], "A specialist possessing deep verified knowledge and skill in one specific field.", "chuyên gia", ["experts"], [
        "Language experts cross-check sense levels carefully before signing off new decks.",
        "Even seasoned software experts keep clean checklists for production backups."
    ], [
        "Chuyên gia ngôn ngữ đối chiếu cẩn thận cấp độ theo từng nghĩa trước khi duyệt bộ thẻ mới.",
        "Ngay cả các chuyên gia phần mềm dày dạn cũng giữ danh sách kiểm tra sạch cho sao lưu sản phẩm."
    ], ["expert in", "expert advice", "leading expert"], "He is an expert about grammar.", "He is an expert in / on / at grammar.", "Chuyên gia trong lĩnh vực nào dùng giới từ 'in / on / at', không dùng 'about'.", ["specialist", "authority"], ["novice", "beginner"], "Cụm chuẩn: 'an expert IN/ON/AT + lĩnh vực'."),
    ("B1", "express", "/ɪkˈspres/", "verb", ["general", "daily"], "To put feelings, opinions, or gratitude clearly into spoken or written words.", "bày tỏ, diễn đạt", ["expresses", "expressed", "expressing"], [
        "Learning natural alternatives lets learners express nuanced opinions effortlessly.",
        "Students wrote heartfelt cards to express gratitude to dedicated teachers."
    ], [
        "Học cách diễn đạt thay thế tự nhiên giúp người học bày tỏ quan điểm tinh tế nhẹ nhàng.",
        "Học sinh viết thiệp chân thành để bày tỏ lòng biết ơn tới thầy cô tận tụy."
    ], ["express gratitude", "express an opinion", "express train"], "Express out your feelings clearly.", "Express your feelings clearly.", "'Express' không đi kèm 'out'; dùng thẳng 'express + cảm xúc/ý kiến'.", ["convey", "articulate"], ["suppress"], "Hai nghĩa quen: động từ bày tỏ ('express ideas') và tính từ tốc hành ('express train')."),
    ("B1", "extend", "/ɪkˈstend/", "verb", ["general", "business"], "To lengthen a deadline, extend warm wishes, or stretch across a wider area.", "kéo dài, mở rộng, gửi lời", ["extends", "extended", "extending"], [
        "Librarians agreed to extend Friday study hall hours until ten during final exams.",
        "Mountain bike trails extend peacefully across ten kilometers of pine woods."
    ], [
        "Thủ thư đồng ý kéo dài giờ mở phòng tự học thứ Sáu tới mười giờ trong tuần thi cuối kỳ.",
        "Đường mòn xe đạp leo núi trải dài yên bình qua mười ki-lô-mét rừng thông."
    ], ["extend a deadline", "extend thanks", "extend across"], "We extended the meeting until 5.", "We extended the meeting to 5 PM.", "Kéo dài tới mốc giờ cụ thể dùng 'extend ... to 5 PM'.", ["lengthen", "expand"], ["shorten", "cut"], "Động từ 'extend' -> danh từ 'extension' (sự gia hạn / đuôi file)."),
    ("B1", "failure", "/ˈfeɪl.jər/", "noun", ["business", "general"], "Lack of success in an attempt, or sudden breakdown of a machine or check.", "sự thất bại, lỗi hỏng hóc", ["failures"], [
        "Every honest practice failure reveals exactly which grammar gap deserves review.",
        "Early automated tests catch schema failures long before learners see errors."
    ], [
        "Mỗi lần làm sai trung thực khi luyện tập đều chỉ ra chính xác lỗ hổng ngữ pháp nào cần ôn lại.",
        "Kiểm thử tự động sớm phát hiện lỗi cấu trúc từ lâu trước khi người học gặp phải."
    ], ["power failure", "heart failure", "fear of failure"], "A fail in test taught me much.", "A failure in the test taught me a lot.", "Danh từ chỉ thất bại là 'failure', không dùng động từ 'fail' làm danh từ.", ["breakdown", "defeat"], ["success"], "Động từ 'fail' -> danh từ 'failure' (/ˈfeɪl.jər/)."),
    ("B1", "familiar", "/fəˈmɪl.i.ər/", "adjective", ["general"], "Well known from previous frequent sight, sound, or study experience.", "quen thuộc", [], [
        "Warm familiar winter melodies made the community gathering hall cozy.",
        "Are you already familiar with all twelve speaking studio practice modes?"
    ], [
        "Những giai điệu mùa đông quen thuộc ấm áp khiến hội trường cộng đồng thêm ấm cúng.",
        "Bạn đã quen với cả mười hai chế độ luyện tập trong phòng thu nói chưa?"
    ], ["familiar with", "look familiar", "familiar face"], "I am familiar to this place.", "I am familiar with this place. / This place is familiar to me.", "Cảnh báo bẫy giới từ siêu hay thi: NGƯỜI quen với vật dùng 'be familiar WITH vật', còn VẬT quen với người dùng 'vật be familiar TO người'!", ["known", "recognizable"], ["unfamiliar", "strange"], "Nhớ công thức đảo ngược 2 chiều: 'I am familiar WITH X' = 'X is familiar TO me'!"),
    ("B1", "fault", "/fɔːlt/", "noun", ["general", "business"], "Responsibility for a mistake, or a physical flaw inside a wire or system.", "lỗi, khuyết điểm", ["faults"], [
        "Do not feel embarrassed—making beginner pronunciation slips is nobody's fault.",
        "Mechanics inspected engine wires swiftly to locate the electrical fault."
    ], [
        "Đừng thấy ngại — mắc lỗi phát âm lúc mới học chẳng phải lỗi của ai cả.",
        "Thợ máy kiểm tra nhanh dây động cơ để tìm lỗi chập điện."
    ], ["someone's fault", "find fault with", "at fault"], "It was my faulty, sorry.", "It was my fault, sorry.", "Danh từ nhận lỗi là 'my fault', còn tính từ 'faulty' mang nghĩa bị hỏng hóc kỹ thuật.", ["blame", "flaw"], ["merit"], "Nói 'It's my fault' (Là lỗi của tôi); 'faulty' = đồ điện bị lỗi kỹ thuật."),
    ("B1", "fluent", "/ˈfluː.ənt/", "adjective", ["general"], "Able to speak, read, or write smoothly and naturally without awkward hesitations.", "trôi chảy, lưu loát", [], [
        "Speaking slowly and clearly beats rushing incoherently on the path toward fluent English.",
        "Regular bilingual shadowing helps learners grow fluent in workplace discussions."
    ], [
        "Nói chậm và rõ ràng tốt hơn hẳn nói vội rời rạc trên hành trình hướng tới tiếng Anh lưu loát.",
        "Luyện nhại song ngữ đều đặn giúp người học nói trôi chảy hơn trong thảo luận công việc."
    ], ["fluent in", "speak fluently", "fluent speaker"], "She speaks English very fluent.", "She speaks English very fluently.", "Bổ nghĩa cho động từ 'speaks' bắt buộc dùng trạng từ 'fluently'; 'be fluent IN + ngôn ngữ'.", ["articulate", "smooth"], ["hesitant"], "Mẫu chuẩn: 'be fluent IN English' (tính từ) và 'speak English fluently' (trạng từ); danh từ 'fluency'."),
    ("B1", "foreign", "/ˈfɒr.ən/", "adjective", ["travel", "general"], "Belonging to or coming from a country outside your own homeland.", "thuộc nước ngoài, ngoại quốc", [], [
        "Watching cooking shows in a foreign language trains practical everyday verbs naturally.",
        "Travellers should verify foreign entry rules weeks ahead of international departures."
    ], [
        "Xem chương trình nấu ăn bằng ngoại ngữ giúp rèn các động từ đời thường thực tế rất tự nhiên.",
        "Du khách nên kiểm tra kỹ quy định nhập cảnh nước ngoài trước vài tuần khởi hành quốc tế."
    ], ["foreign language", "foreign currency", "foreign country"], "Pronounce g in foreign.", "Keep g silent in foreign.", "Chữ 'g' trong 'foreign' hoàn toàn câm (/ˈfɒr.ən/), và từ viết 'e-i' ('for-EI-gn')!", ["overseas", "external"], ["domestic", "native"], "Âm 'g' câm: 'foreign' /ˈfɒr.ən/; đối nghĩa trực tiếp với 'domestic / native'."),
    ("B1", "formal", "/ˈfɔː.məl/", "adjective", ["business", "general"], "Polite, structured, and suitable for official essays, business meetings, or ceremonies.", "trang trọng, chính thức", [], [
        "Use polite formal greetings like 'Dear Ms. Anh' in official scholarship emails.",
        "Contrast informal everyday chat phrasing cleanly against formal report tones."
    ], [
        "Dùng lời chào trang trọng lịch sự như 'Kính gửi cô Anh' trong email xin học bổng chính thức.",
        "Đối chiếu rành mạch cách nói thân mật hằng ngày với văn phong báo cáo trang trọng."
    ], ["formal letter", "formal dress", "formal English"], "Write it in formal way.", "Write it in a formal way. / formally.", "Danh từ 'way' cần mạo từ 'a' ('in a formal way') hoặc dùng trạng từ 'formally'.", ["official", "polished"], ["informal", "casual"], "Cặp văn phong viết: 'formal' (trang trọng) vs 'informal / casual' (thân mật)."),
    ("B1", "former", "/ˈfɔː.mər/", "adjective", ["general", "business"], "Having held a role in an earlier period, or the first of two named choices.", "trước đây, cựu, cái thứ nhất (trong 2 cái)", [], [
        "A former English club president volunteered to mentor nervous new speakers.",
        "Between rote lists and contextual stories, the former fades far quicker."
    ], [
        "Một cựu chủ nhiệm câu lạc bộ tiếng Anh tình nguyện hướng dẫn các bạn nói mới còn run.",
        "Giữa học thuộc danh sách khô khan và truyện theo ngữ cảnh, cách đầu tiên phai nhanh hơn hẳn."
    ], ["former student", "the former", "former colleague"], "My former colleague in past.", "My former colleague.", "'Former' bản thân đã mang nghĩa trước đây trong quá khứ, không ghép thừa 'in past'.", ["previous", "ex-"], ["current", "latter"], "Cặp đôi học thuật B1/B2: 'the former' (cái nhắc trước) vs 'the latter' (cái nhắc sau)."),
    ("B1", "function", "/ˈfʌŋk.ʃən/", "noun", ["technology", "science"], "The natural purpose or intended operating role of an object, organ, or software module.", "chức năng, vai trò", ["functions"], [
        "Keep every helper function small, single-purpose, and clearly documented.",
        "One core function of mistake notebooks is turning errors into spaced review cards."
    ], [
        "Giữ mọi hàm hỗ trợ gọn nhỏ, đơn nhiệm và có chú thích rõ ràng.",
        "Một chức năng cốt lõi của sổ tay lỗi sai là biến lỗi thành thẻ ôn tập giãn cách."
    ], ["core function", "perform a function", "social function"], "The app is not functioning well.", "The app is functioning smoothly now.", "'Function' vừa là danh từ chức năng, vừa là động từ hoạt động ('function properly').", ["purpose", "role"], ["malfunction"], "'Function properly' = hoạt động đúng chức năng."),
    ("B1", "gain", "/ɡeɪn/", "verb", ["general", "business"], "To gradually obtain useful confidence, speed, knowledge, or weight.", "đạt được, thu được, tăng thêm", ["gains", "gained", "gaining"], [
        "Students gain real fluency steadily by speaking three clear sentences each evening.",
        "Slow consistent study helps learners gain confidence without burnout."
    ], [
        "Học sinh tích lũy sự lưu loát thật sự đều đặn bằng cách nói ba câu rõ ràng mỗi tối.",
        "Học chậm mà chắc giúp người học tự tin lên mà không bị kiệt sức."
    ], ["gain experience", "gain confidence", "gain weight"], "Gain in knowledge quickly.", "Gain knowledge quickly.", "'Gain' là ngoại động từ đi thẳng với lợi ích thu được ('gain knowledge/experience'), không thêm 'in'.", ["acquire", "earn"], ["lose"], "Collocation tự nhiên: 'gain experience' (tích lũy kinh nghiệm), 'gain confidence' (tự tin hơn)."),
    ("B1", "generous", "/ˈdʒen.ər.əs/", "adjective", ["daily", "general"], "Willing freely to share time, warm kindness, snacks, or helpful feedback.", "hào phóng, rộng lượng", [], [
        "Generous classmates shared clean bilingual summaries before midterm exams.",
        "Grandmother served generous warm bowls of ginger rice soup on cold nights."
    ], [
        "Các bạn cùng lớp hào phóng chia sẻ bản tóm tắt song ngữ sạch đẹp trước kỳ thi giữa kỳ.",
        "Bà múc những bát cháo gừng ấm đầy đặn vào những đêm trời lạnh."
    ], ["generous offer", "generous with", "generously give"], "He is generous for his time.", "He is generous with his time. / generous to friends.", "Rộng lượng với ai dùng 'generous TO someone', hào phóng về thứ gì dùng 'generous WITH something'.", ["charitable", "kind"], ["stingy", "selfish"], "Danh từ của 'generous' bỏ '-ous' đổi thành '-osity': 'generosity' (sự hào phóng)."),
    ("B1", "genuine", "/ˈdʒen.ju.ɪn/", "adjective", ["general", "business"], "Real, original, sincere, and never fake or copied superficially.", "chân thật, chính hiệu, thực chất", [], [
        "Genuine speaking comprehension grows from authentic dialogue rather than robotic scripts.",
        "Thank you for such a genuine thoughtful message after yesterday's presentation."
    ], [
        "Khả năng nghe nói thực chất lớn lên từ hội thoại chân thực chứ không phải kịch bản máy móc.",
        "Cảm ơn bạn vì tin nhắn chân thành và chu đáo sau buổi thuyết trình hôm qua."
    ], ["genuine interest", "genuine leather", "genuine recall"], "This is a genuinely product.", "This is a genuine product.", "Đứng trước danh từ 'product' cần tính từ 'genuine' (/ˈdʒen.ju.ɪn/ — đuôi đọc /-ɪn/, không đọc /-aɪn/).", ["authentic", "sincere"], ["fake", "artificial"], "Chú ý phát âm đuôi '-ine' trong 'genuine': đọc /ˈdʒen.ju.ɪn/ (âm i ngắn)!"),
    ("B1", "grateful", "/ˈɡreɪt.fəl/", "adjective", ["daily", "general"], "Feeling deeply thankful for someone's kindness, patience, or generous support.", "biết ơn", [], [
        "I feel truly grateful to teammates who review pull requests calmly and thoroughly.",
        "Write a brief grateful note thanking hosts after visiting their home."
    ], [
        "Tôi thực sự biết ơn những đồng đội luôn kiểm tra mã nguồn bình tĩnh và kỹ lưỡng.",
        "Viết một lời nhắn biết ơn ngắn gọn cảm ơn chủ nhà sau khi tới thăm."
    ], ["grateful to someone", "grateful for", "deeply grateful"], "I am grateful with your help.", "I am grateful to you for your help.", "Lỗi chính tả và giới từ hay gặp: viết 'grAteful' (KHÔNG viết 'greatful'), và dùng 'grateful TO người + FOR việc'!", ["thankful", "appreciative"], ["ungrateful"], "Chính tả đặc biệt: 'grATEful' (không có chữ 'ea' như 'great') + 'grateful TO someone FOR something'!"),
    ("B1", "guarantee", "/ˌɡær.ənˈtiː/", "verb", ["business"], "To promise formally with solid proof that quality or safety will hold true.", "bảo đảm, cam đoan", ["guarantees", "guaranteed", "guaranteeing"], [
        "Unique client completion keys guarantee that retry clicks never award duplicate gems.",
        "No shortcut trick can guarantee fluency without real speaking practice."
    ], [
        "Mã hoàn thành duy nhất từ phía người dùng bảo đảm việc bấm lại không bao giờ cộng trùng ngọc.",
        "Chẳng có mẹo tắt nào bảo đảm sự lưu loát nếu thiếu thực hành nói thật."
    ], ["guarantee quality", "money-back guarantee", "guaranteed to"], "Guarantee you to pass fast.", "No app can guarantee that you pass without effort.", "Dùng 'guarantee + Danh từ / that + mệnh đề', không dùng 'guarantee someone to V'.", ["ensure", "assure"], [], "Chính tả khó: bắt đầu bằng 'g-u-a-r-': 'guarantee' (/ˌɡær.ənˈtiː/)."),
    ("B1", "handle", "/ˈhæn.dəl/", "verb", ["business", "technology"], "To manage a tough conversation, error state, or customer request smoothly.", "xử lý, xoay xở, tay nắm", ["handles", "handled", "handling"], [
        "Clean error handlers show clear Vietnamese recovery steps whenever microphone access blocks.",
        "Hold delicate porcelain tea pots gently by their curved wooden handle."
    ], [
        "Bộ xử lý lỗi gọn gàng hiển thị bước khắc phục tiếng Việt rõ ràng mỗi khi quyền micro bị chặn.",
        "Cầm ấm trà sứ mỏng nhẹ nhàng ở phần tay cầm gỗ uốn cong."
    ], ["handle a situation", "handle with care", "door handle"], "She handles well with stress.", "She handles stress well.", "'Handle' là ngoại động từ đi thẳng với vấn đề ('handle stress'), không dùng 'with'.", ["manage", "deal with"], ["mishandle"], "'Handle' = 'deal WITH' (nhưng 'handle' KHÔNG có 'with'!)."),
    ("B1", "harm", "/hɑːm/", "noun", ["science", "daily"], "Physical injury, hurt, or subtle damage caused to health, nature, or trust.", "tổn hại, sự thiệt hại", [], [
        "Check clean ingredient lists so daily skincare never causes gentle skin harm.",
        "Hiding broken links does far more harm than reporting blockers openly."
    ], [
        "Kiểm tra danh sách thành phần sạch để đồ dưỡng da hằng ngày không gây hại cho làn da dịu.",
        "Che giấu liên kết hỏng gây hại hơn nhiều so với việc báo cáo thẳng các điểm nghẽn."
    ], ["do harm", "no harm", "harmful effect"], "Smoke makes harm to lungs.", "Smoke does harm to the lungs.", "Gây hại dùng động từ 'do harm TO' hoặc động từ 'harm + N' (không dùng 'make harm').", ["damage", "injury"], ["benefit"], "Collocation chuẩn: 'do harm TO' (gây hại), trái nghĩa 'do good TO' (làm lợi cho)."),
    ("B1", "hesitate", "/ˈhez.ɪ.teɪt/", "verb", ["general"], "To pause nervously before speaking or choosing because you feel unsure.", "do dự, ngập ngừng", ["hesitates", "hesitated", "hesitating"], [
        "Do not hesitate to play audio twice at 0.75x whenever endings sound unclear.",
        "He paused only briefly—without hesitating—to help his classmate fix the typo."
    ], [
        "Đừng ngần ngại phát âm thanh hai lần ở tốc độ 0.75x bất cứ khi nào âm cuối chưa rõ.",
        "Anh ấy chỉ dừng thoáng chút — không chút do dự — để giúp bạn sửa lỗi chính tả."
    ], ["do not hesitate to", "without hesitating", "brief hesitation"], "Don't hesitate asking questions.", "Don't hesitate to ask questions.", "Cấu trúc chuẩn: 'hesitate TO + V' ('don't hesitate to ask'), không dùng V-ing.", ["pause", "waver"], ["proceed"], "Câu mời thân thiện nơi công sở: 'Please do not hesitate TO contact me' (to V)."),
    ("B1", "honest", "/ˈɒn.ɪst/", "adjective", ["general", "daily"], "Truthful, sincere, and never pretending fake abilities or hiding limitations.", "trung thực, thật thà", [], [
        "Honest speech scoring clearly distinguishes transcript review from acoustic phoneme testing.",
        "Thank your study partner for honest constructive advice on essay clarity."
    ], [
        "Chấm điểm nói trung thực phân biệt rạch ròi đánh giá văn bản với đo phát âm âm vị học.",
        "Cảm ơn bạn học vì lời góp ý trung thực mang tính xây dựng về độ rõ của bài luận."
    ], ["to be honest", "honest feedback", "honest mistake"], "He is a honest engineer.", "He is an honest engineer.", "Chữ 'h' đứng đầu trong 'honest' câm hoàn toàn (/ˈɒn.ɪst/) nên BẮT BUỘC dùng mạo từ 'AN honest...'!", ["sincere", "truthful"], ["dishonest"], "Bẫy mạo từ A1-B1 kinh điển: 'AN honest person' (âm 'h' câm, bắt đầu bằng nguyên âm /ɒ/)!"),
    ("B1", "humor", "/ˈhjuː.mər/", "noun", ["daily", "general"], "Playful warm wit and cheerfulness that brings gentle smiles in conversation.", "sự hài hước", [], [
        "A light touch of natural humor makes everyday Lexi chats feel genuinely warm.",
        "Uncle Nam's gentle sense of humor kept the rainy bus ride cheerful."
    ], [
        "Chút hài hước tự nhiên nhẹ nhàng khiến những cuộc trò chuyện với Lexi hằng ngày trở nên ấm áp thật sự.",
        "Khiếu hài hước dịu dàng của chú Nam giúp chuyến xe buýt trời mưa luôn vui vẻ."
    ], ["sense of humor", "good humor", "light humor"], "He has good humorous.", "He has a good sense of humor.", "Khiếu hài hước dùng cụm cố định 'a sense of humor' (danh từ), còn 'humorous' là tính từ.", ["wit", "comedy"], ["seriousness"], "Cụm vàng mô tả tính cách: 'a great sense of humor' (Anh-Anh viết 'humour')."),
    ("B1", "identify", "/aɪˈden.tɪ.faɪ/", "verb", ["science", "general"], "To recognize accurately who someone is or pinpoint exact grammar errors.", "nhận diện, xác định", ["identifies", "identified", "identifying"], [
        "Automated duplicate scanners accurately identify clone sentences swapping only names.",
        "Learn to identify run-on commas carefully when proofreading B1 paragraphs."
    ], [
        "Bộ quét trùng lặp tự động nhận diện chính xác các câu nhái chỉ đổi tên riêng.",
        "Học cách nhận biết lỗi dấu phẩy nối câu sai khi soát lại các đoạn văn B1."
    ], ["identify errors", "identify with", "clear identity"], "Identify out the wrong choice.", "Identify the wrong choice.", "'Identify' không dùng với 'out'; dùng thẳng 'identify + đối tượng'.", ["spot", "pinpoint"], ["overlook"], "Động từ 'identify' -> danh từ 'identification' / 'identity'."),
    ("B1", "ignore", "/ɪɡˈnɔːr/", "verb", ["general", "technology"], "To pay zero attention to something intentionally or skip warnings carelessly.", "phớt lờ, bỏ qua", ["ignores", "ignored", "ignoring"], [
        "Never ignore dark-mode contrast warnings when designing accessible buttons.",
        "Helpful coaches explain mistakes gently instead of ignoring beginner slips."
    ], [
        "Không bao giờ phớt lờ cảnh báo tương phản nền tối khi thiết kế nút bấm dễ tiếp cận.",
        "Người hướng dẫn tận tâm giải thích lỗi nhẹ nhàng thay vì bỏ qua sai sót của người mới."
    ], ["ignore warnings", "impossible to ignore", "safely ignore"], "Don't ignore about small rules.", "Don't ignore small rules.", "'Ignore' là ngoại động từ đi thẳng với đối tượng bị bỏ qua, không thêm 'about'.", ["disregard", "neglect"], ["notice", "heed"], "Cẩn thận: 'ignore' là cố tình lờ đi, khác với 'be ignorant OF' (thiếu hiểu biết về)."),
    ("B1", "illustrate", "/ˈɪl.ə.streɪt/", "verb", ["general"], "To draw clear artwork for a story, or clarify an abstract grammar point with an example.", "minh họa, làm rõ bằng ví dụ", ["illustrates", "illustrated", "illustrating"], [
        "Two contrasting bilingual examples vividly illustrate how 'since' differs from 'for'.",
        "Warm winter lanterns illustrate the seasonal theme card without clutter."
    ], [
        "Hai ví dụ song ngữ đối chiếu minh họa sinh động sự khác biệt giữa 'since' và 'for'.",
        "Những chiếc đèn lồng mùa đông ấm áp minh họa cho thẻ chủ đề theo mùa mà không gây rối mắt."
    ], ["clearly illustrate", "illustrate a point", "illustrated book"], "Let me illustrate about this.", "Let me illustrate this point.", "'Illustrate' đi thẳng với danh từ ('illustrate this point'), không thêm 'about'.", ["demonstrate", "depict"], ["obscure"], "Động từ 'illustrate' -> danh từ 'illustration' (hình minh họa)."),
    ("B1", "indicate", "/ˈɪn.dɪ.keɪt/", "verb", ["science", "business"], "To show or point out a trend, status, or signal clearly without stating loudly.", "chỉ ra, cho thấy, báo hiệu", ["indicates", "indicated", "indicating"], [
        "Red traffic arrows indicate clearly where drivers must yield safely.",
        "Rising test accuracy over three weeks indicates genuine long-term retention."
    ], [
        "Mũi tên giao thông màu đỏ chỉ rõ nơi tài xế phải nhường đường an toàn.",
        "Độ chính xác bài kiểm tra tăng dần qua ba tuần cho thấy khả năng ghi nhớ lâu dài thực chất."
    ], ["indicate that", "clearly indicate", "indicator"], "Data indicates about progress.", "The data indicates progress.", "'Indicate' là ngoại động từ đi thẳng với danh từ hoặc mệnh đề 'that', không dùng 'about'.", ["signal", "show"], ["hide"], "Thường dùng trong báo cáo/biểu đồ: 'The chart indicates that...'."),
    ("B1", "influence", "/ˈɪn.flu.əns/", "noun", ["general", "business"], "The quiet power to shape someone's habits, choices, or spoken accents.", "sự ảnh hưởng, tầm ảnh hưởng", ["influences"], [
        "Patient study partners often exert a positive influence on daily speaking consistency.",
        "Early reading habits leave a lifelong positive influence on writing clarity."
    ], [
        "Bạn học kiên nhẫn thường tạo ra ảnh hưởng tích cực lên tính đều đặn luyện nói hằng ngày.",
        "Thói quen đọc sớm để lại ảnh hưởng tốt suốt đời đối với độ rõ ràng khi viết."
    ], ["have an influence on", "under the influence", "positive influence"], "Music has influence to mood.", "Music has an influence on mood.", "Danh từ 'influence' đi với giới từ 'on': 'have an influence ON something' (còn động từ 'influence X' không cần giới từ).", ["impact", "effect"], [], "Giống 'impact / effect': danh từ dùng 'influence ON', động từ 'influence X' không giới từ!"),
    ("B1", "inform", "/ɪnˈfɔːm/", "verb", ["business", "general"], "To tell someone important facts officially and clearly ahead of time.", "thông báo, báo cho biết", ["informs", "informed", "inform"], [
        "Please inform the tour desk promptly if flight schedules change.",
        "Honest pool notices inform learners cleanly whenever a CEFR bank runs low."
    ], [
        "Vui lòng thông báo ngay cho quầy tua nếu lịch chuyến bay thay đổi.",
        "Thông báo kho bài trung thực báo rõ cho người học bất cứ khi nào ngân hàng câu CEFR sắp hết."
    ], ["inform someone of", "keep informed", "informal"], "Inform me the new schedule.", "Inform me of / about the new schedule.", "Thông báo cho ai về việc gì dùng 'inform someone OF/ABOUT something' (không bỏ giới từ!).", ["notify", "advise"], ["conceal"], "Cấu trúc chuẩn: 'inform + người + OF/ABOUT + tin tức' hoặc 'inform someone that...'."),
    ("B1", "initial", "/ɪˈnɪʃ.əl/", "adjective", ["business", "general"], "Happening right at the very beginning before later refinements.", "ban đầu, đầu tiên", [], [
        "Initial nervousness during speaking recordings fades swiftly after three friendly prompts.",
        "Check initial test results calmly against later monthly review scores."
    ], [
        "Sự hồi hộp ban đầu khi thu âm nói tan biến nhanh chóng sau ba câu gợi ý thân thiện.",
        "So sánh nhẹ nhàng kết quả kiểm tra ban đầu với điểm ôn tập hằng tháng về sau."
    ], ["initial stage", "initially", "initial reaction"], "In the initial beginning...", "Initially... / In the initial stage...", "Không lặp 'initial beginning'; dùng 'initially' hoặc 'in the initial stage'.", ["opening", "first"], ["final"], "'Initials' (số nhiều) còn chỉ chữ cái đầu của họ và tên (ví dụ: M.N.)."),
    ("B1", "injure", "/ˈɪn.dʒər/", "verb", ["daily", "science"], "To cause physical harm or strain to a joint, muscle, or living body.", "làm bị thương", ["injures", "injured", "injuring"], [
        "Warm up stiff leg muscles gently so heavy sprints never injure ankles.",
        "Thank goodness nobody was injured during yesterday's slippery bridge skid."
    ], [
        "Khởi động nhẹ các cơ chân cứng để chạy nước rút không bao giờ làm chấn thương mắt cá.",
        "May mắn thay không ai bị thương trong cú trượt cầu trơn hôm qua."
    ], ["seriously injured", "injure oneself", "knee injury"], "He was wounded in tennis.", "He was injured playing tennis.", "'Wound' thường chỉ vết thương do vũ khí/chiến tranh; chấn thương thể thao hay tai nạn dùng 'injure'!", ["hurt", "harm"], ["heal"], "Phân biệt: 'injure' (chấn thương thể thao/tai nạn) -> danh từ 'injury'."),
    ("B1", "insist", "/ɪnˈsɪst/", "verb", ["business", "general"], "To state firmly and persistently that a standard or rule must be respected.", "khăng khăng, kiên quyết", ["insists", "insisted", "insisting"], [
        "Quality reviewers insist on verifiable license provenance before approving any item.",
        "Grandparents always insist on packing extra homemade snacks before long bus rides."
    ], [
        "Người kiểm định chất lượng kiên quyết đòi hỏi nguồn gốc bản quyền rõ ràng trước khi duyệt mục nào.",
        "Ông bà luôn nhất quyết gói thêm đồ ăn vặt tự làm trước những chuyến xe dài."
    ], ["insist on doing", "insist that", "firmly insist"], "He insisted to pay the bill.", "He insisted on paying the bill.", "Cảnh báo bẫy thi kinh điển: 'insist ON + V-ing' (hoặc 'insist that + S + V nguyên mẫu'), KHÔNG dùng 'insist to V'!", ["demand", "persist"], ["yield"], "Luật sắt B1-C1: 'insist ON + V-ing' và thức giả định 'insist that S + V-inf'."),
    ("B1", "inspect", "/ɪnˈspekt/", "verb", ["business", "science"], "To check machines, bridges, or data records closely line by line for hidden defects.", "thanh tra, kiểm tra kỹ", ["inspects", "inspected", "inspecting"], [
        "Inspect staged JSON outputs carefully to catch duplicate clones before importing.",
        "Safety engineers inspect suspension bridge cables before seasonal holiday traffic."
    ], [
        "Kiểm tra kỹ tệp JSON chờ nhập để bắt hết các câu nhái trùng lặp trước khi nạp vào kho.",
        "Kỹ sư an toàn kiểm tra dây cáp cầu treo trước lưu lượng giao thông dịp lễ."
    ], ["inspect closely", "safety inspection", "inspect records"], "Inspect into the log file.", "Inspect the log file.", "'Inspect' là ngoại động từ đi thẳng với đối tượng ('inspect the file'), không thêm 'into'.", ["examine", "audit"], ["overlook"], "Động từ 'inspect' -> danh từ 'inspection' -> 'inspector' (thanh tra)."),
    ("B1", "inspire", "/ɪnˈspaɪər/", "verb", ["general"], "To fill learners or teammates with fresh creative energy and quiet determination.", "truyền cảm hứng", ["inspires", "inspired", "inspiring"], [
        "Thoughtful mentors inspire shy beginners to keep practicing aloud every single week.",
        "Warm winter lantern festivals inspire charming watercolor illustrations."
    ], [
        "Người hướng dẫn tận tâm truyền cảm hứng để người mới rụt rè tiếp tục luyện nói hằng tuần.",
        "Lễ hội đèn lồng mùa đông ấm áp truyền cảm hứng cho những bức tranh màu nước đáng yêu."
    ], ["inspire someone to", "inspiring story", "draw inspiration"], "He inspired me study harder.", "He inspired me to study harder.", "Truyền cảm hứng cho ai làm gì bắt buộc có 'TO': 'inspire someone TO V'.", ["motivate", "encourage"], ["discourage"], "Động từ 'inspire someone TO V' -> danh từ 'inspiration' (nguồn cảm hứng)."),
    ("B1", "install", "/ɪnˈstɔːl/", "verb", ["technology"], "To set up software packages, audio drivers, or safety equipment cleanly for use.", "cài đặt, lắp đặt", ["installs", "installed", "installing"], [
        "Install trusted verified extensions cleanly without bypassing security checks.",
        "Electricians arrived early to install soft warm lamps along the reading hallway."
    ], [
        "Cài đặt các tiện ích mở rộng đáng tin cậy gọn gàng mà không vượt rào kiểm tra bảo mật.",
        "Thợ điện đến sớm để lắp đặt đèn ánh sáng vàng dịu dọc hành lang phòng đọc."
    ], ["install software", "install updates", "fresh installation"], "I installed the app into laptop.", "I installed the app on my laptop.", "Cài ứng dụng lên máy tính/điện thoại dùng giới từ 'on': 'install an app ON my laptop'.", ["set up", "mount"], ["uninstall", "remove"], "Trái nghĩa công nghệ: 'install' (cài đặt) vs 'uninstall' (gỡ bỏ); chú ý hai chữ 'l' ở cuối 'install'."),
    ("B1", "instance", "/ˈɪn.stəns/", "noun", ["general"], "One specific concrete case or real example illustrating a broad pattern.", "trường hợp, ví dụ cụ thể", ["instances"], [
        "Use concrete examples—for instance, comparing 'say' and 'tell'—during quick explanations.",
        "In most instances, reading slow bilingual transcripts twice resolves confusion."
    ], [
        "Dùng ví dụ cụ thể — chẳng hạn như so sánh 'say' và 'tell' — khi giải thích nhanh.",
        "Trong phần lớn trường hợp, đọc hai lần bản chép song ngữ chậm sẽ giải tỏa thắc mắc."
    ], ["for instance", "in this instance", "first instance"], "For an instance, check this.", "For instance, check this.", "Cụm nối chuẩn không bao giờ có mạo từ 'a/an': chỉ viết 'For instance,' (= For example,).", ["example", "case"], [], "Luật cụm từ nối: 'For instance,' (KHÔNG có 'an') = 'For example,'."),
    ("B1", "instead", "/ɪnˈsted/", "adverb", ["general"], "As a smarter replacement choice in place of another option.", "thay vì, thay vào đó", [], [
        "Use active recall sentences instead of copying bare translation lists passively.",
        "Rain blocked our picnic, so we played word scramble indoors instead."
    ], [
        "Dùng các câu gợi nhớ chủ động thay vì chép danh sách dịch nghĩa một cách thụ động.",
        "Mưa làm lỡ buổi dã ngoại nên thay vào đó chúng tôi chơi xếp chữ trong nhà."
    ], ["instead of", "do X instead", "choose instead"], "Instead wait, let us start.", "Instead of waiting, let us start.", "Phân biệt: 'instead' đứng một mình cuối/đầu câu; trước danh từ/V-ing BẮT BUỘC phải là 'instead OF + V-ing/N'!", ["alternatively", "rather"], [], "Bẫy B1 hay gặp nhất: 'instead' (đứng lẻ, không OF) vs 'instead OF + V-ing/Noun'!"),
    ("B1", "instruct", "/ɪnˈstrʌkt/", "verb", ["general", "business"], "To teach a practical skill clearly or direct teammates on exact steps.", "hướng dẫn, chỉ dẫn", ["instructs", "instructed", "instructing"], [
        "Coaches instruct new speakers to breathe evenly before reading dialogues aloud.",
        "Clear system guides instruct operators never to run test imports against live databases."
    ], [
        "Huấn luyện viên hướng dẫn người nói mới thở đều trước khi đọc to đoạn hội thoại.",
        "Tài liệu hướng dẫn hệ thống chỉ rõ cho kỹ sư không bao giờ chạy thử nghiệm nạp dữ liệu vào CSDL thật."
    ], ["instruct someone to", "follow instructions", "clear instruction"], "He instructed me how do it.", "He instructed me to do it. / showed me how to do it.", "Dùng 'instruct someone TO V' hoặc 'how TO V' (không bỏ 'to' sau 'how').", ["direct", "guide"], [], "Động từ 'instruct' -> danh từ 'instruction' (số nhiều 'instructions': bản hướng dẫn) -> 'instructor'."),
    ("B1", "instrument", "/ˈɪn.strə.mənt/", "noun", ["daily", "science"], "A musical tool like guitar or piano, or a precise measuring device in labs.", "nhạc cụ, dụng cụ đo đạc", ["instruments"], [
        "Learning a musical instrument trains patient finger rhythm and careful listening.",
        "Weather stations check wind instruments weekly for accurate forecasts."
    ], [
        "Học một loại nhạc cụ rèn nhịp tay kiên nhẫn và đôi tai lắng nghe tinh tế.",
        "Trạm khí tượng kiểm tra dụng cụ đo gió hằng tuần để dự báo chính xác."
    ], ["musical instrument", "play an instrument", "precision instrument"], "Piano is a nice tool.", "The piano is a wonderful musical instrument.", "Đàn sáo gọi chính xác là 'musical instrument', không gọi là 'tool'.", ["apparatus", "device"], [], "Cụm hay: 'play a musical instrument' (chơi một loại nhạc cụ)."),
    ("B1", "intend", "/ɪnˈtend/", "verb", ["general", "business"], "To have a clear deliberate plan or purpose in your mind to do something.", "dự định, có ý định", ["intends", "intended", "intending"], [
        "We intend to expand bilingual listening tracks steadily across all six CEFR tiers.",
        "That gentle joke was intended purely to make tired learners smile."
    ], [
        "Chúng tôi dự định mở rộng đều đặn kho bài nghe song ngữ trên cả sáu cấp độ CEFR.",
        "Câu đùa nhẹ nhàng đó chỉ có mục đích giúp người học đang mệt mỉm cười."
    ], ["intend to do", "be intended for", "clear intention"], "I intend visiting Hue soon.", "I intend to visit Hue soon.", "'Intend' đi phổ biến với 'TO V' ('intend to visit'), và 'be intended FOR someone' (dành cho ai).", ["plan", "mean"], [], "Động từ 'intend' -> danh từ 'intention' ('have no intention of V-ing')."),
    ("B1", "interact", "/ˌɪn.tərˈækt/", "verb", ["general", "technology"], "To talk, respond, and work smoothly together with another person or interface.", "tương tác", ["interacts", "interacted", "interacting"], [
        "Warm conversational bots interact naturally in Vietnamese when learners just want to chat.",
        "Children interact cheerfully during pair speaking games after class."
    ], [
        "Trợ lý trò chuyện ấm áp tương tác tự nhiên bằng tiếng Việt khi người học chỉ muốn tán gẫu.",
        "Các em nhỏ tương tác vui vẻ trong trò chơi luyện nói theo cặp sau giờ học."
    ], ["interact with", "social interaction", "interactive"], "Users interact together with AI.", "Users interact with the AI.", "Tương tác với ai/cái gì chỉ dùng 'interact WITH' (không thêm 'together' gây thừa).", ["communicate", "engage"], ["isolate"], "Họ từ: 'interact WITH' (V) -> 'interaction' (N) -> 'interactive' (Adj: tương tác)."),
    ("B1", "interrupt", "/ˌɪn.təˈrʌpt/", "verb", ["daily", "general"], "To break into someone's speech or focused flow before they finish a thought.", "ngắt lời, làm gián đoạn", ["interrupts", "interrupted", "interrupting"], [
        "Spaced reviews gently interrupt memory decay right before fragile words fade.",
        "Excuse me—sorry to interrupt, yet platform two just shifted to platform four."
    ], [
        "Ôn tập giãn cách nhẹ nhàng ngắt quãng đà quên ngay trước khi từ mới bị phai mờ.",
        "Xin lỗi — xin lỗi đã ngắt lời, nhưng tàu sân ga số hai vừa chuyển sang sân ga số bốn."
    ], ["sorry to interrupt", "without interruption", "interrupt sleep"], "Don't interrupt to him talking.", "Don't interrupt him while he is talking.", "'Interrupt' là ngoại động từ đi thẳng với người nói ('interrupt him'), không chèn 'to'.", ["cut in", "disrupt"], ["continue"], "Câu lịch sự khi cần xen ngang khẩn cấp: 'Sorry to interrupt, but...'."),
    ("B1", "invest", "/ɪnˈvest/", "verb", ["business"], "To put time, focus, or money steadily into learning or projects expecting lasting growth.", "đầu tư", ["invests", "invested", "investing"], [
        "Investing fifteen focused minutes daily in active speaking yields huge annual confidence.",
        "Clean engineering teams invest early in automated tests rather than manual firefighting."
    ], [
        "Đầu tư mười lăm phút tập trung mỗi ngày vào luyện nói chủ động mang lại sự tự tin lớn sau một năm.",
        "Các đội kỹ thuật bài bản đầu tư sớm vào kiểm thử tự động thay vì chạy chữa thủ công."
    ], ["invest in", "invest time", "wise investment"], "Invest money for education.", "Invest money in education.", "Đầu tư vào lĩnh vực gì bắt buộc dùng giới từ 'in': 'invest IN education/skills' (không dùng 'for').", ["put into", "fund"], ["withdraw", "waste"], "Luật sắt giới từ: 'invest IN...' (đầu tư vào...); danh từ 'investment'."),
    ("B1", "investigate", "/ɪnˈves.tɪ.ɡeɪt/", "verb", ["science", "business"], "To inspect evidence thoroughly to uncover the exact root cause of a mystery or bug.", "điều tra, tìm hiểu kỹ", ["investigated", "investigates", "investigating"], [
        "Reproduce failing bugs cleanly first so engineers can investigate exact root causes.",
        "Marine biologists investigate how coastal mangrove roots protect shoreline fish."
    ], [
        "Tái hiện lại lỗi rõ ràng trước tiên để kỹ sư có thể điều tra chính xác nguyên nhân gốc.",
        "Nhà sinh học biển nghiên cứu cách rễ cây đước ven biển bảo vệ cá vùng bờ."
    ], ["investigate thoroughly", "investigate a bug", "under investigation"], "Investigate into the crash.", "Investigate the crash.", "Cảnh báo bẫy: 'look INTO' có 'into', nhưng 'investigate' đi THẲNG với đối tượng (KHÔNG có 'into/about')!", ["examine", "probe"], ["ignore"], "Luật sắt: 'look INTO X' = 'investigate X' (không có into)!"),
    ("B1", "involve", "/ɪnˈvɒlv/", "verb", ["business", "general"], "To contain as a necessary step, or include someone actively inside a team task.", "bao gồm, liên quan tới, lôi cuốn tham gia", ["involves", "involved", "involving"], [
        "Effective grammar practice involves analyzing distractors rather than guessing blindly.",
        "Involve every student gently in short pair role-plays during speaking club."
    ], [
        "Luyện ngữ pháp hiệu quả bao gồm việc phân tích các phương án nhiễu thay vì đoán mò.",
        "Khuyến khích mọi học sinh tham gia nhẹ nhàng vào đóng vai theo cặp trong câu lạc bộ nói."
    ], ["involve doing", "be involved in", "involve someone"], "This job involves to travel.", "This job involves traveling.", "Động từ 'involve' BẮT BUỘC đi với V-ing ('involves traveling'), không dùng 'to V'!", ["entail", "include"], ["exclude"], "Quy tắc sắt B1: 'involve + V-ing' và 'be involved IN + hoạt động'."),
    ("B1", "issue", "/ˈɪʃ.uː/", "noun", ["business", "technology"], "An important problem needing thoughtful resolution, or one monthly magazine release.", "vấn đề, số phát hành (tạp chí)", ["issues"], [
        "Separate brand asset blockers clearly from solved technical issues in release reports.",
        "This month's science magazine issue explores deep ocean sound waves."
    ], [
        "Tách rạch ròi điểm nghẽn hình ảnh thương hiệu khỏi các vấn đề kỹ thuật đã xử lý trong báo cáo phát hành.",
        "Số tạp chí khoa học tháng này khám phá sóng âm dưới đại dương sâu."
    ], ["key issue", "raise an issue", "latest issue"], "There is a big issue of time.", "Time is a key issue. / an issue with timing.", "Cẩn thận phân biệt: 'issue' dùng cho vấn đề gây tranh luận/kỹ thuật; còn 'issue a ticket' = cấp vé.", ["problem", "matter", "edition"], ["solution"], "Đọc âm 'ss' thành /ʃ/: IS-sue /ˈɪʃ.uː/."),
    ("B1", "judge", "/dʒʌdʒ/", "verb", ["general", "business"], "To form a fair conclusion about quality after examining solid evidence carefully.", "đánh giá, phán xét, thẩm phán", ["judges", "judged", "judging"], [
        "Never judge a book's reading difficulty merely by its cover thickness.",
        "Speaking contest judges scored clarity, warm tone, and natural examples evenly."
    ], [
        "Đừng bao giờ đánh giá độ khó của một cuốn sách chỉ qua độ dày bìa ngoài.",
        "Ban giám khảo cuộc thi nói chấm đều tay về độ rõ, tông giọng ấm và ví dụ tự nhiên."
    ], ["judge by", "fair judge", "good judgment"], "Don't judge people from looks.", "Don't judge people by their looks.", "Đánh giá dựa trên tiêu chí nào dùng giới từ 'by': 'judge BY appearances/results'.", ["evaluate", "assess"], [], "Thành ngữ vàng: 'Don't judge a book by its cover!' (Đừng trông mặt mà bắt hình dong!)."),
    ("B1", "keen", "/kiːn/", "adjective", ["general", "daily"], "Eagerly enthusiastic about a hobby, or very sharp in observation.", "say mê, hăng hái, sắc bén", ["keener", "keenest"], [
        "She is especially keen on practicing twelve-mode roleplays every weekend morning.",
        "Editors keep a keen eye out for subtle spacing typos and missing accents."
    ], [
        "Cô ấy đặc biệt say mê luyện đóng vai mười hai chế độ mỗi sáng cuối tuần.",
        "Biên tập viên luôn giữ đôi mắt tinh tường phát hiện lỗi khoảng trắng nhỏ và dấu thanh thiếu."
    ], ["be keen on", "keen eye", "keen to learn"], "I am keen in cycling.", "I am keen on cycling. / keen to cycle.", "Yêu thích/say mê thứ gì dùng 'keen ON + V-ing/N', hào hứng làm gì dùng 'keen TO V'!", ["enthusiastic", "eager"], ["reluctant"], "Luật giới từ Anh-Anh rất hay gặp: 'be keen ON + V-ing' (say mê cái gì)."),
    ("B1", "lack", "/læk/", "noun", ["general", "business"], "The state of not having enough of something helpful or required.", "sự thiếu hụt", [], [
        "Tired drop-offs often trace back to overly long prose rather than lack of effort.",
        "Lack of authentic listening exposure slows beginner pronunciation confidence."
    ], [
        "Việc bỏ dở giữa chừng thường bắt nguồn từ văn bản dài dòng chứ không phải thiếu nỗ lực.",
        "Thiếu tiếp xúc nghe chân thực làm chậm sự tự tin phát âm ở người mới."
    ], ["lack of", "no lack of", "lack confidence"], "He lacks of real practice.", "He lacks real practice. / suffers from a lack of practice.", "Nhớ lại mẹo vàng: ĐỘNG TỪ 'lack' KHÔNG có 'of' ('lack practice'), DANH TỪ 'a lack OF' mới có 'of'!", ["shortage", "absence"], ["abundance"], "Cặp V/N: 'They lack time' (V: không of) vs 'a lack OF time' (N: có of)."),
    ("B1", "launch", "/lɔːntʃ/", "verb", ["business", "technology"], "To release a new app feature, course, or coastal ship smoothly into public service.", "ra mắt, khởi động, hạ thủy", ["launches", "launched", "launching"], [
        "Let us launch the winter beta cohort only after all six verification gates turn green.",
        "Universities plan to launch a free weekend bilingual reading club next autumn."
    ], [
        "Hãy ra mắt bản beta mùa đông chỉ sau khi cả sáu cổng kiểm định đều xanh mượt.",
        "Các trường đại học dự kiến ra mắt câu lạc bộ đọc song ngữ cuối tuần miễn phí vào mùa thu tới."
    ], ["launch a product", "product launch", "launch into"], "Launch out the new app Friday.", "Launch the new app on Friday.", "'Launch' không dùng với 'out'; dùng trực tiếp 'launch a product/campaign'.", ["introduce", "initiate"], ["cancel"], "Tận cùng '-ch' thêm '-es': 'launches'."),
    ("B1", "limit", "/ˈlɪm.ɪt/", "noun", ["general", "business"], "The highest allowed amount, speed, or time boundary beyond which rules stop.", "giới hạn, mức tối đa", ["limits"], [
        "Keep writing practice within a comfortable word limit so revision stays clear.",
        "Respect highway speed limits strictly when carrying weekend family passengers."
    ], [
        "Giữ bài tập viết trong giới hạn số từ thoải mái để việc sửa lỗi luôn rõ ràng.",
        "Tuân thủ nghiêm giới hạn tốc độ cao tốc khi chở gia đình đi chơi cuối tuần."
    ], ["speed limit", "within limits", "limit to"], "There is no limit of learning.", "There is no limit to learning.", "Giới hạn cho điều gì dùng giới từ 'to' ('a limit TO...') hoặc 'on' ('a limit ON...').", ["boundary", "cap"], ["freedom"], "Cặp hay dùng: 'time limit' (giới hạn thời gian), 'speed limit' (giới hạn tốc độ)."),
    ("B1", "link", "/lɪŋk/", "verb", ["technology", "general"], "To connect two spoken words smoothly, or tie related vocabulary records together.", "nối, liên kết", ["links", "linked", "linking"], [
        "Native speakers smoothly link final consonants onto starting vowels like 'check it out'.",
        "Link each mistake note directly back to its source grammar card for instant review."
    ], [
        "Người bản ngữ nối mượt phụ âm cuối vào nguyên âm đầu như trong cụm 'check it out'.",
        "Liên kết trực tiếp từng ghi chú lỗi về lại thẻ ngữ pháp gốc để ôn tức thì."
    ], ["link sounds", "link to", "broken link"], "Link this word with its audio.", "Link this word to its audio.", "Liên kết A vào B dùng 'link A TO B' (hoặc 'link A and B together').", ["connect", "join"], ["separate", "unlink"], "Trong phát âm tiếng Anh: 'linking sounds' = kỹ thuật nối âm!"),
    ("B1", "local", "/ˈləʊ.kəl/", "adjective", ["travel", "daily"], "Belonging specifically to a nearby town, street market, or community.", "địa phương, bản địa", [], [
        "Ask friendly local vendors calmly for fresh fruit recommendations at dawn.",
        "Local libraries host free Saturday English storytelling mornings for children."
    ], [
        "Hỏi nhẹ nhàng những người bán hàng địa phương thân thiện để chọn trái cây tươi lúc bình minh.",
        "Thư viện địa phương tổ chức buổi kể chuyện tiếng Anh sáng thứ Bảy miễn phí cho trẻ em."
    ], ["local food", "local time", "locals"], "Visit the locality market early.", "Visit the local market early.", "Trước danh từ dùng tính từ 'local' ('local market'); còn 'locality' là danh từ chỉ khu vực.", ["regional", "neighborhood"], ["international", "foreign"], "'The locals' (số nhiều) = người dân địa phương."),
    ("B1", "locate", "/ləʊˈkeɪt/", "verb", ["travel", "technology"], "To find the exact place of something on a map, or position a shop in a district.", "xác định vị trí, đặt tại", ["locates", "located", "locating"], [
        "Use the topic filter quickly to locate all A2 airport travel prompts.",
        "Our cozy study cafe is located quietly behind the central botanical garden."
    ], [
        "Dùng bộ lọc chủ đề nhanh chóng để tìm ra toàn bộ câu hỏi du lịch sân bay A2.",
        "Quán cà phê học tập ấm cúng của chúng tôi tọa lạc yên tĩnh phía sau vườn bách thảo trung tâm."
    ], ["be located in", "easy to locate", "exact location"], "The hotel locates near the bay.", "The hotel is located near the bay.", "Chỉ vị trí tòa nhà/khách sạn luôn dùng BỊ ĐỘNG: 'is located in/near...' (không dùng chủ động 'locates')!", ["situate", "spot"], ["misplace"], "Luật sắt B1: 'The shop IS LOCATED near...' (bị động), danh từ 'location'."),
    ("B1", "logic", "/ˈlɒdʒ.ɪk/", "noun", ["science", "technology"], "Clear step-by-step reasoning where conclusions follow naturally from facts.", "tư duy lô-gích, tính hợp lý", [], [
        "Explain the simple grammar logic in plain Vietnamese instead of quoting dry jargon.",
        "Clean testing logic separates temporary mocked fixtures from live user tables."
    ], [
        "Giải thích lô-gích ngữ pháp đơn giản bằng tiếng Việt dễ hiểu thay vì trích thuật ngữ khô khan.",
        "Lô-gích kiểm thử sạch tách biệt dữ liệu giả tạm thời khỏi bảng người dùng thật."
    ], ["sound logic", "logical step", "business logic"], "Your essay lacks of logical.", "Your essay lacks logic.", "Danh từ là 'logic', tính từ là 'logical' ('logical explanation').", ["reasoning", "sense"], ["absurdity"], "'Logic' (N) -> 'logical' (Adj) -> 'logically' (Adv)."),
    ("B1", "loose", "/luːs/", "adjective", ["daily"], "Not fastened tightly or fitting comfortably wide rather than pinching skin.", "lỏng lẻo, rộng rãi", ["looser", "loosest"], [
        "Tighten loose bicycle brake cables gently before riding downhill.",
        "Wear loose breathable cotton shirts during humid summer outdoor tours."
    ], [
        "Siết nhẹ dây phanh xe đạp bị lỏng trước khi đổ dốc.",
        "Mặc áo sơ mi cotton rộng rãi thoáng khí trong những chuyến tham quan mùa hè ẩm nóng."
    ], ["loose screw", "come loose", "loose fit"], "Don't loose your wallet!", "Don't lose your wallet!", "Cảnh báo lặp lại có ích: 'loose' (2 chữ o, đọc /luːs/) = lỏng (tính từ); 'lose' (1 chữ o, đọc /luːz/) = làm mất (động từ)!", ["slack", "baggy"], ["tight", "firm"], "2 'o' = lOOse (rộng lùng bùng, /s/); 1 'o' = lOse (mất đi, /z/)."),
    ("B1", "major", "/ˈmeɪ.dʒər/", "adjective", ["general", "business"], "Very large, important, or serious compared with minor everyday details.", "chính, lớn, chủ yếu", [], [
        "Mastering high-frequency prepositions marks a major step toward clear B1 writing.",
        "What is your main university major if you decide to study computer science?"
    ], [
        "Làm chủ các giới từ tần suất cao đánh dấu một bước tiến lớn hướng tới kỹ năng viết B1 rõ ràng.",
        "Chuyên ngành đại học chính của bạn là gì nếu bạn chọn học khoa học máy tính?"
    ], ["major difference", "major role", "college major"], "This is a more major issue.", "This is a major issue.", "'Major' vốn mang nghĩa so sánh tương đối rồi, không ghép 'more major' hoặc 'most major'.", ["primary", "significant"], ["minor"], "Cặp đối nghĩa báo cáo: 'major' (lớn/chủ yếu) đối lập 'minor' (nhỏ/phụ)."),
    ("B1", "material", "/məˈtɪə.ri.əl/", "noun", ["science", "general"], "Cloth, wood, or paper used to make things, or helpful study texts and audio.", "vật liệu, chất liệu, tài liệu học", ["materials"], [
        "Listening materials span everyday dialogues, train announcements, and short interviews.",
        "Choose breathable cotton or soft wool material for comfortable winter scarves."
    ], [
        "Tài liệu nghe trải rộng từ hội thoại hằng ngày, thông báo ga tàu tới phỏng vấn ngắn.",
        "Chọn chất liệu cotton thoáng khí hoặc len mềm cho khăn quàng mùa đông êm ái."
    ], ["study materials", "raw material", "reading material"], "Bring study material with you.", "Bring your study materials with you.", "Tài liệu học tập gồm nhiều bài thường dùng số nhiều 'study materials'.", ["fabric", "resources"], [], "Hai nghĩa thông dụng: chất liệu (cotton/wood) và học liệu ('listening materials')."),
    ("B1", "meaning", "/ˈmiː.nɪŋ/", "noun", ["general"], "What a word, gesture, idiom, or sentence clearly communicates.", "ý nghĩa, nghĩa của từ", ["meanings"], [
        "Common words often carry three distinct meanings across everyday and business contexts.",
        "Check accurate Vietnamese meanings alongside IPA before memorizing flashcards."
    ], [
        "Các từ thông dụng thường mang ba nét nghĩa khác nhau giữa ngữ cảnh đời thường và công việc.",
        "Kiểm tra nghĩa tiếng Việt chuẩn xác cùng ký hiệu IPA trước khi ghi nhớ thẻ từ."
    ], ["double meaning", "meaningful", "true meaning"], "What is the mean of this?", "What is the meaning of this word?", "Danh từ là 'meaning', còn 'mean' là động từ ('What does this word mean?').", ["sense", "definition"], ["nonsense"], "Hai cách hỏi nghĩa tự nhiên: 'What does X mean?' HOẶC 'What is the meaning of X?'."),
    ("B1", "meanwhile", "/ˈmiːn.waɪl/", "adverb", ["general", "business"], "During the exact same time period while another activity is happening.", "trong lúc đó, trong khi đó", [], [
        "Cook jasmine rice gently in the pot; meanwhile, slice crisp cucumbers for salad.",
        "Backend builders stage clean corpus banks; meanwhile, frontend teams polish studio tabs."
    ], [
        "Nấu cơm thơm nhẹ nhàng trong nồi; trong lúc đó, thái dưa chuột giòn làm sa-lát.",
        "Đội hậu cần tạo kho dữ liệu sạch; trong lúc đó, đội giao diện trau chuốt các thẻ phòng luyện."
    ], ["in the meanwhile", "meanwhile back home"], "Meanwhile I cooked, he studied.", "While I cooked, he studied. / I cooked; meanwhile, he studied.", "Cảnh báo ngữ pháp B1: 'Meanwhile,' là trạng từ nối đứng sau dấu chấm/chấm phẩy — KHÔNG dùng làm liên từ thay 'While'!", ["at the same time", "simultaneously"], [], "Luật chấm câu: 'While + S + V, S + V' (liên từ) vs '...; meanwhile, S + V' (trạng từ nối)!"),
    ("B1", "memory", "/ˈmem.ər.i/", "noun", ["science", "general"], "Your brain's power to store and recall past words, experiences, or phone numbers.", "trí nhớ, kỷ niệm", ["memories"], [
        "Concrete Vietnamese memory tips anchor unfamiliar spelling onto familiar patterns.",
        "Warm childhood memories of winter lantern walks never fade away."
    ], [
        "Mẹo ghi nhớ tiếng Việt cụ thể neo chữ viết lạ vào những quy luật quen thuộc.",
        "Những kỷ niệm tuổi thơ ấm áp về buổi đi dạo đèn lồng mùa đông chẳng bao giờ phai nhòa."
    ], ["memory tip", "good memory", "childhood memories"], "I have good memorize for words.", "I have a good memory for words.", "Danh từ trí nhớ là 'memory' (tính từ/động từ là 'memorize' = học thuộc lòng).", ["recall", "recollection"], ["forgetfulness"], "'Memory' (không đếm được = khả năng nhớ) | 'memories' (đếm được = những kỷ niệm)."),
    ("B1", "mental", "/ˈmen.təl/", "adjective", ["science", "daily"], "Happening inside your mind, thoughts, focus, or emotional well-being.", "thuộc tinh thần, trí tuệ", [], [
        "Short afternoon walks outside refresh mental clarity far faster than extra coffee.",
        "Building a clear mental picture helps learners retell stories without notes."
    ], [
        "Đi bộ ngắn buổi chiều ngoài trời làm mới sự minh mẫn tinh thần nhanh hơn hẳn uống thêm cà phê.",
        "Tạo hình dung rõ trong đầu giúp người học kể lại câu chuyện mà không cần nhìn giấy."
    ], ["mental health", "mental note", "mental math"], "Rest for good mentally health.", "Rest for good mental health.", "Trước danh từ 'health' phải dùng tính từ 'mental' ('mental health').", ["cognitive", "psychological"], ["physical"], "Cặp cân bằng toàn diện: 'physical health' (thể chất) & 'mental health' (tinh thần)."),
    ("B1", "minor", "/ˈmaɪ.nər/", "adjective", ["general", "business"], "Small in size, impact, or seriousness; easy to fix quickly.", "nhỏ, thứ yếu, không đáng kể", [], [
        "Fix minor spacing typos swiftly so review cards stay crisp and uniform.",
        "A minor five-minute train delay barely affected our weekend museum visit."
    ], [
        "Sửa nhanh lỗi khoảng trắng nhỏ để thẻ ôn tập luôn gọn gàng đồng nhất.",
        "Chuyến tàu trễ nhẹ năm phút hầu như chẳng ảnh hưởng tới buổi đi bảo tàng cuối tuần."
    ], ["minor error", "minor detail", "minor injury"], "It was a very minor bug.", "It was a minor bug.", "'Minor' đã mang nghĩa nhỏ không đáng kể rồi nên tránh ghép 'very minor' (dùng 'quite minor').", ["slight", "trivial"], ["major", "severe"], "Đối nghĩa rõ ràng: 'minor' (nhỏ/phụ) đối lập 'major' (lớn/chính)."),
]
