"""Vietnamese-first Deep Explanation Engine for LexiLingo game sessions.

Produces rich 12+ field pedagogical explanations ONLY after answer submission
while preserving all legacy explanation keys (`summary`, `rule`, `example`,
`option_explanations`) for full backward compatibility.
"""

from __future__ import annotations

import re
from typing import Any


CEFR_NOTES: dict[str, str] = {
    "A1": "Cấp độ A1 (Sơ cấp): Cấu trúc nền tảng dùng hằng ngày trong giao tiếp cơ bản.",
    "A2": "Cấp độ A2 (Tiền trung cấp): Diễn đạt thói quen, sự kiện quá khứ, kế hoạch tương lai và so sánh.",
    "B1": "Cấp độ B1 (Trung cấp): Diễn đạt kinh nghiệm, suy luận bằng modal verbs và liên kết ý mạch lạc.",
    "B2": "Cấp độ B2 (Trung cao cấp): Sử dụng câu bị động nhiều thì, câu điều kiện và ngữ cảnh trang trọng hơn.",
    "C1": "Cấp độ C1 (Cao cấp): Cấu trúc đảo ngữ, giả định thức (subjunctive) và văn phong học thuật/báo chí.",
    "C2": "Cấp độ C2 (Thành thạo): Cấu trúc nhượng bộ trang trọng, đảo ngữ điều kiện nâng cao và sắc thái tinh tế.",
}


def _cefr_depth_tier(cefr_level: str | None) -> str:
    lvl = (cefr_level or "B1").strip().upper()
    if lvl in {"A1", "A2"}:
        return "foundational"
    if lvl in {"C1", "C2"}:
        return "advanced"
    return "intermediate"


_TOPIC_MEMORY_TIPS: dict[str, str] = {
    "to_be": "Mẹo nhớ nhanh: I đi với am; số ít (1 người/vật) đi với is; số nhiều hoặc You đi với are.",
    "present_simple": "Mẹo nhớ nhanh: Ngôi He/She/It thêm s/es ở câu khẳng định; khi đã mượn Do/Does thì động từ quay về nguyên mẫu.",
    "possessives": "Mẹo nhớ nhanh: Tính từ sở hữu luôn kéo theo danh từ (my book); đại từ sở hữu đứng một mình thay thế luôn danh từ (mine/hers).",
    "articles": "Mẹo nhớ nhanh: Đừng nhìn mặt chữ — hãy nghe âm đầu: âm nguyên âm → 'an' (an hour), âm phụ âm → 'a' (a university).",
    "past_simple": "Mẹo nhớ nhanh: Thấy yesterday / ago / last → chia V2/-ed (hoặc was/were); đã có 'did/didn't' thì động từ trở về V-inf.",
    "future": "Mẹo nhớ nhanh: Kế hoạch có sẵn → be going to + V; trong mệnh đề sau when/as soon as mang nghĩa tương lai vẫn dùng Hiện tại đơn.",
    "present_perfect": "Mẹo nhớ nhanh: Since + Mốc thời gian (since 2018), For + Khoảng thời gian (for 5 years); hành động gắn tới hiện tại dùng have/has + V3.",
    "modals": "Mẹo nhớ nhanh: Sau modal verb (can/must/should/might) luôn dùng V-inf nguyên mẫu; mustn't là cấm đoán, don't have to mới là không cần.",
    "passive": "Mẹo nhớ nhanh: Công thức cốt lõi luôn là 'be + V3/-ed' — giữ nguyên thì của câu bằng cách chia động từ 'be'.",
    "conditional": "Mẹo nhớ nhanh: Mệnh đề chứa 'If/Unless' không dùng 'will/would'; lùi 1 thì cho giả định hiện tại (Loại 2) hoặc quá khứ (Loại 3).",
    "inversion": "Mẹo nhớ nhanh: Trạng từ phủ định đứng đầu → đảo 'Trợ động từ + S + V'; với Not until/Only after chỉ đảo ở mệnh đề chính phía sau.",
    "subjunctive": "Mẹo nhớ nhanh: Insist / Recommend / Essential + that + S → động từ giữ nguyên thể không 'to' (hoặc be + V3), bất chấp chủ ngữ ngôi nào.",
    "advanced_conditionals": "Mẹo nhớ nhanh: Bỏ 'If' để đảo trợ động từ lên đầu: Were + S + to V (Loại 2) và Had + S + V3 (Loại 3).",
    "concession": "Mẹo nhớ nhanh: Notwithstanding / Despite đi với cụm danh từ; However + Adj + S + may be và Try as + S + might diễn đạt nhượng bộ trang trọng.",
}


_TOPIC_CONTEXT_EXAMPLES: dict[str, tuple[str, str]] = {
    "daily": (
        "On a busy weekday morning, learning how to use '{w}' makes everyday conversation much clearer.",
        "Vào buổi sáng ngày thường bận rộn, biết cách dùng '{w}' ({vi}) giúp giao tiếp hằng ngày rõ ràng hơn.",
    ),
    "travel": (
        "At the airport or hotel check-in desk, travellers often rely on '{w}' to ask for help.",
        "Tại sân bay hay quầy nhận phòng khách sạn, du khách thường dùng '{w}' ({vi}) để trao đổi và nhờ hỗ trợ.",
    ),
    "business": (
        "During a quarterly project review, teammates used '{w}' to align on priorities.",
        "Trong buổi rà soát dự án theo quý, cả nhóm đã dùng '{w}' ({vi}) để thống nhất mức độ ưu tiên.",
    ),
    "technology": (
        "When testing the updated application, engineers discussed '{w}' in the release notes.",
        "Khi kiểm thử phiên bản ứng dụng mới, các kỹ sư đã đề cập '{w}' ({vi}) trong ghi chú phát hành.",
    ),
    "science": (
        "While documenting the lab experiment, researchers carefully verified the meaning of '{w}'.",
        "Khi ghi chép thí nghiệm trong phòng lab, các nhà nghiên cứu kiểm tra kỹ khái niệm '{w}' ({vi}).",
    ),
    "education": (
        "Before writing the seminar essay, students practiced '{w}' in two real sentences.",
        "Trước khi viết bài luận chuyên đề, sinh viên luyện dùng '{w}' ({vi}) trong hai câu ngữ cảnh thực tế.",
    ),
    "health": (
        "During a routine check-up, the doctor explained '{w}' in clear, reassuring language.",
        "Trong buổi khám sức khỏe định kỳ, bác sĩ giải thích '{w}' ({vi}) bằng ngôn ngữ rõ ràng, dễ hiểu.",
    ),
}

_CONTRACTION_ALIASES: dict[str, list[str]] = {
    "haven't seen": ["have not seen"],
    "have not seen": ["haven't seen"],
    "doesn't": ["does not"],
    "does not": ["doesn't"],
    "don't": ["do not"],
    "do not": ["don't"],
    "didn't": ["did not"],
    "did not": ["didn't"],
    "isn't": ["is not"],
    "is not": ["isn't"],
    "aren't": ["are not"],
    "are not": ["aren't"],
    "wasn't": ["was not"],
    "was not": ["wasn't"],
    "weren't": ["were not"],
    "were not": ["weren't"],
    "mustn't": ["must not"],
    "must not": ["mustn't"],
    "can't": ["cannot", "can not"],
    "cannot": ["can't"],
    "won't": ["will not"],
    "will not": ["won't"],
}

