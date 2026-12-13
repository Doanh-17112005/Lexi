"""Weekly AI Recap aggregation and targeted 5-question Quick Quiz engine."""

from __future__ import annotations

import json
import logging
import re
import uuid
from collections import OrderedDict, defaultdict
from datetime import UTC, date, datetime, timedelta
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import and_, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.attributes import flag_modified

from app.core.redis import RedisClient
from app.models.games import XPTransaction
from app.models.learner_error import LearnerError
from app.models.mistake import MistakeNotebookEntry
from app.models.proficiency import (
    SkillDailyStat,
    UserProficiencyProfile,
    UserSkillScore,
)
from app.models.progress import DailyActivity
from app.models.user import User
from app.models.vocabulary import UserVocabulary, VocabularyReview
from app.schemas.weekly_recap import (
    ComparisonSource,
    WeeklyCompactStats,
    WeeklyErrorItem,
    WeeklyMostImprovedSkill,
    WeeklyQuickQuizQuestionOut,
    WeeklyQuickQuizRequest,
    WeeklyQuickQuizResponse,
    WeeklyQuickQuizResultItem,
    WeeklyQuickQuizSubmitRequest,
    WeeklyQuickQuizSubmitResponse,
    WeeklyRecapResponse,
    WeeklySkillDelta,
)
from app.services.unified_content_service import list_published_content_items
from app.services.xp_service import award_xp_transaction, get_streak_days

logger = logging.getLogger(__name__)

_SIX_SKILL_ORDER: tuple[tuple[str, str], ...] = (
    ("listening", "Nghe"),
    ("speaking", "Nói"),
    ("reading", "Đọc"),
    ("writing", "Viết"),
    ("grammar", "Ngữ pháp"),
    ("vocabulary", "Từ vựng"),
)

_QUIZ_SESSION_TTL_SECONDS = 7200
_MAX_IN_MEMORY_QUIZ_SESSIONS = 256
_QUIZ_SESSION_STORE: OrderedDict[str, dict[str, Any]] = OrderedDict()


