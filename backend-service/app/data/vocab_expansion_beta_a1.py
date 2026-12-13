"""Beta A1 priority vocabulary expansion (+270 unique headwords with >=2 bilingual examples).

Every entry is originally authored for LexiLingo with accurate IPA, canonical CEFR A1
alignment, accented Vietnamese meanings, two contextual bilingual examples, collocations,
learner mistake diagnostics, synonyms/antonyms, and Vietnamese memory tips.
"""

from __future__ import annotations

from typing import Union

BetaVocabTuple = tuple[
    str,
    str,
    str,
    str,
    list[str],
    str,
    str,
    list[str],
    list[str],
    list[str],
    list[str],
    str,
    str,
    str,
    list[str],
    list[str],
    str,
]

BETA_VOCAB_A1: list[BetaVocabTuple] = [
    # --- Family, People & Jobs (25) ---
    ("A1", "uncle", "/ˈʌŋ.kəl/", "noun", ["daily"], "The brother of your mother or father, or your aunt's husband.", "chú, bác, cậu, dượng", ["uncles"], [
        "My uncle brings fresh mangoes from his orchard every Sunday.",
        "We visited Uncle Nam's small bookstore near the river."
    ], [
        "Chú tôi mang xoài tươi từ vườn nhà sang mỗi Chủ nhật.",
        "Chúng tôi đã ghé thăm hiệu sách nhỏ của chú Nam gần bờ sông."
    ], ["favorite uncle", "visit my uncle", "kind uncle"], "My uncle he lives in Hue.", "My uncle lives in Hue.", "Không lặp lại đại từ 'he' ngay sau danh từ chủ ngữ 'My uncle'.", ["male relative"], ["aunt"], "Cặp họ hàng nam-nữ cơ bản: 'uncle' (chú/cậu) đi cùng 'aunt' (cô/dì)."),
    ("A1", "cousin", "/ˈkʌz.ən/", "noun", ["daily"], "The son or daughter of your aunt or uncle.", "anh chị em họ", ["cousins"], [
        "My younger cousin loves drawing winter scenes with colored pencils.",
        "Three cousins stayed at our house during the New Year holiday."
    ], [
        "Em họ tôi rất thích vẽ cảnh mùa đông bằng bút chì màu.",
        "Ba người anh em họ đã ở lại nhà chúng tôi trong kỳ nghỉ Tết."
    ], ["first cousin", "younger cousin", "play with cousins"], "She is my cousin sister.", "She is my cousin.", "Trong tiếng Anh chỉ dùng một từ 'cousin' cho cả nam và nữ, không ghép thêm 'brother/sister'.", ["relative"], [], "Tiếng Anh dùng chung 'cousin' cho mọi anh chị em họ dù là trai hay gái."),
    ("A1", "grandmother", "/ˈɡræn.mʌð.ər/", "noun", ["daily"], "The mother of either your father or your mother.", "bà nội, bà ngoại", ["grandmothers"], [
        "My grandmother tells warm childhood stories before we go to sleep.",
        "Every weekend we cook ginger soup with our grandmother."
    ], [
        "Bà tôi kể những câu chuyện tuổi thơ ấm áp trước khi chúng tôi đi ngủ.",
        "Mỗi cuối tuần chúng tôi đều nấu canh gừng cùng bà."
    ], ["loving grandmother", "visit grandmother", "grandmother's kitchen"], "My grandmother bake sweet cakes.", "My grandmother bakes sweet cakes.", "Chủ ngữ ngôi ba số ít 'my grandmother' cần thêm '-s' vào động từ 'bakes'.", ["grandma", "elder"], ["grandchild"], "Chữ 'd' trong 'grandmother' đọc lướt nhẹ thành /ˈɡræn.mʌð.ər/."),
    ("A1", "grandfather", "/ˈɡræn.fɑː.ðər/", "noun", ["daily"], "The father of either your mother or your father.", "ông nội, ông ngoại", ["grandfathers"], [
        "My grandfather waters his bonsai trees at six in the morning.",
        "Grandfather taught me how to play chess on rainy afternoons."
    ], [
        "Ông tôi tưới những chậu cây cảnh lúc sáu giờ sáng.",
        "Ông đã dạy tôi cách chơi cờ vua vào những buổi chiều mưa."
    ], ["kind grandfather", "grandfather clock", "walk with grandfather"], "My grandfather are eighty years old.", "My grandfather is eighty years old.", "Chủ ngữ số ít 'my grandfather' dùng động từ 'is', không dùng 'are'.", ["grandpa", "elder"], ["grandson"], "Ghép 'grand' + 'father' = ông nội/ngoại; gọi thân mật là 'grandpa'."),
    ("A1", "parent", "/ˈpeə.rənt/", "noun", ["daily"], "A mother or father who raises and cares for a child.", "cha hoặc mẹ, phụ huynh", ["parents"], [
        "Parents often attend the school music show in December.",
        "Each parent signed the permission slip before the field trip."
    ], [
        "Phụ huynh thường tham dự buổi biểu diễn âm nhạc của trường vào tháng Mười Hai.",
        "Mỗi phụ huynh đã ký giấy đồng ý trước chuyến đi thực tế."
    ], ["both parents", "working parents", "parent meeting"], "My parent live in Da Nang.", "My parents live in Da Nang.", "Khi nói cả bố và mẹ bắt buộc dùng số nhiều 'parents'.", ["guardian", "mother or father"], ["child"], "Số ít 'parent' chỉ một người (bố hoặc mẹ); số nhiều 'parents' chỉ cả hai bố mẹ."),
    ("A1", "husband", "/ˈhʌz.bənd/", "noun", ["daily"], "The married male partner of a wife.", "người chồng", ["husbands"], [
        "Her husband makes hot jasmine tea before leaving for the office.",
        "They celebrated ten happy years together as husband and wife."
    ], [
        "Chồng cô ấy pha trà nhài nóng trước khi đi làm.",
        "Họ kỷ niệm mười năm hạnh phúc bên nhau như vợ chồng."
    ], ["loving husband", "husband and wife", "new husband"], "Her husband work at a clinic.", "Her husband works at a clinic.", "Chủ ngữ số ít 'her husband' chia động từ thêm '-s': 'works'.", ["spouse", "partner"], ["wife"], "Cụm đôi luôn theo trật tự tự nhiên 'husband and wife'."),
    ("A1", "wife", "/waɪf/", "noun", ["daily"], "The married female partner of a husband.", "người vợ", ["wives"], [
        "His wife teaches biology at a quiet neighborhood high school.",
        "Both wives brought homemade spring rolls to the community dinner."
    ], [
        "Vợ anh ấy dạy môn sinh học tại một trường trung học yên tĩnh gần nhà.",
        "Cả hai người vợ đều mang nem cuốn tự làm tới bữa tối cộng đồng."
    ], ["caring wife", "husband and wife", "meet his wife"], "Many man love their wifes.", "Many men love their wives.", "Số nhiều bất quy tắc của 'wife' đổi '-fe' thành '-ves' thành 'wives'.", ["spouse", "partner"], ["husband"], "Nhớ quy tắc -f/-fe sang số nhiều thành -ves: 'wife' -> 'wives', 'knife' -> 'knives'."),
    ("A1", "son", "/sʌn/", "noun", ["daily"], "A male child considered in relation to his parents.", "con trai", ["sons"], [
        "Their youngest son rides his bicycle to the library every morning.",
        "Parents feel proud when their son helps younger classmates."
    ], [
        "Cậu con trai út của họ đạp xe tới thư viện mỗi sáng.",
        "Cha mẹ tự hào khi con trai giúp đỡ các bạn nhỏ hơn."
    ], ["eldest son", "only son", "father and son"], "They have two son.", "They have two sons.", "Sau số từ 'two' phải chia danh từ số nhiều 'sons'.", ["male child", "boy"], ["daughter"], "Đồng âm hoàn toàn với 'sun' (mặt trời) /sʌn/ nhưng khác chính tả."),
    ("A1", "adult", "/ˈæd.ʌlt/", "noun", ["daily", "general"], "A person who is fully grown and legally no longer a child.", "người trưởng thành, người lớn", ["adults"], [
        "Museum admission costs more for adults than for primary students.",
        "Every adult in the study group prefers practical daily dialogues."
    ], [
        "Giá vé vào bảo tàng cho người lớn cao hơn học sinh tiểu học.",
        "Mọi người lớn trong nhóm học đều thích các đoạn hội thoại hằng ngày thực tế."
    ], ["young adult", "adult ticket", "responsible adult"], "This movie is only for adult.", "This movie is only for adults.", "Nói chung cho nhóm người lớn phải dùng số nhiều 'adults'.", ["grown-up", "mature person"], ["child", "baby"], "Có thể dùng như tính từ ghép 'adult ticket' (vé người lớn)."),
    ("A1", "person", "/ˈpɜː.sən/", "noun", ["general", "daily"], "An individual human being.", "một người, cá nhân", ["people", "persons"], [
        "Only one person knew the quiet shortcut behind the railway bridge.",
        "She is a cheerful person who always greets neighbors warmly."
    ], [
        "Chỉ một người biết lối tắt yên tĩnh phía sau cầu đường sắt.",
        "Cô ấy là người vui vẻ luôn chào hỏi hàng xóm nồng hậu."
    ], ["kind person", "first person", "in person"], "Five person waited outside.", "Five people waited outside.", "Số nhiều thông dụng của 'person' là 'people', không nói 'five persons' trong giao tiếp thường.", ["individual", "human"], [], "1 'person' -> 2+ 'people'; cụm 'in person' = gặp trực tiếp."),
    ("A1", "people", "/ˈpiː.pəl/", "noun", ["daily", "general"], "Men, women, and children considered together as a group.", "mọi người, người dân", [], [
        "Friendly people around the village helped carry heavy rice sacks.",
        "Many people prefer drinking warm water right after waking up."
    ], [
        "Những người dân thân thiện quanh làng đã giúp khuân các bao gạo nặng.",
        "Nhiều người thích uống nước ấm ngay sau khi thức dậy."
    ], ["many people", "local people", "young people"], "People is waiting at the gate.", "People are waiting at the gate.", "'People' luôn là danh từ số nhiều nên phải chia động từ 'are'.", ["citizens", "folks"], ["nobody"], "Cảnh báo bẫy A1: 'people' không thêm '-s' khi mang nghĩa mọi người và luôn chia số nhiều 'are/have'."),
    ("A1", "man", "/mæn/", "noun", ["daily"], "An adult male human being.", "người đàn ông", ["men"], [
        "A tall man holding a folded umbrella waited under the station roof.",
        "Four men carried wooden chairs onto the outdoor stage."
    ], [
        "Một người đàn ông cao cầm chiếc ô gấp đứng đợi dưới mái hiên nhà ga.",
        "Bốn người đàn ông khiêng ghế gỗ lên sân khấu ngoài trời."
    ], ["young man", "old man", "business man"], "Three mans stood near the door.", "Three men stood near the door.", "Số nhiều bất quy tắc của 'man' là 'men', không thêm '-s'.", ["gentleman", "male"], ["woman"], "Cặp số ít -> số nhiều bất quy tắc: 'man' /æ/ -> 'men' /e/."),
    ("A1", "woman", "/ˈwʊm.ən/", "noun", ["daily"], "An adult female human being.", "người phụ nữ", ["women"], [
        "The polite woman behind the bakery counter smiled at every guest.",
        "Several women from our office organized a charity book drive."
    ], [
        "Người phụ nữ lịch sự sau quầy tiệm bánh mỉm cười với từng vị khách.",
        "Một vài phụ nữ trong văn phòng chúng tôi đã tổ chức quyên góp sách từ thiện."
    ], ["young woman", "working woman", "kind woman"], "Two womans asked for directions.", "Two women asked for directions.", "Số nhiều của 'woman' là 'women' và đọc đổi âm đầu thành /ˈwɪm.ɪn/.", ["lady", "female"], ["man"], "Chú ý phát âm: số ít 'woman' /ˈwʊm.ən/, số nhiều 'women' /ˈwɪm.ɪn/."),
    ("A1", "nurse", "/nɜːs/", "noun", ["daily"], "A trained healthcare worker who looks after sick or injured people.", "y tá, điều dưỡng", ["nurses"], [
        "The gentle nurse checked my temperature and brought warm water.",
        "Night nurses walk quietly along the hospital corridor checking charts."
    ], [
        "Cô y tá dịu dàng đo nhiệt độ cho tôi và mang tới nước ấm.",
        "Các điều dưỡng trực đêm bước nhẹ dọc hành lang bệnh viện kiểm tra hồ sơ."
    ], ["school nurse", "head nurse", "hospital nurse"], "She wants becoming a nurse.", "She wants to become a nurse.", "Động từ 'want' đi với 'to + V nguyên mẫu' ('wants to become').", ["caregiver", "medic"], ["patient"], "Đội ngũ bệnh viện căn bản: 'doctor' (bác sĩ) làm việc cùng 'nurse' (y tá)."),
    ("A1", "farmer", "/ˈfɑː.mər/", "noun", ["daily"], "A person who owns or works on a farm growing crops or raising animals.", "nông dân", ["farmers"], [
        "Local farmers harvest sweet green tea leaves early in the morning mist.",
        "Every farmer checks weather updates carefully before planting rice."
    ], [
        "Nông dân địa phương hái lá chè xanh thơm vào sáng sớm có sương.",
        "Mỗi người nông dân đều xem kỹ dự báo thời tiết trước khi cấy lúa."
    ], ["rice farmer", "dairy farmer", "local farmers"], "My uncle is farmer.", "My uncle is a farmer.", "Trước danh từ nghề nghiệp đếm được số ít bắt buộc dùng mạo từ 'a/an'.", ["grower", "planter"], [], "Động từ 'farm' + '-er' = người làm nông ('farmer')."),
    ("A1", "driver", "/ˈdraɪ.vər/", "noun", ["travel", "daily"], "Someone whose job is driving a bus, taxi, train, or delivery truck.", "tài xế, người lái xe", ["drivers"], [
        "The bus driver announced every stop clearly in English and Vietnamese.",
        "Safe drivers slow down immediately when rain makes roads slippery."
    ], [
        "Bác tài xế xe buýt thông báo rõ từng trạm dừng bằng tiếng Anh và tiếng Việt.",
        "Những tài xế an toàn giảm tốc ngay khi trời mưa làm đường trơn."
    ], ["bus driver", "taxi driver", "safe driver"], "Ask to the driver politely.", "Ask the driver politely.", "'Ask' đi trực tiếp với người được hỏi ('ask someone'), không thêm 'to' ở giữa.", ["chauffeur", "motorist"], ["passenger"], "Ghép nghề nghiệp bằng đuôi '-er': 'drive' -> 'driver' (người lái xe)."),
    ("A1", "singer", "/ˈsɪŋ.ər/", "noun", ["daily"], "A musician who performs songs using their voice.", "ca sĩ", ["singers"], [
        "The folk singer wore traditional silk clothes under bright stage lights.",
        "Young singers practiced breath control before the holiday concert."
    ], [
        "Nữ ca sĩ dân ca mặc trang phục lụa truyền thống dưới ánh đèn sân khấu rực rỡ.",
        "Các ca sĩ trẻ luyện kiểm soát hơi thở trước buổi hòa nhạc ngày lễ."
    ], ["pop singer", "famous singer", "lead singer"], "He is a good songer.", "He is a good singer.", "Danh từ chỉ người hát bắt nguồn từ động từ 'sing' -> 'singer', không phải 'songer'.", ["vocalist", "musician"], ["listener"], "Động từ 'sing' (hát) -> 'singer' (ca sĩ), còn 'song' là danh từ bài hát."),
    ("A1", "worker", "/ˈwɜː.kər/", "noun", ["business", "daily"], "A person employed to do physical, office, or service tasks.", "công nhân, người lao động", ["workers"], [
        "Factory workers take a relaxing fifteen-minute tea break at ten.",
        "Office workers often buy iced coffee near the main subway exit."
    ], [
        "Công nhân nhà máy nghỉ uống trà thư giãn mười lăm phút lúc mười giờ.",
        "Nhân viên văn phòng thường mua cà phê đá gần lối ra tàu điện ngầm chính."
    ], ["office worker", "hard worker", "factory worker"], "He is a hardly worker.", "He is a hard worker.", "Tính từ đứng trước 'worker' là 'hard' ('hard worker'), không dùng trạng từ 'hardly' (hầu như không).", ["employee", "staff member"], ["boss"], "Nhớ bẫy nghĩa: 'hard worker' (người chăm chỉ) khác hẳn 'hardly works' (hầu như chẳng làm gì)."),
    ("A1", "classmate", "/ˈklɑːs.meɪt/", "noun", ["general", "daily"], "A student who studies in the same class as you.", "bạn cùng lớp", ["classmates"], [
        "My classmate lent me a spare pen during yesterday's quiz.",
        "Two classmates practiced speaking dialogues outside the library."
    ], [
        "Bạn cùng lớp đã cho tôi mượn cây bút dự phòng trong bài kiểm tra hôm qua.",
        "Hai bạn cùng lớp luyện hội thoại giao tiếp bên ngoài thư viện."
    ], ["friendly classmate", "former classmate", "ask a classmate"], "She is my same class mate.", "She is my classmate.", "Viết liền một từ duy nhất 'classmate', không tách rời thêm chữ 'same'.", ["peer", "schoolmate"], ["teacher"], "Từ ghép với '-mate' chỉ bạn đồng hành: 'classmate' (bạn học), 'roommate' (bạn cùng phòng)."),
    ("A1", "boyfriend", "/ˈbɔɪ.frend/", "noun", ["daily"], "A male romantic partner whom someone is dating.", "bạn trai", ["boyfriends"], [
        "Her boyfriend baked a warm honey cake for her birthday.",
        "She walked along the river park holding hands with her boyfriend."
    ], [
        "Bạn trai cô ấy đã tự nướng một chiếc bánh mật ong ấm cho sinh nhật cô.",
        "Cô ấy dạo bước dọc công viên bờ sông nắm tay cùng bạn trai."
    ], ["new boyfriend", "ex-boyfriend", "meet her boyfriend"], "He is boy friend of Mai.", "He is Mai's boyfriend.", "Viết liền 'boyfriend' và dùng sở hữu cách 'Mai's boyfriend' tự nhiên hơn.", ["partner", "sweetheart"], ["girlfriend"], "Phân biệt rõ: 'a male friend' (bạn là nam bình thường) vs 'boyfriend' (người yêu)."),
    ("A1", "girlfriend", "/ˈɡɜːl.frend/", "noun", ["daily"], "A female romantic partner whom someone is dating.", "bạn gái", ["girlfriends"], [
        "He chose a red wool scarf as a winter gift for his girlfriend.",
        "His girlfriend works nearby as a graphic designer."
    ], [
        "Anh ấy chọn chiếc khăn len đỏ làm quà mùa đông cho bạn gái.",
        "Bạn gái anh ấy làm nghề thiết kế đồ họa ở gần đây."
    ], ["his girlfriend", "loving girlfriend", "call his girlfriend"], "He met girlfriend at cafe.", "He met his girlfriend at the cafe.", "Danh từ đếm được số ít 'girlfriend' cần từ hạn định như 'his' hoặc 'a'.", ["partner", "sweetheart"], ["boyfriend"], "Viết liền một từ 'girlfriend' khi mang nghĩa người yêu."),
    ("A1", "neighbor", "/ˈneɪ.bər/", "noun", ["daily"], "A person living in the house or apartment directly next to yours.", "hàng xóm", ["neighbors"], [
        "Our kind neighbor watered our balcony plants while we traveled.",
        "Neighbors shared fresh fruit across the fence on holiday mornings."
    ], [
        "Người hàng xóm tốt bụng đã tưới cây ban công giúp chúng tôi khi đi du lịch.",
        "Hàng xóm chia nhau trái cây tươi qua hàng rào vào những buổi sáng lễ."
    ], ["next-door neighbor", "friendly neighbor", "good neighbors"], "My neighbor are very noisy.", "My neighbors are very noisy.", "Khi chia động từ số nhiều 'are', chủ ngữ cũng phải ở số nhiều 'neighbors'.", ["resident", "local"], ["stranger"], "Chính tả Anh-Mỹ là 'neighbor', Anh-Anh là 'neighbour'; dùng được cả hai."),
    ("A1", "team", "/tiːm/", "noun", ["business", "daily"], "A group of players or coworkers acting together toward one shared goal.", "đội, nhóm", ["teams"], [
        "Our study team solved all ten grammar puzzles without guessing.",
        "Every team presented its poster clearly at the science fair."
    ], [
        "Nhóm học tập của chúng tôi đã giải đúng cả mười câu đố ngữ pháp mà không cần đoán mò.",
        "Mỗi đội đã trình bày áp phích rõ ràng tại hội chợ khoa học."
    ], ["team member", "study team", "team leader"], "Our team have won today.", "Our team won today.", "Khi nói kết quả hành động quá khứ cụ thể hôm nay, ưu tiên Quá khứ đơn 'won'.", ["group", "crew", "squad"], ["opponent"], "Động từ đi cùng: 'join a team' (gia nhập nhóm), 'work in a team' (làm việc nhóm)."),
    ("A1", "group", "/ɡruːp/", "noun", ["general", "daily"], "Several people or things gathered or organized together.", "nhóm, tập hợp", ["groups"], [
        "A small group of students practiced English speaking outside class.",
        "Sort the new cards into three topic groups for easier review."
    ], [
        "Một nhóm nhỏ học sinh luyện nói tiếng Anh bên ngoài lớp học.",
        "Hãy phân loại các thẻ mới thành ba nhóm chủ đề để ôn tập dễ hơn."
    ], ["study group", "in groups", "age group"], "Work by small groups.", "Work in small groups.", "Làm việc theo nhóm dùng giới từ 'in': 'work in small groups'.", ["cluster", "team", "band"], ["individual"], "Cụm hay dùng trên lớp: 'work in pairs' (theo cặp) và 'work in groups' (theo nhóm)."),
    ("A1", "club", "/klʌb/", "noun", ["daily", "general"], "An organization of members sharing a regular hobby, sport, or study interest.", "câu lạc bộ", ["clubs"], [
        "She joined the Friday English club to practice natural conversation.",
        "Our chess club welcomes complete beginners every Saturday."
    ], [
        "Cô ấy tham gia câu lạc bộ tiếng Anh thứ Sáu để luyện hội thoại tự nhiên.",
        "Câu lạc bộ cờ vua của chúng tôi chào đón người mới hoàn toàn mỗi thứ Bảy."
    ], ["English club", "join a club", "book club"], "I joined in the music club.", "I joined the music club.", "Động từ 'join' khi mang nghĩa gia nhập câu lạc bộ không cần giới từ 'in'.", ["society", "association"], [], "Không nói 'join in a club', chỉ nói thẳng 'join a club'."),

    # --- Days, Months, Time & Frequency (30) ---
    ("A1", "Monday", "/ˈmʌn.deɪ/", "noun", ["daily"], "The first day of the working week after Sunday.", "thứ Hai", ["Mondays"], [
        "New vocabulary courses open every Monday morning at seven.",
        "Let us meet at the library on Monday after math class."
    ], [
        "Các khóa từ vựng mới mở vào mỗi sáng thứ Hai lúc bảy giờ.",
        "Hãy gặp nhau ở thư viện vào thứ Hai sau giờ học toán nhé."
    ], ["on Monday", "Monday morning", "every Monday"], "See you at Monday morning.", "See you on Monday morning.", "Mọi ngày thứ trong tuần (kể cả ghép buổi như Monday morning) luôn dùng giới từ 'on'.", ["start of week"], [], "Chữ 'o' trong 'Monday' phát âm là /ʌ/ giống 'money', không đọc thành 'ôn'."),
    ("A1", "Tuesday", "/ˈtjuːz.deɪ/", "noun", ["daily"], "The second day of the working week between Monday and Wednesday.", "thứ Ba", ["Tuesdays"], [
        "We review irregular verbs together every Tuesday evening.",
        "Her music lesson moved from Tuesday to Thursday afternoon."
    ], [
        "Chúng tôi cùng ôn động từ bất quy tắc mỗi tối thứ Ba.",
        "Buổi học nhạc của cô ấy đã dời từ thứ Ba sang chiều thứ Năm."
    ], ["on Tuesday", "next Tuesday", "Tuesday afternoon"], "We have class in Tuesday.", "We have class on Tuesday.", "Thứ trong tuần dùng giới từ 'on Tuesday', tuyệt đối không dùng 'in'.", ["second weekday"], [], "Phát âm 2 âm tiết rõ: TUES-day /ˈtjuːz.deɪ/."),
    ("A1", "Wednesday", "/ˈwenz.deɪ/", "noun", ["daily"], "The middle weekday falling between Tuesday and Thursday.", "thứ Tư", ["Wednesdays"], [
        "Wednesday mornings are quiet enough for focused reading practice.",
        "He finishes soccer training around five on Wednesdays."
    ], [
        "Những buổi sáng thứ Tư đủ yên tĩnh để tập trung luyện đọc.",
        "Anh ấy kết thúc buổi tập bóng đá khoảng năm giờ vào các ngày thứ Tư."
    ], ["on Wednesday", "Wednesday night", "every Wednesday"], "Spell it as Wensday.", "Spell it as Wednesday.", "Chữ 'd' đầu trong 'Wednesday' là âm câm khi đọc (/ˈwenz.deɪ/) nhưng vẫn phải viết đủ.", ["midweek day"], [], "Mẹo viết đúng: tách 3 phần khi nhớ chính tả 'Wed-nes-day', nhưng đọc gọn thành 'WENZ-day'."),
    ("A1", "Thursday", "/ˈθɜːz.deɪ/", "noun", ["daily"], "The fourth day of the working week right before Friday.", "thứ Năm", ["Thursdays"], [
        "Thursday is our favorite day for role-play speaking games.",
        "Please submit the short essay draft before Thursday noon."
    ], [
        "Thứ Năm là ngày yêu thích của chúng tôi cho các trò chơi nói nhập vai.",
        "Vui lòng nộp bản nháp bài luận ngắn trước trưa thứ Năm."
    ], ["on Thursday", "next Thursday", "Thursday evening"], "The market opens at Thursday.", "The market opens on Thursday.", "Dùng 'on Thursday', không dùng 'at' cho tên ngày.", ["fourth weekday"], [], "Phân biệt âm đầu /θ/ thè nhẹ lưỡi trong 'Thursday' với /t/ trong 'Tuesday'."),
    ("A1", "Saturday", "/ˈsæt.ə.deɪ/", "noun", ["daily"], "The first day of the weekend between Friday and Sunday.", "thứ Bảy", ["Saturdays"], [
        "Many families visit the morning flower market on Saturday.",
        "Saturday afternoons give students extra rest after busy weeks."
    ], [
        "Nhiều gia đình đi chợ hoa buổi sáng vào ngày thứ Bảy.",
        "Chiều thứ Bảy cho học sinh thời gian nghỉ thêm sau tuần bận rộn."
    ], ["on Saturday", "Saturday morning", "weekend Saturday"], "I stay home on saturday.", "I stay home on Saturday.", "Tên các ngày trong tuần luôn phải viết hoa chữ cái đầu: 'Saturday'.", ["weekend day"], [], "Nhớ viết hoa chữ S: 'Saturday'."),
    ("A1", "Sunday", "/ˈsʌn.deɪ/", "noun", ["daily"], "The final day of the weekend between Saturday and Monday.", "Chủ nhật", ["Sundays"], [
        "Grandparents invite the whole family for lunch every Sunday.",
        "City parks fill with runners and cyclists on sunny Sundays."
    ], [
        "Ông bà mời cả gia đình ăn trưa mỗi ngày Chủ nhật.",
        "Các công viên thành phố đông kín người chạy bộ và đạp xe vào Chủ nhật nắng đẹp."
    ], ["on Sunday", "Sunday lunch", "lazy Sunday"], "We play tennis in Sundays.", "We play tennis on Sundays.", "Ngày lặp lại mỗi Chủ nhật dùng 'on Sundays' hoặc 'every Sunday'.", ["weekend day"], [], "Ghép 'Sun' (mặt trời) + 'day' (ngày) = Chủ nhật."),
    ("A1", "January", "/ˈdʒæn.ju.er.i/", "noun", ["daily"], "The first cold or cool month starting each calendar year.", "tháng Một", [], [
        "Schools welcome students back in early January after winter holidays.",
        "January mornings often bring crisp winds across northern towns."
    ], [
        "Trường học đón học sinh trở lại vào đầu tháng Một sau kỳ nghỉ đông.",
        "Những buổi sáng tháng Một thường mang theo gió se lạnh khắp các thị trấn phía Bắc."
    ], ["in January", "early January", "January first"], "My birthday is on January.", "My birthday is in January.", "Trước tên tháng đứng một mình dùng giới từ 'in' ('in January'), chỉ dùng 'on' khi có ngày cụ thể.", ["first month"], ["December"], "Tháng đứng một mình dùng 'in' ('in January'), kèm ngày mới dùng 'on' ('on January 5th')."),
    ("A1", "February", "/ˈfeb.ru.er.i/", "noun", ["daily"], "The shortest second month of the year having twenty-eight or twenty-nine days.", "tháng Hai", [], [
        "Lunar New Year flowers often bloom brightly during February.",
        "February lasts twenty-nine days once every four years."
    ], [
        "Hoa Tết thường nở rực rỡ trong tháng Hai.",
        "Tháng Hai có hai mươi chín ngày cứ bốn năm một lần."
    ], ["in February", "late February", "February weather"], "Remember spelling Febuary.", "Remember spelling February.", "Đừng quên chữ 'r' đầu tiên sau chữ 'b' khi viết 'Feb-ru-ary'.", ["second month"], [], "Tháng ngắn nhất năm: viết đủ 'Feb-ru-ary'."),
    ("A1", "March", "/mɑːtʃ/", "noun", ["daily"], "The third month of the year marking early spring weather.", "tháng Ba", [], [
        "Warm spring sunshine returns across the valley in March.",
        "Youth sports tournaments open during the second week of March."
    ], [
        "Ánh nắng xuân ấm áp quay trở lại khắp thung lũng vào tháng Ba.",
        "Giải thể thao thanh niên khai mạc vào tuần thứ hai của tháng Ba."
    ], ["in March", "mid-March", "March winds"], "Exams begin on March.", "Exams begin in March.", "Dùng giới từ 'in' cho tên tháng đứng một mình: 'in March'.", ["third month"], [], "'March' viết hoa là tháng Ba; viết thường 'march' là động từ diễu hành."),
    ("A1", "April", "/ˈeɪ.prəl/", "noun", ["daily"], "The fourth month of the year often bringing light spring rain.", "tháng Tư", [], [
        "Gentle April showers help young rice fields grow tall and green.",
        "Our school book fair takes place in April every year."
    ], [
        "Những cơn mưa rào nhẹ tháng Tư giúp ruộng lúa non mọc cao xanh mướt.",
        "Hội sách trường chúng tôi diễn ra vào tháng Tư hằng năm."
    ], ["in April", "April showers", "April Fool's Day"], "Flowers bloom at April.", "Flowers bloom in April.", "Không dùng 'at' cho tháng; phải nói 'in April'.", ["fourth month"], [], "Nhấn âm đầu: A-pril /ˈeɪ.prəl/."),
    ("A1", "May", "/meɪ/", "noun", ["daily"], "The fifth month of the year before summer vacation starts.", "tháng Năm", [], [
        "Red phoenix flowers decorate high school yards every May.",
        "Final exams usually finish before the end of May."
    ], [
        "Hoa phượng đỏ trang điểm sân trường trung học mỗi tháng Năm.",
        "Các kỳ thi cuối kỳ thường kết thúc trước cuối tháng Năm."
    ], ["in May", "May flowers", "early May"], "School ends at May.", "School ends in May.", "Dùng giới từ 'in' trước tháng: 'in May'.", ["fifth month"], [], "Tháng ngắn nhất tên chỉ 3 chữ cái: 'May' (viết hoa chữ M)."),
    ("A1", "June", "/dʒuːn/", "noun", ["daily"], "The sixth month of the year when summer break begins.", "tháng Sáu", [], [
        "Children enjoy swimming lessons at the community pool in June.",
        "Summer days grow long and bright throughout June."
    ], [
        "Trẻ em thích học bơi tại bể bơi cộng đồng vào tháng Sáu.",
        "Những ngày hè trở nên dài và rực rỡ suốt tháng Sáu."
    ], ["in June", "June holiday", "warm June"], "We travel on June every year.", "We travel in June every year.", "Trước tháng đứng một mình dùng 'in June'.", ["sixth month"], ["December"], "Tên tháng ngắn gọn 4 chữ: 'June' /dʒuːn/."),
    ("A1", "July", "/dʒuˈlaɪ/", "noun", ["daily"], "The seventh month of the year in the middle of summer.", "tháng Bảy", [], [
        "Coastal beaches attract many holiday visitors during hot July weeks.",
        "Our summer coding camp runs for three weeks in July."
    ], [
        "Các bãi biển thu hút nhiều du khách nghỉ mát trong những tuần tháng Bảy nóng nực.",
        "Trại hè lập trình của chúng tôi kéo dài ba tuần trong tháng Bảy."
    ], ["in July", "July heat", "late July"], "He was born on July.", "He was born in July.", "Sinh vào tháng nào dùng 'born in July', chỉ khi có ngày mới dùng 'on'.", ["seventh month"], ["January"], "Chú ý trọng âm rơi vào âm thứ hai: ju-LY /dʒuˈlaɪ/."),
    ("A1", "August", "/ˈɔː.ɡəst/", "noun", ["daily"], "The eighth month of the year right before autumn begins.", "tháng Tám", [], [
        "Students prepare new notebooks and uniforms in late August.",
        "Fresh green rice snacks appear in village markets around August."
    ], [
        "Học sinh chuẩn bị vở mới và đồng phục vào cuối tháng Tám.",
        "Cốm tươi xuất hiện ở các chợ làng vào khoảng tháng Tám."
    ], ["in August", "late August", "August afternoon"], "Class opens at August.", "Class opens in August.", "Trước tháng dùng 'in': 'in August'.", ["eighth month"], [], "Nhấn âm đầu: AU-gust /ˈɔː.ɡəst/."),
    ("A1", "September", "/sepˈtem.bər/", "noun", ["daily"], "The ninth month of the year when the new academic term opens.", "tháng Chín", [], [
        "Vietnamese schools hold bright opening ceremonies in September.",
        "Cool evening air arrives gradually near late September."
    ], [
        "Trường học Việt Nam tổ chức lễ khai giảng rực rỡ vào tháng Chín.",
        "Không khí mát mẻ buổi tối dần xuất hiện gần cuối tháng Chín."
    ], ["in September", "September fifth", "early September"], "Term starts on September.", "Term starts in September.", "Không kèm ngày thì dùng 'in September', có ngày cụ thể mới dùng 'on September 5th'.", ["ninth month"], [], "4 tháng cuối năm đều kết thúc bằng '-ber': Septem-ber, Octo-ber, Novem-ber, Decem-ber."),
    ("A1", "October", "/ɒkˈtəʊ.bər/", "noun", ["daily"], "The tenth month of the year famous for crisp autumn breezes.", "tháng Mười", [], [
        "Milk flowers fill evening streets with sweet scent every October.",
        "Midterm speaking reviews take place during October."
    ], [
        "Hoa sữa tỏa hương thơm ngào ngạt khắp phố phường buổi tối mỗi tháng Mười.",
        "Các buổi kiểm tra nói giữa kỳ diễn ra trong tháng Mười."
    ], ["in October", "October breeze", "late October"], "October have thirty-one days.", "October has thirty-one days.", "Tên một tháng là chủ ngữ số ít nên chia 'has'.", ["tenth month"], [], "Gốc số 8 cổ 'octo-' gắn với tháng 10 'October'."),
    ("A1", "November", "/nəʊˈvem.bər/", "noun", ["daily"], "The eleventh month of the year honoring teachers and late autumn.", "tháng Mười Một", [], [
        "Students bring fresh flowers to thank teachers in November.",
        "Mountain towns get misty and cool around mid-November."
    ], [
        "Học sinh mang hoa tươi cảm ơn thầy cô vào tháng Mười Một.",
        "Các thị trấn vùng núi trở nên nhiều sương và mát lạnh vào giữa tháng Mười Một."
    ], ["in November", "November rain", "Teacher's Day in November"], "Write November without capital n.", "Write November with a capital N.", "Mọi tên tháng trong tiếng Anh đều viết hoa chữ cái đầu.", ["eleventh month"], [], "Nhấn âm hai: no-VEM-ber."),
    ("A1", "December", "/dɪˈsem.bər/", "noun", ["daily"], "The twelfth and final month of the year bringing winter holidays.", "tháng Mười Hai", [], [
        "Pine trees and warm golden lights brighten shops throughout December.",
        "December nights feel chilly enough for thick sweaters and cocoa."
    ], [
        "Cây thông và ánh đèn vàng ấm làm bừng sáng các cửa hàng suốt tháng Mười Hai.",
        "Những đêm tháng Mười Hai đủ se lạnh để mặc áo len dày và uống ca cao."
    ], ["in December", "December holiday", "late December"], "Christmas is on December.", "Christmas is in December.", "Dùng 'in December' cho tháng, còn 'on December 25th' cho ngày cụ thể.", ["twelfth month"], ["January"], "Tháng cuối cùng của năm: 'December' gắn với lễ Giáng sinh mùa đông."),
    ("A1", "minute", "/ˈmɪn.ɪt/", "noun", ["daily", "general"], "A short unit of time lasting sixty seconds.", "phút", ["minutes"], [
        "Boiling fresh pasta takes roughly nine minutes in salted water.",
        "Please wait five minutes while the audio file finishes loading."
    ], [
        "Luộc mì Ý tươi mất khoảng chín phút trong nước muối.",
        "Vui lòng đợi năm phút trong lúc tệp âm thanh tải xong."
    ], ["five minutes", "wait a minute", "per minute"], "I waited ten minute.", "I waited ten minutes.", "Sau số từ > 1 luôn chia số nhiều 'minutes'.", ["moment", "sixty seconds"], ["hour"], "Đọc nhanh là /ˈmɪn.ɪt/ (phút), khác hẳn tính từ /maɪˈnjuːt/ (bé tí)."),
    ("A1", "second", "/ˈsek.ənd/", "noun", ["daily", "science"], "A very brief unit of time, one sixtieth of a minute.", "giây", ["seconds"], [
        "Think carefully for ten seconds before tapping your final choice.",
        "A runner finished the hundred-meter sprint in twelve seconds."
    ], [
        "Hãy suy nghĩ cẩn thận trong mười giây trước khi chạm vào lựa chọn cuối cùng.",
        "Một vận động viên đã hoàn thành đường chạy trăm mét trong mười hai giây."
    ], ["in a second", "split second", "ten seconds"], "Wait one seconds please.", "Wait one second, please.", "Sau 'one / a' luôn dùng danh từ số ít 'second'.", ["moment", "instant"], ["hour"], "'Second' vừa là đơn vị giây, vừa là số thứ tự 'thứ hai'."),
    ("A1", "yesterday", "/ˈjes.tə.deɪ/", "adverb", ["daily"], "On the calendar day immediately before today.", "hôm qua", [], [
        "She learned twelve new kitchen words yesterday evening.",
        "We visited the science museum together yesterday afternoon."
    ], [
        "Cô ấy đã học mười hai từ mới về nhà bếp vào tối hôm qua.",
        "Chúng tôi đã cùng nhau đi thăm bảo tàng khoa học vào chiều hôm qua."
    ], ["yesterday morning", "day before yesterday", "since yesterday"], "I meet him yesterday.", "I met him yesterday.", "Trạng từ 'yesterday' bắt buộc dùng thì Quá khứ đơn ('met'), không dùng hiện tại.", ["the day before"], ["tomorrow"], "Cặp 3 mốc ngày: 'yesterday' (hôm qua) - 'today' (hôm nay) - 'tomorrow' (ngày mai)."),
    ("A1", "tonight", "/təˈnaɪt/", "adverb", ["daily"], "On or during the evening and night of this present day.", "tối nay", [], [
        "Let us cook warm vegetable soup together tonight.",
        "Are you joining the online speaking room tonight at eight?"
    ], [
        "Tối nay chúng mình cùng nấu món súp rau ấm nhé.",
        "Tối nay lúc tám giờ bạn có tham gia phòng luyện nói trực tuyến không?"
    ], ["tonight's dinner", "free tonight", "later tonight"], "I see you on tonight.", "I will see you tonight.", "Không dùng giới từ 'on/in/at' trước trạng từ thời gian 'tonight'.", ["this evening"], ["last night"], "Từ ghép 'to' + 'night' không dùng giới từ phía trước."),
    ("A1", "now", "/naʊ/", "adverb", ["general", "daily"], "At this exact present moment.", "bây giờ, hiện tại", [], [
        "The green train is arriving at platform two right now.",
        "You can test your pronunciation cleanly using the microphone now."
    ], [
        "Chuyến tàu xanh đang tới sân ga số hai ngay lúc này.",
        "Bây giờ bạn có thể kiểm tra phát âm rõ ràng bằng micro."
    ], ["right now", "from now on", "just now"], "Now he reads a comic book.", "Now he is reading a comic book.", "Diễn đạt hành động đang diễn ra ngay lúc nói với 'now' nên dùng Hiện tại tiếp diễn.", ["presently", "currently"], ["later", "then"], "'right now' = ngay bây giờ; 'just now' = vừa mới nãy."),
    ("A1", "soon", "/suːn/", "adverb", ["general"], "Within a short period of time from this moment.", "sớm, chẳng bao lâu nữa", ["sooner", "soonest"], [
        "Keep practicing daily and your listening speed will improve soon.",
        "Spring flowers will bloom across every park very soon."
    ], [
        "Hãy tiếp tục luyện mỗi ngày và tốc độ nghe của bạn sẽ sớm cải thiện.",
        "Hoa mùa xuân sẽ sớm nở rộ khắp mọi công viên."
    ], ["see you soon", "as soon as", "very soon"], "He arrives soon yesterday.", "He will arrive soon.", "'Soon' hướng về tương lai gần, không đi với mốc quá khứ 'yesterday'.", ["shortly", "presently"], ["late", "never"], "Câu tạm biệt ấm áp: 'See you soon!' (Hẹn sớm gặp lại!)."),
    ("A1", "later", "/ˈleɪ.tər/", "adverb", ["daily"], "At a time after the present moment or after another event.", "sau này, lát nữa", [], [
        "Finish your warm breakfast first, and call your friend later.",
        "Two hours later, bright sunlight cleared away the morning mist."
    ], [
        "Hãy ăn sáng xong trước rồi lát nữa gọi cho bạn của bạn sau.",
        "Hai tiếng sau, ánh nắng rực rỡ đã xua tan lớp sương mù buổi sáng."
    ], ["see you later", "later today", "ten minutes later"], "I call you more later.", "I will call you later.", "'Later' đã là dạng so sánh hơn của 'late', tuyệt đối không ghép thêm 'more'.", ["afterward", "soon"], ["earlier", "now"], "Không bao giờ nói 'more later' — chỉ dùng 'later' hoặc 'much later'."),
    ("A1", "never", "/ˈnev.ər/", "adverb", ["general", "daily"], "Not at any time in the past, present, or future.", "không bao giờ", [], [
        "Polite teammates never interrupt while another person is speaking.",
        "I have never tasted durian ice cream before."
    ], [
        "Đồng đội lịch sự không bao giờ ngắt lời khi người khác đang nói.",
        "Tôi chưa bao giờ nếm thử kem sầu riêng trước đây."
    ], ["never mind", "never again", "almost never"], "He doesn't never drink tea.", "He never drinks tea.", "Không dùng hai phủ định trong một câu chuẩn ('doesn't' + 'never' -> sai; chỉ dùng 'never').", ["not ever", "at no time"], ["always"], "'Never' tự mang nghĩa phủ định nên động từ đi kèm giữ ở thể khẳng định."),
    ("A1", "often", "/ˈɒf.ən/", "adverb", ["daily"], "Happening regularly on many occasions.", "thường xuyên", ["more often", "most often"], [
        "We often read short bilingual stories together before bed.",
        "How often do you review saved mistakes in your notebook?"
    ], [
        "Chúng tôi thường cùng đọc truyện ngắn song ngữ trước khi đi ngủ.",
        "Bạn có thường xuyên ôn lại các lỗi đã lưu trong sổ tay không?"
    ], ["how often", "very often", "quite often"], "She goes often to the gym.", "She often goes to the gym.", "Trạng từ tần suất 'often' đứng trước động từ thường ('often goes'), không đứng sau.", ["frequently", "regularly"], ["seldom", "never"], "Vị trí chuẩn: trước động từ thường ('often study'), sau 'to be' ('am often')."),
    ("A1", "sometimes", "/ˈsʌm.taɪmz/", "adverb", ["daily"], "On some occasions, though not all the time.", "thỉnh thoảng, đôi khi", [], [
        "Sometimes we study vocabulary outdoors under shady park trees.",
        "Even fluent speakers sometimes pause to pick the clearest word."
    ], [
        "Đôi khi chúng tôi học từ vựng ngoài trời dưới tán cây công viên râm mát.",
        "Ngay cả người nói trôi chảy đôi khi cũng dừng lại chọn từ rõ nghĩa nhất."
    ], ["sometimes feel", "sometimes go", "only sometimes"], "Sometime I cook soup.", "Sometimes I cook soup.", "Mang nghĩa 'thỉnh thoảng' bắt buộc phải có chữ '-s' cuối ('sometimes'), còn 'sometime' là lúc nào đó.", ["occasionally", "now and then"], ["always", "never"], "Nhớ chữ '-s' ở cuối: 'sometimes' = thỉnh thoảng."),
    ("A1", "usually", "/ˈjuː.ʒu.ə.li/", "adverb", ["daily"], "In the way that happens in most normal cases.", "thường lệ, thông thường", [], [
        "I usually wake up before six to enjoy quiet morning air.",
        "Morning buses usually reach the city center within twenty minutes."
    ], [
        "Tôi thường thức dậy trước sáu giờ để tận hưởng không khí buổi sáng yên tĩnh.",
        "Xe buýt buổi sáng thường tới trung tâm thành phố trong vòng hai mươi phút."
    ], ["usually do", "as usual", "usually arrive"], "Usually, I am waking at six.", "Usually, I wake up at six.", "Thói quen lặp lại với 'usually' chia thì Hiện tại đơn, không dùng tiếp diễn.", ["normally", "typically"], ["rarely"], "Thang tần suất: always (100%) > usually (80%) > often (60%) > sometimes (40%) > never (0%)."),
    ("A1", "again", "/əˈɡen/", "adverb", ["general"], "One more time after happening previously.", "một lần nữa, lại", [], [
        "Listen to the short sentence again at slower playback speed.",
        "If you miss one spelling card, try again cleanly next round."
    ], [
        "Hãy nghe lại câu ngắn một lần nữa ở tốc độ phát chậm hơn.",
        "Nếu bạn sai một thẻ đánh vần, hãy thử lại ở vòng kế tiếp."
    ], ["try again", "once again", "again and again"], "Repeat again the sentence.", "Repeat the sentence.", "Động từ 'repeat' đã mang nghĩa 'lặp lại lần nữa', không dùng thừa 'repeat again'.", ["once more", "anew"], [], "Tránh lỗi dư từ kinh điển: nói 'say it again' hoặc 'repeat it', không nói 'repeat again'."),

    # --- Numbers, Quantifiers & Connectors (35) ---
    ("A1", "zero", "/ˈzɪə.rəʊ/", "noun", ["general"], "The number symbolizing nothing or empty quantity.", "số không", ["zeros", "zeroes"], [
        "Water freezes into clear ice when temperatures drop to zero degrees.",
        "Our goal is zero spelling errors across all ten quiz cards."
    ], [
        "Nước đóng băng thành đá trong suốt khi nhiệt độ hạ xuống không độ.",
        "Mục tiêu của chúng tôi là không có lỗi chính tả nào trên cả mười thẻ câu hỏi."
    ], ["zero degrees", "below zero", "from zero"], "Temperature is under zero.", "The temperature is below zero.", "Nói nhiệt độ âm dùng 'below zero', không dùng 'under zero'.", ["nil", "nothing"], [], "'below zero' = dưới không độ (âm độ)."),
    ("A1", "hundred", "/ˈhʌn.drəd/", "noun", ["general"], "The number equal to ten times ten (100).", "một trăm", ["hundreds"], [
        "More than one hundred students joined the winter reading challenge.",
        "Hundreds of bright lanterns lit up the quiet river street."
    ], [
        "Hơn một trăm học sinh đã tham gia thử thách đọc sách mùa đông.",
        "Hàng trăm chiếc đèn lồng rực rỡ thắp sáng con phố ven sông yên tĩnh."
    ], ["one hundred", "hundreds of", "per hundred"], "Two hundreds people came.", "Two hundred people came.", "Khi có số đếm cụ thể đứng trước ('two', 'five'), 'hundred' giữ nguyên không thêm '-s'; chỉ 'hundreds of' mới thêm '-s'.", ["century count"], [], "Quy tắc vàng: 'two hundred' (không s) vs 'hundreds of' (có s + of)."),
    ("A1", "thousand", "/ˈθaʊ.zənd/", "noun", ["general"], "The number equal to ten hundreds (1,000).", "một nghìn", ["thousands"], [
        "A dictionary app can store several thousand bilingual example sentences.",
        "Thousands of visitors watch fireworks over the harbor on New Year's Eve."
    ], [
        "Một ứng dụng từ điển có thể lưu hàng nghìn câu ví dụ song ngữ.",
        "Hàng nghìn du khách ngắm pháo hoa trên bến cảng vào đêm giao thừa."
    ], ["one thousand", "thousands of", "ten thousand"], "Five thousands students applied.", "Five thousand students applied.", "Có số đếm xác định phía trước thì không thêm '-s' vào 'thousand'.", ["grand count"], [], "Tương tự 'hundred': 'three thousand' (không s), 'thousands of' (có s)."),
    ("A1", "first", "/fɜːst/", "adjective", ["general"], "Coming before every other person, day, or step in order.", "đầu tiên, thứ nhất", [], [
        "Check the first letter carefully when solving any spelling puzzle.",
        "January is the first month on every wall calendar."
    ], [
        "Hãy kiểm tra kỹ chữ cái đầu tiên khi giải bất kỳ câu đố đánh vần nào.",
        "Tháng Một là tháng đầu tiên trên mọi tờ lịch treo tường."
    ], ["first time", "at first", "first floor"], "This is first time I come.", "This is the first time I have come.", "Trước số thứ tự 'first' hầu như luôn cần mạo từ 'the' ('the first time').", ["initial", "opening"], ["last"], "Phân biệt: 'first' (số thứ tự: thứ nhất) vs 'at first' (ban đầu)."),
    ("A1", "last", "/lɑːst/", "adjective", ["general"], "Coming at the very end after everything else, or the one just before now.", "cuối cùng, vừa qua", [], [
        "Write your full name clearly on the last line of the sheet.",
        "Last weekend our family cooked hotpot together during the storm."
    ], [
        "Hãy viết rõ họ tên đầy đủ của bạn ở dòng cuối cùng của tờ giấy.",
        "Cuối tuần vừa qua gia đình chúng tôi cùng nhau nấu lẩu trong cơn bão."
    ], ["last night", "last week", "at last"], "On last week I read two books.", "Last week I read two books.", "Không dùng giới từ 'on/in' trước cụm 'last week / last year / last night'.", ["final", "closing"], ["first", "next"], "Chú ý: 'at last' = cuối cùng thì (nhẹ nhõm), khác 'lastly' (cuối cùng trong liệt kê)."),
    ("A1", "next", "/nekst/", "adjective", ["general", "daily"], "Coming immediately after the present one in time, space, or order.", "tiếp theo, kế tiếp, tới", [], [
        "Tap the next button only after you finish reading the full explanation.",
        "Next Tuesday our class starts reading short travel emails."
    ], [
        "Chỉ nhấn nút tiếp theo sau khi bạn đã đọc xong phần giải thích chi tiết.",
        "Thứ Ba tới lớp chúng tôi bắt đầu đọc các email du lịch ngắn."
    ], ["next week", "next to", "next round"], "In next month we travel.", "Next month we will travel.", "Không dùng 'in/on' trước 'next month / next week'.", ["following", "upcoming"], ["previous", "last"], "'next to' = ngay bên cạnh (vị trí), 'next week' = tuần tới (thời gian)."),
    ("A1", "many", "/ˈmen.i/", "adjective", ["general"], "A large number of countable people or separate things.", "nhiều (đếm được)", ["more", "most"], [
        "Many beginners worry about pronunciation before trying slow audio mode.",
        "How many new cards did you review this morning?"
    ], [
        "Nhiều người mới học lo lắng về phát âm trước khi thử chế độ nghe chậm.",
        "Sáng nay bạn đã ôn được bao nhiêu thẻ mới?"
    ], ["how many", "many times", "too many"], "Many water is in the glass.", "A lot of water is in the glass.", "Chỉ dùng 'many' trước danh từ ĐẾM ĐƯỢC số nhiều ('many books', không dùng với 'water').", ["numerous", "several"], ["few"], "Cặp đếm được vs không đếm được: 'many' + đếm được số nhiều | 'much' + không đếm được."),
    ("A1", "much", "/mʌtʃ/", "adjective", ["general"], "A large amount of something that cannot be counted individually.", "nhiều (không đếm được)", ["more", "most"], [
        "Do not add too much salt when preparing vegetable noodle soup.",
        "How much time do we have left before the train arrives?"
    ], [
        "Đừng cho quá nhiều muối khi nấu món mì rau củ.",
        "Chúng ta còn lại bao nhiêu thời gian trước khi tàu tới?"
    ], ["how much", "too much", "very much"], "There are much apples here.", "There are many apples here.", "'Much' không đi với danh từ đếm được số nhiều như 'apples'.", ["a great deal"], ["little"], "Hỏi giá tiền và lượng không đếm được luôn dùng 'How much...?'. "),
    ("A1", "some", "/sʌm/", "adjective", ["general"], "An unspecified moderate number or quantity of items.", "một vài, một ít", [], [
        "Put some fresh lemon slices into a tall glass of cool water.",
        "Some students prefer studying flashcards before breakfast."
    ], [
        "Hãy cho vài lát chanh tươi vào một ly nước mát cao.",
        "Một số học sinh thích học thẻ từ trước bữa sáng."
    ], ["some time", "some water", "some people"], "I don't have some coins.", "I don't have any coins.", "Trong câu phủ định và câu hỏi thông thường, thay 'some' bằng 'any'.", ["a few", "a little"], ["none", "any"], "Mẹo cơ bản: Câu khẳng định & lời mời ('Would you like some tea?') dùng 'some'; phủ định dùng 'any'."),
    ("A1", "other", "/ˈʌð.ər/", "adjective", ["general"], "Different from the person or item already mentioned.", "khác, những cái khác", ["others"], [
        "Cross carefully to the other side of the quiet village street.",
        "Keep these cards here and place the other cards inside the folder."
    ], [
        "Hãy băng cẩn thận sang phía bên kia của con đường làng yên tĩnh.",
        "Giữ các thẻ này ở đây và đặt những thẻ khác vào trong bìa hồ sơ."
    ], ["other people", "the other side", "each other"], "I have two others books.", "I have two other books.", "Tính từ 'other' đứng trước danh từ KHÔNG BAO GIỜ thêm '-s' ('other books', không phải 'others books').", ["additional", "alternative"], ["same"], "Phân biệt: 'other + Danh từ' (không s) vs 'others' đứng một mình thay thế danh từ số nhiều."),
    ("A1", "another", "/əˈnʌð.ər/", "adjective", ["general"], "One additional item or person of the same kind.", "một cái khác nữa", [], [
        "Would you like another cup of warm ginger tea?",
        "After finishing round one, tap Next Round for another fresh quiz."
    ], [
        "Bạn có muốn thêm một tách trà gừng ấm nữa không?",
        "Sau khi hoàn thành vòng một, chạm Vòng Tiếp Theo để làm một lượt câu đố mới nữa."
    ], ["another day", "one another", "another chance"], "Give me another pens.", "Give me another pen.", "'Another' là 'an + other', nên theo sau chỉ đi với danh từ đếm được SỐ ÍT.", ["one more", "an extra"], ["same"], "Mẹo 1 giây: 'an-other' chứa chữ 'an' (= 1) nên luôn đi với danh từ số ít."),
    ("A1", "very", "/ˈver.i/", "adverb", ["general"], "Used before adjectives or adverbs to emphasize high degree.", "rất, lắm", [], [
        "Warm herbal tea tastes very soothing on rainy evenings.",
        "Thank you very much for checking my English email draft."
    ], [
        "Trà thảo mộc ấm có vị rất dịu êm vào những buổi tối mưa.",
        "Cảm ơn bạn rất nhiều vì đã kiểm tra bản nháp email tiếng Anh giúp tôi."
    ], ["very good", "very much", "very quickly"], "I very like winter snow.", "I like winter snow very much.", "Không đặt 'very' trực tiếp trước động từ thường ('like'); phải đặt 'very much' ở cuối câu.", ["extremely", "really"], ["slightly"], "Tuyệt đối nhớ: 'very + tính từ/trạng từ' (very happy), nhưng động từ phải dùng 'like ... very much'."),
    ("A1", "really", "/ˈrɪə.li/", "adverb", ["general", "daily"], "In actual truth, or to a strong noticeable degree.", "thực sự, rất", [], [
        "Consistent ten-minute study sessions really boost memory over one month.",
        "I really enjoyed listening to that calm acoustic song."
    ], [
        "Các buổi học đều đặn mười phút thực sự tăng cường trí nhớ trong một tháng.",
        "Tôi thực sự thích nghe bản nhạc acoustic êm dịu đó."
    ], ["really enjoy", "not really", "really helpful"], "This soup is real delicious.", "This soup is really delicious.", "Bổ nghĩa cho tính từ 'delicious' cần trạng từ 'really', không dùng tính từ 'real'.", ["truly", "genuinely"], ["barely"], "Khác với 'very', 'really' có thể đứng trước CẢ tính từ ('really good') lẫn động từ ('really like')."),
    ("A1", "also", "/ˈɔːl.səʊ/", "adverb", ["general"], "In addition to what was just mentioned.", "cũng, ngoài ra", [], [
        "The card shows IPA symbols and also plays clear native audio.",
        "She plays badminton well and is also a strong chess player."
    ], [
        "Thẻ hiển thị ký hiệu IPA và cũng phát âm thanh chuẩn rõ ràng.",
        "Cô ấy chơi cầu lông giỏi và cũng là một kỳ thủ cờ vua cừ khôi."
    ], ["not only... also", "also available", "can also"], "I like coffee and tea also.", "I like coffee and also tea.", "'Also' thường đặt trước động từ thường hoặc sau 'to be', còn cuối câu hay dùng 'too / as well'.", ["too", "as well"], [], "Vị trí tự nhiên: 'also' đứng giữa câu, 'too' đứng cuối câu."),
    ("A1", "because", "/bɪˈkɒz/", "conjunction", ["general"], "Used to introduce the reason or cause for an action.", "bởi vì", [], [
        "We stayed indoors because freezing rain started falling heavily.",
        "Reading aloud helps because your ears hear your own rhythm clearly."
    ], [
        "Chúng tôi ở trong nhà vì trời bắt đầu đổ mưa lạnh rất to.",
        "Đọc thành tiếng rất hữu ích vì tai bạn nghe rõ nhịp điệu của chính mình."
    ], ["because of", "just because", "only because"], "Because it rained, so we stayed.", "Because it rained, we stayed.", "Trong tiếng Anh, không bao giờ dùng đồng thời cả 'Because' và 'so' trong cùng một câu!", ["since", "as"], [], "Lỗi kinh điển của người Việt: đã có 'Because' ở đầu thì bỏ 'so' ở vế sau."),
    ("A1", "before", "/bɪˈfɔːr/", "preposition", ["general", "daily"], "Earlier in time or position than another event or place.", "trước khi, phía trước", [], [
        "Wash your hands thoroughly with soap before eating dinner.",
        "Check every capital letter before submitting your short message."
    ], [
        "Hãy rửa tay thật sạch bằng xà phòng trước khi ăn tối.",
        "Kiểm tra mọi chữ cái viết hoa trước khi gửi tin nhắn ngắn."
    ], ["before bed", "before noon", "day before"], "Before go home, lock the door.", "Before going home, lock the door.", "Sau giới từ 'before' khi không có chủ ngữ, động từ phải chia dạng V-ing ('before going').", ["prior to", "ahead of"], ["after"], "Nhớ công thức nhanh: 'before + Danh từ / V-ing' hoặc 'before + S + V'."),
    ("A1", "after", "/ˈɑːf.tər/", "preposition", ["general", "daily"], "Following in time or sequence behind another event.", "sau, sau khi", [], [
        "Let us walk around the cool lake park after dinner.",
        "After finishing six flashcards, take a brief thirty-second stretch."
    ], [
        "Sau bữa tối chúng ta hãy đi dạo quanh công viên hồ mát nhé.",
        "Sau khi xong sáu thẻ từ, hãy vươn vai ngắn ba mươi giây."
    ], ["after school", "after lunch", "soon after"], "After finish class, she rested.", "After finishing class, she rested.", "Khi bỏ chủ ngữ sau 'after', động từ bắt buộc chuyển thành V-ing ('after finishing').", ["following", "next"], ["before"], "Cặp đối nghĩa trình tự thời gian: 'before' (trước) đối lập 'after' (sau)."),
    ("A1", "under", "/ˈʌn.dər/", "preposition", ["daily"], "Directly below or covered by the lower surface of something.", "ở dưới, bên dưới", [], [
        "The sleepy grey kitten curled up under the warm woolen chair.",
        "Children under six years old ride city buses free of charge."
    ], [
        "Chú mèo con xám ngái ngủ cuộn tròn dưới chiếc ghế len ấm.",
        "Trẻ em dưới sáu tuổi được đi xe buýt thành phố miễn phí."
    ], ["under the table", "under control", "under six"], "Shoes are under of the bed.", "The shoes are under the bed.", "'Under' đi thẳng với cụm danh từ 'under the bed', không chèn chữ 'of' ở giữa.", ["below", "beneath"], ["above", "over"], "Không nói 'under of'; chỉ cần 'under + the + danh từ'."),
    ("A1", "above", "/əˈbʌv/", "preposition", ["daily", "general"], "At a higher vertical level or position without touching.", "ở phía trên, cao hơn", [], [
        "Bright paper stars hung neatly above the study table.",
        "Keep microphone settings above quiet background room noise."
    ], [
        "Những ngôi sao giấy rực rỡ được treo gọn gàng phía trên bàn học.",
        "Hãy giữ mức thu micro cao hơn tiếng ồn nền nhẹ trong phòng."
    ], ["above the clouds", "above zero", "above all"], "Hang the lamp above of desk.", "Hang the lamp above the desk.", "Giới từ 'above' không dùng kèm 'of': nói thẳng 'above the desk'.", ["over", "higher than"], ["below", "under"], "'On' (chạm bề mặt), 'above' (ở phía trên không chạm)."),
    ("A1", "behind", "/bɪˈhaɪnd/", "preposition", ["daily"], "At or toward the back side of someone or something.", "ở phía sau", [], [
        "A small quiet garden grows behind the yellow school building.",
        "Do not leave plastic bottles behind on the picnic grass."
    ], [
        "Một khu vườn nhỏ yên tĩnh mọc phía sau tòa nhà trường học màu vàng.",
        "Đừng bỏ lại chai nhựa trên bãi cỏ dã ngoại."
    ], ["behind the door", "fall behind", "leave behind"], "Sit behind of me.", "Sit behind me.", "'Behind' đi trực tiếp với tân ngữ ('behind me'), tuyệt đối không thêm 'of'.", ["at the back of"], ["in front of"], "Cặp đối lập: 'in front of' (có 'of') vs 'behind' (không có 'of')."),
    ("A1", "beside", "/bɪˈsaɪd/", "preposition", ["daily"], "Directly at the side of or right next to someone or something.", "bên cạnh", [], [
        "Place a tall glass of fresh water beside your keyboard while studying.",
        "Our cozy cafe sits right beside the old stone bridge."
    ], [
        "Hãy đặt một ly nước lọc lớn bên cạnh bàn phím khi học bài.",
        "Quán cà phê ấm cúng của chúng tôi nằm ngay bên cạnh cây cầu đá cũ."
    ], ["sit beside", "stand beside", "beside the window"], "Besides the lamp is a clock.", "Beside the lamp is a clock.", "Phân biệt rõ: 'beside' (không s) = bên cạnh vị trí; 'besides' (có s) = ngoài ra.", ["next to", "by"], ["far from"], "Nhớ mẹo chữ s: 'beside' (bên cạnh), 'besides' (thêm vào đó)."),
    ("A1", "outside", "/ˌaʊtˈsaɪd/", "preposition", ["daily"], "Not inside a building or container; in the open outdoor air.", "bên ngoài, ngoài trời", [], [
        "Children laughed joyfully playing in white snow outside the house.",
        "Wait right outside the library gate until the bell rings."
    ], [
        "Lũ trẻ cười vang thích thú chơi trong tuyết trắng bên ngoài ngôi nhà.",
        "Hãy đợi ngay bên ngoài cổng thư viện cho tới khi chuông reo."
    ], ["go outside", "outside the door", "play outside"], "Let us play at outside.", "Let us play outside.", "'Outside' tự đóng vai trò trạng từ nơi chốn nên không thêm 'at/in' trước nó.", ["outdoors", "beyond"], ["inside"], "Cặp trái nghĩa đơn giản: 'inside' (bên trong) đối lập 'outside' (bên ngoài)."),
    ("A1", "around", "/əˈraʊnd/", "preposition", ["daily", "travel"], "In a circle surrounding something, or approximately near a number.", "xung quanh, khoảng chừng", [], [
        "Friends sat around the warm wooden table sharing baked apples.",
        "The evening train usually arrives around seven thirty."
    ], [
        "Bạn bè ngồi quây quần quanh chiếc bàn gỗ ấm chia nhau táo nướng.",
        "Chuyến tàu tối thường tới vào khoảng bảy giờ rưỡi."
    ], ["around the world", "walk around", "around noon"], "Tourists walked around of lake.", "Tourists walked around the lake.", "'Around' nối trực tiếp với danh từ 'around the lake', không dùng 'of'.", ["about", "surrounding"], [], "'Around' dùng cả cho không gian ('around the park') và ước lượng giờ ('around 8 PM')."),
    ("A1", "into", "/ˈɪn.tuː/", "preposition", ["general"], "Moving from outside to a point inside a space or container.", "vào bên trong", [], [
        "Pour warm milk gently into the ceramic mug of dark cocoa.",
        "Type your short answer into the text box before checking."
    ], [
        "Rót nhẹ sữa ấm vào chiếc cốc gốm đựng ca cao đậm.",
        "Gõ câu trả lời ngắn của bạn vào ô nhập văn bản trước khi kiểm tra."
    ], ["go into", "turn into", "pour into"], "Walk in the room now.", "Walk into the room now.", "Khi nhấn mạnh chuyển động từ ngoài đi vào trong dùng 'into', còn 'in' chỉ trạng thái ở sẵn bên trong.", ["inside", "toward"], ["out of"], "Phân biệt nhanh: 'in' (tĩnh ở trong) vs 'into' (động di chuyển vào trong)."),
    ("A1", "across", "/əˈkrɒs/", "preposition", ["travel", "daily"], "Moving from one side of a street, bridge, or river to the opposite side.", "băng qua, ngang qua", [], [
        "Look left and right before walking across the busy street.",
        "Wooden boats carried visitors across the calm river at dusk."
    ], [
        "Hãy nhìn trái và phải trước khi đi bộ băng qua con đường đông đúc.",
        "Những con thuyền gỗ đưa du khách qua dòng sông yên ả lúc hoàng hôn."
    ], ["across the street", "across from", "run across"], "Cross across the bridge carefully.", "Walk across the bridge carefully.", "'Cross' là động từ, còn 'across' là giới từ — không ghép 'cross across' trùng nghĩa.", ["over", "from side to side"], [], "Dùng 'cross the street' (động từ) HOẶC 'walk across the street' (động từ + giới từ)."),
    ("A1", "up", "/ʌp/", "adverb", ["general"], "Toward a higher place, upright position, or increased level.", "lên, phía trên", [], [
        "Stand up slowly after sitting at your study desk for an hour.",
        "Bright red balloons floated up toward the clear blue sky."
    ], [
        "Hãy đứng lên từ từ sau khi ngồi ở bàn học suốt một tiếng.",
        "Những quả bóng bay đỏ rực bay lên hướng về bầu trời xanh trong."
    ], ["wake up", "stand up", "hurry up"], "Please stand up on the chair.", "Please stand up from the chair.", "Đứng dậy khỏi ghế dùng 'stand up from', không dùng 'on' (mang nghĩa đứng lên mặt ghế).", ["upward", "higher"], ["down"], "Ghép nhiều cụm động từ A1: 'wake up' (thức dậy), 'pick up' (nhặt lên), 'stand up' (đứng dậy)."),
    ("A1", "down", "/daʊn/", "adverb", ["general"], "Toward a lower position, ground level, or reduced degree.", "xuống, phía dưới", [], [
        "Sit down comfortably and take a deep breath before speaking.",
        "Write down three new collocations in your study notebook."
    ], [
        "Hãy ngồi xuống thoải mái và hít một hơi sâu trước khi nói.",
        "Hãy ghi lại ba cụm từ kết hợp mới vào sổ tay học tập."
    ], ["sit down", "write down", "slow down"], "Write down it quickly.", "Write it down quickly.", "Với đại từ 'it/them', phải đặt ở giữa cụm động từ: 'write it down', không nói 'write down it'.", ["downward", "lower"], ["up"], "Cụm vàng A1: 'write down' (ghi chép), 'slow down' (chậm lại), 'sit down' (ngồi xuống)."),
    ("A1", "away", "/əˈweɪ/", "adverb", ["daily", "travel"], "To or at a distance from a particular person or place.", "đi xa, cách xa, cất đi", [], [
        "Put your noisy phone away during twenty minutes of reading practice.",
        "The train station is only ten minutes away on foot."
    ], [
        "Hãy cất chiếc điện thoại ồn ào đi trong hai mươi phút luyện đọc.",
        "Nhà ga chỉ cách đây mười phút đi bộ."
    ], ["go away", "put away", "far away"], "Put away it in your bag.", "Put it away in your bag.", "Khi tân ngữ là đại từ 'it', đặt vào giữa: 'put it away'.", ["aside", "off"], ["near", "here"], "Dùng chỉ khoảng cách thời gian/không gian: 'five minutes away' = cách 5 phút."),
    ("A1", "here", "/hɪər/", "adverb", ["general", "daily"], "In, at, or to this exact place near the speaker.", "ở đây, tại đây", [], [
        "Come here and look at the winter otter badge on the screen.",
        "Please leave your wet umbrella here beside the front door."
    ], [
        "Hãy lại đây và nhìn huy hiệu rái cá mùa đông trên màn hình.",
        "Vui lòng để chiếc ô ướt của bạn ở đây bên cạnh cửa trước."
    ], ["right here", "over here", "from here"], "Come to here please.", "Come here, please.", "Không dùng giới từ 'to/at/in' trước 'here' và 'there'.", ["at this spot"], ["there"], "Chỉ nói 'come here' / 'go there' — tuyệt đối không chèn 'to' ở giữa."),
    ("A1", "there", "/ðeər/", "adverb", ["general", "daily"], "In, at, or to that place away from the speaker.", "ở đó, tại kia", [], [
        "There is a warm wooden bench beside the sunny park fountain.",
        "We arrived there ten minutes early before the doors opened."
    ], [
        "Có một chiếc ghế gỗ ấm áp bên cạnh đài phun nước công viên đầy nắng.",
        "Chúng tôi đã tới đó sớm mười phút trước khi mở cửa."
    ], ["over there", "there is", "go there"], "I went to there yesterday.", "I went there yesterday.", "Không dùng 'to' trước trạng từ chỉ nơi chốn 'there' ('go there', không phải 'go to there').", ["at that spot"], ["here"], "Phân biệt cặp chính tả đồng âm: 'there' (ở đó) vs 'their' (của họ) vs 'they're' (họ là)."),

    # --- Food, Drink & Kitchen (35) ---
    ("A1", "rice", "/raɪs/", "noun", ["daily"], "Small white or brown grain cooked by boiling or steaming, a staple food.", "cơm, gạo", [], [
        "Steaming jasmine rice smells wonderful with grilled fish and greens.",
        "Cook two cups of clean white rice before six o'clock dinner."
    ], [
        "Cơm gạo thơm bốc khói thật tuyệt khi ăn cùng cá nướng và rau xanh.",
        "Hãy nấu hai cốc gạo trắng sạch trước bữa tối sáu giờ."
    ], ["white rice", "fried rice", "bowl of rice"], "I eat many rices every day.", "I eat a lot of rice every day.", "'Rice' là danh từ không đếm được, không bao giờ thêm '-s' thành 'rices'.", ["grain", "paddy"], [], "Đếm cơm theo bát bằng cụm 'a bowl of rice'."),
    ("A1", "noodle", "/ˈnuː.dəl/", "noun", ["daily"], "A thin strip or ribbon of cooked dough served in soup or stir-fries.", "mì, bún, phở", ["noodles"], [
        "Warm beef noodle soup tastes comforting on chilly winter mornings.",
        "Add fresh green onions right before serving hot rice noodles."
    ], [
        "Phở bò nóng mang lại cảm giác ấm bụng vào những buổi sáng mùa đông se lạnh.",
        "Thêm hành lá tươi ngay trước khi dọn bún gạo nóng."
    ], ["noodle soup", "fried noodles", "rice noodles"], "I want a hot noodle.", "I want a bowl of hot noodles.", "Món ăn có sợi luôn dùng dạng số nhiều 'noodles', không dùng số ít 'a noodle' trừ khi chỉ đúng một sợi.", ["pasta", "vermicelli"], [], "Món bún/mì/phở hầu như luôn dùng số nhiều 'noodles' ('beef noodles')."),
    ("A1", "soup", "/suːp/", "noun", ["daily"], "A warm liquid dish cooked from vegetables, meat, or bones in water.", "súp, canh", ["soups"], [
        "A hot bowl of pumpkin soup warms cold hands quickly.",
        "Grandma stirs fresh herbs into the vegetable soup slowly."
    ], [
        "Một bát súp bí đỏ nóng làm ấm nhanh đôi tay đang lạnh.",
        "Bà khuấy nhẹ rau thơm tươi vào nồi canh rau củ."
    ], ["chicken soup", "bowl of soup", "hot soup"], "Let us drink vegetable soup.", "Let us eat vegetable soup.", "Trong tiếng Anh, ăn súp/canh thường dùng động từ 'eat soup' hoặc 'have soup', ít dùng 'drink' trừ khi uống trực tiếp từ cốc.", ["broth", "stew"], [], "Dùng 'eat/have soup' với thìa ('spoon'), không nói 'drink soup' khi ăn bằng thìa."),
    ("A1", "meat", "/miːt/", "noun", ["daily"], "The edible muscle flesh of animals cooked for meals.", "thịt", ["meats"], [
        "Fresh vegetables balance grilled meat in a healthy daily diet.",
        "Wash cutting boards cleanly after preparing raw meat."
    ], [
        "Rau tươi giúp cân bằng thịt nướng trong bữa ăn hằng ngày lành mạnh.",
        "Hãy rửa sạch thớt sau khi sơ chế thịt sống."
    ], ["red meat", "lean meat", "cook meat"], "They bought three meats.", "They bought three kilos of meat.", "'Meat' không đếm được nên phải đếm qua đơn vị khối lượng như 'kilos of meat'.", ["flesh", "protein"], ["vegetable"], "Đồng âm hoàn toàn với động từ 'meet' (gặp gỡ) /miːt/."),
    ("A1", "pork", "/pɔːk/", "noun", ["daily"], "The meat from a pig used in cooking.", "thịt lợn, thịt heo", [], [
        "Grilled pork with rice noodles is a popular lunch dish in Hanoi.",
        "Keep fresh pork inside the cool refrigerator until dinner."
    ], [
        "Bún chả thịt lợn nướng là món ăn trưa rất phổ biến ở Hà Nội.",
        "Hãy giữ thịt heo tươi trong tủ lạnh mát tới bữa tối."
    ], ["roast pork", "grilled pork", "pork chop"], "She never eats pigs meat.", "She never eats pork.", "Tiếng Anh dùng tên riêng cho thịt từng loài: thịt lợn là 'pork' (không nói 'pig meat').", ["ham", "bacon"], [], "Bảng thịt chuẩn: pig -> 'pork' (thịt lợn), cow -> 'beef' (thịt bò), sheep -> 'lamb/mutton'."),
    ("A1", "salad", "/ˈsæl.əd/", "noun", ["daily"], "A cold fresh mix of raw leafy greens and cut vegetables.", "món rau trộn, sa-lát", ["salads"], [
        "Crisp cucumber and tomato salad adds bright color to lunch.",
        "Toss a simple green salad with olive oil and fresh lemon juice."
    ], [
        "Sa-lát dưa chuột và cà chua giòn thêm sắc màu tươi tắn cho bữa trưa.",
        "Trộn món rau xanh đơn giản với dầu ô-liu và nước cốt chanh tươi."
    ], ["fruit salad", "green salad", "fresh salad"], "Eat two bowl of salad.", "Eat two bowls of salad.", "Từ chỉ đơn vị 'bowl' đứng sau số từ 'two' phải chia số nhiều 'bowls'.", ["greens", "slaw"], [], "Nhấn âm đầu: SA-lad /ˈsæl.əd/."),
    ("A1", "sandwich", "/ˈsæn.wɪtʃ/", "noun", ["daily"], "Two slices of bread holding meat, cheese, egg, or vegetables between them.", "bánh mì kẹp", ["sandwiches"], [
        "He packed an egg sandwich and a ripe banana for the field trip.",
        "Toasted cheese sandwiches taste crunchy and warm on rainy days."
    ], [
        "Anh ấy gói một chiếc bánh mì kẹp trứng và quả chuối chín cho chuyến đi thực tế.",
        "Bánh mì kẹp phô mai nướng ăn giòn ấm vào những ngày mưa."
    ], ["cheese sandwich", "make a sandwich", "club sandwich"], "She ate two sandwichs.", "She ate two sandwiches.", "Danh từ tận cùng '-ch' thêm '-es' ở số nhiều thành 'sandwiches'.", ["sub", "panini"], [], "Chữ 'd' ở giữa 'sandwich' thường đọc lướt nhẹ /ˈsæn.wɪtʃ/."),
    ("A1", "pizza", "/ˈpiːt.sə/", "noun", ["daily"], "A round baked flatbread topped with tomato sauce, melted cheese, and herbs.", "bánh pi-za", ["pizzas"], [
        "Friends shared a hot cheese pizza after finishing the final group project.",
        "Fresh basil leaves make simple tomato pizza smell delicious."
    ], [
        "Bạn bè chia nhau chiếc bánh pi-za phô mai nóng sau khi hoàn thành dự án nhóm cuối kỳ.",
        "Lá húng quế tươi giúp bánh pi-za cà chua đơn giản dậy mùi thơm ngon."
    ], ["cheese pizza", "slice of pizza", "order pizza"], "Give me one pizza slice.", "Give me a slice of pizza.", "Đếm lát bánh chuẩn tiếng Anh dùng 'a slice of pizza'.", ["flatbread", "pie"], [], "Chữ '-zz-' trong 'pizza' phát âm như /ts/: /ˈpiːt.sə/."),
    ("A1", "tomato", "/təˈmɑː.təʊ/", "noun", ["daily"], "A soft round shiny red fruit eaten raw or cooked as a vegetable.", "quả cà chua", ["tomatoes"], [
        "Ripe red tomatoes add natural sweetness to warm noodle broth.",
        "Chop three firm tomatoes carefully with a clean kitchen knife."
    ], [
        "Cà chua chín đỏ mang lại vị ngọt tự nhiên cho nước dùng mì nóng.",
        "Thái cẩn thận ba quả cà chua chắc tay bằng con dao bếp sạch."
    ], ["tomato soup", "fresh tomatoes", "cherry tomato"], "Cut four tomatos for soup.", "Cut four tomatoes for the soup.", "Số nhiều của 'tomato' và 'potato' đều thêm '-es': 'tomatoes', 'potatoes'.", ["plum fruit"], [], "Nhớ bộ đôi thêm '-es': 'tomato -> tomatoes' và 'potato -> potatoes'."),
    ("A1", "potato", "/pəˈteɪ.təʊ/", "noun", ["daily"], "A round brown-skinned underground vegetable with soft white flesh inside.", "củ khoai tây", ["potatoes"], [
        "Baked potatoes with melted butter taste warm and filling in winter.",
        "Peel five small potatoes before boiling vegetable soup."
    ], [
        "Khoai tây nướng bơ tan chảy ăn ấm áp và chắc bụng vào mùa đông.",
        "Gọt vỏ năm củ khoai tây nhỏ trước khi nấu súp rau."
    ], ["mashed potatoes", "fried potatoes", "baked potato"], "Buy two kilos of potatos.", "Buy two kilos of potatoes.", "Nhớ thêm '-es' ở số nhiều: 'potatoes'.", ["tuber", "spud"], [], "Phân biệt nhanh: 'potato' (khoai tây), 'sweet potato' (khoai lang)."),
    ("A1", "onion", "/ˈʌn.jən/", "noun", ["daily"], "A round layered vegetable with a sharp smell used to flavor cooked dishes.", "củ hành tây", ["onions"], [
        "Slicing yellow onions often makes kitchen helpers' eyes water.",
        "Fry chopped onions gently in warm oil before adding rice."
    ], [
        "Thái hành tây vàng thường làm mắt người phụ bếp bị cay chảy nước mắt.",
        "Phi nhẹ hành băm trong dầu ấm trước khi cho cơm vào."
    ], ["red onion", "chopped onion", "green onion"], "Add a onion to the pan.", "Add an onion to the pan.", "'Onion' bắt đầu bằng nguyên âm /ʌ/ nên phải dùng mạo từ 'an onion'.", ["shallot", "scallion"], [], "Phát âm chữ 'o' đầu là /ʌ/ giống 'sun': /ˈʌn.jən/."),
    ("A1", "orange", "/ˈɒr.ɪndʒ/", "noun", ["daily"], "A round bright orange citrus fruit full of sweet tangy juice.", "quả cam, màu cam", ["oranges"], [
        "Fresh orange juice gives learners bright energy every morning.",
        "Peel a sweet orange and share slices with your study partner."
    ], [
        "Nước cam tươi mang lại cho người học nguồn năng lượng tươi mới mỗi sáng.",
        "Bóc một quả cam ngọt và chia múi cùng bạn học."
    ], ["orange juice", "sweet orange", "bright orange"], "I bought a orange today.", "I bought an orange today.", "Âm đầu nguyên âm /ɒ/ bắt buộc dùng mạo từ 'an orange'.", ["citrus fruit", "tangerine"], [], "'Orange' vừa là quả cam (đếm được: an orange), vừa là màu cam (tính từ)."),
    ("A1", "mango", "/ˈmæŋ.ɡəʊ/", "noun", ["daily"], "A sweet yellow tropical fruit with smooth golden flesh around a flat seed.", "quả xoài", ["mangoes", "mangos"], [
        "Ripe yellow mangoes taste icy sweet when blended with yogurt.",
        "Green mango slices go wonderfully with a pinch of chili salt."
    ], [
        "Xoài chín vàng có vị ngọt mát khi xay cùng sữa chua.",
        "Những lát xoài xanh chấm một chút muối ớt thật tuyệt."
    ], ["ripe mango", "mango smoothie", "green mango"], "He ate two mango.", "He ate two mangoes.", "Danh từ đếm được sau số 'two' chia số nhiều 'mangoes'.", ["tropical fruit"], [], "Khác 'lemon' (chua), 'mango' là loại quả nhiệt đới ngọt thơm."),
    ("A1", "strawberry", "/ˈstrɔː.bər.i/", "noun", ["daily"], "A small bright red juicy heart-shaped berry with tiny seeds outside.", "quả dâu tây", ["strawberries"], [
        "Fresh red strawberries look festive atop white winter cream cakes.",
        "Wash sweet strawberries gently in cool salted water before eating."
    ], [
        "Những quả dâu tây đỏ tươi trông thật rực rỡ trên mặt bánh kem mùa đông trắng.",
        "Rửa nhẹ dâu tây ngọt trong nước muối mát trước khi ăn."
    ], ["fresh strawberries", "strawberry jam", "strawberry milk"], "I love sweet strawberrys.", "I love sweet strawberries.", "Danh từ tận cùng phụ âm + '-y' đổi thành '-ies' thành 'strawberries'.", ["red berry"], [], "Từ ghép giữa 'straw' (rơm) + 'berry' (quả mọng) -> 'strawberry'."),
    ("A1", "watermelon", "/ˈwɔː.təˌmel.ən/", "noun", ["daily"], "A very large round green fruit with juicy bright red flesh inside.", "quả dưa hấu", ["watermelons"], [
        "Chilled watermelon slices refresh tired players after summer soccer.",
        "Vietnamese families display round green watermelons during Lunar New Year."
    ], [
        "Những miếng dưa hấu ướp lạnh giúp cầu thủ tỉnh táo lại sau trận bóng đá mùa hè.",
        "Các gia đình Việt Nam bày dưa hấu xanh tròn trong dịp Tết Nguyên Đán."
    ], ["red watermelon", "slice of watermelon", "sweet watermelon"], "Buy a big watermelons.", "Buy a big watermelon.", "Mạo từ 'a' luôn đi với danh từ số ít 'watermelon'.", ["summer melon"], [], "Ghép trực tiếp 'water' (nước) + 'melon' (dưa) = quả dưa mọng nước (dưa hấu)."),
    ("A1", "sugar", "/ˈʃʊɡ.ər/", "noun", ["daily"], "Sweet white or brown crystals used to sweeten drinks and cakes.", "đường (ăn)", [], [
        "Stir one small spoon of brown sugar into warm ginger tea.",
        "Too much sweet sugar harms young teeth over time."
    ], [
        "Khuấy một thìa nhỏ đường nâu vào trà gừng ấm.",
        "Quá nhiều đường ngọt sẽ có hại cho răng trẻ nhỏ theo thời gian."
    ], ["brown sugar", "no sugar", "spoon of sugar"], "Add two sugars in my coffee.", "Add two spoons of sugar to my coffee.", "'Sugar' không đếm được; dùng 'spoons/cubes of sugar' để đếm rõ ràng.", ["sweetener", "cane sugar"], ["salt"], "Chữ 's' đầu của 'sugar' phát âm là /ʃ/ (sh), tương tự 'sure'."),
    ("A1", "salt", "/sɔːlt/", "noun", ["daily"], "White mineral crystals added to food to bring out savory flavor.", "muối", [], [
        "Sprinkle just a tiny pinch of sea salt over sliced cucumber.",
        "Warm salt water helps soothe a scratchy throat before sleep."
    ], [
        "Rắc một nhúm thật nhỏ muối biển lên dưa chuột thái lát.",
        "Nước muối ấm giúp làm dịu cổ họng ngứa rát trước khi ngủ."
    ], ["sea salt", "salt water", "pinch of salt"], "Put many salt in soup.", "Put a little salt in the soup.", "'Salt' không đếm được nên dùng 'a little / a lot of', không dùng 'many'.", ["sodium seasoning"], ["sugar"], "Định lượng tự nhiên: 'a pinch of salt' (một nhúm muối)."),
    ("A1", "pepper", "/ˈpep.ər/", "noun", ["daily"], "A spicy black or white powder made from dried berries, or a colorful crunchy vegetable.", "hạt tiêu, ớt chuông", ["peppers"], [
        "Fresh ground black pepper gives warm chicken soup a pleasant aroma.",
        "Bright red and yellow sweet peppers taste crunchy in salads."
    ], [
        "Tiêu đen xay tươi giúp súp gà nóng có hương thơm dễ chịu.",
        "Ớt chuông đỏ và vàng giòn ngon trong món sa-lát."
    ], ["black pepper", "bell pepper", "salt and pepper"], "Pass me salt and peppers.", "Pass me the salt and pepper.", "Gia vị muối tiêu trên bàn dùng dạng không đếm được: 'salt and pepper'.", ["spice", "capsicum"], [], "Cặp gia vị luôn đi cùng nhau trên bàn ăn: 'salt and pepper'."),
    ("A1", "oil", "/ɔɪl/", "noun", ["daily", "science"], "A smooth liquid from plants or earth used for frying food or running engines.", "dầu ăn, dầu mỏ", ["oils"], [
        "Heat two spoons of olive oil gently in the clean frying pan.",
        "Always check bicycle chain oil before taking a long coastal ride."
    ], [
        "Làm nóng nhẹ hai thìa dầu ô-liu trong chiếc chảo sạch.",
        "Luôn kiểm tra dầu xích xe đạp trước khi đi quãng đường dài ven biển."
    ], ["olive oil", "cooking oil", "vegetable oil"], "Add three oil in the pan.", "Add three spoons of oil to the pan.", "'Oil' là chất lỏng không đếm được nên cần đơn vị 'spoons/drops of oil'.", ["grease", "lubricant"], ["water"], "Cụm bếp quen thuộc: 'cooking oil' (dầu ăn), 'olive oil' (dầu ô-liu)."),
    ("A1", "honey", "/ˈhʌn.i/", "noun", ["daily"], "A thick sweet golden liquid produced naturally by bees from flower nectar.", "mật ong", [], [
        "A spoonful of golden honey makes warm lemon tea taste soothing.",
        "Bees carry nectar back to wooden hives to make pure honey."
    ], [
        "Một thìa mật ong vàng giúp trà chanh ấm dịu họng dễ chịu hơn.",
        "Ong mang mật hoa về tổ gỗ để tạo nên mật ong nguyên chất."
    ], ["pure honey", "honey tea", "jar of honey"], "Buy two honeys please.", "Buy two jars of honey, please.", "'Honey' không đếm được; đếm theo hũ bằng 'jars of honey'.", ["nectar", "syrup"], [], "'Honey' còn là tiếng gọi thân mật ('Mình ơi / cưng ơi') trong gia đình."),
    ("A1", "cookie", "/ˈkʊk.i/", "noun", ["daily"], "A small flat sweet baked cake, crispy or soft inside.", "bánh quy", ["cookies"], [
        "Bakers pulled warm chocolate chip cookies out of the oven at four.",
        "Share a plate of butter cookies with friends during tea time."
    ], [
        "Thợ làm bánh lấy mẻ bánh quy sô-cô-la ấm ra khỏi lò lúc bốn giờ.",
        "Hãy chia đĩa bánh quy bơ cùng bạn bè trong giờ uống trà."
    ], ["chocolate cookie", "butter cookies", "bake cookies"], "She baked three cookie.", "She baked three cookies.", "Sau số 'three' cần dạng số nhiều 'cookies'.", ["biscuit", "cracker"], [], "Anh-Mỹ gọi bánh quy là 'cookie', còn Anh-Anh chuộng từ 'biscuit'."),
    ("A1", "meal", "/miːl/", "noun", ["daily"], "An occasion when people sit together to eat food such as breakfast, lunch, or dinner.", "bữa ăn", ["meals"], [
        "Eating three balanced meals daily keeps your study energy steady.",
        "Family evening meals give everyone time to talk about their day."
    ], [
        "Ăn đủ ba bữa cân bằng mỗi ngày giúp năng lượng học tập ổn định.",
        "Bữa cơm tối gia đình cho mọi người thời gian trò chuyện về một ngày của mình."
    ], ["hot meal", "three meals", "enjoy a meal"], "Have a nice food together.", "Enjoy a nice meal together.", "Dùng 'a nice meal' cho một bữa ăn trọn vẹn, không dùng 'a food'.", ["feast", "repast"], ["snack"], "'Food' (thức ăn nói chung, không đếm được) khác 'meal' (bữa ăn, đếm được)."),
    ("A1", "snack", "/snæk/", "noun", ["daily"], "A small quick amount of food eaten between main meals.", "bữa ăn nhẹ, đồ ăn vặt", ["snacks"], [
        "Keep roasted nuts or fresh fruit nearby as a healthy afternoon snack.",
        "Avoid heavy salty snacks right before going to bed."
    ], [
        "Hãy để sẵn hạt rang hoặc trái cây tươi làm bữa ăn nhẹ lành mạnh buổi chiều.",
        "Tránh các món ăn vặt quá mặn ngay trước khi đi ngủ."
    ], ["healthy snack", "light snack", "snack time"], "Eat a small snacks now.", "Have a small snack now.", "Mạo từ 'a' đi với danh từ đếm được số ít 'snack'.", ["bite", "treat"], ["meal", "feast"], "Phân biệt chính tả: 'snack' (bữa ăn nhẹ) có chữ 'c', khác 'snake' (con rắn)."),
    ("A1", "plate", "/pleɪt/", "noun", ["daily"], "A flat round dish from which cooked food is served or eaten.", "cái đĩa", ["plates"], [
        "Set clean white plates neatly around the dining table before guests arrive.",
        "Leave a small space on your plate for fresh steamed vegetables."
    ], [
        "Xếp ngay ngắn những chiếc đĩa trắng sạch quanh bàn ăn trước khi khách tới.",
        "Chừa một khoảng nhỏ trên đĩa cho rau hấp tươi."
    ], ["dinner plate", "paper plate", "clean plate"], "Put rice on a plates.", "Put rice on a plate.", "Không ghép mạo từ số ít 'a' với số nhiều 'plates'.", ["dish", "platter"], ["bowl"], "'Plate' là đĩa phẳng, 'bowl' là bát sâu lòng."),
    ("A1", "spoon", "/spuːn/", "noun", ["daily"], "A smooth metal or wooden tool with a small round bowl on a handle for eating liquids.", "cái thìa, muỗng", ["spoons"], [
        "Use a clean wooden spoon to stir hot pumpkin soup smoothly.",
        "Each guest received a silver tea spoon beside their warm cup."
    ], [
        "Dùng chiếc thìa gỗ sạch khuấy đều nồi súp bí đỏ nóng.",
        "Mỗi vị khách đều có một chiếc thìa trà bạc bên cạnh tách trà ấm."
    ], ["teaspoon", "tablespoon", "wooden spoon"], "Eat soup by a spoon.", "Eat soup with a spoon.", "Dùng dụng cụ ăn uống luôn đi kèm giới từ 'with' ('with a spoon').", ["ladle", "scoop"], ["fork"], "Bộ đồ ăn cơ bản: 'spoon' (thìa), 'fork' (nĩa), 'knife' (dao)."),
    ("A1", "cupboard", "/ˈkʌb.əd/", "noun", ["daily"], "A wooden cabinet with shelves and doors for storing dishes, cups, or dry food.", "tủ đựng chén bát/đồ", ["cupboards"], [
        "Clean ceramic bowls stay neatly stacked inside the upper kitchen cupboard.",
        "Open the bottom cupboard to find extra folded paper napkins."
    ], [
        "Những chiếc bát gốm sạch được xếp gọn gàng trong tủ bếp phía trên.",
        "Mở tủ bên dưới để lấy thêm khăn giấy ăn gấp sẵn."
    ], ["kitchen cupboard", "open the cupboard", "empty cupboard"], "Put plates inside cup board.", "Put the plates inside the cupboard.", "Viết liền một từ 'cupboard' và đọc câm chữ 'p': /ˈkʌb.əd/.", ["cabinet", "closet"], [], "Mẹo đọc chuẩn: ghép 'cup' + 'board' thành 'cupboard', chữ 'p' câm hoàn toàn (/ˈkʌb.əd/)."),
    ("A1", "vegetable", "/ˈvedʒ.tə.bəl/", "noun", ["daily"], "An edible green or root plant such as carrots, cabbage, or spinach.", "rau củ", ["vegetables"], [
        "Adding leafy green vegetables makes instant noodles much healthier.",
        "Local morning markets sell crisp vegetables fresh from village farms."
    ], [
        "Thêm rau xanh lá giúp món mì ăn liền lành mạnh hơn nhiều.",
        "Chợ sáng địa phương bán rau củ tươi giòn mới hái từ vườn làng."
    ], ["fresh vegetables", "green vegetable", "vegetable soup"], "Eat more vegetable today.", "Eat more vegetables today.", "'Vegetable' là danh từ đếm được nên khi nói chung dùng số nhiều 'vegetables'.", ["greens", "produce"], ["meat"], "Chú ý phát âm chỉ có 3 âm tiết: VEG-ta-ble /ˈvedʒ.tə.bəl/, không đọc 4 âm."),
    ("A1", "pear", "/peər/", "noun", ["daily"], "A sweet juicy green or golden fruit shaped wider at the bottom than at the top.", "quả lê", ["pears"], [
        "Cold crunchy pears feel refreshing after walking home under noon sun.",
        "Slice two sweet pears thinly over warm oatmeal cereal."
    ], [
        "Quả lê giòn mát mang lại cảm giác sảng khoái sau khi đi bộ về dưới nắng trưa.",
        "Thái mỏng hai quả lê ngọt lên bát yến mạch ấm."
    ], ["sweet pear", "green pear", "pear tree"], "Pick a fresh pears.", "Pick a fresh pear.", "Mạo từ 'a' đi với danh từ số ít 'pear'.", ["orchard fruit"], [], "Đồng âm với 'pair' (một đôi): cùng đọc /peər/."),
    ("A1", "peach", "/piːtʃ/", "noun", ["daily"], "A soft round pink-gold fruit with fuzzy skin and a hard center seed.", "quả đào", ["peaches"], [
        "Iced peach tea smells fragrant inside cozy summer study cafes.",
        "Spring peach blossoms decorate northern Vietnamese homes before Tet."
    ], [
        "Trà đào đá tỏa hương thơm dịu trong các quán cà phê học bài mùa hè ấm cúng.",
        "Hoa đào mùa xuân trang trí khắp các ngôi nhà miền Bắc Việt Nam dịp trước Tết."
    ], ["peach tea", "peach blossom", "ripe peach"], "Buy four peachs at market.", "Buy four peaches at the market.", "Tận cùng bằng '-ch' khi chuyển sang số nhiều phải thêm '-es': 'peaches'.", ["stone fruit"], [], "'Peach tea' (trà đào), 'peach blossom' (hoa đào)."),
    ("A1", "jam", "/dʒæm/", "noun", ["daily"], "A thick sweet spread made by boiling crushed berries or fruit with sugar.", "mứt (phết bánh mì)", ["jams"], [
        "Warm toast with strawberry jam pairs smoothly with black tea.",
        "She opened a small glass jar of homemade orange jam."
    ], [
        "Bánh mì nướng ấm phết mứt dâu ăn rất hợp cùng trà đen.",
        "Cô ấy mở lọ thủy tinh nhỏ đựng mứt cam tự làm."
    ], ["strawberry jam", "jar of jam", "traffic jam"], "Spread two jams on bread.", "Spread some jam on the bread.", "'Jam' là chất đặc không đếm được; dùng 'some jam' hoặc 'jars of jam'.", ["marmalade", "preserve"], [], "Nghĩa thứ hai cực hay gặp: 'traffic jam' = tắc đường, kẹt xe."),
    ("A1", "sweet", "/swiːt/", "adjective", ["daily"], "Tasting pleasantly like sugar or honey, or having a kind gentle nature.", "ngọt, dễ thương", ["sweeter", "sweetest"], [
        "Fresh orange juice tastes sweet without needing any white sugar.",
        "Thank you for sending such a sweet handwritten birthday note."
    ], [
        "Nước cam tươi có vị ngọt thanh mà không cần thêm chút đường trắng nào.",
        "Cảm ơn bạn đã gửi tấm thiệp chúc mừng sinh nhật viết tay thật dễ thương."
    ], ["sweet fruit", "sweet smile", "sweet tea"], "The mango tastes sweetly.", "The mango tastes sweet.", "Sau động từ tri giác 'taste/smell/look/feel' dùng tính từ 'sweet', không dùng trạng từ.", ["sugary", "kind"], ["sour", "bitter"], "Thang vị cơ bản: 'sweet' (ngọt) - 'sour' (chua) - 'salty' (mặn) - 'bitter' (đắng) - 'spicy' (cay)."),
    ("A1", "sour", "/ˈsaʊ.ər/", "adjective", ["daily"], "Having a sharp acidic taste like fresh green lemon or unripe fruit.", "chua", ["sourer", "sourest"], [
        "Squeeze half a sour lime gently into hot pho broth.",
        "Unripe green mangoes taste sharply sour without chili salt."
    ], [
        "Vắt nhẹ nửa quả chanh chua vào bát nước dùng phở nóng.",
        "Xoài xanh chưa chín có vị chua gắt nếu không chấm muối ớt."
    ], ["sour lemon", "sweet and sour", "turn sour"], "Milk goes sourly in summer.", "Milk turns sour in summer.", "Sau 'turn/go' chỉ sự biến đổi chất lượng, dùng tính từ 'sour'.", ["tart", "acidic"], ["sweet"], "Cặp vị phổ biến trên thực đơn: 'sweet and sour' (chua ngọt)."),

    # --- Home, Furniture, Everyday Objects & Clothes (40) ---
    ("A1", "yard", "/jɑːd/", "noun", ["daily"], "An open grassy or paved outdoor space beside a house or school.", "sân, khoảng sân", ["yards"], [
        "Children played jump rope joyfully across the sunny school yard.",
        "Clean yellow leaves swept neatly off the front yard every morning."
    ], [
        "Lũ trẻ chơi nhảy dây vui vẻ khắp khoảng sân trường đầy nắng.",
        "Lá vàng sạch sẽ được quét gọn gàng khỏi sân trước mỗi sáng."
    ], ["front yard", "school yard", "backyard"], "Students met in yard.", "Students met in the yard.", "Danh từ đếm được số ít 'yard' cần mạo từ 'the' hoặc 'a'.", ["courtyard", "lawn"], [], "Mở rộng nhanh: 'front yard' (sân trước), 'backyard' (sân sau), 'schoolyard' (sân trường)."),
    ("A1", "roof", "/ruːf/", "noun", ["daily"], "The sloping or flat top outer cover protecting a house from rain and sun.", "mái nhà", ["roofs"], [
        "Red clay tiles cover the traditional roof of the village library.",
        "Heavy December rain drummed steadily against the tin roof."
    ], [
        "Ngói đất nung đỏ lợp trên mái nhà truyền thống của thư viện làng.",
        "Mưa tháng Mười Hai nặng hạt gõ đều lên mái tôn."
    ], ["red roof", "on the roof", "under one roof"], "Cats walked on two rooves.", "Cats walked on two roofs.", "Số nhiều chuẩn của 'roof' chỉ thêm '-s': 'roofs' (không đổi sang '-ves').", ["rooftop", "shelter"], ["floor"], "Ngoại lệ chính tả hay gặp: 'roof' sang số nhiều là 'roofs', không phải 'rooves'."),
    ("A1", "wall", "/wɔːl/", "noun", ["daily"], "An upright brick, wood, or plaster side dividing rooms or gardens.", "bức tường", ["walls"], [
        "Hang the colorful world map neatly on the bright study wall.",
        "Warm winter fairy lights glowed softly along the bedroom wall."
    ], [
        "Treo bản đồ thế giới đầy màu sắc gọn gàng lên bức tường góc học tập sáng.",
        "Dây đèn mùa đông ấm áp tỏa sáng dịu nhẹ dọc bức tường phòng ngủ."
    ], ["brick wall", "on the wall", "wall clock"], "Pictures hang in the wall.", "Pictures hang on the wall.", "Đồ vật gắn lên bề mặt tường dùng giới từ 'on the wall', không dùng 'in'.", ["partition", "barrier"], [], "Treo đồng hồ/tranh trên tường luôn dùng 'on the wall'."),
    ("A1", "stairs", "/steəz/", "noun", ["daily"], "A set of fixed steps inside or outside a building leading up or down floors.", "cầu thang bộ", [], [
        "Hold the wooden rail gently when walking down steep stairs.",
        "Climbing stairs instead of taking lifts builds strong leg muscles."
    ], [
        "Hãy vịn nhẹ tay vịn gỗ khi bước xuống cầu thang dốc.",
        "Đi cầu thang bộ thay vì đi thang máy giúp cơ chân khỏe mạnh."
    ], ["walk up stairs", "downstairs", "upstairs"], "Go up the stair slowly.", "Go up the stairs slowly.", "Chỉ cả dãy cầu thang bộ luôn dùng dạng số nhiều 'stairs'.", ["steps", "staircase"], ["elevator"], "Từ liên quan: 'upstairs' (tầng trên), 'downstairs' (tầng dưới)."),
    ("A1", "sofa", "/ˈsəʊ.fə/", "noun", ["daily"], "A long soft padded seat with back and arms for two or three people.", "ghế sô-pha", ["sofas"], [
        "Our brown cat sleeps curled up on the soft grey sofa every afternoon.",
        "Sit comfortably on the sofa while watching English documentaries."
    ], [
        "Chú mèo nâu của chúng tôi ngủ cuộn tròn trên chiếc ghế sô-pha xám êm mỗi chiều.",
        "Hãy ngồi thoải mái trên ghế sô-pha khi xem phim tài liệu tiếng Anh."
    ], ["living room sofa", "soft sofa", "on the sofa"], "She sat inside the sofa.", "She sat on the sofa.", "Ngồi trên ghế băng dài dùng 'on the sofa' (khác 'in an armchair' có tay vịn ôm sâu).", ["couch", "settee"], [], "'Sofa' đồng nghĩa trực tiếp với 'couch' trong phòng khách."),
    ("A1", "shelf", "/ʃelf/", "noun", ["daily"], "A flat horizontal board fixed inside a wall or bookcase to hold objects.", "cái kệ, giá sách", ["shelves"], [
        "Keep your favorite English storybooks neatly arranged on the top shelf.",
        "Two wooden shelves beside the window hold small green herb pots."
    ], [
        "Giữ những quyển truyện tiếng Anh yêu thích xếp gọn trên ngăn kệ trên cùng.",
        "Hai chiếc kệ gỗ cạnh cửa sổ đặt những chậu rau thơm xanh nhỏ."
    ], ["bookshelf", "top shelf", "on the shelf"], "All three shelfs are full.", "All three shelves are full.", "Danh từ kết thúc bằng '-f' đổi thành '-ves' ở số nhiều: 'shelf -> shelves'.", ["ledge", "rack"], [], "Theo đúng nhóm -f -> -ves: 'shelf' -> 'shelves', 'leaf' -> 'leaves'."),
    ("A1", "towel", "/ˈtaʊ.əl/", "noun", ["daily"], "A soft absorbent cloth used for drying wet hands, face, or hair.", "cái khăn tắm, khăn lau", ["towels"], [
        "Dry wet hands on a clean cotton towel before touching paper books.",
        "Hotels fold crisp white bath towels neatly on the bed."
    ], [
        "Lau khô tay ướt bằng khăn bông sạch trước khi chạm vào sách giấy.",
        "Khách sạn gấp gọn gàng những chiếc khăn tắm trắng tinh trên giường."
    ], ["bath towel", "paper towel", "dry with a towel"], "Bring your face towels.", "Bring your face towel.", "Một chiếc khăn rửa mặt cho một người dùng số ít 'face towel'.", ["washcloth", "cloth"], [], "Phát âm 2 nhịp rõ: TOW-el /ˈtaʊ.əl/, dễ nhầm với 'tower' (tháp)."),
    ("A1", "soap", "/səʊp/", "noun", ["daily"], "A scented bar or liquid substance used with water for washing skin clean.", "xà phòng", ["soaps"], [
        "Wash hands with warm water and mild soap for twenty seconds.",
        "Keep a small bar of lemon soap beside the kitchen sink."
    ], [
        "Rửa tay bằng nước ấm và xà phòng dịu nhẹ trong hai mươi giây.",
        "Để sẵn một bánh xà phòng hương chanh nhỏ bên cạnh bồn rửa bát."
    ], ["hand soap", "bar of soap", "soap bubbles"], "Buy two soaps please.", "Buy two bars of soap, please.", "'Soap' không đếm được; bánh xà phòng đếm bằng 'bars of soap'.", ["cleanser", "detergent"], [], "Đếm bánh xà phòng: 'a bar of soap', giống 'a bar of chocolate'."),
    ("A1", "toothbrush", "/ˈtuːθ.brʌʃ/", "noun", ["daily"], "A small narrow brush with soft bristles for cleaning your teeth.", "bàn chải đánh răng", ["toothbrushes"], [
        "Replace your toothbrush every three months so bristles stay firm and clean.",
        "Pack your toothbrush and folding comb carefully inside the small pouch."
    ], [
        "Thay bàn chải đánh răng ba tháng một lần để lông chải luôn chắc và sạch.",
        "Gói bàn chải đánh răng và chiếc lược gấp cẩn thận vào trong túi nhỏ."
    ], ["soft toothbrush", "electric toothbrush", "pack a toothbrush"], "Brush teeth by toothbrush.", "Brush your teeth with a toothbrush.", "Dùng 'with a toothbrush' và nhớ tính từ sở hữu 'your teeth'.", ["dental brush"], [], "Từ ghép giữa 'tooth' (1 cái răng, KHÔNG dùng 'teethbrush') + 'brush'."),
    ("A1", "comb", "/kəʊm/", "noun", ["daily"], "A flat thin strip with teeth used for smoothing tangled hair.", "cái lược", ["combs"], [
        "Use a wide wooden comb gently on wet hair after showering.",
        "She keeps a pocket comb inside her school backpack."
    ], [
        "Dùng chiếc lược gỗ răng thưa chải nhẹ tóc ướt sau khi tắm.",
        "Cô ấy giữ một chiếc lược bỏ túi trong ba lô đi học."
    ], ["hair comb", "pocket comb", "comb your hair"], "Pronounce the final b in comb.", "Keep the final b silent in comb.", "Chữ 'b' cuối của 'comb' là âm câm (/kəʊm/), giống trong 'climb' và 'thumb'.", ["hairbrush"], [], "'Comb' là âm câm chữ b cuối (/kəʊm/), vừa là cái lược vừa là động từ chải tóc."),
    ("A1", "fridge", "/frɪdʒ/", "noun", ["daily"], "An electric kitchen cabinet kept icy cool inside to preserve fresh food.", "tủ lạnh", ["fridges"], [
        "Store fresh milk and sliced fruit inside the fridge right after shopping.",
        "Check the fridge before writing today's grocery shopping list."
    ], [
        "Cất sữa tươi và trái cây cắt sẵn vào tủ lạnh ngay sau khi đi chợ.",
        "Kiểm tra tủ lạnh trước khi viết danh sách đi mua đồ hôm nay."
    ], ["in the fridge", "open the fridge", "mini fridge"], "Put butter inside refridge.", "Put the butter inside the fridge.", "Dạng viết tắt chuẩn là 'fridge' (viết đầy đủ là 'refrigerator'), không có 'refridge'.", ["refrigerator", "cooler"], ["oven"], "'Fridge' là dạng nói ngắn hằng ngày của từ dài 'refrigerator'."),
    ("A1", "oven", "/ˈʌv.ən/", "noun", ["daily"], "A closed kitchen appliance heated inside for baking bread, cakes, or roasting meat.", "lò nướng", ["ovens"], [
        "Bake sweet butter cookies inside a warm oven for twelve minutes.",
        "Never open the hot oven door without wearing thick kitchen gloves."
    ], [
        "Nướng bánh quy bơ ngọt trong lò nướng ấm suốt mười hai phút.",
        "Không bao giờ mở cửa lò nướng nóng mà không đeo găng tay bếp dày."
    ], ["hot oven", "bake in the oven", "electric oven"], "Cook cake in a oven.", "Bake the cake in an oven.", "'Oven' bắt đầu bằng nguyên âm /ʌ/ nên đi với mạo từ 'an oven'.", ["baking stove", "roaster"], ["fridge"], "Đọc chữ 'o' đầu là /ʌ/: /ˈʌv.ən/, gần giống 'glove'."),
    ("A1", "sink", "/sɪŋk/", "noun", ["daily"], "A fixed kitchen or bathroom basin with a water tap and drain pipe.", "bồn rửa (bát/tay)", ["sinks"], [
        "Rinse muddy apples neatly under the cold water tap at the kitchen sink.",
        "Do not leave dirty soup bowls stacked overnight inside the sink."
    ], [
        "Rửa sạch táo dính đất dưới vòi nước lạnh tại bồn rửa bếp.",
        "Đừng để bát súp bẩn chất đống qua đêm trong bồn rửa."
    ], ["kitchen sink", "bathroom sink", "wash in the sink"], "Wash cups on the sink.", "Wash the cups in the sink.", "Rửa đồ đặt bên trong lòng chậu dùng 'in the sink', không dùng 'on'.", ["basin", "washbasin"], [], "'Sink' danh từ là bồn rửa; 'sink' động từ nghĩa là chìm xuống nước (quá khứ 'sank')."),
    ("A1", "pan", "/pæn/", "noun", ["daily"], "A wide flat metal cooking container with one long handle used for frying.", "cái chảo", ["pans"], [
        "Fry beaten eggs gently over low heat inside a clean nonstick pan.",
        "Wait until the frying pan cools before washing it with cold water."
    ], [
        "Chiên trứng đánh tan nhẹ nhàng trên lửa nhỏ trong chiếc chảo chống dính sạch.",
        "Đợi tới khi chảo chiên nguội mới rửa bằng nước lạnh."
    ], ["frying pan", "pots and pans", "nonstick pan"], "Cook eggs in frying pans.", "Cook eggs in a frying pan.", "Nấu một mẻ trứng dùng một cái chảo số ít: 'a frying pan'.", ["skillet", "fryer"], [], "Cặp đồ bếp luôn đi cùng: 'pots and pans' (xoong nồi và chảo)."),
    ("A1", "pot", "/pɒt/", "noun", ["daily"], "A deep round metal or ceramic cooking vessel with handles and a lid, or a flower holder.", "cái nồi, chậu cây", ["pots"], [
        "Boil clean water inside a deep metal pot before cooking green tea.",
        "Set the sunny flower pot beside the bright kitchen balcony window."
    ], [
        "Đun sôi nước sạch trong chiếc nồi kim loại sâu lòng trước khi pha trà xanh.",
        "Đặt chậu hoa hướng nắng cạnh cửa sổ ban công bếp sáng sủa."
    ], ["flower pot", "cooking pot", "tea pot"], "Boil water on a pot.", "Boil water in a pot.", "Nước nằm bên trong lòng nồi nên dùng 'in a pot'.", ["kettle", "saucepan"], [], "Ghép dễ nhớ: 'teapot' (ấm trà), 'flowerpot' (chậu hoa), 'hotpot' (lẩu)."),
    ("A1", "umbrella", "/ʌmˈbrel.ə/", "noun", ["daily", "travel"], "A light folding cloth frame carried over your head to keep off rain or sun.", "cái ô, cây dù", ["umbrellas"], [
        "Take a small folding umbrella today because gray clouds are gathering.",
        "Leave dripping umbrellas standing inside the hallway basket."
    ], [
        "Hôm nay hãy mang theo chiếc ô gấp nhỏ vì mây xám đang kéo tới.",
        "Hãy dựng những chiếc ô ướt nhỏ giọt trong giỏ ở hành lang."
    ], ["folding umbrella", "open an umbrella", "under an umbrella"], "Bring a umbrella with you.", "Bring an umbrella with you.", "'Umbrella' bắt đầu bằng âm nguyên âm /ʌ/ nên bắt buộc dùng 'an umbrella'.", ["parasol", "rain shade"], [], "Mẹo mạo từ A1 kinh điển: 'an umbrella' (âm /ʌ/), đối chiếu với 'a university' (âm /j/)."),
    ("A1", "glasses", "/ˈɡlɑː.sɪz/", "noun", ["daily"], "Two clear lenses set inside a frame worn over eyes to help someone read clearly.", "kính đeo mắt", [], [
        "Put on your reading glasses so small IPA symbols look sharp.",
        "He wiped misty raindrops off his glasses with a soft cloth."
    ], [
        "Hãy đeo kính đọc sách vào để các ký hiệu IPA nhỏ trông sắc nét.",
        "Anh ấy lau sạch giọt mưa mờ trên kính mắt bằng mảnh vải mềm."
    ], ["reading glasses", "sunglasses", "pair of glasses"], "Where is my glasses?", "Where are my glasses?", "Mắt kính có hai mắt luôn chia ở số nhiều 'are', hoặc 'a pair of glasses is...'.", ["spectacles", "eyewear"], [], "Mẹo phân biệt: 'a glass' (1 cái ly) vs 'a pair of glasses' (1 cặp kính mắt)."),
    ("A1", "wallet", "/ˈwɒl.ɪt/", "noun", ["daily", "travel"], "A small flat leather or cloth folder carried in a pocket for cash and ID cards.", "cái ví (tiền)", ["wallets"], [
        "Always check your zipped wallet before stepping off crowded trains.",
        "His old brown wallet held a student bus pass and three clean bills."
    ], [
        "Luôn kiểm tra chiếc ví đã kéo khóa trước khi bước xuống tàu đông người.",
        "Chiếc ví nâu cũ của anh ấy đựng thẻ xe buýt sinh viên và ba tờ tiền phẳng."
    ], ["leather wallet", "lost wallet", "in my wallet"], "My money are in wallet.", "My money is in my wallet.", "'Money' không đếm được chia 'is', và nhớ tính từ sở hữu 'my wallet'.", ["billfold", "purse"], [], "Khác với 'purse' (ví cầm tay nữ), 'wallet' phổ biến cho ví gấp bỏ túi."),
    ("A1", "photo", "/ˈfəʊ.təʊ/", "noun", ["daily"], "A visual image captured by a camera or mobile phone.", "bức ảnh", ["photos"], [
        "Take a clear photo of the snowy pine tree beside the quiet park.",
        "Grandparents love looking through printed family photos together."
    ], [
        "Chụp một bức ảnh rõ nét về cây thông tuyết bên cạnh công viên yên tĩnh.",
        "Ông bà thích cùng nhau xem lại những bức ảnh gia đình đã in ra."
    ], ["take a photo", "family photo", "photo album"], "Let us make a photo.", "Let us take a photo.", "Chụp ảnh luôn dùng động từ 'take a photo' (hoặc 'take a picture'), không dùng 'make'.", ["picture", "snapshot"], [], "Ngoại lệ số nhiều đuôi -o: 'photo' -> 'photos' (không thêm '-es' như tomato)."),
    ("A1", "picture", "/ˈpɪk.tʃər/", "noun", ["daily"], "A painting, drawing, or photograph showing people, places, or scenes.", "bức tranh, bức ảnh", ["pictures"], [
        "Describe what is happening inside this lively market picture in three sentences.",
        "Children hung bright painted winter pictures across the classroom door."
    ], [
        "Hãy mô tả điều gì đang diễn ra trong bức tranh khu chợ nhộn nhịp này bằng ba câu.",
        "Các em nhỏ treo những bức tranh mùa đông rực rỡ tự vẽ lên cửa lớp học."
    ], ["draw a picture", "take a picture", "picture book"], "Paint a picture by brush.", "Paint a picture with a brush.", "Dùng dụng cụ vẽ luôn ghép với giới từ 'with': 'with a brush'.", ["image", "illustration"], [], "Cặp động từ đúng: 'draw a picture' (vẽ tranh), 'take a picture' (chụp ảnh)."),
    ("A1", "toy", "/tɔɪ/", "noun", ["daily"], "An object such as a stuffed otter, puzzle, or wooden train made for children to play with.", "đồ chơi", ["toys"], [
        "Tidy all wooden building toys back into the green box before dinner.",
        "A smiling plush otter toy sat happily under the warm holiday tree."
    ], [
        "Thu dọn toàn bộ đồ chơi xếp hình gỗ vào hộp xanh trước bữa tối.",
        "Một chú rái cá nhồi bông mỉm cười ngồi vui vẻ dưới cây thông lễ hội ấm áp."
    ], ["soft toy", "toy shop", "play with toys"], "Two toies fell down.", "Two toys fell down.", "Danh từ tận cùng nguyên âm ('o') + '-y' chỉ thêm '-s': 'toys' (không đổi sang '-ies').", ["plaything", "doll"], [], "Chú ý: nguyên âm + y ('boy', 'toy', 'day') chỉ thêm '-s', không đổi thành '-ies'."),
    ("A1", "television", "/ˈtel.ɪ.vɪʒ.ən/", "noun", ["daily"], "A wide screen device receiving live video broadcasts and shows at home.", "ti vi, vô tuyến truyền hình", ["televisions"], [
        "Listening to gentle English news on television helps train natural ear rhythm.",
        "Turn off the television early so everyone sleeps calmly tonight."
    ], [
        "Nghe bản tin tiếng Anh nhẹ nhàng trên ti vi giúp rèn nhịp nghe tự nhiên.",
        "Tắt ti vi sớm để tối nay mọi người ngủ ngon giấc."
    ], ["watch television", "on television", "television show"], "I saw it in television.", "I saw it on television.", "Xem chương trình phát sóng trên TV dùng giới từ 'on': 'on television' / 'on TV'.", ["TV", "telly"], [], "Viết tắt thông dụng là 'TV' (viết hoa cả 2 chữ) và luôn dùng giới từ 'on TV'."),
    ("A1", "screen", "/skriːn/", "noun", ["technology", "daily"], "The flat glowing glass surface of a phone, tablet, laptop, or television.", "màn hình", ["screens"], [
        "Soft dark colors protect tired eyes when reading on a bright screen at night.",
        "Tap the green button near the bottom of your phone screen."
    ], [
        "Màu tối dịu bảo vệ đôi mắt mỏi khi đọc trên màn hình sáng vào ban đêm.",
        "Chạm vào nút xanh gần phía dưới màn hình điện thoại của bạn."
    ], ["phone screen", "touch screen", "on the screen"], "Look at words in the screen.", "Look at the words on the screen.", "Nội dung hiển thị trên bề mặt màn hình luôn dùng giới từ 'on the screen'.", ["display", "monitor"], [], "Đọc và nhìn trên màn hình luôn dùng 'on the screen'."),
    ("A1", "pants", "/pænts/", "noun", ["daily"], "Two-legged outer clothing worn from the waist down to your ankles.", "quần dài", [], [
        "Warm navy cotton pants feel comfortable during brisk morning walks.",
        "Pack two pairs of clean dark pants before leaving for the mountain trip."
    ], [
        "Quần cotton xanh đậm ấm áp mang lại cảm giác thoải mái khi đi bộ buổi sáng.",
        "Gói hai chiếc quần tối màu sạch trước khi lên đường đi núi."
    ], ["pair of pants", "dark pants", "wear pants"], "My pant is too long.", "My pants are too long.", "Quần có hai ống luôn ở dạng số nhiều 'pants' và chia động từ 'are'.", ["trousers", "slacks"], ["skirt"], "'Pants' (Anh-Mỹ) = 'trousers' (Anh-Anh); luôn chia số nhiều hoặc 'a pair of pants'."),
    ("A1", "jeans", "/dʒiːnz/", "noun", ["daily"], "Strong blue denim pants worn casually for daily school, work, or travel.", "quần bò, quần rin", [], [
        "Blue jeans and a clean white shirt never go out of casual style.",
        "Students wore warm sweaters over dark jeans at the outdoor fair."
    ], [
        "Quần bò xanh và áo sơ mi trắng sạch chẳng bao giờ lỗi mốt thường ngày.",
        "Sinh viên mặc áo len ấm ngoài quần rin tối màu tại hội chợ ngoài trời."
    ], ["blue jeans", "pair of jeans", "wear jeans"], "I bought a new jeans.", "I bought a new pair of jeans.", "Không đặt mạo từ 'a' trực tiếp trước danh từ số nhiều 'jeans'; dùng 'a pair of jeans'.", ["denim pants"], [], "Quần có 2 ống ('jeans', 'pants', 'shorts') luôn đếm theo cặp: 'a pair of jeans'."),
    ("A1", "shorts", "/ʃɔːts/", "noun", ["daily"], "Light cool pants ending at or above the knees for hot weather or sports.", "quần đùi, quần sọt", [], [
        "Players wore light green running shorts during Saturday morning races.",
        "Pack two pairs of cotton shorts for sunny coastal beach afternoons."
    ], [
        "Các cầu thủ mặc quần chạy bộ màu xanh lá nhẹ trong giải chạy sáng thứ Bảy.",
        "Mang theo hai chiếc quần sọt cotton cho những buổi chiều nắng ở bãi biển."
    ], ["running shorts", "pair of shorts", "cotton shorts"], "This shorts is comfortable.", "These shorts are comfortable.", "Luôn dùng 'these shorts are' hoặc 'this pair of shorts is'.", ["short trousers"], ["coat"], "Đừng nhầm: 'short' (tính từ ngắn/thấp) vs 'shorts' (danh từ quần đùi luôn có '-s')."),
    ("A1", "skirt", "/skɜːt/", "noun", ["daily"], "A piece of clothing hanging from the waist around the legs without separate leg tubes.", "chân váy", ["skirts"], [
        "She matched a warm wool plaid skirt with thick black boots.",
        "Light linen skirts stay breezy and cool during hot July days."
    ], [
        "Cô ấy phối chân váy len kẻ ấm áp cùng đôi ủng đen dày.",
        "Chân váy vải lanh nhẹ giữ sự thoáng mát suốt những ngày tháng Bảy nóng bức."
    ], ["long skirt", "pleated skirt", "wear a skirt"], "He bought a nice skirts.", "She bought a nice skirt.", "Mạo từ 'a' đi với danh từ số ít 'skirt', và phân biệt 'skirt' (chân váy) với 'shirt' (áo sơ mi).", ["mini skirt"], ["pants"], "Phân biệt hai chữ cái sát nhau: 'shirt' (áo sơ mi) có chữ 'h', 'skirt' (váy) có chữ 'k'."),
    ("A1", "sweater", "/ˈswet.ər/", "noun", ["daily"], "A thick warm knitted wool or cotton top pulled over the head in cold weather.", "áo len chui đầu", ["sweaters"], [
        "Put on a warm forest-green sweater when December winds blow cool.",
        "Grandmother knitted a soft cream wool sweater for her grandson."
    ], [
        "Hãy mặc chiếc áo len xanh thông ấm áp khi gió tháng Mười Hai thổi lạnh.",
        "Bà đã đan một chiếc áo len màu kem mềm mại cho cháu trai."
    ], ["wool sweater", "warm sweater", "knitted sweater"], "Wear a thick sweaters today.", "Wear a thick sweater today.", "Mạo từ 'a' bắt buộc dùng với số ít 'sweater'.", ["jumper", "pullover"], ["shorts"], "Anh-Mỹ hay gọi là 'sweater', còn Anh-Anh gọi 'jumper'."),
    ("A1", "sock", "/sɒk/", "noun", ["daily"], "A soft knitted covering worn inside shoes over each foot and ankle.", "chiếc tất, vớ", ["socks"], [
        "Thick wool socks keep cold toes warm inside winter snow boots.",
        "She found the missing blue sock folded inside a clean blanket."
    ], [
        "Tất len dày giữ những ngón chân lạnh ấm áp bên trong ủng tuyết mùa đông.",
        "Cô ấy tìm thấy chiếc tất xanh bị thất lạc gấp lẫn trong chiếc chăn sạch."
    ], ["pair of socks", "wool socks", "white socks"], "I wear two clean sock.", "I wear two clean socks.", "Hai chiếc tất đi theo đôi luôn dùng số nhiều 'socks'.", ["stocking", "hosiery"], ["shoe"], "Mẹo vui đánh vần: 'S-O-C-K-S' — đọc nghe giống tiếng gọi tên chữ cái khi hỏi tiếng Tây Ban Nha '¿Eso sí que es?'."),
    ("A1", "scarf", "/skɑːf/", "noun", ["daily"], "A long warm strip of wool or silk wrapped gently around your neck.", "khăn quàng cổ", ["scarves", "scarfs"], [
        "Wrap a cozy red wool scarf around your neck before walking outdoors.",
        "Colorful silk scarves hung neatly beside winter hats inside the shop."
    ], [
        "Quàng chiếc khăn len đỏ ấm quanh cổ trước khi bước ra ngoài.",
        "Những chiếc khăn lụa rực rỡ được treo gọn gàng cạnh mũ mùa đông trong cửa hàng."
    ], ["wool scarf", "silk scarf", "wear a scarf"], "She wears two red scarfs.", "She wears two red scarves.", "Dạng số nhiều thông dụng nhất của 'scarf' đổi '-f' thành '-ves': 'scarves'.", ["neckerchief", "shawl"], [], "Phát âm 'ar' dài: /skɑːf/, số nhiều 'scarves'."),
    ("A1", "pocket", "/ˈpɒk.ɪt/", "noun", ["daily"], "A small stitched cloth pouch inside pants, coats, or bags for holding keys and coins.", "túi áo, túi quần", ["pockets"], [
        "Zip your jacket pocket securely so house keys never drop out while biking.",
        "Keep a small clean tissue inside your front coat pocket."
    ], [
        "Kéo khóa túi áo khoác thật chắc để chìa khóa nhà không bị rơi khi đạp xe.",
        "Giữ một tờ khăn giấy nhỏ sạch trong túi áo khoác phía trước."
    ], ["coat pocket", "in one's pocket", "pocket money"], "Keep keys in the pocket of coat.", "Keep keys in your coat pocket.", "Diễn đạt tự nhiên nhất là danh từ ghép 'your coat pocket'.", ["pouch", "compartment"], [], "'Pocket money' = tiền tiêu vặt cho trẻ em/học sinh."),
    ("A1", "button", "/ˈbʌt.ən/", "noun", ["daily", "technology"], "A small round fastener on clothes, or a clickable control icon on an app screen.", "cúc áo, nút bấm", ["buttons"], [
        "Tap the clear green play button to hear natural native pronunciation.",
        "Sew the loose wooden button securely back onto your wool coat."
    ], [
        "Chạm vào nút phát màu xanh rõ nét để nghe phát âm bản ngữ tự nhiên.",
        "Khâu chắc lại chiếc cúc gỗ bị lỏng vào chiếc áo khoác len của bạn."
    ], ["play button", "press a button", "shirt button"], "Click on the next buttons.", "Click the next button.", "Nút bấm duy nhất dùng số ít 'the next button'.", ["fastener", "toggle"], [], "Nghĩa kép cực hữu ích: cái cúc áo và nút bấm giao diện ('submit button')."),
    ("A1", "size", "/saɪz/", "noun", ["daily", "business"], "How large, small, tall, or wide a shirt, shoe, or box measures.", "kích cỡ, cỡ", ["sizes"], [
        "Could I try this warm winter jacket one size larger, please?",
        "Check shoe size charts carefully before ordering boots online."
    ], [
        "Tôi có thể thử chiếc áo khoác mùa đông ấm này lớn hơn một cỡ được không ạ?",
        "Hãy kiểm tra kỹ bảng kích cỡ giày trước khi đặt mua ủng trực tuyến."
    ], ["what size", "medium size", "same size"], "What size you wear?", "What size do you wear?", "Câu hỏi tiếng Anh cần trợ động từ 'do': 'What size do you wear?'.", ["dimension", "measurement"], [], "Khi mua sắm quần áo nói 'What size are you?' hoặc 'Do you have this in size M?'."),
    ("A1", "radio", "/ˈreɪ.di.əʊ/", "noun", ["daily"], "A sound receiver tuned to music, weather, and live spoken news stations.", "đài phát thanh", ["radios"], [
        "Soft evening jazz played calmly on the kitchen radio while we cooked.",
        "Drivers listen to live traffic updates on the car radio."
    ], [
        "Nhạc jazz buổi tối êm dịu phát qua chiếc đài trong bếp khi chúng tôi nấu ăn.",
        "Tài xế nghe cập nhật giao thông trực tiếp trên đài phát thanh ô tô."
    ], ["on the radio", "listen to the radio", "car radio"], "I heard news in the radio.", "I heard the news on the radio.", "Nghe phát sóng qua radio/TV luôn dùng giới từ 'on': 'on the radio'.", ["broadcast receiver"], [], "Số nhiều của 'radio' chỉ thêm '-s': 'radios'."),
    ("A1", "stamp", "/stæmp/", "noun", ["daily", "travel"], "A small printed sticky paper square bought at a post office to mail letters.", "con tem thư", ["stamps"], [
        "Stick a colorful postage stamp neatly on the top right corner of the envelope.",
        "Collecting rare international stamps teaches children world geography."
    ], [
        "Dán một con tem bưu chính đầy màu sắc gọn gàng ở góc trên bên phải phong bì.",
        "Sưu tầm tem quốc tế quý hiếm dạy trẻ em kiến thức địa lý thế giới."
    ], ["postage stamp", "collect stamps", "stamp album"], "Buy two stamp at post office.", "Buy two stamps at the post office.", "Sau số từ 'two' phải chia số nhiều 'stamps' và dùng 'the post office'.", ["postmark", "seal"], [], "Dán tem thư luôn đặt ở góc trên bên phải ('top right corner')."),
    ("A1", "note", "/nəʊt/", "noun", ["general", "daily"], "A short written reminder or brief message left on paper or in a notebook.", "ghi chú, mẩu tin ngắn", ["notes"], [
        "Take short bullet notes while listening to the two-minute announcement.",
        "She left a cheerful thank-you note beside the coffee pot."
    ], [
        "Ghi chú ngắn theo gạch đầu dòng trong lúc nghe bản thông báo hai phút.",
        "Cô ấy để lại một mẩu giấy cảm ơn vui vẻ bên cạnh bình cà phê."
    ], ["take notes", "thank-you note", "study notes"], "Students make note in class.", "Students take notes in class.", "Ghi chép bài giảng dùng cụm cố định 'take notes' (thường ở số nhiều).", ["memo", "reminder"], [], "Cụm vàng học tập: 'take notes' (ghi chú), 'compare notes' (đối chiếu ghi chép)."),
    ("A1", "page", "/peɪdʒ/", "noun", ["general"], "One side of a sheet of paper inside a book, notebook, or website.", "trang sách, trang web", ["pages"], [
        "Turn to page twelve slowly and read the warm winter dialogue aloud.",
        "Each review page lets you check audio speed and example translations."
    ], [
        "Mở từ từ sang trang mười hai và đọc to đoạn hội thoại mùa đông ấm áp.",
        "Mỗi trang ôn tập cho phép bạn chỉnh tốc độ âm thanh và xem ví dụ dịch."
    ], ["front page", "turn the page", "web page"], "Open the book in page ten.", "Open the book to page ten.", "Mở sách tới trang số mấy dùng 'open to page...' hoặc 'turn to page...'.", ["sheet", "leaf"], [], "Không dùng mạo từ 'the' trước 'page + số đếm': chỉ nói 'page 10'."),
    ("A1", "pencil case", "/ˈpen.səl keɪs/", "noun", ["daily", "general"], "A small zippered pouch used by students to store pens, pencils, and erasers.", "hộp bút, túi đựng bút", ["pencil cases"], [
        "Keep sharpened pencils and a clean white eraser inside your pencil case.",
        "Her green canvas pencil case fits easily beside notebooks in her backpack."
    ], [
        "Cất những cây bút chì đã gọt và cục tẩy trắng sạch vào trong hộp bút của bạn.",
        "Chiếc hộp bút vải xanh lá của cô ấy nằm gọn cạnh vở trong ba lô."
    ], ["zippered pencil case", "canvas pencil case", "inside your pencil case"], "Put ruler in pencil box.", "Put the ruler in your pencil case.", "Người bản ngữ dùng cụm 'pencil case' phổ biến hơn 'pencil box'.", ["stationery pouch"], [], "Cặp đồ dùng học sinh: 'pencil case' (hộp bút), 'eraser' (tẩy), 'ruler' (thước)."),

    # --- Places, City, Nature & Transport (40) ---
    ("A1", "supermarket", "/ˈsuː.pəˌmɑː.kɪt/", "noun", ["daily"], "A large self-service store selling groceries, fresh fruit, milk, and household items.", "siêu thị", ["supermarkets"], [
        "Weekly grocery shopping at the corner supermarket takes thirty minutes.",
        "Fresh carrots and brown rice sit near the back wall of the supermarket."
    ], [
        "Đi mua thực phẩm hằng tuần tại siêu thị góc phố mất ba mươi phút.",
        "Cà rốt tươi và gạo lứt nằm gần bức tường phía cuối siêu thị."
    ], ["local supermarket", "supermarket cart", "go to the supermarket"], "Buy milk on supermarket.", "Buy milk at the supermarket.", "Mua hàng ở địa điểm cụ thể dùng 'at the supermarket', không dùng 'on'.", ["grocery store", "hypermarket"], [], "'Super' (siêu lớn) + 'market' (chợ) = siêu thị."),
    ("A1", "store", "/stɔːr/", "noun", ["daily", "business"], "A shop where customers come inside to buy clothes, food, or books.", "cửa hàng", ["stores"], [
        "The neighborhood corner store stays open until ten o'clock every night.",
        "Online stores deliver warm winter gloves within two working days."
    ], [
        "Cửa hàng góc phố gần nhà mở cửa tới mười giờ mỗi tối.",
        "Các cửa hàng trực tuyến giao găng tay mùa đông ấm trong vòng hai ngày làm việc."
    ], ["book store", "grocery store", "department store"], "Go to store right now.", "Go to the store right now.", "Danh từ đếm được số ít 'store' cần mạo từ 'the' hoặc 'a'.", ["shop", "outlet"], [], "Anh-Mỹ chuộng 'store' (grocery store, bookstore), Anh-Anh hay dùng 'shop'."),
    ("A1", "restaurant", "/ˈres.trɒnt/", "noun", ["daily", "travel"], "A place where cooks prepare meals and servers bring dishes to seated guests.", "nhà hàng, quán ăn", ["restaurants"], [
        "That small family restaurant near the river serves hot spicy noodle soup.",
        "Book a quiet corner table before eating at a busy restaurant on Friday."
    ], [
        "Nhà hàng gia đình nhỏ gần sông phục vụ món mì cay nóng hổi.",
        "Hãy đặt bàn góc yên tĩnh trước khi ăn tại nhà hàng đông khách vào thứ Sáu."
    ], ["local restaurant", "eat at a restaurant", "seafood restaurant"], "We ate in restaurant.", "We ate at a restaurant.", "Cần mạo từ 'a/the' và dùng 'at a restaurant' hoặc 'in a restaurant'.", ["diner", "bistro", "eatery"], [], "Chú ý chính tả có chữ '-au-': res-tAU-rant /ˈres.trɒnt/ (đọc gọn 2-3 âm)."),
    ("A1", "temple", "/ˈtem.pəl/", "noun", ["travel", "general"], "A quiet traditional building dedicated to spiritual reflection, history, and worship.", "ngôi đền, chùa", ["temples"], [
        "Ancient stone temples beside Hanoi's quiet lakes welcome respectful visitors.",
        "Dress neatly when stepping inside historic wooden temples."
    ], [
        "Những ngôi đền đá cổ kính bên các hồ yên tĩnh ở Hà Nội đón du khách trang nghiêm.",
        "Hãy ăn mặc lịch sự khi bước vào các ngôi đền gỗ cổ."
    ], ["ancient temple", "visit a temple", "temple gate"], "We visited three temple.", "We visited three temples.", "Số đếm 'three' yêu cầu danh từ số nhiều 'temples'.", ["shrine", "pagoda"], [], "Ở Việt Nam: 'temple' thường chỉ đền thờ, 'pagoda' hay dùng cho chùa."),
    ("A1", "zoo", "/zuː/", "noun", ["daily", "travel"], "A public park where wild animals such as bears and lions are cared for and shown.", "sở thú, vườn bách thú", ["zoos"], [
        "School children smiled watching playful baby elephants splash water at the zoo.",
        "Always obey safety fences when taking animal photos at the city zoo."
    ], [
        "Học sinh mỉm cười ngắm những chú voi con tinh nghịch té nước ở sở thú.",
        "Luôn tuân thủ hàng rào an toàn khi chụp ảnh động vật tại sở thú thành phố."
    ], ["city zoo", "go to the zoo", "zoo animals"], "We went zoo last Sunday.", "We went to the zoo last Sunday.", "Sau 'go' tới nơi chốn phải có giới từ 'to' và mạo từ 'the': 'went to the zoo'.", ["wildlife park"], [], "Rút gọn từ 'zoological garden' thành chữ 3 ký tự cực dễ nhớ: 'zoo'."),
    ("A1", "pool", "/puːl/", "noun", ["daily"], "A deep outdoor or indoor water basin built for swimming exercise.", "hồ bơi, bể bơi", ["pools"], [
        "Clean blue water inside the school pool opens at six every morning.",
        "Learners practice safe breathing skills before swimming across the deep pool."
    ], [
        "Bể bơi nước xanh sạch của trường mở cửa lúc sáu giờ mỗi sáng.",
        "Người học tập kỹ năng thở an toàn trước khi bơi qua phần bể sâu."
    ], ["swimming pool", "in the pool", "indoor pool"], "Jump into the swimming pool water.", "Jump into the swimming pool.", "Đã gọi 'swimming pool' thì không cần nói thừa thêm chữ 'water' phía sau.", ["pond", "basin"], [], "'Swimming pool' = bể bơi; 'carpool' = đi chung xe."),
    ("A1", "playground", "/ˈpleɪ.ɡraʊnd/", "noun", ["daily"], "An outdoor area with swings and slides built for children to play safely.", "sân chơi (trẻ em)", ["playgrounds"], [
        "Young kids cheered happily on the bright neighborhood playground after school.",
        "Soft rubber mats cover the ground around the wooden playground swings."
    ], [
        "Các bạn nhỏ reo vui tại sân chơi khu phố rực rỡ sau giờ tan học.",
        "Thảm cao su mềm phủ kín mặt đất quanh những chiếc xích đu gỗ ở sân chơi."
    ], ["school playground", "at the playground", "safe playground"], "Kids run in play ground.", "Kids run at the playground.", "Viết liền một từ 'playground' kèm mạo từ 'the'.", ["play park", "recreation yard"], [], "Từ ghép trực tiếp: 'play' (chơi) + 'ground' (mặt sân) = sân chơi."),
    ("A1", "post office", "/ˈpəʊst ˌɒf.ɪs/", "noun", ["daily"], "A public building where letters, stamps, and heavy parcels are weighed and sent.", "bưu điện", ["post offices"], [
        "Send your winter holiday postcard early from the central post office.",
        "Walk past the yellow post office and turn left at the next corner."
    ], [
        "Hãy gửi bưu thiếp lễ hội mùa đông sớm từ bưu điện trung tâm.",
        "Đi qua bưu điện màu vàng rồi rẽ trái ở góc phố tiếp theo."
    ], ["main post office", "at the post office", "post office box"], "Mail letter on post office.", "Mail the letter at the post office.", "Địa điểm cụ thể dùng 'at the post office', không dùng 'on'.", ["mail center"], [], "Ghép cụm không viết liền: 'post office' (bưu điện), còn động từ gửi thư là 'post/mail'."),
    ("A1", "police", "/pəˈliːs/", "noun", ["daily"], "The public force responsible for keeping cities safe, guiding traffic, and upholding laws.", "cảnh sát, công an", [], [
        "Traffic police helped school buses cross the flooded intersection safely.",
        "Call the local police immediately if you lose your passport at the station."
    ], [
        "Cảnh sát giao thông đã giúp xe buýt học sinh đi qua ngã tư ngập nước an toàn.",
        "Gọi ngay cảnh sát địa phương nếu bạn làm mất hộ chiếu tại nhà ga."
    ], ["police officer", "police station", "call the police"], "The police is coming quickly.", "The police are coming quickly.", "'The police' khi chỉ lực lượng cảnh sát luôn chia động từ số nhiều 'are'; 1 người dùng 'a police officer'.", ["officers", "law enforcement"], [], "Bẫy A1 kinh điển: 'The police ARE...', còn một cảnh sát là 'a police officer'."),
    ("A1", "road", "/rəʊd/", "noun", ["travel", "daily"], "A smooth paved way connecting towns, villages, or neighborhoods for cars and bikes.", "con đường", ["roads"], [
        "Follow this quiet coastal road straight ahead for two kilometers.",
        "Fallen pine branches blocked the mountain road right after the storm."
    ], [
        "Đi thẳng theo con đường ven biển yên tĩnh này khoảng hai ki-lô-mét.",
        "Cành thông gãy chắn ngang con đường núi ngay sau cơn bão."
    ], ["main road", "cross the road", "on the road"], "Drive slowly on road.", "Drive slowly on the road.", "Danh từ đếm được số ít cần mạo từ: 'on the road'.", ["street", "highway", "lane"], [], "'Street' thường ở trong đô thị có nhà hai bên, còn 'road' rộng hơn nối các vùng."),
    ("A1", "taxi", "/ˈtæk.si/", "noun", ["travel", "daily"], "A car with a licensed driver hired for short city rides paid by distance.", "xe tắc-xi", ["taxis"], [
        "Catch a green electric taxi outside the airport gate when carrying heavy bags.",
        "Sharing a taxi with three classmates saves both time and money."
    ], [
        "Hãy bắt chiếc tắc-xi điện màu xanh bên ngoài cổng sân bay khi mang nhiều đồ nặng.",
        "Đi chung tắc-xi với ba bạn cùng lớp vừa tiết kiệm thời gian vừa tiết kiệm tiền."
    ], ["take a taxi", "taxi driver", "taxi stand"], "We went there by a taxi.", "We went there by taxi.", "Không dùng mạo từ sau 'by' khi nói phương tiện chung: 'by taxi' (hoặc nói 'in a taxi').", ["cab"], [], "Quy tắc phương tiện: 'by taxi' (không a) hoặc 'take a taxi' / 'in a taxi' (có a)."),
    ("A1", "plane", "/pleɪn/", "noun", ["travel"], "A fast winged aircraft carrying passengers through the sky across cities or seas.", "máy bay", ["planes"], [
        "Our morning plane landed smoothly at Da Nang airport right on time.",
        "Window seats on the plane show bright fluffy clouds glowing below."
    ], [
        "Chuyến bay buổi sáng của chúng tôi hạ cánh êm ái tại sân bay Đà Nẵng đúng giờ.",
        "Ghế cạnh cửa sổ trên máy bay cho thấy những đám mây bồng bềnh rực sáng bên dưới."
    ], ["by plane", "board the plane", "paper plane"], "Fly by the plane tomorrow.", "Fly by plane tomorrow.", "Sau giới từ 'by' chỉ phương tiện đi lại không thêm 'the': 'by plane'.", ["airplane", "aircraft"], [], "Dạng đầy đủ là 'airplane' (Anh-Mỹ) / 'aeroplane' (Anh-Anh); nói ngắn gọn là 'plane'."),
    ("A1", "ship", "/ʃɪp/", "noun", ["travel"], "A very large ocean vessel carrying passengers or heavy cargo across seas.", "tàu thủy lớn", ["ships"], [
        "Large white cargo ships glide slowly into Haiphong harbor every morning.",
        "Night ships carry bright green signal lights along coastal sea lanes."
    ], [
        "Những con tàu chở hàng trắng lớn lướt chậm vào cảng Hải Phòng mỗi sáng.",
        "Tàu biển ban đêm bật đèn tín hiệu xanh sáng dọc các tuyến hàng hải ven bờ."
    ], ["cruise ship", "cargo ship", "by ship"], "Compare sheep and ship.", "Do not confuse sheep with ship.", "Chú ý nguyên âm: 'ship' /ʃɪp/ (âm i ngắn = con tàu) khác 'sheep' /ʃiːp/ (âm i dài = con cừu).", ["vessel", "liner"], ["boat"], "Luyện phát âm cặp tối thiểu: 'ship' (ngắn gọn: tàu thủy) vs 'sheep' (kéo dài: con cừu)."),
    ("A1", "subway", "/ˈsʌb.weɪ/", "noun", ["travel"], "An underground electric city railway carrying commuters swiftly beneath streets.", "tàu điện ngầm", ["subways"], [
        "Taking the clean subway avoids heavy morning traffic jams completely.",
        "Follow clear yellow signs down the stairs toward the subway platform."
    ], [
        "Đi tàu điện ngầm sạch sẽ giúp tránh hoàn toàn kẹt xe giờ cao điểm buổi sáng.",
        "Đi theo biển chỉ dẫn màu vàng xuống cầu thang tới sân ga tàu điện ngầm."
    ], ["subway station", "by subway", "subway map"], "Ride on subway to work.", "Take the subway to work.", "Đi tàu điện ngầm nói tự nhiên nhất là 'take the subway' hoặc 'go by subway'.", ["metro", "underground"], [], "Từ vựng tương đương: 'subway' (Mỹ), 'underground/tube' (Anh), 'metro' (quốc tế)."),
    ("A1", "plant", "/plɑːnt/", "noun", ["science", "daily"], "A living green organism growing in soil with roots, stems, and leaves.", "cây cối, thực vật", ["plants"], [
        "Place potted herb plants near sunny kitchen windows for steady growth.",
        "Water indoor plants lightly twice a week without soaking the roots."
    ], [
        "Đặt những chậu cây rau thơm gần cửa sổ bếp đầy nắng để cây phát triển đều.",
        "Tưới nhẹ cây trong nhà hai lần một tuần mà không làm úng rễ."
    ], ["house plant", "water the plants", "green plant"], "Plants needs sunlight daily.", "Plants need sunlight daily.", "Chủ ngữ số nhiều 'Plants' chia động từ nguyên dạng 'need'.", ["flora", "herb"], ["animal"], "'Plant' vừa là danh từ (cây trồng, nhà máy), vừa là động từ (trồng cây)."),
    ("A1", "seed", "/siːd/", "noun", ["science", "daily"], "A tiny hard oval part of a plant that grows into a new plant inside moist soil.", "hạt giống", ["seeds"], [
        "Press tiny sunflower seeds gently into soft damp garden soil.",
        "Pumpkin seeds roasted lightly with sea salt make a crunchy snack."
    ], [
        "Ấn nhẹ những hạt giống hướng dương nhỏ xuống lớp đất vườn ẩm mềm.",
        "Hạt bí rang nhẹ với muối biển là món ăn vặt giòn ngon."
    ], ["plant seeds", "sunflower seeds", "tiny seed"], "Plant two seed here.", "Plant two seeds here.", "Sau số 'two' phải chia số nhiều 'seeds'.", ["kernel", "pip"], ["fruit"], "Quy trình mọc cây: 'seed' (hạt) -> 'root' (rễ) -> 'leaf' (lá) -> 'flower' (hoa)."),
    ("A1", "stone", "/stəʊn/", "noun", ["daily", "science"], "A small hard solid piece of rock found naturally on riverbanks or hills.", "viên đá, hòn đá", ["stones"], [
        "Flat river stones form a steady dry footpath across the garden.",
        "Children skip smooth grey stones playfully across calm lake water."
    ], [
        "Những viên đá sông phẳng tạo thành lối đi khô ráo vững chãi qua khu vườn.",
        "Trẻ em ném những viên đá xám nhẵn lướt mặt nước hồ êm ả."
    ], ["stone wall", "stepping stone", "skip stones"], "House made of stones.", "A house made of stone.", "Khi nói chất liệu xây dựng nói chung dùng không đếm được: 'made of stone'.", ["pebble", "rock"], [], "Chất liệu ('built of stone/wood') không thêm '-s'; viên đá lẻ mới đếm 'stones'."),
    ("A1", "rock", "/rɒk/", "noun", ["science", "travel"], "The hard mineral mass forming hills, cliffs, and ocean coastlines.", "tảng đá, nhạc rock", ["rocks"], [
        "Seabirds rested quietly on warm grey coastal rocks above white waves.",
        "Watch out for slippery wet rocks beside mountain waterfalls."
    ], [
        "Chim biển nghỉ yên trên những tảng đá ven bờ xám ấm phía trên sóng trắng.",
        "Hãy cẩn thận với những tảng đá ướt trơn trượt bên cạnh thác nước núi."
    ], ["rock climbing", "coastal rock", "rock music"], "Climb carefully on those rock.", "Climb carefully on those rocks.", "Từ chỉ định số nhiều 'those' bắt buộc kéo theo 'rocks'.", ["boulder", "crag"], ["sand"], "Phân biệt kích thước: 'sand' (hạt cát) < 'stone' (viên đá) < 'rock' (tảng đá lớn)."),
    ("A1", "sand", "/sænd/", "noun", ["travel", "daily"], "Tiny loose yellow or white grains of crushed rock covering beaches and deserts.", "cát", [], [
        "Warm golden sand feels wonderfully soft beneath bare feet at sunset.",
        "Kids used plastic buckets to build tall towers out of damp beach sand."
    ], [
        "Cát vàng ấm mang lại cảm giác mềm mịn tuyệt vời dưới bàn chân trần lúc hoàng hôn.",
        "Các bạn nhỏ dùng xô nhựa xây những tòa tháp cao từ cát biển ẩm."
    ], ["white sand", "sand castle", "in the sand"], "There are many sands here.", "There is a lot of sand here.", "'Sand' không đếm được, không bao giờ nói 'many sands'.", ["grit", "beach grains"], [], "'Sand' luôn không đếm được; đồ chơi xây cát gọi là 'sandcastle'."),
    ("A1", "sea", "/siː/", "noun", ["travel", "science"], "The vast salty blue water covering most of Earth's surface around continents.", "biển", ["seas"], [
        "Cool salt breezes blow gently off the calm blue sea every morning.",
        "We could hear steady sea waves lapping softly from our hotel balcony."
    ], [
        "Làn gió mặn mát rượi thổi nhẹ từ vùng biển xanh yên bình mỗi sáng.",
        "Chúng tôi có thể nghe tiếng sóng biển đều đặn vỗ nhẹ từ ban công khách sạn."
    ], ["by the sea", "sea level", "deep blue sea"], "Let us swim in sea.", "Let us swim in the sea.", "Luôn dùng mạo từ xác định 'the' với 'the sea' ('swim in the sea').", ["ocean", "bay"], ["land"], "Cụm cố định luôn có 'the': 'swim in the sea', 'by the sea'."),
    ("A1", "ocean", "/ˈəʊ.ʃən/", "noun", ["science", "travel"], "One of the Earth's five vast continuous bodies of deep salt water.", "đại dương", ["oceans"], [
        "Protecting clean oceans helps whales, sea turtles, and coral reefs survive.",
        "The Pacific Ocean stretches between Asia and the western Americas."
    ], [
        "Bảo vệ đại dương sạch giúp cá voi, rùa biển và rạn san hô tồn tại.",
        "Thái Bình Dương trải dài giữa châu Á và bờ tây châu Mỹ."
    ], ["Pacific Ocean", "ocean waves", "across the ocean"], "Whales live inside a ocean.", "Whales live in the ocean.", "'Ocean' bắt đầu bằng nguyên âm và chỉ đại dương nói chung thường dùng 'in the ocean'.", ["deep sea"], ["desert"], "Nhấn âm đầu: O-cean /ˈəʊ.ʃən/, đọc chữ 'c' thành /ʃ/."),
    ("A1", "mountain", "/ˈmaʊn.tɪn/", "noun", ["travel", "science"], "A very high rocky peak rising steeply high above surrounding valleys.", "ngọn núi", ["mountains"], [
        "White morning clouds floated smoothly around green northern mountain peaks.",
        "Hikers packed warm fleece jackets before climbing the misty mountain."
    ], [
        "Mây trắng buổi sáng trôi nhẹ quanh những đỉnh núi xanh phía Bắc.",
        "Người leo núi mang theo áo khoác nỉ ấm trước khi leo ngọn núi đầy sương."
    ], ["high mountain", "climb a mountain", "in the mountains"], "Let us climb on mountain.", "Let us climb the mountain.", "Leo núi dùng 'climb the mountain' hoặc đi nghỉ vùng núi là 'in the mountains'.", ["peak", "summit"], ["valley"], "Cặp địa hình tương phản: 'mountain' (núi cao) đối lập 'valley' (thung lũng)."),
    ("A1", "storm", "/stɔːm/", "noun", ["science", "daily"], "Severe weather bringing heavy rain, strong wind, dark clouds, and thunder.", "cơn bão, dông tố", ["storms"], [
        "Keep windows latched tightly before the summer evening storm arrives.",
        "Clean cool air washes over dusty city trees right after a storm passes."
    ], [
        "Hãy cài chặt cửa sổ trước khi cơn bão tối mùa hè ập tới.",
        "Không khí trong lành mát mẻ rửa sạch bụi trên cây xanh thành phố ngay sau khi cơn bão đi qua."
    ], ["heavy storm", "snowstorm", "during a storm"], "Rain fell on the storm.", "Rain fell during the storm.", "Xảy ra trong suốt cơn bão dùng 'during the storm' hoặc 'in the storm'.", ["tempest", "gale"], ["calm", "sunshine"], "Ghép tự nhiên: 'rainstorm' (bão mưa), 'snowstorm' (bão tuyết), 'thunderstorm' (dông sét)."),
    ("A1", "fog", "/fɒɡ/", "noun", ["daily", "travel"], "Thick white low clouds floating right above ground or roads making it hard to see.", "sương mù", [], [
        "Morning fog lingered softly over the green rice fields until eight.",
        "Cars switch on yellow headlights slowly whenever thick fog covers bridges."
    ], [
        "Sương mù buổi sáng giăng nhẹ trên những cánh đồng lúa xanh cho tới tám giờ.",
        "Ô tô bật đèn vàng đi chậm bất cứ khi nào sương mù dày phủ kín cầu."
    ], ["thick fog", "morning fog", "through the fog"], "There are many fog today.", "There is heavy fog today.", "'Fog' không đếm được; nói độ dày của sương mù dùng 'thick/heavy fog'.", ["mist", "haze"], ["clear sky"], "Tính từ mô tả trời nhiều sương mù là 'foggy' (nhân đôi g: 'foggy day')."),
    ("A1", "sunshine", "/ˈsʌn.ʃaɪn/", "noun", ["daily"], "Warm bright natural light shining directly from the sun on clear days.", "ánh nắng mặt trời", [], [
        "Golden winter sunshine warmed students eating lunch on park benches.",
        "Open wide curtains to let cheerful morning sunshine fill the study room."
    ], [
        "Ánh nắng mùa đông vàng dịu sưởi ấm những sinh viên đang ăn trưa trên ghế công viên.",
        "Mở rộng rèm cửa để ánh nắng sáng rực rỡ tràn vào phòng học."
    ], ["warm sunshine", "bright sunshine", "in the sunshine"], "The sunshines is warm today.", "The sunshine is warm today.", "'Sunshine' không đếm được nên không bao giờ thêm '-s'.", ["sunlight", "daylight"], ["darkness", "shadow"], "Ghép dễ nhớ: 'sun' (mặt trời) + 'shine' (chiếu sáng) = ánh nắng."),
    ("A1", "season", "/ˈsiː.zən/", "noun", ["daily", "science"], "One of the four main weather periods dividing a year: spring, summer, autumn, or winter.", "mùa (trong năm)", ["seasons"], [
        "Autumn is my favorite season because clear breezes make walking joyful.",
        "Northern Vietnam experiences four distinct weather seasons each year."
    ], [
        "Mùa thu là mùa yêu thích của tôi vì làn gió trong lành giúp việc đi bộ thật dễ chịu.",
        "Miền Bắc Việt Nam trải qua bốn mùa thời tiết rõ rệt mỗi năm."
    ], ["dry season", "rainy season", "four seasons"], "Vietnam has two main season.", "Vietnam has two main seasons.", "Sau số từ 'two' chia danh từ số nhiều 'seasons'.", ["period", "quarter"], [], "4 mùa chuẩn: 'spring' (xuân), 'summer' (hạ), 'autumn/fall' (thu), 'winter' (đông)."),
    ("A1", "spring", "/sprɪŋ/", "noun", ["daily"], "The mild blossoming season between cold winter and warm summer.", "mùa xuân", ["springs"], [
        "Fresh green buds and pink blossoms open everywhere in early spring.",
        "Cool gentle breezes make spring ideal for morning bike rides."
    ], [
        "Chồi non xanh tươi và hoa đào hồng nở rộ khắp nơi vào đầu mùa xuân.",
        "Làn gió nhẹ mát dịu khiến mùa xuân thật lý tưởng để đạp xe buổi sáng."
    ], ["in spring", "spring blossom", "early spring"], "Trees bloom on spring.", "Trees bloom in spring.", "Trước tên các mùa dùng giới từ 'in' ('in spring').", ["springtime"], ["autumn", "winter"], "'Spring' còn có nghĩa khác là con suối nước ngọt hoặc cái lò xo."),
    ("A1", "summer", "/ˈsʌm.ər/", "noun", ["daily"], "The warmest brightest season of the year between spring and autumn.", "mùa hè", ["summers"], [
        "Students enjoy coastal swimming and ice cream during long summer holidays.",
        "Carry plenty of cool water when hiking under hot July summer sun."
    ], [
        "Học sinh thích tắm biển và ăn kem trong kỳ nghỉ hè dài.",
        "Hãy mang đủ nước mát khi leo núi dưới cái nắng mùa hè tháng Bảy."
    ], ["summer holiday", "in summer", "hot summer"], "I swim in the summers.", "I swim in summer.", "Khi nói chung theo mùa chỉ dùng số ít 'in summer' hoặc 'in the summer'.", ["summertime"], ["winter"], "Nước đôi mùa nghỉ: 'summer holiday' (Anh-Anh), 'summer vacation' (Anh-Mỹ)."),
    ("A1", "winter", "/ˈwɪn.tər/", "noun", ["daily"], "The coldest season of the year between autumn and spring.", "mùa đông", ["winters"], [
        "Cozy woolen hats and hot cocoa feel wonderful on crisp winter nights.",
        "Pine trees stay bright evergreen even through snowy winter months."
    ], [
        "Những chiếc mũ len ấm và ca cao nóng mang lại cảm giác tuyệt vời trong đêm đông se lạnh.",
        "Cây thông vẫn giữ màu xanh tươi suốt những tháng mùa đông có tuyết."
    ], ["winter coat", "in winter", "cold winter"], "Snow falls on winter.", "Snow falls in winter.", "Dùng giới từ 'in' cho mùa: 'in winter'.", ["wintertime", "frost season"], ["summer"], "Kết hợp chuẩn theo chủ đề: 'winter theme' (giao diện mùa đông), 'winter solstice'."),
    ("A1", "north", "/nɔːθ/", "noun", ["travel"], "The compass direction facing toward the top of a standard map, opposite south.", "hướng bắc, miền bắc", [], [
        "Cool dry winds blow down from the north every late November.",
        "Our map shows the ancient mountain town forty kilometers north of here."
    ], [
        "Gió khô mát thổi từ phương bắc xuống mỗi cuối tháng Mười Một.",
        "Bản đồ chỉ thị trấn núi cổ nằm cách đây bốn mươi ki-lô-mét về phía bắc."
    ], ["in the north", "north wind", "go north"], "Hanoi is in north of Vietnam.", "Hanoi is in the north of Vietnam.", "Khi đứng làm danh từ chỉ phương hướng cần mạo từ 'the': 'in the north of...'.", ["northern side"], ["south"], "Đọc âm cuối /θ/ thè nhẹ lưỡi: 'north' đối lập 'south'."),
    ("A1", "south", "/saʊθ/", "noun", ["travel"], "The compass direction opposite north toward the bottom of a standard map.", "hướng nam, miền nam", [], [
        "Warm sunny breezes stay mild throughout winter in the south.",
        "Wild birds fly south every autumn seeking warmer lakes."
    ], [
        "Những làn gió nắng ấm giữ nhiệt độ dễ chịu suốt mùa đông ở miền nam.",
        "Chim hoang dã bay về phương nam mỗi mùa thu để tìm các hồ nước ấm hơn."
    ], ["in the south", "fly south", "South East Asia"], "They moved to the southly.", "They moved to the south.", "Dùng danh từ 'to the south' hoặc tính từ 'southern', không tạo từ 'southly'.", ["southern side"], ["north"], "'North' (bắc), 'south' (nam) — dùng 'in the south of' hoặc động từ + 'south'."),
    ("A1", "west", "/west/", "noun", ["travel"], "The compass direction where the evening sun sets below the horizon.", "hướng tây, miền tây", [], [
        "Warm orange sunlight glows across the lake toward the west at sunset.",
        "Walk three blocks west from the hotel to find the flower market."
    ], [
        "Ánh nắng cam ấm áp rực rỡ ngang mặt hồ về phía tây lúc hoàng hôn.",
        "Đi bộ ba dãy nhà về hướng tây từ khách sạn để tìm chợ hoa."
    ], ["in the west", "go west", "west side"], "Sun sets in west.", "The sun sets in the west.", "Nhớ gắn 'the' cho cả mặt trời lẫn phương hướng: 'The sun sets in the west'.", ["sunset direction"], ["east"], "Đông-Tây dễ nhớ: 'East' (mặt trời mọc), 'West' (mặt trời lặn)."),
    ("A1", "world", "/wɜːld/", "noun", ["general", "science"], "The entire planet Earth along with all its countries, oceans, and people.", "thế giới", ["worlds"], [
        "English connects friendly learners from dozens of countries around the world.",
        "Clean oceans help keep every corner of our shared world healthy."
    ], [
        "Tiếng Anh kết nối những người học thân thiện từ hàng chục quốc gia trên khắp thế giới.",
        "Đại dương sạch giúp giữ cho mọi ngóc ngách của thế giới chúng ta khỏe mạnh."
    ], ["around the world", "all over the world", "world map"], "People in the world is friendly.", "People around the world are friendly.", "Dùng cụm tự nhiên 'around the world' và nhớ 'people' đi với 'are'.", ["globe", "earth"], [], "Cụm vàng luôn có 'the': 'in the world', 'around the world', 'all over the world'."),
    ("A1", "country", "/ˈkʌn.tri/", "noun", ["travel", "general"], "A nation with its own government, borders, flag, and culture, or open rural land.", "đất nước, quốc gia, vùng quê", ["countries"], [
        "Travelling across a new country teaches rich food and language traditions.",
        "Many countries work together to protect coastal wildlife."
    ], [
        "Du lịch qua một đất nước mới dạy ta nhiều nét truyền thống ẩm thực và ngôn ngữ.",
        "Nhiều quốc gia hợp tác cùng nhau để bảo vệ động vật hoang dã ven biển."
    ], ["home country", "in the country", "foreign country"], "Seven country joined the fair.", "Seven countries joined the fair.", "Phụ âm + '-y' sang số nhiều đổi thành '-ies': 'countries'.", ["nation", "state"], ["city"], "'In the country' (không 's') còn mang nghĩa ở vùng nông thôn yên bình."),
    ("A1", "village", "/ˈvɪl.ɪdʒ/", "noun", ["travel", "daily"], "A small quiet group of homes and farms in the countryside.", "ngôi làng", ["villages"], [
        "Smoke rose gently above cozy stone chimneys across the mountain village.",
        "Every village along the river sells fresh bamboo baskets."
    ], [
        "Khói bốc nhẹ lên từ những ống khói đá ấm cúng khắp ngôi làng vùng núi.",
        "Mỗi ngôi làng dọc bờ sông đều bán những chiếc giỏ tre tươi mới."
    ], ["small village", "fishing village", "hometown village"], "She lives at a small village.", "She lives in a small village.", "Sống trong làng/thành phố dùng giới từ 'in': 'live in a small village'.", ["hamlet", "settlement"], ["city", "metropolis"], "Thang quy mô dân cư: 'village' (làng) < 'town' (thị trấn) < 'city' (thành phố)."),
    ("A1", "town", "/taʊn/", "noun", ["travel", "daily"], "A lively community larger than a village yet smaller than a major city.", "thị trấn, phố", ["towns"], [
        "Lanterns illuminate the historic riverside town every evening from six.",
        "Walk downtown in ten minutes to reach the train station."
    ], [
        "Đèn lồng thắp sáng khu phố cổ ven sông mỗi tối từ sáu giờ.",
        "Đi bộ mười phút vào trung tâm thị trấn là tới nhà ga."
    ], ["hometown", "old town", "small town"], "Let us walk to down town.", "Let us walk downtown.", "'Downtown' viết liền và không dùng 'to' phía trước ('go/walk downtown').", ["municipality", "borough"], ["countryside"], "'Hometown' = quê hương; 'old town' = phố cổ."),

    # --- Body, Health, Core Verbs & Adjectives (remaining to reach 270+) ---
    ("A1", "tooth", "/tuːθ/", "noun", ["daily"], "One of the hard white bone-like pieces inside your mouth used for biting food.", "cái răng", ["teeth"], [
        "Brush every tooth gently for two minutes after breakfast and before sleep.",
        "Eating crunchy fresh apples helps keep healthy teeth clean."
    ], [
        "Chải nhẹ từng chiếc răng trong hai phút sau bữa sáng và trước khi ngủ.",
        "Ăn táo tươi giòn giúp giữ hàm răng khỏe mạnh sạch sẽ."
    ], ["brush your teeth", "sweet tooth", "toothache"], "Brush your tooths twice daily.", "Brush your teeth twice daily.", "Số nhiều bất quy tắc của 'tooth' là 'teeth' (giống 'foot -> feet').", ["molar", "incisor"], [], "Nhớ đôi -oo- -> -ee-: 1 'tooth' -> 32 'teeth'; 1 'foot' -> 2 'feet'."),
    ("A1", "nose", "/nəʊz/", "noun", ["daily"], "The raised part centered on your face used for breathing and smelling scents.", "cái mũi", ["noses"], [
        "Cold mountain air felt crisp when breathing slowly through the nose.",
        "Warm cinnamon bread smelled wonderful even before opening the bakery door."
    ], [
        "Không khí núi lạnh mang cảm giác trong lành khi hít thở chậm qua mũi.",
        "Bánh mì quế ấm tỏa hương thơm phức ngay cả trước khi mở cửa tiệm bánh."
    ], ["runny nose", "blow your nose", "under one's nose"], "She has small nose.", "She has a small nose.", "Danh từ đếm được số ít 'nose' cần mạo từ 'a' ('has a small nose').", ["snout", "nostril"], [], "'A runny nose' = sổ mũi; 'blow your nose' = hỉ mũi."),
    ("A1", "neck", "/nek/", "noun", ["daily"], "The narrow body column connecting your head safely to your shoulders.", "cái cổ", ["necks"], [
        "Wrap a warm knitted scarf around your neck on freezing windy mornings.",
        "Stretch your stiff neck gently after reading on a laptop for two hours."
    ], [
        "Quàng chiếc khăn len ấm quanh cổ vào những buổi sáng gió lạnh buốt.",
        "Thả lỏng nhẹ vùng cổ bị mỏi sau khi đọc trên máy tính xách tay suốt hai tiếng."
    ], ["sore neck", "around the neck", "neck and neck"], "Turn neck slowly left.", "Turn your neck slowly left.", "Bộ phận cơ thể trong tiếng Anh luôn kèm tính từ sở hữu: 'your neck'.", ["throat column"], [], "'Neck and neck' = bám đuổi sát nút ngang ngửa nhau."),
    ("A1", "shoulder", "/ˈʃəʊl.dər/", "noun", ["daily"], "One of the two upper side joints where your arms meet your back and neck.", "bờ vai", ["shoulders"], [
        "Carry heavy school backpacks evenly across both shoulders.",
        "Warm rain dripped lightly onto his wool jacket shoulder."
    ], [
        "Đeo ba lô đi học nặng đều lên cả hai vai.",
        "Mưa bụi nhẹ rơi xuống bờ vai chiếc áo khoác len của anh ấy."
    ], ["broad shoulders", "shoulder bag", "tap on the shoulder"], "Carry bag on one shoulders.", "Carry the bag on one shoulder.", "Sau 'one' dùng danh từ số ít 'shoulder'.", ["upper arm joint"], [], "Chú ý chữ 'ou' đọc /əʊ/: SHOUL-der /ˈʃəʊl.dər/."),
    ("A1", "knee", "/niː/", "noun", ["daily"], "The middle bending joint connecting your upper thigh and lower leg.", "đầu gối", ["knees"], [
        "Bend both knees slightly before lifting heavy cardboard boxes off the floor.",
        "Wear soft knee pads when learning to skate smoothly at the park."
    ], [
        "Khuỵu nhẹ cả hai đầu gối trước khi nhấc các thùng các-tông nặng khỏi sàn nhà.",
        "Hãy đeo bảo vệ đầu gối mềm khi tập trượt pa-tanh êm tại công viên."
    ], ["bend your knees", "knee injury", "on one's knees"], "My left k-nee hurts.", "My left knee hurts.", "Chữ 'k' đứng đầu trước 'n' là âm câm hoàn toàn: đọc /niː/.", ["leg joint"], [], "Âm 'k' câm trước 'n': 'knee' /niː/, giống 'know' /nəʊ/ và 'knife' /naɪf/."),
    ("A1", "toe", "/təʊ/", "noun", ["daily"], "One of the five movable small digits at the front tip of your foot.", "ngón chân", ["toes"], [
        "Wiggle cold toes inside thick warm woolen socks after skating.",
        "Check roomy shoe space at the big toe before buying running sneakers."
    ], [
        "Cử động các ngón chân lạnh bên trong đôi tất len dày ấm sau khi trượt băng.",
        "Kiểm tra khoảng rộng ở mũi ngón chân cái trước khi mua giày chạy bộ."
    ], ["big toe", "head to toe", "on tiptoe"], "Humans have ten toe.", "Humans have ten toes.", "Mười ngón dùng số nhiều 'toes'.", ["foot digit"], ["finger"], "Phân biệt rõ: 'fingers' (ngón tay) vs 'toes' (ngón chân); 'from head to toe' = từ đầu đến chân."),
    ("A1", "stomach", "/ˈstʌm.ək/", "noun", ["daily", "science"], "The soft inner organ below your ribs where eaten food is digested.", "dạ dày, bụng", ["stomachs"], [
        "Warm ginger tea calms an upset stomach after a late rainy dinner.",
        "Avoid drinking icy soda on an empty stomach early in the morning."
    ], [
        "Trà gừng ấm làm dịu chiếc bụng khó chịu sau bữa tối muộn ngày mưa.",
        "Tránh uống nước ngọt có ga lạnh khi bụng đói vào sáng sớm."
    ], ["empty stomach", "stomachache", "full stomach"], "Eat breakfast on empty stomach.", "Eat breakfast, not on an empty stomach.", "Cụm cố định cần mạo từ 'an': 'on an empty stomach' (lúc bụng rỗng).", ["belly", "abdomen"], [], "Chữ '-ch' cuối của 'stomach' phát âm là /k/: /ˈstʌm.ək/."),
    ("A1", "skin", "/skɪn/", "noun", ["daily", "science"], "The smooth outer layer covering the entire human body or fruit surface.", "da, vỏ mỏng", ["skins"], [
        "Apply gentle lotion so cold dry winter winds do not crack your skin.",
        "Wash thin apple skin cleanly under cool water before biting in."
    ], [
        "Thoa kem dưỡng dịu nhẹ để gió mùa đông hanh khô không làm nứt nẻ da.",
        "Rửa sạch vỏ táo mỏng dưới nước mát trước khi cắn."
    ], ["dry skin", "soft skin", "skin care"], "Drink water for healthy skins.", "Drink water for healthy skin.", "Khi nói làn da nói chung dùng dạng không đếm được 'skin'.", ["peel", "hide"], [], "Nhớ cụm chăm sóc bản thân: 'skincare' (chăm sóc da)."),
    ("A1", "blood", "/blʌd/", "noun", ["science", "daily"], "The bright red liquid flowing smoothly through veins inside living bodies.", "máu", [], [
        "Healthy hearts pump fresh blood gently through every part of the body.",
        "Daily brisk walking supports steady blood flow and warm hands."
    ], [
        "Trái tim khỏe mạnh bơm máu tươi đều đặn tới mọi bộ phận trong cơ thể.",
        "Đi bộ nhanh hằng ngày hỗ trợ tuần hoàn máu ổn định và giúp tay ấm."
    ], ["blood test", "blood pressure", "fresh blood"], "Many bloods help patients.", "A lot of blood helps patients.", "'Blood' luôn không đếm được và đọc '-oo-' thành /ʌ/ giống 'flood'.", ["circulation fluid"], [], "Chú ý phát âm đặc biệt: '-oo-' trong 'blood' đọc /blʌd/, không đọc /uː/."),
    ("A1", "sick", "/sɪk/", "adjective", ["daily"], "Feeling unwell with a cold, fever, cough, or upset stomach.", "ốm, bệnh", ["sicker", "sickest"], [
        "Rest calmly at home and drink warm soup whenever you feel sick.",
        "Classmates sent a cheerful card to wish our sick friend quick recovery."
    ], [
        "Hãy nghỉ ngơi yên tĩnh ở nhà và ăn súp ấm bất cứ khi nào bạn thấy mệt ốm.",
        "Các bạn cùng lớp gửi tấm thiệp vui vẻ chúc người bạn đang ốm mau khỏe lại."
    ], ["feel sick", "sick leave", "get sick"], "He is sicking today.", "He is sick today.", "'Sick' là tính từ nên không thêm '-ing' thành 'sicking'.", ["ill", "unwell"], ["healthy", "well"], "'Sick' (Anh-Mỹ hay dùng) gần nghĩa với 'ill' (Anh-Anh hay dùng)."),
    ("A1", "tired", "/ˈtaɪəd/", "adjective", ["daily"], "Needing sleep or quiet rest after working, studying, or running hard.", "mệt mỏi", [], [
        "Take a short nap whenever your eyes feel tired from screen glare.",
        "Tired hikers smiled gratefully upon seeing warm cafe lights ahead."
    ], [
        "Hãy chợp mắt ngắn bất cứ khi nào mắt bạn thấy mỏi vì ánh sáng màn hình.",
        "Những người leo núi mệt mỏi mỉm cười biết ơn khi thấy ánh đèn quán cà phê ấm phía trước."
    ], ["feel tired", "tired of", "get tired"], "The trip was very tired.", "The trip was very tiring.", "Người cảm thấy mệt dùng '-ed' ('I am tired'), còn sự vật gây mệt dùng '-ing' ('The trip is tiring').", ["sleepy", "exhausted"], ["energetic", "fresh"], "Cặp phân từ hay nhầm: 'tired' (người bị mệt) vs 'tiring' (việc gây mệt)."),
    ("A1", "pain", "/peɪn/", "noun", ["daily"], "An unpleasant physical ache in your back, tooth, head, or leg.", "cơn đau, nỗi đau", ["pains"], [
        "Tell the doctor gently right away if sharp knee pain lasts two days.",
        "Warm stretches ease mild shoulder pain after long typing sessions."
    ], [
        "Hãy báo nhẹ với bác sĩ ngay nếu cơn đau đầu gối nhói kéo dài hai ngày.",
        "Những động tác giãn cơ ấm làm dịu cơn đau vai nhẹ sau buổi gõ máy dài."
    ], ["back pain", "in pain", "ease pain"], "I feel a pain on my back.", "I have a pain in my back.", "Cơn đau nằm bên trong bộ phận cơ thể dùng 'a pain in my back/leg'.", ["ache", "soreness"], ["comfort", "relief"], "Ghép phổ biến cho cơn đau: 'headache' (đau đầu), 'toothache' (đau răng), 'back pain'."),
    ("A1", "rest", "/rest/", "noun", ["daily"], "Quiet calm time spent sitting or sleeping so body and mind recover.", "sự nghỉ ngơi", ["rests"], [
        "Give your tired voice gentle rest after practicing thirty minutes aloud.",
        "Ten minutes of quiet rest helps learners stay sharp before round two."
    ], [
        "Hãy để giọng nói đang mỏi được nghỉ ngơi nhẹ nhàng sau ba mươi phút luyện đọc to.",
        "Mười phút nghỉ ngơi yên tĩnh giúp người học tỉnh táo trước vòng hai."
    ], ["take a rest", "get some rest", "bed rest"], "Let us make a short rest.", "Let us take a short rest.", "Nghỉ ngơi dùng cụm 'take a rest' hoặc 'have a rest', không dùng 'make'.", ["break", "relaxation"], ["work"], "'The rest of...' còn có nghĩa là 'phần còn lại của...'."),
    ("A1", "ask", "/ɑːsk/", "verb", ["general", "daily"], "To speak a question to someone, or politely request help or items.", "hỏi, nhờ, yêu cầu", ["asks", "asked", "asking"], [
        "Never feel shy to ask your teacher when a grammar rule seems unclear.",
        "Polite travellers ask for directions clearly near the station information desk."
    ], [
        "Đừng bao giờ ngại hỏi giáo viên khi một quy tắc ngữ pháp chưa rõ ràng.",
        "Du khách lịch sự hỏi đường rõ ràng gần quầy thông tin nhà ga."
    ], ["ask a question", "ask for help", "ask politely"], "She asked to me a question.", "She asked me a question.", "Không chèn 'to' sau 'ask': 'ask someone', và hỏi xin thứ gì dùng 'ask for + N'.", ["inquire", "request"], ["answer", "reply"], "Ghi nhớ cấu trúc: 'ask someone a question' (không to) và 'ask FOR help' (có for)."),
    ("A1", "tell", "/tel/", "verb", ["general", "daily"], "To give information, a story, or spoken instructions directly to someone.", "kể, nói với ai", ["tells", "told", "telling"], [
        "Could you tell me which platform the early morning train leaves from?",
        "Grandmother told two funny village stories beside the warm stove."
    ], [
        "Bạn có thể cho tôi biết chuyến tàu sáng sớm rời từ sân ga nào không?",
        "Bà kể hai câu chuyện làng quê hài hước bên cạnh bếp lửa ấm."
    ], ["tell a story", "tell the truth", "tell someone"], "Tell to him the truth.", "Tell him the truth.", "'Tell' luôn đi trực tiếp với người nghe ('tell me/him'), tuyệt đối không chèn 'to'.", ["inform", "narrate"], ["listen"], "Phân biệt: 'say + lời nói' ('say hello') vs 'tell + người nghe' ('tell me')."),
    ("A1", "say", "/seɪ/", "verb", ["general", "daily"], "To speak words aloud to express an idea, greeting, or brief reply.", "nói, phát biểu", ["says", "said", "saying"], [
        "Say each short English greeting clearly at a relaxed natural speed.",
        "What did the hotel receptionist say about our check-in time?"
    ], [
        "Hãy nói rõ từng câu chào tiếng Anh ngắn ở tốc độ tự nhiên thoải mái.",
        "Nhân viên lễ tân khách sạn đã nói gì về giờ nhận phòng của chúng ta?"
    ], ["say hello", "say thank you", "say clearly"], "He said me he was tired.", "He told me he was tired.", "'Say' không nhận tân ngữ chỉ người trực tiếp; dùng 'say to me' hoặc 'tell me'.", ["speak", "utter"], ["keep quiet"], "Bất quy tắc đặc biệt cách đọc: 'say' /seɪ/, quá khứ 'said' /sed/, ngôi 3 'says' /sez/."),
    ("A1", "talk", "/tɔːk/", "verb", ["daily", "general"], "To exchange friendly thoughts and ideas with another person in conversation.", "nói chuyện, trò chuyện", ["talks", "talked", "talking"], [
        "Friends love to talk warmly over hot chocolate on snowy weekends.",
        "Talk with your study partner for five minutes using today's new phrases."
    ], [
        "Bạn bè thích trò chuyện ấm áp bên tách sô-cô-la nóng vào cuối tuần có tuyết.",
        "Hãy trò chuyện với bạn học năm phút bằng những cụm từ mới hôm nay."
    ], ["talk to", "talk about", "small talk"], "They talked the weather.", "They talked about the weather.", "'Talk' là nội động từ: nói chuyện với ai dùng 'talk to/with', nói về chủ đề gì dùng 'talk about'.", ["chat", "converse"], ["stay silent"], "Chữ 'l' trong 'talk' và 'walk' hoàn toàn câm: đọc /tɔːk/, /wɔːk/."),
    ("A1", "show", "/ʃəʊ/", "verb", ["general", "daily"], "To let someone see an object, photo, or clear example step by step.", "cho xem, chỉ cho thấy", ["shows", "showed", "shown", "showing"], [
        "Show your friendly teacher how you fixed the tricky sentence mistake.",
        "Blue highway signs show drivers clear distances to the next town."
    ], [
        "Hãy chỉ cho giáo viên thân thiện xem cách bạn sửa lỗi câu khó đó.",
        "Biển báo cao tốc màu xanh chỉ cho tài xế khoảng cách rõ ràng tới thị trấn kế tiếp."
    ], ["show around", "show how", "show up"], "Show to me your notebook.", "Show me your notebook.", "Dùng 'show someone something' hoặc 'show something to someone'.", ["display", "demonstrate"], ["hide"], "3 dạng bất quy tắc: show -> showed -> shown."),
    ("A1", "make", "/meɪk/", "verb", ["general", "daily"], "To create, cook, or build something new, or cause a feeling.", "làm, chế tạo, tạo ra", ["makes", "made", "making"], [
        "Let us make two warm mugs of ginger tea before starting grammar review.",
        "Clear colorful examples make unfamiliar words easy to remember."
    ], [
        "Hãy pha hai cốc trà gừng ấm trước khi bắt đầu ôn ngữ pháp.",
        "Ví dụ rõ ràng sinh động khiến các từ lạ trở nên dễ nhớ."
    ], ["make dinner", "make a mistake", "make friends"], "Don't do a mistake again.", "Don't make a mistake again.", "Luôn dùng collocation 'make a mistake' và 'make a decision', không dùng 'do'.", ["create", "produce"], ["destroy", "break"], "Phân biệt vàng A1: 'do homework / housework' vs 'make a mistake / make breakfast'."),
    ("A1", "get", "/ɡet/", "verb", ["general", "daily"], "To receive, buy, become, or arrive at a place.", "nhận được, lấy, trở nên", ["gets", "got", "gotten", "getting"], [
        "Take a short stretch whenever your legs get stiff from sitting.",
        "What time did your cousin get home from the airport last night?"
    ], [
        "Hãy đứng vươn vai ngắn bất cứ khi nào chân bạn thấy mỏi vì ngồi.",
        "Tối qua em họ bạn về tới nhà từ sân bay lúc mấy giờ?"
    ], ["get up", "get home", "get ready"], "When did you get to home?", "When did you get home?", "Không dùng giới từ 'to' giữa 'get' và 'home': nói thẳng 'get home'.", ["obtain", "receive"], ["lose", "give"], "Cụm hay dùng: 'get up' (thức dậy), 'get ready' (chuẩn bị sẵn sàng), 'get home' (về nhà)."),
    ("A1", "take", "/teɪk/", "verb", ["general", "daily"], "To hold and carry something, use transport, or need an amount of time.", "cầm, lấy, đi (xe), mất (thời gian)", ["takes", "took", "taken", "taking"], [
        "It takes twenty minutes by bus to reach the riverside bookshop.",
        "Take your warm scarf along because wind cools down after sunset."
    ], [
        "Đi xe buýt mất hai mươi phút để tới hiệu sách ven sông.",
        "Hãy mang theo chiếc khăn ấm vì gió lạnh xuống sau lúc mặt trời lặn."
    ], ["take a photo", "take time", "take off"], "It takes me ten minute.", "It takes me ten minutes.", "Sau số 'ten' chia số nhiều 'minutes' trong cấu trúc 'It takes [ai] [thời gian] to V'.", ["grab", "carry"], ["give", "leave"], "Bất quy tắc: take -> took -> taken; rất nhiều collocation: 'take a break', 'take a bus'."),
    ("A1", "put", "/pʊt/", "verb", ["daily", "general"], "To move or place an object smoothly into a specific position.", "đặt, để", ["puts", "putting"], [
        "Put your sharpened pencils neatly back inside the pencil case.",
        "She put warm honey inside two cups of herbal tea."
    ], [
        "Hãy cất gọn những cây bút chì đã gọt trở lại vào hộp bút.",
        "Cô ấy đã cho mật ong ấm vào hai tách trà thảo mộc."
    ], ["put on", "put away", "put down"], "Yesterday he putted it here.", "Yesterday he put it here.", "Động từ bất quy tắc đặc biệt: cả 3 dạng hiện tại, quá khứ và V3 đều giữ nguyên 'put - put - put'.", ["place", "set"], ["remove", "take"], "Cụm động từ đối lập: 'put on' (mặc vào) vs 'take off' (cởi ra)."),
    ("A1", "send", "/send/", "verb", ["technology", "daily"], "To cause a message, email, parcel, or letter to travel to someone else.", "gửi đi", ["sends", "sent", "sending"], [
        "Send your polite meeting email only after checking every spelling mark.",
        "We sent warm winter greeting cards to cousins living abroad."
    ], [
        "Chỉ gửi email hẹn họp lịch sự sau khi đã kiểm tra từng lỗi chính tả.",
        "Chúng tôi đã gửi thiệp chúc mùa đông ấm áp tới anh chị em họ ở nước ngoài."
    ], ["send an email", "send a message", "send back"], "Yesterday I sended the file.", "Yesterday I sent the file.", "Quá khứ đơn và V3 của 'send' đổi '-d' thành '-t': 'sent'.", ["mail", "dispatch"], ["receive"], "Bất quy tắc đuôi -nd -> -nt: send -> sent -> sent; spend -> spent; lend -> lent."),
    ("A1", "wait", "/weɪt/", "verb", ["daily", "travel"], "To stay calmly in one place until someone arrives or something happens.", "chờ đợi", ["waits", "waited", "waiting"], [
        "Wait right beside the library fountain while I lock the bicycles.",
        "Patients did not wait long before the friendly nurse called their names."
    ], [
        "Hãy đợi ngay cạnh đài phun nước thư viện trong lúc tôi khóa xe đạp.",
        "Bệnh nhân không phải đợi lâu trước khi cô y tá thân thiện gọi tên."
    ], ["wait for", "wait a minute", "can't wait"], "I am waiting you outside.", "I am waiting for you outside.", "Đợi ai/cái gì bắt buộc có giới từ 'for': 'wait FOR someone/something'.", ["stay", "pause"], ["leave", "hurry"], "Nhớ luôn đi với 'for': 'wait for the bus' (nhưng không dùng 'wait the bus')."),
    ("A1", "stay", "/steɪ/", "verb", ["daily", "travel"], "To remain in the same place or state instead of leaving.", "ở lại, giữ nguyên", ["stays", "stayed", "staying"], [
        "Stay calm and breathe evenly if you forget a word mid-sentence.",
        "Travellers chose to stay two extra nights at the peaceful coastal hotel."
    ], [
        "Hãy giữ bình tĩnh và thở đều nếu bạn quên một từ giữa câu nói.",
        "Du khách chọn ở lại thêm hai đêm tại khách sạn ven biển yên bình."
    ], ["stay home", "stay calm", "stay healthy"], "She staied at home yesterday.", "She stayed at home yesterday.", "Nguyên âm + '-y' chia quá khứ chỉ thêm '-ed': 'stayed' (không đổi sang '-ied').", ["remain", "lodge"], ["leave", "go"], "Học luôn 2 mẫu: 'stay at home' (ở nhà) và 'stay + tính từ' ('stay calm/healthy')."),
    ("A1", "live", "/lɪv/", "verb", ["daily"], "To have your home in a particular town or house, or stay alive.", "sống, sinh sống", ["lives", "lived", "living"], [
        "My grandparents live happily inside a sunlit wooden house near Da Lat.",
        "Fresh ocean turtles live around clean coral islands."
    ], [
        "Ông bà tôi sống hạnh phúc trong ngôi nhà gỗ đầy nắng gần Đà Lạt.",
        "Rùa biển sống quanh những hòn đảo san hô sạch đẹp."
    ], ["live in", "live near", "live together"], "I am living in Hue permanently.", "I live in Hue permanently.", "Chỗ ở lâu dài cố định dùng thì Hiện tại đơn ('live'), không dùng tiếp diễn trừ khi tạm thời.", ["reside", "dwell"], ["die"], "Đọc /lɪv/ khi là động từ (sống), đọc /laɪv/ khi là tính từ (trực tiếp: live stream)."),
    ("A1", "move", "/muːv/", "verb", ["daily", "general"], "To change physical position, or relocate your home to a new street or city.", "di chuyển, chuyển nhà", ["moves", "moved", "moving"], [
        "Carefully move the heavy glass vase away from the edge of the desk.",
        "Their family plans to move closer to the primary school next summer."
    ], [
        "Hãy cẩn thận di chuyển chiếc bình thủy tinh nặng ra xa mép bàn.",
        "Gia đình họ dự định chuyển nhà tới gần trường tiểu học vào mùa hè tới."
    ], ["move on", "move in", "move slowly"], "Don't move to the chair.", "Don't move the chair.", "Di chuyển đồ vật nào đó dùng trực tiếp ngoại động từ 'move + vật' (không cần 'to').", ["shift", "relocate"], ["stay", "stop"], "Ghép hay dùng: 'move in' (dọn vào ở), 'move out' (dọn đi), 'move on' (tiếp tục bước tới)."),
    ("A1", "stop", "/stɒp/", "verb", ["daily", "travel"], "To finish moving or doing an action, or pause at a bus station.", "dừng lại, ngừng", ["stops", "stopped", "stopping"], [
        "City buses stop right outside the museum gate every fifteen minutes.",
        "Stop checking phone notifications for twenty minutes while reading aloud."
    ], [
        "Xe buýt thành phố dừng ngay bên ngoài cổng bảo tàng mỗi mười lăm phút.",
        "Hãy ngừng xem thông báo điện thoại trong hai mươi phút khi đang luyện đọc to."
    ], ["stop doing", "bus stop", "nonstop"], "Stop to talk during quiz.", "Stop talking during the quiz.", "'Stop + V-ing' = dừng hẳn việc đang làm; 'stop to V' = dừng lại ĐỂ làm việc khác.", ["halt", "cease"], ["start", "begin"], "Cặp hay thi: 'stop smoking' (bỏ thuốc hẳn) vs 'stop to drink water' (dừng chân để uống nước)."),
    ("A1", "start", "/stɑːt/", "verb", ["general", "daily"], "To begin an activity, engine, lesson, or new habit.", "bắt đầu, khởi động", ["starts", "started", "starting"], [
        "Start every morning calmly with five new words and one glass of water.",
        "The evening music festival starts promptly at seven thirty."
    ], [
        "Hãy bắt đầu mỗi buổi sáng nhẹ nhàng bằng năm từ mới và một ly nước lọc.",
        "Lễ hội âm nhạc buổi tối bắt đầu đúng bảy giờ rưỡi."
    ], ["start with", "get started", "start early"], "Let us start to learn now.", "Let us start learning now.", "'Start' dùng được với cả 'V-ing' và 'to V', đều tự nhiên (ưu tiên V-ing trong thói quen).", ["begin", "launch"], ["finish", "stop"], "Đồng nghĩa trực tiếp với 'begin' trong hầu hết ngữ cảnh A1."),
    ("A1", "finish", "/ˈfɪn.ɪʃ/", "verb", ["general", "daily"], "To complete the final part of a task, meal, or round.", "hoàn thành, kết thúc", ["finishes", "finished", "finishing"], [
        "Finish checking your spelling card before moving smoothly to the next round.",
        "She usually finishes reading one short article before bedtime."
    ], [
        "Hãy hoàn thành việc kiểm tra thẻ chính tả trước khi chuyển sang vòng tiếp theo.",
        "Cô ấy thường đọc xong một bài báo ngắn trước giờ đi ngủ."
    ], ["finish homework", "finish doing", "from start to finish"], "He finished to write email.", "He finished writing the email.", "Sau động từ 'finish' BẮT BUỘC dùng V-ing, không bao giờ dùng 'to V'.", ["complete", "end"], ["start", "begin"], "Nhớ nhóm động từ chỉ đi với V-ing: 'finish + V-ing', 'enjoy + V-ing', 'avoid + V-ing'."),
    ("A1", "turn", "/tɜːn/", "verb", ["travel", "daily"], "To change direction left or right, rotate a handle, or flip a book page.", "rẽ, quay, lật (trang)", ["turns", "turned", "turning"], [
        "Turn right at the second traffic light beside the yellow post office.",
        "Turn down loud speaker volume gently late at night."
    ], [
        "Rẽ phải ở đèn giao thông thứ hai bên cạnh bưu điện màu vàng.",
        "Vặn nhỏ âm lượng loa nhẹ nhàng vào lúc đêm khuya."
    ], ["turn left", "turn on", "turn off"], "Turn to left at corner.", "Turn left at the corner.", "Chỉ hướng rẽ nói ngắn gọn 'turn left / turn right', không chèn 'to' ở giữa.", ["spin", "rotate", "veer"], ["continue straight"], "Cụm nút điều khiển thiết bị: 'turn on' (bật), 'turn off' (tắt), 'turn up/down' (tăng/giảm)."),
    ("A1", "follow", "/ˈfɒl.əʊ/", "verb", ["general", "travel"], "To move along behind someone or obey written instructions.", "đi theo, làm theo", ["follows", "followed", "following"], [
        "Follow the bright orange arrows along the harbor path to reach the pier.",
        "Always follow simple safety instructions during chemistry experiments."
    ], [
        "Đi theo các mũi tên màu cam sáng dọc lối cảng để tới cầu tàu.",
        "Luôn tuân thủ các hướng dẫn an toàn đơn giản khi làm thí nghiệm hóa học."
    ], ["follow rules", "follow along", "as follows"], "Follow after me carefully.", "Follow me carefully.", "'Follow' đã mang nghĩa đi theo sau, không thêm 'after' gây thừa từ.", ["trail", "obey"], ["lead"], "Cặp trái nghĩa chỉ huy: 'lead' (dẫn đầu) đối lập 'follow' (đi theo sau)."),
    ("A1", "visit", "/ˈvɪz.ɪt/", "verb", ["travel", "daily"], "To go see a friend, relative, museum, or city for a short time.", "thăm, ghé thăm", ["visits", "visited", "visiting"], [
        "Tourists visit ancient lantern streets in Hoi An every warm evening.",
        "Remember to visit your grandparents regularly during school holidays."
    ], [
        "Du khách ghé thăm những con phố đèn lồng cổ kính ở Hội An mỗi buổi tối ấm áp.",
        "Hãy nhớ thường xuyên về thăm ông bà trong các kỳ nghỉ học."
    ], ["visit friends", "visit a museum", "pay a visit"], "We visited to Hue last month.", "We visited Hue last month.", "'Visit' là ngoại động từ đi thẳng với địa điểm/người ('visit Hue'), không có 'to'.", ["call on", "tour"], ["leave"], "Cảnh báo hay sai: 'visit Hue' (không to), nhưng danh từ thì dùng 'pay a visit TO Hue'."),
    ("A1", "leave", "/liːv/", "verb", ["travel", "daily"], "To depart from a home, station, or room, or leave an object behind.", "rời đi, để lại", ["leaves", "left", "leaving"], [
        "Morning express trains leave platform two promptly at seven fifteen.",
        "Never leave sharp kitchen knives near the table edge."
    ], [
        "Tàu tốc hành buổi sáng rời sân ga số hai đúng bảy giờ mười lăm.",
        "Không bao giờ để dao bếp sắc ở sát mép bàn."
    ], ["leave home", "leave for", "leave behind"], "The bus left from station.", "The bus left the station.", "Khi rời một nơi dùng 'leave + nơi đó' ('leave home/the station'); đi hướng về nơi mới mới dùng 'leave FOR Hanoi'.", ["depart", "exit"], ["arrive", "stay"], "Phân biệt: 'leave Hanoi' (rời khỏi Hà Nội) vs 'leave FOR Hanoi' (khởi hành đi Hà Nội)."),
    ("A1", "come", "/kʌm/", "verb", ["daily", "general"], "To move or travel toward the place where the speaker is located.", "đến, tới", ["comes", "came", "come", "coming"], [
        "Please come early tomorrow so we can test microphones before class.",
        "Cool sea breezes come smoothly through open balcony windows."
    ], [
        "Ngày mai vui lòng đến sớm để chúng ta kiểm tra micro trước giờ học.",
        "Làn gió biển mát rượi thổi nhẹ qua ô cửa ban công đang mở."
    ], ["come back", "come in", "come from"], "She come from Da Nang.", "She comes from Da Nang.", "Chủ ngữ số ít 'She' phải chia 'comes from' ở hiện tại đơn.", ["arrive", "approach"], ["go", "leave"], "3 dạng bất quy tắc chữ 'o - a - o': come -> came -> come."),
    ("A1", "go", "/ɡəʊ/", "verb", ["daily", "travel"], "To move or travel away from your current place toward another destination.", "đi", ["goes", "went", "gone", "going"], [
        "Students go to the clean neighborhood library right after math class.",
        "Let us go for a relaxing bike ride along the river path."
    ], [
        "Học sinh đi tới thư viện khu phố sạch sẽ ngay sau giờ học toán.",
        "Hãy cùng nhau đi đạp xe thư giãn dọc con đường ven sông."
    ], ["go home", "go out", "go shopping"], "Yesterday I go to the park.", "Yesterday I went to the park.", "Với dấu hiệu quá khứ 'yesterday', chia quá khứ bất quy tắc là 'went'.", ["head", "travel"], ["come", "stay"], "Bất quy tắc bất ngờ: go -> went -> gone; không dùng 'to' trước 'go home'."),
    ("A1", "sit", "/sɪt/", "verb", ["daily"], "To rest your body weight downward on a chair, bench, or floor.", "ngồi", ["sits", "sat", "sitting"], [
        "Sit upright in a comfortable chair while practicing clear speaking.",
        "Friends sat calmly around the cozy winter fireplace drinking tea."
    ], [
        "Ngồi thẳng lưng trên chiếc ghế thoải mái khi luyện nói rõ ràng.",
        "Bạn bè ngồi yên bình quanh lò sưởi mùa đông ấm cúng uống trà."
    ], ["sit down", "sit beside", "sit still"], "He is siting near the door.", "He is sitting near the door.", "Khi thêm '-ing' cho động từ 1 âm tiết kết thúc bằng 1 nguyên âm + 1 phụ âm, gấp đôi phụ âm cuối: 'sitting'.", ["be seated", "perch"], ["stand"], "Bất quy tắc: sit -> sat -> sat; thêm ing gấp đôi 't' thành 'sitting'."),
    ("A1", "stand", "/stænd/", "verb", ["daily"], "To rise upright onto both feet with straight legs.", "đứng", ["stands", "stood", "standing"], [
        "Stand neatly in one calm line while waiting to board the morning bus.",
        "Tall green pine trees stand proudly beside the winter pavilion."
    ], [
        "Đứng gọn gàng thành một hàng trật tự trong lúc đợi lên xe buýt buổi sáng.",
        "Những cây thông xanh cao vươn mình kiêu hãnh bên cạnh đình mùa đông."
    ], ["stand up", "stand by", "stand in line"], "He standed for ten minutes.", "He stood for ten minutes.", "Quá khứ bất quy tắc của 'stand' là 'stood', không thêm '-ed'.", ["rise", "stay upright"], ["sit", "lie"], "Bất quy tắc: stand -> stood -> stood (giống understand -> understood)."),
    ("A1", "lie", "/laɪ/", "verb", ["daily"], "To rest flat horizontally on a bed, sofa, or soft grassy ground.", "nằm", ["lies", "lay", "lain", "lying"], [
        "Lie flat on a soft mat for five minutes to stretch your tired back.",
        "Two warm kittens lay peacefully asleep beside the sunny window."
    ], [
        "Nằm thẳng trên thảm mềm năm phút để giãn phần lưng đang mỏi.",
        "Hai chú mèo con ấm áp nằm ngủ yên bình bên khung cửa sổ đầy nắng."
    ], ["lie down", "lie flat", "lie in bed"], "He is lieing on the sofa.", "He is lying on the sofa.", "Động từ kết thúc '-ie' khi thêm '-ing' đổi thành '-ying': 'lying'.", ["recline", "rest"], ["stand"], "Biến đổi đuôi '-ie' sang '-ying': 'lie' -> 'lying', 'die' -> 'dying', 'tie' -> 'tying'."),
    ("A1", "wake", "/weɪk/", "verb", ["daily"], "To stop sleeping and open your eyes consciously.", "tỉnh giấc, đánh thức", ["wakes", "woke", "woken", "waking"], [
        "Soft winter sunlight woke me calmly at half past six this morning.",
        "Drink a full glass of water right after you wake up."
    ], [
        "Ánh nắng mùa đông dịu nhẹ đánh thức tôi êm ái lúc sáu giờ rưỡi sáng nay.",
        "Hãy uống một ly nước đầy ngay sau khi bạn thức dậy."
    ], ["wake up", "wake early", "wake someone up"], "I waked up at seven.", "I woke up at seven.", "Quá khứ bất quy tắc của 'wake' là 'woke' (phân từ 'woken').", ["awaken", "stir"], ["sleep"], "Phân biệt: 'wake up' (mở mắt tỉnh giấc) vs 'get up' (ra khỏi giường)."),
    ("A1", "wash", "/wɒʃ/", "verb", ["daily"], "To clean skin, clothes, dishes, or fresh fruit using clean water and soap.", "rửa, giặt", ["washes", "washed", "washing"], [
        "Wash muddy boots gently outside before stepping onto clean hallway tiles.",
        "She washes crisp apples thoroughly before slicing them into bowls."
    ], [
        "Rửa sạch bùn trên ủng nhẹ nhàng ở bên ngoài trước khi bước lên nền gạch hành lang sạch.",
        "Cô ấy rửa thật kỹ những quả táo giòn trước khi thái vào bát."
    ], ["wash hands", "wash dishes", "wash clothes"], "He wash his face daily.", "He washes his face daily.", "Động từ tận cùng '-sh' chia ngôi 3 số ít thêm '-es': 'washes'.", ["clean", "rinse"], ["dirty"], "Cụm hay dùng: 'wash the dishes' (rửa bát), 'do the washing' (giặt đồ)."),
    ("A1", "wear", "/weər/", "verb", ["daily"], "To already have clothes, shoes, glasses, or a smile on your body.", "mặc, đội, đeo", ["wears", "wore", "worn", "wearing"], [
        "Students wear warm coats and wool scarves when winter mornings turn crisp.",
        "Lexi always wears a cheerful smile while welcoming learners back."
    ], [
        "Học sinh mặc áo khoác ấm và quàng khăn len khi những buổi sáng mùa đông trở lạnh.",
        "Lexi luôn nở nụ cười rạng rỡ khi chào đón người học quay trở lại."
    ], ["wear glasses", "wear a hat", "wear warm clothes"], "Today I put on blue jeans all day.", "Today I am wearing blue jeans all day.", "Trạng thái đang mặc trên người dùng 'wear', còn động tác xỏ vào lúc mới mặc mới là 'put on'.", ["dress in", "sport"], ["take off"], "Phân biệt: 'put on' (hành động mặc vào) vs 'wear' (trạng thái đang mặc trên người)."),
    ("A1", "try", "/traɪ/", "verb", ["general", "daily"], "To make an active effort to do something, or test new food or shoes.", "thử, cố gắng", ["tries", "tried", "trying"], [
        "Try speaking two full sentences aloud without worrying about perfection.",
        "Tourists always try warm noodle soup when visiting Hanoi in winter."
    ], [
        "Hãy thử nói thành tiếng hai câu đầy đủ mà không lo phải hoàn hảo.",
        "Du khách luôn thử món phở nóng khi ghé thăm Hà Nội vào mùa đông."
    ], ["try again", "try on", "try your best"], "She trys very hard daily.", "She tries very hard daily.", "Phụ âm + '-y' đổi thành '-ies' / '-ied': 'tries' / 'tried'.", ["attempt", "test"], ["give up"], "'Try to V' = cố gắng làm việc khó; 'try + V-ing' = làm thử xem kết quả ra sao."),
    ("A1", "use", "/juːz/", "verb", ["general", "technology"], "To operate a tool, word, app, or method to achieve a helpful purpose.", "sử dụng, dùng", ["uses", "used", "using"], [
        "Use the slow audio toggle whenever unfamiliar syllables feel blurry.",
        "Learners use contextual clues to understand tricky new adjectives."
    ], [
        "Hãy dùng nút âm thanh chậm bất cứ khi nào các âm tiết lạ nghe còn mờ.",
        "Người học sử dụng manh mối ngữ cảnh để hiểu các tính từ mới khó."
    ], ["use a dictionary", "easy to use", "make use of"], "How to use this word?", "How do you use this word?", "Câu hỏi hoàn chỉnh cần trợ động từ: 'How do you use this word?'.", ["utilize", "apply"], ["waste"], "Đọc /juːz/ khi là động từ (sử dụng), đọc /juːs/ khi là danh từ (công dụng)."),
    ("A1", "play", "/pleɪ/", "verb", ["daily"], "To take part in games, sports, or produce music on an instrument.", "chơi, biểu diễn nhạc", ["plays", "played", "playing"], [
        "Friends play word scramble together during twenty-minute lunch breaks.",
        "She learned to play cheerful winter tunes on the acoustic guitar."
    ], [
        "Bạn bè cùng nhau chơi xếp chữ trong giờ nghỉ trưa hai mươi phút.",
        "Cô ấy đã học chơi những giai điệu mùa đông vui tươi trên đàn ghi-ta thùng."
    ], ["play games", "play the guitar", "play soccer"], "He plays the tennis well.", "He plays tennis well.", "Không dùng 'the' trước tên môn thể thao ('play tennis/soccer'), nhưng BẮT BUỘC dùng 'the' trước nhạc cụ ('play the piano/guitar').", ["compete", "perform"], ["work"], "Quy tắc vàng: 'play + môn thể thao' (không the) vs 'play + THE + nhạc cụ'."),
    ("A1", "sing", "/sɪŋ/", "verb", ["daily"], "To produce musical notes and lyrics smoothly using your voice.", "hát", ["sings", "sang", "sung", "singing"], [
        "Cheerful voices sing holiday songs around the brightly lit community hall.",
        "Singing short English chorus lines improves rhythm and vowel clarity."
    ], [
        "Những giọng hát vui tươi ngân vang bài ca lễ hội quanh hội trường cộng đồng rực rỡ.",
        "Hát theo các đoạn điệp khúc tiếng Anh ngắn giúp cải thiện nhịp điệu và độ rõ nguyên âm."
    ], ["sing a song", "sing along", "sing loudly"], "Yesterday she singed beautifully.", "Yesterday she sang beautifully.", "Động từ bất quy tắc: sing -> sang -> sung.", ["chant", "hum"], [], "Chuỗi nguyên âm i-a-u: sing -> sang -> sung (giống drink -> drank -> drunk)."),
    ("A1", "swim", "/swɪm/", "verb", ["daily", "travel"], "To move gracefully across water using arms and legs.", "bơi lội", ["swims", "swam", "swum", "swimming"], [
        "Five white ducks swim smoothly across the misty morning park pond.",
        "He learned to swim safely across the shallow pool at age seven."
    ], [
        "Năm chú vịt trắng bơi nhẹ nhàng qua mặt hồ công viên buổi sáng đầy sương.",
        "Cậu ấy đã học bơi an toàn qua phần bể nông từ lúc bảy tuổi."
    ], ["go swimming", "swim across", "learn to swim"], "Let us go swim today.", "Let us go swimming today.", "Hoạt động thể thao đi kèm 'go' dùng V-ing: 'go swimming', không nói 'go swim'.", ["paddle", "glide"], ["sink"], "Bất quy tắc i-a-u: swim -> swam -> swum; gấp đôi 'm' trong 'swimming'."),
    ("A1", "throw", "/θrəʊ/", "verb", ["daily"], "To send a ball or object quickly through the air with a swing of your arm.", "ném, quăng", ["throws", "threw", "thrown", "throwing"], [
        "Throw clean paper wrappers only into green recycling bins.",
        "Boys threw soft orange balls gently across the sandy park."
    ], [
        "Chỉ ném giấy gói sạch vào thùng rác tái chế màu xanh lá.",
        "Các cậu bé ném nhẹ những quả bóng cam mềm qua sân công viên cát."
    ], ["throw away", "throw a ball", "throw into"], "He throwed the ball far.", "He threw the ball far.", "Quá khứ bất quy tắc của 'throw' là 'threw' (phân từ 'thrown').", ["toss", "pitch"], ["catch"], "Đọc âm đầu /θ/ và chuỗi bất quy tắc: throw -> threw -> thrown."),
    ("A1", "pull", "/pʊl/", "verb", ["daily"], "To use physical hand strength to bring a door, rope, or cart closer to yourself.", "kéo", ["pulls", "pulled", "pulling"], [
        "Pull the heavy glass shop door gently toward you rather than pushing.",
        "Warm thick curtains pull cleanly across bright bedroom windows."
    ], [
        "Hãy kéo nhẹ cánh cửa kính cửa hàng nặng về phía bạn thay vì đẩy.",
        "Rèm dày ấm kéo gọn gàng qua khung cửa sổ phòng ngủ sáng."
    ], ["pull open", "pull together", "pull over"], "Push and pull is opposite.", "Push and pull are opposite.", "Hai hành động ghép đôi là chủ ngữ số nhiều nên chia 'are'.", ["tug", "drag"], ["push"], "Bảng chữ trên cửa ra vào: 'PUSH' (đẩy vào) đối lập 'PULL' (kéo ra)."),
    ("A1", "push", "/pʊʃ/", "verb", ["daily"], "To press firmly against something with hands or body to move it away from you.", "đẩy", ["pushes", "pushed", "pushing"], [
        "Push heavy wooden chairs neatly under the study desk before leaving.",
        "Press or push the green door handle gently to open the cafe."
    ], [
        "Hãy đẩy gọn những chiếc ghế gỗ nặng vào gầm bàn học trước khi rời đi.",
        "Ấn hoặc đẩy nhẹ tay nắm cửa màu xanh để mở quán cà phê."
    ], ["push open", "push button", "push forward"], "He pushs the heavy box.", "He pushes the heavy box.", "Động từ tận cùng '-sh' chia ngôi 3 số ít thêm '-es': 'pushes'.", ["shove", "press"], ["pull"], "Nhớ cặp chữ trên cửa kính: 'Push' (đẩy) vs 'Pull' (kéo)."),
    ("A1", "hold", "/həʊld/", "verb", ["daily"], "To keep something steadily inside your hand, arms, or container.", "cầm, nắm, giữ, chứa", ["holds", "held", "holding"], [
        "Hold warm paper soup bowls carefully with both hands.",
        "This dark navy shelf can hold over forty hardcover dictionaries."
    ], [
        "Cầm cẩn thận bát súp giấy nóng bằng cả hai tay.",
        "Chiếc kệ xanh đậm này có thể chứa hơn bốn mươi cuốn từ điển bìa cứng."
    ], ["hold on", "hold hands", "hold a meeting"], "He holded the kitten gently.", "He held the kitten gently.", "Quá khứ bất quy tắc của 'hold' là 'held'.", ["grasp", "carry"], ["drop"], "Bất quy tắc: hold -> held -> held; cụm 'Hold on!' = Chờ một chút nhé!"),
    ("A1", "drop", "/drɒp/", "verb", ["daily"], "To accidentally let something fall downward, or decrease in level.", "làm rơi, giảm xuống", ["drops", "dropped", "dropping"], [
        "Be careful not to drop wet glass bowls onto the stone kitchen floor.",
        "Night temperatures drop sharply in mountain towns during December."
    ], [
        "Hãy cẩn thận kẻo làm rơi bát thủy tinh ướt xuống nền đá nhà bếp.",
        "Nhiệt độ ban đêm giảm mạnh ở các thị trấn vùng núi trong tháng Mười Hai."
    ], ["drop by", "drop out", "temperature drop"], "She droped her key yesterday.", "She dropped her key yesterday.", "Động từ 1 âm tiết kết thúc bằng 1 nguyên âm + 1 phụ âm nhân đôi 'p' khi thêm '-ed': 'dropped'.", ["fall", "lower"], ["lift", "rise"], "Chính tả quá khứ: gấp đôi chữ p -> 'dropped'."),
    ("A1", "fix", "/fɪks/", "verb", ["daily", "technology"], "To repair something broken so it works smoothly again.", "sửa chữa, khắc phục", ["fixes", "fixed", "fixing"], [
        "Engineers fix minor audio bugs promptly before public weekend testing.",
        "Dad helped fix the loose metal pedal on my blue bicycle."
    ], [
        "Các kỹ sư khắc phục nhanh các lỗi âm thanh nhỏ trước buổi thử nghiệm cuối tuần.",
        "Bố đã giúp sửa bàn đạp kim loại bị lỏng trên chiếc xe đạp xanh của tôi."
    ], ["fix a problem", "fix a bike", "quick fix"], "He fixs broken clocks well.", "He fixes broken clocks well.", "Động từ tận cùng '-x' thêm '-es' ở ngôi 3 số ít: 'fixes'.", ["repair", "mend"], ["break"], "Đồng nghĩa thông dụng với 'repair' (sửa chữa) và đối nghĩa với 'break'."),
    ("A1", "cut", "/kʌt/", "verb", ["daily"], "To divide bread, paper, or vegetables cleanly using scissors or a knife.", "cắt, thái", ["cuts", "cutting"], [
        "Cut crisp green apples into thin even slices for your afternoon snack.",
        "Use safe round-tip scissors to cut white paper snowflakes for the window."
    ], [
        "Thái những quả táo xanh giòn thành lát mỏng đều nhau cho bữa nhẹ buổi chiều.",
        "Dùng kéo đầu tròn an toàn để cắt hoa tuyết giấy trắng dán cửa sổ."
    ], ["cut down", "cut in half", "cut paper"], "Yesterday he cutted the cake.", "Yesterday he cut the cake.", "Động từ 'cut' giữ nguyên ở cả 3 dạng: cut - cut - cut; thêm '-ing' thành 'cutting'.", ["slice", "chop"], ["join"], "Nhóm bất quy tắc giữ nguyên 3 cột: cut - cut - cut, put - put - put."),
    ("A1", "pay", "/peɪ/", "verb", ["business", "daily"], "To hand over money in exchange for goods, food, tickets, or services.", "trả tiền, thanh toán", ["pays", "paid", "paying"], [
        "Passengers pay with tap cards cleanly right beside the bus driver.",
        "Let us pay the cafe bill together before walking to the bookstore."
    ], [
        "Hành khách thanh toán gọn gàng bằng thẻ chạm ngay cạnh bác tài xế xe buýt.",
        "Chúng ta hãy thanh toán hóa đơn quán cà phê rồi đi bộ sang hiệu sách."
    ], ["pay for", "pay attention", "pay by card"], "I paid the book yesterday.", "I paid for the book yesterday.", "Trả tiền cho món đồ cụ thể phải có giới từ 'for': 'pay FOR the book' (không trả 'bill' thì mới bỏ 'for').", ["spend", "settle"], ["earn", "receive"], "Nhớ quy tắc 'pay': 'pay the bill' (không for) nhưng 'pay FOR the coffee' (có for); quá khứ 'paid'."),
    ("A1", "cost", "/kɒst/", "verb", ["business", "daily"], "To require a particular amount of money in order to be bought.", "có giá là, tốn kém", ["costs", "costing"], [
        "Fresh sugarcane juice cups cost only ten thousand dong near the park.",
        "Good winter boots cost more initially yet stay durable for years."
    ], [
        "Mỗi cốc nước mía tươi chỉ có giá mười nghìn đồng ở gần công viên.",
        "Ủng mùa đông tốt tốn tiền ban đầu hơn nhưng bền qua nhiều năm."
    ], ["cost money", "at all costs", "low cost"], "The book costed five dollars.", "The book cost five dollars.", "3 dạng của 'cost' đều giữ nguyên: cost - cost - cost; và chủ ngữ là VẬT ('The book costs...'), không nói 'I cost' khi mua hàng.", ["be priced at"], ["save"], "Cẩn thận: nói 'The bag costs 20 dollars' (vật tốn), không nói 'I cost 20 dollars' (dùng 'spend')."),
    ("A1", "sell", "/sel/", "verb", ["business", "daily"], "To give goods or tickets to a buyer in exchange for money.", "bán", ["sells", "sold", "selling"], [
        "Morning street markets sell fresh bananas, greens, and handmade rice cakes.",
        "They sold out every box of warm cinnamon rolls before nine."
    ], [
        "Chợ phố buổi sáng bán chuối tươi, rau xanh và bánh gạo làm tay.",
        "Họ đã bán hết sạch từng hộp bánh quế ấm trước chín giờ."
    ], ["sell out", "for sale", "sell online"], "He selled all old books.", "He sold all his old books.", "Quá khứ bất quy tắc của 'sell' là 'sold' (phân từ 'sold').", ["retail", "trade"], ["buy"], "Cặp đối nghĩa mua bán: 'buy' (bought) đối lập 'sell' (sold); danh từ là 'sale'."),
    ("A1", "spend", "/spend/", "verb", ["business", "daily"], "To pay out money on goods, or use time doing an activity.", "tiêu (tiền), dành (thời gian)", ["spends", "spent", "spending"], [
        "Spend twenty focused minutes daily reviewing past mistake notes.",
        "Tourists often spend extra time browsing traditional ceramic shops."
    ], [
        "Hãy dành hai mươi phút tập trung mỗi ngày để ôn lại các ghi chú lỗi cũ.",
        "Du khách thường dành thêm thời gian ngắm các cửa hàng gốm truyền thống."
    ], ["spend time", "spend money", "spend on"], "I spent two hours to study.", "I spent two hours studying.", "Cấu trúc chuẩn: 'spend + thời gian/tiền + V-ing' (hoặc 'on + Danh từ'), không dùng 'to V'.", ["use", "invest"], ["save"], "Bất quy tắc: spend -> spent -> spent; và luôn nhớ 'spend time V-ing'!"),
    ("A1", "save", "/seɪv/", "verb", ["daily", "technology"], "To keep money for future use, store computer work, or rescue someone from harm.", "tiết kiệm, lưu lại, cứu", ["saves", "saved", "saving"], [
        "Tap Save Progress before closing your browser after finishing a quiz.",
        "Bringing a reusable water bottle saves money during travel weeks."
    ], [
        "Nhấn Lưu Tiến Độ trước khi đóng trình duyệt sau khi hoàn thành bài trắc nghiệm.",
        "Mang theo chai nước tái sử dụng giúp tiết kiệm tiền trong những tuần đi du lịch."
    ], ["save money", "save time", "save a file"], "Save money for buy a bike.", "Save money to buy a bike.", "Chỉ mục đích dùng 'to + V' ('to buy'), không dùng 'for + V nguyên mẫu'.", ["keep", "rescue"], ["spend", "waste"], "Ba nghĩa quen thuộc của 'save': tiết kiệm tiền, lưu file, cứu sống."),
    ("A1", "keep", "/kiːp/", "verb", ["daily", "general"], "To continue holding something in a place or maintain a healthy habit.", "giữ, duy trì", ["keeps", "kept", "keeping"], [
        "Keep cold milk tightly sealed inside the refrigerator door shelf.",
        "Daily five-minute speaking warmups keep your voice confident."
    ], [
        "Hãy giữ hộp sữa lạnh được đậy kín trên ngăn cửa tủ lạnh.",
        "Khởi động nói năm phút hằng ngày giúp giọng nói của bạn giữ được sự tự tin."
    ], ["keep quiet", "keep going", "keep warm"], "He keeped all his old notes.", "He kept all his old notes.", "Quá khứ bất quy tắc của 'keep' là 'kept'.", ["retain", "preserve"], ["lose", "throw away"], "Bất quy tắc -ee- rút ngắn thành -e-: keep -> kept, sleep -> slept."),
    ("A1", "lose", "/luːz/", "verb", ["daily", "general"], "To be unable to find something, or fail to win a game.", "làm mất, thua (trận)", ["loses", "lost", "losing"], [
        "Check table tops twice so you never lose your bus ticket or keys.",
        "Good sports players smile warmly even when their team loses a close match."
    ], [
        "Kiểm tra mặt bàn hai lần để không bao giờ làm mất vé xe buýt hay chìa khóa.",
        "Những người chơi thể thao đẹp vẫn mỉm cười nồng hậu ngay cả khi đội mình thua trận sát nút."
    ], ["lose weight", "lose keys", "lose a game"], "Don't loose your passport.", "Don't lose your passport.", "Chú ý chính tả: 'lose' (1 chữ o) là động từ mất/thua; 'loose' (2 chữ o) là tính từ rộng lỏng.", ["misplace", "forfeit"], ["find", "win"], "Phân biệt 2 từ hay nhầm nhất: 'lose' (1 'o', đọc /luːz/ = mất) vs 'loose' (2 'o', đọc /luːs/ = lỏng)."),
    ("A1", "win", "/wɪn/", "verb", ["daily", "general"], "To come first in a match, race, or game by scoring highest.", "chiến thắng, giành giải", ["wins", "won", "winning"], [
        "Work calmly together as a team to win bonus holiday stickers.",
        "She won first prize in the school bilingual storytelling contest."
    ], [
        "Phối hợp bình tĩnh cùng cả nhóm để giành nhãn dán thưởng ngày lễ.",
        "Cô ấy đã giành giải nhất trong cuộc thi kể chuyện song ngữ của trường."
    ], ["win a prize", "win the game", "win first place"], "Our team winned the game.", "Our team won the game.", "Quá khứ của 'win' là 'won' (đọc giống 'one' /wʌn/); gấp đôi n trong 'winning'.", ["triumph", "succeed"], ["lose"], "Bất quy tắc: win -> won -> won; không dùng 'win' trước người (nói 'beat them', 'win the match')."),
    ("A1", "spell", "/spel/", "verb", ["general"], "To write or say the exact individual letters of a word in proper order.", "đánh vần", ["spells", "spelled", "spelt", "spelling"], [
        "Spell difficult double-letter words slowly aloud before typing answers.",
        "How do you spell your family name on official flight tickets?"
    ], [
        "Hãy đánh vần thành tiếng thật chậm các từ có chữ cái đôi trước khi gõ đáp án.",
        "Họ của bạn viết đánh vần như thế nào trên vé máy bay chính thức?"
    ], ["spell out", "spelling bee", "spell correctly"], "How to spell 'calendar'?", "How do you spell 'calendar'?", "Hỏi cách đánh vần câu đầy đủ là 'How do you spell...?' hoặc 'Can you spell...?' .", ["letter out"], [], "Trò chơi nổi tiếng 'Spelling Bee' bắt nguồn từ động từ 'spell' này."),
    ("A1", "copy", "/ˈkɒp.i/", "verb", ["general", "technology"], "To write, draw, or duplicate exact words or files from another source.", "sao chép, chép lại", ["copies", "copied", "copying"], [
        "Copy useful bilingual collocations neatly into your pocket study notebook.",
        "Do not copy long paragraphs directly when practicing your own writing."
    ], [
        "Chép lại gọn gàng các cụm từ song ngữ hữu ích vào sổ tay học tập bỏ túi.",
        "Đừng chép nguyên các đoạn dài khi luyện kỹ năng tự viết của bạn."
    ], ["copy down", "hard copy", "copy and paste"], "He copys every new word.", "He copies every new word.", "Phụ âm + '-y' đổi thành '-ies' / '-ied': 'copies', 'copied'.", ["duplicate", "transcribe"], ["invent"], "Tổ hợp máy tính quen thuộc: 'copy and paste' (sao chép và dán)."),
    ("A1", "forget", "/fəˈɡet/", "verb", ["daily", "general"], "To fail to remember a name, rule, appointment, or item you knew before.", "quên", ["forgets", "forgot", "forgotten", "forgetting"], [
        "Do not forget to lock your balcony window before going out in rain.",
        "Spaced review cards reappear right before learners forget new vocabulary."
    ], [
        "Đừng quên khóa cửa sổ ban công trước khi ra ngoài lúc trời mưa.",
        "Thẻ ôn tập giãn cách xuất hiện lại ngay trước khi người học kịp quên từ mới."
    ], ["never forget", "forget to bring", "forget a name"], "I forgot bringing my pen.", "I forgot to bring my pen.", "'Forget to V' = quên chưa làm việc cần làm; 'forget + V-ing' = quên kỷ niệm đã làm rồi.", ["overlook"], ["remember"], "Phân biệt vàng: 'Don't forget TO bring...' (nhắc việc chưa làm), đối lập 'remember'."),
    ("A1", "hope", "/həʊp/", "verb", ["general", "daily"], "To strongly want something good to happen in the near or distant future.", "hy vọng", ["hopes", "hoped", "hoping"], [
        "We hope clear sunshine welcomes everyone at tomorrow's outdoor book fair.",
        "I hope to speak English calmly and clearly with international guests."
    ], [
        "Chúng tôi hy vọng ánh nắng trong trẻo sẽ đón mọi người tại hội sách ngoài trời ngày mai.",
        "Tôi hy vọng sẽ nói tiếng Anh bình tĩnh và rõ ràng với các vị khách quốc tế."
    ], ["hope so", "hope for", "full of hope"], "I hope meeting you soon.", "I hope to meet you soon.", "Động từ 'hope' luôn đi với 'to + V' ('hope to meet'), không dùng V-ing.", ["expect", "trust"], ["despair"], "'Hope' + 'to V' hoặc mệnh đề 'hope (that) + S + V'."),
    ("A1", "wish", "/wɪʃ/", "verb", ["daily", "general"], "To express a kind greeting for someone's happiness or desire something special.", "chúc, ước", ["wishes", "wished", "wishing"], [
        "Students wish their kind teachers warm joy on November twentieth.",
        "We wish you a peaceful winter holiday filled with calm reading."
    ], [
        "Học sinh gửi lời chúc niềm vui ấm áp tới thầy cô kính mến vào ngày hai mươi tháng Mười Một.",
        "Chúc bạn một kỳ nghỉ mùa đông bình yên ngập tràn những trang sách êm đềm."
    ], ["best wishes", "make a wish", "wish luck"], "I wish you happy birthday.", "I wish you a happy birthday.", "Cấu trúc lời chúc hoàn chỉnh: 'wish + someone + a + danh từ' ('wish you a happy holiday').", ["hope for", "desire"], [], "Cụm kết thư thân thiện: 'Best wishes!' (Chúc mọi điều tốt đẹp nhất!)."),
    ("A1", "enjoy", "/ɪnˈdʒɔɪ/", "verb", ["daily", "general"], "To feel genuine pleasure and happiness while doing an activity.", "thích thú, tận hưởng", ["enjoys", "enjoyed", "enjoying"], [
        "Learners enjoy matching colorful pairs while building strong word recall.",
        "Enjoy your warm cinnamon tea slowly beside the quiet window."
    ], [
        "Người học thích thú ghép các cặp từ đầy màu sắc trong khi rèn khả năng nhớ từ vững chắc.",
        "Hãy thong thả thưởng thức tách trà quế ấm bên khung cửa sổ yên tĩnh."
    ], ["enjoy doing", "enjoy yourself", "enjoy music"], "She enjoys to sing songs.", "She enjoys singing songs.", "Động từ 'enjoy' BẮT BUỘC đi với V-ing ('enjoy singing'), không dùng 'to V'.", ["like", "love"], ["hate", "dislike"], "Nguyên tắc sắt: sau 'enjoy' chỉ dùng Danh từ hoặc V-ing, tuyệt đối không dùng 'to V'."),
    ("A1", "hate", "/heɪt/", "verb", ["daily"], "To feel a strong dislike for an unpleasant situation or chore.", "ghét", ["hates", "hated", "hating"], [
        "Many cyclists hate riding into chilly wet wind without waterproof jackets.",
        "She hates waking up to noisy alarm clocks on freezing mornings."
    ], [
        "Nhiều người đi xe đạp ghét việc đạp ngược gió lạnh ẩm mà không có áo khoác chống nước.",
        "Cô ấy ghét việc phải thức dậy vì tiếng đồng hồ báo thức ồn ào vào buổi sáng giá rét."
    ], ["hate waiting", "hate noise", "love or hate"], "I am hating rainy traffic.", "I hate rainy traffic.", "'Hate' là động từ chỉ cảm xúc nên chia thì đơn ('hate'), không chia tiếp diễn.", ["detest", "dislike"], ["love", "like"], "Sau 'hate' dùng V-ing cho cảm nhận chung ('hate waiting') hoặc 'to V' cho hành động cụ thể."),
    ("A1", "thank", "/θæŋk/", "verb", ["daily"], "To politely tell someone you appreciate their kindness, gift, or help.", "cảm ơn", ["thanks", "thanked", "thanking"], [
        "Always thank classmates warmly when they share clear study notes.",
        "He wrote a thoughtful email to thank the coach for patient feedback."
    ], [
        "Hãy luôn cảm ơn các bạn cùng lớp nồng nhiệt khi họ chia sẻ ghi chú học tập rõ ràng.",
        "Anh ấy viết một email chu đáo để cảm ơn huấn luyện viên vì những góp ý kiên nhẫn."
    ], ["thank you for", "thank someone", "many thanks"], "Thank you about your help.", "Thank you for your help.", "Cảm ơn về điều gì bắt buộc dùng giới từ 'for': 'thank you FOR + N/V-ing'.", ["appreciate"], [], "Luôn nhớ giới từ 'for': 'Thank you FOR helping me!'."),
    ("A1", "welcome", "/ˈwel.kəm/", "verb", ["daily", "travel"], "To greet arriving visitors warmly so they feel happy and at ease.", "chào đón, tiếp đón", ["welcomes", "welcomed", "welcoming"], [
        "Friendly hosts welcome arriving travelers with hot jasmine tea.",
        "You are always welcome to ask questions inside our study room."
    ], [
        "Chủ nhà thân thiện đón chào những vị khách mới tới bằng trà nhài nóng.",
        "Bạn luôn được chào đón đặt câu hỏi trong phòng học của chúng tôi."
    ], ["welcome home", "you are welcome", "warm welcome"], "Your are welcome.", "You are welcome.", "Đáp lại lời cảm ơn dùng đúng đại từ 'You are welcome' (hoặc 'You're welcome').", ["greet", "receive"], ["reject"], "Lưu ý chính tả: chỉ có MỘT chữ 'l' trong 'welcome' (không viết 'wellcome')."),
    ("A1", "invite", "/ɪnˈvaɪt/", "verb", ["daily"], "To politely ask a friend or colleague to join a meal, party, or meeting.", "mời", ["invites", "invited", "inviting"], [
        "Let us invite our study neighbors over for warm rice noodles this Sunday.",
        "Teachers invited parents to watch Friday's short student play."
    ], [
        "Chủ nhật này chúng ta hãy mời hàng xóm học cùng sang ăn bún nóng nhé.",
        "Giáo viên mời phụ huynh tới xem vở kịch ngắn của học sinh vào thứ Sáu."
    ], ["invite to", "invite over", "invite someone"], "She invited me join party.", "She invited me to join the party.", "Cấu trúc chuẩn: 'invite someone TO + địa điểm' hoặc 'invite someone TO V'.", ["ask over", "summon"], ["exclude"], "Động từ 'invite' -> danh từ 'invitation' (lời mời)."),
    ("A1", "meet", "/miːt/", "verb", ["daily", "general"], "To come together with someone at an agreed spot, or see them for the first time.", "gặp gỡ, làm quen", ["meets", "met", "meeting"], [
        "Nice to meet you—let us start practicing warm daily conversations together.",
        "Friends agreed to meet outside the central library gate at nine."
    ], [
        "Rất vui được gặp bạn — chúng ta hãy cùng nhau bắt đầu luyện các đoạn hội thoại ấm áp hằng ngày.",
        "Bạn bè hẹn gặp nhau bên ngoài cổng thư viện trung tâm lúc chín giờ."
    ], ["nice to meet you", "meet up", "meet friends"], "We met together at cafe.", "We met at the cafe.", "'Meet' đã mang nghĩa gặp nhau nên không cần thêm 'together', trừ khi nhấn mạnh họp mặt.", ["greet", "encounter"], ["part", "leave"], "Bất quy tắc: meet -> met -> met; khác chính tả với 'meat' (thịt)."),

    # --- Essential A1 Adjectives & Adverbs (46) ---
    ("A1", "new", "/njuː/", "adjective", ["general", "daily"], "Recently made, bought, learned, or never used before.", "mới", ["newer", "newest"], [
        "Learning five new words every morning feels light and rewarding.",
        "Her clean new red boots shone brightly on the snowy sidewalk."
    ], [
        "Học năm từ mới mỗi buổi sáng mang lại cảm giác nhẹ nhàng và xứng đáng.",
        "Đôi ủng đỏ mới tinh của cô ấy nổi bật rực rỡ trên vỉa hè phủ tuyết."
    ], ["brand new", "new year", "new word"], "I bought a shoes new.", "I bought new shoes.", "Tính từ 'new' đặt trước danh từ và không bao giờ dùng 'a' với số nhiều 'shoes'.", ["fresh", "modern"], ["old"], "Cặp cơ bản: 'new' (mới) đối lập 'old' (cũ/già)."),
    ("A1", "old", "/əʊld/", "adjective", ["daily", "general"], "Having lived or existed for many years, not young or new.", "cũ, già", ["older", "oldest", "elder"], [
        "Old stone bridges over the quiet canal attract many curious photographers.",
        "How old is your younger brother starting primary school this September?"
    ], [
        "Những cây cầu đá cổ bắc qua con kênh yên tĩnh thu hút nhiều nhiếp ảnh gia tò mò.",
        "Em trai bạn bắt đầu vào tiểu học tháng Chín này được mấy tuổi rồi?"
    ], ["old friend", "how old", "old town"], "I am twenty years.", "I am twenty years old.", "Trong câu đầy đủ nói tuổi phải kết thúc bằng 'years old' hoặc dừng ở số 'I am twenty'.", ["aged", "ancient"], ["new", "young"], "Hỏi tuổi dùng 'How old are you?'; trả lời 'I'm 20 (years old)'."),
    ("A1", "short", "/ʃɔːt/", "adjective", ["daily", "general"], "Measuring little length from start to end, or not tall in height.", "ngắn, thấp", ["shorter", "shortest"], [
        "Take a short five-minute water break after completing each vocabulary set.",
        "Short daily reading passages help beginners finish confidently."
    ], [
        "Hãy nghỉ uống nước ngắn năm phút sau khi hoàn thành mỗi bộ từ vựng.",
        "Các đoạn đọc hằng ngày ngắn giúp người mới hoàn thành tự tin."
    ], ["short time", "short hair", "in short"], "This sentence is very shorty.", "This sentence is very short.", "Dùng tính từ 'short', không thêm đuôi '-y'.", ["brief", "low"], ["long", "tall"], "Trái nghĩa tùy ngữ cảnh: 'short' (ngắn) vs 'long' (dài); 'short' (thấp) vs 'tall' (cao)."),
    ("A1", "long", "/lɒŋ/", "adjective", ["daily", "general"], "Measuring a great distance from end to end, or lasting much time.", "dài, lâu", ["longer", "longest"], [
        "A long wooden scarf wrapped twice kept her warm along the chilly pier.",
        "How long does the scenic coastal bus ride usually take?"
    ], [
        "Chiếc khăn gỗ dài quấn hai vòng giữ cô ấy ấm dọc cầu tàu se lạnh.",
        "Chuyến xe buýt ngắm cảnh ven biển thường mất bao lâu?"
    ], ["how long", "long time", "all day long"], "The hair of her is long.", "Her hair is long.", "Dùng tính từ sở hữu 'Her hair' gọn gàng và tự nhiên hơn 'the hair of her'.", ["lengthy", "extended"], ["short"], "Hỏi khoảng thời gian luôn dùng 'How long...?'."),
    ("A1", "wide", "/waɪd/", "adjective", ["daily", "travel"], "Measuring a large distance from one side edge to the opposite side.", "rộng rãi, rộng", ["wider", "widest"], [
        "Open wide curtains every morning to welcome warm natural daylight inside.",
        "The quiet river grows wide and calm before reaching the blue harbor."
    ], [
        "Kéo mở rộng rèm cửa mỗi sáng để đón ánh nắng tự nhiên ấm áp vào trong nhà.",
        "Dòng sông yên ả trở nên rộng lớn và tĩnh lặng trước khi đổ ra bến cảng xanh."
    ], ["wide street", "wide open", "worldwide"], "The road is width.", "The road is wide.", "Sau 'is' cần tính từ 'wide', còn 'width' là danh từ (chiều rộng).", ["broad", "spacious"], ["narrow"], "Phân biệt: 'wide' (tính từ: rộng) vs 'width' (danh từ: chiều rộng)."),
    ("A1", "narrow", "/ˈnær.əʊ/", "adjective", ["travel", "daily"], "Having only a small space between two sides; not wide.", "hẹp, chật hẹp", ["narrower", "narrowest"], [
        "Lantern-lit narrow alleys in the old quarter stay peaceful after nine.",
        "Walk carefully single-file along the narrow wooden mountain bridge."
    ], [
        "Những con ngõ hẹp thắp đèn lồng ở khu phố cổ trở nên yên bình sau chín giờ tối.",
        "Đi hàng một cẩn thận dọc theo cây cầu gỗ hẹp trên núi."
    ], ["narrow street", "narrow escape", "narrow alley"], "The alley is very narrowly.", "The alley is very narrow.", "Sau động từ nối 'is' dùng tính từ 'narrow', không dùng trạng từ '-ly'.", ["tight", "thin"], ["wide", "broad"], "Cặp đối nghĩa không gian: 'wide' (rộng) đối lập 'narrow' (hẹp)."),
    ("A1", "heavy", "/ˈhev.i/", "adjective", ["daily"], "Weighing many kilograms and hard to lift easily.", "nặng, dày (mưa/giao thông)", ["heavier", "heaviest"], [
        "Ask a friendly porter to help lift heavy luggage up tall stairs.",
        "Heavy December snow covered village pine branches overnight."
    ], [
        "Hãy nhờ nhân viên khuân vác thân thiện giúp nâng hành lý nặng lên cầu thang cao.",
        "Tuyết tháng Mười Hai dày nặng phủ kín cành thông làng qua đêm."
    ], ["heavy rain", "heavy traffic", "heavy bag"], "Rain falls very heavy today.", "It is raining heavily today.", "Nói mưa to dùng cụm 'heavy rain' (tính từ + danh từ) hoặc 'rain heavily' (động từ + trạng từ).", ["weighty", "dense"], ["light"], "Dùng rất nhiều trong thời tiết: 'heavy rain' (mưa to), 'heavy traffic' (kẹt xe đông)."),
    ("A1", "loud", "/laʊd/", "adjective", ["daily"], "Making a strong high-volume sound easy to hear from far away.", "to, ầm ĩ (âm thanh)", ["louder", "loudest"], [
        "Lower loud music volume politely after ten o'clock in shared apartments.",
        "Loud thunder rattled glass windows just before summer rain poured down."
    ], [
        "Giảm nhỏ âm lượng nhạc to lịch sự sau mười giờ tối ở khu căn hộ chung.",
        "Tiếng sấm vang rền rung cửa kính ngay trước khi mưa hè trút xuống."
    ], ["loud noise", "read out loud", "loud voice"], "Speak more loud please.", "Speak louder, please.", "So sánh hơn của tính từ ngắn 'loud' là 'louder', không ghép 'more loud'.", ["noisy", "booming"], ["quiet", "soft"], "Cụm hay dùng khi học phát âm: 'read aloud / out loud' (đọc thành tiếng)."),
    ("A1", "slow", "/sləʊ/", "adjective", ["daily", "general"], "Moving or speaking at low speed without rushing.", "chậm chạp, từ tốn", ["slower", "slowest"], [
        "Using slow 0.75x audio playback lets ears catch tricky final consonants.",
        "A slow evening river boat gives passengers calm views of lantern bridges."
    ], [
        "Dùng tốc độ phát chậm 0.75x giúp tai bắt được các phụ âm cuối khó nghe.",
        "Chuyến thuyền sông buổi tối đi chậm cho hành khách ngắm cảnh cầu đèn lồng êm đềm."
    ], ["slow down", "slow speed", "slow walker"], "He walks very slow.", "He walks very slowly.", "Bổ nghĩa cho động từ 'walks' trong văn chuẩn dùng trạng từ 'slowly'.", ["gradual", "unhurried"], ["fast", "quick"], "Cặp tốc độ trái nghĩa: 'fast' (nhanh) đối lập 'slow' (chậm)."),
    ("A1", "free", "/friː/", "adjective", ["daily", "general"], "Costing zero money, not busy with work, or not locked inside.", "miễn phí, rảnh rỗi, tự do", ["freer", "freest"], [
        "Students with school ID cards enjoy free entry to the city museum.",
        "Are you free tomorrow afternoon to practice speaking dialogues together?"
    ], [
        "Học sinh có thẻ trường được miễn phí vé vào bảo tàng thành phố.",
        "Chiều mai bạn có rảnh để cùng nhau luyện hội thoại giao tiếp không?"
    ], ["free time", "for free", "feel free"], "This book is free of cost.", "This book is free.", "Chỉ cần nói ngắn gọn 'It is free' hoặc 'free of charge'.", ["complimentary", "available"], ["busy", "expensive"], "3 nghĩa A1 của 'free': miễn phí, rảnh rỗi ('Are you free?'), tự do."),
    ("A1", "full", "/fʊl/", "adjective", ["daily"], "Holding as much food, liquid, or items as possible with zero room left.", "đầy, no bụng", ["fuller", "fullest"], [
        "Stop eating calmly once your stomach feels comfortably full.",
        "Write your full name and phone number neatly on the registration card."
    ], [
        "Dừng ăn từ tốn khi bụng bạn cảm thấy vừa đủ no thoải mái.",
        "Viết rõ họ tên đầy đủ và số điện thoại lên thẻ đăng ký."
    ], ["full of", "full name", "be full"], "The box is full with books.", "The box is full of books.", "Tính từ 'full' luôn đi với giới từ 'of': 'full OF books' (không dùng 'with').", ["packed", "stuffed"], ["empty", "hungry"], "Ghi nhớ cặp giới từ: 'full OF' (đầy cái gì) và trái nghĩa với 'empty' / 'hungry'."),
    ("A1", "empty", "/ˈemp.ti/", "adjective", ["daily"], "Containing nothing inside; having zero people or objects.", "trống rỗng, rỗng", ["emptier", "emptiest"], [
        "Recycle clean empty glass bottles inside the blue neighborhood bin.",
        "The quiet library reading room felt completely empty before eight."
    ], [
        "Tái chế những chai thủy tinh rỗng sạch vào thùng xanh của khu phố.",
        "Phòng đọc thư viện yên tĩnh trống hoàn toàn trước tám giờ sáng."
    ], ["empty glass", "empty street", "empty stomach"], "The cup is empty of tea.", "The cup is empty.", "Nói cốc trống không chỉ cần 'The cup is empty' (hoặc 'out of tea').", ["hollow", "vacant"], ["full"], "Cặp đối nghĩa rõ nét: 'full' (đầy) đối lập 'empty' (rỗng)."),
    ("A1", "rich", "/rɪtʃ/", "adjective", ["daily", "business"], "Having plenty of money, valuable nutrients, or deep warm flavor.", "giàu có, đậm đà", ["richer", "richest"], [
        "Dark chocolate cake tastes rich and smooth alongside bitter black coffee.",
        "Fresh green vegetables are rich in natural vitamins for growing learners."
    ], [
        "Bánh sô-cô-la đậm vị béo ngậy khi ăn cùng cà phê đen đắng.",
        "Rau xanh tươi rất giàu vitamin tự nhiên cho người học đang lớn."
    ], ["rich in", "get rich", "rich flavor"], "Oranges are rich of vitamin C.", "Oranges are rich in vitamin C.", "Mang nghĩa giàu chất gì phải dùng giới từ 'in': 'rich IN vitamins' (không dùng 'of').", ["wealthy", "abundant"], ["poor"], "Nhớ giới từ 'rich IN...' và cặp đối nghĩa 'rich' vs 'poor'."),
    ("A1", "poor", "/pʊər/", "adjective", ["daily", "business"], "Having very little money, or showing low weak quality.", "nghèo, kém", ["poorer", "poorest"], [
        "Community scholarships help poor students afford warm coats and textbooks.",
        "Poor microphone placement near noisy fans hides clear spoken vowels."
    ], [
        "Học bổng cộng đồng giúp học sinh nghèo có đủ khả năng mua áo ấm và sách giáo khoa.",
        "Đặt micro kém gần quạt ồn làm mờ mất các nguyên âm nói rõ ràng."
    ], ["poor quality", "feel poor", "poor signal"], "Help the poors people.", "Help poor people.", "Tính từ không bao giờ thêm '-s' ('poor people', không phải 'poors'); cụm 'the poor' là người nghèo nói chung.", ["needy", "weak"], ["rich"], "Dùng 'the poor' (số nhiều người nghèo nói chung) hoặc 'poor people'."),
    ("A1", "same", "/seɪm/", "adjective", ["general"], "Identical in appearance, amount, or value without difference.", "giống nhau, cùng một", [], [
        "Two synonyms share almost the same core meaning yet fit slightly different tones.",
        "Both study partners arrived at the library at the exact same minute."
    ], [
        "Hai từ đồng nghĩa chia sẻ gần như cùng một nghĩa cốt lõi nhưng hợp sắc thái hơi khác nhau.",
        "Cả hai bạn học cùng tới thư viện vào đúng cùng một phút."
    ], ["the same as", "same time", "all the same"], "My bag is same like yours.", "My bag is the same as yours.", "Cấu trúc so sánh bằng chuẩn luôn có 'the' và 'as': 'THE same AS...'.", ["identical", "alike"], ["different"], "Cặp luật sắt A1: 'THE same AS' (giống như) — không dùng 'same like' hay thiếu 'the'."),
    ("A1", "dirty", "/ˈdɜː.ti/", "adjective", ["daily"], "Covered with mud, dust, stains, or needing washing.", "bẩn, dơ", ["dirtier", "dirtiest"], [
        "Leave dirty hiking boots outside on the stone doorstep after rain.",
        "Wash dirty plates promptly with hot water and mild soap."
    ], [
        "Hãy để đôi ủng leo núi lấm bẩn bên ngoài bậc cửa đá sau cơn mưa.",
        "Rửa ngay đĩa bẩn bằng nước nóng và xà phòng dịu nhẹ."
    ], ["dirty hands", "get dirty", "dirty clothes"], "His shirt got dirtied fast.", "His shirt got dirty fast.", "Dùng tính từ 'get dirty' tự nhiên hơn nhiều so với 'dirtied'.", ["muddy", "stained"], ["clean"], "Cặp đối nghĩa vệ sinh: 'clean' (sạch) đối lập 'dirty' (bẩn)."),
    ("A1", "dry", "/draɪ/", "adjective", ["daily", "science"], "Containing little or zero water or moisture.", "khô, khô ráo", ["drier", "driest"], [
        "Store dry pasta and white rice inside sealed glass jars.",
        "Sunny autumn breezes turn washed cotton shirts dry within two hours."
    ], [
        "Bảo quản mì khô và gạo trắng trong lọ thủy tinh đậy kín.",
        "Gió thu nắng hanh làm khô những chiếc áo sơ mi cotton đã giặt chỉ trong hai tiếng."
    ], ["dry season", "keep dry", "dry skin"], "Keep books in a dryer place.", "Keep books in a dry place.", "Chú ý: 'dryer' là máy sấy quần áo (hoặc khô hơn); tính từ gốc là 'dry'.", ["arid", "parched"], ["wet"], "Đổi y thành i ở so sánh: 'dry' -> 'drier' -> 'driest' (khác 'dryer' = máy sấy)."),
    ("A1", "wet", "/wet/", "adjective", ["daily"], "Covered with rain, water, or liquid; not dry yet.", "ướt, ẩm ướt", ["wetter", "wettest"], [
        "Hold umbrellas tightly so chilly rain does not leave backpacks wet.",
        "Walk slowly across wet tiled floors after cleaning."
    ], [
        "Cầm chắc chiếc ô để mưa lạnh không làm ướt ba lô.",
        "Đi chậm qua nền gạch ướt sau khi vừa lau dọn."
    ], ["get wet", "wet floor", "wet weather"], "Floor is more wet today.", "The floor is wetter today.", "Tính từ ngắn 'wet' chia so sánh hơn bằng cách gấp đôi 't' thêm '-er': 'wetter'.", ["damp", "soaked"], ["dry"], "Gấp đôi chữ 't': 'wet' -> 'wetter' -> 'wettest'."),
    ("A1", "salty", "/ˈsɔːl.ti/", "adjective", ["daily"], "Tasting noticeably of salt, like sea water or roasted peanuts.", "mặn", ["saltier", "saltiest"], [
        "Drink plenty of cool clear water after eating salty fried snacks.",
        "Ocean breezes leave a faint salty taste along coastal bicycle paths."
    ], [
        "Uống nhiều nước lọc mát sau khi ăn đồ ăn vặt chiên mặn.",
        "Gió biển để lại vị hơi mặn dọc theo những con đường đạp xe ven biển."
    ], ["salty food", "too salty", "salty water"], "The soup tastes very salt.", "The soup tastes very salty.", "Cần tính từ 'salty' sau 'tastes', không dùng danh từ 'salt'.", ["briny", "savory"], ["sweet", "bland"], "Danh từ 'salt' (muối) + '-y' = tính từ 'salty' (mặn)."),
    ("A1", "bitter", "/ˈbɪt.ər/", "adjective", ["daily"], "Having a sharp unsweetened taste like dark cocoa or strong black coffee.", "đắng", ["bitterer", "bitterest"], [
        "Pure dark chocolate tastes slightly bitter before you add warm sweet milk.",
        "Traditional herbal tea smells earthy yet tastes mildly bitter."
    ], [
        "Sô-cô-la đen nguyên chất có vị hơi đắng trước khi bạn pha thêm sữa ấm ngọt.",
        "Trà thảo mộc truyền thống có mùi đất dịu nhưng vị hơi đắng nhẹ."
    ], ["bitter coffee", "bitter taste", "bitter cold"], "Black coffee is bitter taste.", "Black coffee has a bitter taste.", "Nói 'Black coffee tastes bitter' hoặc 'has a bitter taste'.", ["sharp", "acrid"], ["sweet"], "Bộ 5 vị giác A1: 'sweet', 'sour', 'salty', 'bitter', 'spicy'."),
    ("A1", "spicy", "/ˈspaɪ.si/", "adjective", ["daily"], "Flavored strongly with hot chili pepper, ginger, or warm spices.", "cay, đậm gia vị", ["spicier", "spiciest"], [
        "Hue beef noodle soup tastes wonderfully spicy with fresh red chili.",
        "Order mild soup if spicy dishes make your tongue feel hot."
    ], [
        "Bún bò Huế có vị cay nồng tuyệt vời với ớt đỏ tươi.",
        "Hãy gọi súp nhẹ nếu các món cay làm lưỡi bạn cảm thấy nóng rát."
    ], ["spicy food", "mild or spicy", "spicy soup"], "I don't eat hot spicyly.", "I don't eat spicy food.", "Không thêm '-ly' vào tính từ 'spicy'; dùng trực tiếp 'spicy food'.", ["hot", "peppery"], ["mild", "bland"], "Đối nghĩa khi gọi món ở nhà hàng: 'spicy' (cay) vs 'mild' (không cay/nhẹ vị)."),
    ("A1", "fresh", "/freʃ/", "adjective", ["daily"], "Recently picked, baked, or caught; cool, clean, and not stale.", "tươi mới, trong lành", ["fresher", "freshest"], [
        "Morning park air feels wonderfully fresh right after spring showers.",
        "Buy fresh green vegetables at the street market before eight o'clock."
    ], [
        "Không khí công viên buổi sáng mang cảm giác tươi mát dễ chịu ngay sau cơn mưa xuân.",
        "Mua rau xanh tươi ở chợ phố trước tám giờ sáng."
    ], ["fresh air", "fresh fruit", "fresh water"], "Bread smells freshly today.", "The bread smells fresh today.", "Sau động từ cảm giác 'smell/look/taste' dùng tính từ 'fresh', không dùng trạng từ.", ["crisp", "new"], ["stale", "old"], "Đọc rõ âm /ʃ/ ở cuối: 'fresh' (tươi), khác 'flesh' (thịt)."),
    ("A1", "delicious", "/dɪˈlɪʃ.əs/", "adjective", ["daily"], "Having a very pleasant taste or tempting aroma.", "ngon miệng, thơm ngon", [], [
        "Homemade chicken noodle soup tastes delicious on rainy winter evenings.",
        "Everyone smiled after tasting the warm cinnamon apples."
    ], [
        "Món phở gà nấu tại nhà thơm ngon tuyệt vời vào những buổi tối mùa đông mưa.",
        "Mọi người đều mỉm cười sau khi nếm thử món táo nướng quế ấm."
    ], ["delicious meal", "smell delicious", "taste delicious"], "This food is very delicious.", "This food is delicious.", "'Delicious' vốn là tính từ cực cấp mang nghĩa rất ngon, tránh dùng 'very delicious' (dùng 'really/truly delicious').", ["tasty", "yummy"], ["tasteless"], "Tránh ghép 'very delicious' trong văn hay — thay bằng 'absolutely/really delicious' hoặc 'tasty'."),
    ("A1", "nice", "/naɪs/", "adjective", ["daily", "general"], "Pleasant, kind, polite, or attractive in a friendly everyday way.", "tốt, dễ thương, đẹp", ["nicer", "nicest"], [
        "What a nice sunny morning for reading short stories on the balcony!",
        "Thank you for such a nice polite reply to our team invitation."
    ], [
        "Thật là một buổi sáng đầy nắng đẹp để đọc truyện ngắn ngoài ban công!",
        "Cảm ơn bạn vì phản hồi lịch sự và dễ mến cho lời mời của nhóm chúng tôi."
    ], ["nice to meet you", "have a nice day", "nice weather"], "Have nice weekend!", "Have a nice weekend!", "Danh từ đếm được số ít 'weekend' cần mạo từ 'a' ('Have a nice weekend!').", ["pleasant", "kind"], ["rude", "nasty"], "Câu chúc kinh điển mỗi chiều thứ Sáu: 'Have a nice weekend!'."),
    ("A1", "fine", "/faɪn/", "adjective", ["daily"], "Healthy, satisfactory, clear and dry, or made of tiny delicate threads.", "khỏe, ổn, đẹp (trời)", ["finer", "finest"], [
        "I am doing fine today, ready to review twenty new vocabulary cards.",
        "Fine sunny weather brings happy families to the weekend flower fair."
    ], [
        "Hôm nay tôi khỏe và ổn, sẵn sàng ôn hai mươi thẻ từ vựng mới.",
        "Thời tiết nắng đẹp đưa các gia đình vui vẻ tới hội chợ hoa cuối tuần."
    ], ["I am fine", "fine weather", "feel fine"], "I am very fine, thank you.", "I am fine, thank you.", "Không cần thêm 'very' trước 'fine' khi đáp lời chào hỏi thông thường.", ["well", "good"], ["sick", "poor"], "Đáp lại 'How are you?': 'I'm fine, thanks' hoặc tự nhiên hơn 'I'm doing great!'."),
    ("A1", "great", "/ɡreɪt/", "adjective", ["general", "daily"], "Very good, impressive, or unusually large in amount or degree.", "tuyệt vời, vĩ đại", ["greater", "greatest"], [
        "You did a great job finishing all five speaking rounds calmly.",
        "Regular evening review makes a great difference over three short months."
    ], [
        "Bạn đã làm rất tuyệt khi hoàn thành bình tĩnh cả năm vòng luyện nói.",
        "Việc ôn tập đều đặn buổi tối tạo ra khác biệt lớn chỉ sau ba tháng ngắn."
    ], ["great job", "great idea", "feel great"], "That is great idea!", "That is a great idea!", "Danh từ đếm được số ít 'idea' cần mạo từ 'a': 'a great idea!'.", ["wonderful", "excellent"], ["terrible"], "Đồng âm với 'grate' (nạo sợi): /ɡreɪt/."),
    ("A1", "wonderful", "/ˈwʌn.də.fəl/", "adjective", ["daily", "general"], "Causing cheerful delight, admiration, and warm enjoyment.", "tuyệt vời, kỳ diệu", [], [
        "Warm winter fairy lights gave the library reading hall a wonderful glow.",
        "Spending Sunday afternoon cooking with grandparents feels wonderful."
    ], [
        "Ánh đèn mùa đông ấm áp mang lại cho phòng đọc thư viện vẻ lung linh tuyệt vời.",
        "Dành buổi chiều Chủ nhật nấu ăn cùng ông bà mang lại cảm giác thật tuyệt."
    ], ["wonderful time", "wonderful news", "look wonderful"], "We had wonderful time.", "We had a wonderful time.", "Cụm cố định mang nghĩa vui vẻ luôn có mạo từ 'a': 'have a wonderful time'.", ["fantastic", "lovely"], ["awful"], "Ghép 'wonder' (ngạc nhiên thích thú) + '-ful' (chú ý chỉ 1 chữ l ở cuối)."),
    ("A1", "funny", "/ˈfʌn.i/", "adjective", ["daily"], "Making people laugh cheerfully with clever jokes or silly surprises.", "hài hước, buồn cười", ["funnier", "funniest"], [
        "Uncle Nam told a funny story about dropping his sunglasses in rice soup.",
        "Short comic strips make learning daily idioms surprisingly funny."
    ], [
        "Chú Nam kể một câu chuyện hài hước về chuyện làm rơi kính râm vào bát phở.",
        "Truyện tranh ngắn giúp việc học thành ngữ hằng ngày trở nên vui nhộn bất ngờ."
    ], ["funny story", "funny joke", "sound funny"], "The picnic was very funny.", "The picnic was a lot of fun.", "Phân biệt: 'funny' = gây cười hài hước; buổi dã ngoại vui thích dùng 'fun'.", ["humorous", "amusing"], ["serious", "boring"], "Cảnh báo bẫy: 'fun' (niềm vui từ trải nghiệm) khác 'funny' (gây cười)."),
    ("A1", "cute", "/kjuːt/", "adjective", ["daily"], "Small, charming, and sweet in a way that makes people smile warmly.", "dễ thương, đáng yêu", ["cuter", "cutest"], [
        "Look at the cute brown otter wearing a soft crimson winter scarf.",
        "Children drew cute paper snowmen along the top margin of their cards."
    ], [
        "Nhìn chú rái cá nâu dễ thương quàng chiếc khăn len đỏ thẫm mềm mại kìa.",
        "Các em nhỏ vẽ những người tuyết giấy đáng yêu dọc lề trên tấm thiệp."
    ], ["cute animal", "so cute", "cute smile"], "The puppy looks cutely.", "The puppy looks cute.", "Sau động từ liên kết 'look/sound/seem' dùng tính từ 'cute', không thêm '-ly'.", ["adorable", "sweet"], ["ugly"], "Âm chữ 'u' đọc thành /juː/: /kjuːt/."),
    ("A1", "sad", "/sæd/", "adjective", ["daily"], "Feeling unhappy or sorrowful because something disappointing happened.", "buồn bã", ["sadder", "saddest"], [
        "Saying goodbye at the airport gate always feels slightly sad.",
        "Gentle piano music sounded quiet and sad in the final movie scene."
    ], [
        "Nói lời tạm biệt ở cổng sân bay lúc nào cũng mang chút cảm giác buồn.",
        "Tiếng đàn dương cầm nhẹ vang lên êm ái và đượm buồn ở cảnh cuối phim."
    ], ["feel sad", "sad news", "sad song"], "Why you look sad?", "Why do you look sad?", "Câu hỏi có động từ thường 'look' phải mượn trợ động từ 'do': 'Why do you look sad?'.", ["unhappy", "down"], ["happy", "cheerful"], "Gấp đôi chữ 'd' khi so sánh: 'sad' -> 'sadder' -> 'saddest'."),
    ("A1", "bored", "/bɔːd/", "adjective", ["daily"], "Feeling tired and uninterested because nothing exciting is happening.", "chán nản, buồn chán", [], [
        "Interactive word games keep learners sharp so nobody feels bored.",
        "He felt bored waiting two hours for delayed bus connections."
    ], [
        "Trò chơi ghép chữ tương tác giúp người học hào hứng nên không ai thấy chán.",
        "Anh ấy cảm thấy buồn chán khi phải đợi hai tiếng nối chuyến xe buýt bị trễ."
    ], ["get bored", "bored with", "feel bored"], "I am boring in this room.", "I am bored in this room.", "Phân biệt rõ: 'I am bored' (tôi thấy chán), còn 'I am boring' nghĩa là 'tôi là người nhàm chán'!", ["uninterested"], ["excited", "interested"], "Quy tắc cảm xúc -ed/-ing: người cảm thấy dùng '-ed' ('bored'), vật gây ra dùng '-ing' ('boring')."),
    ("A1", "ready", "/ˈred.i/", "adjective", ["general", "daily"], "Fully prepared and packed to start a trip, lesson, or test immediately.", "sẵn sàng", ["readier", "readiest"], [
        "Check your microphone once so you are ready before starting speaking mode.",
        "Warm cinnamon rolls are ready on the wooden tray beside the oven."
    ], [
        "Kiểm tra micro một lần để bạn sẵn sàng trước khi bắt đầu chế độ luyện nói.",
        "Bánh quế ấm đã sẵn sàng trên khay gỗ bên cạnh lò nướng."
    ], ["get ready", "ready for", "ready to go"], "Are you ready for start?", "Are you ready to start?", "'Ready FOR + Danh từ' ('ready for lunch') nhưng 'ready TO + Động từ' ('ready to start').", ["prepared", "set"], ["unprepared"], "Mẹo giới từ: 'ready FOR + Noun', 'ready TO + Verb'."),
    ("A1", "sure", "/ʃʊər/", "adjective", ["general", "daily"], "Certain without doubt that a fact or answer is correct.", "chắc chắn", ["surer", "surest"], [
        "Make sure every sentence begins clearly with a capital letter.",
        "Are you sure the green bus stops directly outside the post office?"
    ], [
        "Hãy bảo đảm mọi câu đều bắt đầu rõ ràng bằng chữ cái viết hoa.",
        "Bạn có chắc chắn xe buýt xanh dừng ngay bên ngoài bưu điện không?"
    ], ["make sure", "for sure", "be sure about"], "I am sure about go tomorrow.", "I am sure about going tomorrow.", "Sau giới từ 'about/of' dùng V-ing ('about going') hoặc dùng 'sure to V'.", ["certain", "confident"], ["unsure"], "Chữ 's' đầu đọc thành /ʃ/: 'sure' /ʃʊər/ giống 'sugar'."),
    ("A1", "true", "/truː/", "adjective", ["general"], "Matching real facts and reality; honest and not invented.", "đúng, có thật, chân thật", ["truer", "truest"], [
        "Decide whether each comprehension statement about the email is true or false.",
        "Regular daily practice helps every beginner's speaking dream come true."
    ], [
        "Hãy chọn xem từng nhận định đọc hiểu về email là đúng hay sai.",
        "Luyện tập đều đặn hằng ngày giúp ước mơ giao tiếp của mọi người mới thành sự thật."
    ], ["true or false", "come true", "true story"], "That story is very true.", "That story is completely true.", "Dùng 'completely/really true' tự nhiên hơn 'very true'.", ["factual", "accurate"], ["false", "wrong"], "Cặp bài tập đọc hiểu kinh điển: 'True or False' (Đúng hay Sai)."),
    ("A1", "right", "/raɪt/", "adjective", ["general", "daily"], "Accurate and correct, or located on the side opposite left.", "đúng đắn, bên phải", [], [
        "Pick the right verb tense by checking yesterday or tomorrow time clues.",
        "Turn right immediately after crossing the wide stone river bridge."
    ], [
        "Chọn đúng thì động từ bằng cách xem manh mối thời gian hôm qua hay ngày mai.",
        "Rẽ phải ngay sau khi đi qua cây cầu đá rộng bắc qua sông."
    ], ["turn right", "all right", "right answer"], "Your answer is rightly.", "Your answer is right.", "Sau 'is' dùng tính từ 'right', không thêm '-ly'.", ["correct", "accurate"], ["wrong", "left"], "Hai nghĩa lớn đối lập hai từ khác nhau: 'right' vs 'wrong' (đúng/sai), 'right' vs 'left' (phải/trái)."),
    ("A1", "wrong", "/rɒŋ/", "adjective", ["general", "daily"], "Containing a mistake or error, or unsuitable for the situation.", "sai, nhầm lẫn", [], [
        "Do not worry when one choice is wrong—read the Vietnamese explanation calmly.",
        "Oops, I boarded the wrong city bus heading south instead of north."
    ], [
        "Đừng lo khi một lựa chọn bị sai — hãy đọc bình tĩnh phần giải thích tiếng Việt.",
        "Ôi, tôi lên nhầm chuyến xe buýt thành phố đi hướng nam thay vì hướng bắc rồi."
    ], ["wrong answer", "go wrong", "nothing wrong"], "What is wrong with you?", "What is the matter? / What's wrong?", "'What's wrong?' dùng hỏi sự cố; 'wrong' có chữ 'w' đứng đầu câm hoàn toàn (/rɒŋ/).", ["incorrect", "mistaken"], ["right", "correct"], "Âm 'w' trước 'r' luôn câm: 'wrong' /rɒŋ/, giống 'write' /raɪt/."),
    ("A1", "special", "/ˈspeʃ.əl/", "adjective", ["daily", "general"], "Different from ordinary everyday things in a memorable, valued way.", "đặc biệt", [], [
        "Our community center hosts a special winter story night every December.",
        "Grandmother prepared a special herbal tea recipe just for guests."
    ], [
        "Trung tâm cộng đồng tổ chức một đêm kể chuyện mùa đông đặc biệt vào mỗi tháng Mười Hai.",
        "Bà đã chuẩn bị một công thức trà thảo mộc đặc biệt dành riêng cho khách."
    ], ["special day", "special gift", "nothing special"], "Today is a special day very much.", "Today is a very special day.", "Đặt trạng từ mức độ 'very' ngay trước tính từ 'special'.", ["unique", "memorable"], ["ordinary", "common"], "Đọc chữ '-ci-' thành /ʃ/: SPE-cial /ˈspeʃ.əl/."),
    ("A1", "important", "/ɪmˈpɔː.tənt/", "adjective", ["general", "business"], "Having great value, serious meaning, or strong effect on results.", "quan trọng", [], [
        "Checking clear pronunciation early is an important step for every beginner.",
        "Save important homework dates clearly on your bedroom calendar."
    ], [
        "Kiểm tra phát âm chuẩn từ sớm là bước quan trọng đối với mọi người mới học.",
        "Lưu rõ các ngày nộp bài quan trọng lên tờ lịch phòng ngủ."
    ], ["most important", "important point", "very important"], "Listening is importance for fluency.", "Listening is important for fluency.", "Sau 'is' phải dùng tính từ 'important', còn 'importance' là danh từ (tầm quan trọng).", ["essential", "vital"], ["minor", "trivial"], "Đuôi '-ant' là tính từ ('important'), đuôi '-ance' là danh từ ('importance')."),
    ("A1", "favorite", "/ˈfeɪ.vər.ɪt/", "adjective", ["daily"], "Liked more warmly than all other choices of the same kind.", "yêu thích nhất", [], [
        "Beef noodle soup remains my favorite winter meal after rainy lectures.",
        "Which speaking studio mode is your favorite for daily practice?"
    ], [
        "Phở bò vẫn là món ăn mùa đông yêu thích nhất của tôi sau những buổi học trời mưa.",
        "Chế độ luyện nói nào là lựa chọn yêu thích nhất của bạn để tập hằng ngày?"
    ], ["favorite food", "favorite color", "favorite book"], "Tea is my most favorite drink.", "Tea is my favorite drink.", "'Favorite' bản thân đã mang nghĩa thích NHẤT rồi, tuyệt đối không ghép 'most favorite'.", ["preferred", "beloved"], ["least liked"], "Luật sắt: KHÔNG BAO GIỜ nói 'most favorite' vì nghĩa gốc đã là số 1 rồi! (Anh-Anh viết 'favourite')."),
    ("A1", "white", "/waɪt/", "adjective", ["daily"], "Having the pure bright color of fresh winter snow, milk, or clean notebook paper.", "màu trắng", ["whiter", "whitest"], [
        "Soft white snow settled quietly onto tall pine trees outside.",
        "Clean white plates made bright green salads stand out nicely."
    ], [
        "Tuyết trắng mịn phủ êm ái lên những cây thông cao bên ngoài.",
        "Những chiếc đĩa trắng sạch làm món rau trộn xanh tươi nổi bật đẹp mắt."
    ], ["white snow", "white paper", "black and white"], "She wears a shirt white.", "She wears a white shirt.", "Tính từ màu sắc 'white' luôn đứng trước danh từ 'shirt'.", ["snowy", "ivory"], ["black", "dark"], "Chữ 'h' sau 'w' trong 'white' thường câm: đọc /waɪt/."),
    ("A1", "red", "/red/", "adjective", ["daily"], "Having the warm bright color of ripe strawberries or holiday ribbons.", "màu đỏ", ["redder", "reddest"], [
        "Bright red holiday envelopes bring joyful smiles to children during Tet.",
        "Stop smoothly whenever the street traffic light glows red."
    ], [
        "Phong bao lì xì đỏ tươi mang lại nụ cười rạng rỡ cho trẻ em dịp Tết.",
        "Dừng xe êm ái bất cứ khi nào đèn giao thông chuyển màu đỏ."
    ], ["red apple", "red light", "bright red"], "Stop at red traffic.", "Stop at the red traffic light.", "Phải đủ danh từ 'traffic light' (đèn giao thông) kèm mạo từ 'the'.", ["crimson", "scarlet"], [], "Phát âm giống hệt quá khứ của động từ 'read' (/red/); gấp đôi 'd' trong 'redder'."),
    ("A1", "yellow", "/ˈjel.əʊ/", "adjective", ["daily"], "Having the sunny golden color of ripe lemons, bananas, or autumn leaves.", "màu vàng", ["yellower", "yellowest"], [
        "Yellow autumn leaves drifted slowly across quiet campus footpaths.",
        "Warm yellow porch lights welcomed travelers home in misty twilight."
    ], [
        "Lá thu vàng rơi nhẹ nhàng dọc theo những lối đi yên tĩnh trong khuôn viên trường.",
        "Ánh đèn hiên nhà vàng ấm đón người đi xa trở về trong ánh chạng vạng mờ sương."
    ], ["yellow banana", "bright yellow", "yellow light"], "She has a bag yellow.", "She has a yellow bag.", "Tính từ chỉ màu đứng trước danh từ ('a yellow bag').", ["golden", "lemon"], [], "Bắt đầu bằng phụ âm /j/ ('y') nên dùng mạo từ 'a yellow lemon'."),
    ("A1", "pink", "/pɪŋk/", "adjective", ["daily"], "Having a soft pale reddish color like spring peach blossoms.", "màu hồng", ["pinker", "pinkest"], [
        "Delicate pink peach blossoms brighten living rooms before Lunar New Year.",
        "She tied a neat pink ribbon around the wrapped birthday gift box."
    ], [
        "Những cành hoa đào hồng phớt làm bừng sáng phòng khách trước Tết Nguyên Đán.",
        "Cô ấy thắt một chiếc nơ hồng gọn gàng quanh hộp quà sinh nhật đã gói."
    ], ["pink flower", "light pink", "pink ribbon"], "The sky turned into pink.", "The sky turned pink.", "Sau 'turn' chỉ biến đổi màu sắc dùng thẳng tính từ 'pink', không thêm 'into'.", ["rose", "blush"], [], "Màu pha tự nhiên: 'red' (đỏ) + 'white' (trắng) = 'pink' (hồng)."),
    ("A1", "purple", "/ˈpɜː.pəl/", "adjective", ["daily"], "Having the rich mixed color between red and blue, like ripe sweet grapes.", "màu tím", [], [
        "Purple morning flowers bloomed brightly along the wooden garden fence.",
        "Sweet purple sticky rice smells wonderful wrapped inside green leaves."
    ], [
        "Những bông hoa buổi sáng màu tím nở rực rỡ dọc hàng rào gỗ khu vườn.",
        "Xôi nếp cẩm tím thơm ngậy thật tuyệt khi gói trong lá xanh."
    ], ["purple grape", "deep purple", "light purple"], "I like purple color.", "I like purple. / I like the color purple.", "Không nói 'purple color'; nói ngắn gọn 'I like purple' hoặc 'the color purple'.", ["violet", "lavender"], [], "Đọc âm /ɜː/ dài ở âm đầu: PUR-ple /ˈpɜː.pəl/."),
    ("A1", "silver", "/ˈsɪl.vər/", "adjective", ["daily"], "Having the shiny bright grey-white color of polished sterling metal.", "màu bạc, kim loại bạc", [], [
        "Silver moonlight shimmered gently over calm harbor waves at midnight.",
        "Two bright silver spoons rested beside warm porcelain tea cups."
    ], [
        "Ánh trăng bạc lấp lánh dịu nhẹ trên mặt sóng cảng yên ả lúc nửa đêm.",
        "Hai chiếc thìa bạc sáng đặt bên cạnh những tách trà sứ ấm."
    ], ["silver medal", "silver spoon", "silver hair"], "He won the silverly medal.", "He won the silver medal.", "Không thêm '-ly'; dùng trực tiếp 'silver' trước danh từ 'medal'.", ["metallic grey"], ["gold"], "Thứ hạng huy chương: 'gold' (vàng) - 'silver' (bạc) - 'bronze' (đồng)."),
]
