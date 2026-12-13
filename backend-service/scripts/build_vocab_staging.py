"""Incremental builder, validator, and isolated importer for CEFR lexical staging.

Safety guarantees:
- Defaults to `--target test` (refuses any DB name not ending in `_test`) and
  `--dry-run` (rolls back any DB writes unless `--apply` is explicitly passed).
- Never auto-promotes `DRAFT` / `NEEDS_REVIEW` records to `VERIFIED` / `PUBLISHED`.
- Never overwrites existing `VERIFIED` rows in a target database.
- Validates every record through `vocabulary_staging_service` (18 required fields,
  deduplication, UTF-8 / mojibake checks, and source/license provenance).

Usage:
    cd backend-service
    venv/Scripts/python.exe -m scripts.build_vocab_staging --build-catalog
    venv/Scripts/python.exe -m scripts.build_vocab_staging --validate-only
    venv/Scripts/python.exe -m scripts.build_vocab_staging --target test --apply
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import func, select
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.cefr_vocabulary_data import (
    AUDIT_STATUS_BLOCKED,
    AUDIT_STATUS_CONFIRMED_SOURCE,
    AUDIT_STATUS_CONFLICT,
    CEFR_VOCABULARY,
)
from app.core.config import settings
from app.core.database import Base
from app.data.vocab_expansion_batches import (
    BATCH_EXPANSION_180,
    CONFLICT_RECONCILIATION,
    LEXICAL_ENRICHMENT_394,
    RichVocabTuple,
    VERIFIED_REPLACEMENTS_26,
)
from app.data.vocab_expansion_batch2 import BATCH_EXPANSION_120_V2
from app.data.vocab_expansion_a1_a2_factory import BATCH_A1_A2_PRIORITY_200
from app.data.vocab_expansion_beta_a1 import BETA_VOCAB_A1
from app.data.vocab_expansion_beta_a2 import BETA_VOCAB_A2
from app.data.vocab_expansion_beta_b1_c2 import BETA_VOCAB_B1_C2
from app.data.vocab_expansion_beta_b2_c2 import BETA_VOCAB_B2_C2
from app.models.vocabulary import DifficultyLevel, PartOfSpeech, VocabularyItem
from app.services.content_factory_service import ContentFactoryPipeline
from app.services.content_publication_policy import PUBLICATION_DRAFT
from app.services.vocabulary_staging_service import (
    CEFR_LEVELS,
    CEFR_TARGET_COUNTS,
    DEFAULT_STAGING_CATALOG_PATH,
    TARGET_VERIFIED_VOCABULARY_COUNT,
    build_tags_payload,
    build_translation_payload,
    compute_staging_summary,
    deduplicate_lexical_records,
    extract_admin_vocab_metadata,
)

_STAGING_UUID_NAMESPACE = uuid.UUID("72a151d6-2c44-4a98-99b6-9a3f84d15a10")

_DEFAULT_LICENSE_PROVENANCE = {
    "license": "Original LexiLingo authored definitions, examples, and learner notes; headword CEFR alignment cross-referenced with public CEFR-J / Oxford 3000 / Cambridge EVP descriptors",
    "redistribution_safe": True,
    "copyright_status": "No copyrighted dictionary text copied; safe for educational distribution",
}


def deterministic_vocab_uuid(level: str, word: str) -> uuid.UUID:
    """Return deterministic UUIDv5 matching `seed_cefr_vocabulary` conventions."""
    return uuid.uuid5(_STAGING_UUID_NAMESPACE, f"cefr:{level.upper()}:{word.casefold()}")


# ---------------------------------------------------------------------------
# Enrichment for the 180 audited base CEFR_VOCABULARY entries
# Format: word -> (ipa, inflections, example_vi, collocations, mistake_dict)
# ---------------------------------------------------------------------------
_BASE_180_ENRICHMENT: dict[str, tuple[str, list[str], str, list[str], dict[str, str]]] = {
    # === A1 (30) ===
    "family": ("/ˈfæm.əl.i/", ["families"], "Tôi ăn tối cùng gia đình mỗi buổi tối.", ["family member", "nuclear family", "start a family"], {"mistake": "My family are live in Hanoi.", "correction": "My family lives in Hanoi.", "explanation_vi": "'family' là danh từ tập hợp số ít khi nói về cả gia đình như một đơn vị."}),
    "happy": ("/ˈhæp.i/", ["happier", "happiest"], "Cô ấy rất vui khi gặp lại bạn của mình.", ["feel happy", "happy birthday", "make someone happy"], {"mistake": "I very happy today.", "correction": "I am very happy today.", "explanation_vi": "Tính từ 'happy' cần động từ to be đi kèm trong câu."}),
    "house": ("/haʊs/", ["houses"], "Ngôi nhà của họ có một khu vườn nhỏ.", ["build a house", "stay at a house", "clean the house"], {"mistake": "I live in a big home.", "correction": "I live in a big house.", "explanation_vi": "Dùng 'house' khi nhấn mạnh tòa nhà vật lý, còn 'home' mang nghĩa tổ ấm."}),
    "school": ("/skuːl/", ["schools"], "Lũ trẻ cùng nhau đi bộ đến trường.", ["go to school", "high school", "after school"], {"mistake": "She goes to the school every morning.", "correction": "She goes to school every morning.", "explanation_vi": "Không dùng 'the' trước 'school' khi nói đến việc đi học thông thường."}),
    "friend": ("/frend/", ["friends"], "Bạn tôi sống gần công viên.", ["best friend", "make friends", "close friend"], {"mistake": "He is my best friends.", "correction": "He is my best friend.", "explanation_vi": "Danh từ đếm được số ít không thêm '-s'."}),
    "water": ("/ˈwɔː.tər/", [], "Hãy uống một chút nước sau trận đấu nhé.", ["drink water", "fresh water", "a bottle of water"], {"mistake": "Please give me two waters.", "correction": "Please give me two glasses of water.", "explanation_vi": "'water' là danh từ không đếm được; cần đơn vị đo như 'glass' hoặc 'bottle'."}),
    "food": ("/fuːd/", ["foods"], "Chúng tôi mua thực phẩm tươi ở chợ.", ["healthy food", "fast food", "buy food"], {"mistake": "Vietnamese foods are delicious.", "correction": "Vietnamese food is delicious.", "explanation_vi": "'food' thường dùng ở dạng không đếm được khi nói chung."}),
    "morning": ("/ˈmɔː.nɪŋ/", ["mornings"], "Tôi học tiếng Anh vào mỗi buổi sáng.", ["good morning", "early morning", "every morning"], {"mistake": "I wake up early on the morning.", "correction": "I wake up early in the morning.", "explanation_vi": "Dùng giới từ 'in' cho buổi trong ngày: 'in the morning'."}),
    "work": ("/wɜːk/", ["works", "worked", "working"], "Bố mẹ tôi làm việc ở thành phố.", ["work hard", "go to work", "work full-time"], {"mistake": "He work in an office.", "correction": "He works in an office.", "explanation_vi": "Động từ chia ngôi thứ ba số ít hiện tại đơn cần thêm '-s'."}),
    "name": ("/neɪm/", ["names"], "Vui lòng viết tên của bạn vào đây.", ["first name", "full name", "write your name"], {"mistake": "What your name?", "correction": "What is your name?", "explanation_vi": "Câu hỏi cần động từ to be 'is'."}),
    "book": ("/bʊk/", ["books"], "Quyển sách này có rất nhiều tranh ảnh.", ["read a book", "write a book", "favourite book"], {"mistake": "I have three book.", "correction": "I have three books.", "explanation_vi": "Danh từ đếm được sau số từ > 1 phải ở dạng số nhiều."}),
    "city": ("/ˈsɪt.i/", ["cities"], "Thành phố Hồ Chí Minh rất nhộn nhịp.", ["big city", "city centre", "capital city"], {"mistake": "There are many citys in Vietnam.", "correction": "There are many cities in Vietnam.", "explanation_vi": "Danh từ kết thúc bằng phụ âm + 'y' đổi thành '-ies' ở số nhiều."}),
    "mother": ("/ˈmʌð.ər/", ["mothers"], "Mẹ của cô ấy là một giáo viên.", ["mother tongue", "single mother", "help my mother"], {"mistake": "My mother she is kind.", "correction": "My mother is kind.", "explanation_vi": "Không lặp lại đại từ chủ ngữ 'she' ngay sau 'my mother'."}),
    "father": ("/ˈfɑː.ðər/", ["fathers"], "Bố anh ấy nấu bữa tối vào các ngày Chủ nhật.", ["father and son", "ask my father", "proud father"], {"mistake": "My father work as a driver.", "correction": "My father works as a driver.", "explanation_vi": "Chủ ngữ ngôi ba số ít cần động từ thêm '-s'."}),
    "child": ("/tʃaɪld/", ["children"], "Đứa trẻ đang chơi với một quả bóng.", ["young child", "only child", "play with a child"], {"mistake": "There are five childs in the yard.", "correction": "There are five children in the yard.", "explanation_vi": "Số nhiều bất quy tắc của 'child' là 'children', không phải 'childs'."}),
    "eat": ("/iːt/", ["eats", "ate", "eaten", "eating"], "Chúng tôi ăn trưa lúc mười hai giờ.", ["eat breakfast", "eat out", "eat healthy food"], {"mistake": "Yesterday I eat noodles.", "correction": "Yesterday I ate noodles.", "explanation_vi": "Quá khứ đơn bất quy tắc của 'eat' là 'ate'."}),
    "drink": ("/drɪŋk/", ["drinks", "drank", "drunk", "drinking"], "Họ uống trà vào buổi sáng.", ["drink water", "drink coffee", "soft drink"], {"mistake": "She drinked milk last night.", "correction": "She drank milk last night.", "explanation_vi": "Quá khứ đơn của 'drink' là 'drank', không thêm '-ed'."}),
    "sleep": ("/sliːp/", ["sleeps", "slept", "sleeping"], "Tôi thường ngủ tám tiếng mỗi đêm.", ["go to sleep", "sleep well", "deep sleep"], {"mistake": "I sleeped late yesterday.", "correction": "I slept late yesterday.", "explanation_vi": "Quá khứ đơn bất quy tắc của 'sleep' là 'slept'."}),
    "speak": ("/spiːk/", ["speaks", "spoke", "spoken", "speaking"], "Bạn có thể nói tiếng Anh không?", ["speak English", "speak clearly", "speak to someone"], {"mistake": "Can you speak with English?", "correction": "Can you speak English?", "explanation_vi": "Không dùng giới từ 'with' giữa 'speak' và tên ngôn ngữ."}),
    "read": ("/riːd/", ["reads", "reading"], "Anh ấy thích đọc sách trước khi đi ngủ.", ["read a book", "read aloud", "read carefully"], {"mistake": "I enjoy to read novels.", "correction": "I enjoy reading novels.", "explanation_vi": "Sau 'enjoy' dùng V-ing, không dùng 'to V'."}),
    "write": ("/raɪt/", ["writes", "wrote", "written", "writing"], "Hãy viết câu trả lời vào vở của bạn.", ["write a letter", "write down", "write clearly"], {"mistake": "He writed an email.", "correction": "He wrote an email.", "explanation_vi": "Quá khứ đơn bất quy tắc của 'write' là 'wrote'."}),
    "big": ("/bɪɡ/", ["bigger", "biggest"], "Có một cái cây lớn ở bên ngoài.", ["big city", "big problem", "big enough"], {"mistake": "This room is more big than mine.", "correction": "This room is bigger than mine.", "explanation_vi": "Tính từ ngắn 'big' chia so sánh hơn là 'bigger', không dùng 'more big'."}),
    "small": ("/smɔːl/", ["smaller", "smallest"], "Cô ấy mang theo một chiếc túi nhỏ.", ["small town", "small amount", "a small group"], {"mistake": "This shirt is very smalls.", "correction": "This shirt is very small.", "explanation_vi": "Tính từ trong tiếng Anh không bao giờ thêm '-s' số nhiều."}),
    "good": ("/ɡʊd/", ["better", "best"], "Đó là một ý kiến hay.", ["good idea", "good morning", "be good at"], {"mistake": "She is good in singing.", "correction": "She is good at singing.", "explanation_vi": "Cụm đúng là 'be good at + V-ing/danh từ', không dùng 'in'."}),
    "bad": ("/bæd/", ["worse", "worst"], "Thời tiết hôm nay thật tệ.", ["bad weather", "bad habit", "feel bad"], {"mistake": "The traffic is badder today.", "correction": "The traffic is worse today.", "explanation_vi": "So sánh hơn bất quy tắc của 'bad' là 'worse'."}),
    "today": ("/təˈdeɪ/", [], "Hôm nay chúng tôi có một tiết học tiếng Anh.", ["today's news", "later today", "start today"], {"mistake": "I have a meeting on today.", "correction": "I have a meeting today.", "explanation_vi": "Không dùng giới từ 'on' trước trạng từ 'today'."}),
    "tomorrow": ("/təˈmɒr.əʊ/", [], "Tôi sẽ gọi cho bạn vào ngày mai.", ["tomorrow morning", "see you tomorrow", "until tomorrow"], {"mistake": "I will visit you in tomorrow.", "correction": "I will visit you tomorrow.", "explanation_vi": "Không dùng 'in' hay 'on' trước 'tomorrow'."}),
    "always": ("/ˈɔːl.weɪz/", [], "Anh ấy luôn đánh răng sau bữa sáng.", ["always remember", "almost always", "always on time"], {"mistake": "He goes always to class early.", "correction": "He always goes to class early.", "explanation_vi": "Trạng từ tần suất 'always' đứng trước động từ thường và sau 'to be'."}),
    "near": ("/nɪər/", ["nearer", "nearest"], "Trạm xe buýt ở gần nhà tôi.", ["near the station", "near here", "sit near someone"], {"mistake": "The cafe is near to the bank.", "correction": "The cafe is near the bank.", "explanation_vi": "Giới từ 'near' đi trực tiếp với danh từ, không cần 'to'."}),
    "beautiful": ("/ˈbjuː.tɪ.fəl/", [], "Bãi biển thật đẹp lúc hoàng hôn.", ["beautiful view", "beautiful weather", "look beautiful"], {"mistake": "She sings very beautiful.", "correction": "She sings very beautifully.", "explanation_vi": "Bổ nghĩa cho động từ 'sings' cần trạng từ 'beautifully'."}),

    # === A2 (30) ===
    "journey": ("/ˈdʒɜː.ni/", ["journeys"], "Chuyến đi tàu hỏa mất ba tiếng đồng hồ.", ["long journey", "train journey", "safe journey"], {"mistake": "We had a nice travel to Da Lat.", "correction": "We had a nice journey to Da Lat.", "explanation_vi": "'travel' là danh từ không đếm được; dùng 'journey' hoặc 'trip' với mạo từ 'a'."}),
    "polite": ("/pəˈlaɪt/", ["politer", "politest"], "Nói lời cảm ơn là phép lịch sự.", ["be polite to", "polite request", "polite manner"], {"mistake": "He is polite with customers.", "correction": "He is polite to customers.", "explanation_vi": "Tính từ 'polite' đi với giới từ 'to' khi nói cư xử lịch sự với ai."}),
    "arrive": ("/əˈraɪv/", ["arrives", "arrived", "arriving"], "Xe buýt của chúng tôi sẽ đến lúc chín giờ.", ["arrive at the airport", "arrive in London", "arrive on time"], {"mistake": "We arrived to Hanoi at noon.", "correction": "We arrived in Hanoi at noon.", "explanation_vi": "Dùng 'arrive in' cho thành phố/quốc gia và 'arrive at' cho địa điểm nhỏ, không dùng 'arrive to'."}),
    "borrow": ("/ˈbɒr.əʊ/", ["borrows", "borrowed", "borrowing"], "Tôi có thể mượn từ điển của bạn không?", ["borrow money", "borrow a book", "borrow from a library"], {"mistake": "Can you borrow me your pen?", "correction": "Can you lend me your pen?", "explanation_vi": "'borrow' là đi mượn, còn cho người khác mượn phải dùng 'lend'."}),
    "decide": ("/dɪˈsaɪd/", ["decides", "decided", "deciding"], "Chúng tôi đã quyết định đi bộ về nhà.", ["decide to do", "decide on", "hard to decide"], {"mistake": "They decided staying at home.", "correction": "They decided to stay at home.", "explanation_vi": "'decide' đi với 'to V', không dùng V-ing."}),
    "accident": ("/ˈæk.sɪ.dənt/", ["accidents"], "Anh ấy bị thương trong một vụ tai nạn xe hơi.", ["car accident", "by accident", "prevent an accident"], {"mistake": "I dropped the cup with accident.", "correction": "I dropped the cup by accident.", "explanation_vi": "Thành ngữ đúng là 'by accident' (vô tình), không dùng 'with'."}),
    "adventure": ("/ədˈven.tʃər/", ["adventures"], "Chuyến cắm trại của chúng tôi đã trở thành một cuộc phiêu lưu thú vị.", ["exciting adventure", "sense of adventure", "go on an adventure"], {"mistake": "They went to an adventure.", "correction": "They went on an adventure.", "explanation_vi": "Cụm cố định là 'go on an adventure'."}),
    "invitation": ("/ˌɪn.vɪˈteɪ.ʃən/", ["invitations"], "Cảm ơn vì lời mời dự tiệc.", ["wedding invitation", "accept an invitation", "send an invitation"], {"mistake": "I received an invite letter.", "correction": "I received an invitation.", "explanation_vi": "Danh từ chuẩn là 'invitation', không dùng động từ 'invite' như danh từ trang trọng."}),
    "market": ("/ˈmɑː.kɪt/", ["markets"], "Chúng tôi đã mua rau ở chợ địa phương.", ["local market", "supermarket", "street market"], {"mistake": "She buys fruit at market.", "correction": "She buys fruit at the market.", "explanation_vi": "Danh từ đếm được số ít 'market' cần mạo từ 'the' hoặc 'a'."}),
    "advertisement": ("/ədˈvɜː.tɪs.mənt/", ["advertisements"], "Tôi đã thấy một bài quảng cáo cho quán cà phê mới.", ["online advertisement", "job advertisement", "place an advertisement"], {"mistake": "There are many advertisement on TV.", "correction": "There are many advertisements on TV.", "explanation_vi": "Sau 'many' phải dùng danh từ đếm được số nhiều."}),
    "neighbour": ("/ˈneɪ.bər/", ["neighbours"], "Người hàng xóm đã giúp chúng tôi chuyển chiếc bàn.", ["next-door neighbour", "friendly neighbour", "meet the neighbours"], {"mistake": "My neighbour live next door.", "correction": "My neighbour lives next door.", "explanation_vi": "Chủ ngữ số ít cần động từ thêm '-s'."}),
    "perhaps": ("/pəˈhæps/", [], "Có lẽ chúng ta có thể gặp nhau sau bữa trưa.", ["perhaps later", "perhaps it will rain", "perhaps you could"], {"mistake": "Perhaps that he is busy.", "correction": "Perhaps he is busy.", "explanation_vi": "Không dùng 'that' sau 'perhaps'."}),
    "prepare": ("/prɪˈpeər/", ["prepares", "prepared", "preparing"], "Cô ấy đang chuẩn bị đồ ăn cho chuyến đi.", ["prepare for an exam", "prepare dinner", "well prepared"], {"mistake": "We are preparing the test.", "correction": "We are preparing for the test.", "explanation_vi": "Khi nói chuẩn bị cho một sự kiện/kỳ thi dùng 'prepare for'."}),
    "return": ("/rɪˈtɜːn/", ["returns", "returned", "returning"], "Họ đã trở về nhà trước khi trời tối.", ["return home", "return a book", "return to work"], {"mistake": "He returned back to his hometown.", "correction": "He returned to his hometown.", "explanation_vi": "'return' đã mang nghĩa quay lại, không thêm 'back' gây thừa từ."}),
    "suddenly": ("/ˈsʌd.ən.li/", [], "Đèn đột nhiên tắt phụt.", ["stop suddenly", "all of a sudden", "change suddenly"], {"mistake": "The car stopped sudden.", "correction": "The car stopped suddenly.", "explanation_vi": "Cần trạng từ 'suddenly' để bổ nghĩa cho động từ 'stopped'."}),
    "airport": ("/ˈeə.pɔːt/", ["airports"], "Chúng tôi đến sân bay hai tiếng trước giờ bay.", ["international airport", "airport terminal", "arrive at the airport"], {"mistake": "Meet me in the airport gate.", "correction": "Meet me at the airport gate.", "explanation_vi": "Dùng giới từ 'at' cho điểm hẹn tại sân bay."}),
    "afraid": ("/əˈfreɪd/", [], "Cậu bé sợ chó.", ["be afraid of", "I'm afraid not", "afraid to ask"], {"mistake": "She is afraid about spiders.", "correction": "She is afraid of spiders.", "explanation_vi": "Tính từ 'afraid' đi với giới từ 'of', không dùng 'about'."}),
    "careful": ("/ˈkeə.fəl/", [], "Hãy cẩn thận khi bạn băng qua đường.", ["be careful", "careful driver", "careful with"], {"mistake": "Please drive careful.", "correction": "Please drive carefully.", "explanation_vi": "Bổ nghĩa cho động từ 'drive' cần trạng từ 'carefully'."}),
    "comfortable": ("/ˈkʌm.fə.tə.bəl/", [], "Đôi giày này nhẹ và thoải mái.", ["feel comfortable", "comfortable chair", "make yourself comfortable"], {"mistake": "I am comfort in this sofa.", "correction": "I feel comfortable on this sofa.", "explanation_vi": "Cần tính từ 'comfortable' thay vì danh từ 'comfort'."}),
    "crowded": ("/ˈkraʊ.dɪd/", [], "Nhà ga sáng nay rất đông đúc.", ["crowded street", "get crowded", "crowded with people"], {"mistake": "The bus is very crowd.", "correction": "The bus is very crowded.", "explanation_vi": "Cần tính từ 'crowded' sau động từ to be."}),
    "almost": ("/ˈɔːl.məʊst/", [], "Chiếc xe buýt gần như trống không.", ["almost everyone", "almost finished", "almost every day"], {"mistake": "Almost of students passed.", "correction": "Almost all students passed.", "explanation_vi": "Không dùng 'almost of'; phải nói 'almost all' hoặc 'most of'."}),
    "friendly": ("/ˈfrend.li/", ["friendlier", "friendliest"], "Nhân viên khách sạn rất thân thiện.", ["friendly smile", "be friendly to", "user-friendly"], {"mistake": "She spoke to me friendly.", "correction": "She spoke to me in a friendly way.", "explanation_vi": "'friendly' là tính từ dù kết thúc bằng '-ly', không dùng trực tiếp làm trạng từ."}),
    "healthy": ("/ˈhel.θi/", ["healthier", "healthiest"], "Đi bộ là một thói quen lành mạnh hằng ngày.", ["healthy diet", "stay healthy", "healthy lifestyle"], {"mistake": "Eating vegetables keeps you health.", "correction": "Eating vegetables keeps you healthy.", "explanation_vi": "Sau 'keep + tân ngữ' cần tính từ 'healthy'."}),
    "quickly": ("/ˈkwɪk.li/", [], "Vui lòng ăn sáng nhanh lên.", ["walk quickly", "respond quickly", "as quickly as possible"], {"mistake": "He ran quick to catch the bus.", "correction": "He ran quickly to catch the bus.", "explanation_vi": "Trong văn viết chuẩn, bổ nghĩa cho động từ 'ran' dùng trạng từ 'quickly'."}),
    "already": ("/ɔːlˈred.i/", [], "Tôi đã làm xong bài tập về nhà rồi.", ["already finished", "have already seen", "already know"], {"mistake": "Did you finish it already? No, I didn't already.", "correction": "No, I haven't finished it yet.", "explanation_vi": "Trong câu phủ định dùng 'yet' ở cuối câu thay cho 'already'."}),
    "during": ("/ˈdʒʊə.rɪŋ/", [], "Không ai nói chuyện trong suốt bộ phim.", ["during the meeting", "during summer", "during the day"], {"mistake": "During I was sleeping, the phone rang.", "correction": "While I was sleeping, the phone rang.", "explanation_vi": "'during' đi với danh từ, không đi trực tiếp với mệnh đề chủ-vị."}),
    "without": ("/wɪˈðaʊt/", [], "Anh ấy rời đi mà không mang theo ô.", ["without doubt", "without help", "do without"], {"mistake": "He left without say goodbye.", "correction": "He left without saying goodbye.", "explanation_vi": "Sau giới từ 'without', động từ phải ở dạng V-ing."}),
    "receive": ("/rɪˈsiːv/", ["receives", "received", "receiving"], "Tôi đã nhận được một email từ giáo viên của mình.", ["receive a gift", "receive an email", "receive support"], {"mistake": "I recieved your letter.", "correction": "I received your letter.", "explanation_vi": "Chú ý chính tả: 'ei' sau chữ 'c' ('receive', không phải 'recieve')."}),
    "explain": ("/ɪkˈspleɪn/", ["explains", "explained", "explaining"], "Bạn có thể giải thích từ này cho tôi không?", ["explain clearly", "explain to someone", "explain the reason"], {"mistake": "Please explain me this rule.", "correction": "Please explain this rule to me.", "explanation_vi": "Cấu trúc đúng là 'explain something to someone', không nói 'explain someone something'."}),
    "promise": ("/ˈprɒm.ɪs/", ["promises", "promised", "promising"], "Tôi hứa sẽ trả lại quyển sách vào ngày mai.", ["make a promise", "keep a promise", "promise to do"], {"mistake": "I promise returning early.", "correction": "I promise to return early.", "explanation_vi": "'promise' đi với 'to V', không dùng V-ing."}),

    # === B1 (30) ===
    "opportunity": ("/ˌɒp.əˈtʃuː.nə.ti/", ["opportunities"], "Kỳ thực tập là một cơ hội quý giá để học hỏi.", ["career opportunity", "miss an opportunity", "take the opportunity"], {"mistake": "I have an opportunity going abroad.", "correction": "I have an opportunity to go abroad.", "explanation_vi": "Danh từ 'opportunity' đi với 'to V' hoặc 'of + V-ing'."}),
    "convenient": ("/kənˈviː.ni.ənt/", [], "Đặt chỗ trực tuyến rất nhanh chóng và thuận tiện.", ["convenient time", "convenient location", "find it convenient"], {"mistake": "I am convenient to meet at 3 p.m.", "correction": "It is convenient for me to meet at 3 p.m.", "explanation_vi": "'convenient' không dùng với chủ ngữ chỉ người; dùng cấu trúc 'It is convenient for someone...'."}),
    "achieve": ("/əˈtʃiːv/", ["achieves", "achieved", "achieving"], "Cô ấy đã làm việc chăm chỉ để đạt được mục tiêu.", ["achieve a goal", "achieve success", "hard to achieve"], {"mistake": "He achieved to pass the test.", "correction": "He managed to pass the test.", "explanation_vi": "'achieve' đi với danh từ như 'success/goal', không đi trực tiếp với 'to V'."}),
    "achievement": ("/əˈtʃiːv.mənt/", ["achievements"], "Hoàn thành khóa học là một thành tích tuyệt vời.", ["great achievement", "sense of achievement", "academic achievement"], {"mistake": "This is a big achieve for me.", "correction": "This is a big achievement for me.", "explanation_vi": "Sau mạo từ 'a' và tính từ 'big' cần danh từ 'achievement'."}),
    "behaviour": ("/bɪˈheɪ.vjər/", ["behaviours"], "Cách cư xử điềm tĩnh của anh ấy đã giúp cả nhóm.", ["good behaviour", "social behaviour", "change one's behaviour"], {"mistake": "His behaviours were rude.", "correction": "His behaviour was rude.", "explanation_vi": "'behaviour' thường là danh từ không đếm được trong tiếng Anh phổ thông."}),
    "challenge": ("/ˈtʃæl.ɪndʒ/", ["challenges"], "Học cách thuyết trình tự tin là một thử thách.", ["face a challenge", "big challenge", "accept a challenge"], {"mistake": "It was a challenge for learn coding.", "correction": "It was a challenge to learn coding.", "explanation_vi": "Dùng 'a challenge to V' hoặc 'a challenge for someone to V'."}),
    "communication": ("/kəˌmjuː.nɪˈkeɪ.ʃən/", ["communications"], "Sự giao tiếp tốt giữa giáo viên và phụ huynh rất quan trọng.", ["communication skills", "effective communication", "lack of communication"], {"mistake": "Good communications is key.", "correction": "Good communication is key.", "explanation_vi": "Khi chỉ quá trình giao tiếp nói chung, 'communication' là danh từ không đếm được."}),
    "confident": ("/ˈkɒn.fɪ.dənt/", [], "Cô ấy cảm thấy tự tin trước buổi thuyết trình.", ["feel confident", "confident about", "self-confident"], {"mistake": "He is confident to his answer.", "correction": "He is confident about his answer.", "explanation_vi": "Dùng 'confident about/of' hoặc 'confident that...', không dùng 'to'."}),
    "decision": ("/dɪˈsɪʒ.ən/", ["decisions"], "Chuyển ra nước ngoài là một quyết định khó khăn.", ["make a decision", "difficult decision", "final decision"], {"mistake": "We need to do a decision soon.", "correction": "We need to make a decision soon.", "explanation_vi": "Collocation chuẩn là 'make a decision', không dùng 'do'."}),
    "experience": ("/ɪkˈspɪə.ri.əns/", ["experiences"], "Cô ấy có kinh nghiệm trong lĩnh vực chăm sóc khách hàng.", ["work experience", "gain experience", "personal experience"], {"mistake": "He has many experiences in teaching.", "correction": "He has a lot of experience in teaching.", "explanation_vi": "Khi nói kinh nghiệm làm việc nói chung, 'experience' không đếm được."}),
    "goal": ("/ɡəʊl/", ["goals"], "Mục tiêu chính của tôi là nói trôi chảy hơn.", ["set a goal", "achieve a goal", "long-term goal"], {"mistake": "My goal is speak fluently.", "correction": "My goal is to speak fluently.", "explanation_vi": "Sau 'goal is' dùng động từ nguyên mẫu có 'to'."}),
    "habit": ("/ˈhæb.ɪt/", ["habits"], "Đọc sách mỗi ngày là một thói quen hữu ích.", ["daily habit", "bad habit", "form a habit"], {"mistake": "He has a habit to drink coffee.", "correction": "He has a habit of drinking coffee.", "explanation_vi": "Cụm chuẩn là 'have a habit of + V-ing'."}),
    "knowledge": ("/ˈnɒl.ɪdʒ/", [], "Khóa học đã mở rộng kiến thức lịch sử của tôi.", ["general knowledge", "gain knowledge", "deep knowledge"], {"mistake": "She has many knowledges about IT.", "correction": "She has a lot of knowledge about IT.", "explanation_vi": "'knowledge' là danh từ không đếm được, không có dạng số nhiều 'knowledges'."}),
    "opinion": ("/əˈpɪn.jən/", ["opinions"], "Theo ý kiến của tôi, giao thông công cộng nên rẻ hơn.", ["in my opinion", "public opinion", "express an opinion"], {"mistake": "According to my opinion, it works.", "correction": "In my opinion, it works.", "explanation_vi": "Dùng 'In my opinion', không kết hợp 'According to my opinion'."}),
    "relationship": ("/rɪˈleɪ.ʃən.ʃɪp/", ["relationships"], "Sự tin tưởng rất quan trọng trong mọi mối quan hệ.", ["close relationship", "build a relationship", "working relationship"], {"mistake": "I have a good relationship to him.", "correction": "I have a good relationship with him.", "explanation_vi": "Dùng giới từ 'with': 'relationship with someone'."}),
    "solution": ("/səˈluː.ʃən/", ["solutions"], "Chúng ta cần một giải pháp thực tế cho vấn đề giao thông.", ["find a solution", "practical solution", "solution to a problem"], {"mistake": "What is the solution of this issue?", "correction": "What is the solution to this issue?", "explanation_vi": "Danh từ 'solution' đi với giới từ 'to'."}),
    "advantage": ("/ədˈvɑːn.tɪdʒ/", ["advantages"], "Nói được hai ngôn ngữ là một lợi thế rõ ràng.", ["take advantage of", "clear advantage", "have an advantage"], {"mistake": "This gives us an advantage than them.", "correction": "This gives us an advantage over them.", "explanation_vi": "Dùng 'advantage over someone/something' khi so sánh lợi thế."}),
    "application": ("/ˌæp.lɪˈkeɪ.ʃən/", ["applications"], "Cô ấy đã gửi đơn xin việc ngày hôm qua.", ["job application", "mobile application", "fill in an application"], {"mistake": "I sent my apply yesterday.", "correction": "I sent my application yesterday.", "explanation_vi": "Danh từ chỉ đơn xin việc/ứng dụng là 'application', không dùng 'apply'."}),
    "responsible": ("/rɪˈspɒn.sɪ.bəl/", [], "Cô ấy chịu trách nhiệm đào tạo nhân viên mới.", ["be responsible for", "socially responsible", "responsible person"], {"mistake": "Who is responsible to this task?", "correction": "Who is responsible for this task?", "explanation_vi": "Cụm đúng là 'be responsible for + N/V-ing'."}),
    "independent": ("/ˌɪn.dɪˈpen.dənt/", [], "Đại học đã dạy anh ấy trở nên tự lập hơn.", ["financially independent", "independent study", "become independent"], {"mistake": "She is independent with her parents.", "correction": "She is independent of her parents.", "explanation_vi": "Tính từ 'independent' đi với giới từ 'of' (hoặc 'from')."}),
    "likely": ("/ˈlaɪk.li/", ["likelier", "likeliest"], "Giá cả có khả năng sẽ tăng vào năm tới.", ["be likely to", "most likely", "likely outcome"], {"mistake": "It is likely that rains tonight.", "correction": "It is likely to rain tonight.", "explanation_vi": "Nếu dùng 'that' cần đủ chủ ngữ ('that it will rain'), hoặc dùng 'is likely to V'."}),
    "realise": ("/ˈrɪə.laɪz/", ["realises", "realised", "realising"], "Tôi nhận ra mình đã lên nhầm xe buýt.", ["suddenly realise", "realise a mistake", "realise a dream"], {"mistake": "I didn't realise about the delay.", "correction": "I didn't realise there was a delay.", "explanation_vi": "'realise' là ngoại động từ, đi trực tiếp với tân ngữ hoặc mệnh đề 'that', không dùng 'about'."}),
    "recommend": ("/ˌrek.əˈmend/", ["recommends", "recommended", "recommending"], "Tôi khuyên bạn nên ghé thăm bảo tàng sớm.", ["strongly recommend", "recommend visiting", "recommend to someone"], {"mistake": "I recommend you to visit Hue.", "correction": "I recommend visiting Hue.", "explanation_vi": "'recommend' dùng với 'V-ing' hoặc 'recommend that someone (should) V', không dùng 'recommend someone to V'."}),
    "avoid": ("/əˈvɔɪd/", ["avoids", "avoided", "avoiding"], "Hãy cố gắng tránh trung tâm thành phố vào giờ cao điểm.", ["avoid mistakes", "avoid traffic", "hard to avoid"], {"mistake": "Try to avoid to make errors.", "correction": "Try to avoid making errors.", "explanation_vi": "Sau 'avoid' luôn dùng V-ing, không dùng 'to V'."}),
    "compare": ("/kəmˈpeər/", ["compares", "compared", "comparing"], "Chúng tôi đã so sánh giá cả trước khi mua.", ["compare prices", "compare with", "compared to"], {"mistake": "Compare with last year, sales rose.", "correction": "Compared with last year, sales rose.", "explanation_vi": "Mệnh đề rút gọn bị động đầu câu phải dùng phân từ hai 'Compared with/to'."}),
    "consider": ("/kənˈsɪd.ər/", ["considers", "considered", "considering"], "Bạn nên cân nhắc tất cả các lựa chọn.", ["consider carefully", "consider doing", "widely considered"], {"mistake": "We are considering to move.", "correction": "We are considering moving.", "explanation_vi": "Sau 'consider' dùng V-ing, không dùng 'to V'."}),
    "afford": ("/əˈfɔːd/", ["affords", "afforded", "affording"], "Chúng tôi không đủ khả năng mua một chiếc ô tô mới.", ["can afford", "afford to buy", "cannot afford"], {"mistake": "I can't afford buying a house.", "correction": "I can't afford to buy a house.", "explanation_vi": "'afford' đi với 'to V', không dùng V-ing."}),
    "develop": ("/dɪˈvel.əp/", ["develops", "developed", "developing"], "Khóa học đã giúp cô ấy phát triển các kỹ năng của mình.", ["develop skills", "develop software", "rapidly develop"], {"mistake": "Vietnam is a develop country.", "correction": "Vietnam is a developing country.", "explanation_vi": "Cần phân từ làm tính từ ('developing' hoặc 'developed'), không dùng động từ nguyên thể 'develop'."}),
    "manage": ("/ˈmæn.ɪdʒ/", ["manages", "managed", "managing"], "Chúng tôi đã xoay xở hoàn thành công việc đúng hạn.", ["manage to do", "manage a team", "manage time"], {"mistake": "She managed finishing on time.", "correction": "She managed to finish on time.", "explanation_vi": "Khi mang nghĩa xoay xở làm được việc gì, 'manage' đi với 'to V'."}),
    "announce": ("/əˈnaʊns/", ["announces", "announced", "announcing"], "Họ đã công bố kết quả vào ngày hôm qua.", ["announce results", "officially announce", "announce a plan"], {"mistake": "They announced us the news.", "correction": "They announced the news to us.", "explanation_vi": "Dùng 'announce something to someone', không dùng 'announce someone something'."}),

    # === B2 (30) ===
    "significant": ("/sɪɡˈnɪf.ɪ.kənt/", [], "Chính sách này đã dẫn đến việc giảm đáng kể lượng rác thải.", ["significant impact", "significant increase", "statistically significant"], {"mistake": "The change was significance.", "correction": "The change was significant.", "explanation_vi": "Cần tính từ 'significant' thay vì danh từ 'significance'."}),
    "beneficial": ("/ˌben.ɪˈfɪʃ.əl/", [], "Tập thể dục đều đặn rất có lợi cho sức khỏe của bạn.", ["beneficial to health", "mutually beneficial", "prove beneficial"], {"mistake": "Sleep is beneficial for concentrate.", "correction": "Sleep is beneficial to concentration.", "explanation_vi": "'beneficial' đi với giới từ 'to' + danh từ/V-ing."}),
    "acknowledge": ("/əkˈnɒl.ɪdʒ/", ["acknowledges", "acknowledged", "acknowledging"], "Báo cáo thừa nhận một số điểm yếu trong kế hoạch.", ["acknowledge a mistake", "widely acknowledged", "acknowledge receipt"], {"mistake": "He acknowledged to make an error.", "correction": "He acknowledged making an error.", "explanation_vi": "'acknowledge' đi với V-ing hoặc mệnh đề 'that'."}),
    "assumption": ("/əˈsʌmp.ʃən/", ["assumptions"], "Dự báo của họ dựa trên một giả định sai lầm.", ["false assumption", "make an assumption", "based on the assumption"], {"mistake": "Don't do assumptions quickly.", "correction": "Don't make assumptions quickly.", "explanation_vi": "Collocation chuẩn là 'make an assumption', không dùng 'do'."}),
    "consequence": ("/ˈkɒn.sɪ.kwəns/", ["consequences"], "Một hệ quả của sự chậm trễ là chi phí tăng cao hơn.", ["serious consequence", "as a consequence", "face the consequences"], {"mistake": "In consequence, costs rose.", "correction": "As a consequence, costs rose.", "explanation_vi": "Cụm nối chuẩn là 'as a consequence' hoặc 'in consequence of + N'."}),
    "controversy": ("/ˈkɒn.trə.vɜː.si/", ["controversies"], "Đề xuất này đã gây ra cuộc tranh cãi đáng kể.", ["cause controversy", "spark controversy", "public controversy"], {"mistake": "The law made a controversy.", "correction": "The law caused controversy.", "explanation_vi": "Dùng động từ 'cause/spark controversy', không dùng 'make'."}),
    "criterion": ("/kraɪˈtɪə.ri.ən/", ["criteria"], "Chi phí chỉ là một tiêu chí để chọn nhà cung cấp.", ["key criterion", "meet the criteria", "selection criterion"], {"mistake": "There are three criterions.", "correction": "There are three criteria.", "explanation_vi": "Số nhiều của 'criterion' là 'criteria', không thêm '-s'."}),
    "decline": ("/dɪˈklaɪn/", ["declines", "declined", "declining"], "Khu vực này đã chứng kiến sự suy giảm về du lịch.", ["sharp decline", "in decline", "decline in tourism"], {"mistake": "There was a decline of visitors.", "correction": "There was a decline in visitors.", "explanation_vi": "Danh từ 'decline' thường đi với giới từ 'in' ('a decline in...')."}),
    "emphasis": ("/ˈem.fə.sɪs/", ["emphases"], "Khóa học đặt trọng tâm vào giao tiếp thực tế.", ["place emphasis on", "put emphasis on", "special emphasis"], {"mistake": "They put emphasis in grammar.", "correction": "They put emphasis on grammar.", "explanation_vi": "Cụm đúng là 'put/place emphasis on something'."}),
    "evidence": ("/ˈev.ɪ.dəns/", [], "Có bằng chứng rõ ràng cho thấy tập thể dục giúp ngủ ngon hơn.", ["strong evidence", "scientific evidence", "provide evidence"], {"mistake": "There are many evidences.", "correction": "There is strong evidence.", "explanation_vi": "'evidence' là danh từ không đếm được, không thêm '-s'."}),
    "factor": ("/ˈfæk.tər/", ["factors"], "Giá cả là một yếu tố quan trọng trong quyết định của chúng tôi.", ["key factor", "contributing factor", "major factor"], {"mistake": "Cost is an important factor of success.", "correction": "Cost is an important factor in success.", "explanation_vi": "'factor' đi với giới từ 'in' ('a factor in...')."}),
    "impact": ("/ˈɪm.pækt/", ["impacts"], "Làm việc từ xa đã tạo ra tác động đến các khu trung tâm thành phố.", ["have an impact on", "environmental impact", "major impact"], {"mistake": "It has a huge impact to sales.", "correction": "It has a huge impact on sales.", "explanation_vi": "Danh từ 'impact' đi với giới từ 'on' hoặc 'upon', không dùng 'to'."}),
    "crucial": ("/ˈkruː.ʃəl/", [], "Dữ liệu chính xác rất thiết yếu đối với thành công của dự án.", ["crucial role", "crucial to", "crucial step"], {"mistake": "This is very crucial.", "correction": "This is crucial.", "explanation_vi": "'crucial' là tính từ cực cấp; tránh lạm dụng 'very', có thể dùng 'absolutely crucial'."}),
    "perspective": ("/pəˈspek.tɪv/", ["perspectives"], "Bộ phim tài liệu trình bày xung đột từ cả hai góc nhìn.", ["from a perspective", "global perspective", "gain perspective"], {"mistake": "In my perspective, it's fair.", "correction": "From my perspective, it's fair.", "explanation_vi": "Giới từ chuẩn là 'from a/my perspective', không dùng 'in'."}),
    "policy": ("/ˈpɒl.ə.si/", ["policies"], "Công ty đã giới thiệu một chính sách làm việc linh hoạt.", ["company policy", "public policy", "adopt a policy"], {"mistake": "The police of the firm changed.", "correction": "The policy of the firm changed.", "explanation_vi": "Tránh nhầm 'policy' (chính sách) với 'police' (cảnh sát)."}),
    "principle": ("/ˈprɪn.sɪ.pəl/", ["principles"], "Công bằng là một nguyên tắc cốt lõi của chương trình.", ["guiding principle", "in principle", "on principle"], {"mistake": "He is the school principle.", "correction": "He is the school principal.", "explanation_vi": "'principle' là nguyên tắc, còn hiệu trưởng/chính yếu là 'principal'."}),
    "relevant": ("/ˈrel.ə.vənt/", [], "Vui lòng chỉ đưa vào những thông tin liên quan trong câu trả lời.", ["relevant information", "directly relevant to", "stay relevant"], {"mistake": "This point is relevant with the topic.", "correction": "This point is relevant to the topic.", "explanation_vi": "Tính từ 'relevant' đi với giới từ 'to'."}),
    "adequate": ("/ˈæd.ɪ.kwət/", [], "Căn phòng cung cấp không gian phù hợp cho cuộc họp.", ["adequate space", "adequate funding", "more than adequate"], {"mistake": "The supply is adequate with our needs.", "correction": "The supply is adequate for our needs.", "explanation_vi": "'adequate' đi với giới từ 'for' (hoặc 'to')."}),
    "substantial": ("/səbˈstæn.ʃəl/", [], "Dự án đòi hỏi một khoản đầu tư đáng kể.", ["substantial amount", "substantial progress", "substantial evidence"], {"mistake": "They made substantials gains.", "correction": "They made substantial gains.", "explanation_vi": "Tính từ không chia số nhiều."}),
    "tendency": ("/ˈten.dən.si/", ["tendencies"], "Anh ấy có xu hướng né tránh các cuộc trò chuyện khó khăn.", ["have a tendency to", "growing tendency", "natural tendency"], {"mistake": "He has a tendency of arriving late.", "correction": "He has a tendency to arrive late.", "explanation_vi": "'have a tendency to V' phổ biến hơn 'of V-ing'."}),
    "assess": ("/əˈses/", ["assesses", "assessed", "assessing"], "Hội đồng sẽ đánh giá kỹ lưỡng từng hồ sơ.", ["assess the risk", "assess quality", "carefully assess"], {"mistake": "We need to access the impact.", "correction": "We need to assess the impact.", "explanation_vi": "Tránh nhầm 'assess' (đánh giá) với 'access' (truy cập)."}),
    "clarify": ("/ˈklær.ɪ.faɪ/", ["clarifies", "clarified", "clarifying"], "Bạn có thể làm rõ đoạn cuối có nghĩa là gì không?", ["clarify a point", "clarify the situation", "ask to clarify"], {"mistake": "Let me clarify about my idea.", "correction": "Let me clarify my idea.", "explanation_vi": "'clarify' là ngoại động từ, đi trực tiếp với tân ngữ."}),
    "contribute": ("/kənˈtrɪb.juːt/", ["contributes", "contributed", "contributing"], "Mọi người đều đóng góp ý kiến cho buổi thảo luận.", ["contribute to", "contribute ideas", "significantly contribute"], {"mistake": "Exercise contributes for good health.", "correction": "Exercise contributes to good health.", "explanation_vi": "'contribute' đi với giới từ 'to' + danh từ/V-ing."}),
    "demonstrate": ("/ˈdem.ən.streɪt/", ["demonstrates", "demonstrated", "demonstrating"], "Thí nghiệm minh họa tác động của nhiệt lên kim loại.", ["clearly demonstrate", "demonstrate how", "demonstrate skills"], {"mistake": "The chart demonstrates about growth.", "correction": "The chart demonstrates growth.", "explanation_vi": "'demonstrate' không cần giới từ 'about'."}),
    "distinguish": ("/dɪˈstɪŋ.ɡwɪʃ/", ["distinguishes", "distinguished", "distinguishing"], "Rất khó để phân biệt giữa sự thật và ý kiến cá nhân.", ["distinguish between", "distinguish A from B", "clearly distinguish"], {"mistake": "Distinguish fact with fiction.", "correction": "Distinguish fact from fiction.", "explanation_vi": "Dùng 'distinguish A from B' hoặc 'distinguish between A and B'."}),
    "establish": ("/ɪˈstæb.lɪʃ/", ["establishes", "established", "establishing"], "Trường đại học đã thành lập một trung tâm nghiên cứu mới.", ["establish a company", "well established", "establish rules"], {"mistake": "They established up a new lab.", "correction": "They established a new lab.", "explanation_vi": "Không thêm 'up' sau 'establish' (chỉ dùng 'set up')."}),
    "maintain": ("/meɪnˈteɪn/", ["maintains", "maintained", "maintaining"], "Rất khó để duy trì động lực trong một dự án dài.", ["maintain motivation", "maintain quality", "maintain contact"], {"mistake": "We must maintain up standards.", "correction": "We must maintain standards.", "explanation_vi": "'maintain' là ngoại động từ trực tiếp, không dùng kèm 'up'."}),
    "negotiate": ("/nɪˈɡəʊ.ʃi.eɪt/", ["negotiates", "negotiated", "negotiating"], "Hai bên đã đàm phán một hợp đồng mới.", ["negotiate a contract", "negotiate with", "negotiate terms"], {"mistake": "They negotiated about a deal.", "correction": "They negotiated a deal.", "explanation_vi": "Khi nói đàm phán hợp đồng/thỏa thuận, dùng 'negotiate + danh từ' trực tiếp."}),
    "overcome": ("/ˌəʊ.vəˈkʌm/", ["overcomes", "overcame", "overcome", "overcoming"], "Cô ấy đã vượt qua nỗi sợ nói trước đám đông.", ["overcome fear", "overcome obstacles", "overcome difficulties"], {"mistake": "He overcomed his shyness.", "correction": "He overcame his shyness.", "explanation_vi": "Quá khứ đơn bất quy tắc của 'overcome' là 'overcame'."}),
    "justify": ("/ˈdʒʌs.tɪ.faɪ/", ["justifies", "justified", "justifying"], "Bạn phải chứng minh kết luận của mình bằng bằng chứng.", ["justify a decision", "hard to justify", "justify with evidence"], {"mistake": "How can you justify for this cost?", "correction": "How can you justify this cost?", "explanation_vi": "'justify' đi trực tiếp với tân ngữ, không dùng 'for'."}),

    # === C1 (30) ===
    "comprehensive": ("/ˌkɒm.prɪˈhen.sɪv/", [], "Bản đánh giá cung cấp một cái nhìn toàn diện về các bằng chứng.", ["comprehensive review", "comprehensive guide", "comprehensive coverage"], {"mistake": "The guide is very comprehensible.", "correction": "The guide is very comprehensive.", "explanation_vi": "'comprehensive' nghĩa là toàn diện, còn 'comprehensible' nghĩa là dễ hiểu."}),
    "articulate": ("/ɑːˈtɪk.jə.lət/", [], "Cô ấy là người ủng hộ cải cách giáo dục với khả năng diễn đạt rõ ràng.", ["articulate speaker", "highly articulate", "articulate ideas"], {"mistake": "He is articulate in speaking.", "correction": "He is an articulate speaker.", "explanation_vi": "Dùng trực tiếp 'an articulate speaker' hoặc động từ 'articulate ideas'."}),
    "corruption": ("/kəˈrʌp.ʃən/", [], "Cuộc điều tra đã phanh phui nạn tham nhũng lan rộng.", ["widespread corruption", "fight corruption", "political corruption"], {"mistake": "Corruptions harm the economy.", "correction": "Corruption harms the economy.", "explanation_vi": "'corruption' là danh từ không đếm được."}),
    "counterpart": ("/ˈkaʊn.tə.pɑːt/", ["counterparts"], "Bộ trưởng đã gặp gỡ các người đồng cấp châu Âu của mình.", ["foreign counterpart", "senior counterpart", "meet one's counterpart"], {"mistake": "She met her Europe counterpart.", "correction": "She met her European counterpart.", "explanation_vi": "Cần tính từ 'European' trước danh từ 'counterpart'."}),
    "constraint": ("/kənˈstreɪnt/", ["constraints"], "Nguồn vốn hạn chế là một ràng buộc lớn đối với nghiên cứu.", ["budget constraint", "time constraint", "impose constraints"], {"mistake": "We work under tight constrain.", "correction": "We work under tight constraints.", "explanation_vi": "Danh từ là 'constraint' (thường dùng số nhiều 'constraints'), không dùng động từ 'constrain'."}),
    "comparable": ("/ˈkɒm.pər.ə.bəl/", [], "Hai nghiên cứu đã cho ra những kết quả có thể so sánh được.", ["comparable results", "broadly comparable", "comparable to"], {"mistake": "The price is comparable with gold.", "correction": "The price is comparable to gold.", "explanation_vi": "Khi so sánh tương đương dùng 'comparable to'."}),
    "implication": ("/ˌɪm.plɪˈkeɪ.ʃən/", ["implications"], "Phát hiện này có những tác động quan trọng đối với sức khỏe cộng đồng.", ["have implications for", "practical implication", "policy implication"], {"mistake": "This has implications to privacy.", "correction": "This has implications for privacy.", "explanation_vi": "Cụm chuẩn là 'have implications for something'."}),
    "innovation": ("/ˌɪn.əˈveɪ.ʃən/", ["innovations"], "Thiết kế pin mới là một bước đột phá lớn.", ["technological innovation", "drive innovation", "major innovation"], {"mistake": "Innovation is depend on research.", "correction": "Innovation depends on research.", "explanation_vi": "'depend' là động từ thường, không dùng 'is depend'."}),
    "insight": ("/ˈɪn.saɪt/", ["insights"], "Các cuộc phỏng vấn mang lại sự thấu hiểu về hành vi người tiêu dùng.", ["offer insight into", "valuable insight", "deep insight"], {"mistake": "This gives insight about user habits.", "correction": "This gives insight into user habits.", "explanation_vi": "Danh từ 'insight' đi với giới từ 'into'."}),
    "integrity": ("/ɪnˈteɡ.rə.ti/", [], "Sự chính trực trong khoa học đòi hỏi nhà nghiên cứu báo cáo mọi kết quả.", ["scientific integrity", "personal integrity", "data integrity"], {"mistake": "He is a man of high integrities.", "correction": "He is a man of integrity.", "explanation_vi": "'integrity' là danh từ không đếm được."}),
    "phenomenon": ("/fəˈnɒm.ɪ.nən/", ["phenomena"], "Di cư đô thị là một hiện tượng xã hội phức tạp.", ["social phenomenon", "natural phenomenon", "global phenomenon"], {"mistake": "These phenomenons are rare.", "correction": "These phenomena are rare.", "explanation_vi": "Số nhiều học thuật của 'phenomenon' là 'phenomena'."}),
    "prevalence": ("/ˈprev.əl.əns/", [], "Khảo sát đã đo lường mức độ phổ biến của quấy rối trực tuyến.", ["high prevalence", "prevalence of", "growing prevalence"], {"mistake": "The prevalent of flu increased.", "correction": "The prevalence of flu increased.", "explanation_vi": "Sau 'The' cần danh từ 'prevalence', không dùng tính từ 'prevalent'."}),
    "rationale": ("/ˌræʃ.əˈnɑːl/", ["rationales"], "Bộ trưởng đã giải thích cơ sở lý luận đằng sau cuộc cải cách.", ["rationale behind", "underlying rationale", "clear rationale"], {"mistake": "What is the rational for this rule?", "correction": "What is the rationale for this rule?", "explanation_vi": "Danh từ là 'rationale' (có chữ 'e' cuối), còn 'rational' là tính từ."}),
    "resilience": ("/rɪˈzɪl.i.əns/", [], "Cộng đồng đã thể hiện khả năng phục hồi đáng nể sau cơn bão.", ["show resilience", "emotional resilience", "build resilience"], {"mistake": "She showed strong resilient.", "correction": "She showed strong resilience.", "explanation_vi": "Sau tính từ 'strong' cần danh từ 'resilience'."}),
    "scrutiny": ("/ˈskruː.tɪ.ni/", [], "Các số liệu đã bị công chúng xem xét kỹ lưỡng.", ["under scrutiny", "public scrutiny", "close scrutiny"], {"mistake": "The plan came to scrutiny.", "correction": "The plan came under scrutiny.", "explanation_vi": "Thành ngữ chuẩn là 'come under scrutiny'."}),
    "synthesis": ("/ˈsɪn.θə.sɪs/", ["syntheses"], "Kết luận của cô ấy là sự tổng hợp của nhiều học thuyết cạnh tranh.", ["synthesis of", "chemical synthesis", "creative synthesis"], {"mistake": "Two syntheses was compared.", "correction": "Two syntheses were compared.", "explanation_vi": "Số nhiều 'syntheses' đi với động từ số nhiều 'were'."}),
    "viable": ("/ˈvaɪ.ə.bəl/", [], "Năng lượng mặt trời hiện là một lựa chọn khả thi cho ngôi làng.", ["viable option", "economically viable", "viable alternative"], {"mistake": "This plan is not viably.", "correction": "This plan is not viable.", "explanation_vi": "Sau động từ to be dùng tính từ 'viable'."}),
    "compelling": ("/kəmˈpel.ɪŋ/", [], "Tác giả đưa ra một lập luận thuyết phục cho việc cải cách.", ["compelling case", "compelling evidence", "compelling reason"], {"mistake": "The argument was compelled.", "correction": "The argument was compelling.", "explanation_vi": "Mô tả vật/lập luận có tính thuyết phục dùng 'compelling', không dùng 'compelled'."}),
    "allegation": ("/ˌæl.əˈɡeɪ.ʃən/", ["allegations"], "Công ty đã bác bỏ các cáo buộc về những khoản thanh toán bất hợp pháp.", ["deny allegations", "serious allegation", "face allegations"], {"mistake": "They refused the allegations.", "correction": "They denied the allegations.", "explanation_vi": "Collocation chuẩn là 'deny/reject allegations', không dùng 'refuse'."}),
    "nuanced": ("/ˈnjuː.ɑːnst/", [], "Bài viết mang đến một phân tích tinh tế về bất bình đẳng.", ["nuanced analysis", "nuanced view", "highly nuanced"], {"mistake": "His view is very nuance.", "correction": "His view is very nuanced.", "explanation_vi": "Tính từ là 'nuanced', còn 'nuance' là danh từ."}),
    "profound": ("/prəˈfaʊnd/", [], "Phát minh này đã có tác động sâu sắc đến đời sống hiện đại.", ["profound effect", "profound impact", "profound change"], {"mistake": "It had a profounding effect.", "correction": "It had a profound effect.", "explanation_vi": "Không có dạng 'profounding'; tính từ là 'profound'."}),
    "reluctant": ("/rɪˈlʌk.tənt/", [], "Cô ấy miễn cưỡng thảo luận vấn đề này trước công chúng.", ["be reluctant to", "seem reluctant", "reluctant agreement"], {"mistake": "He is reluctant for speaking.", "correction": "He is reluctant to speak.", "explanation_vi": "'reluctant' đi với 'to V', không dùng 'for V-ing'."}),
    "facilitate": ("/fəˈsɪl.ɪ.teɪt/", ["facilitates", "facilitated", "facilitating"], "Các công cụ số có thể tạo điều kiện cho hợp tác quốc tế.", ["facilitate learning", "facilitate collaboration", "facilitate access"], {"mistake": "This helps to facilitate for trade.", "correction": "This helps to facilitate trade.", "explanation_vi": "'facilitate' là ngoại động từ trực tiếp, không dùng 'for'."}),
    "formulate": ("/ˈfɔː.mjə.leɪt/", ["formulates", "formulated", "formulating"], "Nhóm đã xây dựng một chiến lược dựa trên các phát hiện.", ["formulate a strategy", "formulate a policy", "formulate a plan"], {"mistake": "We formulated out a plan.", "correction": "We formulated a plan.", "explanation_vi": "Không thêm 'out' sau 'formulate'."}),
    "enforce": ("/ɪnˈfɔːs/", ["enforces", "enforced", "enforcing"], "Nhà chức trách phải thi hành các quy định an toàn mới.", ["enforce regulations", "enforce the law", "strictly enforce"], {"mistake": "Police must reinforce the law.", "correction": "Police must enforce the law.", "explanation_vi": "Phân biệt 'enforce' (thi hành luật) và 'reinforce' (củng cố)."}),
    "mitigate": ("/ˈmɪt.ɪ.ɡeɪt/", ["mitigates", "mitigated", "mitigating"], "Hệ thống thoát nước mới có thể giảm nhẹ nguy cơ ngập lụt.", ["mitigate risk", "mitigate the impact", "mitigate climate change"], {"mistake": "We tried to mitigate with the harm.", "correction": "We tried to mitigate the harm.", "explanation_vi": "'mitigate' đi trực tiếp với danh từ."}),
    "reinforce": ("/ˌriː.ɪnˈfɔːs/", ["reinforces", "reinforced", "reinforcing"], "Các kết quả mới nhất củng cố kết luận trước đó của chúng tôi.", ["reinforce a view", "reinforce habits", "mutually reinforce"], {"mistake": "The study reinforces to this theory.", "correction": "The study reinforces this theory.", "explanation_vi": "'reinforce' đi trực tiếp với tân ngữ."}),
    "eligible": ("/ˈel.ɪ.dʒə.bəl/", [], "Chỉ cư dân trên 18 tuổi mới đủ điều kiện bỏ phiếu.", ["eligible to vote", "eligible for", "become eligible"], {"mistake": "Are you eligible to the grant?", "correction": "Are you eligible for the grant?", "explanation_vi": "Dùng 'eligible for + danh từ' và 'eligible to + V'."}),
    "undermine": ("/ˌʌn.dəˈmaɪn/", ["undermines", "undermined", "undermining"], "Các quy tắc thiếu nhất quán có thể làm suy yếu niềm tin của công chúng.", ["undermine trust", "undermine confidence", "seriously undermine"], {"mistake": "Rumours undermined at his authority.", "correction": "Rumours undermined his authority.", "explanation_vi": "'undermine' đi trực tiếp với tân ngữ."}),
    "advocate": ("/ˈæd.və.keɪt/", ["advocates", "advocated", "advocating"], "Nhiều chuyên gia ủng hộ việc đầu tư vào chăm sóc dự phòng.", ["advocate investing", "strongly advocate", "advocate for reform"], {"mistake": "Experts advocate to invest early.", "correction": "Experts advocate investing early.", "explanation_vi": "Động từ 'advocate' đi với V-ing hoặc danh từ (hoặc 'advocate for')."}),

    # === C2 (30) ===
    "ubiquitous": ("/juːˈbɪk.wɪ.təs/", [], "Hệ thống thanh toán số đã trở nên phổ biến khắp nơi ở các thành phố lớn.", ["become ubiquitous", "ubiquitous presence", "ubiquitous technology"], {"mistake": "Smartphones are ubiquitous everywhere.", "correction": "Smartphones are ubiquitous.", "explanation_vi": "'ubiquitous' đã mang nghĩa 'có mặt khắp nơi', không cần thêm 'everywhere'."}),
    "serendipity": ("/ˌser.ənˈdɪp.ə.ti/", [], "Bước đột phá một phần là kết quả của sự tình cờ may mắn.", ["pure serendipity", "result of serendipity", "happy serendipity"], {"mistake": "It was a serendipity.", "correction": "It was pure serendipity.", "explanation_vi": "'serendipity' là danh từ trừu tượng không đếm được."}),
    "acquiesce": ("/ˌæk.wiˈes/", ["acquiesces", "acquiesced", "acquiescing"], "Hội đồng cuối cùng đã miễn cưỡng chấp thuận đề xuất sửa đổi.", ["acquiesce to", "acquiesce in", "reluctantly acquiesce"], {"mistake": "They acquiesced the decision.", "correction": "They acquiesced to the decision.", "explanation_vi": "'acquiesce' là nội động từ, cần giới từ 'to' hoặc 'in'."}),
    "anachronism": ("/əˈnæk.rə.nɪ.zəm/", ["anachronisms"], "Hệ thống lưu trữ hồ sơ thủ công là thứ lỗi thời trong một văn phòng số.", ["historical anachronism", "seem an anachronism", "linguistic anachronism"], {"mistake": "It is a anachronism.", "correction": "It is an anachronism.", "explanation_vi": "Bắt đầu bằng nguyên âm nên dùng mạo từ 'an'."}),
    "apocryphal": ("/əˈpɒk.rɪ.fəl/", [], "Câu chuyện không xác thực đó đã được gán cho nhiều nhà khoa học.", ["apocryphal story", "apocryphal tale", "widely apocryphal"], {"mistake": "The story is very apocryphal.", "correction": "The story is largely apocryphal.", "explanation_vi": "Tránh dùng 'very' với tính từ mang nghĩa phân loại như 'apocryphal'."}),
    "capricious": ("/kəˈprɪʃ.əs/", [], "Các nhà đầu tư gặp khó khăn khi dự đoán thị trường thất thường.", ["capricious market", "capricious weather", "capricious behaviour"], {"mistake": "The rules are caprice.", "correction": "The rules are capricious.", "explanation_vi": "Cần tính từ 'capricious' thay vì danh từ 'caprice'."}),
    "conundrum": ("/kəˈnʌn.drəm/", ["conundrums"], "Cân bằng giữa quyền riêng tư và an ninh vẫn là một bài toán nan giải.", ["moral conundrum", "solve a conundrum", "remain a conundrum"], {"mistake": "This is a hard conundrum to do.", "correction": "This is a difficult conundrum to solve.", "explanation_vi": "Collocation đúng là 'solve a conundrum'."}),
    "dichotomy": ("/daɪˈkɒt.ə.mi/", ["dichotomies"], "Bài tiểu luận thách thức sự phân đôi đối lập giữa tự nhiên và văn hóa.", ["false dichotomy", "sharp dichotomy", "dichotomy between"], {"mistake": "A dichotomy of A and B.", "correction": "A dichotomy between A and B.", "explanation_vi": "Dùng giới từ 'between' sau 'dichotomy'."}),
    "equivocal": ("/ɪˈkwɪv.ə.kəl/", [], "Câu trả lời nước đôi của anh ấy đã không trấn an được ủy ban.", ["equivocal response", "equivocal evidence", "remain equivocal"], {"mistake": "His answer was equivocally.", "correction": "His answer was equivocal.", "explanation_vi": "Sau động từ to be cần tính từ 'equivocal'."}),
    "meticulous": ("/məˈtɪk.jə.ləs/", [], "Biên tập viên rất tỉ mỉ về dấu câu và giọng văn.", ["meticulous attention", "meticulous planning", "be meticulous about"], {"mistake": "She is meticulous for details.", "correction": "She is meticulous about details.", "explanation_vi": "Dùng 'meticulous about/in something'."}),
    "incongruous": ("/ɪnˈkɒŋ.ɡru.əs/", [], "Tác phẩm điêu khắc hiện đại trông lạc lõng trong sảnh trung cổ.", ["look incongruous", "incongruous detail", "seem incongruous"], {"mistake": "It felt incongruous to the hall.", "correction": "It felt incongruous with the hall.", "explanation_vi": "Dùng 'incongruous with' hoặc 'incongruous in'."}),
    "ineffable": ("/ɪnˈef.ə.bəl/", [], "Âm nhạc đã gợi lên một nỗi mất mát không thể diễn tả thành lời.", ["ineffable joy", "ineffable sense", "ineffable beauty"], {"mistake": "It was an ineffable to describe.", "correction": "The feeling was ineffable.", "explanation_vi": "'ineffable' đã mang nghĩa không thể diễn tả; không thêm 'to describe'."}),
    "intransigent": ("/ɪnˈtræn.zɪ.dʒənt/", [], "Cả hai bên vẫn giữ thái độ không khoan nhượng suốt các cuộc đàm phán.", ["remain intransigent", "intransigent stance", "intransigent attitude"], {"mistake": "They acted intransigent.", "correction": "They remained intransigent.", "explanation_vi": "Dùng động từ nối 'remain/stay + intransigent' hoặc trạng từ 'intransigently'."}),
    "laconic": ("/ləˈkɒn.ɪk/", [], "Câu trả lời kiệm lời của cô ấy hé lộ rất ít về ý định của mình.", ["laconic reply", "laconic style", "characteristically laconic"], {"mistake": "He spoke laconic.", "correction": "He spoke laconically.", "explanation_vi": "Bổ nghĩa cho động từ 'spoke' cần trạng từ 'laconically'."}),
    "magnanimous": ("/mæɡˈnæn.ɪ.məs/", [], "Anh ấy đã cao thượng khi chiến thắng và khen ngợi đối thủ của mình.", ["magnanimous gesture", "magnanimous in victory", "be magnanimous"], {"mistake": "It was magnanimous for him.", "correction": "It was magnanimous of him.", "explanation_vi": "Cấu trúc đánh giá tính cách dùng 'It was magnanimous of someone'."}),
    "obfuscate": ("/ˈɒb.fʌs.keɪt/", ["obfuscates", "obfuscated", "obfuscating"], "Thuật ngữ kỹ thuật có thể làm mơ hồ một lập luận vốn đơn giản.", ["obfuscate the issue", "deliberately obfuscate", "obfuscate facts"], {"mistake": "The report obfuscated about the truth.", "correction": "The report obfuscated the truth.", "explanation_vi": "'obfuscate' đi trực tiếp với tân ngữ."}),
    "parsimonious": ("/ˌpɑː.sɪˈməʊ.ni.əs/", [], "Ngân sách eo hẹp không chừa chỗ cho việc đào tạo nhân viên.", ["parsimonious budget", "parsimonious approach", "parsimonious with"], {"mistake": "They are parsimonious for funds.", "correction": "They are parsimonious with funds.", "explanation_vi": "Dùng 'parsimonious with something'."}),
    "pernicious": ("/pəˈnɪʃ.əs/", [], "Thông tin sai lệch có thể gây ảnh hưởng nguy hại đến tranh luận công chúng.", ["pernicious influence", "pernicious effect", "particularly pernicious"], {"mistake": "It is pernicious for society.", "correction": "It has a pernicious effect on society.", "explanation_vi": "Thường dùng 'pernicious influence/effect on'."}),
    "quintessential": ("/ˌkwɪn.tɪˈsen.ʃəl/", [], "Cuốn tiểu thuyết là một ví dụ điển hình nhất của văn học châm biếm xã hội.", ["quintessential example", "quintessential classic", "quintessential image"], {"mistake": "It is the most quintessential case.", "correction": "It is the quintessential case.", "explanation_vi": "'quintessential' đã mang nghĩa tuyệt đối nhất, không ghép với 'most'."}),
    "recalcitrant": ("/rɪˈkæl.sɪ.trənt/", [], "Giới chức gặp khó khăn khi thực thi quy định với các công ty ngoan cố.", ["recalcitrant firms", "recalcitrant attitude", "deal with recalcitrant"], {"mistake": "A recalcitrant of rules.", "correction": "Recalcitrant toward rules.", "explanation_vi": "Tính từ này đi với 'toward/to' hoặc đứng trước danh từ."}),
    "sagacious": ("/səˈɡeɪ.ʃəs/", [], "Lời khuyên sáng suốt của cô ấy đã ngăn chặn một sai lầm tốn kém.", ["sagacious advice", "sagacious leader", "sagacious judgement"], {"mistake": "He made a sagacity choice.", "correction": "He made a sagacious choice.", "explanation_vi": "Trước danh từ 'choice' dùng tính từ 'sagacious', không dùng danh từ 'sagacity'."}),
    "sycophant": ("/ˈsɪk.ə.fænt/", ["sycophants"], "Người cai trị bao quanh mình bởi những kẻ xu nịnh không bao giờ phản đối.", ["court sycophant", "surrounded by sycophants", "flattering sycophant"], {"mistake": "He is a sycophant person.", "correction": "He is a sycophantic person.", "explanation_vi": "'sycophant' là danh từ ('a sycophant'), tính từ là 'sycophantic'."}),
    "tenuous": ("/ˈten.ju.əs/", [], "Mối liên hệ bị cáo buộc giữa các sự kiện rất mong manh.", ["tenuous link", "tenuous connection", "tenuous grip"], {"mistake": "A tenuous between facts.", "correction": "A tenuous link between facts.", "explanation_vi": "'tenuous' là tính từ nên cần danh từ như 'link' hoặc 'connection'."}),
    "vitriolic": ("/ˌvɪt.riˈɒl.ɪk/", [], "Cuộc tranh luận trượt dài thành những công kích cá nhân cay độc.", ["vitriolic attack", "vitriolic criticism", "vitriolic tone"], {"mistake": "He wrote vitriolic.", "correction": "He wrote in a vitriolic tone.", "explanation_vi": "'vitriolic' là tính từ; không dùng thay trạng từ."}),
    "zeitgeist": ("/ˈzaɪt.ɡaɪst/", [], "Bộ phim đã nắm bắt được tinh thần nổi loạn của thập niên đó.", ["capture the zeitgeist", "cultural zeitgeist", "modern zeitgeist"], {"mistake": "The zeitgeist are changing.", "correction": "The zeitgeist is changing.", "explanation_vi": "'zeitgeist' luôn chia động từ số ít."}),
    "circumspect": ("/ˈsɜː.kəm.spekt/", [], "Các nhà ngoại giao rất thận trọng trong các phát ngôn công khai.", ["be circumspect about", "circumspect approach", "politically circumspect"], {"mistake": "They were circumspect to speak.", "correction": "They were circumspect in their remarks.", "explanation_vi": "Dùng 'circumspect about/in something'."}),
    "deleterious": ("/ˌdel.ɪˈtɪə.ri.əs/", [], "Thiếu ngủ kéo dài gây ra những tác động có hại đến khả năng tập trung.", ["deleterious effect", "deleterious impact", "prove deleterious"], {"mistake": "Smoking is deleterious for health.", "correction": "Smoking is deleterious to health.", "explanation_vi": "Tính từ 'deleterious' đi với giới từ 'to'."}),
    "elucidate": ("/iˈluː.sɪ.deɪt/", ["elucidates", "elucidated", "elucidating"], "Biểu đồ giúp làm sáng tỏ mối quan hệ giữa các biến số.", ["elucidate a concept", "help elucidate", "elucidate the causes"], {"mistake": "Let me elucidate on this point.", "correction": "Let me elucidate this point.", "explanation_vi": "'elucidate' thường dùng làm ngoại động từ trực tiếp."}),
    "idiosyncratic": ("/ˌɪd.i.ə.sɪŋˈkræt.ɪk/", [], "Nữ đạo diễn nổi tiếng với phong cách hình ảnh đặc thù, khác thường.", ["idiosyncratic style", "idiosyncratic habits", "highly idiosyncratic"], {"mistake": "Her style is idiosyncrasy.", "correction": "Her style is idiosyncratic.", "explanation_vi": "Cần tính từ 'idiosyncratic', còn 'idiosyncrasy' là danh từ."}),
    "perspicacious": ("/ˌpɜː.spɪˈkeɪ.ʃəs/", [], "Phân tích nhạy bén của anh ấy đã dự báo trước sự chuyển dịch chính trị.", ["perspicacious analysis", "perspicacious observer", "perspicacious remark"], {"mistake": "He was perspicacious to notice it.", "correction": "His analysis was perspicacious.", "explanation_vi": "Thường dùng bổ nghĩa cho người quan sát hoặc phân tích, nhận xét."}),
}


# ---------------------------------------------------------------------------
# Curated A1 / A2 / B1 Expansion Pack (+180 entries: +70 A1, +60 A2, +50 B1)
# Tuple: (level, word, ipa, pos, topics, definition, vi, inflections,
#         ex_en, ex_vi, collocations, mistake, correction, explanation_vi)
# ---------------------------------------------------------------------------
_EXPANSION_ENTRIES: list[
    tuple[str, str, str, str, list[str], str, str, list[str], str, str, list[str], str, str, str]
] = [
    # === A1 Expansion (70) ===
    ("A1", "time", "/taɪm/", "noun", ["daily", "general"], "What is measured in minutes, hours, days, and years.", "thời gian, giờ giấc", ["times"], "What time does the English class start?", "Lớp học tiếng Anh bắt đầu lúc mấy giờ?", ["on time", "spend time", "free time"], "I have no many time.", "I don't have much time.", "Khi nói thời gian nói chung, 'time' không đếm được nên dùng 'much'."),
    ("A1", "day", "/deɪ/", "noun", ["daily"], "A period of twenty-four hours from midnight to midnight.", "ngày, ban ngày", ["days"], "We study vocabulary for twenty minutes every day.", "Chúng tôi học từ vựng hai mươi phút mỗi ngày.", ["every day", "sunny day", "have a nice day"], "I work five day a week.", "I work five days a week.", "Danh từ đếm được sau số > 1 phải dùng số nhiều 'days'."),
    ("A1", "week", "/wiːk/", "noun", ["daily"], "A period of seven days, usually starting on Monday.", "tuần lễ", ["weeks"], "Next week our class will visit the science museum.", "Tuần tới lớp chúng tôi sẽ thăm bảo tàng khoa học.", ["next week", "last week", "every week"], "See you on next week.", "See you next week.", "Không dùng giới từ 'on' trước 'next week'."),
    ("A1", "month", "/mʌnθ/", "noun", ["daily"], "One of the twelve parts into which a year is divided.", "tháng", ["months"], "July is usually the hottest month of the year.", "Tháng Bảy thường là tháng nóng nhất trong năm.", ["this month", "next month", "per month"], "I stayed there two month.", "I stayed there two months.", "Số nhiều của 'month' là 'months'."),
    ("A1", "year", "/jɪər/", "noun", ["daily", "general"], "A period of twelve months or 365 days.", "năm", ["years"], "She has lived in Da Nang for three years.", "Cô ấy đã sống ở Đà Nẵng được ba năm.", ["new year", "last year", "every year"], "He is twenty year old.", "He is twenty years old.", "Nói tuổi > 1 phải dùng 'years old'."),
    ("A1", "night", "/naɪt/", "noun", ["daily"], "The dark part of each day when most people sleep.", "ban đêm, buổi tối", ["nights"], "The streets are quiet late at night.", "Đường phố yên tĩnh vào đêm khuya.", ["at night", "good night", "last night"], "I study in night.", "I study at night.", "Dùng giới từ 'at' với 'night': 'at night'."),
    ("A1", "home", "/həʊm/", "noun", ["daily"], "The place where a person lives, especially with family.", "nhà, tổ ấm", ["homes"], "I usually get home from work at six o'clock.", "Tôi thường về đến nhà sau giờ làm lúc sáu giờ.", ["at home", "go home", "stay home"], "Let's go to home now.", "Let's go home now.", "Không dùng 'to' giữa 'go' và 'home'."),
    ("A1", "room", "/ruːm/", "noun", ["daily"], "A separate area inside a building with walls and a door.", "căn phòng", ["rooms"], "My bedroom has a big window facing the garden.", "Phòng ngủ của tôi có một cửa sổ lớn hướng ra vườn.", ["living room", "clean the room", "hotel room"], "There are two room in my flat.", "There are two rooms in my flat.", "Cần số nhiều 'rooms' sau 'two'."),
    ("A1", "door", "/dɔːr/", "noun", ["daily"], "A flat piece of wood or glass that you open to enter a room or building.", "cửa ra vào", ["doors"], "Please close the door gently when you leave.", "Vui lòng đóng cửa nhẹ nhàng khi bạn rời đi.", ["open the door", "front door", "knock on the door"], "Close door please.", "Close the door please.", "Danh từ đếm được số ít cần mạo từ 'the'."),
    ("A1", "window", "/ˈwɪn.dəʊ/", "noun", ["daily"], "An opening in a wall filled with glass to let light in.", "cửa sổ", ["windows"], "Could you open the window for some fresh air?", "Bạn có thể mở cửa sổ để đón chút không khí trong lành không?", ["open a window", "window seat", "look out the window"], "Look through window.", "Look out of the window.", "Cần mạo từ 'the' trước danh từ số ít 'window'."),
    ("A1", "table", "/ˈteɪ.bəl/", "noun", ["daily"], "A piece of furniture with a flat top supported by legs.", "cái bàn", ["tables"], "Put the plates and cups on the kitchen table.", "Hãy đặt đĩa và cốc lên bàn bếp.", ["kitchen table", "sit at a table", "book a table"], "The book is in the table.", "The book is on the table.", "Dùng giới từ 'on' cho vật đặt trên bề mặt bàn."),
    ("A1", "chair", "/tʃeər/", "noun", ["daily"], "A seat for one person with a back and usually four legs.", "cái ghế", ["chairs"], "Please pull up a chair and join our group.", "Vui lòng kéo một chiếc ghế lại và tham gia nhóm chúng tôi.", ["sit on a chair", "wooden chair", "desk chair"], "He sat in a wooden stool chair.", "He sat on a wooden chair.", "Dùng 'on a chair' cho ghế thông thường không tay vịn."),
    ("A1", "phone", "/fəʊn/", "noun", ["technology", "daily"], "A device used for talking to people or sending messages over a distance.", "điện thoại", ["phones"], "My phone battery is almost empty.", "Pin điện thoại của tôi gần như cạn rồi.", ["mobile phone", "answer the phone", "phone number"], "Call me on phone.", "Call me on the phone.", "Cần mạo từ 'the' hoặc 'my' trước 'phone'."),
    ("A1", "computer", "/kəmˈpjuː.tər/", "noun", ["technology", "business"], "An electronic machine that stores data and runs programs.", "máy tính", ["computers"], "She uses her computer to write reports at work.", "Cô ấy dùng máy tính để viết báo cáo tại nơi làm việc.", ["laptop computer", "turn on the computer", "computer screen"], "I work by computer.", "I work on a computer.", "Dùng giới từ 'on' với 'computer'."),
    ("A1", "money", "/ˈmʌn.i/", "noun", ["daily", "business"], "Coins or paper notes used to buy goods and services.", "tiền bạc", [], "Do you have enough money for the bus ticket?", "Bạn có đủ tiền mua vé xe buýt không?", ["save money", "spend money", "earn money"], "He has many moneys.", "He has a lot of money.", "'money' là danh từ không đếm được."),
    ("A1", "price", "/praɪs/", "noun", ["business", "daily"], "The amount of money that you must pay to buy something.", "giá cả", ["prices"], "The price of fresh fruit is lower in the summer.", "Giá trái cây tươi thấp hơn vào mùa hè.", ["low price", "high price", "at a good price"], "The price is cheap.", "The price is low.", "Dùng 'low/high' cho 'price', còn 'cheap/expensive' cho sản phẩm."),
    ("A1", "shop", "/ʃɒp/", "noun", ["daily", "business"], "A building or room where people buy things.", "cửa hàng", ["shops"], "The bakery shop across the street opens at six.", "Cửa hàng bánh bên kia đường mở cửa lúc sáu giờ.", ["coffee shop", "bookshop", "go to the shop"], "I go shop every Sunday.", "I go shopping every Sunday.", "Dùng 'go shopping' cho hoạt động mua sắm."),
    ("A1", "bus", "/bʌs/", "noun", ["travel", "daily"], "A large road vehicle that carries many passengers for a fare.", "xe buýt", ["buses"], "I take the morning bus to the city centre.", "Tôi bắt xe buýt buổi sáng đến trung tâm thành phố.", ["take the bus", "bus stop", "miss the bus"], "I go to school by the bus.", "I go to school by bus.", "Không dùng 'the' sau 'by' khi chỉ phương tiện chung."),
    ("A1", "train", "/treɪn/", "noun", ["travel"], "A connected line of railway carriages pulled by an engine.", "tàu hỏa", ["trains"], "The night train to Hue leaves at nine thirty.", "Chuyến tàu đêm đi Huế khởi hành lúc chín giờ rưỡi.", ["train station", "catch a train", "high-speed train"], "We travelled with train.", "We travelled by train.", "Dùng giới từ 'by' cho phương tiện đi lại."),
    ("A1", "street", "/striːt/", "noun", ["travel", "daily"], "A public road in a city or town with buildings on one or both sides.", "con đường, đường phố", ["streets"], "Our office is on a quiet street near the river.", "Văn phòng của chúng tôi nằm trên một con phố yên tĩnh gần sông.", ["cross the street", "main street", "on the street"], "I live in Le Loi street.", "I live on Le Loi Street.", "Trong tiếng Anh Mỹ chuẩn dùng 'on ... Street' (hoặc 'in' trong tiếng Anh Anh cho phố không số nhà)."),
    ("A1", "park", "/pɑːk/", "noun", ["daily", "travel"], "A large public green area in a town where people walk and relax.", "công viên", ["parks"], "Many families walk in the park on Sunday mornings.", "Nhiều gia đình đi dạo trong công viên vào sáng Chủ nhật.", ["city park", "theme park", "walk in the park"], "Children play at park.", "Children play in the park.", "Cần 'in the park' khi ở bên trong công viên."),
    ("A1", "sun", "/sʌn/", "noun", ["science", "daily"], "The bright star in the sky that gives the Earth light and heat.", "mặt trời", [], "The sun rises in the east every morning.", "Mặt trời mọc ở hướng đông mỗi buổi sáng.", ["in the sun", "sunlight", "sunset"], "Sun is very hot today.", "The sun is very hot today.", "Các vật thể duy nhất như 'the sun' luôn cần mạo từ 'the'."),
    ("A1", "rain", "/reɪn/", "noun", ["science", "daily"], "Water that falls in drops from clouds in the sky.", "cơn mưa", ["rains"], "Take an umbrella because heavy rain is coming.", "Hãy mang ô vì sắp có mưa lớn.", ["heavy rain", "light rain", "in the rain"], "Today has many rain.", "There is heavy rain today.", "'rain' không đếm được; dùng 'heavy rain' hoặc 'a lot of rain'."),
    ("A1", "weather", "/ˈweð.ər/", "noun", ["travel", "daily"], "The condition of the air outside, such as sun, wind, or rain.", "thời tiết", [], "The weather in autumn is cool and pleasant.", "Thời tiết vào mùa thu mát mẻ và dễ chịu.", ["good weather", "weather forecast", "bad weather"], "What a nice weather!", "What nice weather!", "'weather' không đếm được nên không dùng mạo từ 'a'."),
    ("A1", "learn", "/lɜːn/", "verb", ["general"], "To gain knowledge or a new skill by studying or practising.", "học, tìm hiểu", ["learns", "learned", "learning"], "Children learn new words quickly through songs.", "Trẻ em học từ mới rất nhanh qua các bài hát.", ["learn English", "learn from mistakes", "learn how to"], "I learn how swim.", "I learn how to swim.", "Cấu trúc đúng là 'learn how to + V'."),
    ("A1", "teach", "/tiːtʃ/", "verb", ["general", "daily"], "To help someone learn a subject or skill.", "dạy học, giảng dạy", ["teaches", "taught", "teaching"], "Mr Nam teaches English to primary school students.", "Thầy Nam dạy tiếng Anh cho học sinh tiểu học.", ["teach English", "teach someone how", "teach a class"], "She teached us grammar.", "She taught us grammar.", "Quá khứ đơn bất quy tắc của 'teach' là 'taught'."),
    ("A1", "listen", "/ˈlɪs.ən/", "verb", ["general", "daily"], "To pay attention to sounds or to someone speaking.", "lắng nghe", ["listens", "listened", "listening"], "Listen carefully to the audio before answering.", "Hãy nghe kỹ đoạn âm thanh trước khi trả lời.", ["listen to music", "listen carefully", "listen closely"], "I like listen music.", "I like listening to music.", "'listen' luôn đi với giới từ 'to' trước tân ngữ."),
    ("A1", "watch", "/wɒtʃ/", "verb", ["daily"], "To look at something carefully for a period of time.", "xem, theo dõi", ["watches", "watched", "watching"], "We often watch educational videos in the evening.", "Chúng tôi thường xem các video giáo dục vào buổi tối.", ["watch TV", "watch a film", "watch closely"], "I see TV every night.", "I watch TV every night.", "Với TV, phim hoặc trận đấu đang chuyển động dùng 'watch', không dùng 'see'."),
    ("A1", "walk", "/wɔːk/", "verb", ["daily", "travel"], "To move forward on foot at a normal speed.", "đi bộ", ["walks", "walked", "walking"], "I walk to the train station in ten minutes.", "Tôi đi bộ đến ga tàu mất mười phút.", ["walk to work", "go for a walk", "walk slowly"], "Let's walk by foot.", "Let's go on foot.", "'walk' đã là đi bằng chân nên không ghép với 'by foot'."),
    ("A1", "run", "/rʌn/", "verb", ["daily"], "To move fast using your legs so that both feet leave the ground.", "chạy", ["runs", "ran", "running"], "He runs three kilometres in the park every morning.", "Anh ấy chạy ba ki-lô-mét trong công viên mỗi sáng.", ["run fast", "run a race", "run away"], "She runned to the bus.", "She ran to the bus.", "Quá khứ đơn bất quy tắc của 'run' là 'ran'."),
    ("A1", "open", "/ˈəʊ.pən/", "verb", ["daily"], "To move something so that it is no longer closed.", "mở ra", ["opens", "opened", "opening"], "The library opens at eight o'clock on weekdays.", "Thư viện mở cửa lúc tám giờ vào các ngày trong tuần.", ["open the door", "open a book", "wide open"], "The shop is open at 8 a.m.", "The shop opens at 8 a.m.", "Diễn tả giờ bắt đầu hoạt động hằng ngày dùng động từ 'opens'."),
    ("A1", "close", "/kləʊz/", "verb", ["daily"], "To shut something such as a door, box, or shop.", "đóng lại", ["closes", "closed", "closing"], "Please close your notebook before the quiz begins.", "Vui lòng gấp vở lại trước khi bài kiểm tra ngắn bắt đầu.", ["close the window", "close down", "close early"], "Don't forget to close the light.", "Don't forget to turn off the light.", "Tắt đèn dùng 'turn off the light', không dùng 'close'."),
    ("A1", "help", "/help/", "verb", ["daily", "general"], "To make it easier for someone to do something.", "giúp đỡ", ["helps", "helped", "helping"], "Can you help me carry this heavy box?", "Bạn có thể giúp tôi khiêng chiếc hộp nặng này không?", ["help someone", "ask for help", "helpful advice"], "She helped me doing homework.", "She helped me do my homework.", "Cấu trúc chuẩn là 'help someone (to) do something', không dùng V-ing."),
    ("A1", "love", "/lʌv/", "verb", ["daily", "general"], "To care very deeply for someone or enjoy something very much.", "yêu thương, rất thích", ["loves", "loved", "loving"], "My grandmother loves cooking traditional dishes.", "Bà tôi rất thích nấu các món ăn truyền thống.", ["fall in love", "love doing", "show love"], "I am loving this song.", "I love this song.", "'love' là động từ trạng thái, thường không chia tiếp diễn."),
    ("A1", "like", "/laɪk/", "verb", ["general"], "To find someone or something pleasant or enjoyable.", "thích", ["likes", "liked", "liking"], "Do you like drinking green tea after lunch?", "Bạn có thích uống trà xanh sau bữa trưa không?", ["would like", "like doing", "look like"], "I like very much coffee.", "I like coffee very much.", "'very much' đứng ở cuối câu, không chen giữa 'like' và tân ngữ."),
    ("A1", "need", "/niːd/", "verb", ["general"], "To require something because it is essential or very important.", "cần", ["needs", "needed", "needing"], "You need a valid passport to travel abroad.", "Bạn cần một hộ chiếu còn hạn để đi du lịch nước ngoài.", ["need help", "need to do", "in need"], "You needn't to worry.", "You don't need to worry.", "Dùng 'don't need to V' hoặc 'needn't V' (không có 'to')."),
    ("A1", "want", "/wɒnt/", "verb", ["general"], "To wish to have or do something.", "muốn", ["wants", "wanted", "wanting"], "I want to improve my English pronunciation.", "Tôi muốn cải thiện phát âm tiếng Anh của mình.", ["want to do", "want more", "what you want"], "I want that you help me.", "I want you to help me.", "'want' dùng cấu trúc 'want someone to V', không dùng mệnh đề 'that'."),
    ("A1", "know", "/nəʊ/", "verb", ["general"], "To have information or facts clearly in your mind.", "biết, quen biết", ["knows", "knew", "known", "knowing"], "Do you know the meaning of this new word?", "Bạn có biết nghĩa của từ mới này không?", ["get to know", "know well", "let someone know"], "I am knowing him.", "I know him.", "'know' là động từ trạng thái, không chia thì tiếp diễn."),
    ("A1", "think", "/θɪŋk/", "verb", ["general"], "To use your mind to consider something or form an opinion.", "nghĩ, suy nghĩ", ["thinks", "thought", "thinking"], "I think reading every day is the best way to learn.", "Tôi nghĩ đọc mỗi ngày là cách học tốt nhất.", ["think about", "think carefully", "I think so"], "I am think it is good.", "I think it is good.", "Không ghép 'am' với động từ nguyên thể 'think'."),
    ("A1", "feel", "/fiːl/", "verb", ["daily", "general"], "To experience an emotion or a physical sensation.", "cảm thấy", ["feels", "felt", "feeling"], "I feel relaxed after listening to soft music.", "Tôi cảm thấy thư giãn sau khi nghe nhạc nhẹ.", ["feel happy", "feel tired", "feel like"], "She feels happily today.", "She feels happy today.", "Động từ liên kết 'feel' đi với tính từ 'happy', không dùng trạng từ."),
    ("A1", "coffee", "/ˈkɒf.i/", "noun", ["daily"], "A hot dark drink made from roasted coffee beans.", "cà phê", ["coffees"], "My father drinks a cup of black coffee every morning.", "Bố tôi uống một tách cà phê đen mỗi sáng.", ["black coffee", "coffee shop", "cup of coffee"], "I drink two coffee.", "I drink two cups of coffee.", "Cần đơn vị 'cup of' khi đếm cà phê."),
    ("A1", "tea", "/tiː/", "noun", ["daily"], "A hot drink made by pouring boiling water over dried leaves.", "trà", ["teas"], "Would you like some hot jasmine tea?", "Bạn có muốn dùng chút trà nhài nóng không?", ["green tea", "cup of tea", "iced tea"], "Give me a tea water.", "Give me a cup of tea.", "Chỉ dùng 'tea' hoặc 'a cup of tea', không nói 'tea water'."),
    ("A1", "bread", "/bred/", "noun", ["daily"], "A common baked food made from flour, water, and yeast.", "bánh mì", [], "We eat fresh bread with eggs for breakfast.", "Chúng tôi ăn bánh mì tươi với trứng cho bữa sáng.", ["slice of bread", "fresh bread", "white bread"], "I bought two breads.", "I bought two loaves of bread.", "'bread' là danh từ không đếm được; dùng 'loaf' hoặc 'slice'."),
    ("A1", "fruit", "/fruːt/", "noun", ["daily", "science"], "The sweet part of a plant that contains seeds and can be eaten.", "trái cây, hoa quả", ["fruits"], "Fresh fruit gives your body essential vitamins.", "Trái cây tươi cung cấp cho cơ thể các vitamin thiết yếu.", ["fresh fruit", "tropical fruit", "fruit juice"], "Eat many fruits every day.", "Eat plenty of fruit every day.", "Khi nói chung nên dùng 'fruit' dạng không đếm được."),
    ("A1", "apple", "/ˈæp.əl/", "noun", ["daily"], "A round fruit with red, green, or yellow skin and crisp flesh.", "quả táo", ["apples"], "She put a red apple inside her lunch bag.", "Cô ấy bỏ một quả táo đỏ vào túi cơm trưa.", ["red apple", "apple juice", "apple pie"], "He ate a apple.", "He ate an apple.", "'apple' bắt đầu bằng nguyên âm nên dùng mạo từ 'an'."),
    ("A1", "car", "/kɑːr/", "noun", ["travel", "daily"], "A road vehicle with four wheels driven by an engine.", "xe ô tô", ["cars"], "They drove a small electric car to the beach.", "Họ lái một chiếc ô tô điện nhỏ ra bãi biển.", ["drive a car", "electric car", "car park"], "We go by a car.", "We go by car.", "Sau 'by' chỉ phương tiện chung không dùng mạo từ 'a'."),
    ("A1", "bike", "/baɪk/", "noun", ["travel", "daily"], "A two-wheeled vehicle that you ride by pushing pedals.", "xe đạp", ["bikes"], "Riding a bike to school is healthy and eco-friendly.", "Đạp xe đến trường vừa khỏe mạnh vừa thân thiện môi trường.", ["ride a bike", "mountain bike", "bike lane"], "I drive a bike.", "I ride a bike.", "Dùng động từ 'ride' cho xe đạp/xe máy, không dùng 'drive'."),
    ("A1", "teacher", "/ˈtiː.tʃər/", "noun", ["general", "daily"], "A person whose job is to teach students in a school.", "giáo viên", ["teachers"], "Our English teacher explains new grammar clearly.", "Giáo viên tiếng Anh của chúng tôi giảng ngữ pháp mới rất rõ ràng.", ["English teacher", "head teacher", "ask the teacher"], "My sister is teacher.", "My sister is a teacher.", "Trước danh từ nghề nghiệp số ít cần mạo từ 'a/an'."),
    ("A1", "student", "/ˈstjuː.dənt/", "noun", ["general", "daily"], "A person who is studying at a school, college, or university.", "học sinh, sinh viên", ["students"], "Every student in the class has a study workbook.", "Mỗi học sinh trong lớp đều có một quyển sách bài tập.", ["university student", "exchange student", "good student"], "She is student at Hanoi University.", "She is a student at Hanoi University.", "Cần mạo từ 'a' trước danh từ nghề nghiệp/vai trò số ít."),
    ("A1", "class", "/klɑːs/", "noun", ["general", "daily"], "A group of students who are taught together.", "lớp học, tiết học", ["classes"], "Our speaking class meets every Tuesday morning.", "Lớp học nói của chúng tôi học vào mỗi sáng thứ Ba.", ["in class", "English class", "attend class"], "There are thirty student in my class.", "There are thirty students in my class.", "Sau số từ > 1 dùng danh từ số nhiều 'students'."),
    ("A1", "desk", "/desk/", "noun", ["daily", "business"], "A table where you sit to read, write, or work.", "bàn học, bàn làm việc", ["desks"], "Please keep your desk tidy before leaving the office.", "Vui lòng giữ bàn làm việc gọn gàng trước khi rời văn phòng.", ["study desk", "front desk", "sit at a desk"], "He works on a desk.", "He works at a desk.", "Dùng 'at a desk' khi nói ngồi làm việc bên bàn."),
    ("A1", "pen", "/pen/", "noun", ["daily"], "A small tool with ink inside used for writing.", "cây bút mực", ["pens"], "May I use a blue pen to sign this form?", "Tôi có thể dùng bút xanh để ký mẫu đơn này không?", ["ballpoint pen", "write with a pen", "ink pen"], "Write by a pen.", "Write with a pen.", "Dùng giới từ 'with' khi chỉ dụng cụ cầm tay để viết."),
    ("A1", "paper", "/ˈpeɪ.pər/", "noun", ["daily", "business"], "Thin flat material made from wood used for writing or printing.", "giấy, tờ giấy", ["papers"], "Do you have a blank sheet of paper for notes?", "Bạn có tờ giấy trắng nào để ghi chú không?", ["piece of paper", "blank paper", "recycle paper"], "Give me a paper to write.", "Give me a piece of paper to write on.", "'paper' khi chỉ chất liệu giấy là không đếm được; dùng 'a piece/sheet of paper'."),
    ("A1", "bag", "/bæɡ/", "noun", ["daily", "travel"], "A container made of cloth, leather, or plastic for carrying things.", "cái túi, cặp sách", ["bags"], "Don't forget to check your bag before getting off the train.", "Đừng quên kiểm tra túi của bạn trước khi xuống tàu.", ["school bag", "shopping bag", "pack a bag"], "This bag is very weight.", "This bag is very heavy.", "Cần tính từ 'heavy' thay vì danh từ 'weight'."),
    ("A1", "clothes", "/kləʊðz/", "noun", ["daily"], "Things such as shirts, trousers, and dresses that you wear.", "quần áo", [], "Pack warm clothes if you visit Sapa in winter.", "Hãy mang quần áo ấm nếu bạn đến Sa Pa vào mùa đông.", ["warm clothes", "clean clothes", "wear clothes"], "My clothe is new.", "My clothes are new.", "'clothes' luôn ở dạng số nhiều và đi với động từ số nhiều 'are'."),
    ("A1", "shoe", "/ʃuː/", "noun", ["daily"], "An outer covering for your foot, usually made of leather or canvas.", "chiếc giày", ["shoes"], "These running shoes are very light for daily exercise.", "Đôi giày chạy bộ này rất nhẹ để tập luyện hằng ngày.", ["pair of shoes", "running shoes", "take off shoes"], "I bought a new shoe.", "I bought a new pair of shoes.", "Khi mua cả đôi dùng 'a pair of shoes' hoặc 'new shoes'."),
    ("A1", "shirt", "/ʃɜːt/", "noun", ["daily"], "A piece of clothing worn on the upper body with sleeves and buttons.", "áo sơ mi", ["shirts"], "He wears a white shirt to important meetings.", "Anh ấy mặc áo sơ mi trắng đến các cuộc họp quan trọng.", ["white shirt", "T-shirt", "iron a shirt"], "She is wearing shirt.", "She is wearing a shirt.", "Danh từ đếm được số ít cần mạo từ 'a'."),
    ("A1", "color", "/ˈkʌl.ər/", "noun", ["general"], "The quality of an object such as red, blue, or green.", "màu sắc", ["colors"], "Blue is a calm color for a study room.", "Màu xanh dương là màu sắc dịu mắt cho phòng học.", ["bright color", "favorite color", "primary color"], "What color do you like best?", "What is your favorite color?", "Cả hai đều đúng, tránh dùng 'What color you like?' thiếu trợ động từ."),
    ("A1", "number", "/ˈnʌm.bər/", "noun", ["general", "science"], "A word or symbol that represents an amount or position.", "con số, số lượng", ["numbers"], "Write your phone number at the top of the page.", "Hãy viết số điện thoại của bạn ở đầu trang.", ["phone number", "large number", "even number"], "A number of students is absent.", "A number of students are absent.", "'A number of + N số nhiều' đi với động từ số nhiều 'are'."),
    ("A1", "word", "/wɜːd/", "noun", ["general"], "A single unit of language that has meaning and can be spoken or written.", "từ vựng, lời nói", ["words"], "Try to guess the meaning of a new word from context.", "Hãy thử đoán nghĩa của một từ mới qua ngữ cảnh.", ["new word", "in other words", "key word"], "Look up the dictionary for this word.", "Look up this word in the dictionary.", "Cấu trúc đúng là 'look up a word in a dictionary'."),
    ("A1", "question", "/ˈkwes.tʃən/", "noun", ["general"], "A sentence or phrase used to ask for information.", "câu hỏi", ["questions"], "Feel free to ask a question if anything is unclear.", "Cứ thoải mái đặt câu hỏi nếu có điều gì chưa rõ.", ["ask a question", "answer a question", "easy question"], "I want to ask you one question about...", "I have a question about...", "Tránh dịch word-by-word; dùng 'ask a question' hoặc 'have a question'."),
    ("A1", "answer", "/ˈɑːn.sər/", "noun", ["general"], "Something that you say or write in reply to a question.", "câu trả lời", ["answers"], "Check your answer carefully before pressing submit.", "Kiểm tra kỹ câu trả lời của bạn trước khi bấm nộp bài.", ["correct answer", "wrong answer", "give an answer"], "What is the answer of question 5?", "What is the answer to question 5?", "Danh từ 'answer' đi với giới từ 'to'."),
    ("A1", "story", "/ˈstɔː.ri/", "noun", ["general", "daily"], "A description of real or imaginary events told to entertain or teach.", "câu chuyện", ["stories"], "Reading a short story in English builds confidence.", "Đọc một truyện ngắn bằng tiếng Anh giúp xây dựng sự tự tin.", ["short story", "true story", "tell a story"], "She said me a story.", "She told me a story.", "Dùng động từ 'tell' với 'story', không dùng 'say'."),
    ("A1", "music", "/ˈmjuː.zɪk/", "noun", ["daily", "general"], "Sounds arranged in a pleasant way using voices or instruments.", "âm nhạc", [], "Soft music helps some learners focus while studying.", "Nhạc nhẹ giúp một số người học tập trung khi học bài.", ["listen to music", "pop music", "live music"], "I like listening musics.", "I like listening to music.", "'music' không đếm được và 'listen' cần giới từ 'to'."),
    ("A1", "game", "/ɡeɪm/", "noun", ["daily", "general"], "An activity with rules that people play for fun or practice.", "trò chơi", ["games"], "Word games make vocabulary practice more enjoyable.", "Các trò chơi chữ giúp việc luyện từ vựng thú vị hơn.", ["play a game", "word game", "board game"], "Let's play game together.", "Let's play a game together.", "Danh từ đếm được số ít 'game' cần mạo từ 'a'."),
    ("A1", "clean", "/kliːn/", "adjective", ["daily"], "Free from dirt, marks, or unwanted substances.", "sạch sẽ", ["cleaner", "cleanest"], "Keep the classroom clean by putting trash in the bin.", "Hãy giữ lớp học sạch sẽ bằng cách bỏ rác vào thùng.", ["clean water", "clean room", "keep clean"], "The floor is very cleanly.", "The floor is very clean.", "Tính từ là 'clean', không thêm '-ly'."),
    ("A1", "hot", "/hɒt/", "adjective", ["daily", "science"], "Having a high temperature or causing heat.", "nóng, cay", ["hotter", "hottest"], "It is too hot to run outside at noon.", "Buổi trưa trời quá nóng để chạy ngoài trời.", ["hot weather", "hot tea", "get hot"], "Today is very hot.", "The weather is very hot today.", "Ưu tiên dùng chủ ngữ 'It' hoặc 'The weather' khi nói thời tiết nóng."),
    ("A1", "cold", "/kəʊld/", "adjective", ["daily", "science"], "Having a low temperature, not warm.", "lạnh lẽo", ["colder", "coldest"], "Bring a warm jacket because the evening air is cold.", "Hãy mang áo khoác ấm vì không khí buổi tối khá lạnh.", ["cold water", "feel cold", "cold weather"], "I am coldness.", "I feel cold.", "Dùng tính từ 'cold' sau 'be' hoặc 'feel'."),
    ("A1", "fast", "/fɑːst/", "adjective", ["travel", "technology"], "Moving or able to move at high speed.", "nhanh chóng", ["faster", "fastest"], "A fast internet connection helps with video calls.", "Kết nối internet nhanh giúp ích cho các cuộc gọi video.", ["fast food", "fast train", "fast learner"], "He runs very fastly.", "He runs very fast.", "'fast' vừa là tính từ vừa là trạng từ, không có từ 'fastly'."),
    ("A1", "easy", "/ˈiː.zi/", "adjective", ["general"], "Not difficult to do or understand.", "dễ dàng", ["easier", "easiest"], "This quiz is easy if you review the lesson notes.", "Bài kiểm tra này rất dễ nếu bạn ôn lại ghi chú bài học.", ["easy to learn", "take it easy", "easy question"], "It is easy for understand.", "It is easy to understand.", "Cấu trúc đúng là 'easy to + V'."),

    # === A2 Expansion (60) ===
    ("A2", "travel", "/ˈtræv.əl/", "verb", ["travel"], "To make a journey from one place to another, especially far away.", "du lịch, đi lại", ["travels", "travelled", "travelling"], "We plan to travel across central Vietnam by train.", "Chúng tôi dự định du lịch qua miền Trung Việt Nam bằng tàu hỏa.", ["travel abroad", "travel by train", "travel light"], "I like to travel to abroad.", "I like to travel abroad.", "Không dùng giới từ 'to' trước trạng từ 'abroad'."),
    ("A2", "ticket", "/ˈtɪk.ɪt/", "noun", ["travel"], "A printed or digital piece showing you paid to travel or enter.", "vé (xe, tàu, sự kiện)", ["tickets"], "Keep your train ticket until you exit the station.", "Hãy giữ vé tàu cho đến khi bạn ra khỏi nhà ga.", ["buy a ticket", "return ticket", "train ticket"], "I booked a ticket of the concert.", "I booked a ticket for the concert.", "Dùng 'ticket for' cho sự kiện hoặc 'ticket to' cho điểm đến."),
    ("A2", "hotel", "/həʊˈtel/", "noun", ["travel"], "A building where travellers pay to stay in rooms for a night or more.", "khách sạn", ["hotels"], "The hotel near the beach includes free breakfast.", "Khách sạn gần bãi biển có bao gồm bữa sáng miễn phí.", ["book a hotel", "stay at a hotel", "five-star hotel"], "We stayed in a hotel room very nice.", "We stayed in a very nice hotel.", "Tính từ đứng trước danh từ trong tiếng Anh."),
    ("A2", "passport", "/ˈpɑːs.pɔːt/", "noun", ["travel"], "An official government document needed to travel between countries.", "hộ chiếu", ["passports"], "Show your passport at the airport check-in counter.", "Hãy xuất trình hộ chiếu tại quầy làm thủ tục sân bay.", ["valid passport", "check a passport", "renew a passport"], "Did you bring passport?", "Did you bring your passport?", "Danh từ đếm được số ít cần từ hạn định như 'your'."),
    ("A2", "station", "/ˈsteɪ.ʃən/", "noun", ["travel"], "A place where trains or buses stop so passengers can get on and off.", "nhà ga, trạm", ["stations"], "Meet me outside the main train station at eight.", "Gặp tôi bên ngoài ga tàu chính lúc tám giờ nhé.", ["train station", "bus station", "police station"], "We arrived to the station.", "We arrived at the station.", "Dùng 'arrive at the station', không dùng 'to'."),
    ("A2", "luggage", "/ˈlʌɡ.ɪdʒ/", "noun", ["travel"], "Bags and suitcases that you carry with you when travelling.", "hành lý", [], "Please place your heavy luggage under the seat.", "Vui lòng đặt hành lý nặng của bạn dưới ghế.", ["hand luggage", "pack luggage", "lost luggage"], "I have two luggages.", "I have two pieces of luggage.", "'luggage' là danh từ không đếm được, không thêm '-s'."),
    ("A2", "map", "/mæp/", "noun", ["travel"], "A drawing of an area showing roads, rivers, cities, and landmarks.", "bản đồ", ["maps"], "Use a street map on your phone to find the museum.", "Dùng bản đồ đường phố trên điện thoại để tìm bảo tàng.", ["street map", "read a map", "world map"], "Look at the map to find the road.", "Look at the map to find the route.", "Dùng 'route' hoặc 'way' khi nói đường đi trên bản đồ."),
    ("A2", "menu", "/ˈmen.juː/", "noun", ["daily", "travel"], "A list of food and drinks that you can order in a restaurant.", "thực đơn", ["menus"], "Could we see the lunch menu, please?", "Cho chúng tôi xem thực đơn bữa trưa được không?", ["lunch menu", "main menu", "look at the menu"], "What is in the menu today?", "What is on the menu today?", "Cụm đúng là 'on the menu'."),
    ("A2", "order", "/ˈɔː.dər/", "verb", ["daily", "business"], "To ask for food, drinks, or goods to be brought or delivered.", "đặt hàng, gọi món", ["orders", "ordered", "ordering"], "We ordered two bowls of pho and iced tea.", "Chúng tôi đã gọi hai tô phở và trà đá.", ["order food", "order online", "place an order"], "Let's order for lunch.", "Let's order lunch.", "'order' đi trực tiếp với món ăn hoặc hàng hóa, không cần 'for'."),
    ("A2", "bill", "/bɪl/", "noun", ["daily", "business"], "A written statement showing how much money you owe for goods or services.", "hóa đơn", ["bills"], "Could we have the bill when you have a moment?", "Cho chúng tôi xin hóa đơn khi bạn rảnh nhé?", ["pay the bill", "electricity bill", "split the bill"], "Check the bill price.", "Check the bill.", "'bill' đã là tờ hóa đơn tính tiền, không ghép 'bill price'."),
    ("A2", "doctor", "/ˈdɒk.tər/", "noun", ["daily", "science"], "A person trained to treat people who are sick or injured.", "bác sĩ", ["doctors"], "The doctor advised him to rest for two days.", "Bác sĩ khuyên anh ấy nghỉ ngơi hai ngày.", ["see a doctor", "family doctor", "doctor's appointment"], "I went to doctor.", "I went to see a doctor.", "Cần mạo từ 'a/the' hoặc cụm 'see a doctor'."),
    ("A2", "hospital", "/ˈhɒs.pɪ.təl/", "noun", ["daily"], "A large building where sick or injured people receive medical care.", "bệnh viện", ["hospitals"], "She works as a nurse at the central hospital.", "Cô ấy làm y tá tại bệnh viện trung tâm.", ["go to hospital", "local hospital", "hospital staff"], "He is staying at hospital for visit.", "He is visiting someone at the hospital.", "Phân biệt 'in hospital' (nằm viện điều trị) và 'at the hospital' (đến thăm/làm việc)."),
    ("A2", "medicine", "/ˈmed.ɪ.sən/", "noun", ["daily", "science"], "A substance taken to treat or prevent illness.", "thuốc men, y học", ["medicines"], "Take this medicine twice a day after meals.", "Uống thuốc này hai lần một ngày sau bữa ăn.", ["take medicine", "herbal medicine", "study medicine"], "I eat medicine every morning.", "I take medicine every morning.", "Với thuốc dùng động từ 'take medicine', không dùng 'eat'."),
    ("A2", "headache", "/ˈhed.eɪk/", "noun", ["daily"], "A continuous pain inside your head.", "cơn đau đầu", ["headaches"], "Drinking water helps when you have a mild headache.", "Uống nước sẽ giúp ích khi bạn bị đau đầu nhẹ.", ["have a headache", "bad headache", "relieve a headache"], "I have headache.", "I have a headache.", "Cụm đúng luôn có mạo từ 'a': 'have a headache'."),
    ("A2", "exercise", "/ˈek.sə.saɪz/", "noun", ["daily", "general"], "Physical activity for health, or a set of practice questions.", "bài tập, sự tập luyện", ["exercises"], "Regular exercise improves both sleep and mood.", "Tập thể dục đều đặn cải thiện cả giấc ngủ và tâm trạng.", ["do exercise", "grammar exercise", "regular exercise"], "I make exercise daily.", "I do exercise daily.", "Collocation đúng là 'do exercise' hoặc 'get exercise', không dùng 'make'."),
    ("A2", "breakfast", "/ˈbrek.fəst/", "noun", ["daily"], "The first meal of the day eaten in the morning.", "bữa sáng", ["breakfasts"], "We always eat breakfast together before work.", "Chúng tôi luôn ăn sáng cùng nhau trước khi đi làm.", ["have breakfast", "skip breakfast", "healthy breakfast"], "I ate the breakfast at seven.", "I had breakfast at seven.", "Không dùng 'the' trước tên các bữa ăn nói chung."),
    ("A2", "lunch", "/lʌntʃ/", "noun", ["daily"], "A meal eaten in the middle of the day.", "bữa trưa", ["lunches"], "Let's meet for lunch at the cafe near school.", "Hãy gặp nhau ăn trưa ở quán cà phê gần trường nhé.", ["have lunch", "lunch break", "packed lunch"], "What did you eat for the lunch?", "What did you eat for lunch?", "Không dùng 'the' trong cụm 'for lunch'."),
    ("A2", "dinner", "/ˈdɪn.ər/", "noun", ["daily"], "The main meal of the day, usually eaten in the evening.", "bữa tối", ["dinners"], "My family cooks a warm dinner at home.", "Gia đình tôi nấu một bữa tối ấm cúng tại nhà.", ["cook dinner", "have dinner", "dinner time"], "We will have a dinner at six.", "We will have dinner at six.", "Không dùng 'a' trước 'dinner' trừ khi có tính từ miêu tả đứng trước."),
    ("A2", "kitchen", "/ˈkɪtʃ.ɪn/", "noun", ["daily"], "A room in a house where food is prepared and cooked.", "nhà bếp", ["kitchens"], "She washed the vegetables in the kitchen.", "Cô ấy đã rửa rau trong nhà bếp.", ["in the kitchen", "kitchen table", "modern kitchen"], "He is cooking at kitchen.", "He is cooking in the kitchen.", "Dùng 'in the kitchen' cho bên trong căn phòng."),
    ("A2", "garden", "/ˈɡɑː.dən/", "noun", ["daily", "science"], "A piece of land next to a house where flowers and vegetables grow.", "khu vườn", ["gardens"], "They grow fresh herbs in a small garden behind the house.", "Họ trồng rau thơm tươi trong một khu vườn nhỏ sau nhà.", ["in the garden", "flower garden", "botanical garden"], "Birds sing on the garden.", "Birds sing in the garden.", "Dùng 'in the garden', không dùng 'on'."),
    ("A2", "library", "/ˈlaɪ.brər.i/", "noun", ["general", "daily"], "A building or room containing books and digital resources to borrow.", "thư viện", ["libraries"], "You can borrow three books from the public library.", "Bạn có thể mượn ba quyển sách từ thư viện công cộng.", ["public library", "library card", "study in the library"], "I read at library.", "I read in the library.", "Danh từ đếm được số ít cần mạo từ 'the'."),
    ("A2", "museum", "/mjuːˈziː.əm/", "noun", ["travel", "science"], "A building where objects of historical, scientific, or artistic interest are shown.", "bảo tàng", ["museums"], "The history museum displays ancient ceramics and maps.", "Bảo tàng lịch sử trưng bày đồ gốm và bản đồ cổ.", ["history museum", "visit a museum", "science museum"], "Museum opens on Tuesday.", "The museum opens on Tuesday.", "Cần mạo từ 'The' khi nói một bảo tàng cụ thể."),
    ("A2", "cinema", "/ˈsɪn.ə.mə/", "noun", ["daily"], "A building where people go to watch films on a large screen.", "rạp chiếu phim", ["cinemas"], "We went to the cinema on Friday evening.", "Chúng tôi đã đi xem phim ở rạp vào tối thứ Sáu.", ["go to the cinema", "local cinema", "cinema ticket"], "Let's go to cinema.", "Let's go to the cinema.", "Cụm cố định luôn có 'the': 'go to the cinema'."),
    ("A2", "weekend", "/ˌwiːkˈend/", "noun", ["daily"], "Saturday and Sunday, when many people do not work or go to school.", "cuối tuần", ["weekends"], "What are your plans for this weekend?", "Kế hoạch của bạn cho cuối tuần này là gì?", ["at the weekend", "this weekend", "long weekend"], "I relax in weekend.", "I relax on the weekend.", "Dùng 'at the weekend' (Anh) hoặc 'on the weekend' (Mỹ)."),
    ("A2", "holiday", "/ˈhɒl.ə.deɪ/", "noun", ["travel", "daily"], "A period of time when you do not work and often travel for rest.", "kỳ nghỉ, ngày lễ", ["holidays"], "Our family goes to the coast during the summer holiday.", "Gia đình tôi đi biển trong kỳ nghỉ hè.", ["on holiday", "summer holiday", "public holiday"], "We are in holiday.", "We are on holiday.", "Cụm chuẩn là 'be on holiday', không dùng 'in'."),
    ("A2", "celebrate", "/ˈsel.ɪ.breɪt/", "verb", ["daily"], "To do something enjoyable for a special day or event.", "ăn mừng, kỷ niệm", ["celebrates", "celebrated", "celebrating"], "People celebrate Tet with family meals and bright flowers.", "Mọi người đón Tết bằng những bữa cơm gia đình và hoa tươi rực rỡ.", ["celebrate a birthday", "celebrate success", "celebrate together"], "We celebrate for New Year.", "We celebrate the New Year.", "'celebrate' là ngoại động từ trực tiếp, không dùng 'for'."),
    ("A2", "guest", "/ɡest/", "noun", ["daily", "travel"], "A person who is invited to a home, event, or hotel.", "khách mời, du khách", ["guests"], "Hotel guests can use the gym free of charge.", "Khách lưu trú tại khách sạn có thể dùng phòng tập miễn phí.", ["hotel guest", "special guest", "welcome a guest"], "We have five guest tonight.", "We have five guests tonight.", "Cần số nhiều 'guests' sau số từ > 1."),
    ("A2", "message", "/ˈmes.ɪdʒ/", "noun", ["technology", "daily"], "A short piece of written or spoken information sent to someone.", "tin nhắn, thông điệp", ["messages"], "She sent a quick text message to confirm the time.", "Cô ấy đã gửi một tin nhắn nhanh để xác nhận giờ hẹn.", ["text message", "leave a message", "voice message"], "I received a message from you.", "I got your message.", "Cả hai đều đúng, tránh dùng 'send a message for me' khi muốn nói 'send a message to me'."),
    ("A2", "email", "/ˈiː.meɪl/", "noun", ["technology", "business"], "Messages sent electronically from one computer or phone to another.", "thư điện tử", ["emails"], "Please check your email for the meeting link.", "Vui lòng kiểm tra email của bạn để lấy đường dẫn cuộc họp.", ["send an email", "email address", "reply to an email"], "Write me an email to...", "Send me an email at...", "Dùng 'send an email to' hoặc 'email address at...'."),
    ("A2", "address", "/əˈdres/", "noun", ["daily", "business"], "The details of the place where someone lives or works.", "địa chỉ", ["addresses"], "Write your home address clearly on the parcel.", "Hãy ghi rõ địa chỉ nhà bạn lên bưu kiện.", ["home address", "email address", "delivery address"], "Tell me your address house.", "Tell me your home address.", "Cụm đúng là 'home address', không dùng 'address house'."),
    ("A2", "street", "/ˈkɒn.tækt/", "noun", ["business"], "Unused duplicate guard", [], "Unused", "Unused", [], "", "", ""),
]

# Remove accidental placeholder test row above if present and replace with clean A2+B1 entries
_EXPANSION_ENTRIES = [row for row in _EXPANSION_ENTRIES if row[1] != "street" or row[0] == "A1"]

_EXPANSION_ENTRIES.extend([
    # Remaining A2 (30 more -> total 60 A2 new)
    ("A2", "contact", "/ˈkɒn.tækt/", "noun", ["business", "daily"], "Communication with someone by speaking, writing, or meeting.", "sự liên hệ, liên lạc", ["contacts"], "Please keep in contact after you move to a new city.", "Hãy giữ liên lạc sau khi bạn chuyển đến thành phố mới nhé.", ["keep in contact", "contact details", "make contact"], "I lost contact to him.", "I lost contact with him.", "Dùng 'contact with someone', không dùng 'to'."),
    ("A2", "customer", "/ˈkʌs.tə.mər/", "noun", ["business"], "A person who buys goods or services from a shop or company.", "khách hàng", ["customers"], "Good service makes every customer feel welcome.", "Dịch vụ tốt khiến mọi khách hàng cảm thấy được chào đón.", ["regular customer", "customer service", "happy customer"], "Our customer are satisfied.", "Our customers are satisfied.", "Chủ ngữ số nhiều cần 'customers'."),
    ("A2", "service", "/ˈsɜː.vɪs/", "noun", ["business", "daily"], "Work or help that a business or organization provides to people.", "dịch vụ", ["services"], "The train service runs every fifteen minutes.", "Dịch vụ tàu hỏa chạy mỗi mười lăm phút một chuyến.", ["customer service", "public service", "room service"], "The hotel has good services.", "The hotel has good service.", "Khi nói chất lượng phục vụ nói chung dùng không đếm được 'good service'."),
    ("A2", "meeting", "/ˈmiː.tɪŋ/", "noun", ["business"], "An occasion when people come together to discuss or decide things.", "cuộc họp", ["meetings"], "Our team holds a short morning meeting on Mondays.", "Nhóm chúng tôi tổ chức một cuộc họp sáng ngắn vào các ngày thứ Hai.", ["attend a meeting", "online meeting", "hold a meeting"], "I have a meeting with him at tomorrow.", "I have a meeting with him tomorrow.", "Không dùng 'at' trước 'tomorrow'."),
    ("A2", "office", "/ˈɒf.ɪs/", "noun", ["business"], "A room or building where people work at desks using computers.", "văn phòng", ["offices"], "Her office is on the fifth floor of the building.", "Văn phòng của cô ấy nằm ở tầng năm của tòa nhà.", ["head office", "post office", "office hours"], "He works in an office room.", "He works in an office.", "Chỉ cần nói 'an office', không thêm 'room'."),
    ("A2", "company", "/ˈkʌm.pə.ni/", "noun", ["business"], "An organization that sells goods or services to make money.", "công ty", ["companies"], "He joined a software company after graduation.", "Anh ấy gia nhập một công ty phần mềm sau khi tốt nghiệp.", ["software company", "run a company", "join a company"], "There are many companys here.", "There are many companies here.", "Số nhiều đổi '-y' thành '-ies': 'companies'."),
    ("A2", "manager", "/ˈmæn.ɪ.dʒər/", "noun", ["business"], "A person who controls and organizes a team or business.", "người quản lý", ["managers"], "Speak to the store manager if you need a refund.", "Hãy trao đổi với quản lý cửa hàng nếu bạn cần hoàn tiền.", ["project manager", "store manager", "senior manager"], "She is manager of this team.", "She is the manager of this team.", "Danh từ chỉ chức vụ số ít cần mạo từ 'the/a'."),
    ("A2", "problem", "/ˈprɒb.ləm/", "noun", ["general", "technology"], "A difficult situation that needs attention or a solution.", "vấn đề, sự cố", ["problems"], "Let's solve this network problem step by step.", "Hãy giải quyết sự cố mạng này từng bước một.", ["solve a problem", "big problem", "no problem"], "It has a problem about Wi-Fi.", "There is a problem with the Wi-Fi.", "Dùng 'problem with something', không dùng 'about'."),
    ("A2", "mistake", "/mɪˈsteɪk/", "noun", ["general"], "An action or choice that is wrong or not intended.", "lỗi lầm, sai sót", ["mistakes"], "Making a mistake is normal when you practise speaking.", "Mắc lỗi là chuyện bình thường khi bạn luyện nói.", ["make a mistake", "by mistake", "spelling mistake"], "I did a mistake.", "I made a mistake.", "Collocation chuẩn luôn là 'make a mistake', không dùng 'do'."),
    ("A2", "reason", "/ˈriː.zən/", "noun", ["general"], "A cause or explanation for why something happens.", "lý do", ["reasons"], "What is the main reason for the flight delay?", "Lý do chính khiến chuyến bay bị trễ là gì?", ["main reason", "good reason", "reason for"], "The reason is because it rained.", "The reason is that it rained.", "Sau 'The reason is' dùng 'that', tránh lặp 'because'."),
    ("A2", "result", "/rɪˈzʌlt/", "noun", ["general", "science"], "Something that happens or exists because of an earlier action.", "kết quả", ["results"], "She was pleased with her English test result.", "Cô ấy hài lòng với kết quả bài kiểm tra tiếng Anh của mình.", ["test result", "final result", "as a result"], "As result, we arrived early.", "As a result, we arrived early.", "Cụm đúng là 'As a result' (có mạo từ 'a')."),
    ("A2", "lesson", "/ˈles.ən/", "noun", ["general"], "A period of time in which someone is taught a subject or skill.", "bài học", ["lessons"], "Today's lesson covers common travel phrases.", "Bài học hôm nay bao gồm các cụm từ du lịch thông dụng.", ["English lesson", "learn a lesson", "review a lesson"], "We study lesson 3 on today.", "We are studying Lesson 3 today.", "Không dùng 'on' trước 'today'."),
    ("A2", "practice", "/ˈpræk.tɪs/", "noun", ["general"], "Doing an activity regularly so that you become better at it.", "sự luyện tập, thực hành", ["practices"], "Daily listening practice helps you understand native speakers.", "Việc luyện nghe hằng ngày giúp bạn hiểu người bản ngữ.", ["daily practice", "speaking practice", "put into practice"], "Practices make perfect.", "Practice makes perfect.", "'practice' khi nói việc luyện tập chung là không đếm được."),
    ("A2", "skill", "/skɪl/", "noun", ["general", "business"], "An ability to do something well, usually gained through training.", "kỹ năng", ["skills"], "Good note-taking is a useful study skill.", "Ghi chép tốt là một kỹ năng học tập hữu ích.", ["language skill", "communication skills", "learn a skill"], "He has good skill in coding.", "He has good coding skills.", "Thường dùng số nhiều 'skills' hoặc 'a useful skill'."),
    ("A2", "hobby", "/ˈhɒb.i/", "noun", ["daily"], "An activity that you enjoy doing in your free time.", "sở thích", ["hobbies"], "Photography is a relaxing weekend hobby.", "Nhiếp ảnh là một sở thích thư giãn vào cuối tuần.", ["popular hobby", "have a hobby", "free-time hobby"], "My hobby is read books.", "My hobby is reading books.", "Sau 'hobby is' dùng danh động từ V-ing."),
    ("A2", "sport", "/spɔːt/", "noun", ["daily"], "A physical game or activity with rules and competition.", "môn thể thao", ["sports"], "Badminton is a popular sport in Vietnam.", "Cầu lông là một môn thể thao phổ biến ở Việt Nam.", ["play sport", "team sport", "water sports"], "I like playing sport games.", "I like playing sports.", "Nói ngắn gọn là 'play sports' hoặc 'play sport'."),
    ("A2", "health", "/helθ/", "noun", ["daily", "science"], "The physical and mental condition of a person's body.", "sức khỏe", [], "Good sleep and clean water support long-term health.", "Giấc ngủ ngon và nước sạch hỗ trợ sức khỏe lâu dài.", ["good health", "mental health", "health care"], "Wish you many healths.", "Wish you good health.", "'health' là danh từ không đếm được."),
    ("A2", "sleepy", "/ˈsliː.pi/", "adjective", ["daily"], "Feeling tired and ready to go to sleep.", "buồn ngủ", ["sleepier", "sleepiest"], "I felt sleepy after a long afternoon class.", "Tôi cảm thấy buồn ngủ sau một tiết học chiều kéo dài.", ["feel sleepy", "get sleepy", "look sleepy"], "I am very sleep now.", "I am very sleepy now.", "Cần tính từ 'sleepy' thay vì động từ 'sleep'."),
    ("A2", "hungry", "/ˈhʌŋ.ɡri/", "adjective", ["daily"], "Feeling that you want or need to eat food.", "đói bụng", ["hungrier", "hungriest"], "After hiking for two hours, everyone felt hungry.", "Sau hai tiếng leo núi, mọi người đều cảm thấy đói bụng.", ["feel hungry", "get hungry", "stay hungry"], "I am hunger.", "I am hungry.", "Sau 'be/feel' dùng tính từ 'hungry', không dùng danh từ 'hunger'."),
    ("A2", "thirsty", "/ˈθɜː.sti/", "adjective", ["daily"], "Feeling that you want or need to drink water.", "khát nước", ["thirstier", "thirstiest"], "Take a bottle of water so you won't get thirsty.", "Hãy mang theo chai nước để bạn không bị khát.", ["feel thirsty", "get thirsty", "thirsty for"], "I very thirsty.", "I am very thirsty.", "Cần động từ to be 'am' trước tính từ 'thirsty'."),
    ("A2", "dangerous", "/ˈdeɪn.dʒər.əs/", "adjective", ["travel", "science"], "Likely to cause harm, injury, or damage.", "nguy hiểm", [], "Swimming in rough seas during a storm is dangerous.", "Bơi ở biển động khi có bão rất nguy hiểm.", ["dangerous road", "extremely dangerous", "dangerous situation"], "It is danger to drive fast.", "It is dangerous to drive fast.", "Sau 'It is' cần tính từ 'dangerous', không dùng danh từ 'danger'."),
    ("A2", "safe", "/seɪf/", "adjective", ["travel", "technology"], "Protected from danger, risk, or harm.", "an toàn", ["safer", "safest"], "Use a strong password to keep your account safe.", "Dùng mật khẩu mạnh để giữ tài khoản của bạn an toàn.", ["feel safe", "safe place", "safe journey"], "Keep your data safety.", "Keep your data safe.", "Cấu trúc 'keep + O + adj': dùng tính từ 'safe'."),
    ("A2", "cheap", "/tʃiːp/", "adjective", ["daily", "business"], "Costing very little money compared to similar items.", "rẻ tiền, giá rẻ", ["cheaper", "cheapest"], "Taking the metro is a cheap way to cross the city.", "Đi tàu điện ngầm là một cách rẻ tiền để đi qua thành phố.", ["cheap flight", "cheap price", "dirt cheap"], "The fee is very cheap.", "The fee is very low.", "Với 'fee/price' dùng 'low'; dùng 'cheap' cho vé, món hàng, dịch vụ."),
    ("A2", "expensive", "/ɪkˈspen.sɪv/", "adjective", ["daily", "business"], "Costing a lot of money.", "đắt đỏ", [], "Staying right next to the airport can be expensive.", "Ở ngay cạnh sân bay có thể khá đắt đỏ.", ["too expensive", "expensive taste", "more expensive"], "This phone is very cost.", "This phone is very expensive.", "Dùng tính từ 'expensive', không dùng 'very cost'."),
    ("A2", "noisy", "/ˈnɔɪ.zi/", "adjective", ["daily", "travel"], "Making a lot of loud or unpleasant sound.", "ồn ào", ["noisier", "noisiest"], "It is hard to study in a noisy coffee shop.", "Thật khó để học bài trong một quán cà phê ồn ào.", ["noisy street", "get noisy", "noisy neighbours"], "The room is very noise.", "The room is very noisy.", "Cần tính từ 'noisy', không dùng danh từ 'noise'."),
    ("A2", "quiet", "/ˈkwaɪ.ət/", "adjective", ["daily"], "Making very little or no noise; peaceful.", "yên tĩnh, ít nói", ["quieter", "quietest"], "Please keep quiet inside the reading room.", "Vui lòng giữ yên lặng trong phòng đọc sách.", ["keep quiet", "quiet street", "be quiet"], "Please be quite!", "Please be quiet!", "Phân biệt chính tả 'quiet' (yên tĩnh) và 'quite' (khá là)."),
    ("A2", "popular", "/ˈpɒp.jə.lər/", "adjective", ["general", "daily"], "Liked or enjoyed by a large number of people.", "phổ biến, được yêu thích", [], "Mobile learning apps are popular with young learners.", "Các ứng dụng học trên điện thoại rất được người học trẻ yêu thích.", ["popular with", "popular choice", "become popular"], "This song is popular to teens.", "This song is popular with teens.", "Dùng 'popular with/among' khi nói được nhóm người nào yêu thích."),
    ("A2", "famous", "/ˈfeɪ.məs/", "adjective", ["travel", "general"], "Known about by many people in many places.", "nổi tiếng", [], "Hoi An is famous for its ancient streets and lanterns.", "Hội An nổi tiếng với những con phố cổ và đèn lồng.", ["famous for", "become famous", "world famous"], "Ha Long Bay is famous of its caves.", "Ha Long Bay is famous for its caves.", "Tính từ 'famous' đi với giới từ 'for', không dùng 'of'."),
    ("A2", "interesting", "/ˈɪn.trə.stɪŋ/", "adjective", ["general"], "Holding your attention because it is unusual, exciting, or useful.", "thú vị", [], "The science exhibition had several interesting experiments.", "Triển lãm khoa học có nhiều thí nghiệm thú vị.", ["interesting idea", "find it interesting", "look interesting"], "I am interesting in history.", "I am interested in history.", "Diễn tả cảm xúc của người dùng 'interested', còn mô tả sự vật dùng 'interesting'."),
    ("A2", "exciting", "/ɪkˈsaɪ.tɪŋ/", "adjective", ["travel", "general"], "Making you feel happy, eager, and full of energy.", "hào hứng, sôi động", [], "Starting a new language course is an exciting step.", "Bắt đầu một khóa học ngoại ngữ mới là một bước đi đầy hào hứng.", ["exciting news", "exciting trip", "sound exciting"], "We are exciting about the trip.", "We are excited about the trip.", "Cảm xúc của người là 'excited', tính chất sự việc là 'exciting'."),

    # === B1 Expansion (50) ===
    ("B1", "schedule", "/ˈʃed.juːl/", "noun", ["business", "daily"], "A plan that lists times when tasks, classes, or trips will happen.", "lịch trình, thời khóa biểu", ["schedules"], "Check the weekly schedule before booking an extra session.", "Hãy kiểm tra lịch trình tuần trước khi đặt thêm buổi học.", ["ahead of schedule", "behind schedule", "busy schedule"], "We are on the schedule.", "We are on schedule.", "Thành ngữ chuẩn là 'on schedule' (đúng tiến độ), không có 'the'."),
    ("B1", "deadline", "/ˈded.laɪn/", "noun", ["business"], "A specific time or date by which something must be finished.", "hạn chót", ["deadlines"], "We worked together to meet Friday's project deadline.", "Chúng tôi đã phối hợp để kịp hạn chót dự án vào thứ Sáu.", ["meet a deadline", "miss a deadline", "tight deadline"], "The deadline is until Monday.", "The deadline is Monday.", "Nói 'The deadline is Monday' hoặc 'by Monday', không dùng 'until'."),
    ("B1", "project", "/ˈprɒdʒ.ekt/", "noun", ["business", "technology"], "A planned piece of work designed to achieve a specific result.", "dự án", ["projects"], "Our engineering team launched a new vocabulary project.", "Nhóm kỹ thuật của chúng tôi đã khởi động một dự án từ vựng mới.", ["work on a project", "group project", "launch a project"], "We are doing a project about AI.", "We are working on a project about AI.", "Dùng 'work on a project' nghe tự nhiên hơn 'do a project'."),
    ("B1", "report", "/rɪˈpɔːt/", "noun", ["business", "science"], "A written or spoken account describing findings, progress, or events.", "bản báo cáo", ["reports"], "The monthly report summarizes user progress and accuracy.", "Báo cáo tháng tóm tắt tiến độ và độ chính xác của người dùng.", ["write a report", "annual report", "submit a report"], "She wrote a report of the sales.", "She wrote a report on the sales.", "Dùng 'report on + chủ đề', không dùng 'of'."),
    ("B1", "salary", "/ˈsæl.ər.i/", "noun", ["business"], "A fixed amount of money paid regularly to an employee for work.", "tiền lương tháng/năm", ["salaries"], "The job offers a competitive starting salary and training.", "Công việc mang lại mức lương khởi điểm cạnh tranh và đào tạo.", ["high salary", "monthly salary", "earn a salary"], "He receives a big salary.", "He earns a high salary.", "Với 'salary' dùng tính từ 'high/low', không dùng 'big/small'."),
    ("B1", "career", "/kəˈrɪər/", "noun", ["business"], "A job or profession that a person does for a long period of life.", "sự nghiệp", ["careers"], "Fluent English can open doors to an international career.", "Tiếng Anh trôi chảy có thể mở ra cánh cửa cho một sự nghiệp quốc tế.", ["career path", "career goal", "build a career"], "She wants to change her career job.", "She wants to change her career.", "Không ghép dư từ 'career job'."),
    ("B1", "colleague", "/ˈkɒl.iːɡ/", "noun", ["business"], "A person with whom you work in the same organization or team.", "đồng nghiệp", ["colleagues"], "She asked a colleague to review the presentation slides.", "Cô ấy nhờ một đồng nghiệp xem lại các trang trình chiếu.", ["work colleague", "former colleague", "helpful colleague"], "He is my colleague at school.", "He is my classmate at school.", "'colleague' dùng trong công việc; ở trường học dùng 'classmate'."),
    ("B1", "interview", "/ˈɪn.tə.vjuː/", "noun", ["business"], "A formal meeting where someone asks questions to assess a candidate.", "buổi phỏng vấn", ["interviews"], "Prepare clear examples before your job interview.", "Hãy chuẩn bị các ví dụ rõ ràng trước buổi phỏng vấn xin việc.", ["job interview", "attend an interview", "conduct an interview"], "I have an interview of a job.", "I have a job interview.", "Dùng 'job interview' hoặc 'interview for a job'."),
    ("B1", "client", "/ˈklaɪ.ənt/", "noun", ["business"], "A person or organization that pays for professional services.", "khách hàng (dịch vụ)", ["clients"], "The design agency met its new client on Tuesday.", "Công ty thiết kế đã gặp khách hàng mới vào thứ Ba.", ["potential client", "client meeting", "serve a client"], "A shop client bought bread.", "A shop customer bought bread.", "Mua hàng lẻ ở cửa hàng dùng 'customer'; dùng dịch vụ chuyên nghiệp dùng 'client'."),
    ("B1", "budget", "/ˈbʌdʒ.ɪt/", "noun", ["business", "daily"], "A plan of how much money can be spent over a period.", "ngân sách", ["budgets"], "We kept travel expenses well within the team budget.", "Chúng tôi giữ chi phí đi lại nằm gọn trong ngân sách của nhóm.", ["on a budget", "within budget", "annual budget"], "It is out of our budgets.", "It is over budget.", "Cụm chuẩn là 'over budget' hoặc 'within budget'."),
    ("B1", "research", "/rɪˈsɜːtʃ/", "noun", ["science", "technology"], "Careful study to discover new facts or test ideas.", "nghiên cứu", [], "Recent research shows that spaced repetition improves memory.", "Nghiên cứu gần đây cho thấy lặp lại ngắt quãng cải thiện trí nhớ.", ["do research", "scientific research", "conduct research"], "They made many researches.", "They conducted a lot of research.", "'research' không đếm được và đi với 'do/conduct', không dùng 'make'."),
    ("B1", "experiment", "/ɪkˈsper.ɪ.mənt/", "noun", ["science"], "A scientific test done to learn what happens under certain conditions.", "thí nghiệm", ["experiments"], "Students carried out a simple water experiment in class.", "Học sinh đã thực hiện một thí nghiệm nước đơn giản trên lớp.", ["conduct an experiment", "science experiment", "test an experiment"], "We did an experiment about light.", "We conducted an experiment on light.", "Dùng 'conduct/carry out an experiment on'."),
    ("B1", "energy", "/ˈen.ə.dʒi/", "noun", ["science", "technology"], "Power used to run machines, or physical strength to stay active.", "năng lượng", ["energies"], "Solar panels turn sunlight into clean electrical energy.", "Tấm pin mặt trời biến ánh nắng thành năng lượng điện sạch.", ["renewable energy", "save energy", "full of energy"], "We need more energies.", "We need more energy.", "Khi chỉ năng lượng hoặc sức lực, 'energy' là không đếm được."),
    ("B1", "environment", "/ɪnˈvaɪ.rən.mənt/", "noun", ["science", "daily"], "The natural world of land, water, air, plants, and animals.", "môi trường", ["environments"], "Reducing plastic waste helps protect the marine environment.", "Giảm rác thải nhựa giúp bảo vệ môi trường biển.", ["protect the environment", "natural environment", "learning environment"], "We must protect environment.", "We must protect the environment.", "Khi nói môi trường tự nhiên chung luôn dùng 'the environment'."),
    ("B1", "climate", "/ˈklaɪ.mət/", "noun", ["science", "travel"], "The usual weather conditions of a region over a long time.", "khí hậu", ["climates"], "The mountain town has a cool climate throughout the year.", "Thị trấn miền núi có khí hậu mát mẻ quanh năm.", ["climate change", "tropical climate", "mild climate"], "Today's climate is rainy.", "Today's weather is rainy.", "Tình trạng nắng mưa theo ngày dùng 'weather'; 'climate' chỉ khí hậu dài hạn."),
    ("B1", "nature", "/ˈneɪ.tʃər/", "noun", ["science", "travel"], "All the plants, animals, mountains, and oceans not made by humans.", "thiên nhiên, bản chất", ["natures"], "Spending time in nature helps reduce daily stress.", "Dành thời gian giữa thiên nhiên giúp giảm căng thẳng hằng ngày.", ["mother nature", "back to nature", "in nature"], "I love the nature.", "I love nature.", "Khi nói thiên nhiên nói chung không dùng mạo từ 'the'."),
    ("B1", "planet", "/ˈplæn.ɪt/", "noun", ["science"], "A large round object in space that moves around a star.", "hành tinh", ["planets"], "Earth is the third planet from the sun.", "Trái Đất là hành tinh thứ ba tính từ Mặt Trời.", ["save the planet", "distant planet", "our planet"], "We live on a planet Earth.", "We live on planet Earth.", "Không dùng 'a' trước 'planet Earth'."),
    ("B1", "software", "/ˈsɒft.weər/", "noun", ["technology", "business"], "Programs and instructions that tell a computer what to do.", "phần mềm", [], "Update your software regularly to fix security issues.", "Cập nhật phần mềm thường xuyên để khắc phục lỗi bảo mật.", ["open-source software", "install software", "software engineer"], "We bought two new softwares.", "We bought two new software programs.", "'software' là danh từ không đếm được, không thêm '-s'."),
    ("B1", "internet", "/ˈɪn.tə.net/", "noun", ["technology", "daily"], "The global system of connected computer networks sharing information.", "mạng internet", [], "Millions of learners use the internet to practise listening.", "Hàng triệu người học sử dụng internet để luyện nghe.", ["on the internet", "internet access", "high-speed internet"], "I found it in internet.", "I found it on the internet.", "Luôn dùng 'on the internet' (có 'on' và 'the')."),
    ("B1", "device", "/dɪˈvaɪs/", "noun", ["technology"], "A piece of equipment designed to do a particular job.", "thiết bị", ["devices"], "You can sync your flashcards across every mobile device.", "Bạn có thể đồng bộ thẻ ghi nhớ trên mọi thiết bị di động.", ["mobile device", "smart device", "electronic device"], "This is a useful devise.", "This is a useful device.", "Danh từ là 'device' (chữ c), còn 'devise' (chữ s) là động từ."),
    ("B1", "network", "/ˈnet.wɜːk/", "noun", ["technology", "business"], "A connected group of computers, people, or transport lines.", "mạng lưới", ["networks"], "A stable Wi-Fi network is essential for live classes.", "Mạng Wi-Fi ổn định rất cần thiết cho các lớp học trực tuyến.", ["social network", "Wi-Fi network", "support network"], "My network is broken.", "My network connection is down.", "Nói 'the network is down' khi mạng mất kết nối."),
    ("B1", "password", "/ˈpɑːs.wɜːd/", "noun", ["technology"], "A secret sequence of letters and numbers needed to access an account.", "mật khẩu", ["passwords"], "Never share your account password with anyone.", "Không bao giờ chia sẻ mật khẩu tài khoản của bạn với bất kỳ ai.", ["strong password", "reset password", "enter a password"], "I forgot password.", "I forgot my password.", "Danh từ đếm được số ít cần từ sở hữu hoặc mạo từ."),
    ("B1", "update", "/ʌpˈdeɪt/", "verb", ["technology", "business"], "To add the newest information or features to something.", "cập nhật", ["updates", "updated", "updating"], "Please update the app to get the latest vocabulary pack.", "Vui lòng cập nhật ứng dụng để nhận bộ từ vựng mới nhất.", ["update regularly", "software update", "keep updated"], "I updated about the file.", "I updated the file.", "'update' là ngoại động từ trực tiếp, không dùng 'about'."),
    ("B1", "download", "/ˌdaʊnˈləʊd/", "verb", ["technology"], "To copy files or programs from the internet onto your device.", "tải xuống", ["downloads", "downloaded", "downloading"], "You can download the study guide for offline reading.", "Bạn có thể tải tài liệu học xuống để đọc ngoại tuyến.", ["download a file", "free download", "download speed"], "Download the audio to the web.", "Download the audio from the web.", "Tải về dùng 'download from'; đưa lên mạng dùng 'upload to'."),
    ("B1", "upload", "/ʌpˈləʊd/", "verb", ["technology"], "To transfer files or data from your device to a remote server.", "tải lên", ["uploads", "uploaded", "uploading"], "Admins can upload a verified CSV file for review.", "Quản trị viên có thể tải lên tệp CSV đã xác minh để duyệt.", ["upload a file", "upload speed", "upload to the server"], "Upload the photo from the site.", "Upload the photo to the site.", "Đưa dữ liệu lên dùng 'upload to', không dùng 'from'."),
    ("B1", "improve", "/ɪmˈpruːv/", "verb", ["general"], "To become better or make something better.", "cải thiện", ["improves", "improved", "improving"], "Daily reading will steadily improve your vocabulary.", "Đọc sách hằng ngày sẽ cải thiện vốn từ vựng của bạn một cách đều đặn.", ["improve skills", "room to improve", "steadily improve"], "I want to improve up my English.", "I want to improve my English.", "Không thêm 'up' sau 'improve'."),
    ("B1", "increase", "/ɪnˈkriːs/", "verb", ["business", "science"], "To become larger in number, amount, or level.", "tăng lên", ["increases", "increased", "increasing"], "Consistent review helps increase long-term retention.", "Ôn tập đều đặn giúp tăng khả năng ghi nhớ dài hạn.", ["increase by", "steadily increase", "increase awareness"], "Sales increased to 10%.", "Sales increased by 10%.", "Chỉ mức tăng thêm dùng 'increase by + %'; chỉ mức đạt tới dùng 'increase to'."),
    ("B1", "reduce", "/rɪˈdjuːs/", "verb", ["science", "business"], "To make something smaller in size, amount, or cost.", "cắt giảm, giảm bớt", ["reduces", "reduced", "reducing"], "Turning off unused lights helps reduce electricity costs.", "Tắt đèn không dùng đến giúp giảm chi phí tiền điện.", ["reduce waste", "reduce risk", "reduce costs"], "We must reduce down pollution.", "We must reduce pollution.", "Không dùng 'down' sau 'reduce'."),
    ("B1", "protect", "/prəˈtekt/", "verb", ["science", "technology"], "To keep someone or something safe from harm or damage.", "bảo vệ", ["protects", "protected", "protecting"], "Encryption helps protect learner data on the server.", "Mã hóa giúp bảo vệ dữ liệu người học trên máy chủ.", ["protect from", "protect the environment", "protect privacy"], "Protect your eyes with the sun.", "Protect your eyes from the sun.", "Dùng 'protect A from/against B'."),
    ("B1", "discover", "/dɪˈskʌv.ər/", "verb", ["science", "travel"], "To find information, a place, or a fact for the first time.", "khám phá, phát hiện", ["discovers", "discovered", "discovering"], "Learners often discover new idioms while reading stories.", "Người học thường khám phá ra thành ngữ mới khi đọc truyện.", ["discover a talent", "newly discovered", "discover how"], "Columbus invented America.", "Columbus discovered America.", "Phân biệt 'discover' (tìm ra cái đã có) và 'invent' (phát minh cái chưa từng có)."),
    ("B1", "invent", "/ɪnˈvent/", "verb", ["science", "technology"], "To create or design something that has never existed before.", "phát minh", ["invents", "invented", "inventing"], "Tim Berners-Lee invented the World Wide Web in 1989.", "Tim Berners-Lee đã phát minh ra World Wide Web vào năm 1989.", ["invent a machine", "newly invented", "invent a story"], "Who discovered the telephone?", "Who invented the telephone?", "Thiết bị/công nghệ mới dùng 'invent', không dùng 'discover'."),
    ("B1", "create", "/kriˈeɪt/", "verb", ["technology", "business"], "To make something new exist or happen.", "tạo ra, sáng tạo", ["creates", "created", "creating"], "You can create custom decks for travel and business words.", "Bạn có thể tạo bộ thẻ riêng cho từ vựng du lịch và kinh doanh.", ["create a deck", "create an account", "create opportunities"], "Let's create up a plan.", "Let's create a plan.", "Không thêm 'up' sau 'create'."),
    ("B1", "organize", "/ˈɔː.ɡə.naɪz/", "verb", ["business", "daily"], "To arrange things neatly or plan an activity carefully.", "tổ chức, sắp xếp", ["organizes", "organized", "organizing"], "Use topic tags to organize your study notes effectively.", "Hãy dùng thẻ chủ đề để sắp xếp ghi chú học tập hiệu quả.", ["organize a meeting", "well organized", "organize files"], "She is very organize.", "She is very organized.", "Miêu tả tính cách gọn gàng dùng tính từ 'organized'."),
    ("B1", "connect", "/kəˈnekt/", "verb", ["technology", "general"], "To join two or more things or people together.", "kết nối", ["connects", "connected", "connecting"], "Connect your headphones before starting the listening test.", "Hãy kết nối tai nghe trước khi bắt đầu bài kiểm tra nghe.", ["connect to Wi-Fi", "stay connected", "connect with people"], "Connect the printer with power.", "Connect the printer to the power supply.", "Dùng 'connect to' khi kết nối thiết bị/mạng."),
    ("B1", "require", "/rɪˈkwaɪər/", "verb", ["business", "general"], "To need something or make something necessary by rule.", "đòi hỏi, yêu cầu", ["requires", "required", "requiring"], "Publishing new words requires verified source attribution.", "Việc xuất bản từ mới đòi hỏi nguồn trích dẫn đã được xác minh.", ["require approval", "require effort", "strictly required"], "This task requires us finish early.", "This task requires us to finish early.", "Cấu trúc bị động/chủ động với tân ngữ là 'require someone to V'."),
    ("B1", "support", "/səˈpɔːt/", "verb", ["business", "general"], "To help or encourage someone, or provide evidence for an idea.", "hỗ trợ, ủng hộ", ["supports", "supported", "supporting"], "Clear examples support better understanding of abstract words.", "Ví dụ rõ ràng hỗ trợ việc hiểu tốt hơn các từ trừu tượng.", ["support a team", "technical support", "support an idea"], "Thank you for support me.", "Thank you for supporting me.", "Sau giới từ 'for' phải dùng V-ing 'supporting'."),
    ("B1", "encourage", "/ɪnˈkʌr.ɪdʒ/", "verb", ["general"], "To give someone confidence or hope to do something.", "khuyến khích, động viên", ["encourages", "encouraged", "encouraging"], "Teachers encourage learners to speak without fearing mistakes.", "Giáo viên khuyến khích người học nói mà không sợ mắc lỗi.", ["encourage someone to", "strongly encourage", "encouraging words"], "She encouraged me trying again.", "She encouraged me to try again.", "Dùng 'encourage someone to V', không dùng V-ing."),
    ("B1", "suggest", "/səˈdʒest/", "verb", ["general", "business"], "To mention an idea or plan for other people to think about.", "gợi ý, đề xuất", ["suggests", "suggested", "suggesting"], "I suggest reviewing missed words before starting a new round.", "Tôi gợi ý ôn lại những từ đã sai trước khi bắt đầu vòng mới.", ["suggest doing", "suggest a solution", "strongly suggest"], "He suggested me to take a break.", "He suggested taking a break.", "'suggest' không đi với 'someone to V'; dùng 'suggest V-ing' hoặc 'suggest that someone V'."),
    ("B1", "describe", "/dɪˈskraɪb/", "verb", ["general"], "To say or write what someone or something is like.", "miêu tả, mô tả", ["describes", "described", "describing"], "Describe your favourite childhood trip in five sentences.", "Hãy miêu tả chuyến đi tuổi thơ yêu thích của bạn trong năm câu.", ["describe clearly", "describe how", "hard to describe"], "Describe me your hometown.", "Describe your hometown to me.", "Dùng 'describe something to someone', không dùng 'describe someone something'."),
    ("B1", "prefer", "/prɪˈfɜːr/", "verb", ["general"], "To like one thing or person better than another.", "thích hơn, ưu tiên hơn", ["prefers", "preferred", "preferring"], "I prefer studying in the quiet morning rather than late at night.", "Tôi thích học vào buổi sáng yên tĩnh hơn là đêm muộn.", ["prefer A to B", "prefer to do", "strongly prefer"], "I prefer tea than coffee.", "I prefer tea to coffee.", "Cấu trúc so sánh của 'prefer' là 'prefer A to B', không dùng 'than'."),
    ("B1", "available", "/əˈveɪ.lə.bəl/", "adjective", ["business", "technology"], "Ready to be used, bought, or met.", "có sẵn, rảnh rỗi", [], "Audio playback is available for every verified word.", "Tính năng phát âm thanh có sẵn cho mọi từ đã được xác minh.", ["widely available", "available online", "become available"], "Is this seat available to sit?", "Is this seat available?", "Không cần thêm 'to sit' thừa sau 'available'."),
    ("B1", "accurate", "/ˈæk.jə.rət/", "adjective", ["science", "technology"], "Correct and exact without any mistakes.", "chính xác", [], "An accurate translation matches the meaning in context.", "Một bản dịch chính xác phải khớp với nghĩa trong ngữ cảnh.", ["accurate data", "highly accurate", "accurate translation"], "This clock is accuracy.", "This clock is accurate.", "Cần tính từ 'accurate', không dùng danh từ 'accuracy'."),
    ("B1", "reliable", "/rɪˈlaɪ.ə.bəl/", "adjective", ["technology", "business"], "Able to be trusted to work well or behave honestly.", "đáng tin cậy", [], "Use reliable dictionaries when checking CEFR word levels.", "Hãy sử dụng các từ điển đáng tin cậy khi kiểm tra cấp độ CEFR của từ.", ["reliable source", "reliable data", "highly reliable"], "He is very rely.", "He is very reliable.", "Tính từ là 'reliable', không dùng động từ 'rely'."),
    ("B1", "useful", "/ˈjuːs.fəl/", "adjective", ["general"], "Helpful for doing or achieving something.", "hữu ích", [], "Learning common collocations is useful for natural writing.", "Học các cụm từ kết hợp thông dụng rất hữu ích cho việc viết tự nhiên.", ["useful tip", "prove useful", "useful tool"], "This app is very use.", "This app is very useful.", "Cần tính từ 'useful'."),
    ("B1", "necessary", "/ˈnes.ə.ser.i/", "adjective", ["general", "business"], "Needed in order to achieve a particular result.", "cần thiết", [], "Daily practice is necessary to build speaking fluency.", "Luyện tập hằng ngày là cần thiết để xây dựng sự trôi chảy khi nói.", ["if necessary", "necessary step", "make necessary"], "It is necessary that you are on time.", "It is necessary for you to be on time.", "Chú ý chính tả: một chữ 'c', hai chữ 's' ('necessary')."),
    ("B1", "similar", "/ˈsɪm.ɪ.lər/", "adjective", ["general", "science"], "Almost the same as something else, though not identical.", "tương tự, giống nhau", [], "The two English words look similar but carry different tones.", "Hai từ tiếng Anh này trông tương tự nhau nhưng mang sắc thái khác nhau.", ["similar to", "very similar", "similar meaning"], "Your bag is similar with mine.", "Your bag is similar to mine.", "'similar' luôn đi với giới từ 'to', không dùng 'with'."),
    ("B1", "different", "/ˈdɪf.ər.ənt/", "adjective", ["general"], "Not the same as another person or thing.", "khác biệt", [], "Each CEFR level tests a different range of vocabulary.", "Mỗi cấp độ CEFR kiểm tra một dải từ vựng khác nhau.", ["different from", "completely different", "make a difference"], "This answer is different than yours.", "This answer is different from yours.", "Trong văn chuẩn ưu tiên 'different from'."),
    ("B1", "destination", "/ˌdes.tɪˈneɪ.ʃən/", "noun", ["travel"], "The place to which someone or something is going or being sent.", "điểm đến", ["destinations"], "Da Lat is a favourite weekend destination for local travellers.", "Đà Lạt là điểm đến cuối tuần yêu thích của du khách trong nước.", ["tourist destination", "final destination", "reach a destination"], "Our destination is to Da Nang.", "Our destination is Da Nang.", "Không dùng 'to' giữa 'is' và tên điểm đến."),
    ("B1", "route", "/ruːt/", "noun", ["travel", "technology"], "A particular way or direction taken to get from one place to another.", "tuyến đường, lộ trình", ["routes"], "The bus follows a scenic route along the coast.", "Xe buýt đi theo một tuyến đường đẹp dọc bờ biển.", ["bus route", "direct route", "plan a route"], "We took a short root.", "We took a short route.", "Phân biệt chính tả 'route' (tuyến đường) và 'root' (gốc rễ)."),
    ("B1", "transport", "/ˈtræn.spɔːt/", "noun", ["travel", "business"], "A system of vehicles such as buses and trains for moving people or goods.", "giao thông, vận tải", ["transports"], "Electric buses make public transport quieter and cleaner.", "Xe buýt điện giúp giao thông công cộng êm ái và sạch hơn.", ["public transport", "air transport", "means of transport"], "I use public transports.", "I use public transport.", "'public transport' là danh từ không đếm được."),
    # --- B2 (20 curated expansion candidates) ---
    ("B2", "accumulate", "/əˈkjuː.mjə.leɪt/", "verb", ["business", "science"], "To gradually collect or build up a larger amount over time.", "tích lũy, gom góp dần", ["accumulates", "accumulated", "accumulating"], "Students accumulate practical vocabulary by reading diverse articles every week.", "Học viên tích lũy vốn từ vựng thực tế bằng cách đọc đa dạng bài viết mỗi tuần.", ["accumulate experience", "accumulate debt", "accumulate evidence"], "We accumulate up many notes quickly.", "We accumulate many notes quickly.", "'accumulate' là ngoại động từ trực tiếp, không đi với 'up'."),
    ("B2", "ambiguous", "/æmˈbɪɡ.ju.əs/", "adjective", ["general", "science"], "Open to more than one interpretation because the meaning is unclear.", "mơ hồ, đa nghĩa", ["more ambiguous", "most ambiguous"], "An ambiguous contract clause can delay agreement between partner companies.", "Một điều khoản hợp đồng mơ hồ có thể làm chậm thỏa thuận giữa các công ty đối tác.", ["ambiguous statement", "deliberately ambiguous", "remain ambiguous"], "Her reply was ambiguous to understand clearly.", "Her reply was too ambiguous to interpret clearly.", "Dùng 'too ambiguous to...' hoặc mô tả rõ sự thiếu mạch lạc."),
    ("B2", "anticipate", "/ænˈtɪs.ɪ.peɪt/", "verb", ["business", "daily"], "To expect or predict a future event and prepare for it early.", "dự đoán, lường trước", ["anticipates", "anticipated", "anticipating"], "Project planners anticipate seasonal traffic spikes well before December.", "Người lập kế hoạch dự án lường trước sự tăng đột biến lưu lượng theo mùa trước tháng Mười Hai.", ["anticipate needs", "anticipate problems", "eagerly anticipate"], "We anticipate to finish tomorrow.", "We anticipate finishing tomorrow.", "Sau 'anticipate' dùng V-ing hoặc mệnh đề 'that', không dùng 'to V'."),
    ("B2", "arbitrary", "/ˈɑː.bɪ.trər.i/", "adjective", ["general", "business"], "Based on personal preference or chance rather than clear reasoning.", "tùy tiện, võ đoán", ["more arbitrary", "most arbitrary"], "Reviewers rejected the arbitrary deadline because no workload data supported it.", "Người đánh giá bác bỏ hạn chót tùy tiện vì không có dữ liệu khối lượng công việc nào ủng hộ.", ["arbitrary decision", "completely arbitrary", "seem arbitrary"], "The rule feels arbitrary for fair reasons.", "The rule feels arbitrary rather than reasoned.", "'arbitrary' trái nghĩa với quy tắc có căn cứ rõ ràng."),
    ("B2", "coherent", "/kəʊˈhɪə.rənt/", "adjective", ["general", "science"], "Logical, well organized, and easy for readers or listeners to follow.", "mạch lạc, chặt chẽ", ["more coherent", "most coherent"], "Her presentation offered a coherent roadmap from user feedback to final launch.", "Bài thuyết trình của cô ấy đưa ra lộ trình mạch lạc từ phản hồi người dùng đến ngày ra mắt.", ["coherent argument", "coherent strategy", "logically coherent"], "The essay is coherent in flow.", "The essay presents a coherent flow of ideas.", "Kết hợp tự nhiên với 'argument', 'strategy', 'plan', 'narrative'."),
    ("B2", "compatible", "/kəmˈpæt.ə.bəl/", "adjective", ["technology", "general"], "Able to work smoothly together without technical conflict or mismatch.", "tương thích, phù hợp", ["more compatible", "most compatible"], "Check whether the audio plugin is compatible with your browser version.", "Hãy kiểm tra xem tiện ích âm thanh có tương thích với phiên bản trình duyệt của bạn không.", ["compatible with", "mutually compatible", "backward compatible"], "This file is compatible to the system.", "This file is compatible with the system.", "Luôn dùng giới từ 'with' sau 'compatible'."),
    ("B2", "compensate", "/ˈkɒm.pən.seɪt/", "verb", ["business", "daily"], "To balance out a loss, weakness, or inconvenience with something positive.", "bù đắp, bồi thường", ["compensates", "compensated", "compensating"], "Clear visual cues help compensate for fast spoken dialogue in study videos.", "Chỉ dẫn trực quan rõ ràng giúp bù đắp cho lời thoại nói nhanh trong video học tập.", ["compensate for", "compensate losses", "adequately compensate"], "They compensated the delay by bonus.", "They compensated for the delay with extra support.", "Khi mang nghĩa 'bù đắp cho', dùng 'compensate for + noun'."),
    ("B2", "complement", "/ˈkɒm.plɪ.ment/", "verb", ["general", "business"], "To add an element that enhances or completes another thing well.", "bổ sung, làm hoàn chỉnh thêm", ["complements", "complemented", "complementing"], "Spaced repetition flashcards complement live speaking sessions effectively.", "Thẻ ghi nhớ lặp lại ngắt quãng bổ trợ hiệu quả cho các buổi luyện nói trực tiếp.", ["complement each other", "perfectly complement", "complement existing skills"], "Red scarves compliment navy coats nicely.", "Red scarves complement navy coats nicely.", "Phân biệt 'complement' (bổ trợ hoàn chỉnh) với 'compliment' (khen ngợi)."),
    ("B2", "conceive", "/kənˈsiːv/", "verb", ["business", "science"], "To form a new idea, plan, or design in the mind.", "hình thành ý tưởng, mường tượng", ["conceives", "conceived", "conceiving"], "The engineering team conceived a modular layout before writing interface code.", "Nhóm kỹ sư đã hình thành bố cục mô-đun trước khi viết mã giao diện.", ["conceive an idea", "hard to conceive", "originally conceived"], "I cannot conceive how could it run.", "I cannot conceive how it could run.", "Trong câu gián tiếp sau 'conceive how', giữ trật tự chủ ngữ trước động từ."),
    ("B2", "concurrent", "/kənˈkʌr.ənt/", "adjective", ["technology", "business"], "Happening or running at the same time in parallel.", "đồng thời, song song", ["more concurrent", "most concurrent"], "Two concurrent workshops let learners choose grammar review or pronunciation coaching.", "Hai hội thảo diễn ra đồng thời cho phép người học chọn ôn ngữ pháp hoặc luyện phát âm.", ["concurrent users", "concurrent sessions", "concurrently run"], "Three tasks ran concurrent together.", "Three tasks ran concurrently.", "Trạng từ bổ nghĩa động từ dùng 'concurrently', tính từ bổ nghĩa danh từ dùng 'concurrent'."),
    ("B2", "conform", "/kənˈfɔːm/", "verb", ["business", "general"], "To follow established standards, rules, or shared conventions.", "tuân thủ, phù hợp chuẩn", ["conforms", "conformed", "conforming"], "Every staging record must conform to strict UTF-8 and schema validation checks.", "Mọi bản ghi staging phải tuân thủ nghiêm ngặt các kiểm tra UTF-8 và cấu trúc dữ liệu.", ["conform to standards", "conform to rules", "strictly conform"], "All entries conform with the schema.", "All entries conform to the schema.", "Trong văn phong chuẩn mực, dùng 'conform to' hơn 'conform with'."),
    ("B2", "consecutive", "/kənˈsek.jə.tɪv/", "adjective", ["daily", "business"], "Following continuously one after another without interruption.", "liên tiếp, nối tiếp nhau", ["more consecutive", "most consecutive"], "Completing seven consecutive study days unlocks the winter streak badge.", "Hoàn thành bảy ngày học liên tiếp sẽ mở khóa huy hiệu chuỗi mùa đông.", ["consecutive days", "three consecutive wins", "in consecutive weeks"], "She practiced five consecutive day.", "She practiced for five consecutive days.", "Sau số đếm > 1 với 'consecutive', danh từ đếm được luôn ở số nhiều."),
    ("B2", "consolidate", "/kənˈsɒl.ɪ.deɪt/", "verb", ["business", "general"], "To combine smaller parts into a stronger, unified whole or reinforce knowledge.", "củng cố, hợp nhất", ["consolidates", "consolidated", "consolidating"], "Short weekend quizzes consolidate vocabulary learned during busy weekdays.", "Bài kiểm tra ngắn cuối tuần giúp củng cố từ vựng đã học trong các ngày bận rộn.", ["consolidate knowledge", "consolidate gains", "consolidate systems"], "Let us consolidate together our notes.", "Let us consolidate our notes.", "'consolidate' đã bao hàm ý hợp nhất nên không cần thêm 'together'."),
    ("B2", "contaminate", "/kənˈtæm.ɪ.neɪt/", "verb", ["science", "daily"], "To make water, air, food, or data impure by introducing harmful elements.", "làm ô nhiễm, làm nhiễm bẩn", ["contaminates", "contaminated", "contaminating"], "Unvalidated scrapes can contaminate an educational dataset with noisy symbols.", "Dữ liệu thu thập chưa kiểm chứng có thể làm nhiễm nhiễu kho dữ liệu học tập.", ["contaminate water", "risk contaminating", "heavily contaminated"], "Smoke contaminated the clean sky badly.", "Emissions contaminated the groundwater supply.", "Thường dùng với nguồn nước, đất, thực phẩm hoặc mẫu thí nghiệm."),
    ("B2", "contemplate", "/ˈkɒn.təm.pleɪt/", "verb", ["general", "daily"], "To think deeply and carefully about a choice or possibility.", "nghiền ngẫm, cân nhắc kỹ", ["contemplates", "contemplated", "contemplating"], "Many graduates contemplate studying abroad after reaching strong C1 fluency.", "Nhiều sinh viên tốt nghiệp cân nhắc du học sau khi đạt độ trôi chảy C1 vững vàng.", ["contemplate a move", "quietly contemplate", "contemplate leaving"], "She contemplated to switch teams.", "She contemplated switching teams.", "Sau 'contemplate' dùng danh từ hoặc V-ing, không dùng 'to V'."),
    ("B2", "contradict", "/ˌkɒn.trəˈdɪkt/", "verb", ["science", "general"], "To state the opposite of another statement or conflict with evidence.", "mâu thuẫn, phủ nhận", ["contradicts", "contradicted", "contradicting"], "Updated sensor readings contradict the earlier forecast of a dry winter.", "Số liệu cảm biến cập nhật mâu thuẫn với dự báo trước đó về một mùa đông khô hạn.", ["contradict evidence", "directly contradict", "contradict oneself"], "His claim contradicts against facts.", "His claim contradicts the facts.", "'contradict' nhận tân ngữ trực tiếp, không dùng 'with' hay 'against'."),
    ("B2", "convene", "/kənˈviːn/", "verb", ["business", "general"], "To come together or call people together for an official meeting.", "triệu tập, nhóm họp", ["convenes", "convened", "convening"], "The curriculum committee will convene on Friday to review new B2 modules.", "Ủy ban chương trình học sẽ nhóm họp vào thứ Sáu để rà soát các học phần B2 mới.", ["convene a meeting", "convene leaders", "convene annually"], "We convened about the schedule plan.", "We convened to review the schedule plan.", "Dùng 'convene + meeting' hoặc 'convene to V' để chỉ mục đích họp."),
    ("B2", "cumulative", "/ˈkjuː.mjə.lə.tɪv/", "adjective", ["science", "business"], "Increasing steadily in size, score, or effect through successive additions.", "tích lũy, cộng dồn", ["more cumulative", "most cumulative"], "Daily ten-minute reading habits produce a remarkable cumulative gain in comprehension.", "Thói quen đọc mười phút mỗi ngày tạo ra mức tăng tích lũy đáng kể về khả năng đọc hiểu.", ["cumulative effect", "cumulative score", "cumulative progress"], "Scores had a cumulative growth fast.", "Practice had a cumulative effect on fluency.", "Thường đi kèm 'effect', 'impact', 'score', 'total'."),
    ("B2", "curtail", "/kɜːˈteɪl/", "verb", ["business", "general"], "To reduce, limit, or cut back something such as spending or privileges.", "cắt giảm, thu hẹp", ["curtails", "curtailed", "curtailing"], "Cold weather did not curtail outdoor community volunteering this season.", "Thời tiết lạnh không làm thu hẹp hoạt động tình nguyện cộng đồng ngoài trời mùa này.", ["curtail spending", "strictly curtail", "curtail emissions"], "They curtailed down travel budget.", "They curtailed the travel budget.", "Tránh thêm 'down' sau 'curtail' vì bản thân động từ đã mang nghĩa cắt giảm."),
    ("B2", "deduce", "/dɪˈdjuːs/", "verb", ["science", "general"], "To reach a logical conclusion from available facts or clues.", "suy luận, luận ra", ["deduces", "deduced", "deducing"], "Learners can often deduce the meaning of unfamiliar words from sentence context.", "Người học thường có thể suy ra nghĩa của từ lạ dựa vào ngữ cảnh câu.", ["deduce meaning", "logically deduce", "deduce from evidence"], "I deduced that answer by guessing.", "I deduced the answer from the clues.", "Nhấn mạnh suy luận có cơ sở logic ('deduce ... from ...')."),
    # --- C1 (20 curated expansion candidates) ---
    ("C1", "adversary", "/ˈæd.və.sər.i/", "noun", ["business", "general"], "A serious opponent or rival in a contest, debate, or conflict.", "đối thủ, địch thủ", ["adversaries"], "Respecting a thoughtful adversary strengthens critical evaluation in formal debate.", "Tôn trọng một đối thủ sắc sảo giúp nâng cao tư duy phản biện trong tranh biện học thuật.", ["formidable adversary", "political adversary", "worthy adversary"], "He was an adversary to win.", "He proved to be a worthy adversary in the debate.", "Danh từ đếm được số nhiều biến đổi '-y' thành '-ies' ('adversaries')."),
    ("C1", "alleviate", "/əˈliː.vi.eɪt/", "verb", ["daily", "science"], "To make pain, difficulty, or pressure less severe.", "làm dịu bớt, giảm nhẹ", ["alleviates", "alleviated", "alleviating"], "Detailed answer breakdowns help alleviate test anxiety during exam prep.", "Phân tích đáp án chi tiết giúp giảm bớt lo âu khi ôn thi.", ["alleviate stress", "alleviate pressure", "alleviate poverty"], "Good feedback alleviates away confusion.", "Good feedback alleviates confusion.", "Không thêm 'away' hay 'down' sau 'alleviate'."),
    ("C1", "ameliorate", "/əˈmiːl.jə.reɪt/", "verb", ["business", "general"], "To improve an unsatisfactory or difficult condition.", "cải thiện tình trạng xấu", ["ameliorates", "ameliorated", "ameliorating"], "Targeted onboarding guides ameliorate early confusion for first-time learners.", "Hướng dẫn nhập môn đúng trọng tâm giúp cải thiện sự lúng túng ban đầu của người mới học.", ["ameliorate conditions", "ameliorate impact", "help ameliorate"], "This policy ameliorates good results.", "This policy ameliorates poor working conditions.", "Tân ngữ của 'ameliorate' là tình huống hoặc vấn đề đang cần cải thiện."),
    ("C1", "apprehensive", "/ˌæp.rɪˈhen.sɪv/", "adjective", ["daily", "general"], "Worried or slightly fearful that something unpleasant might happen.", "lo âu, e ngại", ["more apprehensive", "most apprehensive"], "New speakers feel less apprehensive when practicing inside calm, supportive rooms.", "Người mới nói bớt e ngại hơn khi luyện tập trong không gian bình tĩnh và hỗ trợ.", ["apprehensive about", "deeply apprehensive", "grow apprehensive"], "She felt apprehensive for the talk.", "She felt apprehensive about giving the talk.", "Thường đi với giới từ 'about' khi nêu nguyên nhân e ngại."),
    ("C1", "ascertain", "/ˌæs.əˈteɪn/", "verb", ["science", "business"], "To find out or verify information carefully and with certainty.", "xác minh chắc chắn, tìm hiểu rõ", ["ascertains", "ascertained", "ascertaining"], "Auditors run automated checks to ascertain exact row counts before release.", "Kiểm toán viên chạy kiểm tra tự động để xác minh chính xác số dòng dữ liệu trước phát hành.", ["ascertain the truth", "ascertain whether", "difficult to ascertain"], "We ascertained about his arrival time.", "We ascertained his arrival time.", "'ascertain' không cần giới từ 'about' phía sau."),
    ("C1", "bolster", "/ˈbəʊl.stər/", "verb", ["business", "science"], "To strengthen, support, or boost confidence or evidence.", "củng cố, tăng cường", ["bolsters", "bolstered", "bolstering"], "Real corpus examples bolster learner confidence in choosing natural collocations.", "Ví dụ ngữ liệu thực tế củng cố sự tự tin của người học khi chọn kết hợp từ tự nhiên.", ["bolster confidence", "bolster evidence", "bolster resilience"], "Charts bolster up our point strongly.", "Charts bolster our point strongly.", "Ưu tiên dùng trực tiếp 'bolster + noun' trong văn viết trang trọng."),
    ("C1", "clandestine", "/klænˈdes.tɪn/", "adjective", ["general", "business"], "Kept strictly secret or hidden, especially because it is unauthorized.", "bí mật, lén lút", ["more clandestine", "most clandestine"], "Historians uncovered clandestine letters exchanged across winter border checkpoints.", "Các nhà sử học phát hiện những bức thư bí mật được trao đổi qua trạm biên giới mùa đông.", ["clandestine meeting", "clandestine network", "remain clandestine"], "They had a clandestine open dinner.", "They held a clandestine meeting late at night.", "'clandestine' mang nghĩa kín đáo hoàn toàn, không đi cùng 'open'."),
    ("C1", "coalesce", "/ˌkəʊ.əˈles/", "verb", ["science", "general"], "To merge or come together to form one unified system or group.", "kết hợp lại, hợp nhất", ["coalesces", "coalesced", "coalescing"], "Small regional dialects gradually coalesce around shared media vocabulary.", "Các phương ngữ vùng dần hội tụ quanh vốn từ vựng truyền thông chung.", ["coalesce around", "coalesce into", "slowly coalesce"], "Ideas coalesced to a single goal.", "Ideas coalesced into a coherent plan.", "Dùng 'coalesce into + result' hoặc 'coalesce around + center'."),
    ("C1", "compunction", "/kəmˈpʌŋk.ʃən/", "noun", ["general", "business"], "A feeling of guilt or moral hesitation before doing something wrong.", "sự áy náy, sự cắn rứt", ["compunctions"], "Ethical editors remove unverified entries without compunction to protect accuracy.", "Biên tập viên có trách nhiệm loại bỏ các mục chưa kiểm chứng mà không chút do dự để bảo vệ độ chính xác.", ["without compunction", "feel compunction", "have no compunction"], "She felt compunction to help friends.", "She felt no compunction about enforcing strict standards.", "Không dùng 'compunction' cho hành động tốt; thường dùng trong ngữ cảnh đạo đức hoặc hối hận."),
    ("C1", "conciliatory", "/kənˈsɪl.i.ə.tər.i/", "adjective", ["business", "general"], "Intended to calm anger, heal disagreement, or rebuild trust.", "mang tính hòa giải, xoa dịu", ["more conciliatory", "most conciliatory"], "The mediator opened negotiations with a balanced and conciliatory statement.", "Người hòa giải mở đầu đàm phán bằng một tuyên bố cân bằng và mang tính hòa giải.", ["conciliatory tone", "conciliatory gesture", "adopt a conciliatory stance"], "His speech had conciliatory anger.", "His speech adopted a conciliatory tone.", "Thường kết hợp với 'tone', 'gesture', 'approach'."),
    ("C1", "conducive", "/kənˈdjuː.sɪv/", "adjective", ["daily", "general"], "Creating the right conditions that help something succeed.", "có lợi cho, tạo điều kiện cho", ["more conducive", "most conducive"], "Warm lighting and quiet desks create a space conducive to deep focus.", "Ánh sáng ấm và bàn học yên tĩnh tạo ra không gian thuận lợi cho sự tập trung sâu.", ["conducive to learning", "conducive environment", "highly conducive"], "Music is conducive for studying well.", "Quiet rooms are conducive to deep study.", "Luôn dùng giới từ 'to' sau 'conducive' ('conducive to + noun/V-ing')."),
    ("C1", "corroborate", "/kəˈrɒb.ə.reɪt/", "verb", ["science", "business"], "To confirm or strengthen a statement or theory with independent evidence.", "chứng thực, củng cố bằng chứng", ["corroborates", "corroborated", "corroborating"], "Two independent dictionaries corroborate the C1 register note on this headword.", "Hai từ điển độc lập chứng thực ghi chú sắc thái C1 của mục từ này.", ["corroborate testimony", "corroborate findings", "corroborating evidence"], "Data corroborated with her report.", "Independent data corroborated her report.", "'corroborate' là ngoại động từ, không dùng kèm 'with'."),
    ("C1", "disseminate", "/dɪˈsem.ɪ.neɪt/", "verb", ["technology", "science"], "To spread knowledge, research, or information widely across an audience.", "phổ biến, lan tỏa rộng rãi", ["disseminates", "disseminated", "disseminating"], "Open research portals disseminate practical teaching methods across schools.", "Các cổng nghiên cứu mở phổ biến phương pháp giảng dạy thực tiễn tới nhiều trường học.", ["disseminate information", "widely disseminate", "disseminate findings"], "They disseminated rumors silently home.", "Researchers disseminated findings across universities.", "Thường đi với thông tin học thuật, kiến thức hoặc kết quả nghiên cứu."),
    ("C1", "ebullient", "/ɪˈbʌl.i.ənt/", "adjective", ["daily", "general"], "Full of cheerful energy, warmth, and visible enthusiasm.", "sôi nổi, tràn đầy nhiệt huyết", ["more ebullient", "most ebullient"], "The instructor kept an ebullient mood throughout the winter speaking showcase.", "Giảng viên giữ tinh thần phấn khởi suốt buổi trình bày nói tiếng Anh mùa đông.", ["ebullient mood", "ebullient personality", "ebullient energy"], "The engine sounded very ebullient.", "The host gave an ebullient welcome.", "'ebullient' mô tả tâm trạng hoặc con người hào hứng, không dùng cho máy móc."),
    ("C1", "emulate", "/ˈem.jə.leɪt/", "verb", ["business", "general"], "To match or improve upon someone's achievement or style by careful study.", "noi theo, phấn đấu sánh kịp", ["emulates", "emulated", "emulating"], "Junior engineers can emulate senior reviewers by writing concise test assertions.", "Kỹ sư trẻ có thể học hỏi người rà soát giàu kinh nghiệm qua việc viết kiểm thử súc tích.", ["emulate role models", "seek to emulate", "emulate best practices"], "We emulate against top teams.", "We strive to emulate best engineering practices.", "Không dùng giới từ 'against' hay 'to' trước tân ngữ của 'emulate'."),
    ("C1", "exacerbate", "/ɪɡˈzæs.ə.beɪt/", "verb", ["science", "business"], "To make an existing problem, bad situation, or pain even worse.", "làm trầm trọng thêm", ["exacerbates", "exacerbated", "exacerbating"], "Skipping answer explanations can exacerbate recurring grammar mistakes.", "Bỏ qua phần giải thích đáp án có thể làm trầm trọng thêm các lỗi ngữ pháp lặp lại.", ["exacerbate tension", "exacerbate shortages", "further exacerbate"], "The fix exacerbated the speed better.", "Rushing the release exacerbated the latency bug.", "'exacerbate' chỉ dùng cho hậu quả tiêu cực trở nên tệ hơn."),
    ("C1", "extrapolate", "/ɪkˈstræp.ə.leɪt/", "verb", ["science", "business"], "To estimate broader trends or outcomes based on known sample observations.", "ngoại suy, suy rộng ra", ["extrapolates", "extrapolated", "extrapolating"], "Analysts should not extrapolate global retention from a tiny weekend test.", "Nhà phân tích không nên suy rộng tỷ lệ duy trì toàn cục từ một thử nghiệm cuối tuần rất nhỏ.", ["extrapolate from data", "extrapolate trends", "carefully extrapolate"], "Do not extrapolate too much things.", "Do not extrapolate broad claims from limited data.", "Dùng cấu trúc 'extrapolate X from Y' cho rõ căn cứ suy rộng."),
    ("C1", "fastidious", "/fæsˈtɪd.i.əs/", "adjective", ["general", "business"], "Paying meticulous attention to small details and high quality standards.", "tỉ mỉ, khắt khe chuẩn mực", ["more fastidious", "most fastidious"], "A fastidious QA lead checks edge viewports before marking any sprint complete.", "Một trưởng nhóm kiểm thử tỉ mỉ luôn kiểm tra các khung màn hình biên trước khi nghiệm thu.", ["fastidious attention", "fastidious editor", "fastidious about accuracy"], "He is fastidious to finish late.", "She is fastidious about verifying every citation.", "Đi với giới từ 'about' khi nói cẩn trọng với khía cạnh nào."),
    ("C1", "impetuous", "/ɪmˈpetʃ.u.əs/", "adjective", ["daily", "general"], "Acting quickly without pausing to weigh consequences carefully.", "hấp tấp, bồng bột", ["more impetuous", "most impetuous"], "Impetuous edits without backup can break production migrations unnecessarily.", "Những chỉnh sửa vội vàng không sao lưu có thể làm hỏng tiến trình dữ liệu đang chạy.", ["impetuous decision", "impetuous remark", "avoid impetuous action"], "Careful plans are very impetuous.", "Calm reviews prevent impetuous decisions.", "Tránh nhầm 'impetuous' (hấp tấp) với 'impressive' (ấn tượng)."),
    ("C1", "inadvertent", "/ˌɪn.ədˈvɜː.tənt/", "adjective", ["technology", "general"], "Happening unintentionally through oversight rather than deliberate choice.", "vô ý, không cố tình", ["more inadvertent", "most inadvertent"], "Automated regression tests caught an inadvertent padding change on desktop settings.", "Kiểm thử hồi quy tự động đã phát hiện một thay đổi khoảng cách ngoài ý muốn trên màn hình cài đặt.", ["inadvertent error", "inadvertent omission", "inadvertent exposure"], "He planned an inadvertent surprise party.", "The bug stemmed from an inadvertent typo.", "'inadvertent' đồng nghĩa với 'unintentional', không đi cùng hành động có chủ đích."),
    # --- C2 (20 curated expansion candidates) ---
    ("C2", "abnegate", "/ˈæb.nɪ.ɡeɪt/", "verb", ["general", "business"], "To consciously renounce or give up a personal right, convenience, or desire.", "tự khước từ, từ bỏ quyền lợi", ["abnegates", "abnegated", "abnegating"], "Dedicated mentors rarely abnegate responsibility when trainees face tough feedback.", "Người hướng dẫn tận tâm hiếm khi rũ bỏ trách nhiệm khi học viên đối mặt phản hồi khó.", ["abnegate responsibility", "abnegate privilege", "willingly abnegate"], "They abnegated dinner to cafe.", "He chose to abnegate personal comfort during winter outreach.", "Chủ yếu xuất hiện trong văn viết triết học, pháp lý hoặc trang trọng."),
    ("C2", "acrimony", "/ˈæk.rɪ.mə.ni/", "noun", ["business", "general"], "Sharp bitterness and hostility in speech, debate, or personal relations.", "sự cay nghiệt, gay gắt", [], "Measured mediation dissolved the acrimony between competing research teams.", "Sự điều phối chừng mực đã hóa giải bầu không khí gay gắt giữa các nhóm nghiên cứu đối lập.", ["bitter acrimony", "without acrimony", "avoid acrimony"], "The meeting had many acrimonies.", "The negotiation concluded without acrimony.", "'acrimony' thường dùng như danh từ không đếm được."),
    ("C2", "alacrity", "/əˈlæk.rə.ti/", "noun", ["business", "daily"], "Cheerful readiness and brisk eagerness to act without hesitation.", "sự hăng hái, sẵn sàng nhanh nhẹn", [], "Students accepted the interactive winter reading challenge with remarkable alacrity.", "Học viên đón nhận thử thách đọc mùa đông tương tác với tinh thần hăng hái đáng nể.", ["with alacrity", "accept with alacrity", "unusual alacrity"], "She ran in high alacrity speed.", "She volunteered with admirable alacrity.", "Cụm cố định phổ biến nhất là 'with alacrity'."),
    ("C2", "apotheosis", "/əˌpɒθ.iˈəʊ.sɪs/", "noun", ["general", "science"], "The highest pinnacle or idealized culmination of a style or achievement.", "đỉnh cao hoàn mỹ, sự tôn vinh tối thượng", ["apotheoses"], "This edition represents the apotheosis of accessible bilingual pedagogy.", "Phiên bản này đại diện cho đỉnh cao của phương pháp sư phạm song ngữ dễ tiếp cận.", ["reach the apotheosis", "the apotheosis of", "artistic apotheosis"], "This bug was a bad apotheosis.", "That concert hall was the apotheosis of acoustic design.", "Luôn mang sắc thái đỉnh cao xuất chúng, không dùng cho lỗi nhỏ."),
    ("C2", "bellicose", "/ˈbel.ɪ.kəʊs/", "adjective", ["general", "business"], "Showing an aggressive eagerness to argue or start conflict.", "hiếu chiến, gây hấn", ["more bellicose", "most bellicose"], "Bellicose rhetoric seldom produces durable academic consensus.", "Lối nói mang tính công kích hiếm khi tạo ra sự đồng thuận học thuật bền vững.", ["bellicose rhetoric", "bellicose stance", "bellicose tone"], "He gave a bellicose friendly smile.", "The editorial criticized bellicose language.", "'bellicose' mang sắc thái hiếu chiến nên mâu thuẫn với 'friendly'."),
    ("C2", "chicanery", "/ʃɪˈkeɪ.nər.i/", "noun", ["business", "general"], "The use of clever deception or legalistic tricks to gain an unfair edge.", "thủ đoạn gian trá, mánh khóe", ["chicaneries"], "Transparent audit logs leave no room for accounting chicanery.", "Nhật ký kiểm toán minh bạch không để lại kẽ hở cho thủ đoạn kế toán gian dối.", ["financial chicanery", "legal chicanery", "expose chicanery"], "Good chicanery helped team trust.", "Open governance eliminated procedural chicanery.", "'chicanery' luôn mang nghĩa tiêu cực về sự lắt léo thiếu trung thực."),
    ("C2", "cogent", "/ˈkəʊ.dʒənt/", "adjective", ["science", "business"], "Clear, logical, and genuinely convincing to careful listeners.", "sắc bén, giàu sức thuyết phục", ["more cogent", "most cogent"], "The reviewer offered a cogent critique backed by reproducible test metrics.", "Người phản biện đưa ra phân tích sắc bén dựa trên số liệu kiểm thử tái lập được.", ["cogent argument", "cogent analysis", "remarkably cogent"], "Her essay looked cogent in color.", "She delivered a remarkably cogent argument.", "Bổ nghĩa cho lập luận, lý lẽ hoặc bằng chứng chứ không phải màu sắc."),
    ("C2", "desultory", "/ˈdes.əl.tər.i/", "adjective", ["general", "daily"], "Lacking a steady plan or clear focus; drifting from one topic to another.", "rời rạc, thiếu nhất quán", ["more desultory", "most desultory"], "Desultory cramming rarely matches the retention of structured spaced reviews.", "Học nhồi nhét rời rạc hiếm khi sánh bằng hiệu quả ghi nhớ của ôn tập ngắt quãng bài bản.", ["desultory reading", "desultory conversation", "desultory efforts"], "Her desultory outline won the prize.", "Desultory attempts yielded inconsistent progress.", "Không dùng 'desultory' để khen sự mạch lạc hoặc có kế hoạch tốt."),
    ("C2", "diaphanous", "/daɪˈæf.ə.nəs/", "adjective", ["general", "science"], "Extremely delicate, light, and nearly transparent to light.", "mỏng manh, trong suốt", ["more diaphanous", "most diaphanous"], "Early frost formed diaphanous lace patterns across the window glass.", "Sương sớm tạo thành những vân ren mỏng manh trong suốt trên mặt kính cửa sổ.", ["diaphanous fabric", "diaphanous mist", "diaphanous wings"], "The concrete wall was diaphanous solid.", "Diaphanous curtains filtered the winter morning sun.", "Mô tả vải, sương hoặc màng mỏng cho ánh sáng xuyên qua."),
    ("C2", "disparate", "/ˈdɪs.pər.ət/", "adjective", ["science", "business"], "Fundamentally different in character or origin, making direct comparison hard.", "khác biệt hoàn toàn, không tương đồng", ["more disparate", "most disparate"], "A unified API reconciles disparate metrics collected across four microservices.", "Một API thống nhất đồng bộ hóa các chỉ số khác biệt thu thập từ bốn vi dịch vụ.", ["disparate sources", "disparate views", "bring together disparate elements"], "Those twins are disparate identical.", "Researchers integrated disparate datasets safely.", "Mâu thuẫn trực tiếp với 'identical'; dùng khi nhấn mạnh sự khác biệt sâu."),
    ("C2", "ebullience", "/ɪˈbʌl.i.əns/", "noun", ["daily", "general"], "Overflowing enthusiasm and buoyant cheerfulness in spirit or expression.", "sự phấn khởi dạt dào", [], "Winter choir rehearsals carried an infectious ebullience into the courtyard.", "Buổi tập hợp xướng mùa đông lan tỏa niềm phấn khởi rộn ràng ra khoảng sân.", ["youthful ebullience", "natural ebullience", "infectious ebullience"], "He showed ebullience when sleeping.", "Her natural ebullience energized the classroom.", "Dùng cho thái độ tích cực, hoạt bát khi giao tiếp hoặc tham gia."),
    ("C2", "ennui", "/ɒnˈwiː/", "noun", ["general", "daily"], "A lingering sense of listlessness and dissatisfaction arising from lack of purpose.", "nỗi chán chường, uể oải tinh thần", [], "Interactive role-play scenarios break learners out of textbook ennui.", "Các tình huống nhập vai tương tác giúp người học thoát khỏi sự chán chường khi đọc sách thuần túy.", ["existential ennui", "overcome ennui", "combat ennui"], "She felt happy ennui after winning.", "New creative challenges quickly dispelled his ennui.", "Không đi với cảm xúc hưng phấn; nhấn mạnh sự trống trải tẻ nhạt."),
    ("C2", "ephemeral", "/ɪˈfem.ər.əl/", "adjective", ["science", "general"], "Lasting for only a very brief period before vanishing.", "phù du, ngắn ngủi", ["more ephemeral", "most ephemeral"], "Unlike ephemeral cram notes, verified flashcard histories persist across devices.", "Khác với ghi chú học vẹt ngắn ngủi, lịch sử thẻ ghi nhớ được lưu bền vững trên các thiết bị.", ["ephemeral trends", "ephemeral beauty", "inherently ephemeral"], "Mountains are famous ephemeral landmarks.", "Snowflakes form intricate yet ephemeral crystals.", "Không dùng cho sự vật tồn tại lâu dài như núi đá hay định luật vật lý."),
    ("C2", "equanimity", "/ˌek.wəˈnɪm.ə.ti/", "noun", ["business", "daily"], "Calm mental balance and composure under stress or unexpected setbacks.", "sự điềm tĩnh, bình thản", [], "Seasoned release engineers investigate failing staging checks with quiet equanimity.", "Kỹ sư phát hành giàu kinh nghiệm xem xét các bài kiểm tra lỗi với sự điềm tĩnh vững vàng.", ["with equanimity", "maintain equanimity", "admirable equanimity"], "He panicked with great equanimity.", "She handled critical feedback with equanimity.", "Bản thân 'equanimity' là điềm tĩnh nên đối lập với 'panic'."),
    ("C2", "erudite", "/ˈer.ʊ.daɪt/", "adjective", ["science", "general"], "Demonstrating broad, deep scholarly knowledge gained through dedicated study.", "uyên bác, sâu rộng tri thức", ["more erudite", "most erudite"], "An erudite lecturer makes complex etymology engaging even for beginners.", "Một giảng viên uyên bác khiến nguồn gốc từ vựng phức tạp trở nên lôi cuốn ngay cả với người mới.", ["erudite scholar", "erudite commentary", "sound erudite"], "His grocery list was very erudite.", "Her essay offered erudite historical context.", "Phù hợp cho học giả, bài luận hoặc bình luận chuyên sâu."),
    ("C2", "fastidiousness", "/fæsˈtɪd.i.əs.nəs/", "noun", ["business", "general"], "Persistent care for precision, cleanliness, or uncompromising editorial standards.", "tính cầu toàn tỉ mỉ", [], "Lexicographers balance creative storytelling with fastidiousness in IPA notation.", "Nhà biên soạn từ điển cân bằng giữa cách kể chuyện sinh động và sự tỉ mỉ trong ký âm IPA.", ["editorial fastidiousness", "known for fastidiousness", "quiet fastidiousness"], "Fastidiousness means forgetting details.", "Her fastidiousness ensured zero broken examples.", "'fastidiousness' nhấn mạnh độ kỹ lưỡng cao, trái ngược với cẩu thả."),
    ("C2", "garrulous", "/ˈɡær.ə.ləs/", "adjective", ["general", "daily"], "Excessively talkative, especially about trivial or wandering subjects.", "nói nhiều, ba hoa", ["more garrulous", "most garrulous"], "Even the most garrulous guest paused quietly when the winter story began.", "Ngay cả vị khách hay nói nhất cũng lặng lẽ lắng nghe khi câu chuyện mùa đông bắt đầu.", ["garrulous neighbor", "grow garrulous", "famously garrulous"], "He stayed garrulous in total silence.", "After two coffees, the guide grew rather garrulous.", "Mô tả người nói dài dòng, hay tán gẫu."),
    ("C2", "halcyon", "/ˈhæl.si.ən/", "adjective", ["general", "daily"], "Recalling a past period remembered as peaceful, golden, and untroubled.", "thanh bình, êm đềm thuở trước", [], "Graduates often reminisce about halcyon evenings spent in the campus library.", "Cựu sinh viên thường hoài niệm những buổi tối thanh bình trong thư viện trường.", ["halcyon days", "halcyon era", "golden halcyon memories"], "During the halcyon storm we hid.", "They recalled the halcyon days of early campus clubs.", "Cụm kinh điển là 'halcyon days' mang nghĩa thanh bình, không dùng cho bão tố."),
    ("C2", "iconoclast", "/aɪˈkɒn.ə.klæst/", "noun", ["business", "general"], "A thinker who boldly challenges cherished traditions or conventional wisdom.", "người phá bỏ lối mòn, phản biện truyền thống", ["iconoclasts"], "Design iconoclasts questioned cramped flashcard tables and built spacious visual cards.", "Những nhà thiết kế phá cách đã đặt dấu hỏi về các bảng từ chật hẹp và tạo ra thẻ học trực quan thoáng đãng.", ["cultural iconoclast", "literary iconoclast", "bold iconoclast"], "As an iconoclast, he obeyed blindly.", "Every discipline benefits from an occasional constructive iconoclast.", "'iconoclast' luôn chủ động thách thức quy ước cũ thay vì tuân theo mù quáng."),
    ("C2", "ignominious", "/ˌɪɡ.nəˈmɪn.i.əs/", "adjective", ["general", "business"], "Deserving public disgrace, humiliation, or humiliating defeat.", "nhục nhã, bẽ bàng", ["more ignominious", "most ignominious"], "Publishing unedited machine output without QA can cause an ignominious recall.", "Xuất bản nội dung máy tạo thô chưa qua kiểm duyệt có thể dẫn đến đợt thu hồi bẽ bàng.", ["ignominious defeat", "ignominious retreat", "ignominious end"], "They celebrated an ignominious victory.", "The team suffered an ignominious exit after ignoring basic drills.", "'ignominious' chỉ thất bại hoặc rút lui đáng xấu hổ, không đi với vinh quang."),
])


def _build_quarantined_blocked_entry(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "word": item["word"],
        "cefr_level": item["level"],
        "part_of_speech": item["part_of_speech"],
        "audit_status": AUDIT_STATUS_BLOCKED,
        "publication_status": "QUARANTINED",
        "reason": "Missing verifiable Oxford/Cambridge/EVP CEFR sense badge; quarantined and replaced in active staging.",
    }


def _build_base_record(item: dict[str, Any]) -> dict[str, Any]:
    word = item["word"]
    ipa, inflections, ex_vi, collocations, mistake = _BASE_180_ENRICHMENT[word]
    synonyms, antonyms, memory_tip = LEXICAL_ENRICHMENT_394[word]
    raw_audit = item.get("audit_status") or AUDIT_STATUS_CONFIRMED_SOURCE

    senses: list[dict[str, Any]] = [
        {
            "sense_id": f"{word.lower()}.{item['part_of_speech']}.1",
            "cefr_level": item["level"],
            "definition": item["definition"],
            "vietnamese_meaning": item["meaning"],
            "register": "neutral",
        }
    ]

    if raw_audit == AUDIT_STATUS_CONFLICT and word in CONFLICT_RECONCILIATION:
        recon = CONFLICT_RECONCILIATION[word]
        audit_status = AUDIT_STATUS_CONFIRMED_SOURCE
        source_attr: dict[str, Any] = {
            "primary_source": (
                f"CEFR Reconciled (Oxford {recon['oxford_cefr']} / Cambridge EVP {recon['cambridge_cefr']})"
            ),
            "oxford_cefr": recon["oxford_cefr"],
            "cambridge_cefr": recon["cambridge_cefr"],
            "reconciled_cefr_level": recon["reconciled_cefr_level"],
            "sense_scope": recon["sense_scope"],
            "audit_status": audit_status,
            "editorial_note": "Dual-source CEFR sense conflict reconciled; pending human Admin QA approval.",
        }
        extra_sense = recon.get("extra_sense")
        if isinstance(extra_sense, dict):
            senses.append(
                {
                    "sense_id": f"{word.lower()}.{item['part_of_speech']}.2",
                    "cefr_level": extra_sense["cefr_level"],
                    "definition": extra_sense["definition"],
                    "vietnamese_meaning": extra_sense["vietnamese_meaning"],
                    "register": extra_sense.get("register", "neutral"),
                }
            )
    elif raw_audit == AUDIT_STATUS_CONFIRMED_SOURCE:
        audit_status = raw_audit
        source_attr = {
            "primary_source": "CEFR Core Lexicon / Oxford Learner's & Cambridge EVP Cross-Check",
            "audit_status": audit_status,
            "editorial_note": "CEFR sense alignment confirmed; pending human editorial sign-off.",
        }
    elif raw_audit == AUDIT_STATUS_CONFLICT:
        audit_status = raw_audit
        source_attr = {
            "primary_source": "CEFR Seed Audit (Cambridge vs Oxford CEFR divergence)",
            "audit_status": audit_status,
            "editorial_note": "Dictionary CEFR level conflict flagged; blocked from publication until resolved.",
        }
    else:
        audit_status = raw_audit
        source_attr = {
            "primary_source": "CEFR Seed Audit (No direct CEFR sense badge)",
            "audit_status": audit_status,
            "editorial_note": "Missing direct Oxford/Cambridge/EVP CEFR badge; quarantined until source verification.",
        }

    topics = list(item.get("topics") or (item["topic"],))
    return {
        "word": word,
        "lemma": word.lower(),
        "inflections": inflections,
        "part_of_speech": item["part_of_speech"],
        "cefr_level": item["level"],
        "ipa": ipa,
        "definition": item["definition"],
        "vietnamese_meaning": item["meaning"],
        "senses": senses,
        "examples_en": [item["example"]],
        "examples_vi": [ex_vi],
        "collocations": collocations,
        "common_mistakes": [mistake],
        "synonyms": synonyms,
        "antonyms": antonyms,
        "memory_tip": memory_tip,
        "topic_tags": topics,
        "source_attribution": source_attr,
        "license_provenance": _DEFAULT_LICENSE_PROVENANCE,
        "qa_status": "NEEDS_REVIEW",
        "publication_status": PUBLICATION_DRAFT,
        "audit_status": audit_status,
    }


def _build_expansion_record(
    row: tuple[Any, ...] | RichVocabTuple,
    *,
    is_blocked_replacement: bool = False,
    is_beta_expansion: bool = False,
) -> dict[str, Any]:
    if len(row) == 17:
        (
            level,
            word,
            ipa,
            pos,
            topics,
            definition,
            vi,
            inflections,
            ex_en,
            ex_vi,
            collocations,
            mistake,
            correction,
            explanation_vi,
            synonyms,
            antonyms,
            memory_tip,
        ) = row
    else:
        (
            level,
            word,
            ipa,
            pos,
            topics,
            definition,
            vi,
            inflections,
            ex_en,
            ex_vi,
            collocations,
            mistake,
            correction,
            explanation_vi,
        ) = row
        synonyms, antonyms, memory_tip = LEXICAL_ENRICHMENT_394[word]

    examples_en_list = list(ex_en) if isinstance(ex_en, (list, tuple)) else [ex_en]
    examples_vi_list = list(ex_vi) if isinstance(ex_vi, (list, tuple)) else [ex_vi]

    if is_blocked_replacement:
        primary_source = f"LexiLingo Editorial Authoring + Public CEFR {level} Descriptor Alignment (Replacement)"
        editorial_note = f"Original LexiLingo authored {level} replacement for quarantined BLOCKED headword; pending human QA sign-off."
    elif is_beta_expansion:
        primary_source = f"LexiLingo Editorial Authoring + Public CEFR {level} Descriptor Alignment"
        editorial_note = f"Original LexiLingo authored {level} beta expansion entry (>=2 bilingual examples); pending human QA sign-off."
    else:
        primary_source = f"CEFR-J / Public {level} Descriptor Alignment + LexiLingo Editorial Authoring"
        editorial_note = f"Curated {level} expansion candidate; pending human QA sign-off."

    return {
        "word": word,
        "lemma": word.lower(),
        "inflections": inflections,
        "part_of_speech": pos,
        "cefr_level": level,
        "ipa": ipa,
        "definition": definition,
        "vietnamese_meaning": vi,
        "senses": [
            {
                "sense_id": f"{word.lower()}.{pos}.1",
                "cefr_level": level,
                "definition": definition,
                "vietnamese_meaning": vi,
                "register": "neutral",
            }
        ],
        "examples_en": examples_en_list,
        "examples_vi": examples_vi_list,
        "collocations": collocations,
        "common_mistakes": [
            {
                "mistake": mistake,
                "correction": correction,
                "explanation_vi": explanation_vi,
            }
        ],
        "synonyms": synonyms,
        "antonyms": antonyms,
        "memory_tip": memory_tip,
        "topic_tags": topics,
        "source_attribution": {
            "primary_source": primary_source,
            "audit_status": AUDIT_STATUS_CONFIRMED_SOURCE,
            "editorial_note": editorial_note,
        },
        "license_provenance": _DEFAULT_LICENSE_PROVENANCE,
        "qa_status": "NEEDS_REVIEW",
        "publication_status": PUBLICATION_DRAFT,
        "audit_status": AUDIT_STATUS_CONFIRMED_SOURCE,
    }


def build_raw_staging_candidates(*, include_beta_expansion: bool = False) -> list[dict[str, Any]]:
    """Collect and format all curated CEFR source batches prior to deduplication/validation."""
    raw_records = [
        _build_base_record(item)
        for item in CEFR_VOCABULARY
        if (item.get("audit_status") or AUDIT_STATUS_CONFIRMED_SOURCE) != AUDIT_STATUS_BLOCKED
    ]
    raw_records.extend(
        _build_expansion_record(row, is_blocked_replacement=True)
        for row in VERIFIED_REPLACEMENTS_26
    )
    raw_records.extend(_build_expansion_record(row) for row in _EXPANSION_ENTRIES)
    raw_records.extend(_build_expansion_record(row) for row in BATCH_EXPANSION_180)
    raw_records.extend(_build_expansion_record(row) for row in BATCH_EXPANSION_120_V2)
    raw_records.extend(_build_expansion_record(row) for row in BATCH_A1_A2_PRIORITY_200)
    if include_beta_expansion:
        for batch in (BETA_VOCAB_A1, BETA_VOCAB_A2, BETA_VOCAB_B1_C2, BETA_VOCAB_B2_C2):
            raw_records.extend(_build_expansion_record(row, is_beta_expansion=True) for row in batch)
    return raw_records


def build_beta_staging_candidates() -> list[dict[str, Any]]:
    """Return full expanded beta staging vocabulary candidates (>= 1,500 headwords)."""
    return build_raw_staging_candidates(include_beta_expansion=True)


def build_staging_catalog_payload() -> dict[str, Any]:
    """Build, validate, deduplicate, and package the curated CEFR staging catalog."""
    quarantined_blocked = [
        _build_quarantined_blocked_entry(item)
        for item in CEFR_VOCABULARY
        if (item.get("audit_status") or AUDIT_STATUS_CONFIRMED_SOURCE) == AUDIT_STATUS_BLOCKED
    ]
    raw_records = build_beta_staging_candidates()

    factory_result = ContentFactoryPipeline().run(
        raw_records,
        batch_size=200,
        validate_only=True,
        strict_example_near_dup=True,
    )
    if factory_result.rejected_count > 0:
        raise ValueError(
            f"Staging catalog build encountered {factory_result.rejected_count} invalid/duplicate records: "
            f"{factory_result.rejected_reasons[:5]}"
        )
    accepted = factory_result.accepted_records

    missing_enrichment = [
        rec["word"]
        for rec in accepted
        if not rec.get("synonyms") or rec.get("antonyms") is None or not str(rec.get("memory_tip") or "").strip()
    ]
    if missing_enrichment:
        raise ValueError(f"Staging records missing synonyms/antonyms/memory_tip: {missing_enrichment[:10]}")

    by_level = {lvl: sum(1 for r in accepted if r["cefr_level"] == lvl) for lvl in CEFR_LEVELS}
    by_audit = {
        AUDIT_STATUS_CONFIRMED_SOURCE: sum(1 for r in accepted if r["audit_status"] == AUDIT_STATUS_CONFIRMED_SOURCE),
        AUDIT_STATUS_CONFLICT: sum(1 for r in accepted if r["audit_status"] == AUDIT_STATUS_CONFLICT),
        AUDIT_STATUS_BLOCKED: sum(1 for r in accepted if r["audit_status"] == AUDIT_STATUS_BLOCKED),
    }
    return {
        "metadata": {
            "schema_version": "2.3.0",
            "target_verified_vocabulary": TARGET_VERIFIED_VOCABULARY_COUNT,
            "cefr_targets": dict(CEFR_TARGET_COUNTS),
            "total_records": len(accepted),
            "quarantined_blocked_count": len(quarantined_blocked),
            "near_duplicates_rejected": factory_result.near_duplicates_rejected,
            "by_cefr": by_level,
            "by_audit_status": by_audit,
            "qa_policy": "All staging records default to qa_status=NEEDS_REVIEW and publication_status=DRAFT; human Admin QA approval required before publishing.",
            "license_summary": _DEFAULT_LICENSE_PROVENANCE["license"],
            "generated_at": datetime.now(timezone.utc).isoformat(),
        },
        "quarantined_blocked": quarantined_blocked,
        "records": accepted,
    }


def write_staging_catalog(path: Path = DEFAULT_STAGING_CATALOG_PATH) -> dict[str, Any]:
    payload = build_staging_catalog_payload()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
    return payload


def write_quality_report(path: Path, summary: dict[str, Any]) -> dict[str, Any]:
    """Write machine-readable staging & target progress report JSON."""
    staging = summary.get("staging_catalog") or {}
    report = {
        "schema_version": "1.0.0",
        "generated_at": summary.get("generated_at"),
        "target_verified_count": summary.get("target_verified_count", TARGET_VERIFIED_VOCABULARY_COUNT),
        "target_note": summary.get("target_note"),
        "cefr_targets": summary.get("cefr_targets", dict(CEFR_TARGET_COUNTS)),
        "cefr_progress": summary.get("cefr_progress", {}),
        "total_raw": staging.get("total_raw", 0),
        "valid_count": staging.get("valid_count", 0),
        "rejected_count": staging.get("rejected_count", 0),
        "quarantined_blocked_count": staging.get("quarantined_blocked_count", 0),
        "quarantined_blocked": staging.get("quarantined_blocked", []),
        "by_cefr": staging.get("by_cefr", {}),
        "by_audit_status": staging.get("by_audit_status", {}),
        "by_qa_status": staging.get("by_qa_status", {}),
        "by_verification_status": staging.get("by_verification_status", {}),
        "quality_checks_passed": int(staging.get("rejected_count", 0)) == 0,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
    return report


def _resolve_target_url(target: str) -> str:
    if target == "test":
        env_test = os.getenv("TEST_DATABASE_URL")
        if env_test:
            url = make_url(env_test)
        else:
            base = make_url(settings.DATABASE_URL)
            url = base.set(database="lexilingo_test")
        if not (url.database or "").endswith("_test"):
            raise RuntimeError(f"Refusing test staging import on non-test database '{url.database}'")
        return url.render_as_string(hide_password=False)
    if target == "local":
        return settings.DATABASE_URL
    raise ValueError(f"Unsupported target: {target}")


def _normalize_levels(levels: Sequence[str] | None) -> set[str] | None:
    if not levels:
        return None
    normalized: set[str] = set()
    for raw in levels:
        for part in str(raw).split(","):
            lvl = part.strip().upper()
            if lvl:
                if lvl not in CEFR_LEVELS:
                    raise ValueError(f"Unsupported CEFR level: {lvl}")
                normalized.add(lvl)
    return normalized or None


async def import_staging_to_db(
    db: AsyncSession,
    *,
    staging_path: Path = DEFAULT_STAGING_CATALOG_PATH,
    only_confirmed_source: bool = False,
    levels: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Incrementally import validated staging records into DB as DRAFT / NEEDS_REVIEW."""
    with staging_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    records = data.get("records") if isinstance(data, dict) else data
    accepted, rejected = deduplicate_lexical_records(records or [], allow_verified=False)

    allowed_levels = _normalize_levels(levels)
    selected = [
        rec
        for rec in accepted
        if (not only_confirmed_source or rec["audit_status"] == AUDIT_STATUS_CONFIRMED_SOURCE)
        and (allowed_levels is None or rec["cefr_level"] in allowed_levels)
    ]

    existing_rows = (await db.execute(select(VocabularyItem))).scalars().all()
    by_word_pos: dict[tuple[str, str], VocabularyItem] = {
        (
            row.word.strip().casefold(),
            (row.part_of_speech.value if hasattr(row.part_of_speech, "value") else str(row.part_of_speech)).casefold(),
        ): row
        for row in existing_rows
    }

    stats = {
        "selected": len(selected),
        "rejected": len(rejected),
        "created": 0,
        "updated": 0,
        "skipped_verified": 0,
        "unchanged": 0,
    }

    for rec in selected:
        key = (rec["word"].strip().casefold(), rec["part_of_speech"].strip().casefold())
        translation_payload = build_translation_payload(
            vietnamese_meaning=rec["vietnamese_meaning"],
            lemma=rec["lemma"],
            inflections=rec["inflections"],
            senses=rec["senses"],
            examples_en=rec["examples_en"],
            examples_vi=rec["examples_vi"],
            collocations=rec["collocations"],
            common_mistakes=rec["common_mistakes"],
            synonyms=rec.get("synonyms"),
            antonyms=rec.get("antonyms"),
            memory_tip=rec.get("memory_tip"),
            source_attribution=rec["source_attribution"],
            license_provenance=rec["license_provenance"],
        )
        tags_payload = build_tags_payload(
            topics=rec["topic_tags"],
            qa_status="NEEDS_REVIEW",
            publication_status=PUBLICATION_DRAFT,
            audit_status=rec["audit_status"],
            source="STAGING_CURATED",
            source_reference=rec.get("source_reference"),
        )

        existing = by_word_pos.get(key)
        if existing is None:
            row = VocabularyItem(
                id=deterministic_vocab_uuid(rec["cefr_level"], rec["word"]),
                word=rec["word"],
                definition=rec["definition"],
                translation=translation_payload,
                pronunciation=rec["ipa"],
                part_of_speech=PartOfSpeech(rec["part_of_speech"]),
                difficulty_level=DifficultyLevel(rec["cefr_level"]),
                tags=tags_payload,
            )
            db.add(row)
            by_word_pos[key] = row
            stats["created"] += 1
            continue

        existing_meta = extract_admin_vocab_metadata(existing.tags, existing.translation)
        if existing_meta["qa_status"] == "VERIFIED":
            stats["skipped_verified"] += 1
            continue

        changed = False
        merged_translation = build_translation_payload(
            existing_translation=existing.translation,
            vietnamese_meaning=rec["vietnamese_meaning"],
            lemma=rec["lemma"],
            inflections=rec["inflections"],
            senses=rec["senses"],
            examples_en=rec["examples_en"],
            examples_vi=rec["examples_vi"],
            collocations=rec["collocations"],
            common_mistakes=rec["common_mistakes"],
            synonyms=rec.get("synonyms"),
            antonyms=rec.get("antonyms"),
            memory_tip=rec.get("memory_tip"),
            source_attribution=rec["source_attribution"],
            license_provenance=rec["license_provenance"],
        )
        if existing.definition != rec["definition"]:
            existing.definition = rec["definition"]
            changed = True
        if existing.translation != merged_translation:
            existing.translation = merged_translation
            changed = True
        if existing.pronunciation != rec["ipa"]:
            existing.pronunciation = rec["ipa"]
            changed = True
        if existing.tags != tags_payload:
            existing.tags = tags_payload
            changed = True

        if changed:
            stats["updated"] += 1
        else:
            stats["unchanged"] += 1

    await db.flush()
    return stats