ERROR_TAXONOMY: dict[str, dict[str, Any]] = {
    "verb_tense": {
        "title_vi": "Chia thì động từ (Verb Tenses)",
        "quick_tip_vi": (
            "Xác định dấu hiệu thời gian trước (yesterday, since/for, by the time) rồi mới chọn thì; "
            "sau 'did/didn't' luôn đưa động từ về nguyên mẫu."
        ),
        "quick_rule_vi": "Mốc thời gian quyết định thì; sau trợ động từ did/does/do dùng động từ nguyên mẫu.",
        "keywords": ("tense", "thì", "quá khứ", "yesterday", "last week", "ago", "since", "for ", "did ", "didn't", "went", "have been", "will "),
        "questions": [
            {
                "id": "vt_1",
                "question_type": "multiple_choice",
                "prompt": "She _____ to the library yesterday because she needed a quiet place to study.",
                "options": ["go", "goes", "went", "has gone"],
                "correct_answer": "went",
                "hint_vi": "Chú ý trạng từ chỉ thời gian đã kết thúc trong quá khứ: 'yesterday'.",
                "explanation_vi": "Có mốc thời gian xác định trong quá khứ 'yesterday' nên động từ phải chia ở thì Quá khứ đơn ('went').",
                "quick_rule_vi": "Quá khứ đơn dùng với yesterday, ago, last + time.",
            },
            {
                "id": "vt_2",
                "question_type": "multiple_choice",
                "prompt": "Did you _____ the final report before the meeting started?",
                "options": ["finish", "finished", "finishing", "finishes"],
                "correct_answer": "finish",
                "hint_vi": "Trong câu hỏi đã có trợ động từ 'Did'.",
                "explanation_vi": "Sau trợ động từ 'Did/Didn't' ở thì Quá khứ đơn, động từ chính luôn ở dạng nguyên mẫu không chia ('finish').",
                "quick_rule_vi": "Did + S + V(nguyên mẫu).",
            },
            {
                "id": "vt_3",
                "question_type": "multiple_choice",
                "prompt": "I _____ English at this center since last September.",
                "options": ["study", "studied", "have studied", "am studying"],
                "correct_answer": "have studied",
                "hint_vi": "Có mốc thời gian kéo dài từ quá khứ đến hiện tại ('since last September').",
                "explanation_vi": "Hành động bắt đầu trong quá khứ và vẫn tiếp diễn tới hiện tại đi kèm 'since' dùng thì Hiện tại hoàn thành ('have studied').",
                "quick_rule_vi": "Hiện tại hoàn thành: S + have/has + V3/ed (+ since/for).",
            },
            {
                "id": "vt_4",
                "question_type": "fill_blank",
                "prompt": "Điền dạng đúng của động từ 'go': They didn't _____ to the cinema last night.",
                "options": [],
                "correct_answer": "go",
                "hint_vi": "Chú ý phía trước có 'didn't'.",
                "explanation_vi": "Sau 'didn't' động từ giữ nguyên mẫu là 'go', không dùng 'went'.",
                "quick_rule_vi": "S + didn't + V(nguyên mẫu).",
            },
            {
                "id": "vt_5",
                "question_type": "multiple_choice",
                "prompt": "By the time the train arrived, most passengers _____ already left the platform.",
                "options": ["have", "had", "were", "did"],
                "correct_answer": "had",
                "hint_vi": "Một hành động xảy ra trước một mốc quá khứ khác ('arrived').",
                "explanation_vi": "Sự việc rời sân ga diễn ra trước lúc tàu đến trong quá khứ, nên dùng Quá khứ hoàn thành ('had left').",
                "quick_rule_vi": "By the time + QKĐ, QKHT (had + V3/ed).",
            },
        ],
    },
    "subject_verb_agreement": {
        "title_vi": "Hòa hợp chủ ngữ và động từ",
        "quick_tip_vi": (
            "'People/children' luôn chia số nhiều; các cụm bắt đầu bằng 'Each/Every/Everyone' chia số ít; "
            "khi có 'along with/as well as' hãy chia theo chủ ngữ đứng đầu."
        ),
        "quick_rule_vi": "Xác định danh từ trung tâm của chủ ngữ trước khi chia động từ.",
        "keywords": ("agreement", "hòa hợp", "chủ ngữ", "số ít", "số nhiều", "goes", "people is", "people are", "agree", "everyone", "each "),
        "questions": [
            {
                "id": "sva_1",
                "question_type": "multiple_choice",
                "prompt": "Nowadays, many young people _____ eager to learn remote collaboration skills.",
                "options": ["is", "are", "was", "be"],
                "correct_answer": "are",
                "hint_vi": "'people' là danh từ số nhiều bất quy tắc.",
                "explanation_vi": "'people' luôn mang nghĩa số nhiều dù không có '-s', nên phải đi với động từ to-be 'are'.",
                "quick_rule_vi": "people / children / men / women -> động từ số nhiều.",
            },
            {
                "id": "sva_2",
                "question_type": "multiple_choice",
                "prompt": "The number of online learners _____ steadily every year.",
                "options": ["grow", "grows", "are growing", "were growing"],
                "correct_answer": "grows",
                "hint_vi": "Phân biệt 'The number of + N(số nhiều)' và 'A number of + N(số nhiều)'.",
                "explanation_vi": "Cụm 'The number of + danh từ số nhiều' nói về một con số tổng thể nên chia động từ số ít ('grows').",
                "quick_rule_vi": "The number of + N(pl) + V(số ít); A number of + N(pl) + V(số nhiều).",
            },
            {
                "id": "sva_3",
                "question_type": "fill_blank",
                "prompt": "Điền động từ to-be phù hợp ở hiện tại đơn: Everyone in our study group _____ ready for the presentation.",
                "options": [],
                "correct_answer": "is",
                "hint_vi": "Đại từ bất định 'Everyone' luôn đi với động từ số ít.",
                "explanation_vi": "Các đại từ bất định như everyone, everybody, someone, each đều chia động từ số ít ('is').",
                "quick_rule_vi": "Everyone / Everybody / Someone / Nobody + V(số ít).",
            },
            {
                "id": "sva_4",
                "question_type": "multiple_choice",
                "prompt": "My manager, along with two designers, _____ attending the workshop today.",
                "options": ["is", "are", "were", "have"],
                "correct_answer": "is",
                "hint_vi": "Cụm 'along with two designers' chỉ là phần bổ sung.",
                "explanation_vi": "Khi hai danh từ nối bởi 'along with / as well as / together with', động từ chia theo chủ ngữ chính đứng đầu ('My manager' -> 'is').",
                "quick_rule_vi": "S1 + along with + S2 -> chia động từ theo S1.",
            },
            {
                "id": "sva_5",
                "question_type": "multiple_choice",
                "prompt": "Neither the students nor the teacher _____ aware of the schedule change.",
                "options": ["were", "are", "was", "have been"],
                "correct_answer": "was",
                "hint_vi": "Với 'Neither ... nor ...', động từ chia theo chủ ngữ đứng gần nhất.",
                "explanation_vi": "Trong cấu trúc 'Neither A nor B', động từ hòa hợp với danh từ B gần nhất ('the teacher' số ít -> 'was').",
                "quick_rule_vi": "Neither A nor B / Either A or B -> chia theo B.",
            },
        ],
    },
    "articles": {
        "title_vi": "Mạo từ (a / an / the / Ø)",
        "quick_tip_vi": (
            "Đứng trước danh từ số ít đếm được chưa xác định dùng a/an theo âm phát âm; "
            "khi nói về danh từ không đếm được hoặc số nhiều mang nghĩa chung thì không dùng 'the'."
        ),
        "quick_rule_vi": "'a/an' theo âm đầu tiên (an hour, a university); 'the' dùng khi đã xác định hoặc duy nhất.",
        "keywords": ("article", "mạo từ", " a ", " an ", " the ", "university", "hour", "honest"),
        "questions": [
            {
                "id": "art_1",
                "question_type": "multiple_choice",
                "prompt": "It takes about _____ hour to commute from my apartment to the campus.",
                "options": ["a", "an", "the", "no article"],
                "correct_answer": "an",
                "hint_vi": "Âm 'h' trong 'hour' là âm câm (/ˈaʊər/).",
                "explanation_vi": "Chọn 'a' hay 'an' dựa vào âm đầu tiên khi đọc chứ không phải mặt chữ; 'hour' bắt đầu bằng nguyên âm /aʊ/ nên dùng 'an'.",
                "quick_rule_vi": "an hour, an honest person, nhưng a university (/juː/).",
            },
            {
                "id": "art_2",
                "question_type": "multiple_choice",
                "prompt": "She is studying engineering at _____ university near the river.",
                "options": ["an", "a", "those", "no article"],
                "correct_answer": "a",
                "hint_vi": "'university' phát âm bắt đầu bằng phụ âm /j/ ('juː').",
                "explanation_vi": "Dù viết bằng chữ 'u', từ 'university' phát âm là /ˌjuːnɪˈvɜːrsəti/ (bắt đầu bằng âm /j/) nên đi với 'a'.",
                "quick_rule_vi": "a university, a European country, a uniform.",
            },
            {
                "id": "art_3",
                "question_type": "multiple_choice",
                "prompt": "Please pass me _____ blue notebook lying on the desk.",
                "options": ["a", "an", "the", "no article"],
                "correct_answer": "the",
                "hint_vi": "Cả người nói và người nghe đều biết rõ quyển sổ nào ('trên bàn').",
                "explanation_vi": "Danh từ 'blue notebook' đã được xác định cụ thể bằng cụm 'lying on the desk', nên phải dùng 'the'.",
                "quick_rule_vi": "Dùng 'the' khi danh từ đã được định vị hoặc nhắc lại rõ ràng.",
            },
            {
                "id": "art_4",
                "question_type": "fill_blank",
                "prompt": "Điền mạo từ đúng (a / an / the): Playing _____ piano in the evening helps me unwind.",
                "options": [],
                "correct_answer": "the",
                "hint_vi": "Trước tên nhạc cụ khi nói đến việc chơi nhạc cụ đó.",
                "explanation_vi": "Khi nói chơi một loại nhạc cụ ('play the piano/guitar'), tiếng Anh chuẩn dùng mạo từ 'the'.",
                "quick_rule_vi": "play + the + musical instrument (chơi nhạc cụ).",
            },
            {
                "id": "art_5",
                "question_type": "multiple_choice",
                "prompt": "_____ clear communication is essential in every software project.",
                "options": ["A", "An", "The", "Ø (không dùng mạo từ)"],
                "correct_answer": "Ø (không dùng mạo từ)",
                "hint_vi": "'communication' là danh từ không đếm được dùng theo nghĩa chung.",
                "explanation_vi": "Danh từ không đếm được hoặc số nhiều mang nghĩa khái quát chung không dùng mạo từ phía trước.",
                "quick_rule_vi": "Không dùng a/an/the trước danh từ trừu tượng nói chung.",
            },
        ],
    },
    "prepositions": {
        "title_vi": "Giới từ và cụm động từ (Prepositions)",
        "quick_tip_vi": (
            "Nhớ bộ 'at giờ - on ngày - in tháng/năm/mùa'; đồng thời thuộc các cặp cố định như "
            "'interested in', 'good at', 'depend on', 'discuss + O (không có about)'."
        ),
        "quick_rule_vi": "Giới từ đi theo danh từ/động từ cố định; sau giới từ động từ luôn thêm -ing.",
        "keywords": ("preposition", "giới từ", "in/on/at", "depend", "interested", "good at", "arrive", "famous for", "discuss about"),
        "questions": [
            {
                "id": "prep_1",
                "question_type": "multiple_choice",
                "prompt": "The weekly study meetup takes place _____ Monday morning.",
                "options": ["in", "on", "at", "during"],
                "correct_answer": "on",
                "hint_vi": "Có nhắc tới tên thứ cụ thể ('Monday').",
                "explanation_vi": "Dù có 'morning', hễ đi kèm thứ hoặc ngày cụ thể ('Monday morning') ta bắt buộc dùng giới từ 'on'.",
                "quick_rule_vi": "in the morning, nhưng on Monday morning.",
            },
            {
                "id": "prep_2",
                "question_type": "multiple_choice",
                "prompt": "Success in speaking English largely depends _____ daily practice.",
                "options": ["in", "at", "on", "for"],
                "correct_answer": "on",
                "hint_vi": "Cụm động từ cố định của 'depend' ('phụ thuộc vào').",
                "explanation_vi": "Động từ 'depend' luôn đi kèm giới từ 'on' (hoặc 'upon'), không dùng 'in' hay 'for'.",
                "quick_rule_vi": "depend on / rely on / focus on.",
            },
            {
                "id": "prep_3",
                "question_type": "fill_blank",
                "prompt": "Điền giới từ đúng: My colleague is really interested _____ artificial intelligence.",
                "options": [],
                "correct_answer": "in",
                "hint_vi": "Cấu trúc quen thuộc 'quan tâm/hứng thú với...'.",
                "explanation_vi": "Tính từ 'interested' luôn đi với giới từ 'in' ('interested in + N/V-ing').",
                "quick_rule_vi": "be interested in = be keen on = be fond of.",
            },
            {
                "id": "prep_4",
                "question_type": "multiple_choice",
                "prompt": "They are very good _____ explaining complex grammar clearly.",
                "options": ["on", "at", "with", "to"],
                "correct_answer": "at",
                "hint_vi": "Cấu trúc 'giỏi về việc gì'.",
                "explanation_vi": "Khi nói giỏi kỹ năng gì dùng 'be good at + V-ing/N' (còn 'good for' nghĩa là tốt cho sức khỏe/lợi ích).",
                "quick_rule_vi": "good at (giỏi) ≠ good for (tốt/có lợi cho).",
            },
            {
                "id": "prep_5",
                "question_type": "multiple_choice",
                "prompt": "We arrived _____ the international airport twenty minutes ahead of schedule.",
                "options": ["to", "at", "into", "on"],
                "correct_answer": "at",
                "hint_vi": "'arrive' không dùng 'to'; với địa điểm cụ thể như sân bay dùng 'at'.",
                "explanation_vi": "'arrive in' dùng cho thành phố/quốc gia lớn, còn 'arrive at' dùng cho địa điểm cụ thể (sân bay, nhà ga, trường học).",
                "quick_rule_vi": "arrive in + city/country; arrive at + building/station/airport.",
            },
        ],
    },
    "vietlish_collocation": {
        "title_vi": "Lỗi Vietlish và kết hợp từ tự nhiên",
        "quick_tip_vi": (
            "Tránh dịch từng từ tiếng Việt sang tiếng Anh (như 'very like', 'open the light', 'discuss about', 'many knowledge'). "
            "Hãy học theo cả cụm từ bản xứ (collocation)."
        ),
        "quick_rule_vi": "Dùng đúng collocation thay vì ghép từng từ Việt-Anh.",
        "keywords": ("vietlish", "very like", "open the light", "close the light", "discuss about", "know clearly", "play sport", "go to travel", "many knowledge", "help us can", "make us can", "nâng cấp câu (vietlish"),
        "questions": [
            {
                "id": "vl_1",
                "question_type": "multiple_choice",
                "prompt": "Chọn cách diễn đạt tự nhiên thay cho câu Vietlish 'I very like listening to podcasts':",
                "options": [
                    "I very like to listen podcasts",
                    "I really enjoy listening to podcasts",
                    "I am very like listening to podcasts",
                    "I much like listening podcasts",
                ],
                "correct_answer": "I really enjoy listening to podcasts",
                "hint_vi": "Trong tiếng Anh không đặt 'very' trực tiếp trước động từ 'like'.",
                "explanation_vi": "'very like' là dịch sát từ 'rất thích'; cách nói tự nhiên chuẩn B2 là 'really enjoy + V-ing' hoặc 'like ... very much'.",
                "quick_rule_vi": "Không dùng 'very + verb'; dùng 'really enjoy + V-ing'.",
            },
            {
                "id": "vl_2",
                "question_type": "multiple_choice",
                "prompt": "Chọn cụm tự nhiên nhất cho ý 'thảo luận về vấn đề này':",
                "options": [
                    "discuss about this issue",
                    "discuss on this issue",
                    "discuss this issue",
                    "discuss for this issue",
                ],
                "correct_answer": "discuss this issue",
                "hint_vi": "'discuss' là ngoại động từ đi thẳng với tân ngữ.",
                "explanation_vi": "Bản thân 'discuss' đã mang nghĩa 'thảo luận về' nên không thêm 'about'; nếu muốn dùng 'about' thì dùng 'talk about'.",
                "quick_rule_vi": "discuss + O (không about) = talk about + O.",
            },
            {
                "id": "vl_3",
                "question_type": "multiple_choice",
                "prompt": "Cách sửa tự nhiên cho câu 'This app helps students can remember words longer':",
                "options": [
                    "helps students can to remember words longer",
                    "enables students to remember words longer",
                    "makes students can remember words longer",
                    "allows students remembering words longer",
                ],
                "correct_answer": "enables students to remember words longer",
                "hint_vi": "Không ghép hai trợ/động từ khuyết thiếu 'help ... can'.",
                "explanation_vi": "'giúp ai có thể làm gì' trong tiếng Anh dùng 'enable/allow + O + to V' hoặc 'help + O + (to) V', tuyệt đối không chèn 'can'.",
                "quick_rule_vi": "enable/allow + someone + to V.",
            },
            {
                "id": "vl_4",
                "question_type": "fill_blank",
                "prompt": "Hoàn thành cụm tự nhiên thay cho 'mở đèn': Could you _____ on the light before reading?",
                "options": [],
                "correct_answer": "turn",
                "hint_vi": "Động từ đi với 'on' cho thiết bị điện (không dùng 'open').",
                "explanation_vi": "Với đèn hoặc thiết bị điện, dùng 'turn on' / 'switch on' thay vì dịch sát 'open the light'.",
                "quick_rule_vi": "turn on / turn off cho thiết bị điện.",
            },
            {
                "id": "vl_5",
                "question_type": "multiple_choice",
                "prompt": "Cách sửa chuẩn cho cụm 'gain many knowledge from reading books':",
                "options": [
                    "gain much knowledges from reading books",
                    "gain a lot of knowledges from reading books",
                    "gain extensive knowledge from reading books",
                    "gain several knowledge from reading books",
                ],
                "correct_answer": "gain extensive knowledge from reading books",
                "hint_vi": "'knowledge' là danh từ không đếm được.",
                "explanation_vi": "'knowledge' không bao giờ dùng với 'many/several' và không thêm '-s'; cụm học thuật chuẩn là 'gain extensive knowledge'.",
                "quick_rule_vi": "knowledge/information/advice -> không đếm được, không thêm -s.",
            },
        ],
    },
    "word_form": {
        "title_vi": "Từ loại và cấu trúc động từ (Word Form & V-ing/To-V)",
        "quick_tip_vi": (
            "Phân biệt danh động từ sau 'suggest/avoid/enjoy' với động từ nguyên mẫu sau 'decide/want'; "
            "danh từ không đếm được như 'information, advice, equipment' luôn giữ dạng số ít."
        ),
        "quick_rule_vi": "suggest/avoid/enjoy + V-ing; danh từ không đếm được không thêm '-s'.",
        "keywords": ("word form", "từ loại", "danh động từ", "v-ing", "suggest", "information", "advice", "equipment", "uncountable"),
        "questions": [
            {
                "id": "wf_1",
                "question_type": "multiple_choice",
                "prompt": "The mentor suggested _____ short notes in English every evening.",
                "options": ["to write", "writing", "write", "wrote"],
                "correct_answer": "writing",
                "hint_vi": "'suggest' không đi với 'to V'.",
                "explanation_vi": "Động từ 'suggest' đi trực tiếp với V-ing ('suggest writing') hoặc 'suggest that + S + V'.",
                "quick_rule_vi": "suggest / avoid / enjoy / mind + V-ing.",
            },
            {
                "id": "wf_2",
                "question_type": "multiple_choice",
                "prompt": "The guidebook provided us with _____ before the trip.",
                "options": [
                    "many helpful advices",
                    "several useful informations",
                    "valuable advice",
                    "a lot of good advices",
                ],
                "correct_answer": "valuable advice",
                "hint_vi": "'advice' và 'information' đều là danh từ không đếm được.",
                "explanation_vi": "Danh từ không đếm được không nhận '-s' và không đi với 'many/several'; nên dùng 'valuable advice' hoặc 'a piece of advice'.",
                "quick_rule_vi": "advice / information / homework / equipment luôn ở số ít.",
            },
            {
                "id": "wf_3",
                "question_type": "multiple_choice",
                "prompt": "Regular speaking practice builds learners' _____ when joining meetings.",
                "options": ["confident", "confidently", "confidence", "confide"],
                "correct_answer": "confidence",
                "hint_vi": "Sau sở hữu cách 'learners'' cần một danh từ.",
                "explanation_vi": "Sở hữu cách ('learners'') đứng trước một danh từ; 'confidence' là danh từ ('sự tự tin'), còn 'confident' là tính từ.",
                "quick_rule_vi": "Possessive (my / learners') + Noun.",
            },
            {
                "id": "wf_4",
                "question_type": "fill_blank",
                "prompt": "Điền dạng đúng của động từ 'speak': Avoid _____ too fast when answering IELTS Part 1 questions.",
                "options": [],
                "correct_answer": "speaking",
                "hint_vi": "'avoid' luôn kéo theo V-ing.",
                "explanation_vi": "Động từ 'avoid' luôn đi với danh động từ V-ing ('avoid speaking').",
                "quick_rule_vi": "avoid + V-ing (tránh làm việc gì).",
            },
            {
                "id": "wf_5",
                "question_type": "multiple_choice",
                "prompt": "The new AI assistant responds _____ and accurately to learner questions.",
                "options": ["quick", "quickness", "quickly", "quicker"],
                "correct_answer": "quickly",
                "hint_vi": "Cần trạng từ bổ nghĩa cho động từ 'responds' song song với 'accurately'.",
                "explanation_vi": "Cấu trúc song song nối bằng 'and' yêu cầu cùng từ loại trạng từ ('quickly and accurately') để bổ nghĩa cho động từ 'responds'.",
                "quick_rule_vi": "Verb + Adverb + and + Adverb.",
            },
        ],
    },
    "conditionals_clauses": {
        "title_vi": "Câu điều kiện và mệnh đề quan hệ",
        "quick_tip_vi": (
            "Kiểm tra vế 'if' có thật hay giả định (If + S + V2/were, S + would + V); "
            "mệnh đề quan hệ dùng 'who' cho người, 'which/that' cho vật."
        ),
        "quick_rule_vi": "Loại 1: hiện tại + will; Loại 2: quá khứ giả định + would; người dùng who, vật dùng which.",
        "keywords": ("conditional", "điều kiện", "if ", "unless", "mệnh đề", "relative", "which", "whose", "whom"),
        "questions": [
            {
                "id": "cond_1",
                "question_type": "multiple_choice",
                "prompt": "If she had more free time this semester, she _____ join the debate club.",
                "options": ["will", "would", "can", "was"],
                "correct_answer": "would",
                "hint_vi": "Mệnh đề 'if' đang ở thì quá khứ giả định ('had' - điều kiện loại 2).",
                "explanation_vi": "Câu điều kiện loại 2 diễn tả giả định không có thật ở hiện tại: If + S + V2/ed, S + would + V(nguyên mẫu).",
                "quick_rule_vi": "Điều kiện loại 2: If + V2/were, S + would + V.",
            },
            {
                "id": "cond_2",
                "question_type": "multiple_choice",
                "prompt": "This is the grammar module _____ helped me fix my tense mistakes.",
                "options": ["who", "whom", "which", "where"],
                "correct_answer": "which",
                "hint_vi": "Danh từ đứng trước là sự vật ('grammar module') và làm chủ ngữ cho 'helped'.",
                "explanation_vi": "Đại từ quan hệ thay cho vật và làm chủ ngữ trong mệnh đề sau dùng 'which' hoặc 'that'.",
                "quick_rule_vi": "who (người), which (vật), where (nơi chốn).",
            },
            {
                "id": "cond_3",
                "question_type": "fill_blank",
                "prompt": "Điền đại từ quan hệ phù hợp: The tutor _____ explained Vietlish errors was very patient.",
                "options": [],
                "correct_answer": "who",
                "hint_vi": "Danh từ đứng trước là chỉ người ('The tutor').",
                "explanation_vi": "Khi danh từ đứng trước chỉ người và làm chủ ngữ cho mệnh đề quan hệ ('explained'), dùng 'who' (hoặc 'that').",
                "quick_rule_vi": "Người + who + V...",
            },
            {
                "id": "cond_4",
                "question_type": "multiple_choice",
                "prompt": "Unless you review your mistakes regularly, you _____ repeat them in exams.",
                "options": ["would", "will", "did", "had"],
                "correct_answer": "will",
                "hint_vi": "Mệnh đề 'Unless (= If not)' đang chia ở thì hiện tại đơn ('review').",
                "explanation_vi": "Điều kiện loại 1 diễn tả khả năng có thật ở hiện tại/tương lai: Unless + S + V(hiện tại), S + will + V.",
                "quick_rule_vi": "Unless = If ... not; đi với hiện tại đơn -> vế chính dùng will/can.",
            },
            {
                "id": "cond_5",
                "question_type": "multiple_choice",
                "prompt": "Had I studied collocations earlier, I _____ scored higher in IELTS Writing.",
                "options": ["will have", "would have", "would", "had"],
                "correct_answer": "would have",
                "hint_vi": "Đảo ngữ câu điều kiện loại 3 ('Had I studied...').",
                "explanation_vi": "Đảo ngữ điều kiện loại 3 nói về giả định trái với quá khứ: Had + S + V3, S + would have + V3.",
                "quick_rule_vi": "Điều kiện loại 3: Had + S + V3, S + would have + V3.",
            },
        ],
    },
    "vocabulary_usage": {
        "title_vi": "Chọn từ vựng và sắc thái câu (Word Choice)",
        "quick_tip_vi": (
            "Ưu tiên động từ/tính từ chính xác thay cho 'very + adj' (ví dụ 'crucial' thay 'very important', "
            "'substantial' thay 'very big') và để ý ngữ cảnh trang trọng của bài viết."
        ),
        "quick_rule_vi": "Tránh lặp 'very/big/good/bad'; dùng tính từ và collocation giàu sắc thái B2/C1.",
        "keywords": ("word_choice", "word choice", "từ vựng", "vocabulary", "very important", "very big", "very good", "very bad", "a lot of", "synonym", "nâng cấp câu (từ vựng"),
        "questions": [
            {
                "id": "voc_1",
                "question_type": "multiple_choice",
                "prompt": "Thay cụm phổ thông 'very important' bằng từ chuẩn B2/C1 trong văn viết:",
                "options": ["very small", "crucial", "tiny", "casual"],
                "correct_answer": "crucial",
                "hint_vi": "Tính từ mang nghĩa 'cực kỳ quan trọng, mang tính quyết định'.",
                "explanation_vi": "'crucial' (hoặc 'essential/indispensable') thay cho 'very important' giúp bài viết đạt tiêu chí Lexical Resource cao hơn.",
                "quick_rule_vi": "very important -> crucial / vital / indispensable.",
            },
            {
                "id": "voc_2",
                "question_type": "multiple_choice",
                "prompt": "Air pollution can have a _____ impact on urban residents' health.",
                "options": ["very bad", "detrimental", "tasty", "gentle"],
                "correct_answer": "detrimental",
                "hint_vi": "Tìm tính từ trang trọng đi với danh từ 'impact'.",
                "explanation_vi": "Collocation chuẩn học thuật là 'have a detrimental/harmful impact on', tự nhiên và chính xác hơn 'very bad impact'.",
                "quick_rule_vi": "have a detrimental impact on = gây tác động có hại lên.",
            },
            {
                "id": "voc_3",
                "question_type": "multiple_choice",
                "prompt": "Online libraries offer learners _____ resources across all CEFR levels.",
                "options": ["a lot of", "a wide range of", "so many much", "too much"],
                "correct_answer": "a wide range of",
                "hint_vi": "Cụm từ trang trọng thay cho 'a lot of' trong bài luận.",
                "explanation_vi": "'a wide range of' đi với danh từ đếm được số nhiều ('resources') và trang trọng hơn hẳn 'a lot of' trong văn viết.",
                "quick_rule_vi": "a wide range of + danh từ số nhiều.",
            },
            {
                "id": "voc_4",
                "question_type": "fill_blank",
                "prompt": "Điền từ C1/B2 thay cho 'very big': Public transport requires a _____ investment from the city.",
                "options": [],
                "correct_answer": "substantial",
                "hint_vi": "Tính từ bắt đầu bằng 'sub...' nghĩa là đáng kể, lớn.",
                "explanation_vi": "'substantial investment' là collocation chuẩn cho 'khoản đầu tư lớn', thay cho cụm đơn giản 'very big investment'.",
                "quick_rule_vi": "very big (tác động/đầu tư) -> substantial / considerable.",
            },
            {
                "id": "voc_5",
                "question_type": "multiple_choice",
                "prompt": "Mastering practical English skills helps graduates _____ rewarding employment.",
                "options": ["make", "do", "secure", "take"],
                "correct_answer": "secure",
                "hint_vi": "Động từ collocation đi với 'employment'.",
                "explanation_vi": "Trong văn viết B2/C1, 'secure employment' hay hơn và tự nhiên hơn nhiều so với 'get a job'.",
                "quick_rule_vi": "secure employment / find a rewarding job.",
            },
        ],
    },
    "sentence_structure": {
        "title_vi": "Cấu trúc và liên kết câu (Sentence & Cohesion)",
        "quick_tip_vi": (
            "Không ghép 2 liên từ đối lập/nhân quả trong 1 câu ('although... but', 'because... so'); "
            "dùng 'However/Furthermore/Consequently' thay cho 'But/And/So' ở đầu câu học thuật."
        ),
        "quick_rule_vi": "1 cặp mệnh đề chỉ dùng 1 liên từ; mở đầu câu học thuật bằng trạng từ liên kết + dấu phẩy.",
        "keywords": ("structure", "cấu trúc", "cohesion", "liên kết", "although", "because", "however", "moreover", "sentence", "grammar"),
        "questions": [
            {
                "id": "ss_1",
                "question_type": "multiple_choice",
                "prompt": "Chọn câu đúng ngữ pháp:",
                "options": [
                    "Although the test was long, but I finished on time.",
                    "Although the test was long, I finished on time.",
                    "Despite the test was long, I finished on time.",
                    "Because the test was long, so I was tired.",
                ],
                "correct_answer": "Although the test was long, I finished on time.",
                "hint_vi": "Không dùng đồng thời cả 'Although' và 'but' trong một câu.",
                "explanation_vi": "Tiếng Việt nói 'Mặc dù... nhưng...', nhưng trong tiếng Anh chỉ giữ 'Although' ở đầu hoặc chỉ giữ 'but' ở giữa, không dùng cả hai.",
                "quick_rule_vi": "Although + mệnh đề 1, mệnh đề 2 (không có but).",
            },
            {
                "id": "ss_2",
                "question_type": "multiple_choice",
                "prompt": "Từ nối học thuật nào phù hợp ở đầu câu thứ hai: 'The first draft had small typos. _____, the main argument was clear.'",
                "options": ["But,", "However,", "Although,", "So,"],
                "correct_answer": "However,",
                "hint_vi": "Mở đầu câu độc lập mang ý tương phản kèm dấu phẩy.",
                "explanation_vi": "'However,' là trạng từ liên kết chuẩn văn viết để nêu ý đối lập ở đầu câu, thay cho 'But' mang tính văn nói.",
                "quick_rule_vi": "But (giữa câu) -> However, (đầu câu mới).",
            },
            {
                "id": "ss_3",
                "question_type": "multiple_choice",
                "prompt": "Chọn cách nối nhân quả chuẩn nhất cho hai câu: 'She practiced speaking daily. Her fluency improved rapidly.'",
                "options": [
                    "Because she practiced speaking daily, so her fluency improved rapidly.",
                    "Since she practiced speaking daily, her fluency improved rapidly.",
                    "Due to she practiced speaking daily, her fluency improved rapidly.",
                    "So she practiced speaking daily, her fluency improved rapidly.",
                ],
                "correct_answer": "Since she practiced speaking daily, her fluency improved rapidly.",
                "hint_vi": "Không dùng cặp 'because ... so'; 'due to' đi với cụm danh từ.",
                "explanation_vi": "'Since + mệnh đề 1, mệnh đề 2' diễn đạt quan hệ nguyên nhân-kết quả chuẩn và tự nhiên mà không lặp liên từ 'so'.",
                "quick_rule_vi": "Because / Since + mệnh đề (không kèm so).",
            },
            {
                "id": "ss_4",
                "question_type": "fill_blank",
                "prompt": "Điền giới từ liên kết hợp lệ trước cụm danh từ: _____ the heavy rain, the outdoor class continued.",
                "options": [],
                "correct_answer": "Despite",
                "hint_vi": "Nghĩa là 'mặc dù' và theo sau là cụm danh từ ('the heavy rain').",
                "explanation_vi": "Trước cụm danh từ ('the heavy rain') ta dùng 'Despite' hoặc 'In spite of', còn 'Although' đòi hỏi một mệnh đề có chủ-vị.",
                "quick_rule_vi": "Despite / In spite of + Noun/V-ing ≠ Although + S + V.",
            },
            {
                "id": "ss_5",
                "question_type": "multiple_choice",
                "prompt": "Từ nối nào giúp bổ sung thêm luận điểm một cách trang trọng ở đầu câu?",
                "options": ["And,", "Plus,", "Furthermore,", "Also"],
                "correct_answer": "Furthermore,",
                "hint_vi": "Dùng kèm dấu phẩy ngay sau từ nối đầu câu trong bài luận.",
                "explanation_vi": "'Furthermore,' (hoặc 'Moreover,/Additionally,') giúp liên kết ý bổ sung mạch lạc và chuẩn tiêu chí Coherence & Cohesion.",
                "quick_rule_vi": "And (văn nói) -> Furthermore, / Additionally, (văn viết).",
            },
        ],
    },
}