_TOPIC_KNOWLEDGE: dict[str, dict[str, Any]] = {
    "to_be": {
        "grammar_rule": "Động từ 'to be' chia theo chủ ngữ: I → am | He/She/It/Danh từ số ít → is | You/We/They/Danh từ số nhiều → are.",
        "examples": [
            {"en": "My sister is an engineer in Hanoi.", "vi": "Chị gái tôi là kỹ sư ở Hà Nội."},
            {"en": "There are three books on the desk.", "vi": "Có ba quyển sách trên bàn."},
        ],
        "common_mistakes": [
            "Nhầm 'is' và 'are' khi câu bắt đầu bằng 'There is / There are' — phải nhìn vào danh từ đứng sau động từ.",
            "Quên chia 'to be' và dùng dạng nguyên mẫu 'be' làm động từ chính ở thì hiện tại.",
        ],
        "related_patterns": [
            "There is + danh từ số ít / không đếm được",
            "There are + danh từ số nhiều",
            "S + am/is/are + danh từ / tính từ",
        ],
        "review_recommendation": "Ôn lại bảng chia động từ to be (am/is/are) và mẫu câu There is/There are.",
    },
    "present_simple": {
        "grammar_rule": "Thì Hiện tại đơn diễn tả thói quen, sự thật hiển nhiên: S (he/she/it) + V-s/es; câu hỏi/phủ định dùng Do/Does + S + V-nguyên thể.",
        "examples": [
            {"en": "She goes to the library every Saturday.", "vi": "Cô ấy đến thư viện vào mỗi thứ Bảy."},
            {"en": "He doesn't drink coffee in the evening.", "vi": "Anh ấy không uống cà phê vào buổi tối."},
        ],
        "common_mistakes": [
            "Chia thêm -s/-es vào động từ chính sau trợ động từ 'doesn't' hoặc trong câu hỏi 'Does he...?'",
            "Quên thêm -s/-es với chủ ngữ ngôi thứ 3 số ít (he, she, it, tên riêng).",
        ],
        "related_patterns": [
            "Do/Does + S + V-inf?",
            "S + don't/doesn't + V-inf",
            "Trạng từ tần suất: always, usually, every day",
        ],
        "review_recommendation": "Luyện phân biệt trợ động từ Do/Does và giữ nguyên mẫu động từ sau doesn't.",
    },
    "possessives": {
        "grammar_rule": "Tính từ sở hữu (my, your, his, her, its, our, their) đứng trước danh từ; đại từ sở hữu (mine, yours, his, hers, ours, theirs) đứng độc lập thay thế cho cụm danh từ.",
        "examples": [
            {"en": "This is my notebook, and that one is hers.", "vi": "Đây là vở của tôi, còn quyển kia là của cô ấy."},
            {"en": "The dog wagged its tail happily.", "vi": "Con chó vẫy đuôi một cách vui vẻ."},
        ],
        "common_mistakes": [
            "Nhầm 'its' (tính từ sở hữu: của nó) với 'it's' (viết tắt của it is / it has).",
            "Dùng 'her' đứng một mình cuối câu thay vì đại từ sở hữu 'hers'.",
        ],
        "related_patterns": [
            "Tính từ sở hữu + Danh từ (my book)",
            "Đại từ sở hữu không cần danh từ theo sau (mine/hers/theirs)",
            "Whose + Danh từ + is this?",
        ],
        "review_recommendation": "So sánh cặp tính từ sở hữu (my/her/their) và đại từ sở hữu (mine/hers/theirs).",
    },
    "articles": {
        "grammar_rule": "Dùng 'an' trước âm nguyên âm (a, e, i, o, u), 'a' trước âm phụ âm (số ít đếm được chưa xác định), và 'the' khi danh từ đã xác định rõ.",
        "examples": [
            {"en": "I bought an umbrella and a raincoat.", "vi": "Tôi đã mua một chiếc ô và một chiếc áo mưa."},
            {"en": "The book you lent me yesterday is fascinating.", "vi": "Quyển sách bạn cho tôi mượn hôm qua rất hấp dẫn."},
        ],
        "common_mistakes": [
            "Chỉ nhìn chữ cái đầu mà quên xét cách phát âm (ví dụ: 'an hour', 'a university').",
            "Bỏ trống mạo từ trước danh từ đếm được số ít.",
        ],
        "related_patterns": [
            "a + phụ âm / an + nguyên âm",
            "the + danh từ đã nhắc tới hoặc duy nhất",
        ],
        "review_recommendation": "Ôn cách chọn mạo từ a/an theo âm đầu và cách dùng 'the' cho đối tượng xác định.",
    },
    "past_simple": {
        "grammar_rule": "Thì Quá khứ đơn diễn tả hành động đã kết thúc trong quá khứ (yesterday, last week, ago): S + V2/-ed; phủ định/nghi vấn dùng did + V-inf; 'to be' chia was/were.",
        "examples": [
            {"en": "We went to Da Nang last summer.", "vi": "Chúng tôi đã đi Đà Nẵng vào mùa hè năm ngoái."},
            {"en": "Were you at the library yesterday afternoon?", "vi": "Chiều hôm qua bạn có ở thư viện không?"},
        ],
        "common_mistakes": [
            "Dùng 'was' với chủ ngữ 'you/we/they' hoặc dùng lại động từ V2 sau 'did/didn't'.",
            "Quên dạng bất quy tắc (go → went, eat → ate, see → saw).",
        ],
        "related_patterns": [
            "S + didn't + V-inf",
            "Did + S + V-inf?",
            "S + used to + V-inf (thói quen quá khứ)",
        ],
        "review_recommendation": "Ôn lại 30 động từ bất quy tắc phổ biến và phân biệt was/were với did.",
    },
    "future": {
        "grammar_rule": "Dùng 'be going to + V-inf' cho dự định/kế hoạch tương lai; trong mệnh đề thời gian (when/as soon as/before), dùng Hiện tại đơn thay vì 'will'.",
        "examples": [
            {"en": "They are going to launch the course next month.", "vi": "Họ dự định ra mắt khóa học vào tháng tới."},
            {"en": "Text me when you arrive at the station.", "vi": "Nhắn cho tôi khi bạn tới nhà ga nhé."},
        ],
        "common_mistakes": [
            "Chia sai 'am/is/are' trước 'going to' hoặc dùng 'will' ngay sau 'when' trong mệnh đề thời gian.",
            "Nhầm 'when' (mốc thời gian) với 'during' (đi với cụm danh từ) hoặc 'since'.",
        ],
        "related_patterns": [
            "am/is/are + going to + V-inf",
            "Mệnh đề chính (will) + when + Hiện tại đơn",
        ],
        "review_recommendation": "Luyện chia 'be going to' theo chủ ngữ và mệnh đề thời gian tương lai với 'when'.",
    },
    "present_perfect": {
        "grammar_rule": "Thì Hiện tại hoàn thành (have/has + V3/-ed) diễn tả trải nghiệm (ever/never), hành động vừa xảy ra (just/already), hoặc kéo dài đến hiện tại (since + mốc, for + khoảng thời gian).",
        "examples": [
            {"en": "She has lived in Ho Chi Minh City since 2018.", "vi": "Cô ấy đã sống ở TP. Hồ Chí Minh từ năm 2018."},
            {"en": "Have you ever tried Vietnamese pho?", "vi": "Bạn đã bao giờ thử phở Việt Nam chưa?"},
        ],
        "common_mistakes": [
            "Nhầm 'for' (khoảng thời gian: for five years) với 'since' (mốc thời gian: since 2010 / since Monday).",
            "Dùng thì Quá khứ đơn khi câu có 'since', 'ever', 'never', 'already' gắn với hiện tại.",
        ],
        "related_patterns": [
            "have/has + V3/-ed",
            "since + mốc thời gian vs for + khoảng thời gian",
            "By the time + QKĐ, S + had + V3 (Quá khứ hoàn thành)",
        ],
        "review_recommendation": "Phân biệt Hiện tại hoàn thành với Quá khứ đơn và cặp từ since/for.",
    },
    "modals": {
        "grammar_rule": "Động từ khuyết thiếu (can, must, mustn't, should, might, ought to) đứng trước động từ nguyên mẫu không 'to' (trừ ought to/need to) để diễn đạt khả năng, lời khuyên, nghĩa vụ hoặc suy đoán.",
        "examples": [
            {"en": "You mustn't share your password with anyone.", "vi": "Bạn không được chia sẻ mật khẩu với bất kỳ ai."},
            {"en": "He looks tired; he must have worked all night.", "vi": "Anh ấy trông mệt mỏi; hẳn là anh ấy đã làm việc cả đêm."},
        ],
        "common_mistakes": [
            "Nhầm 'mustn't' (cấm đoán) với 'don't have to / needn't' (không cần thiết).",
            "Thêm -s hoặc 'to' ngay sau modal verbs như must, should, can, might.",
        ],
        "related_patterns": [
            "must + V-inf (nghĩa vụ / suy đoán chắc chắn)",
            "must + have + V3 (suy đoán quá khứ)",
            "should / ought to + V-inf (lời khuyên)",
        ],
        "review_recommendation": "Ôn sắc thái mức độ chắc chắn và nghĩa vụ giữa must, mustn't, should và might.",
    },
    "passive": {
        "grammar_rule": "Câu bị động dùng cấu trúc 'be (chia theo thì) + V3/-ed': Hiện tại đơn (is/are + V3), Quá khứ đơn (was/were + V3), Tiếp diễn (is/are being + V3), Tương lai (will be + V3).",
        "examples": [
            {"en": "The museum was built in the nineteenth century.", "vi": "Bảo tàng được xây dựng vào thế kỷ 19."},
            {"en": "The bridge will have been completed by December.", "vi": "Cây cầu sẽ được hoàn thành trước tháng 12."},
        ],
        "common_mistakes": [
            "Dùng dạng chủ động (built/signed) dù chủ ngữ là vật chịu tác động hoặc có 'by + tác nhân'.",
            "Quên 'being' ở bị động tiếp diễn hoặc quên 'been' ở bị động hoàn thành.",
        ],
        "related_patterns": [
            "was/were + V3/-ed (Bị động quá khứ)",
            "is/are + being + V3/-ed (Bị động tiếp diễn)",
            "S + is said/believed + to-inf / to have V3",
        ],
        "review_recommendation": "Hệ thống lại công thức bị động theo 5 thì phổ biến và cấu trúc need + V-ing.",
    },
    "conditional": {
        "grammar_rule": "Câu điều kiện: Loại 1 (If + HTĐ, will + V), Loại 2 (If + QKĐ / were, would + V), Loại 3 (If + had + V3, would have + V3). 'Unless' = 'If ... not'.",
        "examples": [
            {"en": "If I were you, I would accept the scholarship.", "vi": "Nếu tôi là bạn, tôi sẽ nhận học bổng đó."},
            {"en": "If she had left earlier, she wouldn't have missed the flight.", "vi": "Nếu cô ấy đi sớm hơn, cô ấy đã không lỡ chuyến bay."},
        ],
        "common_mistakes": [
            "Dùng 'will' hoặc 'would' ngay trong mệnh đề 'If' / 'Unless' / 'Provided that'.",
            "Nhầm điều kiện loại 2 (giả định hiện tại) với loại 3 (giả định quá khứ).",
        ],
        "related_patterns": [
            "Unless = If ... not",
            "Provided that + S + V (HTĐ), S + will + V",
            "I wish + S + had + V3 (tiếc nuối quá khứ)",
        ],
        "review_recommendation": "Ôn đối chiếu 3 loại câu điều kiện và cấu trúc I wish / Unless.",
    },
    "inversion": {
        "grammar_rule": "Khi trạng từ phủ định hoặc giới hạn đứng đầu câu (Rarely, Seldom, Little, Not until, Only after, Only when, Under no circumstances, No sooner, Scarcely), mệnh đề chính phải đảo trợ động từ lên trước chủ ngữ.",
        "examples": [
            {"en": "Rarely have I seen such dedication.", "vi": "Hiếm khi tôi thấy sự tận tâm đến vậy."},
            {"en": "Not until midnight did the train arrive.", "vi": "Mãi đến nửa đêm chuyến tàu mới tới."},
        ],
        "common_mistakes": [
            "Đảo ngữ sai mệnh đề với 'Not until' hoặc 'Only when' (phải đảo ở mệnh đề CHÍNH, không đảo ở mệnh đề phụ đứng đầu).",
            "Nhầm cặp liên từ: No sooner ... than vs Hardly/Scarcely ... when.",
        ],
        "related_patterns": [
            "No sooner + had + S + V3 + than ...",
            "Scarcely/Hardly + had + S + V3 + when ...",
            "So + adj + be + S + that ...",
        ],
        "review_recommendation": "Luyện nhận diện vị trí đảo ngữ với Not until / Only after và cặp No sooner...than.",
    },
    "subjunctive": {
        "grammar_rule": "Thức giả định cầu khiến (Mandative subjunctive): Sau các động từ/tính từ yêu cầu, đề xuất (recommend, insist, essential, imperative) + that + S + V-nguyên thể (hoặc 'be + V3' cho bị động), không chia theo ngôi hay thì.",
        "examples": [
            {"en": "The board insisted that the report be reviewed immediately.", "vi": "Hội đồng yêu cầu bản báo cáo phải được xem xét ngay lập tức."},
            {"en": "It is essential that every candidate arrive on time.", "vi": "Điều thiết yếu là mọi thí sinh đều phải đến đúng giờ."},
        ],
        "common_mistakes": [
            "Chia 'submits' hoặc 'is/was' theo thói quen hòa hợp chủ vị ở câu bình thường.",
            "Dùng 'will submit' trong mệnh đề sau 'it is essential that'.",
        ],
        "related_patterns": [
            "recommend/insist/suggest + that + S + (should) + V-inf",
            "It is essential/imperative that + S + V-inf",
        ],
        "review_recommendation": "Ghi nhớ nhóm động từ và tính từ kích hoạt thức giả định nguyên mẫu.",
    },
    "advanced_conditionals": {
        "grammar_rule": "Đảo ngữ câu điều kiện trang trọng bỏ 'If': Loại 2 (Were + S + to-V / Were it not for...), Loại 3 (Had + S + V3).",
        "examples": [
            {"en": "Were it not for your help, we would fail.", "vi": "Nếu không có sự giúp đỡ của bạn, chúng tôi đã thất bại."},
            {"en": "Had the team tested earlier, the bug would have been caught.", "vi": "Nếu đội ngũ kiểm thử sớm hơn, lỗi đã được phát hiện."},
        ],
        "common_mistakes": [
            "Dùng 'Was' thay vì 'Were' trong cấu trúc đảo ngữ điều kiện trang trọng.",
            "Nhầm kết quả quá khứ (would have + V3) với kết quả hiện tại (would + V).",
        ],
        "related_patterns": [
            "Were it not for + N, S + would (have) ...",
            "Were + S + to V, S + would + V",
            "Had + S + V3, S + would have + V3",
        ],
        "review_recommendation": "Ôn 3 công thức đảo ngữ điều kiện (Should / Were / Had) trong văn phong C1-C2.",
    },
    "concession": {
        "grammar_rule": "Cấu trúc nhượng bộ nâng cao: 'Try as + S + might', 'However + adj + S + may...', 'Much as + S + V', 'Notwithstanding + cụm danh từ', 'Be that as it may'.",
        "examples": [
            {"en": "However difficult the task may appear, do not give up.", "vi": "Dù nhiệm vụ có vẻ khó đến đâu, đừng bỏ cuộc."},
            {"en": "Notwithstanding the delay, the project succeeded.", "vi": "Bất chấp sự chậm trễ, dự án vẫn thành công."},
        ],
        "common_mistakes": [
            "Dùng 'although' trước tính từ đứng đầu theo kiểu 'however + adj + S + may be'.",
            "Dùng 'whereas/unless' trước một cụm danh từ (vốn chỉ dùng giới từ như 'notwithstanding' hoặc 'despite').",
        ],
        "related_patterns": [
            "Notwithstanding + Noun phrase (= Despite)",
            "However + Adj/Adv + S + may + V",
            "Much as + S + V (= Although)",
        ],
        "review_recommendation": "Phân biệt liên từ nối mệnh đề (although/whereas) và giới từ đi với cụm danh từ (despite/notwithstanding).",
    },
}

