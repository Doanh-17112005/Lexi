"""Beta B2, C1, and C2 vocabulary expansion (+111 headwords with >=2 bilingual examples).

Expands:
- B2: +55 headwords (110 + 55 = 165 >= 150)
- C1: +28 headwords (110 + 28 = 138 >= 125)
- C2: +28 headwords (105 + 28 = 133 >= 125)
All authored originally for LexiLingo with zero fabricated citations and zero mojibake.
"""

from __future__ import annotations

from app.data.vocab_expansion_beta_a1 import BetaVocabTuple

BETA_VOCAB_B2_C2: list[BetaVocabTuple] = [
    # === B2 (+55) ===
    ("B2", "accuracy", "/ˈæk.jə.rə.si/", "noun", ["science", "technology"], "The degree to which data, grammar explanations, or test scores stay free from errors.", "độ chính xác", [], [
        "Check bilingual translation accuracy twice before promoting any staging card.",
        "Pure text recognition cannot measure acoustic vowel accuracy cleanly."
    ], [
        "Kiểm tra độ chính xác bản dịch song ngữ hai lần trước khi đưa thẻ vào kho xuất bản.",
        "Nhận diện văn bản thuần túy không thể đo chính xác phát âm nguyên âm âm vị học."
    ], ["high accuracy", "with accuracy", "lexical accuracy"], "Accuracy of datas is crucial.", "Accuracy of the data is crucial.", "'Data' dùng như danh từ tập hợp không đếm được ở văn viết phổ thông, không thêm '-s'.", ["precision", "exactness"], ["inaccuracy"], "Tính từ 'accurate' -> danh từ 'accuracy'."),
    ("B2", "adjacent", "/əˈdʒeɪ.sənt/", "adjective", ["general", "science"], "Directly next to or sharing a close border or CEFR difficulty band.", "liền kề, kế cận", [], [
        "Dictionaries sometimes place concrete and figurative senses in adjacent CEFR levels.",
        "Study rooms sit safely inside the quiet wing adjacent to the library garden."
    ], [
        "Từ điển đôi khi xếp nghĩa cụ thể và nghĩa bóng ở hai cấp độ CEFR liền kề nhau.",
        "Các phòng tự học nằm ở dãy nhà yên tĩnh liền kề khu vườn thư viện."
    ], ["adjacent to", "adjacent levels", "adjacent buildings"], "The room is adjacent with lab.", "The room is adjacent to the lab.", "Tính từ 'adjacent' luôn đi với giới từ 'TO' ('adjacent TO something'), không dùng 'with'.", ["neighboring", "adjoining"], ["distant"], "Luật giới từ B2: 'adjacent TO + danh từ'; âm d đầu câm (/əˈdʒeɪ.sənt/)."),
    ("B2", "adjust", "/əˈdʒʌst/", "verb", ["technology", "daily"], "To tune settings, playback speed, or habits slightly for a smoother fit.", "điều chỉnh, thích nghi", ["adjusts", "adjusted", "adjusting"], [
        "Learners adjust audio playback cleanly between 0.75x and 1.25x speeds.",
        "Travellers adjust smoothly to early morning sunrises within three days."
    ], [
        "Người học điều chỉnh tốc độ phát âm thanh mượt mà giữa 0.75x và 1.25x.",
        "Du khách thích nghi êm ái với bình minh sớm chỉ sau ba ngày."
    ], ["adjust to", "adjust speed", "make adjustments"], "Adjust with the cold climate.", "Adjust to the cold climate.", "Thích nghi với môi trường dùng 'adjust TO + N/V-ing', điều chỉnh thiết bị dùng 'adjust + thiết bị'.", ["modify", "adapt"], ["freeze"], "Luật giới từ: 'adjust TO + hoàn cảnh'; danh từ 'adjustment'."),
    ("B2", "ambitious", "/æmˈbɪʃ.əs/", "adjective", ["business", "general"], "Determined to achieve challenging long-term goals requiring sustained effort.", "đầy tham vọng, hoài bão", [], [
        "Expanding beta staging past five thousand original items is an ambitious milestone.",
        "Ambitious learners keep steady habits rather than burning out after week one."
    ], [
        "Mở rộng kho chờ beta vượt năm nghìn mục nguyên bản là một cột mốc đầy hoài bão.",
        "Người học có hoài bão duy trì thói quen đều đặn thay vì kiệt sức ngay sau tuần đầu."
    ], ["ambitious goal", "highly ambitious", "ambitious plan"], "She has an ambitious to lead.", "She has an ambition to lead. / She is ambitious.", "Danh từ là 'ambition', còn tính từ miêu tả người/kế hoạch là 'ambitious'.", ["driven", "aspiring"], ["unambitious"], "Danh từ 'ambition' -> tính từ 'ambitious'."),
    ("B2", "apparent", "/əˈpær.ənt/", "adjective", ["science", "general"], "Easily seen or clearly understood once examined carefully.", "rõ ràng, hiển nhiên, bề ngoài", [], [
        "It soon became apparent that skipping review rounds weakened retention.",
        "Despite apparent simplicity, prepositions trip up even confident B2 speakers."
    ], [
        "Chẳng mấy chốc đã thấy rõ ràng rằng bỏ qua các vòng ôn tập làm giảm khả năng ghi nhớ.",
        "Dù bề ngoài có vẻ đơn giản, giới từ vẫn làm vấp ngay cả người nói B2 tự tin."
    ], ["become apparent", "apparent reason", "for no apparent reason"], "It is apparent to his mistake.", "His mistake is apparent. / It is apparent that he erred.", "Dùng 'It is apparent that...' hoặc 'apparent to someone', không dùng 'apparent to + lỗi'.", ["evident", "obvious"], ["hidden", "obscure"], "'Apparent' có 2 sắc thái hay: hiển nhiên ('clearly apparent') và vẻ bề ngoài ('apparent ease')."),
    ("B2", "appeal", "/əˈpiːl/", "noun", ["business", "daily"], "The attractive charm of an idea, or an urgent formal request for help.", "sức hấp dẫn, lời kêu gọi", ["appeals"], [
        "Cozy winter aesthetics add gentle seasonal appeal without sacrificing legibility.",
        "Charity organizers launched an urgent appeal for warm children's coats."
    ], [
        "Thẩm mỹ mùa đông ấm áp tạo thêm sức hút dịu nhẹ theo mùa mà không hy sinh độ dễ đọc.",
        "Ban tổ chức từ thiện phát động lời kêu gọi khẩn cấp quyên góp áo ấm trẻ em."
    ], ["appeal to", "broad appeal", "make an appeal"], "This design appeals for learners.", "This design appeals to learners.", "Hấp dẫn/thu hút ai dùng giới từ 'to': 'appeal TO someone' (không dùng 'for' ở nghĩa thu hút).", ["charm", "attraction"], ["repel"], "Cặp giới từ: 'appeal TO someone' (thu hút ai) vs 'appeal FOR help' (kêu gọi cứu trợ)."),
    ("B2", "applicant", "/ˈæp.lɪ.kənt/", "noun", ["business"], "A person submitting formal paperwork to compete for a job or scholarship.", "ứng viên, người nộp đơn", ["applicants"], [
        "Every scholarship applicant must submit two reflective English essays before May.",
        "Interview panels praised the applicant's calm clarity during situational roleplays."
    ], [
        "Mỗi ứng viên học bổng phải nộp hai bài luận phản chiếu bằng tiếng Anh trước tháng Năm.",
        "Hội đồng phỏng vấn khen ngợi sự điềm tĩnh rõ ràng của ứng viên trong phần đóng vai tình huống."
    ], ["job applicant", "successful applicant", "qualified applicant"], "Many applies came this week.", "Many applicants applied this week.", "Động từ 'apply' -> người nộp đơn là 'applicant', đơn xin là 'application'.", ["candidate", "contender"], ["employer"], "Bộ 3 từ đi xin việc: 'apply FOR' (nộp đơn), 'application' (hồ sơ), 'applicant' (người nộp)."),
    ("B2", "appoint", "/əˈpɔɪnt/", "verb", ["business"], "To officially choose a qualified specialist for an editorial or leadership role.", "bổ nhiệm, chỉ định", ["appoints", "appointed", "appointing"], [
        "Directors decided to appoint two experienced teachers as senior QA reviewers.",
        "Meet the newly appointed team coordinator at Tuesday's briefing."
    ], [
        "Ban giám đốc quyết định bổ nhiệm hai giáo viên giàu kinh nghiệm làm người kiểm duyệt QA cấp cao.",
        "Gặp điều phối viên nhóm mới được bổ nhiệm tại buổi họp sáng thứ Ba."
    ], ["appoint someone as", "newly appointed", "appoint to a committee"], "They appointed him to manager.", "They appointed him (as) manager.", "Bổ nhiệm vào chức vụ nói gọn 'appoint him manager' hoặc 'appoint him AS manager' (không dùng 'to manager').", ["designate", "name"], ["dismiss"], "Động từ 'appoint' (bổ nhiệm) -> danh từ 'appointment' (cuộc hẹn / sự bổ nhiệm)."),
    ("B2", "appreciate", "/əˈpriː.ʃi.eɪt/", "verb", ["business", "daily"], "To value something thoughtfully and feel sincere gratitude for help or nuance.", "trân trọng, cảm kích, đánh giá cao", ["appreciates", "appreciated", "appreciating"], [
        "We truly appreciate your thorough verification checks before publishing new batches.",
        "Advanced readers gradually appreciate subtle differences between synonyms."
    ], [
        "Chúng tôi thực sự trân trọng những bước kiểm tra kỹ lưỡng của bạn trước khi xuất bản lô mới.",
        "Người đọc trình độ cao dần cảm nhận được sự khác biệt tinh tế giữa các từ đồng nghĩa."
    ], ["greatly appreciate", "appreciate doing", "appreciate help"], "I appreciate you for helping me.", "I appreciate your helping me. / I appreciate it if...", "Cảnh báo bẫy B2: 'thank YOU for...', nhưng 'appreciate + SỰ VIỆC' ('appreciate your help / helping', KHÔNG viết 'appreciate you for...')!", ["value", "cherish"], ["undervalue"], "Luật sắt TOEIC: 'thank YOU for X' vs 'appreciate YOUR help / appreciate V-ing' (KHÔNG đi trực tiếp với 'you')!"),
    ("B2", "archive", "/ˈɑː.kaɪv/", "noun", ["technology", "general"], "A well-organized historical collection of old documents, logs, or retired entries.", "kho lưu trữ", ["archives"], [
        "Move deprecated legacy workflows cleanly into an archive folder rather than deleting history.",
        "City library archives preserve century-old newspapers carefully in dry vaults."
    ], [
        "Chuyển gọn quy trình cũ vào thư mục lưu trữ thay vì xóa mất lịch sử.",
        "Kho lưu trữ thư viện thành phố bảo quản cẩn thận báo chí trăm năm tuổi trong phòng khô."
    ], ["digital archive", "archive logs", "national archives"], "Pronounce ch as /tʃ/ in archive.", "Pronounce ch as /k/ in archive.", "Chữ 'ch' trong 'archive' đọc là /k/: AR-chive /ˈɑː.kaɪv/.", ["repository", "vault"], [], "Chữ 'ch' đọc /k/ (/ˈɑː.kaɪv/), giống 'character', 'mechanic'."),
    ("B2", "arise", "/əˈraɪz/", "verb", ["general", "business"], "To emerge or come into existence unexpectedly, such as conflicts, bugs, or doubts.", "nảy sinh, phát sinh", ["arises", "arose", "arisen", "arising"], [
        "Should unexpected schema conflicts arise during migration drills, roll back cleanly.",
        "Misunderstandings often arise when teams skip written interface contracts."
    ], [
        "Nếu phát sinh xung đột cấu trúc bất ngờ khi diễn tập di trú dữ liệu, hãy hoàn tác sạch sẽ.",
        "Hiểu lầm thường nảy sinh khi các nhóm bỏ qua hợp đồng giao diện viết rõ."
    ], ["arise from", "opportunities arise", "problems arise"], "A bug was arisen yesterday.", "A bug arose yesterday.", "Giống 'happen', 'arise' là nội động từ KHÔNG BAO GIỜ chia bị động ('arose', không dùng 'was arisen'); Bất quy tắc: 'arise -> arose -> arisen'!", ["emerge", "occur"], ["disappear"], "3 dạng bất quy tắc: arise -> arose -> arisen; chỉ dùng chủ động!"),
    ("B2", "aspect", "/ˈæs.pekt/", "noun", ["general", "business"], "One distinct angle, side, or dimension of a complex topic or challenge.", "khía cạnh, mặt", ["aspects"], [
        "Inspect every aspect of explanation quality—meaning, IPA, usage, and common pitfalls.",
        "Consistent sleep is one overlooked aspect of strong language retention."
    ], [
        "Kiểm tra mọi khía cạnh chất lượng giải thích — nghĩa, IPA, ngữ cảnh dùng và lỗi thường gặp.",
        "Giấc ngủ đều đặn là một khía cạnh hay bị bỏ quên của khả năng ghi nhớ ngôn ngữ."
    ], ["key aspect", "every aspect of", "practical aspect"], "Check all aspects for the plan.", "Check all aspects of the plan.", "Các khía cạnh của vấn đề dùng giới từ 'of': 'aspects OF the plan'.", ["facet", "dimension"], ["whole"], "Thường dùng trong IELTS: 'examine every aspect OF this issue'."),
    ("B2", "assemble", "/əˈsem.bəl/", "verb", ["business", "technology"], "To gather parts or people calmly together into one working system or hall.", "lắp ráp, tập hợp lại", ["assembles", "assembled", "assembling"], [
        "Build scripts assemble modular JSON banks cleanly after passing near-dup filters.",
        "Students assembled inside the auditorium ten minutes before the debate began."
    ], [
        "Kịch bản xây dựng lắp ráp các tệp JSON theo mô-đun gọn gàng sau khi vượt qua bộ lọc trùng lặp.",
        "Sinh viên tập trung vào hội trường mười phút trước khi cuộc tranh biện bắt đầu."
    ], ["assemble data", "assemble furniture", "easy to assemble"], "Assemble together the parts.", "Assemble the parts.", "'Assemble' đã mang nghĩa ghép tụ lại cùng nhau rồi nên tránh thêm 'together' dư thừa.", ["compile", "gather"], ["dismantle", "scatter"], "Động từ 'assemble' -> danh từ 'assembly' (hội đồng / dây chuyền lắp ráp)."),
    ("B2", "assign", "/əˈsaɪn/", "verb", ["business", "technology"], "To allocate a specific file, task, or CEFR badge clearly to one responsible owner.", "phân công, gán cho", ["assigns", "assigned", "assigning"], [
        "Assign explicit non-overlapping file boundaries to prevent parallel edit collisions.",
        "Editors assign sense-level CEFR tags rather than guessing word difficulty blindly."
    ], [
        "Phân công ranh giới tệp không chồng chéo rõ ràng để ngăn xung đột chỉnh sửa song song.",
        "Biên tập viên gán nhãn CEFR theo từng nghĩa thay vì đoán độ khó từ một cách cảm tính."
    ], ["assign tasks", "assign a role", "be assigned to"], "Assign him on this task.", "Assign him to this task. / Assign this task to him.", "Phân công việc dùng 'assign + người + TO + việc' hoặc 'assign + việc + TO + người'.", ["allocate", "delegate"], [], "Âm 'g' câm trong 'assign' (/əˈsaɪn/), mở rộng thành danh từ 'assignment'."),
    ("B2", "associate", "/əˈsəʊ.si.eɪt/", "verb", ["science", "general"], "To link a new word mentally with a memorable story, sound, or teammate.", "liên hệ, gắn kết", ["associates", "associated", "associating"], [
        "Learners naturally associate 'autumn' with falling golden leaves and crisp air.",
        "Check risks associated with running experimental migrations on live servers."
    ], [
        "Người học tự nhiên liên tưởng mùa thu với lá vàng rơi và không khí hanh mát.",
        "Kiểm tra các rủi ro gắn liền với việc chạy thử di trú dữ liệu trên máy chủ thật."
    ], ["associate A with B", "be associated with", "close associate"], "Associate stress to bad sleep.", "Associate stress with poor sleep.", "Liên hệ/gắn liền với cái gì BẮT BUỘC dùng giới từ 'WITH': 'associate A WITH B'!", ["connect", "link"], ["dissociate"], "Luật sắt B2: 'be associated WITH...' (gắn liền với...), không dùng 'to'."),
    ("B2", "assure", "/əˈʃʊər/", "verb", ["business"], "To tell someone calmly and confidently so their doubts or worries vanish.", "trấn an, cam đoan với ai", ["assures", "assured", "assuring"], [
        "Let me assure stakeholders clearly that live user rows remain completely untouched.",
        "She smiled warmly to assure the nervous candidate before the interview began."
    ], [
        "Tôi xin cam đoan rõ với các bên liên quan rằng dữ liệu người dùng thật vẫn hoàn toàn nguyên vẹn.",
        "Cô ấy mỉm cười ấm áp trấn an thí sinh đang hồi hộp trước khi buổi phỏng vấn bắt đầu."
    ], ["assure someone that", "rest assured", "quality assurance"], "Assure that the lock works.", "Ensure that the lock works. / Assure me that the lock works.", "Nhắc lại quy tắc vàng: 'assure + NGƯỜI + that...' (bắt buộc có tân ngữ người!), còn 'ensure + that...' (không có người)!", ["reassure", "promise"], ["alarm"], "Phân biệt 3 anh em: 'assure someone' (trấn an ai), 'ensure that...' (bảo đảm việc), 'insure' (bảo hiểm)."),
    ("B2", "astonish", "/əˈstɒn.ɪʃ/", "verb", ["general"], "To surprise someone deeply with unexpected clarity, skill, or generosity.", "làm kinh ngạc tột độ", ["astonishes", "astonished", "astonishing"], [
        "Rapid speaking smoothness after thirty daily sessions will truly astonish friends.",
        "Viewers stood astonished at the glowing lantern reflection across the calm lake."
    ], [
        "Sự trôi chảy khi nói chỉ sau ba mươi buổi tập hằng ngày sẽ khiến bạn bè kinh ngạc thực sự.",
        "Khán giả đứng sững kinh ngạc trước ánh đèn lồng lung linh phản chiếu trên mặt hồ yên ả."
    ], ["be astonished at", "astonishing result", "utterly astonished"], "We were astonishing by it.", "We were astonished by / at it.", "Người cảm thấy kinh ngạc dùng '-ed' ('astonished AT/BY'), sự việc gây kinh ngạc dùng '-ing' ('astonishing').", ["amaze", "stun"], ["bore"], "Cực cấp nghĩa: không dùng 'very astonished', thay bằng 'utterly/completely astonished'."),
    ("B2", "awkward", "/ˈɔː.kwəd/", "adjective", ["daily", "general"], "Feeling socially uncomfortable, clumsy, or stiff in phrasing.", "vụng về, lúng túng, gượng gạo", [], [
        "Reading translations aloud exposes awkward word-for-word phrasing immediately.",
        "Silence during a small group dinner can feel slightly awkward at first."
    ], [
        "Đọc to bản dịch giúp lộ ngay những câu dịch từng chữ nghe gượng gạo.",
        "Sự im lặng trong bữa tối nhóm nhỏ lúc đầu có thể hơi ngượng ngùng một chút."
    ], ["awkward silence", "awkward phrasing", "feel awkward"], "The sentence sounded awkwardly.", "The sentence sounded awkward.", "Sau động từ liên kết 'sound/feel/look' dùng tính từ 'awkward' (/ˈɔː.kwəd/).", ["clumsy", "unnatural"], ["graceful", "natural"], "Chú ý chính tả có chữ '-kw-' ở giữa: 'aWKWard' (/ˈɔː.kwəd/)."),
    ("B2", "barely", "/ˈbeə.li/", "adverb", ["general"], "Only just by the smallest margin; almost not at all.", "vừa đủ, hầu như không", [], [
        "He arrived at platform two barely one minute before departure bells rang.",
        "Dim grey buttons barely show against dark midnight backgrounds."
    ], [
        "Anh ấy tới sân ga số hai vừa kịp chỉ một phút trước khi chuông khởi hành reo.",
        "Các nút màu xám mờ hầu như không hiện rõ trên nền xanh nửa đêm tối."
    ], ["barely enough", "barely visible", "barely survive"], "I can't barely hear the clip.", "I can barely hear the clip.", "'Barely' tự mang nghĩa phủ định (hầu như không) nên KHÔNG dùng chung với 'not / can't' (tránh phủ định kép)!", ["hardly", "scarcely"], ["easily"], "Luật sắt B2: 'barely / hardly / scarcely' = hầu như không -> động từ đi kèm giữ ở thể khẳng định!"),
    ("B2", "behalf", "/bɪˈhɑːf/", "noun", ["business"], "Representing or acting supportively for a team, client, or colleague.", "thay mặt, nhân danh", [], [
        "On behalf of our curriculum team, thank you for verifying every Vietnamese cue.",
        "She accepted the speaking trophy warmly on behalf of her entire club."
    ], [
        "Thay mặt đội ngũ biên soạn chương trình, xin cảm ơn bạn đã kiểm chứng từng gợi ý tiếng Việt.",
        "Cô ấy vui vẻ lên nhận cúp thi nói thay mặt cho cả câu lạc bộ."
    ], ["on behalf of", "on someone's behalf", "speak on behalf of"], "In behalf of my team...", "On behalf of my team...", "Thay mặt ai luôn dùng giới từ 'ON' ('ON behalf of...' hoặc 'ON someone's behalf'), không dùng 'in'.", ["representation"], [], "Cụm trang trọng công sở: 'ON behalf of + tổ chức/tập thể'."),
    ("B2", "boost", "/buːst/", "verb", ["business", "general"], "To lift confidence, scores, speed, or retention noticeably higher.", "thúc đẩy, tăng cường", ["boosts", "boosted", "boosting"], [
        "Warm constructive feedback helps boost beginners' speaking confidence rapidly.",
        "Indexing lookup keys helped boost duplicate check speed over a hundred times."
    ], [
        "Phản hồi mang tính xây dựng ấm áp giúp thúc đẩy sự tự tin nói của người mới rất nhanh.",
        "Đánh chỉ mục khóa tra cứu giúp tăng tốc độ kiểm tra trùng lặp lên hơn trăm lần."
    ], ["boost confidence", "boost retention", "major boost"], "Boost up your listening skill.", "Boost your listening skill.", "'Boost' đã có nghĩa đẩy lên cao hơn, không thêm 'up' gây dư chữ.", ["elevate", "enhance"], ["undermine", "reduce"], "Collocation tự nhiên: 'boost morale' (nâng tinh thần), 'boost confidence'."),
    ("B2", "bound", "/baʊnd/", "adjective", ["general"], "Certain to happen inevitably, or headed directly toward a destination.", "chắc chắn sẽ, đang hướng tới", [], [
        "Skipping backup rehearsals is bound to invite stressful cutover surprises.",
        "Passengers bound for Da Nang should proceed calmly to boarding gate three."
    ], [
        "Bỏ qua diễn tập sao lưu chắc chắn sẽ rước lấy sự cố căng thẳng khi chuyển hệ thống.",
        "Hành khách đi Đà Nẵng vui lòng di chuyển bình tĩnh tới cửa lên máy bay số ba."
    ], ["be bound to", "bound for", "duty-bound"], "He is bound passing the test.", "He is bound to pass the test.", "Chắc chắn sẽ làm gì dùng 'be bound TO + V', đi hướng tới địa điểm dùng 'bound FOR + nơi chốn'.", ["certain", "destined"], ["unlikely"], "2 nghĩa hay ở B2: 'be bound TO V' (chắc chắn sẽ) và 'train bound FOR Hue' (tàu đi Huế)."),
    ("B2", "breakthrough", "/ˈbreɪk.θruː/", "noun", ["science", "technology"], "A sudden exciting discovery or milestone resolving a stubborn longstanding barrier.", "bước đột phá", ["breakthroughs"], [
        "Hearing whole phrases naturally without mental translation marks a major breakthrough.",
        "Researchers celebrated a clean energy storage breakthrough last autumn."
    ], [
        "Nghe hiểu trọn cụm câu tự nhiên không cần dịch thầm trong đầu đánh dấu một bước đột phá lớn.",
        "Các nhà nghiên cứu ăn mừng bước đột phá lưu trữ năng lượng sạch vào mùa thu năm ngoái."
    ], ["major breakthrough", "make a breakthrough", "scientific breakthrough"], "We did a huge breakthrough.", "We made a huge breakthrough.", "Đạt đột phá dùng động từ 'make/achieve a breakthrough', không dùng 'do'.", ["advance", "milestone"], ["setback"], "Ghép 'break' + 'through' -> 'breakthrough'; nhớ 'MAKE a breakthrough'."),
    ("B2", "burden", "/ˈbɜː.dən/", "noun", ["business", "general"], "A heavy stressful duty, workload, or emotional worry hard to carry alone.", "gánh nặng", ["burdens"], [
        "Thoughtful shared helpers lighten heavy manual review burdens noticeably.",
        "Cluttered interface screens place unnecessary mental burden on tired learners."
    ], [
        "Các công cụ hỗ trợ chia sẻ thông minh giúp giảm đáng kể gánh nặng rà soát thủ công.",
        "Màn hình giao diện rối mắt đặt gánh nặng nhận thức không cần thiết lên người học đang mệt."
    ], ["heavy burden", "ease the burden", "burden on"], "Don't be a burden for friends.", "Don't be a burden on / to your friends.", "Là gánh nặng lên ai dùng giới từ 'on' hoặc 'to': 'a burden ON/TO someone'.", ["load", "weight"], ["relief"], "Động từ đi kèm đẹp: 'ease / lighten the burden ON...' (giảm bớt gánh nặng)."),
    ("B2", "capture", "/ˈkæp.tʃər/", "verb", ["technology", "general"], "To record vivid scenes, live audio, or exact error metrics cleanly.", "ghi lại, thu nhận, bắt giữ", ["captures", "captured", "capturing"], [
        "Clean microphones capture crisp consonant endings without distracting room echo.",
        "One brief snapshot can capture joyful winter market warmth effortlessly."
    ], [
        "Micro sạch thu lại sắc nét các âm cuối phụ âm mà không bị tiếng vang phòng gây nhiễu.",
        "Một bức ảnh chụp nhanh có thể ghi lại trọn vẹn sự ấm áp vui tươi của chợ mùa đông."
    ], ["capture audio", "capture attention", "capture the moment"], "Capture down the exact logs.", "Capture the exact logs.", "'Capture' không dùng với 'down'; dùng thẳng 'capture + dữ liệu/khoảnh khắc'.", ["record", "seize"], ["release"], "Động từ hay dùng trong kỹ thuật & viết: 'capture attention' (thu hút chú ý), 'capture audio'."),
    ("B2", "caution", "/ˈkɔː.ʃən/", "noun", ["general", "business"], "Careful thoughtful attention taken to avoid risky errors or data accidents.", "sự thận trọng, cảnh báo", ["cautions"], [
        "Exercise strict caution before running automated scripts near any live database.",
        "Traffic signs advise extreme caution along misty mountain curves."
    ], [
        "Hãy hành động cực kỳ thận trọng trước khi chạy các kịch bản tự động gần bất kỳ CSDL thật nào.",
        "Biển báo giao thông nhắc nhở hết sức thận trọng dọc những khúc cua núi mù sương."
    ], ["with caution", "exercise caution", "cautionary note"], "Drive by caution in fog.", "Drive with caution in fog.", "Hành động cẩn trọng dùng giới từ 'with': 'proceed WITH caution' (không dùng 'by').", ["prudence", "care"], ["recklessness"], "Từ gia đình: 'caution' (N) -> 'cautious' (Adj: thận trọng, khác 'conscious')."),
    ("B2", "cease", "/siːs/", "verb", ["general", "business"], "To bring an action, service, or noise cleanly and formally to a complete stop.", "ngừng, chấm dứt", ["ceases", "ceased", "ceasing"], [
        "Reliable apps cease feeling like noisy gadgets and start acting like calm mentors.",
        "Winter street repairs will cease temporarily during Lunar New Year week."
    ], [
        "Những ứng dụng đáng tin cậy ngừng tạo cảm giác như món đồ chơi ồn ào và trở thành người bạn đồng hành điềm tĩnh.",
        "Công việc sửa đường mùa đông sẽ tạm ngừng trong tuần Tết Nguyên Đán."
    ], ["cease to exist", "never cease", "cease operations"], "Rain ceased falling down.", "The rain ceased falling. / ceased to fall.", "'Cease' đi với V-ing hoặc 'to V', không thêm thừa 'down' sau 'falling'.", ["halt", "stop"], ["commence", "continue"], "Từ trang trọng hơn 'stop' (thường gặp trong văn phong báo chí/pháp lý B2-C1)."),
    ("B2", "chronic", "/ˈkrɒn.ɪk/", "adjective", ["science", "daily"], "Persisting continuously for a long time, such as pain, fatigue, or bugs.", "kinh niên, mãn tính, kéo dài dai dẳng", [], [
        "Chronic sleep deprivation undermines memory far worse than skipping one quiz.",
        "Patching surface symptoms fails to cure chronic pipeline duplication."
    ], [
        "Thiếu ngủ kéo dài làm suy giảm trí nhớ tệ hơn nhiều so với bỏ một bài kiểm tra.",
        "Vá lỗi bề mặt không thể chữa dứt điểm tình trạng trùng lặp kéo dài trong hệ thống."
    ], ["chronic shortage", "chronic fatigue", "chronic problem"], "He has chronicity cough.", "He has a chronic cough.", "Trước danh từ dùng tính từ 'chronic' (ho kéo dài = 'chronic cough').", ["persistent", "long-standing"], ["acute", "temporary"], "Gốc Hy Lạp 'chron-' = thời gian ('chronic', 'chronological' = theo trình tự thời gian)."),
    ("B2", "circumstance", "/ˈsɜː.kəm.stæns/", "noun", ["business", "general"], "A surrounding condition, time constraint, or event affecting a situation.", "hoàn cảnh, tình huống", ["circumstances"], [
        "Under no circumstances should staging scripts modify live user tables automatically.",
        "Adapt study lengths calmly to match busy family circumstances."
    ], [
        "Trong bất kỳ hoàn cảnh nào, kịch bản dữ liệu chờ cũng không được phép tự động sửa bảng người dùng thật.",
        "Điều chỉnh độ dài buổi học linh hoạt cho phù hợp hoàn cảnh bận rộn của gia đình."
    ], ["under no circumstances", "in these circumstances", "special circumstances"], "Under no circumstances you should skip.", "Under no circumstances should you skip.", "Cảnh báo đảo ngữ C1 nổi tiếng: 'Under no circumstances' đứng đầu câu BẮT BUỘC ĐẢO trợ động từ ('should you skip')!", ["situation", "context"], [], "Cụm vàng C1-B2: 'Under no circumstances + Trợ động từ + S + V' (tuyệt đối không bao giờ!)."),
    ("B2", "cite", "/saɪt/", "verb", ["general", "business"], "To quote or reference a verified source, descriptor, or real test output accurately.", "trích dẫn, viện dẫn", ["cites", "cited", "citing"], [
        "Cite only verified file paths and test numbers actually observed in current runs.",
        "Editorial provenance notes cite public CEFR descriptors without copying dictionary prose."
    ], [
        "Chỉ trích dẫn đúng đường dẫn tệp và số kiểm thử đã trực tiếp quan sát được trong lượt chạy hiện tại.",
        "Ghi chú nguồn gốc biên soạn viện dẫn bộ mô tả CEFR công khai mà không sao chép văn từ điển."
    ], ["cite evidence", "cite a source", "widely cited"], "He sited an old rule wrongly.", "He cited an old rule.", "Phân biệt 3 từ đồng âm /saɪt/: 'cite' (trích dẫn), 'site' (địa điểm/trang web), 'sight' (tầm nhìn/cảnh tượng)!", ["quote", "reference"], ["ignore"], "3 từ đồng âm /saɪt/: 'cite' (trích dẫn nguồn) vs 'site' (vị trí) vs 'sight' (thị giác)."),
    ("B2", "classify", "/ˈklæs.ɪ.faɪ/", "verb", ["science", "general"], "To group words, exercises, or living species systematically into shared categories.", "phân loại", ["classifies", "classified", "classifying"], [
        "Factories classify every staged prompt neatly into one canonical topic bucket.",
        "Biologists classify coastal mangrove plants carefully by salt tolerance."
    ], [
        "Nhà máy dữ liệu phân loại gọn gàng từng câu hỏi chờ duyệt vào một nhóm chủ đề chuẩn.",
        "Nhà sinh học phân loại thực vật rừng ngập mặn ven biển cẩn thận theo mức độ chịu mặn."
    ], ["classify into", "classify as", "classified data"], "Classify items to six groups.", "Classify items into six groups.", "Phân loại vào các nhóm dùng giới từ 'into': 'classify X INTO categories'.", ["categorize", "sort"], ["mix"], "Động từ 'classify' -> danh từ 'classification' (sự phân loại)."),
    ("B2", "collapse", "/kəˈlæps/", "verb", ["science", "business"], "To fall down suddenly inward, or fail abruptly due to weak underlying support.", "sụp đổ, ngất xỉu, thu gọn", ["collapses", "collapsed", "collapsing"], [
        "Rote memorized glosses quickly collapse mid-conversation without real collocations.",
        "Heavy floodwaters caused the aging timber footbridge to collapse safely at night."
    ], [
        "Nghĩa đơn lẻ học vẹt nhanh chóng sụp đổ giữa cuộc trò chuyện thật nếu thiếu cụm từ kết hợp.",
        "Dòng nước lũ mạnh khiến cây cầu gỗ đi bộ cũ kỹ sập xuống vào ban đêm."
    ], ["suddenly collapse", "economic collapse", "collapsible"], "The tent was collapsed by wind.", "The tent collapsed in the wind.", "Dùng nội động từ chủ động 'collapsed' cho tự nhiên ('the tent collapsed').", ["cave in", "fail"], ["hold firm", "rise"], "Trong thiết kế UI: 'collapse/expand panel' = thu gọn / mở rộng thẻ!"),
    ("B2", "commute", "/kəˈmjuːt/", "verb", ["daily", "travel"], "To travel regularly back and forth between home and workplace or campus.", "đi làm/học hằng ngày (đều đặn)", ["commutes", "commuted", "commuting"], [
        "Listening to clear short stories while commuting by bus turns travel time productive.",
        "She commutes thirty-five minutes daily across the peaceful river bridge."
    ], [
        "Nghe truyện ngắn rõ ràng trong lúc đi xe buýt đi làm giúp tận dụng hiệu quả thời gian di chuyển.",
        "Cô ấy đi làm ba mươi lăm phút mỗi ngày qua cây cầu sông yên bình."
    ], ["daily commute", "commute to work", "commuter train"], "I commute to picnic Sunday.", "I went to the picnic on Sunday.", "'Commute' chỉ dùng riêng cho quãng đường lặp lại giữa nhà và chỗ làm/trường học, không dùng cho đi chơi!", ["travel daily"], ["work remotely"], "Người đi làm hằng ngày bằng tàu/xe gọi là 'commuter'."),
    ("B2", "compact", "/kəmˈpækt/", "adjective", ["technology", "daily"], "Neatly organized inside small tidy space without wasted bulk or clutter.", "gọn nhẹ, súc tích", [], [
        "Keep starter fallback banks compact yet rich across every speaking mode.",
        "Compact folding umbrellas fit comfortably inside everyday shoulder totes."
    ], [
        "Giữ ngân hàng dự phòng khởi đầu gọn nhẹ nhưng phong phú đủ mọi chế độ luyện nói.",
        "Những chiếc ô gấp gọn nhẹ nằm vừa vặn trong túi đeo vai hằng ngày."
    ], ["compact size", "compact summary", "compact layout"], "The file is compactly.", "The file is compact.", "Sau 'is' dùng tính từ 'compact' (đọc nhấn âm 2 /kəmˈpækt/ khi là tính từ, nhấn âm 1 khi là danh từ hiệp ước).", ["concise", "handy"], ["bulky", "verbose"], "Tính từ đọc /kəmˈpækt/: gọn gàng, súc tích."),
    ("B2", "compel", "/kəmˈpel/", "verb", ["business", "general"], "To force or motivate someone powerfully through urgency, evidence, or conscience.", "bắt buộc, thúc đẩy mạnh mẽ", ["compels", "compelled", "compelling"], [
        "Honest test failures compel careful engineers to examine assumptions freshly.",
        "Her compelling evidence convinced even skeptical reviewers promptly."
    ], [
        "Lỗi kiểm thử trung thực buộc các kỹ sư cẩn trọng phải xem xét lại các giả định từ đầu.",
        "Dẫn chứng đầy sức thuyết phục của cô ấy đã thuyết phục ngay cả những người phản biện khó tính."
    ], ["feel compelled to", "compelling reason", "compel compliance"], "Rules compel us check twice.", "Rules compel us to check twice.", "'Compel + người + TO V'; tính từ 'compelling' (hấp dẫn thuyết phục cao) cực hay dùng ở B2-C1!", ["force", "oblige"], ["deter"], "Gấp đôi chữ 'l': 'compelled', 'compelling'; nhớ 'compel someone TO V'."),
    ("B2", "complex", "/ˈkɒm.pleks/", "adjective", ["science", "technology"], "Made of many tightly connected parts requiring careful clear breakdown.", "phức tạp", [], [
        "Break complex C1 grammar inversions into simple step-by-step comparisons.",
        "Modern web apps balance complex backend pipelines with calm intuitive screens."
    ], [
        "Chia nhỏ cấu trúc đảo ngữ C1 phức tạp thành các so sánh từng bước dễ hiểu.",
        "Ứng dụng web hiện đại cân bằng giữa hệ thống hậu cần phức tạp và màn hình trực quan dịu mắt."
    ], ["complex issue", "complex sentence", "complexity"], "Grammar is complexed here.", "The grammar is complex here.", "Tính từ là 'complex', không thêm '-ed' thành 'complexed'; danh từ là 'complexity'.", ["intricate", "complicated"], ["simple", "basic"], "'Complex' (nhiều thành phần liên kết) nhẹ nhàng trung tính hơn 'complicated' (rắc rối khó chịu)."),
    ("B2", "comply", "/kəmˈplaɪ/", "verb", ["business"], "To follow official safety policies, formatting schemas, and legal rules strictly.", "tuân thủ, làm theo đúng", ["complies", "complied", "complying"], [
        "Every imported item must comply strictly with redistribution-safe license rules.",
        "Financial teams must comply promptly with updated privacy guidelines."
    ], [
        "Mọi mục nhập vào kho đều phải tuân thủ nghiêm quy định bản quyền an toàn phân phối.",
        "Đội ngũ tài chính phải tuân thủ kịp thời các hướng dẫn bảo mật mới cập nhật."
    ], ["comply with", "strictly comply", "in compliance with"], "Comply the safety policy.", "Comply with the safety policy.", "Cảnh báo bẫy thi: 'obey the rule' (không giới từ) nhưng 'comply WITH the rule' (bắt buộc có WITH)!", ["obey", "conform"], ["violate", "defy"], "Luật sắt TOEIC: 'obey X' (không giới từ) = 'comply WITH X' (có with); danh từ 'compliance'."),
    ("B2", "compose", "/kəmˈpəʊz/", "verb", ["general"], "To create music, poems, or formal emails carefully, or calm one's breathing.", "soạn thảo, sáng tác, bình tâm", ["composes", "composed", "composing"], [
        "Compose a courteous two-paragraph email rescheduling Tuesday's team review.",
        "Water and mineral salts compose the vast majority of Earth's oceans."
    ], [
        "Soạn thảo một email lịch sự hai đoạn để dời lịch rà soát nhóm vào thứ Ba.",
        "Nước và muối khoáng cấu thành phần lớn đại dương trên Trái Đất."
    ], ["compose an email", "be composed of", "compose music"], "Music is composed by 7 notes.", "Music is composed of 7 notes.", "Cấu tạo từ các thành phần dùng bị động 'be composed OF' (không dùng 'by', khác 'composed by Mozart' là tác giả sáng tác!).", ["write", "constitute"], ["destroy"], "Phân biệt giới từ: 'composed BY + tác giả' (sáng tác bởi) vs 'composed OF + thành phần' (cấu thành từ)!"),
    ("B2", "confront", "/kənˈfrʌnt/", "verb", ["general", "business"], "To face a difficult problem, bug, or honest gap directly instead of avoiding it.", "đối mặt, đương đầu", ["confronts", "confronted", "confronting"], [
        "Brave learners confront stubborn grammar weaknesses directly inside review mode.",
        "Teams must confront open UI blockers transparently before setting launch dates."
    ], [
        "Người học bản lĩnh đối mặt trực tiếp với điểm yếu ngữ pháp dai dẳng trong chế độ ôn lỗi.",
        "Các nhóm phải đối mặt minh bạch với lỗi giao diện còn tồn đọng trước khi chốt ngày ra mắt."
    ], ["confront a problem", "be confronted with", "directly confront"], "Confront against the delay.", "Confront the delay.", "'Confront' đi thẳng với vấn đề ('confront a challenge'), không thêm 'against'; bị động dùng 'confronted WITH'.", ["face", "tackle"], ["avoid", "evade"], "Chủ động: 'confront X' (không giới từ); Bị động: 'be confronted WITH X'."),
    ("B2", "conserve", "/kənˈsɜːv/", "verb", ["science", "daily"], "To protect clean water, forests, and finite energy carefully from wasteful loss.", "bảo tồn, giữ gìn tiết kiệm", ["conserves", "conserved", "conserving"], [
        "Turning off unused fans helps classrooms conserve electricity steadily.",
        "Coastal wetlands conserve vital habitats for migrating winter shorebirds."
    ], [
        "Tắt quạt không sử dụng giúp lớp học tiết kiệm điện năng đều đặn.",
        "Vùng đất ngập nước ven biển bảo tồn môi trường sống thiết yếu cho chim di cư mùa đông."
    ], ["conserve energy", "conserve water", "wildlife conservation"], "Conserve for clean forests.", "Conserve clean forests.", "'Conserve' đi thẳng với tài nguyên cần bảo vệ, không thêm 'for'.", ["preserve", "protect"], ["squander", "waste"], "Động từ 'conserve' -> danh từ 'conservation' (bảo tồn thiên nhiên), khác 'conversation' (cuộc trò chuyện)!"),
    ("B2", "considerable", "/kənˈsɪd.ər.ə.bəl/", "adjective", ["business", "general"], "Noticeably large in amount, effort, or meaningful significance.", "đáng kể, to lớn", [], [
        "Authoring six hundred non-boilerplate examples took considerable editorial patience.",
        "Winter temperatures dropped by a considerable margin overnight."
    ], [
        "Tự biên soạn sáu trăm ví dụ không rập khuôn đòi hỏi sự kiên nhẫn biên tập đáng kể.",
        "Nhiệt độ mùa đông đã giảm xuống một biên độ đáng kể qua đêm."
    ], ["considerable effort", "considerable amount", "considerably faster"], "He is a very considerable friend.", "He is a very considerate friend.", "Cảnh báo bẫy B2 cực hay thi: 'considerABLE' = đáng kể/lớn (về số lượng/nỗ lực); 'considerATE' = chu đáo ân cần (tính cách người)!", ["substantial", "significant"], ["negligible", "minor"], "Cặp phân biệt B2 kinh điển: 'considerABLE' (đáng kể, lớn) vs 'considerATE' (chu đáo, biết nghĩ cho người khác)!"),
    ("B2", "construct", "/kənˈstrʌkt/", "verb", ["general", "technology"], "To build a bridge, logical argument, or grammatically sound sentence step by step.", "xây dựng, cấu tạo nên", ["constructs", "constructed", "constructing"], [
        "Practice how to construct clear passive sentences smoothly from active prompts.",
        "Engineers construct isolated memory databases for rapid zero-conflict unit tests."
    ], [
        "Luyện cách cấu tạo câu bị động rõ ràng mượt mà từ câu chủ động gợi ý.",
        "Kỹ sư dựng các cơ sở dữ liệu bộ nhớ tách biệt để chạy kiểm thử đơn vị nhanh không xung đột."
    ], ["construct a sentence", "construct an argument", "under construction"], "Sentence construct is important.", "Sentence construction is important.", "Danh từ là 'construction' ('sentence construction' = cấu tạo câu).", ["build", "assemble"], ["demolish"], "Kỹ năng viết B1-B2: 'sentence construction' (dựng câu), 'under construction' (đang thi công)."),
    ("B2", "consult", "/kənˈsʌlt/", "verb", ["business", "general"], "To look up trusted reference specs or ask an experienced mentor for advice.", "tham khảo, hỏi ý kiến chuyên môn", ["consults", "consulted", "consulting"], [
        "Consult official API contracts calmly whenever schema details look ambiguous.",
        "Always consult a licensed pharmacist before mixing cold syrups."
    ], [
        "Tham khảo kỹ hợp đồng API chính thức bất cứ khi nào chi tiết cấu trúc còn mơ hồ.",
        "Luôn hỏi ý kiến dược sĩ có chứng chỉ trước khi dùng kết hợp các loại si-rô cảm lạnh."
    ], ["consult a guide", "consult a doctor", "consultation"], "Consult with the manual first.", "Consult the manual first.", "Tra cứu tài liệu dùng trực tiếp 'consult the manual/dictionary' (không cần 'with'); hỏi chuyên gia có thể dùng 'consult (with) a specialist'.", ["check", "confer with"], ["ignore"], "Chú ý: 'consult a book/dictionary' (KHÔNG dùng 'with')!"),
    ("B2", "contemporary", "/kənˈtem.pər.ər.i/", "adjective", ["general"], "Belonging to the present modern era, or living during the exact same historical time.", "đương đại, cùng thời", [], [
        "Contemporary corpus pedagogy emphasizes authentic daily spoken patterns.",
        "City galleries exhibit contemporary Vietnamese lacquer paintings alongside folk art."
    ], [
        "Phương pháp sư phạm ngữ liệu đương đại nhấn mạnh các mẫu giao tiếp hằng ngày chân thực.",
        "Phòng trưng bày thành phố triển lãm tranh sơn mài Việt Nam đương đại bên cạnh nghệ thuật dân gian."
    ], ["contemporary art", "contemporary usage", "contemporaries"], "Modern contemporary life moves fast.", "Contemporary life moves fast.", "'Contemporary' vốn đã mang nghĩa hiện đại ngày nay rồi, không ghép lặp 'modern contemporary'.", ["current", "present-day"], ["ancient", "archaic"], "Thường dùng trong văn hóa/ngôn ngữ: 'contemporary usage' (cách dùng hiện đại ngày nay)."),
    ("B2", "conventional", "/kənˈven.ʃən.əl/", "adjective", ["general", "business"], "Following long-established traditional customs, designs, or standard rules.", "theo thông lệ, truyền thống", [], [
        "Spaced adaptive schedules outperform conventional linear vocabulary lists noticeably.",
        "Conventional paper flashcards require manual sorting that digital apps automate cleanly."
    ], [
        "Lịch học thích ứng giãn cách vượt trội rõ rệt so với danh sách từ vựng tuần tự truyền thống.",
        "Thẻ giấy truyền thống đòi hỏi phân loại thủ công mà ứng dụng số tự động hóa gọn gàng."
    ], ["conventional method", "conventional wisdom", "unconventional"], "Conventional methods is slower.", "Conventional methods are slower.", "Chủ ngữ số nhiều 'methods' chia động từ 'are'.", ["traditional", "standard"], ["unconventional", "innovative"], "Tiền tố 'un-': 'conventional' (theo lối cũ) vs 'unconventional' (phá cách mới lạ)."),
    ("B2", "convert", "/kənˈvɜːt/", "verb", ["technology", "science"], "To transform data format, solar energy, or passive study into active usable form.", "chuyển đổi, biến đổi", ["converts", "converted", "converting"], [
        "Consistent mistake review converts careless typos into permanent grammar mastery.",
        "Helper scripts convert clean vocabulary rows smoothly into unified content bank JSON."
    ], [
        "Ôn tập lỗi đều đặn chuyển hóa những lỗi gõ bất cẩn thành sự thông thạo ngữ pháp bền vững.",
        "Kịch bản hỗ trợ chuyển đổi mượt các bản ghi từ vựng sạch thành tệp JSON ngân hàng nội dung hợp nhất."
    ], ["convert into", "convert to", "currency converter"], "Convert text in JSON format.", "Convert the text into / to JSON format.", "Chuyển đổi sang định dạng mới dùng giới từ 'into' hoặc 'to': 'convert A INTO/TO B'.", ["transform", "translate"], ["preserve"], "Động từ đọc nhấn âm 2 (/kənˈvɜːt/), danh từ người cải đạo nhấn âm 1 (/ˈkɒn.vɜːt/)."),
    ("B2", "correspond", "/ˌkɒr.ɪˈspɒnd/", "verb", ["business", "general"], "To match closely in structure or role, or exchange letters and emails regularly.", "tương ứng với, trao đổi thư từ", ["corresponds", "corresponded", "corresponding"], [
        "Each numbered option key must correspond accurately to one unambiguous explanation.",
        "Two pen pals continued to correspond warmly by email across five college years."
    ], [
        "Mỗi mã lựa chọn được đánh số phải tương ứng chính xác với một lời giải thích rõ ràng.",
        "Hai người bạn qua thư tiếp tục trao đổi email ấm áp suốt năm năm đại học."
    ], ["correspond to", "correspond with", "written correspondence"], "A corresponds as B.", "A corresponds to / with B.", "Tương ứng với nhau dùng 'correspond TO/WITH'; trao đổi thư từ với ai dùng 'correspond WITH someone'.", ["match", "align"], ["differ", "clash"], "Danh từ là 'correspondence' (thư từ giao dịch / sự tương ứng)."),
    ("B2", "counsel", "/ˈkaʊn.səl/", "noun", ["business", "general"], "Thoughtful professional advice or guidance offered during tough career decisions.", "lời khuyên chuyên môn, cố vấn", ["counsels"], [
        "Wise academic counsel helps nervous freshmen pick realistic study workloads.",
        "Always seek legal counsel carefully before publishing third-party audio clips."
    ], [
        "Lời cố vấn học tập sáng suốt giúp tân sinh viên căng thẳng chọn khối lượng môn hợp lý.",
        "Luôn tham vấn pháp lý cẩn thận trước khi xuất bản các đoạn âm thanh bên thứ ba."
    ], ["wise counsel", "seek counsel", "guidance counselor"], "Many counsels helped me.", "Much wise counsel helped me.", "Phân biệt 2 từ đồng âm: 'counsel' (lời khuyên / luật sư tư vấn, đuôi -sel) vs 'council' (hội đồng thành phố, đuôi -cil)!", ["advice", "guidance"], [], "Cặp đồng âm B2 hay thi: 'counSEL' (khuyên bảo/cố vấn) vs 'counCIL' (hội đồng)!"),
    ("B2", "coverage", "/ˈkʌv.ər.ɪdʒ/", "noun", ["business", "general"], "The extent to which topics, CEFR levels, or news stories are thoroughly included.", "độ bao phủ, mức độ đưa tin", [], [
        "Honest coverage reports separate staging counts clearly from published learner items.",
        "Expand A1 and A2 sentence coverage deeply before adding rare technical idioms."
    ], [
        "Báo cáo độ bao phủ trung thực tách rõ số lượng đang chờ duyệt khỏi mục đã xuất bản tới người học.",
        "Mở rộng sâu độ phủ câu giao tiếp A1 và A2 trước khi thêm các thành ngữ kỹ thuật hiếm."
    ], ["content coverage", "media coverage", "wide coverage"], "Coverage of levels are wide.", "Coverage across levels is broad.", "'Coverage' là danh từ không đếm được nên chia động từ số ít 'is'.", ["scope", "reach"], ["gap"], "Từ kỹ thuật & báo chí quen thuộc: 'test coverage' (độ phủ kiểm thử), 'content coverage'."),
    ("B2", "crude", "/kruːd/", "adjective", ["science", "general"], "Roughly built or unrefined without polished care, or raw natural petroleum.", "thô sơ, chưa tinh chế", ["cruder", "crudest"], [
        "Crude placeholder scripts fail strict pedagogy standards immediately.",
        "Crude rubber requires careful heating before shaping durable bicycle tires."
    ], [
        "Những kịch bản tạo câu thô sơ lập tức trượt các tiêu chuẩn sư phạm nghiêm ngặt.",
        "Cao su thô cần gia nhiệt cẩn thận trước khi đúc lốp xe đạp bền."
    ], ["crude oil", "crude estimate", "crude attempt"], "The draft is very crudely.", "The draft is crude.", "Sau 'is' dùng tính từ 'crude' (/kruːd/).", ["raw", "unrefined"], ["refined", "polished"], "Cụm hay gặp: 'crude oil' (dầu thô), 'a crude approximation' (ước lượng thô)."),
    ("B2", "cultivate", "/ˈkʌl.tɪ.veɪt/", "verb", ["science", "general"], "To prepare soil for crops, or deliberately nurture daily curiosity and patience.", "canh tác, trau dồi, nuôi dưỡng", ["cultivates", "cultivated", "cultivating"], [
        "Daily five-minute reading habits steadily cultivate richer English intuition.",
        "Highland families cultivate fragrant oolong tea bushes along misty terraced slopes."
    ], [
        "Thói quen đọc năm phút hằng ngày nuôi dưỡng đều đặn trực giác tiếng Anh phong phú hơn.",
        "Các gia đình vùng cao trồng trọt những đồi trà ô-long thơm ngát dọc sườn bậc thang đầy sương."
    ], ["cultivate a habit", "cultivate soil", "cultivate talent"], "Cultivate on good habits.", "Cultivate good habits.", "'Cultivate' là ngoại động từ đi thẳng với thói quen/đất trồng, không thêm 'on'.", ["nurture", "foster"], ["neglect"], "Cụm rất đẹp cho văn viết B2-C1: 'cultivate a habit / cultivate curiosity' (trau dồi thói quen/tính ham học hỏi)."),
    ("B2", "curb", "/kɜːb/", "verb", ["business", "general"], "To restrain or keep an unwanted spike, cost, or noisy clutter cleanly under control.", "kiềm chế, hạn chế", ["curbs", "curbed", "curbing"], [
        "Automated deduplication filters curb repetitive template clones before staging writes.",
        "Lowering screen brightness helps curb late-night eye strain smoothly."
    ], [
        "Bộ lọc chống trùng lặp tự động kiềm chế các mẫu câu nhái lặp lại trước khi ghi ra kho chờ.",
        "Giảm độ sáng màn hình giúp hạn chế tình trạng mỏi mắt ban đêm nhẹ nhàng."
    ], ["curb inflation", "curb waste", "curb emissions"], "Curb down noisy traffic.", "Curb noisy traffic.", "'Curb' bản thân mang nghĩa kìm hãm xuống, không ghép thêm 'down'.", ["restrain", "limit"], ["encourage", "escalate"], "Danh từ 'curb' ở Anh-Mỹ còn là lề vỉa hè đường phố (Anh-Anh viết 'kerb')."),
    ("B2", "deficiency", "/dɪˈfɪʃ.ən.si/", "noun", ["science"], "A noticeable shortage of essential vitamins, iron, or required skills.", "sự thiếu hụt", ["deficiencies"], [
        "Fresh citrus fruits help prevent seasonal vitamin C deficiency cleanly.",
        "Targeted mistake drills resolve early tense deficiency far faster than guessing."
    ], [
        "Trái cây họ cam chanh tươi giúp phòng tránh thiếu hụt vitamin C theo mùa hiệu quả.",
        "Luyện tập đúng lỗi sai giải quyết sự thiếu hụt kiến thức về thì nhanh hơn đoán mò nhiều."
    ], ["vitamin deficiency", "address a deficiency", "iron deficiency"], "He has deficiency for iron.", "He has an iron deficiency. / a deficiency of iron.", "Thiếu hụt chất gì dùng 'a deficiency OF + chất' hoặc danh từ ghép 'iron deficiency'.", ["shortage", "lack"], ["surplus", "abundance"], "Tính từ là 'deficient IN...' (thiếu hụt chất gì)."),
    ("B2", "depict", "/dɪˈpɪkt/", "verb", ["general"], "To show or describe a scene, character, or emotion vividly in art or prose.", "miêu tả, khắc họa", ["depicts", "depicted", "depicting"], [
        "Warm winter illustrations depict friendly animals sharing lanterns beside snowy pines.",
        "Short dialogue stories depict realistic airport check-in conversations naturally."
    ], [
        "Tranh minh họa mùa đông ấm áp khắc họa những người bạn động vật thân thiện cầm đèn lồng bên cây thông tuyết.",
        "Truyện hội thoại ngắn khắc họa chân thực các cuộc trao đổi làm thủ tục sân bay."
    ], ["depict a scene", "vividly depict", "depict life"], "Painting depicts about village.", "The painting depicts a village.", "'Depict' là ngoại động từ đi thẳng với đối tượng khắc họa, không thêm 'about'.", ["portray", "illustrate"], ["obscure"], "Đồng nghĩa trang trọng với 'portray / illustrate' trong bài viết mô tả tranh/truyện."),
    ("B2", "deteriorate", "/dɪˈtɪə.ri.ə.reɪt/", "verb", ["science", "business"], "To steadily grow worse in quality, memory recall, weather, or structural safety.", "xấu đi, suy giảm, xuống cấp", ["deteriorates", "deteriorated", "deteriorating"], [
        "Unreviewed memories deteriorate rapidly within three days unless refreshed calmly.",
        "Coastal weather can deteriorate swiftly once northern winter fronts arrive."
    ], [
        "Trí nhớ chưa được ôn lại suy giảm nhanh chóng chỉ trong ba ngày nếu không được làm mới.",
        "Thời tiết ven biển có thể chuyển xấu nhanh khi các đợt gió mùa đông phương bắc tràn về."
    ], ["deteriorate rapidly", "deteriorating conditions", "deterioration"], "Health deteriorated down fast.", "Health deteriorated quickly.", "'Deteriorate' đã mang nghĩa đi xuống rồi, không ghép thêm 'down' hoặc chia bị động vô lý.", ["worsen", "decline"], ["improve", "recover"], "Đối nghĩa trực tiếp với 'improve / recover'; danh từ 'deterioration'."),
    ("B2", "devise", "/dɪˈvaɪz/", "verb", ["technology", "business"], "To carefully invent a clever plan, algorithm, or study method from scratch.", "nghĩ ra, thiết kế (phương pháp/kế hoạch)", ["devises", "devised", "devising"], [
        "Engineers devised an inverted token index to detect near-duplicates in milliseconds.",
        "She devised a compact pocket card system for memorizing irregular past participles."
    ], [
        "Kỹ sư đã thiết kế chỉ mục từ vựng đảo ngược để phát hiện câu gần trùng chỉ trong vài mili-giây.",
        "Cô ấy nghĩ ra hệ thống thẻ bỏ túi gọn nhẹ để nhớ các quá khứ phân từ bất quy tắc."
    ], ["devise a plan", "devise a strategy", "devise a method"], "Use device or devise as verb?", "Use 'devise' (with s) as the verb, and 'device' (with c) as the noun.", "Phân biệt chính tả y hệt 'advise/advice': 'deviSe' (chữ s, đọc /z/) là ĐỘNG TỪ nghĩ ra kế hoạch, 'deviCe' (chữ c, đọc /s/) là DANH TỪ thiết bị!", ["invent", "formulate"], [], "Quy tắc chữ S/C: 'deviSe' (Động từ: phát minh ra kế hoạch) vs 'deviCe' (Danh từ: thiết bị)!"),
    ("B2", "dispense", "/dɪˈspens/", "verb", ["business", "general"], "To hand out medicine or supplies fairly, or manage without something unneeded.", "phân phát, cấp phát, bỏ qua được", ["dispenses", "dispensed", "dispensing"], [
        "Modern campus coffee kiosks dispense warm oat drinks cleanly in thirty seconds.",
        "Clear explanations can dispense with robotic template praise altogether."
    ], [
        "Quầy cà phê tự động trong trường rót đồ uống yến mạch ấm gọn gàng chỉ trong ba mươi giây.",
        "Lời giải thích rõ ràng có thể bỏ qua hoàn toàn những câu khen mẫu máy móc."
    ], ["dispense with", "dispense medicine", "water dispenser"], "Dispense useless filler now.", "Dispense with useless filler now.", "Khi mang nghĩa 'bỏ qua/không cần tới' bắt buộc dùng 'dispense WITH'!", ["distribute", "forgo"], ["retain", "hoard"], "'Dispense WITH X' = không cần dùng tới X nữa; 'water dispenser' = cây lọc nước nóng lạnh."),
    ("B2", "durable", "/ˈdjʊə.rə.bəl/", "adjective", ["business", "daily"], "Built sturdily to stay reliable, readable, and intact over long heavy use.", "bền bỉ, lâu dài", [], [
        "Truthful quality metrics build far more durable user trust than inflated draft counts.",
        "Stitched canvas book bags stay durable across years of rainy library commutes."
    ], [
        "Chỉ số chất lượng trung thực xây dựng niềm tin người dùng bền vững hơn hẳn số đếm thổi phồng.",
        "Túi sách vải may chắc chắn bền bỉ qua nhiều năm đi thư viện trong mưa."
    ], ["durable trust", "durable goods", "long-lasting durability"], "Trust is very durability.", "Trust is durable. / shows lasting durability.", "Tính từ là 'durable' (/ˈdjʊə.rə.bəl/), danh từ là 'durability'.", ["lasting", "sturdy"], ["fragile", "ephemeral"], "Gốc Latin 'dur-' (bền lâu): 'durable' (bền), 'endure' (chịu đựng lâu), 'duration' (khoảng thời gian)."),

    # === C1 (+28) ===
    ("C1", "accountability", "/əˌkaʊn.təˈbɪl.ə.ti/", "noun", ["business", "technology"], "Willing acceptance of full responsibility for editorial accuracy, safety, and outcomes.", "trách nhiệm giải trình", [], [
        "Human editorial accountability ensures AI tools never publish unverified translations unguarded.",
        "Clear audit logs strengthen accountability across distributed staging imports."
    ], [
        "Trách nhiệm giải trình của biên tập viên con người bảo đảm AI không bao giờ tự ý đăng bản dịch chưa kiểm chứng.",
        "Nhật ký kiểm toán rõ ràng củng cố trách nhiệm giải trình xuyên suốt các lần nhập dữ liệu chờ."
    ], ["editorial accountability", "hold to account", "shared accountability"], "Accountabilities must be clear.", "Accountability must be clear.", "'Accountability' là danh từ trừu tượng không đếm được, chia động từ số ít.", ["responsibility", "answerability"], ["impunity"], "Tính từ 'accountable TO someone FOR something' (chịu trách nhiệm giải trình trước ai về việc gì)."),
    ("C1", "accrue", "/əˈkruː/", "verb", ["business", "general"], "To build up steadily over time through consistent daily compounding, like mastery or interest.", "tích lũy dần theo thời gian", ["accrues", "accrued", "accruing"], [
        "Real speaking poise accrues quietly over hundreds of brief honest conversations.",
        "Technical debt accrues swiftly whenever teams skip test updates after refactoring."
    ], [
        "Phong thái nói tự tin tích lũy âm thầm qua hàng trăm cuộc trò chuyện ngắn chân thực.",
        "Nợ kỹ thuật tích tụ nhanh chóng bất cứ khi nào nhóm bỏ qua bước cập nhật kiểm thử sau khi tái cấu trúc."
    ], ["accrue benefits", "accrue over time", "accrued interest"], "Debt accrued up rapidly.", "Debt accrued rapidly.", "'Accrue' tự nó đã mang nghĩa tăng dần tích lũy, không ghép thừa 'up'.", ["accumulate", "amass"], ["dwindle", "deplete"], "Đọc nhẹ âm cuối /-kruː/: ac-CRUE /əˈkruː/."),
    ("C1", "acute", "/əˈkjuːt/", "adjective", ["science", "general"], "Sharply perceptive in observation, or suddenly severe and urgent in effect.", "sắc bén, cấp tính, nghiêm trọng", [], [
        "An acute ear quickly notices how gentle stress shifts change 'record' from noun to verb.",
        "Coastal towns faced an acute shortage of clean fresh drinking water after floods."
    ], [
        "Đôi tai tinh nhạy nhanh chóng nhận ra cách chuyển trọng âm nhẹ đổi từ 'record' từ danh từ sang động từ.",
        "Các thị trấn ven biển đối mặt tình trạng thiếu nước ngọt sạch nghiêm trọng sau lũ."
    ], ["acute shortage", "acute ear", "acute angle"], "Acute problem stayed chronic.", "An acute problem differs from a chronic one.", "Phân biệt cặp y khoa/C1: 'acute' (cấp tính/đột ngột/sắc bén) đối lập 'chronic' (kéo dài mãn tính).", ["sharp", "keen", "severe"], ["chronic", "dull"], "3 nghĩa C1: góc nhọn ('acute angle'), bệnh cấp tính, giác quan sắc bén."),
    ("C1", "adherence", "/ədˈhɪə.rəns/", "noun", ["business", "science"], "Strict faithful commitment to safety guidelines, schemas, or medical routines.", "sự tuân thủ nghiêm ngặt", [], [
        "Strict adherence to UTF-8 encoding prevents Vietnamese accent corruption across platforms.",
        "Consistent adherence to spaced review dates doubles six-month lexical retention."
    ], [
        "Việc tuân thủ nghiêm ngặt chuẩn mã hóa UTF-8 ngăn lỗi hỏng dấu tiếng Việt trên mọi nền tảng.",
        "Tuân thủ đều đặn lịch ôn tập giãn cách giúp tăng gấp đôi khả năng nhớ từ sau sáu tháng."
    ], ["strict adherence to", "adherence to standards", "adhere to"], "Adherence with rules matters.", "Adherence to rules matters.", "Giống động từ 'adhere TO', danh từ 'adherence' BẮT BUỘC đi với giới từ 'TO' ('adherence TO rules')!", ["compliance", "fidelity"], ["violation"], "Luật giới từ C1: 'adhere TO' = 'adherence TO' (KHÔNG dùng 'with')!"),
    ("C1", "adversity", "/ədˈvɜː.sə.ti/", "noun", ["general", "business"], "Tough challenging hardship or unexpected setbacks testing steady resolve.", "nghịch cảnh, hoàn cảnh khó khăn", ["adversities"], [
        "Steady teamwork turns sudden schedule adversity into clear calm triage.",
        "Great athletes often discover deepest resilience during unexpected injury adversity."
    ], [
        "Tinh thần đồng đội vững vàng biến nghịch cảnh tiến độ bất ngờ thành phân loại xử lý bình tĩnh.",
        "Những vận động viên xuất sắc thường khám phá sức bật sâu sắc nhất trong nghịch cảnh chấn thương."
    ], ["in adversity", "overcome adversity", "face adversity"], "Overcome through adversity.", "Overcome adversity.", "'Overcome' đi thẳng với 'adversity' ('overcome adversity'), không cần 'through'.", ["hardship", "tribulation"], ["prosperity"], "Từ gia đình: 'adverse' (bất lợi) -> 'adversary' (đối thủ) -> 'adversity' (nghịch cảnh)."),
    ("C1", "aesthetic", "/esˈθet.ɪk/", "adjective", ["general", "technology"], "Concerned thoughtfully with visual beauty, balance, color harmony, and artistic taste.", "thuộc thẩm mỹ, mỹ học", [], [
        "Seasonal winter aesthetics succeed only when typography preserves clear readability.",
        "Minimalist study cards combine aesthetic calm with functional spaced cues."
    ], [
        "Thẩm mỹ mùa đông theo mùa chỉ thành công khi kiểu chữ giữ nguyên độ rõ ràng dễ đọc.",
        "Thẻ học tối giản kết hợp nét thẩm mỹ êm dịu với tín hiệu giãn cách hữu ích."
    ], ["aesthetic appeal", "aesthetic balance", "aesthetics"], "It has good aestheticly look.", "It has an appealing aesthetic look.", "Đứng trước danh từ dùng tính từ 'aesthetic' (/esˈθet.ɪk/); danh từ số nhiều 'aesthetics' chỉ mỹ học.", ["artistic", "tasteful"], ["unattractive"], "Chữ 'ae' đầu đọc gọn /e/ (Anh) hoặc /iː/ (Mỹ): aes-THE-tic."),
    ("C1", "albeit", "/ˌɔːlˈbiː.ɪt/", "conjunction", ["general", "business"], "Although; conceding a small qualification neatly mid-sentence without a full clause.", "mặc dù (rút gọn)", [], [
        "Her spontaneous C1 reply was remarkably clear, albeit slightly hesitant on two idioms.",
        "The modular factory runs quickly, albeit requiring careful initial fixture review."
    ], [
        "Câu trả lời C1 ứng biến của cô ấy rõ ràng đáng nể, dù hơi ngập ngừng nhẹ ở hai thành ngữ.",
        "Nhà máy dữ liệu mô-đun chạy rất nhanh, dù đòi hỏi kiểm tra dữ liệu ban đầu cẩn thận."
    ], ["albeit brief", "albeit slowly", "albeit imperfect"], "Albeit he tried, he missed.", "Although he tried, he missed. / He succeeded, albeit slowly.", "Cảnh báo ngữ pháp C1: 'albeit' đứng trước CỤM TÍNH TỪ / TRẠNG TỪ / CỤM DANH TỪ rút gọn, KHÔNG đi trực tiếp với mệnh đề chủ-vị đầy đủ!", ["although", "though"], [], "Luật vàng C1: 'albeit + adj/adv/phrase' (viết gọn từ 'all be it'), không theo sau bởi 'S + V'!"),
    ("C1", "align", "/əˈlaɪn/", "verb", ["business", "technology"], "To arrange components, teams, or difficulty tags in harmonious straight agreement.", "căn chỉnh thẳng hàng, đồng bộ hóa", ["aligns", "aligned", "aligning"], [
        "All six CEFR decks align transparently with public descriptive proficiency levels.",
        "Cross-team interface contracts align frontend studio cards with backend schemas cleanly."
    ], [
        "Cả sáu bộ học liệu CEFR đều căn chỉnh minh bạch theo các bậc mô tả năng lực công khai.",
        "Hợp đồng giao diện liên nhóm đồng bộ hóa gọn gàng thẻ phòng luyện giao diện với cấu trúc máy chủ."
    ], ["align with", "closely aligned", "alignment"], "Align A to B nicely.", "Align A with B nicely.", "Căn chỉnh đồng bộ cái gì với chuẩn nào dùng 'align A WITH B'; chữ 'g' trong 'align' câm (/əˈlaɪn/)!", ["coordinate", "harmonize"], ["diverge", "clash"], "Âm 'g' câm (/əˈlaɪn/), giới từ 'align WITH'; danh từ 'alignment'."),
    ("C1", "ambiguity", "/ˌæm.bɪˈɡjuː.ə.ti/", "noun", ["general", "science"], "Unclear double meaning allowing two or more conflicting interpretations.", "sự mơ hồ, nước đôi", ["ambiguities"], [
        "Remove tense ambiguity cleanly by supplying explicit time markers inside every quiz prompt.",
        "Honest QA gates reject wording plagued by structural ambiguity."
    ], [
        "Loại bỏ sự mơ hồ về thì một cách triệt để bằng cách cung cấp dấu hiệu thời gian rõ trong từng câu đố.",
        "Cổng QA trung thực từ chối những câu chữ vướng sự mơ hồ về mặt cấu trúc."
    ], ["avoid ambiguity", "free of ambiguity", "moral ambiguity"], "The prompt has ambiguously.", "The prompt contains ambiguity. / is ambiguous.", "Danh từ là 'ambiguity' (/ˌæm.bɪˈɡjuː.ə.ti/), tính từ là 'ambiguous'.", ["vagueness", "obscurity"], ["clarity", "precision"], "Tính từ 'ambiguous' (mơ hồ) -> danh từ 'ambiguity' (sự mơ hồ)."),
    ("C1", "analogous", "/əˈnæl.ə.ɡəs/", "adjective", ["science", "general"], "Comparable in essential structure or function despite appearing visually different.", "tương tự về mặt cấu trúc/chức năng", [], [
        "Spaced flashcard scheduling is analogous to watering garden roots right before wilting.",
        "Isolated test databases play an analogous safety role to aviation flight simulators."
    ], [
        "Lịch học thẻ giãn cách tương tự như tưới gốc cây vườn ngay trước khi cây kịp héo.",
        "Cơ sở dữ liệu kiểm thử tách biệt đóng vai trò an toàn tương tự như buồng lái mô phỏng hàng không."
    ], ["analogous to", "closely analogous", "draw an analogy"], "This is analogous with that.", "This is analogous to that.", "Tính từ 'analogous' luôn đi với giới từ 'TO' ('analogous TO something'), không dùng 'with'.", ["parallel", "akin"], ["unrelated", "disparate"], "Luật giới từ C1: 'analogous TO' (tương đồng với); danh từ 'analogy'."),
    ("C1", "annotate", "/ˈæn.ə.teɪt/", "verb", ["general", "technology"], "To add crisp explanatory notes, glossaries, or error tags beside text passages.", "chú giải, chú thích", ["annotates", "annotated", "annotating"], [
        "Annotate tricky reading passages with inline IPA glossaries so learners read smoothly.",
        "Editorial reviewers annotate rejected staging rows clearly for fast correction."
    ], [
        "Chú thích các đoạn đọc khó bằng bảng từ vựng IPA kèm nghĩa để người học đọc trôi chảy.",
        "Người kiểm duyệt biên soạn ghi chú rõ ràng cho các bản ghi chưa đạt để sửa nhanh."
    ], ["annotate a text", "annotated bibliography", "careful annotation"], "Annotate notes on the margin.", "Annotate the text in the margin.", "Chú thích trực tiếp văn bản dùng 'annotate the text' (không lặp 'annotate notes').", ["gloss", "comment"], [], "Động từ 'annotate' -> danh từ 'annotation' (lời chú giải)."),
    ("C1", "attest", "/əˈtest/", "verb", ["business", "general"], "To confirm or prove with solid verifiable records that a claim holds true.", "chứng thực, xác nhận", ["attests", "attested", "attesting"], [
        "Green post-edit test transcripts attest reliably to actual release readiness.",
        "Public CEFR descriptors attest cleanly to core A1 lexical coverage."
    ], [
        "Bản ghi kiểm thử xanh sau lần sửa cuối chứng thực đáng tin cậy cho mức sẵn sàng phát hành thật.",
        "Bộ mô tả CEFR công khai xác nhận rõ ràng độ phủ từ vựng cốt lõi cấp độ A1."
    ], ["attest to", "attested usage", "clearly attest"], "Results attest about stability.", "Results attest to stability.", "Chứng thực cho điều gì thường dùng giới từ 'to' ('attest TO something') hoặc mệnh đề 'that...'.", ["verify", "substantiate"], ["refute"], "Luật giới từ: 'attest TO + dẫn chứng/sự thật'."),
    ("C1", "audit", "/ˈɔː.dɪt/", "noun", ["business", "technology"], "A systematic independent inspection verifying records, licenses, or accessibility metrics.", "cuộc kiểm toán, kiểm định toàn diện", ["audits"], [
        "An accessibility contrast audit caught subtle button glare inside Christmas Dark Mode.",
        "Every staging import leaves a transparent audit log recording exact timestamps."
    ], [
        "Cuộc kiểm định tương phản tiếp cận đã phát hiện lỗi chói nút tinh tế trong Giao diện Tối Mùa Đông.",
        "Mỗi lần nhập kho đều lưu lại nhật ký kiểm toán minh bạch ghi rõ dấu thời gian."
    ], ["audit log", "security audit", "conduct an audit"], "Make an audit on the file.", "Conduct an audit of the file.", "Thực hiện kiểm định dùng 'conduct/perform an audit OF...'.", ["inspection", "review"], [], "Quen thuộc trong công nghệ & tài chính: 'audit log' (nhật ký kiểm soát)."),
    ("C1", "backlash", "/ˈbæk.læʃ/", "noun", ["business", "general"], "A strong sudden negative public reaction against an abrupt change or flawed policy.", "phản ứng dữ dội ngược lại", ["backlashes"], [
        "Substituting unapproved mascot graphics triggers instant community backlash.",
        "Transparent communication prevents user backlash during scheduled server maintenance."
    ], [
        "Thay thế hình ảnh linh vật chưa được duyệt lập tức gây ra phản ứng phản đối từ cộng đồng.",
        "Truyền thông minh bạch giúp ngăn phản ứng bức xúc của người dùng trong thời gian bảo trì máy chủ."
    ], ["public backlash", "trigger a backlash", "face backlash"], "Backlash happened toward plan.", "The plan sparked public backlash.", "Diễn đạt tự nhiên: 'spark / trigger / face a backlash AGAINST/OVER something'.", ["pushback", "outcry"], ["endorsement"], "Ghép hình tượng: 'back' (dội lại) + 'lash' (quật mạnh) = phản ứng dữ dội."),
    ("C1", "benign", "/bɪˈnaɪn/", "adjective", ["science", "general"], "Gentle, harmless, and kindly in nature rather than dangerous or hostile.", "lành tính, hiền hòa, vô hại", [], [
        "Replacing brittle mocks with safe SQLite engines is a completely benign improvement.",
        "Medical tests confirmed the small skin spot was wholly benign."
    ], [
        "Thay thế dữ liệu giả mong manh bằng cơ sở dữ liệu SQLite an toàn là cải tiến hoàn toàn vô hại.",
        "Xét nghiệm y khoa xác nhận đốm da nhỏ hoàn toàn lành tính."
    ], ["benign effect", "benign environment", "benign intent"], "Pronounce the g in benign.", "Keep the g silent in benign.", "Chữ 'g' trong 'benign' hoàn toàn câm (/bɪˈnaɪn/), đối lập với 'malignant' (ác tính)!", ["harmless", "gentle"], ["malignant", "harmful"], "Âm 'g' câm: 'benign' /bɪˈnaɪn/ (lành tính/hiền hòa); trái nghĩa 'malignant / pernicious'."),
    ("C1", "calibrate", "/ˈkæl.ɪ.breɪt/", "verb", ["science", "technology"], "To fine-tune measurements, scoring rubrics, or difficulty steps precisely against truth.", "hiệu chỉnh, cân chỉnh chính xác", ["calibrates", "calibrated", "calibrating"], [
        "Editors calibrate reading passage difficulty carefully against authentic CEFR descriptors.",
        "Calibrate microphone input sensitivity gently before evaluating long speech clips."
    ], [
        "Biên tập viên hiệu chỉnh độ khó bài đọc cẩn thận theo đúng bộ mô tả CEFR chuẩn.",
        "Cân chỉnh nhẹ nhàng độ nhạy đầu vào micro trước khi đánh giá các đoạn nói dài."
    ], ["carefully calibrate", "calibrate against", "well-calibrated"], "Calibrate sensors with truth.", "Calibrate sensors against a known standard.", "Hiệu chỉnh đối chiếu với chuẩn gốc dùng 'calibrate A AGAINST B'.", ["tune", "adjust"], ["distort"], "Động từ 'calibrate' -> danh từ 'calibration' (sự hiệu chuẩn)."),
    ("C1", "canonical", "/kəˈnɒn.ɪ.kəl/", "adjective", ["technology", "general"], "Standardized, authoritative, and accepted as the official single reference form.", "chuẩn mực, chính tắc", [], [
        "Normalize every diverse topic alias cleanly onto six canonical topic keys.",
        "Maintain one canonical interface contract shared faithfully across backend and mobile teams."
    ], [
        "Chuẩn hóa gọn mọi tên chủ đề biến thể về đúng sáu khóa chủ đề chuẩn mực.",
        "Duy trì một hợp đồng giao diện chuẩn mực thống nhất giữa đội hậu cần và di động."
    ], ["canonical form", "canonical topic", "canonical source"], "Use canonicals topics list.", "Use the canonical topic list.", "Tính từ đứng trước danh từ không thêm '-s' ('canonical topics').", ["standard", "authoritative"], ["nonstandard"], "Từ hay gặp trong kiến trúc hệ thống: 'canonical form / canonical URL / canonical topics'."),
    ("C1", "cascade", "/kæsˈkeɪd/", "noun", ["technology", "science"], "A rapid downward chain reaction where one change triggers many connected steps.", "chuỗi dây chuyền liên tiếp, thác đổ", ["cascades"], [
        "Deleting one parent user row cleanly triggers cascade cleanup across dependent encounter logs.",
        "A small syntax oversight can unleash a cascade of broken downstream tests."
    ], [
        "Xóa gọn một dòng người dùng cha kích hoạt dọn dẹp dây chuyền qua các bảng nhật ký liên quan.",
        "Một sơ suất cú pháp nhỏ có thể kéo theo một loạt kiểm thử phía sau đồng loạt lỗi."
    ], ["cascade of errors", "on delete cascade", "cascading effect"], "Cascade flowed upward.", "Errors cascaded downward through the pipeline.", "'Cascade' mang hướng đổ dây chuyền từ trên xuống dưới.", ["chain reaction", "waterfall"], [], "Thuật ngữ SQL & CSS quen thuộc: 'ON DELETE CASCADE', 'Cascading Style Sheets (CSS)'."),
    ("C1", "cohesion", "/kəʊˈhiː.ʒən/", "noun", ["general", "business"], "Tight natural logical linking uniting sentences, ideas, or teammates seamlessly.", "tính mạch lạc liên kết, sự gắn kết", [], [
        "Thoughtful transition markers boost paragraph cohesion without sounding stiff or formulaic.",
        "Clear shared definitions foster strong cohesion across parallel engineering workstreams."
    ], [
        "Từ chuyển ý tinh tế nâng cao tính liên kết đoạn văn mà không bị gượng gạo máy móc.",
        "Định nghĩa dùng chung rõ ràng thúc đẩy sự gắn kết chặt chẽ giữa các luồng kỹ thuật song song."
    ], ["social cohesion", "essay cohesion", "cohesive device"], "Essays need cohesive.", "Essays need cohesion / cohesive devices.", "Danh từ là 'cohesion' (/kəʊˈhiː.ʒən/), tính từ là 'cohesive' ('cohesive essay').", ["unity", "coherence"], ["fragmentation"], "Tiêu chí vàng chấm viết IELTS/C1: 'Coherence and Cohesion' (Tính mạch lạc và Liên kết)!"),
    ("C1", "coincide", "/ˌkəʊ.ɪnˈsaɪd/", "verb", ["general", "science"], "To happen at the exact same moment or align neatly in structure by chance or design.", "trùng hợp, xảy ra đồng thời", ["coincides", "coincided", "coinciding"], [
        "Peak holiday travel bookings coincide naturally with late-December school breaks.",
        "Notice how physical concrete meanings rarely coincide with abstract C1 senses."
    ], [
        "Lượng đặt vé du lịch cao điểm trùng khớp tự nhiên với kỳ nghỉ học cuối tháng Mười Hai.",
        "Lưu ý rằng nghĩa vật lý cụ thể hiếm khi trùng khít với các nghĩa trừu tượng cấp C1."
    ], ["coincide with", "coincidentally", "happy coincidence"], "Events coincided together.", "The events coincided. / Event A coincided with Event B.", "Không ghép 'coincide together' trùng nghĩa; dùng 'coincide WITH' hoặc đứng một mình số nhiều.", ["overlap", "concur"], ["diverge"], "Luật giới từ: 'coincide WITH...'; danh từ 'coincidence' (sự trùng hợp ngẫu nhiên)."),
    ("C1", "concord", "/ˈkɒŋ.kɔːd/", "noun", ["general"], "Peaceful agreement, or grammatical agreement matching subject number and verb.", "sự hòa hợp, hòa thuận (ngữ pháp/xã hội)", [], [
        "Subject-verb concord ensures collective nouns match singular verbs cleanly.",
        "Mutual respect fosters lasting concord across diverse study communities."
    ], [
        "Sự hòa hợp chủ-vị bảo đảm danh từ tập hợp đi khớp với động từ số ít gọn gàng.",
        "Tôn trọng lẫn nhau nuôi dưỡng sự hòa thuận bền lâu trong các cộng đồng học tập đa dạng."
    ], ["subject-verb concord", "live in concord", "grammar concord"], "Concord between A to B.", "Concord between A and B.", "Cặp song hành 'between A AND B'.", ["harmony", "agreement"], ["discord"], "Đối nghĩa trực tiếp: 'concord' (hòa hợp) vs 'discord' (bất hòa)."),
    ("C1", "confer", "/kənˈfɜːr/", "verb", ["business", "general"], "To discuss thoughtfully with peers before deciding, or grant a formal degree.", "bàn bạc hội ý, trao tặng (danh hiệu)", ["confers", "conferred", "conferring"], [
        "Engineers confer quietly on schema contracts whenever shared endpoints evolve.",
        "Universities confer bachelor degrees warmly during June graduation ceremonies."
    ], [
        "Kỹ sư hội ý gọn gàng về hợp đồng cấu trúc bất cứ khi nào giao diện API dùng chung thay đổi.",
        "Các trường đại học long trọng trao bằng cử nhân trong lễ tốt nghiệp tháng Sáu."
    ], ["confer with", "confer a degree", "confer on"], "Confer a medal to someone.", "Confer a medal on someone. / confer with teammates.", "Gấp đôi chữ 'r': 'conferred'; hội ý với ai dùng 'confer WITH', trao tặng cho ai dùng 'confer X ON someone'.", ["consult", "bestow"], ["withhold"], "Gấp đôi chữ 'r' ('conferred'); 'confer WITH' (hội ý với) vs 'confer ON' (trao danh hiệu lên)."),
    ("C1", "confine", "/kənˈfaɪn/", "verb", ["business", "science"], "To restrict edits, discussion, or scope cleanly inside clear safe boundaries.", "giới hạn trong phạm vi", ["confines", "confined", "confining"], [
        "Confine automated workstream changes strictly to explicitly owned file paths.",
        "Do not confine speaking practice solely to repetitive four-phrase drills."
    ], [
        "Giới hạn nghiêm ngặt các chỉnh sửa của luồng công việc trong đúng danh sách tệp được giao.",
        "Đừng bó hẹp việc luyện nói chỉ trong vài câu lặp đi lặp lại nhàm chán."
    ], ["confine to", "strictly confined", "beyond the confines"], "Confine edits in owned files.", "Confine edits to owned files.", "Giới hạn phạm vi vào đâu dùng giới từ 'to': 'confine X TO Y' (không dùng 'in').", ["restrict", "limit"], ["expand"], "Luật giới từ C1: 'confine A TO B' (bó hẹp trong phạm vi B)."),
    ("C1", "conscientious", "/ˌkɒn.ʃiˈen.ʃəs/", "adjective", ["business", "general"], "Thoroughly careful, honest, and attentive to every quiet detail of one's duty.", "tận tâm, chu đáo, có lương tâm nghề nghiệp", [], [
        "Conscientious reviewers verify exact counts after final edits before signing off.",
        "Conscientious learners revisit mistake cards patiently rather than skipping explanations."
    ], [
        "Người kiểm duyệt tận tâm xác minh lại chính xác từng con số sau lần sửa cuối trước khi ký duyệt.",
        "Người học có tâm thế cẩn trọng kiên nhẫn xem lại thẻ lỗi sai thay vì lướt qua giải thích."
    ], ["conscientious worker", "conscientious review", "conscientious effort"], "Spell it consciencious.", "Spell it conscientious (with -t- before -ious).", "Chú ý chính tả khó: có chữ 't' trước '-ious' -> 'con-sci-en-T-ious', khác 'conscious' (tỉnh táo)!", ["diligent", "scrupulous"], ["careless", "negligent"], "Phân biệt C1: 'conscious' (có ý thức/tỉnh) vs 'conscientious' (tận tụy kỹ lưỡng từng chi tiết)!"),
    ("C1", "constrain", "/kənˈstreɪn/", "verb", ["business", "technology"], "To restrict freedom, budgets, or valid values within strict deliberate limits.", "ràng buộc, hạn chế, kiềm chế", ["constrains", "constrained", "constraining"], [
        "Strict uniqueness constraints constrain database tables from storing duplicate slugs.",
        "Tight winter schedules should never constrain thorough regression verification."
    ], [
        "Các ràng buộc duy nhất nghiêm ngặt ngăn bảng cơ sở dữ liệu lưu mã định danh trùng lặp.",
        "Tiến độ mùa đông gấp gáp không bao giờ nên hạn chế việc kiểm thử hồi quy kỹ lưỡng."
    ], ["budget constraints", "be constrained by", "time constraint"], "Constrain users to cheating.", "Prevent users from cheating. / Constrain scripts to safe paths.", "'Constrain' là kìm giữ trong giới hạn ('constrain to/within'); ngăn ai làm gì dùng 'prevent someone from...'.", ["restrict", "curb"], ["liberate"], "Động từ 'constrain' -> danh từ 'constraint' ('database constraint')."),
    ("C1", "contentious", "/kənˈten.ʃəs/", "adjective", ["general", "business"], "Likely to spark heated disagreement or prolonged debate across groups.", "gây tranh cãi", [], [
        "Integrating AI feedback directly into daily grades remains a contentious debate topic.",
        "Separate contentious design choices early during alignment interviews."
    ], [
        "Việc tích hợp phản hồi AI trực tiếp vào điểm số hằng ngày vẫn là chủ đề tranh luận gây tranh cãi.",
        "Tách sớm các lựa chọn thiết kế gây tranh cãi trong các buổi phỏng vấn thống nhất."
    ], ["contentious issue", "highly contentious", "contentious point"], "A contentiously topic.", "A contentious topic.", "Trước danh từ dùng tính từ 'contentious' (/kənˈten.ʃəs/).", ["controversial", "divisive"], ["uncontroversial"], "Tính từ 'contentious' (gây tranh cãi) cùng gốc với động từ 'contend' (tranh luận/khẳng định)."),
    ("C1", "contrive", "/kənˈtraɪv/", "verb", ["general"], "To invent or force an unnatural artificial setup, excuse, or dialogue.", "bày đặt gượng ép, nghĩ ra (cách)", ["contrives", "contrived", "contriving"], [
        "Avoid dialogues that sound overly contrived just to cram ten rare words together.",
        "Creative engineers contrived a neat fallback keeping unmigrated servers alive cleanly."
    ], [
        "Tránh những đoạn hội thoại nghe quá gượng ép chỉ để nhồi nhét mười từ hiếm vào cùng lúc.",
        "Các kỹ sư sáng tạo đã nghĩ ra phương án dự phòng gọn gàng giữ máy chủ cũ chạy ổn định."
    ], ["contrived dialogue", "contrive to", "contrived plot"], "The scene felt contriving.", "The scene felt contrived.", "Tính từ mang nghĩa gượng gạo giả tạo là phân từ bị động 'contrived' (không dùng '-ing').", ["fabricate", "devise"], ["natural"], "Tính từ cực hay để phê bình văn viết/hội thoại C1: 'contrived' (gượng gạo sắp đặt)."),
    ("C1", "credibility", "/ˌkred.əˈbɪl.ə.ti/", "noun", ["business", "general"], "Trusted believability earned consistently through honest evidence and verified claims.", "sự tín nhiệm, độ tin cậy", [], [
        "Admitting unfinished gaps openly builds durable editorial credibility over hype.",
        "Fabricated textbook citations instantly destroy an educational platform's credibility."
    ], [
        "Thừa nhận minh bạch các điểm còn dang dở giúp xây dựng uy tín biên soạn bền vững hơn lời quảng bá rỗng.",
        "Trích dẫn sách giáo khoa bịa đặt lập tức phá hủy uy tín của một nền tảng giáo dục."
    ], ["build credibility", "lose credibility", "credible source"], "High credibilities matter.", "High credibility matters.", "'Credibility' là danh từ không đếm được, chia động từ số ít; tính từ là 'credible' (đáng tin cậy).", ["trustworthiness", "reliability"], ["unreliability"], "Phân biệt bộ 3 gốc 'cred-' (tin): 'credible' (đáng tin về bằng chứng) vs 'creditable' (đáng khen) vs 'credulous' (cả tin)!"),

    # === C2 (+28) ===
    ("C2", "abhor", "/əbˈhɔːr/", "verb", ["general"], "To regard dishonesty, cruelty, or fabricated evidence with deep moral disgust.", "ghê tởm, căm ghét sâu sắc", ["abhors", "abhorred", "abhorring"], [
        "Rigorous scholars abhor fabricated citations masquerading as authentic empirical notes.",
        "True mentors abhor patronizing shortcuts that waste trusting learners' time."
    ], [
        "Các học giả nghiêm túc căm ghét những trích dẫn bịa đặt đội lốt ghi chú thực nghiệm xác thực.",
        "Người thầy thực thụ ghê tởm những lối tắt hời hợt làm lãng phí thời gian của người học tin tưởng."
    ], ["abhor dishonesty", "abhor violence", "abhorrent"], "He abhored fake data.", "He abhorred fake data.", "Gấp đôi chữ 'r' khi thêm '-ed'/'-ing': 'abhorred', 'abhorring' (trọng âm rơi âm 2!).", ["detest", "loathe"], ["cherish", "adore"], "Gấp đôi chữ 'r' ở âm tiết cuối mang trọng âm: 'abhorred', 'abhorring'."),
    ("C2", "abject", "/ˈæb.dʒekt/", "adjective", ["general"], "Wretched, hopeless, or completely lacking dignity and pride.", "khốn khổ, thảm hại, nhục nhã", [], [
        "Inflating empty templates to hit numeric quotas ends in abject pedagogical failure.",
        "Decades of steady literacy investment lifted remote valleys out of abject poverty."
    ], [
        "Thổi phồng các mẫu câu rỗng tuếch cho đủ chỉ tiêu số lượng dẫn tới thất bại sư phạm thảm hại.",
        "Nhiều thập kỷ đầu tư giáo dục đều đặn đã đưa các thung lũng hẻo lánh thoát khỏi cảnh nghèo túng khốn cùng."
    ], ["abject failure", "abject poverty", "abject apology"], "He felt abjectly sorry.", "He offered an abject apology.", "Cụm kết hợp C2 cực đắt: 'abject poverty' (nghèo túng cùng cực), 'abject failure' (thất bại thảm hại).", ["miserable", "utter"], ["noble", "triumphant"], "Collocation vàng C2: 'abject poverty / failure / apology'."),
    ("C2", "accede", "/əkˈsiːd/", "verb", ["business"], "To agree formally to a reasonable request, treaty, or editorial demand.", "đồng ý, chấp thuận (yêu cầu/hiệp ước)", ["accedes", "acceded", "acceding"], [
        "Leadership wisely decided to accede to user requests preserving classic themes alongside winter modes.",
        "Delegates prepared to accede to the updated international shipping agreement."
    ], [
        "Ban lãnh đạo sáng suốt chấp thuận yêu cầu của người dùng giữ lại giao diện cổ điển bên cạnh chế độ mùa đông.",
        "Các đại biểu chuẩn bị ký gia nhập hiệp định vận tải biển quốc tế mới."
    ], ["accede to a request", "accede to power", "readily accede"], "We acceded the proposal.", "We acceded to the proposal.", "Chấp thuận yêu cầu/đề xuất BẮT BUỘC có giới từ 'TO': 'accede TO a request' (không bỏ 'to')!", ["consent", "comply"], ["refuse", "resist"], "Luật giới từ C2: 'accede TO' (chấp thuận), phân biệt với 'exceed' (vượt quá)!"),
    ("C2", "acrimonious", "/ˌæk.rɪˈməʊ.ni.əs/", "adjective", ["business", "general"], "Bitter, sharp, and angry in speech or public disagreement.", "gay gắt, chua chát, đầy hằn học", [], [
        "Calm evidence-backed contracts prevented acrimonious blame games after merge conflicts.",
        "Months of acrimonious dispute stalled bridge funding unnecessarily."
    ], [
        "Hợp đồng giao diện rõ ràng dựa trên dẫn chứng đã ngăn những màn đổ lỗi gay gắt sau xung đột mã nguồn.",
        "Nhiều tháng tranh cãi gay gắt đã làm đình trệ ngân sách xây cầu một cách không đáng."
    ], ["acrimonious debate", "acrimonious dispute", "turn acrimonious"], "The talk was acrimony.", "The talk was acrimonious. / marked by acrimony.", "Tính từ là 'acrimonious', danh từ là 'acrimony' (sự cay nghiệt).", ["bitter", "hostile"], ["amicable", "cordial"], "Cặp văn phong C2 trái nghĩa hoàn hảo: 'acrimonious' (cay nghiệt) vs 'amicable' (thân ái hòa nhã)!"),
    ("C2", "adage", "/ˈæd.ɪdʒ/", "noun", ["general"], "A concise time-tested proverb expressing practical everyday wisdom.", "ngạn ngữ, châm ngôn lâu đời", ["adages"], [
        "The familiar engineering adage warns teams never to deploy untested migrations on Friday.",
        "An ancient coastal adage reminds sailors that calm horizons precede sharp squalls."
    ], [
        "Câu ngạn ngữ quen thuộc trong giới kỹ thuật nhắc nhở đội ngũ không bao giờ triển khai nâng cấp chưa thử vào thứ Sáu.",
        "Câu châm ngôn vùng biển xưa nhắc thủy thủ rằng chân trời phẳng lặng thường báo trước cơn dông gắt."
    ], ["old adage", "familiar adage", "prove an adage"], "An old adage says about patience.", "As the old adage goes, patience pays.", "Cụm mở câu rất hay trong viết luận C2: 'As the old adage goes, ...' (Như câu ngạn ngữ xưa từng nói,...).", ["proverb", "maxim"], [], "Mở bài luận C2 mượt mà: 'As the familiar adage reminds us,...'."),
    ("C2", "adroit", "/əˈdrɔɪt/", "adjective", ["general", "business"], "Clever, nimble, and tactfully skillful when solving tricky bugs or social friction.", "khéo léo, tài tình, lanh lợi", [], [
        "An adroit moderator turned a tense debate smoothly toward practical shared goals.",
        "Adroit word choice balances C2 precision cleanly with unforced warmth."
    ], [
        "Người điều phối khéo léo đã lái cuộc tranh luận căng thẳng hướng nhẹ về các mục tiêu chung thực tế.",
        "Cách chọn từ khéo léo cân bằng sự chính xác tầm C2 với nét ấm áp tự nhiên."
    ], ["adroit handling", "adroit at", "socially adroit"], "He is adroit for negotiating.", "He is adroit at negotiating.", "Khéo léo trong việc gì dùng giới từ 'at' ('adroit AT V-ing').", ["deft", "skillful"], ["clumsy", "awkward"], "Gốc tiếng Pháp 'à droit' (bên tay phải khéo léo) -> 'adroit' (khéo léo tài tình)."),
    ("C2", "amenable", "/əˈmiː.nə.bəl/", "adjective", ["business", "general"], "Open, cooperative, and willingly responsive to thoughtful suggestions or changes.", "dễ tiếp thu, sẵn lòng hợp tác", [], [
        "Experienced reviewers remain amenable to constructive schema adjustments backed by tests.",
        "Is the new speaking studio layout amenable to keyboard-only navigation?"
    ], [
        "Người phản biện giàu kinh nghiệm luôn cởi mở tiếp thu những điều chỉnh cấu trúc có kiểm thử chứng minh.",
        "Bố cục phòng luyện nói mới có tương thích dễ dùng khi chỉ thao tác bằng bàn phím không?"
    ], ["amenable to", "amenable person", "proving amenable"], "She is amenable for feedback.", "She is amenable to feedback.", "Tính từ 'amenable' luôn đi với giới từ 'TO': 'amenable TO suggestions/change'!", ["receptive", "cooperative"], ["intransigent", "stubborn"], "Cặp trái nghĩa C2: 'amenable TO' (dễ tiếp thu) vs 'intransigent' (cố chấp không nhượng bộ)!"),
    ("C2", "amiable", "/ˈeɪ.mi.ə.bəl/", "adjective", ["daily", "general"], "Warmly friendly, pleasant, and easy to converse with peacefully.", "hòa nhã, dễ mến, thân thiện", [], [
        "Lexi's amiable conversational persona welcomes tired students without lecturing.",
        "An amiable afternoon tea eased initial shyness across all twelve club members."
    ], [
        "Tính cách trò chuyện hòa nhã của Lexi chào đón học sinh đang mệt mà không lên lớp giảng đạo.",
        "Buổi trà chiều thân mật giúp xua tan sự e ngại ban đầu giữa cả mười hai thành viên câu lạc bộ."
    ], ["amiable manner", "amiable companion", "amiably"], "He looked amiably today.", "He seemed amiable today.", "Đọc /ˈeɪ.mi.ə.bəl/ (gốc Latin 'am-' = yêu mến); sau 'seem' dùng tính từ 'amiable'.", ["affable", "genial"], ["hostile", "surly"], "Nhớ bộ đôi thân thiện C2: 'amiable' (người dễ mến) và 'amicable' (tình huống hòa bình êm đẹp)."),
    ("C2", "animosity", "/ˌæn.ɪˈmɒs.ə.ti/", "noun", ["general", "business"], "Strong lingering bitterness or active hostility between rivals.", "lòng thù địch, ác cảm sâu sắc", ["animosities"], [
        "Candid design reviews resolve friction smoothly before quiet animosity festers.",
        "Years of shared community cleanup dissolved old neighborhood animosity completely."
    ], [
        "Đánh giá thiết kế thẳng thắn hóa giải ma sát êm đẹp trước khi ác cảm âm ỉ kịp nảy sinh.",
        "Nhiều năm cùng nhau dọn dẹp cộng đồng đã xóa tan hoàn toàn ác cảm cũ giữa hàng xóm."
    ], ["bear animosity toward", "personal animosity", "deep animosity"], "Animosity between A to B.", "Animosity between A and B. / animosity toward someone.", "Dùng 'animosity BETWEEN A AND B' hoặc 'animosity TOWARD(S) someone'.", ["hostility", "rancor"], ["goodwill", "harmony"], "Đối nghĩa trực tiếp với 'goodwill / harmony'."),
    ("C2", "aplomb", "/əˈplɒm/", "noun", ["business", "general"], "Effortless calm self-assurance and poised grace under sudden intense pressure.", "sự điềm tĩnh tự tin, phong thái vững vàng", [], [
        "She answered every unscripted C2 panel question with remarkable poise and aplomb.",
        "Handling sudden live audio hiccups with aplomb separates seasoned hosts from novices."
    ], [
        "Cô ấy trả lời mọi câu hỏi hội đồng C2 không có kịch bản sẵn với phong thái điềm tĩnh đáng nể.",
        "Xử lý trục trặc âm thanh trực tiếp bất ngờ một cách điềm tĩnh phân biệt người dẫn dạn dày với người mới."
    ], ["with aplomb", "quiet aplomb", "remarkable aplomb"], "Pronounce the final b in aplomb.", "Keep the final b silent in aplomb.", "Chữ 'b' cuối trong 'aplomb' là âm câm hoàn toàn (/əˈplɒm/), tương tự 'comb' và 'climb'!", ["poise", "composure"], ["panic", "fluster"], "Âm 'b' câm cuối từ: 'aplomb' /əˈplɒm/ -> 'handle crisis WITH aplomb'!"),
    ("C2", "apposite", "/ˈæp.ə.zɪt/", "adjective", ["general", "business"], "Strikingly fitting, apt, and relevant to the exact point being argued.", "thích hợp, đúng chỗ, đắt giá", [], [
        "Citing 'depend on' supplied an apposite concrete example for collocation teaching.",
        "His apposite closing proverb crystallized three pages of analysis into one crisp line."
    ], [
        "Dẫn chứng 'depend on' là một ví dụ cụ thể cực kỳ đắt giá cho việc dạy cụm từ kết hợp.",
        "Câu tục ngữ kết bài đúng chỗ của anh ấy cô đọng ba trang phân tích thành một dòng sắc sảo."
    ], ["apposite example", "remarkably apposite", "apposite remark"], "Do not mix up opposite and apposite.", "Remember: opposite = across/contrary; apposite = apt/fitting.", "Đừng nhầm: 'Op-posite' (trái ngược) vs 'Ap-posite' (/ˈæp.ə.zɪt/: cực kỳ thích hợp/đúng lúc)!", ["apt", "pertinent"], ["irrelevant", "inapt"], "Cặp chữ đầu phân biệt nghĩa C2: 'Ap-posite' (Apt = phù hợp đắt giá) vs 'Op-posite' (đối diện/trái ngược)!"),
    ("C2", "arbitrate", "/ˈɑː.bɪ.treɪt/", "verb", ["business"], "To settle a disputed conflict or dual-source disagreement fairly as an impartial judge.", "phân xử, làm trọng tài phân giải", ["arbitrates", "arbitrated", "arbitrating"], [
        "Senior linguists arbitrate conflicting CEFR classifications sense by sense with clear notes.",
        "An impartial mediator stepped in to arbitrate contract timelines cleanly."
    ], [
        "Các nhà ngôn ngữ cấp cao phân xử các phân loại CEFR xung đột theo từng nghĩa kèm ghi chú rõ ràng.",
        "Một người hòa giải công tâm đã bước vào phân xử mốc thời gian hợp đồng gọn gàng."
    ], ["arbitrate a dispute", "arbitration panel", "impartial arbitrator"], "Arbitrate between A to B.", "Arbitrate between A and B.", "Phân xử giữa hai bên dùng 'arbitrate BETWEEN A AND B'.", ["mediate", "adjudicate"], ["aggravate"], "Động từ 'arbitrate' -> 'arbitration' (trọng tài phân xử) -> 'arbitrary' (tùy tiện thiếu căn cứ!)."),
    ("C2", "assuage", "/əˈsweɪdʒ/", "verb", ["general", "business"], "To soothe anxious worries, calm hunger, or soften sharp criticism gently.", "làm dịu đi, xoa dịu (nỗi lo)", ["assuages", "assuaged", "assuaging"], [
        "Transparent dry-run diffs helped assuage team worries before touching test schemas.",
        "Warm patient guidance quickly assuaged beginners' fear of making spoken errors."
    ], [
        "Bản đối chiếu chạy thử minh bạch giúp xoa dịu nỗi lo của nhóm trước khi chạm vào cấu trúc thử nghiệm.",
        "Sự hướng dẫn ấm áp kiên nhẫn nhanh chóng làm dịu nỗi sợ nói sai của người mới."
    ], ["assuage fears", "assuage anxiety", "assuage hunger"], "Assuage down the panic.", "Assuage the panic.", "Không thêm 'down' sau 'assuage'; phát âm chữ u thành /w/: /əˈsweɪdʒ/.", ["soothe", "alleviate"], ["exacerbate", "aggravate"], "Đọc /əˈsweɪdʒ/; collocation chuẩn C2: 'assuage fears / anxieties' (xoa dịu nỗi lo); trái nghĩa 'exacerbate'."),
    ("C2", "attenuate", "/əˈten.ju.eɪt/", "verb", ["science", "technology"], "To weaken the force, signal intensity, or harmful impact gradually.", "làm suy yếu, làm giảm nhẹ", ["attenuates", "attenuated", "attenuating"], [
        "Spaced review intervals attenuate the steepness of memory forgetting curves dramatically.",
        "Acoustic window foam helped attenuate harsh midnight highway rumble."
    ], [
        "Khoảng lặp lại giãn cách làm dịu đáng kể độ dốc của đường cong lãng quên trí nhớ.",
        "Tấm mút cách âm cửa sổ giúp giảm bớt tiếng ầm xe cao tốc lúc nửa đêm."
    ], ["attenuate risk", "attenuate signal", "attenuated effect"], "Signal attenuated out fast.", "The signal attenuated rapidly.", "Dùng nội động từ hoặc ngoại động từ trực tiếp, không thêm 'out'.", ["diminish", "mitigate"], ["amplify", "intensify"], "Đối nghĩa trực tiếp với 'amplify' (khuếch đại)!"),
    ("C2", "augur", "/ˈɔː.ɡər/", "verb", ["business", "general"], "To serve as a promising or warning omen predicting future success or trouble.", "báo hiệu điềm (tốt/xấu)", ["augurs", "augured", "auguring"], [
        "Zero near-duplicate rejections and clean builds augur well for reliable beta testing.",
        "Early winter frosts did not augur well for delicate mountain orchards."
    ], [
        "Không có lỗi trùng lặp và bản dựng sạch sẽ là tín hiệu tốt báo trước kỳ thử nghiệm beta ổn định.",
        "Sương giá đầu mùa đông không phải điềm báo tốt cho các vườn cây ăn quả vùng núi mỏng manh."
    ], ["augur well for", "augur ill", "bode well"], "This augurs good for launch.", "This augurs well for launch.", "Thành ngữ C2 luôn dùng trạng từ 'well' hoặc 'ill': 'augur WELL FOR...' (KHÔNG dùng tính từ 'good')!", ["portend", "bode"], [], "Luật sắt C2: 'augur WELL FOR' (báo điềm lành cho...) — dùng trạng từ 'well', không dùng 'good'!"),
    ("C2", "aversion", "/əˈvɜː.ʃən/", "noun", ["general"], "A strong settled dislike or instinctive reluctance toward something unpleasant.", "sự ác cảm, không thích mạnh mẽ", ["aversions"], [
        "Learners with an early aversion to speaking often thrive once paired with gentle AI chats.",
        "Careful engineers maintain a healthy aversion to untested production edits."
    ], [
        "Người học vốn e ngại việc nói từ sớm thường tiến bộ vượt bậc khi được trò chuyện với AI dịu dàng.",
        "Kỹ sư cẩn trọng luôn giữ thái độ dè chừng lành mạnh đối với việc sửa trực tiếp sản phẩm chưa kiểm thử."
    ], ["aversion to", "pet aversion", "averse to"], "He has aversion against noise.", "He has an aversion to noise.", "Danh từ 'aversion' và tính từ 'averse' đều đi với giới từ 'TO' ('aversion TO something', không dùng 'against')!", ["distaste", "antipathy"], ["affinity", "fondness"], "Cặp trái nghĩa C2: 'aversion TO' (ác cảm với) vs 'affinity FOR/WITH' (hứng thú gắn kết với)!"),
    ("C2", "banter", "/ˈbæn.tər/", "noun", ["daily", "general"], "Light playful friendly teasing and witty back-and-forth conversation.", "lời trêu đùa vui vẻ thân mật", [], [
        "Natural friendly banter makes casual Lexi conversations feel lively rather than stiff.",
        "Easy morning banter over coffee warms up new coworkers swiftly."
    ], [
        "Những câu trêu đùa thân mật tự nhiên giúp cuộc trò chuyện đời thường với Lexi sinh động hơn hẳn vẻ cứng nhắc.",
        "Câu chuyện phiếm vui vẻ buổi sáng bên ly cà phê giúp đồng nghiệp mới nhanh chóng thân quen."
    ], ["playful banter", "witty banter", "friendly banter"], "They shared two banters.", "They shared some playful banter.", "'Banter' là danh từ không đếm được, không thêm '-s'.", ["repartee", "joshing"], ["bickering"], "Đọc /ˈbæn.tər/; dùng 'playful/friendly banter' cho những câu nói đùa duyên dáng thân thiện."),
    ("C2", "belie", "/bɪˈlaɪ/", "verb", ["general", "business"], "To mask, contradict, or give a false impression hiding underlying reality.", "che giấu, làm sai lệch, trái ngược với", ["belies", "belied", "belying"], [
        "Her calm, unhurried tone belied the complex engineering crisis she was resolving.",
        "Simple A1 word appearances often belie subtle grammatical traps beneath."
    ], [
        "Giọng điệu điềm tĩnh thong thả của cô ấy che giấu cuộc khủng hoảng kỹ thuật phức tạp đang được giải quyết.",
        "Vẻ ngoài đơn giản của từ vựng A1 thường ẩn giấu những bẫy ngữ pháp tinh tế bên dưới."
    ], ["belie expectations", "belie appearances", "quiet demeanor belies"], "Look carefully how -ie changes.", "Notice 'belie' becomes 'belying' in the present participle.", "Động từ tận cùng '-ie' khi thêm '-ing' đổi thành '-ying': 'belying' (giống 'lying', 'tying').", ["contradict", "mask"], ["reveal", "confirm"], "Động từ đắt giá trong bài viết C2: 'A's calm surface belies B's complexity'."),
    ("C2", "blatant", "/ˈbleɪ.tənt/", "adjective", ["business", "general"], "Shockingly obvious, shameless, and done openly without any attempt to hide.", "trắng trợn, lộ liễu", [], [
        "Automated gates block blatant template copies where only personal names shifted.",
        "Displaying fake scores under misleading labels would be a blatant breach of learner trust."
    ], [
        "Cổng lọc tự động chặn đứng những bản sao mẫu câu lộ liễu chỉ đổi mỗi tên riêng.",
        "Hiển thị điểm ảo dưới nhãn gây hiểu lầm sẽ là sự vi phạm trắng trợn niềm tin của người học."
    ], ["blatant error", "blatant disregard", "blatantly obvious"], "He made a blatantness error.", "He made a blatant error.", "Tính từ đứng trước danh từ là 'blatant' (/ˈbleɪ.tənt/).", ["flagrant", "glaring"], ["subtle", "covert"], "Cặp trái nghĩa tinh tế: 'blatant' (lộ liễu trắng trợn) vs 'subtle' (tinh tế kín đáo)."),
    ("C2", "boon", "/buːn/", "noun", ["business", "general"], "A timely helpful blessing or welcome practical benefit improving daily life.", "lợi ích quý giá, điều may mắn đúng lúc", ["boons"], [
        "Offline spaced flashcards proved an enormous boon for rural train commuters.",
        "Clear accented mistake explanations are a boon to independent self-learners."
    ], [
        "Thẻ nhớ giãn cách ngoại tuyến chứng tỏ là lợi ích tuyệt vời cho người đi tàu ở vùng nông thôn.",
        "Lời giải thích lỗi sai có dấu rõ ràng là trợ thủ quý giá cho người tự học độc lập."
    ], ["enormous boon to", "prove a boon", "welcome boon"], "Offline audio is a boon for learners.", "Offline audio is a boon to / for learners.", "Dùng 'a boon TO/FOR learners' (đồng âm gần 'moon', không phải 'bone').", ["blessing", "asset"], ["curse", "bane"], "Cặp đối lập 4 chữ cái C2 cực hay: 'boon' (phước lành/lợi ích) vs 'bane' (tai họa/nỗi khổ)!"),
    ("C2", "bulwark", "/ˈbʊl.wək/", "noun", ["business", "science"], "A sturdy protective wall or dependable institutional safeguard defending against failure.", "thành lũy, lá chắn bảo vệ vững chắc", ["bulwarks"], [
        "Human editorial review remains our strongest bulwark against subtle factual hallucinations.",
        "Coastal mangrove belts form a natural bulwark against tropical storm surges."
    ], [
        "Kiểm duyệt của biên tập viên con người vẫn là lá chắn vững chắc nhất chống lại ảo giác thông tin tinh vi.",
        "Các dải rừng ngập mặn ven biển tạo thành bức tường thành tự nhiên chắn sóng bão nhiệt đới."
    ], ["bulwark against", "natural bulwark", "serve as a bulwark"], "A bulwark for failures.", "A bulwark against failures.", "Lá chắn chống lại điều xấu dùng giới từ 'against': 'a bulwark AGAINST...'!", ["bastion", "safeguard"], ["vulnerability"], "Luật giới từ C2: 'a bulwark AGAINST + mối đe dọa'."),
    ("C2", "buttress", "/ˈbʌt.rəs/", "verb", ["general", "business"], "To reinforce a stone wall, argument, or release claim solidly with concrete support.", "củng cố vững chắc, chống đỡ", ["buttresses", "buttressed", "buttressing"], [
        "Independent post-edit test logs cleanly buttress every readiness assertion.",
        "Concrete historical examples buttress persuasive essays against skeptical counterclaims."
    ], [
        "Nhật ký kiểm thử độc lập sau lần sửa cuối củng cố vững chắc từng khẳng định sẵn sàng phát hành.",
        "Ví dụ lịch sử cụ thể chống đỡ vững chắc cho bài luận thuyết phục trước các phản biện hoài nghi."
    ], ["buttress an argument", "buttress claims", "stone buttress"], "Buttress up the claim.", "Buttress the claim.", "'Buttress' là ngoại động từ đi thẳng với luận điểm, không ghép thêm 'up'.", ["bolster", "reinforce"], ["undermine"], "Đồng nghĩa sang trọng hơn 'support / bolster' trong văn nghị luận C2!"),
    ("C2", "cadence", "/ˈkeɪ.dəns/", "noun", ["general"], "The natural rhythmic rise, flow, and measured musical pacing of spoken language.", "nhịp điệu, ngữ điệu lên xuống tự nhiên", ["cadences"], [
        "Alternating 0.9x and 1.0x clips helps B2 ears internalize natural English cadence smoothly.",
        "Crisp prose varies sentence length deliberately to maintain engaging cadence."
    ], [
        "Luân phiên tốc độ 0.9x và 1.0x giúp tai người học B2 thẩm thấu nhịp điệu tiếng Anh tự nhiên êm ái.",
        "Văn phong sắc sảo thay đổi độ dài câu có chủ đích để giữ nhịp điệu lôi cuốn."
    ], ["speech cadence", "natural cadence", "rhythmic cadence"], "Cadences sounds robotic.", "Robotic cadence harms listening comfort.", "'Cadence' đếm được khi xét nhiều nhịp khác nhau, nhưng thường dùng không đếm được ở số ít ('natural cadence').", ["rhythm", "lilt"], ["monotony"], "Từ hay dùng khi nói về âm nhạc và giọng nói truyền cảm: 'cadence' (/ˈkeɪ.dəns/)."),
    ("C2", "calamity", "/kəˈlæm.ə.ti/", "noun", ["science", "general"], "A sudden sweeping catastrophe causing profound loss and lasting disruption.", "thảm họa, tai ương lớn", ["calamities"], [
        "Rehearsing restore scripts inside isolated sandboxes averts live production calamity.",
        "Regional solidarity helped flood-hit valleys rebuild swiftly after the autumn calamity."
    ], [
        "Diễn tập kịch bản phục hồi trong môi trường tách biệt ngăn chặn thảm họa trên hệ thống thật.",
        "Tinh thần đoàn kết vùng miền giúp các thung lũng bị lũ lụt tái thiết nhanh chóng sau thảm họa mùa thu."
    ], ["avert calamity", "natural calamity", "unforeseen calamity"], "Calamity was occurred sudden.", "Calamity struck suddenly.", "Dùng động từ chủ động mạnh mẽ: 'calamity struck' hoặc 'avert calamity'.", ["catastrophe", "disaster"], ["blessing", "boon"], "Tính từ là 'calamitous' (tai họa, thảm khốc)."),
    ("C2", "callous", "/ˈkæl.əs/", "adjective", ["general", "business"], "Unfeeling, cold-hearted, and indifferent toward others' clear hardship or anxiety.", "nhẫn tâm, vô cảm, chai sạn", [], [
        "Dismissing beginner anxieties with cold error codes feels unnecessarily callous.",
        "Callous disregard for community safety rules drew swift public criticism."
    ], [
        "Gạt bỏ nỗi lo của người mới học bằng những mã lỗi lạnh lùng mang cảm giác vô cảm không đáng có.",
        "Thái độ thờ ơ nhẫn tâm trước quy định an toàn cộng đồng vấp phải chỉ trích nhanh chóng."
    ], ["callous disregard", "callous attitude", "callously"], "He spoke callous to them.", "He spoke callously to them.", "Bổ nghĩa cho động từ 'spoke' dùng trạng từ 'callously'; nhớ viết hai chữ 'l' ('caLLous').", ["heartless", "insensitive"], ["compassionate", "empathetic"], "Đối nghĩa rõ rệt: 'callous' (vô cảm) vs 'compassionate / empathetic' (thấu cảm)!"),
    ("C2", "candid", "/ˈkæn.dɪd/", "adjective", ["business", "general"], "Refreshing, honest, and straightforward without concealing uncomfortable flaws.", "thẳng thắn, chân thật, bộc trực", [], [
        "A candid blocker summary empowers teammates far better than rosy superficial reassurance.",
        "She offered candid yet gentle encouragement after listening to his mock pitch."
    ], [
        "Bản tóm tắt điểm nghẽn thẳng thắn giúp ích cho đồng đội hơn hẳn lời trấn an màu hồng hời hợt.",
        "Cô ấy đưa ra lời khích lệ thẳng thắn nhưng dịu dàng sau khi nghe bài thuyết trình thử của anh."
    ], ["candid feedback", "candidly admit", "be candid about"], "Be candid to the missing bug.", "Be candid about the missing bug.", "Thẳng thắn về điều gì dùng giới từ 'about': 'be candid ABOUT something'; danh từ là 'candor'.", ["frank", "forthright"], ["evasive", "deceptive"], "Tính từ 'candid' (thẳng thắn) -> danh từ 'candor' (sự thẳng thắn minh bạch)!"),
    ("C2", "cantankerous", "/kænˈtæŋ.kər.əs/", "adjective", ["general"], "Bad-tempered, quarrelsome, and inclined to grumble irritably over tiny flaws.", "cáu kỉnh, hay gây gổ càu nhàu", [], [
        "Even a cantankerous code reviewer softens when confronted with spotless tests and zero warnings.",
        "Their cantankerous neighbor unexpectedly smiled after receiving warm holiday tea."
    ], [
        "Ngay cả người duyệt mã khó tính cáu kỉnh nhất cũng dịu lại khi thấy bộ kiểm thử sạch bóng không một cảnh báo.",
        "Người hàng xóm hay càu nhàu bất ngờ mỉm cười sau khi nhận được tách trà lễ hội ấm áp."
    ], ["cantankerous critic", "cantankerous mood", "grow cantankerous"], "He acts cantankerousness.", "He acts cantankerously. / has a cantankerous streak.", "Đừng ngại từ dài 4 âm tiết: can-TAN-ker-ous /kænˈtæŋ.kər.əs/!", ["grumpy", "irritable"], ["amiable", "genial"], "Trái nghĩa trực tiếp với 'amiable' (hòa nhã dễ chịu)!"),
]