def classify_mistake_error_key(
    *,
    skill: str | None = None,
    question: str = "",
    selected_answer: str = "",
    correct_answer: str = "",
    explanation: str = "",
    extra_data: dict[str, Any] | None = None,
) -> str:
    """Map a MistakeNotebookEntry or LearnerError into a canonical error category key."""
    if isinstance(extra_data, dict):
        explicit_key = str(extra_data.get("error_key") or "").strip().lower()
        if explicit_key in ERROR_TAXONOMY:
            return explicit_key
        diff_cat = str(extra_data.get("diff_category") or "").strip().lower()
        if diff_cat == "vietlish":
            return "vietlish_collocation"
        if diff_cat == "word_choice":
            return "vocabulary_usage"
        if diff_cat == "cohesion":
            return "sentence_structure"

    haystack = " ".join(
        [
            str(skill or ""),
            str(question or ""),
            str(selected_answer or ""),
            str(correct_answer or ""),
            str(explanation or ""),
        ]
    ).lower()

    for key in (
        "vietlish_collocation",
        "verb_tense",
        "subject_verb_agreement",
        "articles",
        "prepositions",
        "word_form",
        "conditionals_clauses",
        "vocabulary_usage",
        "sentence_structure",
    ):
        keywords = ERROR_TAXONOMY[key]["keywords"]
        if any(kw in haystack for kw in keywords):
            return key

    skill_low = str(skill or "").strip().lower()
    if skill_low in {"vocabulary", "word"}:
        return "vocabulary_usage"
    if skill_low in {"writing"}:
        return "sentence_structure"
    return "verb_tense"