_SENTENCE_VI_MAP: dict[str, str] = {
    "she ___ a teacher.": "Cô ấy là một giáo viên.",
    "she ___ to school every day.": "Cô ấy đi học mỗi ngày.",
    "i ___ from vietnam.": "Tôi đến từ Việt Nam.",
    "they ___ students.": "Họ là học sinh/sinh viên.",
    "he ___ to school every day.": "Cậu ấy đi học mỗi ngày.",
    "we ___ tennis on weekends.": "Chúng tôi chơi quần vợt vào cuối tuần.",
    "___ you like coffee?": "Bạn có thích cà phê không?",
    "this is ___ book.": "Đây là quyển sách của tôi.",
    "that bag is ___.": "Chiếc túi đó là của cô ấy.",
    "i have ___ apple.": "Tôi có một quả táo.",
    "she doesn't ___ football.": "Cô ấy không thích bóng đá.",
    "there ___ a cat on the chair.": "Có một con mèo ở trên ghế.",
    "___ coat is this?": "Chiếc áo khoác này của ai?",
    "the cat drinks ___ milk.": "Con mèo uống sữa của nó.",
    "he ___ a doctor.": "Anh ấy là một bác sĩ.",
    "there ___ two cats in the garden.": "Có hai con mèo trong khu vườn.",
    "i ___ a student.": "Tôi là một học sinh.",
    "they ___ from france.": "Họ đến từ nước Pháp.",
    "he doesn't ___ pizza.": "Anh ấy không thích pizza.",
    "___ is your name?": "Tên của bạn là gì?",
    "we ___ happy today.": "Hôm nay chúng tôi rất vui.",
    "he ___ football every saturday.": "Anh ấy chơi bóng đá mỗi thứ Bảy.",
    "she ___ her homework yesterday.": "Hôm qua cô ấy đã làm bài tập về nhà.",
    "i ___ to paris last year.": "Năm ngoái tôi đã đi Paris.",
    "he ___ tv all evening.": "Anh ấy đã xem TV cả buổi tối.",
    "we ___ not eat out last night.": "Tối qua chúng tôi đã không đi ăn ngoài.",
    "she ___ going to visit her parents next sunday.": "Chủ nhật tới cô ấy sẽ đi thăm bố mẹ.",
    "they ___ going to study tonight.": "Tối nay họ sẽ học bài.",
    "i ___ going to cook dinner later.": "Lát nữa tôi sẽ nấu bữa tối.",
    "___ you at school yesterday?": "Hôm qua bạn có ở trường không?",
    "the film ___ very long.": "Bộ phim đó đã rất dài.",
    "she is the ___ student in class.": "Cô ấy là học sinh giỏi nhất trong lớp.",
    "he ran ___ than his brother.": "Cậu ấy chạy nhanh hơn anh trai mình.",
    "i will call you ___ i arrive.": "Tôi sẽ gọi cho bạn khi tôi đến nơi.",
    "we ___ going to buy a new car next month.": "Tháng tới chúng tôi sẽ mua một chiếc xe mới.",
    "___ did you go on holiday last summer?": "Mùa hè năm ngoái bạn đã đi nghỉ ở đâu?",
    "i ___ to paris next week.": "Tuần tới tôi sẽ đi Paris.",
    "she is ___ than her sister.": "Cô ấy cao hơn chị/em gái của mình.",
    "i ___ watch tv when i was young.": "Khi còn nhỏ tôi thường xem TV.",
    "this is ___ book i told you about.": "Đây là quyển sách tôi đã kể với bạn.",
    "___ you at the party last night?": "Tối qua bạn có ở bữa tiệc không?",
    "it's the ___ movie i've ever seen.": "Đây là bộ phim hay nhất tôi từng xem.",
    "she ___ going to start a new job next month.": "Tháng tới cô ấy sẽ bắt đầu công việc mới.",
    "he ___ the window — it was cold.": "Anh ấy đã đóng cửa sổ vì trời lạnh.",
    "we ___ going to visit our grandparents.": "Chúng tôi dự định sẽ đi thăm ông bà.",
    "i ___ never been to japan.": "Tôi chưa từng đến Nhật Bản.",
    "she ___ just finished her project.": "Cô ấy vừa mới hoàn thành dự án của mình.",
    "they ___ lived here since 2010.": "Họ đã sống ở đây từ năm 2010.",
    "you ___ wear a seatbelt — it's the law.": "Bạn bắt buộc phải thắt dây an toàn — đó là quy định của pháp luật.",
    "she ___ speak three languages fluently.": "Cô ấy có thể nói trôi chảy ba ngôn ngữ.",
    "you ___ study harder if you want to pass.": "Bạn nên học chăm hơn nếu muốn vượt qua kỳ thi.",
    "he ___ have been working all day — he looks exhausted.": "Chắc hẳn anh ấy đã làm việc cả ngày — trông anh ấy kiệt sức rồi.",
    "how long ___ you known her?": "Bạn đã quen biết cô ấy bao lâu rồi?",
    "i ___ already eaten, thank you.": "Tôi đã ăn rồi, cảm ơn bạn.",
    "we ___ finish this project by friday.": "Chúng ta cần hoàn thành dự án này trước thứ Sáu.",
    "have you ___ seen such a beautiful sunset?": "Bạn đã bao giờ ngắm hoàng hôn đẹp như vậy chưa?",
    "she ___ not come tomorrow — she has a fever.": "Ngày mai có lẽ cô ấy sẽ không đến — cô ấy bị sốt rồi.",
    "he has been learning english ___ five years.": "Anh ấy đã học tiếng Anh được năm năm rồi.",
    "i ___ him since last monday.": "Tôi chưa gặp anh ấy kể từ thứ Hai tuần trước.",
    "if i ___ more time, i would study harder.": "Nếu tôi có nhiều thời gian hơn, tôi sẽ học chăm hơn.",
    "the report ___ by the manager yesterday.": "Bản báo cáo đã được quản lý viết hôm qua.",
    "she asked me ___ i had finished.": "Cô ấy hỏi tôi liệu tôi đã làm xong chưa.",
    "by the time we arrived, they ___ already left.": "Khi chúng tôi tới nơi thì họ đã rời đi rồi.",
    "you ___ smoke here — it's not allowed.": "Bạn không được phép hút thuốc ở đây.",
    "i remember ___ seen that film before.": "Tôi nhớ mình đã từng xem bộ phim đó trước đây.",
    "it's time they ___ the problem.": "Đã đến lúc họ phải sửa vấn đề này rồi.",
    "she ___ to have more patience.": "Cô ấy nên kiên nhẫn hơn.",
    "have you ever ___ sushi?": "Bạn đã từng ăn sushi bao giờ chưa?",
    "he ___ be a doctor — he's always in a white coat.": "Chắc hẳn anh ấy là bác sĩ — anh ấy luôn mặc áo blouse trắng.",
    "the letter ___ by the manager yesterday.": "Bức thư đã được người quản lý ký ngày hôm qua.",
    "this bridge ___ in the 19th century.": "Cây cầu này được xây dựng vào thế kỷ 19.",
    "if i ___ more time, i would travel the world.": "Nếu tôi có nhiều thời gian hơn, tôi sẽ đi du lịch vòng quanh thế giới.",
    "if she ___ studied harder, she would have passed the exam.": "Nếu cô ấy học chăm hơn, cô ấy đã đậu kỳ thi rồi.",
    "new policies ___ being introduced next month.": "Các chính sách mới sẽ được áp dụng vào tháng tới.",
    "the results have ___ yet been announced.": "Kết quả vẫn chưa được công bố.",
    "if i were you, i ___ take that job offer.": "Nếu tôi là bạn, tôi sẽ nhận lời mời làm việc đó.",
    "a new hospital ___ built in our city right now.": "Một bệnh viện mới đang được xây dựng trong thành phố của chúng ta ngay lúc này.",
    "unless you hurry, you ___ miss the train.": "Trừ khi bạn nhanh lên, bạn sẽ bị lỡ chuyến tàu.",
    "the package ___ delivered by noon tomorrow.": "Gói hàng sẽ được giao trước trưa ngày mai.",
    "she ___ have warned us if she had known.": "Cô ấy hẳn đã cảnh báo chúng ta nếu cô ấy biết.",
    "the experiment ___ conducted under strict conditions.": "Thí nghiệm đã được tiến hành dưới những điều kiện nghiêm ngặt.",
    "provided that you ___ hard, you will succeed.": "Miễn là bạn làm việc chăm chỉ, bạn sẽ thành công.",
    "had i known, i ___ helped you.": "Giá như tôi biết, tôi đã giúp bạn rồi.",
    "the car needs ___.": "Chiếc xe cần được sửa chữa.",
    "rarely ___ such a beautiful sunset.": "Hiếm khi tôi được ngắm hoàng hôn đẹp đến thế.",
    "he is said ___ a genius.": "Người ta nói rằng anh ấy là một thiên tài.",
    "if i ___ rich, i would buy a yacht.": "Nếu tôi giàu có, tôi sẽ mua một chiếc du thuyền.",
    "the new policy ___ introduced last week.": "Chính sách mới đã được ban hành vào tuần trước.",
    "if it ___ rain, we'll have a picnic.": "Nếu trời không mưa, chúng ta sẽ đi dã ngoại.",
    "by next year, the bridge ___ completed.": "Tính đến năm sau, cây cầu sẽ được hoàn thành.",
    "i wish i ___ harder when i was at school.": "Tôi ước gì mình đã học chăm hơn khi còn đi học.",
    "the project ___ being reviewed by the committee.": "Dự án đang được ủy ban xem xét.",
    "supposing you ___ a million dollars, what would you do?": "Giả sử bạn trúng một triệu đô la, bạn sẽ làm gì?",
    "not until the meeting ended ___ the scale of the problem.": "Mãi đến khi cuộc họp kết thúc, chúng tôi mới hiểu hết quy mô của vấn đề.",
    "the committee recommended that she ___ appointed immediately.": "Ủy ban đã đề xuất rằng cô ấy nên được bổ nhiệm ngay lập tức.",
    "scarcely ___ the announcement when reporters began calling.": "Họ vừa mới đưa ra thông báo thì các phóng viên đã bắt đầu gọi điện.",
    "it is essential that every applicant ___ valid identification.": "Điều thiết yếu là mọi ứng viên đều phải nộp giấy tờ tùy thân hợp lệ.",
    "only after reviewing the evidence ___ its significance.": "Chỉ sau khi xem xét bằng chứng, bồi thẩm đoàn mới nhận ra tầm quan trọng của nó.",
    "rarely ___ such a carefully argued report.": "Hiếm khi tôi đọc được một bản báo cáo lập luận chặt chẽ như vậy.",
    "the director insisted that the figures ___ independently verified.": "Giám đốc yêu cầu các số liệu phải được kiểm chứng độc lập.",
    "only when the data were reanalysed ___ the error.": "Chỉ khi dữ liệu được phân tích lại, các nhà nghiên cứu mới phát hiện ra lỗi sai.",
    "she speaks as though she ___ the decision herself.": "Cô ấy nói cứ như thể chính cô ấy đã đưa ra quyết định vậy.",
    "the policy is believed ___ unintended consequences.": "Chính sách này được cho là đã gây ra những hệ quả ngoài ý muốn.",
    "little ___ that the system had already been patched.": "Họ hầu như không biết rằng hệ thống đã được vá lỗi từ trước.",
    "___ from the outside, the building looks much smaller than it is.": "Nhìn từ bên ngoài, tòa nhà trông nhỏ hơn nhiều so với thực tế.",
    "it is imperative that every applicant ___ the form before friday.": "Điều bắt buộc là mọi ứng viên phải nộp mẫu đơn trước thứ Sáu.",
    "seldom ___ such a clear explanation of the problem.": "Hiếm khi tôi được nghe một lời giải thích rõ ràng đến vậy về vấn đề này.",
    "were it not for her intervention, the negotiations ___ collapsed.": "Nếu không có sự can thiệp của cô ấy, các cuộc đàm phán hẳn đã sụp đổ.",
    "no sooner ___ the ruling than both parties filed an appeal.": "Tòa án vừa mới ra phán quyết thì cả hai bên đã nộp đơn kháng cáo.",
    "much as i ___ the proposal's ambition, its costs remain prohibitive.": "Dù tôi rất ngưỡng mộ tham vọng của đề xuất này, chi phí của nó vẫn quá cao.",
    "so intricate ___ that even specialists disagreed about its meaning.": "Điều khoản đó phức tạp đến mức ngay cả các chuyên gia cũng bất đồng về ý nghĩa của nó.",
    "___ the evidence presented, the panel declined to revise its decision.": "Bất chấp các bằng chứng đã được trình bày, hội đồng vẫn từ chối sửa lại quyết định.",
    "had the warning been heeded, the disruption ___ avoided.": "Giá như cảnh báo được lưu tâm, sự gián đoạn đã có thể tránh khỏi.",
    "try as they ___, the researchers could not reproduce the result.": "Dù đã cố gắng hết sức, các nhà nghiên cứu vẫn không thể tái lập kết quả đó.",
    "under no circumstances ___ disclosed to unauthorized staff.": "Trong bất kỳ hoàn cảnh nào, dữ liệu cũng không được phép tiết lộ cho nhân viên không có thẩm quyền.",
    "the findings are inconclusive, ___ compelling they may initially appear.": "Các phát hiện vẫn chưa đi đến kết luận, dù ban đầu chúng có vẻ thuyết phục đến đâu.",
    "not only ___ the deadline, but it also exceeded the budget.": "Dự án không chỉ trễ hạn mà còn vượt quá ngân sách.",
    "were the committee ___ the proposal, funding would start next quarter.": "Nếu ủy ban phê duyệt đề xuất này, nguồn vốn sẽ bắt đầu giải ngân vào quý tới.",
    "so complex ___ that only two specialists could verify it.": "Chứng minh đó phức tạp đến mức chỉ có hai chuyên gia có thể kiểm chứng nổi.",
    "___ it not for the backup generator, the server would have failed.": "Nếu không có máy phát điện dự phòng, máy chủ hẳn đã ngừng hoạt động.",
    "be that as it ___, we must still document every edge case.": "Dù vậy đi nữa, chúng ta vẫn phải ghi chép đầy đủ mọi trường hợp biên.",
}