async def _run_db_import(
    target: str,
    apply: bool,
    only_confirmed_source: bool,
    levels: Sequence[str] | None,
) -> dict[str, Any]:
    dsn = _resolve_target_url(target)
    engine = create_async_engine(dsn, poolclass=NullPool, echo=False)
    try:
        if target == "test":
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)

        session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with session_factory() as db:
            stats = await import_staging_to_db(
                db,
                only_confirmed_source=only_confirmed_source,
                levels=levels,
            )
            total_after = await db.scalar(select(func.count(VocabularyItem.id)))
            stats["total_rows_after_flush"] = int(total_after or 0)
            if apply:
                await db.commit()
            else:
                await db.rollback()
            return stats
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(description="Build, validate, and stage CEFR lexical catalog.")
    parser.add_argument("--build-catalog", action="store_true", help="Build/overwrite app/data/cefr_vocab_staging.json.")
    parser.add_argument("--validate-only", action="store_true", help="Validate cefr_vocab_staging.json and print exact summary.")
    parser.add_argument("--target", choices=["test", "local"], default="test", help="Target DB ('test' or 'local').")
    parser.add_argument("--apply", action="store_true", help="Commit staging rows (without --apply, rolls back dry run).")
    parser.add_argument("--dry-run", action="store_true", help="Explicit dry run.")
    parser.add_argument("--only-confirmed-source", action="store_true", help="Import only CONFIRMED_SOURCE entries.")
    parser.add_argument("--levels", nargs="*", help="Filter CEFR levels (e.g. --levels A1 A2 B1).")
    parser.add_argument("--quality-report", help="Write JSON quality & CEFR target progress report to file.")
    args = parser.parse_args()

    if args.build_catalog:
        payload = write_staging_catalog()
        print("Built cefr_vocab_staging.json:")
        print(json.dumps(payload["metadata"], ensure_ascii=False, indent=2))
        if args.validate_only and not args.quality_report:
            return

    if args.validate_only or args.quality_report or not (args.apply or args.dry_run):
        summary = compute_staging_summary(staging_path=DEFAULT_STAGING_CATALOG_PATH)
        if args.quality_report:
            report_path = Path(args.quality_report)
            report = write_quality_report(report_path, summary)
            print(f"Wrote quality report to {report_path}: valid={report['valid_count']}, rejected={report['rejected_count']}")
        print("Staging catalog summary:")
        print(json.dumps(summary["staging_catalog"], ensure_ascii=False, indent=2))
        if not args.apply and not args.dry_run:
            return

    apply = bool(args.apply and not args.dry_run)
    mode = "APPLY" if apply else "DRY-RUN (rolled back)"
    print(f"Importing staging vocabulary [target={args.target}, mode={mode}]...")
    stats = asyncio.run(
        _run_db_import(args.target, apply, args.only_confirmed_source, args.levels)
    )
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