def _normalize_compare_text(value: str) -> str:
    cleaned = re.sub(r"\s+", " ", (value or "").strip().lower())
    return cleaned.strip(".,!?;:\"'`")


async def _load_skill_radar_deltas(
    db: AsyncSession,
    user_id: uuid.UUID,
    *,
    today: date,
) -> tuple[list[WeeklySkillDelta], WeeklyMostImprovedSkill, bool]:
    """Compare current 6 skill scores against 7d snapshots / previous week's stats."""
    profile_res = await db.execute(
        select(UserProficiencyProfile).where(UserProficiencyProfile.user_id == user_id)
    )
    profile = profile_res.scalar_one_or_none()

    skill_rows_by_key: dict[str, UserSkillScore] = {}
    if profile is not None:
        scores_res = await db.execute(
            select(UserSkillScore).where(UserSkillScore.profile_id == profile.id)
        )
        for row in scores_res.scalars().all():
            skill_val = row.skill.value if hasattr(row.skill, "value") else str(row.skill)
            skill_rows_by_key[skill_val.lower()] = row

    curr_start = today - timedelta(days=6)
    prev_start = today - timedelta(days=13)

    daily_res = await db.execute(
        select(SkillDailyStat).where(
            and_(
                SkillDailyStat.user_id == user_id,
                SkillDailyStat.day >= prev_start,
                SkillDailyStat.day <= today,
            )
        )
    )
    curr_sums: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])  # [score_sum, attempts]
    prev_sums: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])

    for stat in daily_res.scalars().all():
        sk = stat.skill.value if hasattr(stat.skill, "value") else str(stat.skill)
        sk = sk.lower()
        target = curr_sums if stat.day >= curr_start else prev_sums
        target[sk][0] += float(stat.score_sum or 0.0)
        target[sk][1] += float(stat.attempts or 0)

    deltas: list[WeeklySkillDelta] = []
    any_history = False

    for skill_key, label_vi in _SIX_SKILL_ORDER:
        score_row = skill_rows_by_key.get(skill_key)
        curr_attempts = curr_sums[skill_key][1]
        prev_attempts = prev_sums[skill_key][1]
        curr_daily_avg = (curr_sums[skill_key][0] / curr_attempts) if curr_attempts > 0 else 0.0
        prev_daily_avg = (prev_sums[skill_key][0] / prev_attempts) if prev_attempts > 0 else None

        current_score = (
            float(score_row.score or 0.0)
            if score_row is not None
            else float(curr_daily_avg)
        )
        current_score = round(max(0.0, min(100.0, current_score)), 1)

        comparison_source: ComparisonSource
        if score_row is not None and score_row.score_7d_ago is not None:
            previous_score = round(max(0.0, min(100.0, float(score_row.score_7d_ago))), 1)
            comparison_source = "snapshot_7d"
            any_history = True
        elif prev_daily_avg is not None:
            previous_score = round(max(0.0, min(100.0, float(prev_daily_avg))), 1)
            comparison_source = "daily_stats_prev_7d"
            any_history = True
        elif current_score > 0.0 and curr_attempts > 0:
            previous_score = 0.0
            comparison_source = "initial_baseline"
        else:
            previous_score = current_score
            comparison_source = "baseline_same"

        delta = round(current_score - previous_score, 1)
        deltas.append(
            WeeklySkillDelta(
                skill=skill_key,
                label_vi=label_vi,
                current_score=current_score,
                previous_score=previous_score,
                delta=delta,
                comparison_source=comparison_source,
            )
        )

    best = max(deltas, key=lambda d: (d.delta, d.current_score))
    if best.delta > 0:
        if best.comparison_source == "initial_baseline":
            summary_vi = (
                f"Kỹ năng {best.label_vi} nổi bật nhất tuần đầu tiên với mức {best.current_score:.1f}% "
                "(đã tạo mốc baseline để so sánh cho tuần tới)."
            )
        else:
            summary_vi = (
                f"Kỹ năng {best.label_vi} tăng +{best.delta:.1f}% trong tuần này "
                f"(từ {best.previous_score:.1f}% lên {best.current_score:.1f}%)."
            )
    elif best.current_score > 0:
        summary_vi = (
            f"Kỹ năng {best.label_vi} đang dẫn đầu ở mức {best.current_score:.1f}% "
            "và ổn định so với kỳ trước."
        )
    else:
        summary_vi = (
            "Chưa có đủ dữ liệu luyện tập 6 kỹ năng trong tuần này. "
            "Hãy làm bài kiểm tra hoặc luyện tập để hệ thống ghi nhận điểm tiến bộ!"
        )

    most_improved = WeeklyMostImprovedSkill(
        skill=best.skill,
        label_vi=best.label_vi,
        current_score=best.current_score,
        previous_score=best.previous_score,
        delta=best.delta,
        has_history=any_history,
        comparison_source=best.comparison_source,
        summary_vi=summary_vi,
    )
    return deltas, most_improved, (profile is not None or any(d.current_score > 0 for d in deltas))