from app.data.game_bank_expansions import GAME_SENTENCE_VI_EXPANSION

_SENTENCE_VI_MAP.update(GAME_SENTENCE_VI_EXPANSION)


def _infer_topic(prompt: str, rule: str, topic: str | None) -> str:
    if topic and topic in _TOPIC_KNOWLEDGE:
        return topic
    lower = f"{prompt} {rule}".lower()
    if "notwithstanding" in lower or "concessive" in lower or "be that as it may" in lower or "try as" in lower:
        return "concession"
    if "were it not" in lower or "had the warning" in lower or "were the committee" in lower:
        return "advanced_conditionals"
    if "subjunctive" in lower or "imperative" in lower or "recommend" in lower or "insist" in lower:
        return "subjunctive"
    if "inversion" in lower or "rarely" in lower or "seldom" in lower or "not until" in lower or "no sooner" in lower or "scarcely" in lower or "little ___" in lower:
        return "inversion"
    if "conditional" in lower or "unless" in lower or "if i " in lower or "provided that" in lower or "i wish" in lower:
        return "conditional"
    if "passive" in lower or "being" in lower or "was signed" in lower or "was built" in lower or "will be" in lower or "need + -ing" in lower:
        return "passive"
    if "modal" in lower or "must" in lower or "should" in lower or "might" in lower or "ought" in lower or "can" in lower:
        return "modals"
    if "present perfect" in lower or "since" in lower or "for " in lower or "have/has" in lower or "past perfect" in lower:
        return "present_perfect"
    if "going to" in lower or "future" in lower or "next week" in lower:
        return "future"
    if "past simple" in lower or "yesterday" in lower or "last " in lower or "used to" in lower:
        return "past_simple"
    if "possessive" in lower or "whose" in lower or "its" in lower:
        return "possessives"
    if "vowel" in lower or "consonant" in lower or "article" in lower or "an apple" in lower:
        return "articles"
    if "to be" in lower:
        return "to_be"
    return "present_simple"


def _analyze_wrong_option(option: str, correct_answer: str, complete_sentence: str, rule_vi: str) -> str:
    opt = option.strip()
    corr = correct_answer.strip()
    opt_l = opt.casefold()
    corr_l = corr.casefold()

    if opt_l in {"—", "-", ""}:
        return f"Không thể bỏ trống mạo từ/từ ở vị trí này. Phải dùng '{corr}' để tạo câu đúng: \"{complete_sentence}\"."
    if opt_l in {"am", "is", "are", "be", "was", "were"} and corr_l in {"am", "is", "are", "was", "were"}:
        if opt_l == "be":
            return f"'be' là dạng nguyên mẫu, không thể làm động từ chính chia thì trực tiếp sau chủ ngữ. Đáp án đúng phải là '{corr}'."
        return f"'{opt}' không hòa hợp đúng với chủ ngữ hoặc thì của câu. Cần dùng '{corr}' theo quy tắc: {rule_vi}"
    if opt_l.endswith("ing") and not corr_l.endswith("ing"):
        return f"'{opt}' là dạng V-ing, không phù hợp vị trí động từ chia thì/nguyên mẫu ở đây. Câu đúng là \"{complete_sentence}\"."
    if corr_l.endswith("ing") and not opt_l.endswith("ing"):
        return f"'{opt}' chưa mang dạng V-ing phù hợp với cấu trúc câu này (cần '{corr}')."
    if opt_l in {"for", "since", "during", "from"} and corr_l in {"for", "since", "when"}:
        return f"'{opt}' sai cách kết hợp mốc/khoảng thời gian trong ngữ cảnh này. Phải dùng '{corr}'."
    if opt_l in {"do", "does", "did", "done"} and corr_l in {"do", "does", "did", "done"}:
        return f"'{opt}' sai ngôi chủ ngữ hoặc sai thì so với trợ động từ đúng '{corr}'."
    if opt_l in {"have", "has", "had"} and corr_l in {"have", "has", "had"}:
        return f"'{opt}' không khớp ngôi chủ ngữ hoặc thì (hiện tại hoàn thành vs quá khứ hoàn thành); đáp án đúng là '{corr}'."
    if opt_l in {"will", "would"} and corr_l in {"had", "were", "work", "doesn't", "would", "would have"}:
        return f"'{opt}' dùng sai loại câu điều kiện hoặc sai mệnh đề 'If'. Đáp án chuẩn là '{corr}'."
    if " " in opt and " " in corr and any(w in opt_l for w in ("they ", "we ", "i ", "the ")) and not opt_l.startswith(("did ", "had ", "have ", "was ", "should ")):
        return f"'{opt}' giữ trật tự chủ ngữ–động từ thông thường, thiếu đảo ngữ bắt buộc sau trạng từ/cụm từ đứng đầu. Phải đảo thành '{corr}'."
    return (
        f"'{opt}' không phù hợp về ngữ pháp hoặc ngữ nghĩa trong câu \"{complete_sentence}\". "
        f"Quy tắc đúng: {rule_vi}"
    )