async def _load_top_three_errors(
    db: AsyncSession,
    user_id: uuid.UUID,
    *,
    week_cutoff: datetime,
) -> list[WeeklyErrorItem]:
    """Aggregate up to Top 3 frequent error categories from the learner's Mistake Notebook."""
    entries_res = await db.execute(
        select(MistakeNotebookEntry)
        .where(MistakeNotebookEntry.user_id == user_id)
        .order_by(MistakeNotebookEntry.last_seen_at.desc())
        .limit(250)
    )
    all_entries = list(entries_res.scalars().all())

    recent_entries: list[MistakeNotebookEntry] = []
    backlog_entries: list[MistakeNotebookEntry] = []
    for entry in all_entries:
        seen = entry.last_seen_at or entry.created_at
        if seen.tzinfo is None:
            seen = seen.replace(tzinfo=UTC)
        if seen >= week_cutoff:
            recent_entries.append(entry)
        elif entry.status == "open":
            backlog_entries.append(entry)

    grouped: dict[str, dict[str, Any]] = {}

    def _consume_entries(items: list[MistakeNotebookEntry], *, is_current_week: bool) -> None:
        for entry in items:
            key = classify_mistake_error_key(
                skill=entry.skill,
                question=entry.question,
                selected_answer=entry.selected_answer,
                correct_answer=entry.correct_answer,
                explanation=entry.explanation,
                extra_data=entry.extra_data,
            )
            bucket = grouped.setdefault(
                key,
                {
                    "count": 0,
                    "sample": "",
                    "mistake_ids": [],
                    "from_current_week": is_current_week,
                },
            )
            bucket["count"] += max(1, int(entry.attempt_count or 1))
            if is_current_week:
                bucket["from_current_week"] = True
            if not bucket["sample"]:
                if entry.selected_answer and entry.correct_answer:
                    bucket["sample"] = f"'{entry.selected_answer[:60]}' → '{entry.correct_answer[:60]}'"
                else:
                    bucket["sample"] = (entry.question or "")[:100]
            mid = entry.client_id or str(entry.id)
            if mid not in bucket["mistake_ids"] and len(bucket["mistake_ids"]) < 8:
                bucket["mistake_ids"].append(mid)

    _consume_entries(recent_entries, is_current_week=True)

    # Also consult LearnerError table for the past 7 days if fewer than 3 categories exist
    if len(grouped) < 3:
        err_res = await db.execute(
            select(LearnerError)
            .where(
                and_(
                    LearnerError.user_id == user_id,
                    LearnerError.created_at >= week_cutoff,
                )
            )
            .order_by(LearnerError.created_at.desc())
            .limit(100)
        )
        for le in err_res.scalars().all():
            key = classify_mistake_error_key(
                skill=le.skill,
                question=str((le.context or {}).get("question") or ""),
                selected_answer=le.submitted_answer or "",
                correct_answer=le.correct_answer or "",
                explanation=str(le.error_type or ""),
            )
            bucket = grouped.setdefault(
                key,
                {
                    "count": 0,
                    "sample": "",
                    "mistake_ids": [],
                    "from_current_week": True,
                },
            )
            bucket["count"] += 1
            if not bucket["sample"] and le.submitted_answer:
                if le.correct_answer:
                    bucket["sample"] = f"'{le.submitted_answer[:60]}' → '{le.correct_answer[:60]}'"
                else:
                    bucket["sample"] = le.submitted_answer[:90]

    # Top up from open backlog mistakes if the user made fewer than 3 distinct error types this week
    if len(grouped) < 3 and backlog_entries:
        for entry in backlog_entries:
            key = classify_mistake_error_key(
                skill=entry.skill,
                question=entry.question,
                selected_answer=entry.selected_answer,
                correct_answer=entry.correct_answer,
                explanation=entry.explanation,
                extra_data=entry.extra_data,
            )
            if key not in grouped and len(grouped) >= 3:
                continue
            if key not in grouped:
                grouped[key] = {
                    "count": max(1, int(entry.attempt_count or 1)),
                    "sample": (
                        f"'{entry.selected_answer[:60]}' → '{entry.correct_answer[:60]}'"
                        if entry.selected_answer and entry.correct_answer
                        else (entry.question or "")[:100]
                    ),
                    "mistake_ids": [entry.client_id or str(entry.id)],
                    "from_current_week": False,
                }
            elif not grouped[key]["from_current_week"]:
                grouped[key]["count"] += max(1, int(entry.attempt_count or 1))
                mid = entry.client_id or str(entry.id)
                if mid not in grouped[key]["mistake_ids"] and len(grouped[key]["mistake_ids"]) < 8:
                    grouped[key]["mistake_ids"].append(mid)

    ranked = sorted(
        grouped.items(),
        key=lambda item: (1 if item[1]["from_current_week"] else 0, item[1]["count"]),
        reverse=True,
    )[:3]

    results: list[WeeklyErrorItem] = []
    for key, meta in ranked:
        tax = ERROR_TAXONOMY.get(key, ERROR_TAXONOMY["sentence_structure"])
        results.append(
            WeeklyErrorItem(
                error_key=key,
                title_vi=tax["title_vi"],
                count=int(meta["count"]),
                sample_mistake=meta["sample"] or "Đã ghi nhận trong Sổ lỗi sai.",
                quick_tip_vi=tax["quick_tip_vi"],
                mistake_ids=list(meta["mistake_ids"]),
                from_current_week=bool(meta["from_current_week"]),
            )
        )
    return results


async def _load_weekly_compact_stats(
    db: AsyncSession,
    user_id: uuid.UUID,
    *,
    today: date,
    week_cutoff: datetime,
) -> WeeklyCompactStats:
    seven_days_start = today - timedelta(days=6)

    xp_res = await db.execute(
        select(func.coalesce(func.sum(XPTransaction.amount), 0)).where(
            and_(
                XPTransaction.user_id == user_id,
                XPTransaction.created_at >= week_cutoff,
            )
        )
    )
    tx_xp = int(xp_res.scalar() or 0)

    daily_res = await db.execute(
        select(DailyActivity).where(
            and_(
                DailyActivity.user_id == user_id,
                DailyActivity.activity_date >= seven_days_start,
                DailyActivity.activity_date <= today,
            )
        )
    )
    daily_rows = list(daily_res.scalars().all())
    daily_xp = sum(int(r.xp_earned or 0) for r in daily_rows)
    active_days = sum(
        1
        for r in daily_rows
        if (r.xp_earned or 0) > 0 or (r.lessons_completed or 0) > 0 or (r.study_time_minutes or 0) > 0
    )

    reviews_res = await db.execute(
        select(func.count(VocabularyReview.id))
        .select_from(VocabularyReview)
        .join(UserVocabulary, UserVocabulary.id == VocabularyReview.user_vocabulary_id)
        .where(
            and_(
                UserVocabulary.user_id == user_id,
                VocabularyReview.reviewed_at >= week_cutoff,
            )
        )
    )
    words_reviewed = int(reviews_res.scalar() or 0)
    if words_reviewed == 0:
        fallback_vocab = await db.execute(
            select(func.count(UserVocabulary.id)).where(
                and_(
                    UserVocabulary.user_id == user_id,
                    UserVocabulary.last_reviewed_at >= week_cutoff,
                )
            )
        )
        words_reviewed = int(fallback_vocab.scalar() or 0)

    streak_days = max(0, int(await get_streak_days(user_id, db)))

    return WeeklyCompactStats(
        weekly_xp=max(tx_xp, daily_xp),
        streak_days=streak_days,
        words_reviewed=words_reviewed,
        active_days=min(7, active_days),
    )