def _derive_accepted_answers(correct_answer: str, options: list[str]) -> list[str]:
    accepted = [correct_answer]
    option_set = {opt.casefold() for opt in options}
    for alias in _CONTRACTION_ALIASES.get(correct_answer.casefold(), []):
        if alias.casefold() not in option_set and alias not in accepted:
            accepted.append(alias)
    return accepted


def _has_double_letter(word: str) -> bool:
    return any(
        word[i].isalpha() and word[i].casefold() == word[i + 1].casefold()
        for i in range(len(word) - 1)
    )


def _pos_specific_mistakes(
    *,
    word: str,
    pos_label: str,
    topic_label: str,
    depth: str,
) -> list[str]:
    mistakes: list[str] = []
    if _has_double_letter(word):
        dup = next(
            f"{word[i]}{word[i]}"
            for i in range(len(word) - 1)
            if word[i].isalpha() and word[i].casefold() == word[i + 1].casefold()
        )
        mistakes.append(
            f"Dễ gõ thiếu hoặc lặp sai chữ cái kép '{dup}' trong chính tả của '{word}'."
        )
    if pos_label == "verb":
        mistakes.append(
            f"Quên chia thì/ngôi cho động từ '{word}' hoặc dùng sai giới từ/dạng tân ngữ đi kèm (V-ing vs to-V)."
        )
    elif pos_label == "adjective":
        mistakes.append(
            f"Nhầm dùng tính từ '{word}' thay cho trạng từ bổ nghĩa động từ, hoặc đặt sai vị trí trước danh từ."
        )
    elif pos_label == "adverb":
        mistakes.append(
            f"Đặt sai vị trí trạng từ '{word}' trong câu hoặc nhầm với dạng tính từ tương ứng."
        )
    elif pos_label == "noun":
        mistakes.append(
            f"Quên kiểm tra danh từ '{word}' đếm được/không đếm được, mạo từ đi kèm (a/an/the) hoặc dạng số nhiều."
        )
    else:
        mistakes.append(
            f"Dùng từ '{word}' ({pos_label}) sai ngữ cảnh chủ đề {topic_label} hoặc tách rời khỏi collocation tự nhiên."
        )

    if depth == "advanced":
        mistakes.append(
            f"Dùng '{word}' theo nghĩa mặt chữ ở văn phong thân mật thay vì sắc thái trang trọng/học thuật."
        )
    else:
        mistakes.append(
            f"Dịch từng từ từ tiếng Việt khi dùng '{word}' thay vì nhớ cả cụm từ/ngữ cảnh gốc."
        )
    return mistakes


def _vocab_memory_tip(
    *,
    word: str,
    pos_label: str,
    ipa: str | None,
    cefr: str,
    vi: str,
    synonyms: list[str],
    curated_tip: str | None = None,
) -> str:
    if curated_tip and curated_tip.strip():
        return curated_tip.strip()
    depth = _cefr_depth_tier(cefr)
    parts: list[str] = []
    double_letters = [
        f"{word[i]}{word[i]}"
        for i in range(len(word) - 1)
        if word[i].isalpha() and word[i].casefold() == word[i + 1].casefold()
    ]
    if double_letters:
        parts.append(f"Chú ý chữ cái lặp '{double_letters[0]}' trong '{word}' ({len(word)} ký tự).")
    else:
        parts.append(f"Tách âm '{word}' ({ipa or f'{len(word)} chữ cái'}) gắn trực tiếp với nghĩa '{vi}'.")
    if synonyms:
        parts.append(f"Liên hệ từ gần nghĩa ({', '.join(synonyms[:2])}) để nhớ theo mạng từ vựng.")
    elif depth == "advanced":
        parts.append(f"Ở trình độ {cefr}, ghi nhớ từ loại ({pos_label}) và sắc thái trang trọng khi viết/thảo luận.")
    elif depth == "intermediate":
        parts.append(f"Ghi nhớ từ loại ({pos_label}) cùng một collocation tiêu biểu ở mức {cefr}.")
    return " ".join(parts)


def _build_usage_context(
    *,
    depth: str,
    topic: str | None,
    cefr: str,
    word: str | None = None,
    pos_display: str | None = None,
    custom: str | None = None,
) -> str:
    if custom and custom.strip():
        return custom.strip()
    topic_label = (topic or "general").replace("_", " ").strip()
    subject = f"'{word}' ({pos_display})" if word and pos_display else "cấu trúc này"
    if depth == "foundational":
        return (
            f"Ngữ cảnh {cefr} (nền tảng — chủ đề {topic_label}): Dùng {subject} trong giao tiếp hằng ngày "
            f"với câu ngắn gọn, trực tiếp và ngữ điệu thân thiện."
        )
    if depth == "advanced":
        return (
            f"Ngữ cảnh {cefr} (học thuật/trang trọng — chủ đề {topic_label}): Dùng {subject} trong văn bản "
            f"học thuật, báo cáo chuyên môn hoặc tranh luận; chú ý sắc thái trang trọng và trường hợp ngoại lệ."
        )
    return (
        f"Ngữ cảnh {cefr} (trung cấp — chủ đề {topic_label}): Dùng {subject} linh hoạt trong trao đổi công việc, "
        f"thảo luận lớp học và tường thuật tình huống có liên kết ý."
    )