async def build_weekly_recap(
    db: AsyncSession,
    user: User,
    *,
    now: datetime | None = None,
) -> WeeklyRecapResponse:
    """Aggregate real PostgreSQL weekly learning telemetry for the current user."""
    now = now or datetime.now(UTC)
    if now.tzinfo is None:
        now = now.replace(tzinfo=UTC)
    today = now.date()
    period_start = (today - timedelta(days=6)).isoformat()
    period_end = today.isoformat()
    iso_year, iso_week_num, _ = today.isocalendar()
    iso_week = f"{iso_year}-W{iso_week_num:02d}"
    week_cutoff = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=6)

    skills, most_improved, has_skill_data = await _load_skill_radar_deltas(
        db, user.id, today=today
    )
    top_errors = await _load_top_three_errors(
        db, user.id, week_cutoff=week_cutoff
    )
    stats = await _load_weekly_compact_stats(
        db, user.id, today=today, week_cutoff=week_cutoff
    )

    has_enough_data = (
        has_skill_data
        or stats.weekly_xp > 0
        or stats.words_reviewed > 0
        or len(top_errors) > 0
    )

    empty_msg = (
        ""
        if top_errors
        else (
            "Tuần này bạn chưa ghi nhận lỗi nào trong Sổ lỗi sai! "
            "Bạn vẫn có thể làm Mini-Quiz 5 câu để củng cố các bẫy ngữ pháp hay gặp nhất."
        )
    )

    return WeeklyRecapResponse(
        iso_week=iso_week,
        period_start=period_start,
        period_end=period_end,
        has_enough_data=has_enough_data,
        skills=skills,
        most_improved_skill=most_improved,
        top_errors=top_errors,
        empty_errors_message_vi=empty_msg,
        weekly_stats=stats,
    )


def _quiz_redis_key(user_id: uuid.UUID, session_id: str) -> str:
    return f"weekly_recap_quiz:{user_id}:{session_id}"


async def _store_quiz_session(
    user_id: uuid.UUID,
    session_id: str,
    payload: dict[str, Any],
) -> None:
    key = _quiz_redis_key(user_id, session_id)
    _QUIZ_SESSION_STORE[key] = payload
    _QUIZ_SESSION_STORE.move_to_end(key)
    while len(_QUIZ_SESSION_STORE) > _MAX_IN_MEMORY_QUIZ_SESSIONS:
        _QUIZ_SESSION_STORE.popitem(last=False)

    redis = await RedisClient.get_instance()
    if redis is not None:
        try:
            await redis.setex(key, _QUIZ_SESSION_TTL_SECONDS, json.dumps(payload))
        except Exception as exc:
            logger.debug("Redis store fallback for weekly recap quiz (%s)", type(exc).__name__)


async def _load_quiz_session(
    user_id: uuid.UUID,
    session_id: str,
) -> dict[str, Any] | None:
    key = _quiz_redis_key(user_id, session_id)
    if key in _QUIZ_SESSION_STORE:
        _QUIZ_SESSION_STORE.move_to_end(key)
        return _QUIZ_SESSION_STORE[key]

    redis = await RedisClient.get_instance()
    if redis is not None:
        try:
            raw = await redis.get(key)
            if raw:
                decoded = json.loads(raw)
                if isinstance(decoded, dict):
                    _QUIZ_SESSION_STORE[key] = decoded
                    return decoded
        except Exception as exc:
            logger.debug("Redis load fallback for weekly recap quiz (%s)", type(exc).__name__)
    return None


def _slot_allocation(num_keys: int) -> list[int]:
    if num_keys <= 1:
        return [5]
    if num_keys == 2:
        return [3, 2]
    return [2, 2, 1]


def _extract_content_bank_questions(
    published_items: list[dict[str, Any]],
    error_key: str,
) -> list[dict[str, Any]]:
    keywords = ERROR_TAXONOMY.get(error_key, {}).get("keywords", ())
    matches: list[dict[str, Any]] = []
    for item in published_items:
        raw_content = item.get("content") if isinstance(item.get("content"), dict) else {}
        questions = raw_content.get("questions") if isinstance(raw_content.get("questions"), list) else []
        context_text = " ".join(
            [
                str(item.get("title") or ""),
                str(item.get("topic") or ""),
                str(raw_content.get("rule_vi") or ""),
                str(raw_content.get("grammar_point") or ""),
            ]
        ).lower()
        for q_idx, q in enumerate(questions):
            if not isinstance(q, dict):
                continue
            q_prompt = str(q.get("question") or q.get("prompt") or "").strip()
            options = [str(opt).strip() for opt in (q.get("options") or []) if str(opt).strip()]
            correct = str(q.get("correct_answer") or "").strip()
            exp_vi = str(q.get("explanation_vi") or "").strip()
            if not q_prompt or not correct or len(options) < 2 or correct not in options:
                continue
            combined = f"{context_text} {q_prompt.lower()} {exp_vi.lower()}"
            if not any(kw in combined for kw in keywords):
                continue
            matches.append(
                {
                    "id": f"cb_{item.get('id', 'item')}_{q_idx}",
                    "question_type": "multiple_choice",
                    "prompt": q_prompt,
                    "options": options[:4],
                    "correct_answer": correct,
                    "hint_vi": f"Ôn lại chủ điểm: {ERROR_TAXONOMY[error_key]['title_vi']}.",
                    "explanation_vi": exp_vi or ERROR_TAXONOMY[error_key]["quick_tip_vi"],
                    "quick_rule_vi": ERROR_TAXONOMY[error_key]["quick_rule_vi"],
                }
            )
    return matches