def build_choice_explanation(
    *,
    prompt: str,
    options: list[str],
    correct_answer: str,
    rule: str,
    topic: str | None = None,
    cefr_level: str = "B1",
    vietnamese_translation: str | None = None,
    accepted_answers: list[str] | None = None,
    source_type: str = "verified_authored",
    usage_context: str | None = None,
    alternatives: list[str] | None = None,
    common_mistakes: list[str] | None = None,
    memory_tip: str | None = None,
    bilingual_examples: list[dict[str, str]] | None = None,
    grammar_rule_override: str | None = None,
) -> dict[str, Any]:
    """Build a complete 12-section CEFR-adaptive Vietnamese-first explanation."""
    completed = re.sub(
        r"\s+",
        " ",
        prompt.replace("___", correct_answer).replace("{blank}", correct_answer),
    ).strip()
    resolved_topic = _infer_topic(prompt, rule, topic)
    knowledge = _TOPIC_KNOWLEDGE.get(resolved_topic, _TOPIC_KNOWLEDGE["present_simple"])

    cefr = (cefr_level or "B1").upper()
    depth = _cefr_depth_tier(cefr)
    vi_translation: str | None = (
        vietnamese_translation.strip()
        if vietnamese_translation and vietnamese_translation.strip()
        else _SENTENCE_VI_MAP.get(prompt.strip().casefold())
    )
    base_rule = grammar_rule_override.strip() if grammar_rule_override and grammar_rule_override.strip() else knowledge["grammar_rule"]
    if depth == "foundational":
        grammar_rule = f"[{cefr} — Nền tảng] {base_rule}"
    elif depth == "advanced":
        grammar_rule = (
            f"[{cefr} — Học thuật & Ngoại lệ] {base_rule} "
            "Lưu ý sắc thái trang trọng, vị trí trợ động từ và ngoại lệ trong văn phong chuẩn."
        )
    else:
        grammar_rule = f"[{cefr} — Trung cấp] {base_rule} Lưu ý sự phối hợp thì và ngữ cảnh mệnh đề."
    rule_summary = f"{grammar_rule} (Gợi ý gốc: {rule})" if rule else grammar_rule
    resolved_tip = (
        memory_tip.strip()
        if memory_tip and memory_tip.strip()
        else _TOPIC_MEMORY_TIPS.get(
            resolved_topic,
            "Đọc lại câu hoàn chỉnh và đối chiếu chủ ngữ, thì và giới từ đi kèm để tránh sai sót lặp lại.",
        )
    )

    option_analysis: dict[str, str] = {}
    why_others_wrong: dict[str, str] = {}
    for opt in options:
        if opt == correct_answer:
            option_analysis[opt] = (
                f"Khớp quy tắc {base_rule} — chọn '{opt}' hoàn thiện đúng câu: \"{completed}\"."
            )
        else:
            distractor_note = _analyze_wrong_option(
                opt, correct_answer, completed, grammar_rule
            )
            option_analysis[opt] = distractor_note
            why_others_wrong[opt] = distractor_note

    resolved_accepted = (
        list(accepted_answers)
        if accepted_answers
        else _derive_accepted_answers(correct_answer, options)
    )
    if correct_answer not in resolved_accepted:
        resolved_accepted.insert(0, correct_answer)

    resolved_alternatives: list[str] = []
    seen_alt: set[str] = {correct_answer.casefold()}
    for alt in [*(alternatives or []), *resolved_accepted]:
        clean_alt = str(alt or "").strip()
        if clean_alt and clean_alt.casefold() not in seen_alt:
            seen_alt.add(clean_alt.casefold())
            resolved_alternatives.append(clean_alt)

    cefr_note = CEFR_NOTES.get(cefr, CEFR_NOTES["B1"])
    vi_paren = f" ({vi_translation})" if vi_translation else ""
    if depth == "foundational":
        why_correct = (
            f"Ở cấp độ {cefr} (nền tảng), chọn '{correct_answer}' vì khớp mẫu câu cơ bản "
            f"'{rule or grammar_rule}', tạo nên câu đúng: \"{completed}\"."
        )
        step_by_step = [
            f"Bước 1 — Tìm chủ ngữ và từ khóa thời gian trong câu \"{prompt}\".",
            f"Bước 2 — Áp dụng công thức {cefr}: {rule or grammar_rule}",
            f"Bước 3 — Điền '{correct_answer}' → \"{completed}\"{vi_paren}.",
        ]
    elif depth == "advanced":
        why_correct = (
            f"Ở cấp độ {cefr} (nâng cao), chọn '{correct_answer}' để bảo đảm sự chính xác về "
            f"cấu trúc hình thức/văn phong ({rule or grammar_rule}) và sắc thái tự nhiên trong \"{completed}\"."
        )
        step_by_step = [
            f"Bước 1 — Phân tích cấu trúc mệnh đề, đảo ngữ hoặc sắc thái ngữ nghĩa của \"{prompt}\" ({resolved_topic.replace('_', ' ')}).",
            f"Bước 2 — Đối chiếu yêu cầu ngữ pháp {cefr}: {rule or grammar_rule}",
            f"Bước 3 — Loại trừ các bẫy phân tâm (trật tự S-V, liên từ sai loại, chia thì sau giả định) để chốt '{correct_answer}' → \"{completed}\"{vi_paren}.",
        ]
    else:
        why_correct = (
            f"Ở cấp độ {cefr} (trung cấp), chọn '{correct_answer}' vì đáp ứng đúng quy tắc "
            f"'{rule or grammar_rule}' và mạch ngữ nghĩa của câu \"{completed}\"."
        )
        step_by_step = [
            f"Bước 1 — Đọc ngữ cảnh câu \"{prompt}\" và xác định chủ điểm ({resolved_topic.replace('_', ' ')}).",
            f"Bước 2 — Áp dụng quy tắc {cefr}: {rule or grammar_rule}",
            f"Bước 3 — Thay '{correct_answer}' để có \"{completed}\"{vi_paren} và đối chiếu lý do các phương án còn lại không khớp.",
        ]

    resolved_examples: list[dict[str, str]] = []
    seen_example_en: set[str] = set()
    for ex in [*(bilingual_examples or []), *list(knowledge["examples"])]:
        if isinstance(ex, dict):
            en_s = str(ex.get("en") or "").strip()
            vi_s = str(ex.get("vi") or "").strip()
            if en_s and en_s.casefold() not in seen_example_en:
                seen_example_en.add(en_s.casefold())
                resolved_examples.append({"en": en_s, "vi": vi_s})

    resolved_mistakes = [
        str(m).strip() for m in (common_mistakes or []) if str(m).strip()
    ] or list(knowledge["common_mistakes"])

    resolved_usage_context = _build_usage_context(
        depth=depth,
        topic=topic or resolved_topic,
        cefr=cefr,
        custom=usage_context,
    )

    result: dict[str, Any] = {
        # Legacy keys (preserved)
        "summary": f"Chốt '{correct_answer}' theo quy tắc {base_rule}: \"{completed}\"",
        "rule": rule_summary,
        "example": completed,
        "option_explanations": dict(option_analysis),
        # Rich Vietnamese-first 12-section deep explanation fields
        "correct_answer": correct_answer,
        "complete_sentence": completed,
        "vietnamese_translation": vi_translation,
        "grammar_rule": grammar_rule,
        "step_by_step": step_by_step,
        "why_correct": why_correct,
        "option_analysis": option_analysis,
        "additional_examples": resolved_examples,
        "bilingual_examples": resolved_examples,
        "usage_context": resolved_usage_context,
        "common_mistakes": resolved_mistakes,
        "related_patterns": list(knowledge["related_patterns"]),
        "cefr_note": cefr_note,
        "review_recommendation": knowledge["review_recommendation"],
        "memory_tip": resolved_tip,
        "cefr_level": cefr,
        "explanation_depth": depth,
        "accepted_answers": resolved_accepted,
        "source_type": source_type,
    }
    if vi_translation:
        result["vietnamese_meaning"] = vi_translation
    if why_others_wrong:
        result["why_others_wrong"] = why_others_wrong
    if resolved_alternatives:
        result["alternatives"] = resolved_alternatives
    return result


def build_vocabulary_explanation(
    *,
    word: str,
    definition: str,
    example: str | None = None,
    translation: str | None = None,
    ipa: str | None = None,
    part_of_speech: str | None = None,
    cefr_level: str = "A1",
    category: str | None = None,
    synonyms: list[str] | None = None,
    antonyms: list[str] | None = None,
    extra_examples: list[dict[str, str]] | None = None,
    common_mistakes: list[str] | None = None,
    memory_tip: str | None = None,
    accepted_answers: list[str] | None = None,
    source_type: str = "verified_authored",
    grammar_rule: str | None = None,
    usage_context: str | None = None,
    game_type: str | None = None,
) -> dict[str, Any]:
    """Build a complete CEFR-adaptive explanation for vocabulary/spelling exercises."""
    clean_word = str(word or "").strip()
    vi = (translation or "").strip() or None
    pos_label = (part_of_speech or "").strip().lower() or None
    pos_display = pos_label or "từ vựng"
    cefr = (cefr_level or "A1").upper()
    depth = _cefr_depth_tier(cefr)
    topic_label = (category or "general").replace("_", " ")
    syns = [str(s).strip() for s in (synonyms or []) if str(s).strip()]
    ants = [str(a).strip() for a in (antonyms or []) if str(a).strip()]

    primary_example = (example or "").strip()
    examples_list: list[dict[str, str]] = []
    seen_en: set[str] = set()
    for item in (extra_examples or []):
        if isinstance(item, dict):
            en_text = str(item.get("en") or "").strip()
            vi_text = str(item.get("vi") or "").strip()
            if en_text and en_text.casefold() not in seen_en:
                seen_en.add(en_text.casefold())
                examples_list.append({"en": en_text, "vi": vi_text})
    if primary_example and primary_example.casefold() not in seen_en:
        examples_list.insert(0, {"en": primary_example, "vi": ""})
    if not primary_example and examples_list:
        primary_example = examples_list[0]["en"]

    ipa_clean = (ipa or "").strip() or None
    ipa_part = f" ({ipa_clean})" if ipa_clean else ""
    summary = f"Từ '{clean_word}'{ipa_part} [{pos_display}] có nghĩa: {definition}"
    if vi:
        summary += f" — Tiếng Việt: {vi}."

    resolved_tip = _vocab_memory_tip(
        word=clean_word,
        pos_label=pos_display,
        ipa=ipa_clean,
        cefr=cefr,
        vi=vi or definition,
        synonyms=syns,
        curated_tip=memory_tip,
    )

    context_suffix = f" và ngữ cảnh câu \"{primary_example}\"" if primary_example else ""
    meaning_label = vi or definition
    explicit_grammar_rule = grammar_rule.strip() if grammar_rule and grammar_rule.strip() else None

    if depth == "foundational":
        why_correct = (
            f"[{cefr} — Nền tảng] '{clean_word}' ({meaning_label}) diễn đạt trực tiếp "
            f"định nghĩa \"{definition}\"{context_suffix}."
        )
        step_by_step = [
            f"Bước 1 — Xác định nghĩa cốt lõi: {meaning_label} ({pos_display}).",
            f"Bước 2 — Đối chiếu chính tả ({len(clean_word)} chữ cái) và phát âm{ipa_part or ''}.",
            (
                f"Bước 3 — Kiểm tra cách dùng tự nhiên trong câu: \"{primary_example}\"."
                if primary_example
                else f"Bước 3 — Tự đặt một câu ngắn với '{clean_word}' theo chủ đề {topic_label}."
            ),
        ]
    elif depth == "advanced":
        why_correct = (
            f"[{cefr} — Học thuật/Sắc thái] '{clean_word}'{ipa_part} biểu đạt chính xác sắc thái "
            f"'{meaning_label}' ứng với mô tả \"{definition}\"{context_suffix}; chú ý văn phong và collocation."
        )
        step_by_step = [
            f"Bước 1 — Phân tích từ loại ({pos_display}) và sắc thái ngữ nghĩa {cefr}: {definition}.",
            (
                f"Bước 2 — Kiểm tra trọng âm{ipa_part} và cấu trúc cụm từ trong \"{primary_example}\"."
                if primary_example
                else f"Bước 2 — Kiểm tra trọng âm{ipa_part} và ngữ vực trang trọng của từ."
            ),
            "Bước 3 — Đối chiếu từ đồng nghĩa/trái nghĩa để dùng đúng sắc thái và collocation.",
        ]
    else:
        why_correct = (
            f"[{cefr} — Trung cấp] '{clean_word}' mang nghĩa '{meaning_label}', khớp chính xác "
            f"với định nghĩa \"{definition}\"{context_suffix}."
        )
        step_by_step = [
            f"Bước 1 — Liên kết định nghĩa '{definition}' với nghĩa Việt '{meaning_label}' ({pos_display}).",
            f"Bước 2 — Kiểm tra chính tả ({len(clean_word)} ký tự) và phát âm{ipa_part or ' chuẩn'}.",
            (
                f"Bước 3 — Đọc câu ví dụ theo chủ đề {topic_label}: \"{primary_example}\"."
                if primary_example
                else f"Bước 3 — Thực hành ghép '{clean_word}' vào tình huống chủ đề {topic_label}."
            ),
        ]

    resolved_mistakes = [
        str(m).strip() for m in (common_mistakes or []) if str(m).strip()
    ] or _pos_specific_mistakes(
        word=clean_word,
        pos_label=pos_display,
        topic_label=topic_label,
        depth=depth,
    )

    related_patterns: list[str] = []
    if syns:
        related_patterns.append(f"Từ đồng nghĩa / liên quan: {', '.join(syns)}")
    if ants:
        related_patterns.append(f"Từ trái nghĩa: {', '.join(ants)}")
    if not syns and not ants:
        related_patterns.append(f"Chủ đề liên quan: {topic_label} ({pos_display})")
    if primary_example:
        related_patterns.append(f"Câu mẫu: \"{primary_example}\"")

    resolved_accepted = list(accepted_answers or [clean_word])
    if clean_word and clean_word not in resolved_accepted:
        resolved_accepted.insert(0, clean_word)

    resolved_alternatives: list[str] = []
    seen_alt: set[str] = {clean_word.casefold()}
    for alt in [*syns, *resolved_accepted]:
        clean_alt = str(alt or "").strip()
        if clean_alt and clean_alt.casefold() not in seen_alt:
            seen_alt.add(clean_alt.casefold())
            resolved_alternatives.append(clean_alt)

    resolved_usage_context = _build_usage_context(
        depth=depth,
        topic=category or "general",
        cefr=cefr,
        word=clean_word,
        pos_display=pos_display,
        custom=usage_context,
    )

    lexical_rule_fallback = explicit_grammar_rule or (
        f"'{clean_word}' ({pos_display}, {cefr}) — chính tả {len(clean_word)} ký tự"
        + (f", phát âm {ipa_clean}" if ipa_clean else "")
        + "."
    )

    result: dict[str, Any] = {
        # Legacy keys (preserved)
        "summary": summary,
        "rule": lexical_rule_fallback,
        "example": primary_example,
        "option_explanations": {},
        # Rich Vietnamese-first deep explanation fields
        "correct_answer": clean_word,
        "complete_sentence": primary_example,
        "vietnamese_translation": vi,
        "step_by_step": step_by_step,
        "why_correct": why_correct,
        "option_analysis": {},
        "additional_examples": examples_list,
        "usage_context": resolved_usage_context,
        "common_mistakes": resolved_mistakes,
        "related_patterns": related_patterns,
        "cefr_note": CEFR_NOTES.get(cefr, CEFR_NOTES["A1"]),
        "review_recommendation": f"Thêm '{clean_word}' vào danh sách ôn tập và đọc to lại 2 lần để nhớ lâu.",
        "memory_tip": resolved_tip,
        "ipa": ipa_clean,
        "cefr_level": cefr,
        "explanation_depth": depth,
        "accepted_answers": resolved_accepted,
        "source_type": source_type,
    }
    if vi:
        result["vietnamese_meaning"] = vi
    if pos_label:
        result["part_of_speech"] = pos_label
    if examples_list:
        result["bilingual_examples"] = examples_list
    if resolved_alternatives:
        result["alternatives"] = resolved_alternatives
    if explicit_grammar_rule:
        result["grammar_rule"] = explicit_grammar_rule
    return result


def build_matching_explanation(
    *,
    word: str,
    match_text: str,
    definition: str,
    example: str | None = None,
    translation: str | None = None,
    ipa: str | None = None,
    part_of_speech: str | None = None,
    cefr_level: str = "A1",
    category: str | None = None,
    synonyms: list[str] | None = None,
    antonyms: list[str] | None = None,
    common_mistakes: list[str] | None = None,
    memory_tip: str | None = None,
    usage_context: str | None = None,
    variant: str = "definition",
    source_type: str = "verified_authored",
) -> dict[str, Any]:
    """Build a deep explanation for Matching pairs with authentic semantic reasoning."""
    base = build_vocabulary_explanation(
        word=word,
        definition=definition,
        example=example,
        translation=translation,
        ipa=ipa,
        part_of_speech=part_of_speech,
        cefr_level=cefr_level,
        category=category,
        synonyms=synonyms,
        antonyms=antonyms,
        common_mistakes=common_mistakes,
        memory_tip=memory_tip,
        usage_context=usage_context,
        accepted_answers=[match_text],
        source_type=source_type,
    )
    vi = (translation or "").strip()
    pos_display = (part_of_speech or "").strip()
    pos_note = f" ({pos_display})" if pos_display else ""
    base["correct_answer"] = match_text
    base["summary"] = (
        f"Cặp ghép đúng: '{word}' ↔ '{match_text}'"
        + (f" — Nghĩa Việt: {vi}" if vi else "")
        + "."
    )
    if variant == "synonym":
        base["why_correct"] = (
            f"Từ '{word}'{pos_note} mang nghĩa \"{definition}\""
            + (f" ({vi})" if vi else "")
            + f", đồng nghĩa sát với '{match_text}' trong cùng ngữ cảnh."
        )
    elif variant == "vietnamese":
        base["why_correct"] = (
            f"Từ '{word}'{pos_note} có định nghĩa chuẩn là \"{definition}\", "
            f"chuyển ngữ tự nhiên sang tiếng Việt là '{match_text}'."
        )
    else:
        base["why_correct"] = (
            f"Từ '{word}'{pos_note} biểu đạt khái niệm '{vi or definition}', "
            f"khớp chính xác với định nghĩa \"{match_text}\"."
        )
    return base


def build_lesson_exercise_explanation(
    *,
    question: str,
    correct_answer: str,
    options: list[str] | None = None,
    raw_explanation: str | None = None,
    cefr_level: str = "A1",
    topic: str | None = None,
    vietnamese_translation: str | None = None,
    ipa: str | None = None,
    part_of_speech: str | None = None,
    source_type: str = "verified_authored",
) -> dict[str, Any]:
    """Build a 12-section CEFR-adaptive deep explanation for a lesson exercise."""
    clean_answer = str(correct_answer or "").strip()
    clean_options = [str(opt).strip() for opt in (options or []) if str(opt).strip()]
    base = build_choice_explanation(
        prompt=question,
        options=clean_options or ([clean_answer] if clean_answer else []),
        correct_answer=clean_answer,
        rule=(raw_explanation or "").strip(),
        topic=topic,
        cefr_level=cefr_level,
        vietnamese_translation=vietnamese_translation,
        source_type=source_type,
    )
    base["ipa"] = ipa
    base["part_of_speech"] = part_of_speech
    return base