async def create_weekly_quick_quiz(
    db: AsyncSession,
    user: User,
    req: WeeklyQuickQuizRequest,
) -> WeeklyQuickQuizResponse:
    """Build a 5-question targeted Mini-Quiz covering up to 3 weekly error categories."""
    chosen_keys: list[str] = []
    for raw_key in req.error_keys:
        norm = raw_key.strip().lower()
        if norm in ERROR_TAXONOMY and norm not in chosen_keys:
            chosen_keys.append(norm)
        if len(chosen_keys) >= 3:
            break

    recap_mistake_ids: list[str] = list(req.mistake_ids)
    if not chosen_keys:
        recap = await build_weekly_recap(db, user)
        for err in recap.top_errors[:3]:
            if err.error_key in ERROR_TAXONOMY and err.error_key not in chosen_keys:
                chosen_keys.append(err.error_key)
                for mid in err.mistake_ids:
                    if mid not in recap_mistake_ids:
                        recap_mistake_ids.append(mid)

    if not chosen_keys:
        chosen_keys = ["verb_tense", "prepositions", "subject_verb_agreement"]

    published_grammar: list[dict[str, Any]] = []
    try:
        items, _, _ = await list_published_content_items(
            db,
            skill="grammar",
            content_type="grammar",
            cefr_level=(req.cefr_level or "").strip().upper() or None,
            limit=40,
            offset=0,
        )
        published_grammar = items
    except Exception as exc:
        logger.debug("Quick quiz content bank lookup skipped (%s)", type(exc).__name__)

    slots = _slot_allocation(len(chosen_keys))
    selected_internal: list[dict[str, Any]] = []
    seen_prompts: set[str] = set()

    for key, need_count in zip(chosen_keys, slots):
        taxonomy = ERROR_TAXONOMY[key]
        pool = _extract_content_bank_questions(published_grammar, key) + list(taxonomy["questions"])
        taken = 0
        for q in pool:
            norm_prompt = _normalize_compare_text(q["prompt"])
            if norm_prompt in seen_prompts:
                continue
            seen_prompts.add(norm_prompt)
            selected_internal.append(
                {
                    "question_id": f"{key}_{len(selected_internal) + 1}_{q['id']}",
                    "index": len(selected_internal) + 1,
                    "error_key": key,
                    "error_title_vi": taxonomy["title_vi"],
                    "question_type": q["question_type"],
                    "prompt": q["prompt"],
                    "options": list(q.get("options") or []),
                    "hint_vi": q.get("hint_vi"),
                    "correct_answer": q["correct_answer"],
                    "explanation_vi": q["explanation_vi"],
                    "quick_rule_vi": q.get("quick_rule_vi") or taxonomy["quick_rule_vi"],
                }
            )
            taken += 1
            if taken >= need_count:
                break

    # Top up cleanly if less than 5 for any reason
    if len(selected_internal) < 5:
        for fallback_key in ("verb_tense", "prepositions", "subject_verb_agreement", "vietlish_collocation"):
            taxonomy = ERROR_TAXONOMY[fallback_key]
            for q in taxonomy["questions"]:
                norm_prompt = _normalize_compare_text(q["prompt"])
                if norm_prompt in seen_prompts:
                    continue
                seen_prompts.add(norm_prompt)
                selected_internal.append(
                    {
                        "question_id": f"{fallback_key}_{len(selected_internal) + 1}_{q['id']}",
                        "index": len(selected_internal) + 1,
                        "error_key": fallback_key,
                        "error_title_vi": taxonomy["title_vi"],
                        "question_type": q["question_type"],
                        "prompt": q["prompt"],
                        "options": list(q.get("options") or []),
                        "hint_vi": q.get("hint_vi"),
                        "correct_answer": q["correct_answer"],
                        "explanation_vi": q["explanation_vi"],
                        "quick_rule_vi": q.get("quick_rule_vi") or taxonomy["quick_rule_vi"],
                    }
                )
                if len(selected_internal) >= 5:
                    break
            if len(selected_internal) >= 5:
                break

    selected_internal = selected_internal[:5]
    quiz_session_id = str(uuid.uuid4())
    session_payload = {
        "quiz_session_id": quiz_session_id,
        "user_id": str(user.id),
        "error_keys": chosen_keys,
        "mistake_ids": recap_mistake_ids[:25],
        "questions": selected_internal,
        "submitted": False,
    }
    await _store_quiz_session(user.id, quiz_session_id, session_payload)

    public_questions = [
        WeeklyQuickQuizQuestionOut(
            question_id=q["question_id"],
            index=q["index"],
            error_key=q["error_key"],
            error_title_vi=q["error_title_vi"],
            question_type=q["question_type"],
            prompt=q["prompt"],
            options=q["options"],
            hint_vi=q["hint_vi"],
        )
        for q in selected_internal
    ]
    return WeeklyQuickQuizResponse(
        quiz_session_id=quiz_session_id,
        error_keys=chosen_keys,
        total_questions=len(public_questions),
        questions=public_questions,
    )


async def submit_weekly_quick_quiz(
    db: AsyncSession,
    user: User,
    req: WeeklyQuickQuizSubmitRequest,
) -> WeeklyQuickQuizSubmitResponse:
    """Grade the 5-question Weekly Recap Quiz, award idempotent XP, and lower resolved mistake priority."""
    session = await _load_quiz_session(user.id, req.quiz_session_id)
    if session is None or session.get("user_id") != str(user.id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Weekly recap quiz session not found or expired",
        )

    answer_map = {item.question_id: item.answer for item in req.answers}
    results: list[WeeklyQuickQuizResultItem] = []
    correct_count = 0
    key_stats: dict[str, list[int]] = defaultdict(lambda: [0, 0])  # [correct, total]

    for q in session["questions"]:
        qid = q["question_id"]
        user_ans = answer_map.get(qid, "").strip()
        is_correct = (
            _normalize_compare_text(user_ans) == _normalize_compare_text(q["correct_answer"])
        )
        if is_correct:
            correct_count += 1
        ek = q["error_key"]
        key_stats[ek][1] += 1
        if is_correct:
            key_stats[ek][0] += 1

        results.append(
            WeeklyQuickQuizResultItem(
                question_id=qid,
                index=int(q["index"]),
                error_key=ek,
                error_title_vi=q["error_title_vi"],
                prompt=q["prompt"],
                user_answer=user_ans,
                correct_answer=q["correct_answer"],
                is_correct=is_correct,
                explanation_vi=q["explanation_vi"],
                quick_rule_vi=q["quick_rule_vi"],
            )
        )

    total_questions = len(results)
    score_percent = round((correct_count / total_questions) * 100.0, 1) if total_questions else 0.0
    mastered_keys = {
        ek for ek, (corr, tot) in key_stats.items() if tot > 0 and corr == tot
    }

    already_completed = bool(session.get("submitted", False))
    xp_awarded = 0

    if not already_completed:
        base_xp = 15 + (correct_count * 5)
        try:
            xp_result = await award_xp_transaction(
                db=db,
                user=user,
                source="weekly_recap",
                base_xp=base_xp,
                source_id=f"weekly_recap:{req.quiz_session_id}",
                source_detail=f"Weekly AI Recap Quick Quiz ({correct_count}/{total_questions})",
                duration_seconds=req.duration_seconds,
                commit=False,
            )
            xp_awarded = int(xp_result.xp_awarded)
        except HTTPException as exc:
            if exc.status_code == status.HTTP_409_CONFLICT:
                already_completed = True
                xp_awarded = 0
            else:
                raise
        except IntegrityError:
            already_completed = True
            xp_awarded = 0

    resolved_count = 0
    lowered_count = 0
    if not already_completed and (mastered_keys or score_percent >= 60.0):
        now = datetime.now(UTC)
        mistake_id_set = set(session.get("mistake_ids") or [])
        user_mistakes_res = await db.execute(
            select(MistakeNotebookEntry).where(
                MistakeNotebookEntry.user_id == user.id
            )
        )
        for entry in user_mistakes_res.scalars().all():
            if entry.status == "reviewed":
                continue
            entry_key = classify_mistake_error_key(
                skill=entry.skill,
                question=entry.question,
                selected_answer=entry.selected_answer,
                correct_answer=entry.correct_answer,
                explanation=entry.explanation,
                extra_data=entry.extra_data,
            )
            mid = entry.client_id or str(entry.id)
            in_scope = mid in mistake_id_set or entry_key in set(session.get("error_keys") or [])
            if not in_scope:
                continue
            if entry_key not in mastered_keys and score_percent < 80.0:
                continue

            entry.review_count = int(entry.review_count or 0) + 1
            entry.updated_at = now
            meta = dict(entry.extra_data or {})
            meta["priority"] = "low"
            meta["weekly_recap_cleared_at"] = now.isoformat()
            entry.extra_data = meta
            flag_modified(entry, "extra_data")
            lowered_count += 1

            if score_percent >= 80.0 and entry.status != "reviewed":
                entry.status = "reviewed"
                entry.reviewed_at = now
                resolved_count += 1

    await db.commit()

    session["submitted"] = True
    await _store_quiz_session(user.id, req.quiz_session_id, session)

    if score_percent >= 80.0:
        summary_vi = (
            f"Xuất sắc! Bạn trả lời đúng {correct_count}/{total_questions} câu "
            f"và đã giảm ưu tiên/đánh dấu ôn xong {lowered_count} lỗi trong Sổ lỗi sai."
        )
    elif correct_count > 0:
        summary_vi = (
            f"Tốt lắm! Bạn đạt {correct_count}/{total_questions} câu. "
            "Hãy xem lại giải thích tiếng Việt bên dưới để nắm chắc các lỗi còn lại."
        )
    else:
        summary_vi = (
            f"Bạn đúng {correct_count}/{total_questions} câu. "
            "Đừng lo — hãy đọc kỹ quy tắc ghi nhớ từng câu và thử lại nhé!"
        )

    return WeeklyQuickQuizSubmitResponse(
        quiz_session_id=req.quiz_session_id,
        correct_count=correct_count,
        total_questions=total_questions,
        score_percent=score_percent,
        xp_awarded=xp_awarded,
        already_completed=already_completed,
        resolved_mistake_count=resolved_count,
        lowered_priority_count=lowered_count,
        results=results,
        summary_vi=summary_vi,
    )
