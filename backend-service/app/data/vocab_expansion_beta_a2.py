"""Beta A2 priority vocabulary expansion (~195 unique headwords with >=2 bilingual examples).

All entries are originally authored for LexiLingo with accurate IPA, CEFR A2 alignment,
accented Vietnamese meanings, two genuine bilingual examples, collocations, learner
mistake notes, synonyms/antonyms, and Vietnamese memory tips.
"""

from __future__ import annotations

from app.data.vocab_expansion_beta_a1 import BetaVocabTuple

BETA_VOCAB_A2: list[BetaVocabTuple] = [
    # --- Travel, City & Navigation (30) ---
    ("A2", "baggage", "/ˈbæɡ.ɪdʒ/", "noun", ["travel"], "Suitcases, backpacks, and travel bags packed by passengers for a journey.", "hành lý", [], [
        "Passengers collect checked baggage on belt three inside the arrival hall.",
        "Keep small valuables in cabin baggage rather than checked suitcases."
    ], [
        "Hành khách nhận hành lý ký gửi tại băng chuyền số ba trong sảnh đến.",
        "Hãy giữ đồ giá trị nhỏ trong hành lý xách tay thay vì va-li ký gửi."
    ], ["checked baggage", "carry-on baggage", "baggage claim"], "My baggages are very heavy.", "My baggage is very heavy.", "'Baggage' là danh từ không đếm được, không thêm '-s' và chia động từ số ít 'is'.", ["luggage", "bags"], [], "'Baggage' (Anh-Mỹ hay dùng ở sân bay) tương đương 'luggage' (không đếm được)."),
    ("A2", "boarding pass", "/ˈbɔː.dɪŋ pɑːs/", "noun", ["travel"], "A printed or mobile ticket card showing your flight seat number and departure gate.", "thẻ lên máy bay", ["boarding passes"], [
        "Show your valid passport and mobile boarding pass at security checkpoint two.",
        "Keep your boarding pass safely inside your coat pocket until landing."
    ], [
        "Xuất trình hộ chiếu còn hạn và thẻ lên máy bay điện tử tại cổng an ninh số hai.",
        "Giữ thẻ lên máy bay cẩn thận trong túi áo khoác cho tới khi hạ cánh."
    ], ["mobile boarding pass", "print a boarding pass", "show boarding pass"], "Show a board pass here.", "Show your boarding pass here.", "Cụm chuẩn hàng không luôn là 'boarding pass' (có đuôi '-ing').", ["flight pass"], [], "'Board' (lên tàu/máy bay) -> 'boarding pass' (thẻ lên tàu bay)."),
    ("A2", "customs", "/ˈkʌs.təmz/", "noun", ["travel"], "The official government desk at airports or borders checking arriving goods and bags.", "hải quan", [], [
        "Travellers walked smoothly through green customs lanes with nothing to declare.",
        "Fresh fruit often requires special inspection at international customs desks."
    ], [
        "Du khách đi qua làn hải quan màu xanh một cách thuận lợi khi không có hàng cần khai báo.",
        "Trái cây tươi thường cần kiểm tra đặc biệt tại quầy hải quan quốc tế."
    ], ["pass through customs", "customs officer", "customs check"], "We passed the custom desk.", "We passed the customs desk.", "Cơ quan hải quan luôn viết số nhiều có '-s': 'customs' (khác 'custom' = phong tục).", ["border control"], [], "'Custom' (không s) = phong tục; 'customs' (luôn có s) = hải quan."),
    ("A2", "departure", "/dɪˈpɑː.tʃər/", "noun", ["travel"], "The scheduled act or exact time of leaving an airport, station, or harbor.", "sự khởi hành", ["departures"], [
        "Check the glowing departure board carefully for sudden platform updates.",
        "Arrive at the express bus terminal thirty minutes before departure."
    ], [
        "Kiểm tra kỹ bảng giờ khởi hành phát sáng để biết cập nhật sân ga đột xuất.",
        "Có mặt tại bến xe buýt nhanh ba mươi phút trước giờ khởi hành."
    ], ["departure gate", "departure time", "early departure"], "Check the depart board.", "Check the departure board.", "Trước 'board/gate/time' dùng danh từ 'departure', không dùng động từ 'depart'.", ["leaving", "takeoff"], ["arrival"], "Cặp bảng sân bay: 'Departures' (Chuyến đi) đối lập 'Arrivals' (Chuyến đến)."),
    ("A2", "delay", "/dɪˈleɪ/", "noun", ["travel", "business"], "A period when a flight, train, or delivery arrives later than planned.", "sự chậm trễ, hoãn lại", ["delays"], [
        "Heavy morning fog caused a forty-minute departure delay at the harbor.",
        "We apologize sincerely for the brief shipping delay during holiday week."
    ], [
        "Sương mù dày buổi sáng gây ra sự chậm trễ khởi hành bốn mươi phút tại bến cảng.",
        "Chúng tôi chân thành xin lỗi vì sự chậm trễ giao hàng ngắn trong tuần lễ hội."
    ], ["flight delay", "without delay", "cause a delay"], "The train has a late delay.", "The train has a short delay.", "'Delay' tự nó đã mang nghĩa chậm trễ, không ghép thừa tính từ 'late'.", ["postponement", "hold-up"], ["punctuality"], "Cụm hay gặp ở sân bay: 'flight delay' (chậm chuyến), 'without delay' (ngay lập tức)."),
    ("A2", "direction", "/daɪˈrek.ʃən/", "noun", ["travel", "general"], "The path or compass line toward which someone travels, or spoken guidance.", "phương hướng, chỉ đường", ["directions"], [
        "Friendly local shopkeepers gave clear walking directions toward the night market.",
        "Make sure you board the train going in the right direction."
    ], [
        "Chủ tiệm địa phương thân thiện đã chỉ đường đi bộ rõ ràng tới chợ đêm.",
        "Hãy bảo đảm bạn lên đúng đoàn tàu đi theo hướng chính xác."
    ], ["ask for directions", "right direction", "follow directions"], "Give me direction to museum.", "Give me directions to the museum.", "Hỏi đường đi luôn dùng số nhiều 'directions' ('ask for directions').", ["guidance", "course"], [], "Nhớ số nhiều khi hỏi đường: 'ask for directions' (hỏi chỉ đường)."),
    ("A2", "downtown", "/ˌdaʊnˈtaʊn/", "adverb", ["travel", "daily"], "In or toward the busy commercial central district of a city.", "khu trung tâm thành phố", [], [
        "Let us take the green subway downtown to browse weekend bookshops.",
        "Traffic flows far more calmly downtown on early Sunday mornings."
    ], [
        "Hãy đi tàu điện ngầm xanh vào khu trung tâm để dạo các hiệu sách cuối tuần.",
        "Giao thông khu trung tâm thông thoáng hơn hẳn vào sáng sớm Chủ nhật."
    ], ["go downtown", "downtown area", "walk downtown"], "We go to downtown tonight.", "We are going downtown tonight.", "Trạng từ 'downtown' đi thẳng sau động từ chuyển động: không dùng 'to downtown'.", ["city center"], ["suburbs"], "Tuyệt đối không viết 'go to downtown' — chỉ cần 'go downtown'."),
    ("A2", "ferry", "/ˈfer.i/", "noun", ["travel"], "A wide boat or ship carrying passengers and bikes regularly across rivers or islands.", "phà, tàu chở khách qua sông/đảo", ["ferries"], [
        "Morning electric ferries glide silently across the misty emerald bay.",
        "Buy round-trip ferry tickets early before holiday weekends fill up."
    ], [
        "Những chuyến phà điện buổi sáng lướt êm ái qua vịnh xanh đầy sương.",
        "Mua vé phà khứ hồi sớm trước khi các ngày nghỉ cuối tuần kín chỗ."
    ], ["take a ferry", "ferry terminal", "by ferry"], "Two ferry cross the bay.", "Two ferries cross the bay.", "Phụ âm + '-y' sang số nhiều đổi thành '-ies': 'ferries'.", ["boat shuttle", "barge"], [], "Đi phà: 'take the ferry' hoặc 'travel by ferry'."),
    ("A2", "flight", "/flaɪt/", "noun", ["travel"], "A scheduled air journey made inside an airplane between two cities.", "chuyến bay", ["flights"], [
        "Have a safe comfortable flight home and text me once you land!",
        "Direct morning flights between Hanoi and Da Nang take roughly eighty minutes."
    ], [
        "Chúc bạn có chuyến bay về nhà an toàn, thoải mái và nhắn cho tôi khi hạ cánh nhé!",
        "Các chuyến bay thẳng buổi sáng giữa Hà Nội và Đà Nẵng mất khoảng tám mươi phút."
    ], ["book a flight", "direct flight", "catch a flight"], "Enjoy your fly home!", "Have a great flight home!", "Danh từ chỉ chuyến bay là 'flight', không dùng động từ 'fly'.", ["air trip", "voyage"], [], "Động từ 'fly' (bay) -> danh từ 'flight' (chuyến bay)."),
    ("A2", "gate", "/ɡeɪt/", "noun", ["travel", "daily"], "A movable entrance door in a fence, garden wall, or airport boarding lounge.", "cổng (nhà/trường/sân bay)", ["gates"], [
        "Meet your tour guide promptly at boarding gate seven before nine.",
        "Close the wooden garden gate softly so the puppy stays inside."
    ], [
        "Gặp hướng dẫn viên đúng giờ tại cửa lên máy bay số bảy trước chín giờ.",
        "Khép nhẹ chiếc cổng gỗ khu vườn để chú cún con ở yên bên trong."
    ], ["boarding gate", "front gate", "at the gate"], "Wait on the school gate.", "Wait at the school gate.", "Điểm hẹn ngay cổng dùng giới từ 'at the gate', không dùng 'on'.", ["entrance", "portal"], ["exit"], "Hẹn gặp tại cổng: luôn dùng 'at the gate' / 'at Gate 4'."),
    ("A2", "guidebook", "/ˈɡaɪd.bʊk/", "noun", ["travel"], "A compact printed travel book describing maps, local history, cafes, and sights.", "sách hướng dẫn du lịch", ["guidebooks"], [
        "She marked three quiet noodle alleys inside her pocket Hue guidebook.",
        "Good bilingual guidebooks include helpful polite market phrases."
    ], [
        "Cô ấy đánh dấu ba con ngõ bán bún yên tĩnh trong quyển sách du lịch Huế bỏ túi.",
        "Sách hướng dẫn du lịch song ngữ hay thường có sẵn các câu giao tiếp chợ búa lịch sự."
    ], ["travel guidebook", "check the guidebook", "pocket guidebook"], "Read a book of guide.", "Read a guidebook.", "Dùng từ ghép một chữ 'guidebook', không tách thành 'book of guide'.", ["travel manual"], [], "'Guide' (hướng dẫn) + 'book' (sách) = sách cẩm nang du lịch."),
    ("A2", "highway", "/ˈhaɪ.weɪ/", "noun", ["travel"], "A wide multi-lane main road built for fast long-distance travel between cities.", "đường cao tốc, quốc lộ", ["highways"], [
        "Coastal buses skip mountain curves by taking the smooth new highway.",
        "Clear green distance boards help drivers exit the highway safely."
    ], [
        "Xe buýt ven biển tránh những khúc cua núi bằng cách chạy theo đường cao tốc mới êm ái.",
        "Biển chỉ khoảng cách màu xanh rõ ràng giúp tài xế rời cao tốc an toàn."
    ], ["on the highway", "highway exit", "main highway"], "Drive fast in the highway.", "Drive safely on the highway.", "Chạy xe trên đường cao tốc dùng giới từ 'on the highway'.", ["motorway", "expressway"], ["alley"], "'Highway' (Anh-Mỹ) tương đương 'motorway' (Anh-Anh); dùng giới từ 'on'."),
    ("A2", "intersection", "/ˌɪn.təˈsek.ʃən/", "noun", ["travel"], "The crossing point where two or more city streets meet.", "ngã tư, giao lộ", ["intersections"], [
        "Pedestrians wait calmly for green walk signals at every busy intersection.",
        "Turn left at the next wide intersection beside the red bakery."
    ], [
        "Người đi bộ bình tĩnh đợi tín hiệu đèn xanh qua đường ở mọi ngã tư đông đúc.",
        "Rẽ trái tại giao lộ rộng tiếp theo ngay cạnh tiệm bánh màu đỏ."
    ], ["busy intersection", "at the intersection", "traffic intersection"], "Turn on the next cross.", "Turn at the next intersection.", "Ngã tư đường phố gọi chính xác là 'intersection' hoặc 'crossroads', không gọi là 'cross'.", ["crossroads", "junction"], [], "Gốc 'inter-' (giữa) + 'sect' (cắt nhau) = chỗ các con đường cắt nhau (giao lộ)."),
    ("A2", "passenger", "/ˈpæs.ən.dʒər/", "noun", ["travel"], "A traveller riding inside a bus, train, boat, taxi, or airplane without driving it.", "hành khách", ["passengers"], [
        "Every passenger must fasten safety belts before the coach departs.",
        "Polite passengers offer window seats to elderly travellers on crowded buses."
    ], [
        "Mọi hành khách đều phải thắt dây an toàn trước khi xe khách khởi hành.",
        "Hành khách lịch sự nhường ghế cửa sổ cho người lớn tuổi trên xe buýt đông."
    ], ["train passenger", "passenger seat", "fellow passengers"], "Five passenger sat behind.", "Five passengers sat behind.", "Sau số từ 'five' bắt buộc chia số nhiều 'passengers'.", ["traveller", "commuter"], ["driver"], "Phân biệt vai trò: 'driver' (người lái) vs 'passenger' (người ngồi đi cùng)."),
    ("A2", "platform", "/ˈplæt.fɔːm/", "noun", ["travel"], "The raised paved walkway beside railway tracks where travellers board or leave trains.", "sân ga (tàu hỏa)", ["platforms"], [
        "Check station monitors carefully because evening departures use platform four.",
        "Stand calmly behind the painted yellow line along the railway platform."
    ], [
        "Xem kỹ màn hình nhà ga vì chuyến tối khởi hành ở sân ga số bốn.",
        "Đứng trật tự phía sau vạch kẻ vàng dọc theo sân ga đường sắt."
    ], ["platform number", "on the platform", "railway platform"], "Board train at the floor two.", "Board the train at platform two.", "Ở sân bay dùng 'Gate', ở ga tàu hỏa dùng 'Platform' ('on platform two').", ["boarding deck", "stage"], [], "Từ ghép thực tế: 'platform' vừa là sân ga tàu hỏa, vừa là nền tảng phần mềm."),
    ("A2", "postcard", "/ˈpəʊst.kɑːd/", "noun", ["travel", "daily"], "A stiff picture card mailed without an envelope to share travel greetings.", "bưu thiếp", ["postcards"], [
        "She wrote warm greetings on a lantern postcard and mailed it to Hanoi.",
        "Small seaside souvenir stands sell colorful illustrated postcards."
    ], [
        "Cô ấy viết lời chúc ấm áp lên tấm bưu thiếp hình đèn lồng rồi gửi về Hà Nội.",
        "Các quầy quà lưu niệm ven biển bán những tấm bưu thiếp minh họa đầy màu sắc."
    ], ["send a postcard", "picture postcard", "write a postcard"], "Mail a post card home.", "Mail a postcard home.", "'Postcard' viết liền thành một từ và không cần giới từ 'to' trước 'home'.", ["greeting card"], [], "Viết liền: 'postcard' (bưu thiếp); chỉ cần dán tem không cần phong bì."),
    ("A2", "reservation", "/ˌrez.əˈveɪ.ʃən/", "noun", ["travel", "business"], "An advance booking made to hold a hotel room, flight seat, or dinner table.", "sự đặt chỗ trước", ["reservations"], [
        "Always confirm your hotel reservation two days before peak holiday travel.",
        "Hello, I have a dinner reservation for four under the name Minh Tran."
    ], [
        "Luôn xác nhận việc đặt phòng khách sạn hai ngày trước kỳ nghỉ cao điểm.",
        "Xin chào, tôi có đặt bàn ăn tối cho bốn người dưới tên Minh Trần."
    ], ["make a reservation", "hotel reservation", "cancel a reservation"], "I did a room reservation.", "I made a room reservation.", "Đặt chỗ dùng động từ 'make a reservation', không dùng 'do'.", ["booking", "arrangement"], ["cancellation"], "Collocation chuẩn khách sạn: 'make a reservation' (đặt chỗ), 'confirm a reservation'."),
    ("A2", "seatbelt", "/ˈsiːt.belt/", "noun", ["travel"], "A strong safety strap buckled across your waist and chest inside cars or planes.", "dây an toàn", ["seatbelts"], [
        "Fasten your seatbelt securely right after sitting down in a taxi.",
        "Cabin lights flash softly reminding passengers to keep seatbelts buckled."
    ], [
        "Cài chắc dây an toàn ngay sau khi ngồi vào trong xe tắc-xi.",
        "Đèn khoang hành khách nháy nhẹ nhắc hành khách giữ dây an toàn luôn cài."
    ], ["fasten your seatbelt", "wear a seatbelt", "buckle a seatbelt"], "Close your seatbelt tight.", "Fasten your seatbelt tightly.", "Thắt dây an toàn dùng động từ 'fasten' hoặc 'buckle', không dùng 'close'.", ["safety belt"], [], "Động từ chuẩn trên máy bay: 'Fasten your seatbelt!' (Vui lòng thắt dây an toàn!)."),
    ("A2", "sidewalk", "/ˈsaɪd.wɔːk/", "noun", ["travel", "daily"], "A raised paved pedestrian path running safely beside a street for walkers.", "vỉa hè, lối đi bộ", ["sidewalks"], [
        "Keep bicycles off narrow pedestrian sidewalks so seniors walk safely.",
        "Golden leaves scattered across the wide shady sidewalk after windy rain."
    ], [
        "Không chạy xe đạp trên vỉa hè hẹp dành cho người đi bộ để người cao tuổi đi lại an toàn.",
        "Lá vàng rải khắp vỉa hè rộng râm mát sau cơn mưa gió."
    ], ["on the sidewalk", "shaded sidewalk", "clean sidewalk"], "Walk in the sidewalk safely.", "Walk on the sidewalk safely.", "Đi bộ trên mặt vỉa hè dùng giới từ 'on the sidewalk'.", ["pavement", "footpath"], ["roadway"], "'Sidewalk' (Anh-Mỹ) = 'pavement' (Anh-Anh)."),
    ("A2", "sightseeing", "/ˈsaɪtˌsiː.ɪŋ/", "noun", ["travel"], "The joyful travel activity of visiting famous landmarks, museums, and scenic views.", "việc đi tham quan ngắm cảnh", [], [
        "Wear comfortable cushioned walking shoes for full-day city sightseeing.",
        "Morning boat sightseeing showed ancient riverside temples without crowds."
    ], [
        "Mang giày đi bộ êm chân cho cả ngày đi tham quan ngắm cảnh thành phố.",
        "Chuyến đi thuyền ngắm cảnh buổi sáng cho thấy những ngôi đền cổ ven sông vắng vẻ."
    ], ["go sightseeing", "sightseeing tour", "city sightseeing"], "Let us go to sightseeing.", "Let us go sightseeing.", "Hoạt động kết thúc '-ing' đi trực tiếp sau 'go': 'go sightseeing' (không chèn 'to').", ["touring", "excursion"], [], "Mẫu quen thuộc: 'go sightseeing' (đi ngắm cảnh), 'go shopping', 'go swimming'."),
    ("A2", "souvenir", "/ˌsuː.vəˈnɪər/", "noun", ["travel"], "A small handmade gift or local craft bought to remember a pleasant trip.", "quà lưu niệm", ["souvenirs"], [
        "She picked woven bamboo coasters as light souvenirs for office teammates.",
        "Local night stalls offer wooden keychains and ceramic tea cups as souvenirs."
    ], [
        "Cô ấy chọn những chiếc lót cốc bằng tre đan làm quà lưu niệm nhẹ cho đồng nghiệp.",
        "Các quầy đêm địa phương bán móc khóa gỗ và tách trà gốm làm quà lưu niệm."
    ], ["buy souvenirs", "souvenir shop", "keep as a souvenir"], "I bought three souvenir.", "I bought three souvenirs.", "Sau số từ 'three' chia số nhiều 'souvenirs'.", ["keepsake", "memento"], [], "Phát âm nhấn âm cuối: sou-ve-NIR /ˌsuː.vəˈnɪər/."),
    ("A2", "suitcase", "/ˈsuːt.keɪs/", "noun", ["travel"], "A large rectangular travel case with a handle and wheels for packing clothes.", "va-li hành lý", ["suitcases"], [
        "Pack warm wool socks tightly inside your suitcase corner to save space.",
        "Rolling hard-shell suitcases glide easily across smooth airport halls."
    ], [
        "Cuộn gọn tất len ấm vào góc va-li để tiết kiệm không gian.",
        "Những chiếc va-li vỏ cứng có bánh xe lăn nhẹ nhàng qua sảnh sân bay phẳng."
    ], ["pack a suitcase", "heavy suitcase", "carry a suitcase"], "Put clothes on the suitcase.", "Pack clothes in the suitcase.", "Đồ xếp bên trong va-li dùng 'in/inside the suitcase', không dùng 'on'.", ["trunk", "travel bag"], ["backpack"], "'Suitcase' (va-li) đếm được; khác với 'luggage/baggage' (hành lý không đếm được)."),
    ("A2", "timetable", "/ˈtaɪmˌteɪ.bəl/", "noun", ["travel", "general"], "A clear printed or digital list showing exact departure or class times.", "thời khóa biểu, bảng giờ tàu xe", ["timetables"], [
        "Check the weekend ferry timetable before leaving your guesthouse.",
        "Pin a colorful class timetable above your desk to organize daily review."
    ], [
        "Kiểm tra bảng giờ chạy phà cuối tuần trước khi rời nhà nghỉ.",
        "Ghim một thời khóa biểu nhiều màu phía trên bàn để sắp xếp ôn tập hằng ngày."
    ], ["bus timetable", "school timetable", "follow a timetable"], "Look the time table carefully.", "Check the timetable carefully.", "Viết liền một từ 'timetable' và dùng động từ 'check/follow'.", ["schedule", "roster"], [], "'Timetable' (Anh-Anh hay dùng cho lịch tàu xe/học tập) đồng nghĩa 'schedule'."),
    ("A2", "tour", "/tʊər/", "noun", ["travel"], "A guided journey visiting several interesting sites, museums, or neighborhoods.", "chuyến du lịch tham quan, tua", ["tours"], [
        "Our morning bicycle tour stopped beside three peaceful lotus ponds.",
        "Book a small walking food tour to learn local market history."
    ], [
        "Chuyến đạp xe tham quan buổi sáng của chúng tôi dừng lại bên cạnh ba đầm sen yên tĩnh.",
        "Đặt một tua đi bộ thưởng thức ẩm thực nhóm nhỏ để tìm hiểu lịch sử chợ địa phương."
    ], ["guided tour", "walking tour", "go on a tour"], "We went to a city tour.", "We went on a city tour.", "Tham gia chuyến tham quan dùng giới từ 'on': 'go on a tour', không dùng 'to'.", ["trip", "excursion"], [], "Giới từ cố định: 'go ON a tour' / 'go ON holiday'."),
    ("A2", "traffic", "/ˈtræf.ɪk/", "noun", ["travel", "daily"], "All cars, buses, motorbikes, and bicycles moving along public streets.", "giao thông, xe cộ", [], [
        "Leaving twenty minutes early helps commuters avoid heavy rush-hour traffic.",
        "Wait patiently whenever red lights hold afternoon city traffic."
    ], [
        "Đi sớm hai mươi phút giúp người đi làm tránh được kẹt xe giờ cao điểm đông đúc.",
        "Chờ đợi kiên nhẫn bất cứ khi nào đèn đỏ giữ dòng xe buổi chiều."
    ], ["heavy traffic", "traffic jam", "traffic light"], "There are many traffics today.", "There is heavy traffic today.", "'Traffic' luôn là danh từ không đếm được, không bao giờ thêm '-s' và dùng với 'heavy traffic'.", ["congestion", "vehicles"], [], "Ghi nhớ cụm: 'heavy traffic' (đông xe) — KHÔNG nói 'many traffics'."),
    ("A2", "tunnel", "/ˈtʌn.əl/", "noun", ["travel"], "A long covered underground or mountain passage built for cars, trains, or pedestrians.", "đường hầm", ["tunnels"], [
        "Express coaches cut thirty minutes off coastal trips through the clean mountain tunnel.",
        "Car headlights turn on automatically inside dimly lit highway tunnels."
    ], [
        "Xe khách tốc hành rút ngắn ba mươi phút hành trình ven biển nhờ đi qua hầm núi sạch đẹp.",
        "Đèn pha ô tô tự bật sáng bên trong những đường hầm cao tốc ánh sáng dịu."
    ], ["through a tunnel", "mountain tunnel", "subway tunnel"], "Drive inside of the tunnel.", "Drive through the tunnel.", "Đi xuyên từ đầu này sang đầu kia đường hầm dùng giới từ 'through the tunnel'.", ["underpass", "shaft"], ["bridge"], "Đi xuyên qua hầm: 'go THROUGH a tunnel'; đi qua cầu: 'go ACROSS/OVER a bridge'."),

    # --- Shopping, Money & Transactions (20) ---
    ("A2", "bargain", "/ˈbɑː.ɡɪn/", "noun", ["business", "daily"], "An item bought at an unusually low fair price, or the act of negotiating price.", "món hời, việc mặc cả", ["bargains"], [
        "That sturdy winter wool coat at half price was a genuine seasonal bargain.",
        "Polite shoppers sometimes bargain gently with smiles at open street stalls."
    ], [
        "Chiếc áo khoác len mùa đông bền đẹp giảm một nửa giá đó thực sự là một món hời theo mùa.",
        "Người mua sắm lịch sự đôi khi mặc cả nhẹ nhàng kèm nụ cười tại quầy hàng ngoài trời."
    ], ["real bargain", "bargain price", "drive a hard bargain"], "This jacket is cheap bargain.", "This jacket is a real bargain.", "Dùng danh từ đếm được có mạo từ 'a real/great bargain', không ghép thừa 'cheap'.", ["good deal", "steal"], ["rip-off"], "Đọc nhẹ âm thứ hai: BAR-gain /ˈbɑː.ɡɪn/ (không đọc 'gên')."),
    ("A2", "cash", "/kæʃ/", "noun", ["business", "daily"], "Physical paper banknotes and metal coins paid directly without bank cards.", "tiền mặt", [], [
        "Small countryside market stalls often prefer clean cash over mobile transfers.",
        "Carry a modest amount of small cash coins for highway bus fares."
    ], [
        "Các quầy hàng chợ quê nhỏ thường chuộng tiền mặt lẻ hơn chuyển khoản điện thoại.",
        "Mang theo một ít tiền mặt lẻ cho tiền vé xe buýt đường dài."
    ], ["pay in cash", "cash machine", "petty cash"], "Can I pay by cash?", "Can I pay in cash?", "Thanh toán bằng tiền mặt nói chuẩn là 'pay in cash' (hoặc 'pay cash'), còn thẻ mới dùng 'by card'.", ["currency", "banknotes"], ["credit"], "Cặp thanh toán kinh điển: 'pay IN cash' (tiền mặt) vs 'pay BY card' (thẻ)."),
    ("A2", "cashier", "/kæʃˈɪər/", "noun", ["business", "daily"], "A store employee seated at the checkout counter who scans goods and takes payment.", "nhân viên thu ngân", ["cashiers"], [
        "Hand reusable canvas shopping bags to the friendly cashier before scanning.",
        "The polite cashier counted exact paper change carefully back to the buyer."
    ], [
        "Đưa túi vải tái sử dụng cho nhân viên thu ngân thân thiện trước khi quét mã.",
        "Nhân viên thu ngân lịch sự đếm chính xác tiền thừa trả lại cho người mua."
    ], ["friendly cashier", "cashier counter", "pay the cashier"], "Pay money to cashier.", "Pay the cashier.", "'Pay' nhận trực tiếp người nhận tiền ('pay the cashier'), không chèn 'to'.", ["teller", "clerk"], ["customer"], "Nhấn âm hai: ca-SHIER /kæʃˈɪər/, gốc từ chữ 'cash' (tiền mặt)."),
    ("A2", "coin", "/kɔɪn/", "noun", ["daily", "business"], "A small flat round metal piece of money stamped by a government.", "đồng xu", ["coins"], [
        "Drop spare metal coins into the glass savings jar beside your desk.",
        "Vending machines sometimes reject bent or heavily scratched coins."
    ], [
        "Thả những đồng xu lẻ vào hũ tiết kiệm bằng thủy tinh cạnh bàn học.",
        "Máy bán hàng tự động đôi khi từ chối các đồng xu bị cong hoặc trầy xước nhiều."
    ], ["gold coin", "flip a coin", "spare coins"], "Pay by two coin.", "Pay with two coins.", "Số từ 'two' yêu cầu danh từ số nhiều 'coins'.", ["token", "change"], ["banknote"], "Cụm hay dùng: 'flip a coin' = tung đồng xu chọn ngẫu nhiên."),
    ("A2", "coupon", "/ˈkuː.pɒn/", "noun", ["business", "daily"], "A printed or digital code voucher giving a buyer a price discount at checkout.", "phiếu giảm giá, mã ưu đãi", ["coupons"], [
        "Apply your seasonal student coupon before confirming the bookstore order.",
        "Supermarket flyers inside Sunday papers often include bakery coupons."
    ], [
        "Áp dụng mã ưu đãi sinh viên theo mùa trước khi xác nhận đơn đặt hiệu sách.",
        "Tờ rơi siêu thị trong báo Chủ nhật thường kèm theo phiếu giảm giá tiệm bánh."
    ], ["discount coupon", "use a coupon", "valid coupon"], "Use coupon for save money.", "Use a coupon to save money.", "Chỉ mục đích dùng 'to save', và danh từ số ít cần 'a coupon'.", ["voucher", "promo code"], [], "Đọc âm đầu /ˈkuː.pɒn/ (chữ ou đọc /uː/)."),
    ("A2", "discount", "/ˈdɪs.kaʊnt/", "noun", ["business", "daily"], "A reduction below the normal marked selling price of goods or services.", "sự giảm giá, chiết khấu", ["discounts"], [
        "Students receive a twenty-percent discount on annual museum passes.",
        "Seasonal clearance racks display thick winter coats at a generous discount."
    ], [
        "Sinh viên nhận mức giảm giá hai mươi phần trăm cho thẻ bảo tàng theo năm.",
        "Giá thanh lý cuối mùa bày những chiếc áo khoác mùa đông dày với mức giảm giá ưu đãi."
    ], ["student discount", "at a discount", "discount price"], "We got discount 20%.", "We got a 20% discount.", "Đặt con số phần trăm trước danh từ 'discount' kèm mạo từ 'a': 'a 20% discount'.", ["price cut", "markdown"], ["surcharge"], "Cụm chuẩn: 'a 20% discount ON books' (giảm 20% cho sách)."),
    ("A2", "exchange", "/ɪksˈtʃeɪndʒ/", "verb", ["business", "travel"], "To swap one currency, item, or size cleanly for another equal option.", "trao đổi, đổi trả", ["exchanges", "exchanged", "exchanging"], [
        "You may exchange unworn sweaters within seven days if you keep the paper receipt.",
        "Travellers exchange local banknotes at official airport bank counters."
    ], [
        "Bạn có thể đổi trả áo len chưa mặc trong vòng bảy ngày nếu giữ hóa đơn giấy.",
        "Du khách đổi tiền giấy tại các quầy ngân hàng chính thức ở sân bay."
    ], ["exchange money", "in exchange for", "language exchange"], "Change my shirt to bigger size.", "Exchange my shirt for a larger size.", "Đổi lấy một món khác tương đương dùng 'exchange A FOR B'.", ["swap", "trade"], ["keep"], "Cấu trúc đổi đồ/tiền: 'exchange A FOR B', 'language exchange' (trao đổi ngôn ngữ)."),
    ("A2", "grocery", "/ˈɡrəʊ.sər.i/", "noun", ["daily"], "Food and basic kitchen supplies bought regularly at supermarkets for home meals.", "hàng tạp hóa, thực phẩm thiết yếu", ["groceries"], [
        "Carry strong reusable cloth totes whenever carrying heavy groceries home.",
        "Our neighborhood grocery store stocks fresh ginger and organic brown rice."
    ], [
        "Mang theo túi vải bền tái sử dụng mỗi khi xách thực phẩm nặng về nhà.",
        "Cửa hàng tạp hóa gần nhà có bán gừng tươi và gạo lứt hữu cơ."
    ], ["grocery store", "buy groceries", "grocery list"], "Buy two grocery at shop.", "Buy groceries at the shop.", "Khi chỉ các món thực phẩm mua về nói chung luôn dùng số nhiều 'groceries' (hoặc 'grocery items').", ["foodstuffs", "provisions"], [], "'Grocery store' (tiệm tạp hóa/siêu thị thực phẩm) + 'buy groceries' (mua thực phẩm)."),
    ("A2", "package", "/ˈpæk.ɪdʒ/", "noun", ["business", "daily"], "A sealed parcel, box, or bundle wrapped safely for mailing or delivery.", "bưu kiện, gói hàng", ["packages"], [
        "Sign quickly beside the front gate when the courier hands over your package.",
        "Check padded book packages carefully to ensure corners stayed dry."
    ], [
        "Ký nhận nhanh bên cổng trước khi người giao hàng trao tận tay bưu kiện cho bạn.",
        "Kiểm tra cẩn thận gói sách bọc chống sốc để bảo đảm các góc không bị ẩm."
    ], ["deliver a package", "small package", "package tour"], "The postman brought a packages.", "The postman brought a package.", "Mạo từ số ít 'a' không đi với số nhiều 'packages'.", ["parcel", "bundle"], [], "'Package' (Anh-Mỹ hay dùng) tương đương 'parcel' (Anh-Anh); 'package tour' = tua trọn gói."),
    ("A2", "purchase", "/ˈpɜː.tʃəs/", "verb", ["business"], "To buy an item, ticket, or service formally with money or card.", "mua sắm, tậu", ["purchases", "purchased", "purchasing"], [
        "Always check return rules carefully before you purchase online flight tickets.",
        "Proof of purchase helps shop staff approve quick size swaps."
    ], [
        "Luôn đọc kỹ quy định đổi trả trước khi bạn mua vé máy bay trực tuyến.",
        "Chứng từ mua hàng giúp nhân viên cửa hàng duyệt đổi cỡ nhanh chóng."
    ], ["purchase online", "proof of purchase", "recent purchase"], "I purchased to a new desk.", "I purchased a new desk.", "'Purchase' là ngoại động từ đi thẳng với đồ vật, không thêm 'to'.", ["buy", "acquire"], ["sell"], "Từ trang trọng hơn của 'buy'; chú ý phát âm /-tʃəs/ chứ không đọc /-tʃeɪs/."),
    ("A2", "receipt", "/rɪˈsiːt/", "noun", ["business", "daily"], "A small printed paper slip proving you paid for items at a store.", "hóa đơn bán lẻ, biên lai", ["receipts"], [
        "Keep your store receipt safely inside your bag in case shoes feel tight at home.",
        "Online bookstores email digital payment receipts immediately after checkout."
    ], [
        "Giữ hóa đơn cửa hàng cẩn thận trong túi phòng trường hợp giày về nhà bị chật.",
        "Nhà sách trực tuyến gửi biên lai thanh toán điện tử qua email ngay sau khi thanh toán."
    ], ["keep the receipt", "paper receipt", "ask for a receipt"], "Pronounce p in receipt.", "Keep the letter p silent in receipt.", "Chữ 'p' trong 'receipt' là âm câm hoàn toàn: đọc /rɪˈsiːt/.", ["sales slip", "proof of payment"], [], "Cảnh báo phát âm kinh điển: 'receipt' /rɪˈsiːt/ KHÔNG đọc âm /p/."),
    ("A2", "refund", "/ˈriː.fʌnd/", "noun", ["business"], "Money paid back to a buyer when goods are faulty or a booking is cancelled.", "khoản tiền hoàn lại", ["refunds"], [
        "Customers receive a full cash refund if an appliance fails within seven days.",
        "Ask politely at the service desk about partial refunds for cancelled trains."
    ], [
        "Khách hàng nhận lại đủ tiền hoàn nếu thiết bị hỏng trong vòng bảy ngày.",
        "Hỏi lịch sự tại quầy dịch vụ về việc hoàn tiền cho chuyến tàu bị hủy."
    ], ["full refund", "get a refund", "refund policy"], "Ask for a refund money.", "Ask for a refund.", "'Refund' đã mang nghĩa tiền hoàn lại rồi, không ghép thừa chữ 'money'.", ["reimbursement", "repayment"], ["charge"], "Danh từ nhấn âm 1 (/ˈriː.fʌnd/), động từ nhấn âm 2 (/rɪˈfʌnd/)."),
    ("A2", "sale", "/seɪl/", "noun", ["business", "daily"], "The selling of goods, or a temporary store event offering reduced prices.", "việc bán hàng, đợt giảm giá", ["sales"], [
        "Winter coats go on sale at thirty percent off every late January.",
        "Look for bright yellow 'For Sale' signs outside neighborhood bookshops."
    ], [
        "Áo khoác mùa đông được bán giảm giá ba mươi phần trăm vào mỗi cuối tháng Một.",
        "Tìm những tấm biển màu vàng sáng ghi 'Đang bán' bên ngoài hiệu sách khu phố."
    ], ["on sale", "for sale", "winter sale"], "This coat is for selling.", "This coat is for sale. / This coat is on sale.", "Phân biệt: 'for sale' = đang rao bán nói chung; 'on sale' = đang bán giảm giá khuyến mãi!", ["clearance", "discount event"], ["purchase"], "Hai cụm vàng mua sắm: 'FOR sale' (để bán) vs 'ON sale' (đang giảm giá)."),

    # --- Health, Body & Appliances (30) ---
    ("A2", "allergy", "/ˈæl.ə.dʒi/", "noun", ["daily", "science"], "A physical body reaction such as sneezing or itchy skin caused by certain foods or dust.", "chứng dị ứng", ["allergies"], [
        "Always inform restaurant servers early if you have a severe peanut allergy.",
        "Spring flower pollen triggers mild seasonal allergies for some runners."
    ], [
        "Luôn báo trước cho nhân viên nhà hàng nếu bạn bị dị ứng đậu phộng nặng.",
        "Phấn hoa mùa xuân gây ra dị ứng nhẹ theo mùa cho một số người chạy bộ."
    ], ["food allergy", "allergic reaction", "seasonal allergy"], "I have allergic to shrimp.", "I have an allergy to shrimp. / I am allergic to shrimp.", "Dùng danh từ 'have an allergy TO' hoặc tính từ 'be allergic TO'.", ["sensitivity", "reaction"], [], "Nhớ giới từ 'to': 'allergy TO...' và 'allergic TO...'."),
    ("A2", "ambulance", "/ˈæm.bjə.ləns/", "noun", ["daily"], "A special medical vehicle equipped with sirens to rush injured people safely to hospital.", "xe cứu thương", ["ambulances"], [
        "Drivers pull calmly to the curb whenever an ambulance siren flashes behind.",
        "Paramedics inside the modern ambulance checked her pulse gently."
    ], [
        "Tài xế tấp bình tĩnh vào lề đường bất cứ khi nào còi xe cứu thương nháy đèn phía sau.",
        "Nhân viên y tế trên chiếc xe cứu thương hiện đại kiểm tra mạch cho cô ấy nhẹ nhàng."
    ], ["call an ambulance", "ambulance siren", "emergency ambulance"], "Phone to an ambulance quickly.", "Call an ambulance quickly.", "'Call' đi trực tiếp với phương tiện khẩn cấp: 'call an ambulance', không có 'to'.", ["emergency van"], [], "Số khẩn cấp y tế luôn ghép với động từ 'call an ambulance'."),
    ("A2", "ankle", "/ˈæŋ.kəl/", "noun", ["daily"], "The flexible narrow joint connecting your lower leg cleanly to your foot.", "mắt cá chân", ["ankles"], [
        "Wear supportive running shoes so your ankles stay steady along rocky paths.",
        "Rest and lift a twisted ankle gently atop a soft pillow."
    ], [
        "Mang giày chạy bộ nâng đỡ tốt để mắt cá chân vững vàng trên lối mòn nhiều đá.",
        "Nghỉ ngơi và kê nhẹ cổ chân bị trật lên một chiếc gối mềm."
    ], ["sprained ankle", "twisted ankle", "around the ankle"], "My foot ankle hurts.", "My ankle hurts.", "Không nói thừa 'foot ankle'; chỉ gọi thẳng 'ankle' (mắt cá chân) hoặc 'wrist' (cổ tay).", ["leg joint"], ["wrist"], "Bộ đôi khớp đối xứng: 'wrist' (cổ tay) và 'ankle' (cổ chân/mắt cá chân)."),
    ("A2", "bandage", "/ˈbæn.dɪdʒ/", "noun", ["daily"], "A clean soft strip of cloth wrapped around a cut or sprain to protect healing skin.", "băng gạc y tế", ["bandages"], [
        "Wash minor kitchen finger cuts cleanly before applying a sterile bandage.",
        "Keep extra clean bandages inside your hiking first-aid pouch."
    ], [
        "Rửa sạch vết đứt tay nhẹ trong bếp trước khi dán băng gạc vô trùng.",
        "Luôn giữ thêm băng gạc sạch trong túi sơ cứu khi leo núi."
    ], ["first-aid bandage", "wrap a bandage", "clean bandage"], "Put bandage on cut.", "Put a bandage on the cut.", "Cả hai danh từ đếm được số ít đều cần mạo từ: 'a bandage', 'the cut'.", ["dressing", "plaster"], [], "Mẹo phân biệt: 'band-aid / plaster' (băng cá nhân nhỏ), 'bandage' (cuộn băng y tế)."),
    ("A2", "checkup", "/ˈtʃek.ʌp/", "noun", ["daily"], "A routine preventive visit to a doctor or dentist to confirm good health.", "buổi kiểm tra sức khỏe định kỳ", ["checkups"], [
        "Booking an annual dental checkup prevents painful tooth problems later.",
        "Her yearly medical checkup confirmed strong heart rhythm and healthy eyesight."
    ], [
        "Đặt lịch khám răng định kỳ hằng năm giúp ngăn ngừa các vấn đề đau răng về sau.",
        "Buổi khám sức khỏe định kỳ hằng năm xác nhận nhịp tim khỏe và thị lực tốt."
    ], ["medical checkup", "dental checkup", "annual checkup"], "Go to a checkup doctor.", "Go for a medical checkup.", "Đi khám kiểm tra sức khỏe dùng 'go for a checkup' hoặc 'have a checkup'.", ["examination", "screening"], [], "Ghép cụm động từ 'check up' thành danh từ liền 'checkup'."),
    ("A2", "fever", "/ˈfiː.vər/", "noun", ["daily"], "An unusually high body temperature caused when your body fights an infection.", "cơn sốt", ["fevers"], [
        "Drink cool clear water and rest calmly under a light sheet during a mild fever.",
        "Always check a child's forehead temperature carefully when fever rises at night."
    ], [
        "Uống nước lọc mát và nghỉ ngơi yên tĩnh đắp ga mỏng khi bị sốt nhẹ.",
        "Luôn đo kỹ nhiệt độ trán trẻ nhỏ khi cơn sốt tăng vào ban đêm."
    ], ["high fever", "have a fever", "break a fever"], "He has very hot fever.", "He has a high fever.", "Nói sốt cao dùng tính từ 'high' ('a high fever'), tuyệt đối không nói 'hot fever'.", ["temperature"], [], "Collocation chuẩn y tế: 'have a HIGH fever' (sốt cao) / 'run a fever'."),
    ("A2", "flu", "/fluː/", "noun", ["daily"], "A contagious seasonal illness causing high fever, body aches, fatigue, and cough.", "bệnh cúm", [], [
        "Washing hands frequently with warm soap lowers winter flu transmission sharply.",
        "Rest indoors for several days if seasonal flu makes your muscles ache."
    ], [
        "Rửa tay thường xuyên bằng xà phòng ấm giúp giảm mạnh nguy cơ lây cúm mùa đông.",
        "Nghỉ ngơi trong nhà vài ngày nếu cơn cúm mùa làm cơ bắp đau nhức."
    ], ["catch the flu", "flu shot", "seasonal flu"], "I got a flu yesterday.", "I caught the flu yesterday.", "Bệnh cúm thường đi với mạo từ 'the' và động từ 'catch/have the flu'.", ["influenza"], [], "Viết tắt thông dụng của từ đầy đủ 'influenza'; đọc đồng âm với 'flew' /fluː/."),
    ("A2", "hurt", "/hɜːt/", "verb", ["daily"], "To feel painful physically, or cause emotional sadness or injury.", "làm đau, bị đau", ["hurts", "hurt", "hurting"], [
        "Long hours staring at glaring screens hurt tired eyes late at night.",
        "My left knee hurts slightly after sprinting down steep stadium stairs."
    ], [
        "Nhiều giờ nhìn vào màn hình chói làm đau mỏi mắt vào đêm khuya.",
        "Đầu gối trái của tôi hơi đau sau khi chạy xuống cầu thang sân vận động dốc."
    ], ["hurt yourself", "back hurts", "nobody gets hurt"], "My leg is hurted.", "My leg hurts. / My leg is injured.", "'Hurt' là bất quy tắc giữ nguyên 3 cột (hurt - hurt - hurt), không thêm '-ed'.", ["ache", "injure"], ["heal"], "3 cột giữ nguyên: hurt - hurt - hurt; dùng trực tiếp 'My arm hurts!'."),
    ("A2", "illness", "/ˈɪl.nəs/", "noun", ["daily", "science"], "A state of poor health or specific sickness affecting body or mind.", "căn bệnh, sự đau ốm", ["illnesses"], [
        "Balanced meals and steady sleep help protect learners against winter illness.",
        "She returned smoothly to class after recovering from a brief autumn illness."
    ], [
        "Bữa ăn cân bằng và giấc ngủ đều giúp bảo vệ người học khỏi bệnh tật mùa đông.",
        "Cô ấy trở lại lớp suôn sẻ sau khi hồi phục từ một trận ốm ngắn mùa thu."
    ], ["serious illness", "recover from illness", "mental illness"], "He missed school by illness.", "He missed school because of illness.", "Chỉ nguyên nhân dùng 'because of / due to illness', không dùng 'by illness'.", ["sickness", "disease"], ["health"], "Tính từ 'ill' (ốm) + '-ness' = danh từ 'illness' (sự đau ốm)."),
    ("A2", "muscle", "/ˈmʌs.əl/", "noun", ["science", "daily"], "Firm elastic body tissue inside arms and legs that pulls bones to create movement.", "cơ bắp", ["muscles"], [
        "Gentle evening stretching keeps tight calf muscles flexible after biking.",
        "Eat beans, fish, and yogurt to nourish growing muscles naturally."
    ], [
        "Giãn cơ nhẹ nhàng buổi tối giúp cơ bắp chân không bị căng cứng sau khi đạp xe.",
        "Ăn đậu, cá và sữa chua để nuôi dưỡng cơ bắp phát triển tự nhiên."
    ], ["sore muscles", "build muscle", "leg muscle"], "Pronounce the c in muscle.", "Keep the c silent in muscle.", "Chữ 'c' trong 'muscle' là âm câm: đọc /ˈmʌs.əl/.", ["sinew", "tissue"], [], "Âm câm chữ 'c': đọc 'muscle' /ˈmʌs.əl/, mở rộng thành 'muscular' (lực lưỡng)."),
    ("A2", "pharmacy", "/ˈfɑː.mə.si/", "noun", ["daily"], "A licensed local store or hospital counter selling medicines and health items.", "hiệu thuốc, nhà thuốc", ["pharmacies"], [
        "Ask the kind pharmacist at the corner pharmacy for non-drowsy cough drops.",
        "Most neighborhood pharmacies stay open until ten o'clock on evenings."
    ], [
        "Hãy hỏi dược sĩ tốt bụng tại hiệu thuốc góc phố loại viên ngậm ho không gây buồn ngủ.",
        "Hầu hết các nhà thuốc khu phố mở cửa tới mười giờ tối."
    ], ["local pharmacy", "at the pharmacy", "open pharmacy"], "Buy medicine in two pharmacy.", "Buy medicine at two pharmacies.", "Phụ âm + '-y' sang số nhiều đổi thành '-ies': 'pharmacies'.", ["chemist", "drugstore"], [], "'Pharmacy' (chuẩn quốc tế) = 'chemist' (Anh-Anh) = 'drugstore' (Anh-Mỹ)."),
    ("A2", "pill", "/pɪl/", "noun", ["daily"], "A small solid coated tablet of medicine swallowed whole with water.", "viên thuốc", ["pills"], [
        "Swallow prescribed vitamin pills only with a full glass of plain water.",
        "Always check expiry dates printed clearly on pill boxes before taking them."
    ], [
        "Chỉ uống viên thuốc vitamin theo đơn cùng một cốc đầy nước lọc.",
        "Luôn kiểm tra hạn sử dụng in rõ trên hộp thuốc trước khi uống."
    ], ["take a pill", "vitamin pill", "sleeping pill"], "Eat two pills after lunch.", "Take two pills after lunch.", "Uống thuốc trong tiếng Anh luôn dùng động từ 'take' ('take medicine / take two pills'), tuyệt đối không dùng 'eat' hay 'drink'.", ["tablet", "capsule"], [], "Luật vàng y tế: 'TAKE a pill / TAKE medicine', không dùng 'eat/drink'!"),
    ("A2", "sneeze", "/sniːz/", "verb", ["daily"], "To suddenly blow air strongly out through nose and mouth when dust tickles.", "hắt hơi, nhảy mũi", ["sneezes", "sneezed", "sneezing"], [
        "Sneeze into your bent elbow cleanly rather than uncovered hands on buses.",
        "Sharp chili pepper dust made the kitchen helper sneeze three times."
    ], [
        "Hãy hắt hơi vào khuỷu tay gập lại một cách lịch sự thay vì dùng tay trần trên xe buýt.",
        "Bụi ớt cay nồng làm người phụ bếp hắt hơi ba cái liên tiếp."
    ], ["start sneezing", "sneeze loudly", "cover a sneeze"], "He sneezed by cold dust.", "He sneezed because of cold dust.", "Nêu nguyên nhân dùng 'because of' hoặc 'from', không dùng 'by'.", ["achoo burst"], [], "Phân biệt: 'cough' (ho), 'sneeze' (hắt hơi), 'yawn' (ngáp)."),
    ("A2", "sore", "/sɔːr/", "adjective", ["daily"], "Painful, tender, and slightly red from overuse or mild infection.", "đau nhức, rát", ["sorer", "sorest"], [
        "Warm honey lemon tea feels wonderfully soothing for a dry sore throat.",
        "Take a gentle warm bath if legs feel sore after climbing steep hills."
    ], [
        "Trà chanh mật ong ấm mang lại cảm giác dịu êm tuyệt vời cho cổ họng đau rát.",
        "Hãy tắm nước ấm nhẹ nhàng nếu chân đau nhức sau khi leo dốc núi cao."
    ], ["sore throat", "sore muscles", "sore feet"], "I have a pain throat.", "I have a sore throat.", "Đau rát họng dùng tính từ cố định 'a sore throat', không nói 'pain throat'.", ["aching", "tender"], ["painless"], "Đồng âm với 'soar' (bay vút lên); luôn nhớ 'a sore throat' (đau họng)."),
    ("A2", "temperature", "/ˈtem.prə.tʃər/", "noun", ["science", "daily"], "The measured degree of warmth or coldness of air, water, or a human body.", "nhiệt độ, cơn sốt nhẹ", ["temperatures"], [
        "Check if your child has a fever by taking their temperature gently.",
        "Spring afternoon temperatures stay pleasant around twenty-four degrees Celsius."
    ], [
        "Kiểm tra xem trẻ có sốt không bằng cách cặp nhiệt độ nhẹ nhàng.",
        "Nhiệt độ buổi chiều mùa xuân giữ mức dễ chịu khoảng hai mươi bốn độ C."
    ], ["high temperature", "take someone's temperature", "room temperature"], "Measure temperature of fever.", "Take his temperature.", "Đo thân nhiệt nói tự nhiên nhất là 'take someone's temperature'.", ["heat level", "fever"], [], "Đọc gọn 3 âm: TEM-pra-ture /ˈtem.prə.tʃər/."),
    ("A2", "throat", "/θrəʊt/", "noun", ["daily"], "The narrow inner passage at the back of your mouth leading food and air down.", "cổ họng", ["throats"], [
        "Clear your throat softly and sip warm water before recording speaking audio.",
        "Cold iced drinks often irritate a delicate throat during chilly weeks."
    ], [
        "Hắng giọng nhẹ và nhấp chút nước ấm trước khi thu âm phần luyện nói.",
        "Đồ uống đá lạnh thường kích ứng cổ họng nhạy cảm trong những tuần trời lạnh."
    ], ["sore throat", "clear your throat", "dry throat"], "My neck inside hurts.", "My throat hurts.", "'Neck' là phần cổ bên ngoài; bên trong họng gọi chính xác là 'throat'.", ["gullet", "windpipe"], [], "Cặp trong-ngoài của vùng cổ: 'neck' (cổ ngoài) và 'throat' (cổ họng bên trong); 'sore throat' = đau họng."),
    ("A2", "wrist", "/rɪst/", "noun", ["daily"], "The narrow flexible joint linking your forearm smoothly to your hand.", "cổ tay", ["wrists"], [
        "Rest both wrists neutrally on a soft pad while typing long essays.",
        "She wore a thin silver watch strapped loosely on her left wrist."
    ], [
        "Đặt cả hai cổ tay tự nhiên trên tấm đệm mềm khi gõ các bài luận dài.",
        "Cô ấy đeo chiếc đồng hồ bạc mảnh nhẹ nhàng trên cổ tay trái."
    ], ["left wrist", "wristwatch", "sprained wrist"], "Pronounce w in wrist.", "Keep w silent in wrist.", "Chữ 'w' trước 'r' luôn câm hoàn toàn: đọc /rɪst/ giống 'wrong', 'write'.", ["arm joint"], ["ankle"], "Âm 'w' câm trước 'r': 'wrist' /rɪst/; nhớ 'wristwatch' = đồng hồ đeo tay."),
    ("A2", "air conditioner", "/ˈeə kənˌdɪʃ.ən.ər/", "noun", ["daily"], "A wall-mounted cooling unit that chills and dries warm indoor room air.", "máy điều hòa không khí", ["air conditioners"], [
        "Set the bedroom air conditioner around twenty-six degrees to save energy comfortably.",
        "Clean dusty air conditioner filters gently once every month."
    ], [
        "Chỉnh điều hòa phòng ngủ khoảng hai mươi sáu độ để vừa mát vừa tiết kiệm điện.",
        "Vệ sinh nhẹ lưới lọc bụi điều hòa mỗi tháng một lần."
    ], ["turn on the air conditioner", "clean air conditioner", "air conditioning"], "Open the air conditioner please.", "Turn on the air conditioner, please.", "Bật thiết bị điện dùng 'turn on / switch on', tuyệt đối không dùng 'open'.", ["AC unit", "cooler"], ["heater"], "Lỗi phổ biến: nói 'turn on' / 'turn off' cho máy móc, không nói 'open/close the AC'."),
    ("A2", "alarm clock", "/əˈlɑːm klɒk/", "noun", ["daily"], "A bedside clock set to ring loudly at an exact hour to wake sleepers up.", "đồng hồ báo thức", ["alarm clocks"], [
        "Set your alarm clock for six fifteen so you never rush breakfast.",
        "Gentle chime alarm clocks wake sleepers far more calmly than loud buzzers."
    ], [
        "Đặt đồng hồ báo thức lúc sáu giờ mười lăm để không bao giờ phải ăn sáng vội.",
        "Đồng hồ báo thức chuông êm đánh thức người ngủ nhẹ nhàng hơn nhiều so với còi ré."
    ], ["set an alarm clock", "alarm goes off", "wake up to an alarm"], "Open my alarm clock at 6.", "Set my alarm clock for 6 AM.", "Đặt giờ báo thức dùng 'set an alarm (for + giờ)', không dùng 'open'.", ["wake-up timer"], [], "Chuông báo thức reo gọi là 'the alarm goes off' (dù nghe 'off' nhưng lại là kêu!)."),
    ("A2", "curtain", "/ˈkɜː.tən/", "noun", ["daily"], "A hanging fabric cloth pulled across a window to block bright light or keep warmth in.", "rèm cửa", ["curtains"], [
        "Draw thick wool curtains closed at dusk to keep cold night drafts outside.",
        "Soft linen curtains fluttered gently in the warm morning breeze."
    ], [
        "Kéo rèm len dày lại lúc hoàng hôn để giữ gió lạnh ban đêm ở bên ngoài.",
        "Rèm vải lanh mềm khẽ bay trong làn gió sáng ấm áp."
    ], ["draw the curtains", "open the curtains", "window curtains"], "Pull off the curtains now.", "Draw back / Open the curtains now.", "Mở kéo rèm dùng 'open/draw back the curtains', còn 'draw/close' là kéo khép lại.", ["drape", "blind"], [], "Phân biệt: 'curtain' (rèm vải kéo ngang), 'blinds' (rèm sáo lá lật)."),
    ("A2", "fan", "/fæn/", "noun", ["daily"], "A spinning blade machine that blows cool air, or an enthusiastic supporter of music/sports.", "cái quạt, người hâm mộ", ["fans"], [
        "Turn off ceiling fans quietly whenever stepping out of an empty classroom.",
        "Thousands of cheering football fans waved bright flags around the stadium."
    ], [
        "Tắt nhẹ nhàng quạt trần bất cứ khi nào bước ra khỏi phòng học trống.",
        "Hàng nghìn người hâm mộ bóng đá cổ vũ nồng nhiệt vẫy cờ quanh sân vận động."
    ], ["ceiling fan", "electric fan", "big fan of"], "Open the electric fan.", "Turn on the electric fan.", "Bật quạt điện dùng 'turn on' / 'switch on', không dùng 'open'.", ["blower", "supporter"], [], "Hai nghĩa siêu phổ biến: cái quạt mát và người hâm mộ ('a huge fan of...')."),
    ("A2", "faucet", "/ˈfɔː.sɪt/", "noun", ["daily"], "A metal water tap fitted over a sink or tub to start and stop flowing water.", "vòi nước", ["faucets"], [
        "Turn off the bathroom faucet tightly while brushing teeth to save clean water.",
        "Fix dripping kitchen faucets promptly before water bills climb."
    ], [
        "Khóa chặt vòi nước phòng tắm trong lúc đánh răng để tiết kiệm nước sạch.",
        "Sửa ngay vòi nước bếp bị rò rỉ trước khi hóa đơn tiền nước tăng cao."
    ], ["turn off the faucet", "leaky faucet", "kitchen faucet"], "Close water faucet tight.", "Turn off the faucet tightly.", "Khóa vòi nước nói 'turn off the faucet' hoặc 'turn off the tap'.", ["tap", "spigot"], [], "'Faucet' (Anh-Mỹ) tương đương 'tap' (Anh-Anh)."),
    ("A2", "furniture", "/ˈfɜː.nɪ.tʃər/", "noun", ["daily"], "Large movable household items such as wooden tables, chairs, beds, and cupboards.", "đồ nội thất", [], [
        "Light pine wood furniture makes small city apartments look bright and airy.",
        "Dust wooden living-room furniture gently once every weekend."
    ], [
        "Đồ nội thất gỗ thông sáng màu giúp căn hộ nhỏ trông sáng sủa và thoáng đãng hơn.",
        "Lau bụi đồ gỗ phòng khách nhẹ nhàng mỗi cuối tuần một lần."
    ], ["wooden furniture", "piece of furniture", "modern furniture"], "We bought two new furnitures.", "We bought two new pieces of furniture.", "'Furniture' luôn là danh từ KHÔNG đếm được — tuyệt đối không thêm '-s' hay 'a/two furniture'.", ["furnishings"], [], "Cảnh báo bẫy thi kinh điển: 'furniture', 'advice', 'information', 'luggage' KHÔNG BAO GIỜ có '-s'!"),
    ("A2", "garbage", "/ˈɡɑː.bɪdʒ/", "noun", ["daily"], "Household kitchen scraps, empty wrappers, and waste items thrown away.", "rác thải", [], [
        "Sort clean recyclable paper separately from wet kitchen garbage daily.",
        "Take sealed garbage bags downstairs before eight o'clock morning pickup."
    ], [
        "Phân loại giấy tái chế sạch riêng khỏi rác bếp ướt hằng ngày.",
        "Đem túi rác đã buộc kín xuống dưới trước giờ thu gom lúc tám giờ sáng."
    ], ["garbage bin", "take out the garbage", "garbage truck"], "Many garbages are outside.", "A lot of garbage is outside.", "'Garbage' không đếm được và chia động từ số ít 'is'.", ["trash", "rubbish", "waste"], [], "3 từ chỉ rác: 'garbage/trash' (Anh-Mỹ), 'rubbish' (Anh-Anh) — đều không đếm được."),
    ("A2", "kettle", "/ˈket.əl/", "noun", ["daily"], "A lidded metal or electric pot with a spout used to boil water for tea or noodles.", "ấm đun nước", ["kettles"], [
        "Fill the electric kettle with filtered water before switching it on for tea.",
        "Unplug the warm whistling kettle safely right after water boils."
    ], [
        "Đổ nước đã lọc vào ấm siêu tốc trước khi bật công tắc pha trà.",
        "Rút phích cắm chiếc ấm đun một cách an toàn ngay sau khi nước sôi."
    ], ["electric kettle", "boil the kettle", "whistling kettle"], "Boil the water inside kettle.", "Boil water in the kettle.", "Đun nước nói ngắn gọn tự nhiên: 'boil the kettle' hoặc 'boil water in the kettle'.", ["tea boiler", "pot"], [], "Người Anh hay nói tắt: 'Put the kettle on!' (Bắc ấm nước pha trà nhé!)."),
    ("A2", "laundry", "/ˈlɔːn.dri/", "noun", ["daily"], "Dirty clothes and bed sheets waiting to be washed, dried, and folded.", "quần áo giặt giũ, việc giặt đồ", [], [
        "Hang damp washed laundry outside on sunny breezy Saturday mornings.",
        "Separate dark wool sweaters from crisp white shirts before doing laundry."
    ], [
        "Phơi quần áo mới giặt ngoài trời vào những buổi sáng thứ Bảy nắng gió.",
        "Tách áo len tối màu khỏi sơ mi trắng tinh trước khi giặt đồ."
    ], ["do the laundry", "laundry basket", "fold laundry"], "I must make laundry today.", "I must do the laundry today.", "Giặt đồ luôn đi với động từ 'do': 'do the laundry' (không dùng 'make').", ["washing"], [], "Việc nhà luôn đi với 'do': 'do the laundry' (giặt đồ), 'do the dishes' (rửa bát)."),
    ("A2", "microwave", "/ˈmaɪ.krə.weɪv/", "noun", ["daily", "technology"], "A compact electric kitchen oven that warms cooked meals rapidly in seconds.", "lò vi sóng", ["microwaves"], [
        "Reheat leftover pumpkin soup for ninety seconds inside a safe glass bowl in the microwave.",
        "Never place foil or metal spoons inside a working microwave."
    ], [
        "Hâm nóng súp bí đỏ thừa trong chín mươi giây bằng bát thủy tinh an toàn trong lò vi sóng.",
        "Không bao giờ đặt giấy bạc hay thìa kim loại vào trong lò vi sóng đang chạy."
    ], ["in the microwave", "microwave oven", "heat in the microwave"], "Heat milk inside microwave.", "Heat milk in the microwave.", "Cần mạo từ xác định 'the': 'heat it in the microwave'.", ["quick oven"], [], "Ghép 'micro' (siêu nhỏ) + 'wave' (sóng) = lò vi sóng."),
    ("A2", "scissors", "/ˈsɪz.əz/", "noun", ["daily"], "A handheld cutting tool with two sharp crossed metal blades joined at a center pin.", "cái kéo", [], [
        "Use sharp paper scissors carefully while crafting winter greeting banners.",
        "Hand closed scissors to classmates with the smooth plastic handle facing forward."
    ], [
        "Dùng chiếc kéo cắt giấy sắc cẩn thận khi làm băng-rôn chúc mừng mùa đông.",
        "Đưa chiếc kéo đã khép cho bạn cùng lớp với phần tay cầm nhựa hướng ra trước."
    ], ["pair of scissors", "sharp scissors", "cut with scissors"], "Pass me a scissor please.", "Pass me a pair of scissors, please.", "Cái kéo gồm hai lưỡi nên luôn ở dạng số nhiều 'scissors' (hoặc 'a pair of scissors').", ["shears", "cutters"], [], "Nhớ bộ 3 vật có 2 phần luôn số nhiều: 'scissors', 'glasses', 'jeans'."),
    ("A2", "shower", "/ˈʃaʊ.ər/", "noun", ["daily"], "A bathroom spray nozzle washing your standing body, or a brief fall of rain.", "vòi sen tắm, cơn mưa rào", ["showers"], [
        "A quick warm evening shower helps tired shoulders relax calmly before sleep.",
        "Light spring showers refreshed dusty park trees within fifteen minutes."
    ], [
        "Tắm vòi sen nước ấm nhanh buổi tối giúp bờ vai mỏi thư giãn êm ái trước khi ngủ.",
        "Những cơn mưa rào mùa xuân nhẹ làm tươi mát cây xanh công viên chỉ trong mười lăm phút."
    ], ["take a shower", "hot shower", "spring shower"], "I am making a shower.", "I am taking a shower.", "Tắm vòi sen dùng động từ 'take a shower' hoặc 'have a shower', không dùng 'make'.", ["rain burst", "rinse"], ["bath"], "Tắm vòi sen = 'take a shower'; tắm bồn = 'take a bath'."),
    ("A2", "trash", "/træʃ/", "noun", ["daily"], "Empty packaging, broken scraps, or waste thrown into bins.", "rác thải", [], [
        "Never drop plastic snack wrappers or empty bottles onto scenic hiking trails as trash.",
        "Empty small bedroom trash cans cleanly every Sunday evening."
    ], [
        "Không bao giờ vứt vỏ bánh nhựa hay chai rỗng ra đường mòn leo núi như rác thải.",
        "Đổ sạch thùng rác nhỏ trong phòng ngủ vào mỗi tối Chủ nhật."
    ], ["trash can", "take out the trash", "pick up trash"], "Put trashes inside bin.", "Put the trash inside the bin.", "'Trash' luôn không đếm được, không thêm '-es' thành 'trashes'.", ["garbage", "rubbish"], [], "'Trash can' (Mỹ) = 'rubbish bin' (Anh)."),

    # --- School, Hobbies & Work Basics (40) ---
    ("A2", "assignment", "/əˈsaɪn.mənt/", "noun", ["general", "business"], "A specific piece of study work, essay, or project given by a teacher or manager.", "bài tập được giao, nhiệm vụ", ["assignments"], [
        "Finish your short listening assignment early so Friday evening stays free.",
        "Teachers post weekly writing assignments with clear checklists every Monday."
    ], [
        "Hoàn thành sớm bài tập nghe ngắn để tối thứ Sáu được rảnh rỗi.",
        "Giáo viên đăng bài tập viết hằng tuần kèm danh sách kiểm tra rõ ràng mỗi thứ Hai."
    ], ["homework assignment", "submit an assignment", "complete an assignment"], "Do a reading work assignment.", "Complete a reading assignment.", "Nói tự nhiên gọn gàng là 'complete/submit an assignment', không ghép thừa 'work'.", ["task", "project"], [], "Động từ 'assign' (phân công) -> danh từ 'assignment' (nhiệm vụ/bài tập giao)."),
    ("A2", "average", "/ˈæv.ər.ɪdʒ/", "adjective", ["general", "science"], "Typical, ordinary, or calculated by dividing a total sum by the number of items.", "trung bình, bình thường", [], [
        "An average study session lasts fifteen focused minutes with audio enabled.",
        "Her math quiz average climbed steadily from seventy to ninety percent."
    ], [
        "Một buổi học trung bình kéo dài mười lăm phút tập trung có bật âm thanh.",
        "Điểm trung bình kiểm tra toán của cô ấy tăng đều từ bảy mươi lên chín mươi phần trăm."
    ], ["on average", "average speed", "above average"], "In average, I read ten pages.", "On average, I read ten pages.", "Cụm cố định mang nghĩa tính trung bình là 'ON average', không dùng 'in average'.", ["mean", "typical"], ["extreme"], "Nhớ giới từ: 'ON average' (tính trung bình) và 'above/below average'."),
    ("A2", "beginner", "/bɪˈɡɪn.ər/", "noun", ["general"], "Someone who has just recently started learning a language, sport, or skill.", "người mới bắt đầu", ["beginners"], [
        "Clear slow voice recordings give complete beginners confidence on day one.",
        "Every fluent speaker started once as a curious beginner asking questions."
    ], [
        "Bản thu âm giọng chậm rõ ràng mang lại sự tự tin cho người mới học ngay từ ngày đầu.",
        "Mọi người nói lưu loát từng có lúc bắt đầu như một người mới học tò mò đặt câu hỏi."
    ], ["complete beginner", "for beginners", "beginner level"], "This course is for beginers.", "This course is for beginners.", "Gấp đôi chữ 'n' khi thêm '-er' vào 'begin': 'beginner'.", ["novice", "starter"], ["expert"], "Chú ý chính tả: gấp đôi chữ 'n' -> 'be-gi-NN-er'."),
    ("A2", "calculator", "/ˈkæl.kjə.leɪ.tər/", "noun", ["general", "technology"], "A pocket electronic device or app used to add, subtract, multiply, and divide numbers.", "máy tính bỏ túi", ["calculators"], [
        "Check difficult percentage math steps slowly without rushing to use a calculator.",
        "Keep a quiet solar calculator inside your backpack for physics labs."
    ], [
        "Kiểm tra chậm rãi các bước toán phần trăm khó trước khi vội bấm máy tính bỏ túi.",
        "Giữ chiếc máy tính năng lượng mặt trời trong ba lô cho giờ thực hành vật lý."
    ], ["pocket calculator", "use a calculator", "scientific calculator"], "Calculate numbers by calculator.", "Calculate numbers with a calculator.", "Dùng công cụ luôn đi kèm giới từ 'with a calculator'.", ["adding machine"], [], "Động từ 'calculate' (tính toán) -> 'calculator' (máy tính số), khác 'computer'."),
    ("A2", "chapter", "/ˈtʃæp.tər/", "noun", ["general"], "One numbered main section dividing a long novel or textbook.", "chương (sách)", ["chapters"], [
        "Read one short mystery chapter aloud every night to improve fluency.",
        "Chapter three explains past irregular verbs with helpful daily stories."
    ], [
        "Đọc to một chương truyện trinh thám ngắn mỗi tối để cải thiện độ trôi chảy.",
        "Chương ba giải thích động từ bất quy tắc quá khứ qua những câu chuyện đời thường hữu ích."
    ], ["first chapter", "next chapter", "chapter by chapter"], "Open the chapter four now.", "Open to chapter four now.", "Không dùng mạo từ 'the' trước 'chapter + số đếm' (chỉ nói 'Chapter four').", ["section", "unit"], [], "Tương tự 'page 10', 'unit 2', 'chapter 4' đều không dùng 'the'."),
    ("A2", "character", "/ˈkær.ək.tər/", "noun", ["general"], "A person or talking animal inside a story, film, or play, or moral personality.", "nhân vật, tính cách, ký tự", ["characters"], [
        "Lexi the brown otter is a warm helpful companion character across study hubs.",
        "Kind honest character builds lasting friendships faster than flashy prizes."
    ], [
        "Chú rái cá nâu Lexi là nhân vật đồng hành ấm áp, hữu ích khắp các màn hình học tập.",
        "Tính cách tốt bụng chân thành xây dựng tình bạn bền lâu nhanh hơn giải thưởng hào nhoáng."
    ], ["main character", "good character", "cartoon character"], "Pronounce ch as /tʃ/ in character.", "Pronounce ch as /k/ in character.", "Chữ 'ch' đầu của 'character' phát âm là /k/: /ˈkær.ək.tər/, giống 'school' và 'chemist'.", ["figure", "personality"], [], "Âm 'ch' đọc /k/! 3 nghĩa hay dùng: nhân vật truyện, tính cách con người, ký tự văn bản."),
    ("A2", "collect", "/kəˈlekt/", "verb", ["daily", "general"], "To gather interesting stamps, coins, photos, or data together gradually over time.", "sưu tầm, thu thập", ["collects", "collected", "collecting"], [
        "Review your played vocabulary words that the app collects automatically after games.",
        "Children love to collect smooth colorful pebbles along quiet seaside beaches."
    ], [
        "Ôn lại các từ vựng bạn đã chơi mà ứng dụng tự động thu thập sau mỗi ván.",
        "Trẻ em thích nhặt sưu tầm những viên sỏi nhiều màu nhẵn bóng dọc bãi biển yên tĩnh."
    ], ["collect stamps", "collect data", "collect coins"], "He collects postcard as hobby.", "He collects postcards as a hobby.", "Sưu tầm nhiều món dùng số nhiều 'postcards' và nhớ mạo từ 'as a hobby'.", ["gather", "assemble"], ["scatter"], "Động từ 'collect' -> danh từ 'collection' (bộ sưu tập)."),
    ("A2", "competition", "/ˌkɒm.pəˈtɪʃ.ən/", "noun", ["general", "business"], "An organized contest or race where participants test skills to win prizes.", "cuộc thi, sự cạnh tranh", ["competitions"], [
        "Six regional high schools joined Saturday's English storytelling competition.",
        "Friendly competition motivates teams while keeping mutual respect alive."
    ], [
        "Sáu trường trung học trong khu vực đã tham gia cuộc thi kể chuyện tiếng Anh thứ Bảy.",
        "Sự cạnh tranh thân thiện tạo động lực cho các đội trong khi vẫn giữ sự tôn trọng lẫn nhau."
    ], ["win a competition", "enter a competition", "friendly competition"], "Join into the competition.", "Enter the competition.", "Tham gia cuộc thi dùng 'enter a competition' hoặc 'take part in a competition'.", ["contest", "tournament"], ["cooperation"], "Bộ từ cùng gốc: 'compete' (thi đấu) -> 'competition' (cuộc thi) -> 'competitor' (thí sinh)."),
    ("A2", "contest", "/ˈkɒn.test/", "noun", ["general"], "A formal event or game in which people compete for top scores or awards.", "cuộc thi, hội thi", ["contests"], [
        "She won second place in the city winter photography contest.",
        "Spelling contests encourage students to notice tricky double letters closely."
    ], [
        "Cô ấy giành giải nhì trong cuộc thi nhiếp ảnh mùa đông toàn thành phố.",
        "Các cuộc thi đánh vần khuyến khích học sinh chú ý kỹ những chữ cái kép khó."
    ], ["spelling contest", "enter a contest", "win a contest"], "He won the singing contest prize.", "He won the singing contest.", "Đã nói 'won the contest' hoặc 'won a prize in the contest', không ghép cả hai thừa chữ.", ["competition", "match"], [], "Danh từ nhấn âm 1 (/ˈkɒn.test/), động từ tranh chấp nhấn âm 2 (/kənˈtest/)."),
    ("A2", "dictionary", "/ˈdɪk.ʃən.ər.i/", "noun", ["general"], "A reference book or trusted app listing words alphabetically with meanings and IPA.", "từ điển", ["dictionaries"], [
        "Check an audio learner's dictionary whenever vowel stress looks unfamiliar.",
        "Modern digital dictionaries display example sentences alongside clear collocations."
    ], [
        "Tra từ điển học tập có âm thanh bất cứ khi nào trọng âm nguyên âm trông lạ.",
        "Từ điển số hiện đại hiển thị câu ví dụ song song với các cụm từ kết hợp rõ ràng."
    ], ["look up in a dictionary", "bilingual dictionary", "online dictionary"], "Search a word on dictionary.", "Look up a word in a dictionary.", "Tra từ trong từ điển luôn dùng cụm 'look up a word IN a dictionary' (không dùng 'on').", ["lexicon", "glossary"], [], "Nhớ giới từ: 'look it up IN the dictionary'; số nhiều là 'dictionaries'."),
    ("A2", "document", "/ˈdɒk.jə.mənt/", "noun", ["business", "technology"], "An official printed paper or digital text file storing written records.", "tài liệu, văn bản", ["documents"], [
        "Save backup copies of signed travel documents in an encrypted cloud folder.",
        "Export clean PDF study documents before printing handout worksheets."
    ], [
        "Lưu bản sao dự phòng của các giấy tờ du lịch đã ký vào thư mục đám mây mã hóa.",
        "Xuất tài liệu học tập dạng PDF rõ nét trước khi in phiếu bài tập."
    ], ["official document", "save a document", "text document"], "Keep safe all your document.", "Keep all your documents safe.", "Đặt tính từ 'safe' cuối cấu trúc 'keep + tân ngữ + tính từ' và chia số nhiều 'documents'.", ["file", "record"], [], "Động từ 'document' (/ˈdɒk.jə.ment/) là ghi chép làm tài liệu chứng minh."),
    ("A2", "essay", "/ˈes.eɪ/", "noun", ["general"], "A short structured piece of prose writing presenting ideas or arguments on one topic.", "bài luận, bài văn ngắn", ["essays"], [
        "Outline three clear paragraphs before writing your B1 opinion essay.",
        "Short persuasive essays become stronger when supported by real everyday examples."
    ], [
        "Lập dàn ý ba đoạn rõ ràng trước khi viết bài luận nêu quan điểm B1.",
        "Bài luận thuyết phục ngắn trở nên thuyết phục hơn khi có dẫn chứng đời thực."
    ], ["write an essay", "short essay", "essay topic"], "Write a 150-words essay.", "Write a 150-word essay.", "Khi đứng trước danh từ như tính từ ghép có gạch nối, đơn vị giữ số ít: 'a 150-word essay' (không thêm -s).", ["composition", "paper"], [], "Bẫy viết hay gặp: 'a 200-word essay' (word không có -s vì đứng làm tính từ ghép)."),
    ("A2", "exam", "/ɪɡˈzæm/", "noun", ["general"], "A formal timed test checking how well a student understands a subject.", "kỳ thi, bài kiểm tra lớn", ["exams"], [
        "Steady daily review beats exhausting last-minute cramming before final exams.",
        "Bring two blue pens and a student ID card into the exam room."
    ], [
        "Ôn tập đều đặn mỗi ngày hiệu quả hơn hẳn việc học nhồi vào phút chót trước kỳ thi cuối kỳ.",
        "Mang theo hai cây bút xanh và thẻ học sinh vào phòng thi."
    ], ["take an exam", "pass an exam", "final exam"], "We will test an exam Friday.", "We will take an exam on Friday.", "Thi một kỳ thi luôn dùng động từ 'take/sit an exam', không dùng 'test'.", ["examination", "test"], [], "Rút gọn của 'examination'; chú ý cụm: 'take an exam' (đi thi), 'pass/fail an exam'."),
    ("A2", "festival", "/ˈfes.tɪ.vəl/", "noun", ["daily", "travel"], "A joyful seasonal celebration filled with music, lanterns, traditional food, and performances.", "lễ hội", ["festivals"], [
        "Glowing paper lanterns fill lakeside paths during the Autumn Moon Festival.",
        "Winter music festivals bring neighbors together around warm cocoa stands."
    ], [
        "Đèn lồng giấy rực sáng ngập tràn lối đi ven hồ trong lễ hội Trung Thu.",
        "Lễ hội âm nhạc mùa đông gắn kết hàng xóm quanh những quầy ca cao ấm."
    ], ["music festival", "lantern festival", "winter festival"], "Celebrate on a winter festival.", "Celebrate at a winter festival.", "Tham gia tại lễ hội dùng giới từ 'at a festival', khác 'on holiday'.", ["carnival", "celebration"], [], "Gốc 'fest-' gợi không khí vui tươi: 'festival' (lễ hội), 'festive' (rộn ràng lễ hội)."),
    ("A2", "geography", "/dʒiˈɒɡ.rə.fi/", "noun", ["science", "general"], "The study of Earth's mountains, rivers, oceans, weather climates, and human regions.", "môn địa lý", [], [
        "Reading world maps in geography class helps travelers plan mountain routes.",
        "Vietnam's diverse coastal geography includes scenic bays, deltas, and highlands."
    ], [
        "Đọc bản đồ thế giới trong giờ địa lý giúp người đi du lịch lên kế hoạch cung đường núi.",
        "Địa lý đa dạng của Việt Nam gồm các vịnh đẹp, đồng bằng và vùng cao nguyên."
    ], ["world geography", "study geography", "geography map"], "Geography are my favorite subject.", "Geography is my favorite subject.", "Tên các môn học ('geography', 'history', 'mathematics') luôn chia động từ số ít 'is'.", ["earth science"], [], "Gốc Hy Lạp 'geo-' (Trái Đất) + 'graph' (viết/vẽ) = môn Địa lý."),
    ("A2", "grade", "/ɡreɪd/", "noun", ["general"], "A letter or number mark showing quiz quality, or one school year level.", "điểm số, lớp học (cấp lớp)", ["grades"], [
        "Careful mistake checks steadily raise both reading scores and term grades.",
        "Her younger cousin started fifth grade happily with a bright new backpack."
    ], [
        "Kiểm tra lỗi cẩn thận giúp nâng đều cả điểm đọc hiểu lẫn điểm tổng kết học kỳ.",
        "Em họ cô ấy bước vào lớp năm vui vẻ với chiếc ba lô mới rực rỡ."
    ], ["good grades", "fifth grade", "passing grade"], "He got high mark grade.", "He got a high grade.", "Không ghép 'mark grade' trùng nhau; dùng 'a high grade' hoặc 'a high mark'.", ["score", "mark", "level"], [], "Ở trường học Mỹ, 'fifth grade' = lớp 5 (Anh gọi 'Year 5'); 'good grades' = điểm cao."),
    ("A2", "grammar", "/ˈɡræm.ər/", "noun", ["general"], "The structured rules explaining how words change form and join into clear sentences.", "ngữ pháp", [], [
        "Learning grammar inside short meaningful stories sticks far longer than bare charts.",
        "Clear Vietnamese grammar explanations show why distractors fail."
    ], [
        "Học ngữ pháp trong những câu chuyện ngắn giàu ý nghĩa nhớ lâu hơn bảng biểu khô khan.",
        "Giải thích ngữ pháp tiếng Việt rõ ràng chỉ ra vì sao các phương án nhiễu lại sai."
    ], ["grammar rule", "English grammar", "grammar mistake"], "Two grammars are difficult.", "Two grammar rules are difficult.", "'Grammar' là danh từ không đếm được; muốn đếm phải nói 'grammar rules'.", ["syntax", "structure"], [], "Chú ý chính tả kết thúc bằng '-ar' ('grammAR'), KHÔNG phải '-er'!"),
    ("A2", "gym", "/dʒɪm/", "noun", ["daily"], "An indoor exercise hall equipped with mats, weights, bikes, or indoor courts.", "phòng tập thể dục", ["gyms"], [
        "Morning stretches at the community gym keep office workers energetic.",
        "Bring clean indoor sneakers whenever exercising inside the school gym."
    ], [
        "Các bài giãn cơ buổi sáng tại phòng tập cộng đồng giúp nhân viên văn phòng tràn năng lượng.",
        "Mang theo giày thể thao sạch dùng trong nhà bất cứ khi nào tập trong phòng thể dục trường."
    ], ["go to the gym", "school gym", "gym clothes"], "He goes to gym every morning.", "He goes to the gym every morning.", "Luôn nhớ mạo từ 'the' trong cụm cố định 'go to THE gym'.", ["fitness center"], [], "Viết tắt của 'gymnasium'; luôn nói 'go to THE gym'."),
    ("A2", "hiking", "/ˈhaɪ.kɪŋ/", "noun", ["travel", "daily"], "Walking briskly for hours along scenic forest, valley, or mountain trails.", "hoạt động đi bộ đường dài/leo núi", [], [
        "Weekend hiking through misty pine forests clears busy thoughts completely.",
        "Pack an extra wool sweater and clean water bottle before mountain hiking."
    ], [
        "Đi bộ đường dài cuối tuần qua rừng thông mờ sương giúp đầu óc thư thái hoàn toàn.",
        "Mang theo áo len dự phòng và bình nước sạch trước khi đi leo núi."
    ], ["go hiking", "hiking trail", "hiking boots"], "We went for hike Sunday.", "We went hiking on Sunday.", "Dùng 'go hiking' (hoặc 'go for a hike') và nhớ 'on Sunday'.", ["trekking", "walking"], [], "Chính tả khi thêm '-ing' bỏ 'e' cuối của 'hike' -> 'hiking'."),
    ("A2", "history", "/ˈhɪs.tər.i/", "noun", ["general"], "All past events of people, nations, and cultures, or the school subject studying them.", "lịch sử, môn lịch sử", ["histories"], [
        "Visiting historic riverside museums makes local history come vividly alive.",
        "Ancient stone bridges tell fascinating history about trade routes."
    ], [
        "Thăm các bảo tàng lịch sử ven sông giúp lịch sử địa phương trở nên sống động.",
        "Những cây cầu đá cổ kể lại câu chuyện lịch sử hấp dẫn về các tuyến giao thương."
    ], ["world history", "history museum", "in history"], "History teach us many lessons.", "History teaches us many lessons.", "Môn học/khái niệm 'History' chia ngôi ba số ít 'teaches'.", ["past events", "heritage"], ["future"], "Đọc nhanh 2-3 âm: HIS-t(ə)-ry /ˈhɪs.tər.i/."),
    ("A2", "homework", "/ˈhəʊm.wɜːk/", "noun", ["general", "daily"], "Short practice exercises students complete at home after school lessons.", "bài tập về nhà", [], [
        "Complete your grammar homework carefully right after dinner while focus is fresh.",
        "Doing ten minutes of speaking homework daily builds confidence steadily."
    ], [
        "Làm cẩn thận bài tập ngữ pháp về nhà ngay sau bữa tối khi sự tập trung còn tỉnh táo.",
        "Làm mười phút bài tập nói hằng ngày giúp xây dựng sự tự tin đều đặn."
    ], ["do homework", "finish homework", "homework assignment"], "Teacher gave many homeworks.", "The teacher gave a lot of homework.", "'Homework' luôn KHÔNG đếm được — tuyệt đối không bao giờ viết 'homeworks'!", ["home study", "schoolwork"], [], "Luật sắt không đếm được: 'do homework' / 'a lot of homework' (KHÔNG s)."),
    ("A2", "keyboard", "/ˈkiː.bɔːd/", "noun", ["technology", "daily"], "The set of lettered keys pressed to type text on laptops, phones, or play piano notes.", "bàn phím, đàn phím", ["keyboards"], [
        "Keep both elbows relaxed beside a clean desk keyboard while typing emails.",
        "Backlit laptop keyboards help writers see keys gently during evening study."
    ], [
        "Giữ hai khuỷu tay thư giãn cạnh bàn phím máy tính gọn gàng khi gõ email.",
        "Bàn phím máy tính xách tay có đèn nền giúp người viết nhìn rõ phím dịu mắt vào buổi tối."
    ], ["type on a keyboard", "wireless keyboard", "keyboard shortcut"], "Press Enter on the key board.", "Press Enter on the keyboard.", "Viết liền một từ 'keyboard' và dùng giới từ 'on' ('type on the keyboard').", ["keypad", "typing keys"], ["mouse"], "Ghép trực tiếp: 'key' (phím) + 'board' (bảng) = bàn phím."),
    ("A2", "magazine", "/ˌmæɡ.əˈziːn/", "noun", ["general", "daily"], "A thin glossy weekly or monthly publication filled with photos, interviews, and articles.", "tạp chí", ["magazines"], [
        "Reading colorful travel magazines builds practical descriptive adjectives naturally.",
        "School libraries keep recent science magazines on neat wooden display racks."
    ], [
        "Đọc tạp chí du lịch đầy màu sắc giúp tích lũy tính từ miêu tả thực tế tự nhiên.",
        "Thư viện trường xếp các số tạp chí khoa học mới nhất trên giá gỗ gọn gàng."
    ], ["fashion magazine", "read a magazine", "online magazine"], "I read it on a magazine.", "I read it in a magazine.", "Đọc nội dung in bên trong sách/báo/tạp chí luôn dùng giới từ 'IN': 'in a magazine'.", ["journal", "periodical"], [], "Phân biệt giới từ: 'IN a book/newspaper/magazine' vs 'ON TV/the internet'."),
    ("A2", "novel", "/ˈnɒv.əl/", "noun", ["general"], "A long printed fictional book telling an imaginary story across many chapters.", "tiểu thuyết", ["novels"], [
        "Reading a graded beginner English novel feels far easier with built-in glossaries.",
        "She finished two heartwarming winter novels during holiday break."
    ], [
        "Đọc một cuốn tiểu thuyết tiếng Anh phân cấp cho người mới dễ hơn hẳn khi có từ vựng chú giải sẵn.",
        "Cô ấy đã đọc xong hai cuốn tiểu thuyết mùa đông ấm áp trong kỳ nghỉ lễ."
    ], ["read a novel", "mystery novel", "classic novel"], "It is a novel fiction book.", "It is a novel.", "'Novel' vốn đã là sách truyện hư cấu dài, không ghép thừa chữ 'fiction book'.", ["story book", "fiction"], ["non-fiction"], "Nghĩa khác (tính từ C1): 'novel' còn nghĩa là mới lạ độc đáo ('a novel idea')."),
    ("A2", "painting", "/ˈpeɪn.tɪŋ/", "noun", ["general", "daily"], "A colorful picture created carefully with brushes and paint on canvas or paper.", "bức tranh sơn màu, hội họa", ["paintings"], [
        "Warm golden oil paintings brightened the quiet university art hallway.",
        "Sunday watercolor painting helps busy engineers unwind calmly."
    ], [
        "Những bức tranh sơn dầu tông vàng ấm làm bừng sáng hành lang nghệ thuật yên tĩnh của trường.",
        "Vẽ màu nước Chủ nhật giúp các kỹ sư bận rộn thư giãn nhẹ nhàng."
    ], ["oil painting", "watercolor painting", "hang a painting"], "Look at this nice paint.", "Look at this nice painting.", "'Paint' là chất sơn; bức tranh hoàn chỉnh gọi là 'painting'.", ["artwork", "canvas"], [], "'Paint' (sơn / hành động sơn) -> 'painting' (bức tranh) -> 'painter' (họa sĩ)."),
    ("A2", "paragraph", "/ˈpær.ə.ɡrɑːf/", "noun", ["general"], "A distinct short group of sentences focused around one main idea inside text.", "đoạn văn", ["paragraphs"], [
        "Begin each new paragraph with a clear topic sentence introducing the point.",
        "Read the second paragraph again to spot why the meeting moved to Friday."
    ], [
        "Bắt đầu mỗi đoạn văn mới bằng một câu chủ đề rõ ràng giới thiệu luận điểm.",
        "Đọc lại đoạn văn thứ hai để tìm lý do cuộc họp dời sang thứ Sáu."
    ], ["first paragraph", "write a paragraph", "short paragraph"], "Read in paragraph two.", "Read paragraph two.", "Tương tự 'page/chapter', không chèn 'in' hay 'the' trước 'paragraph two' khi chỉ dẫn đọc.", ["passage", "section"], ["sentence"], "Cấu trúc bài viết: 'word' -> 'sentence' -> 'paragraph' -> 'essay'."),
    ("A2", "piano", "/piˈæn.əʊ/", "noun", ["daily"], "A large black-and-white stringed keyboard instrument producing rich musical tones.", "đàn dương cầm, pi-a-nô", ["pianos"], [
        "Soft winter piano melodies echoed gently across the empty school hall.",
        "Practicing scales on the piano builds steady finger rhythm."
    ], [
        "Những giai điệu pi-a-nô mùa đông êm dịu vang nhẹ khắp hội trường vắng.",
        "Luyện chạy ngón trên đàn pi-a-nô giúp rèn nhịp tay vững vàng."
    ], ["play the piano", "grand piano", "piano lesson"], "She plays piano nicely.", "She plays the piano nicely.", "Trước tên nhạc cụ luôn dùng mạo từ 'the': 'play THE piano'.", ["grand keyboard"], [], "Số nhiều của 'piano' chỉ thêm '-s': 'pianos'; nhớ luôn dùng 'play THE piano'."),
    ("A2", "poem", "/ˈpəʊ.ɪm/", "noun", ["general"], "A short creative piece of writing arranged in rhythmic lines that often rhyme.", "bài thơ", ["poems"], [
        "Children recited a short winter poem aloud during Friday's celebration.",
        "Reading rhythmic poems trains natural English word stress clearly."
    ], [
        "Các em nhỏ đọc vang một bài thơ mùa đông ngắn trong lễ kỷ niệm thứ Sáu.",
        "Đọc những bài thơ có nhịp điệu giúp rèn trọng âm từ tiếng Anh tự nhiên rõ ràng."
    ], ["write a poem", "short poem", "recite a poem"], "He wrote a poetry.", "He wrote a poem.", "Đếm được một bài dùng 'a poem', còn 'poetry' là danh từ không đếm được chỉ thơ ca nói chung.", ["verse", "rhyme"], ["prose"], "Phân biệt: 'a poem' (1 bài thơ, đếm được) vs 'poetry' (thơ ca nói chung, không đếm được)."),
    ("A2", "prize", "/praɪz/", "noun", ["general", "business"], "A trophy, book, or reward presented to the winner of a competition or game.", "giải thưởng, phần thưởng", ["prizes"], [
        "First prize in the speaking contest includes a year of free digital library access.",
        "Every team finishing five clean rounds unlocks a festive otter badge prize."
    ], [
        "Giải nhất cuộc thi nói bao gồm một năm truy cập thư viện số miễn phí.",
        "Mỗi đội hoàn thành năm vòng sạch sẽ đều mở khóa phần thưởng huy hiệu rái cá lễ hội."
    ], ["first prize", "win a prize", "prize winner"], "She won the first price.", "She won first prize.", "Phân biệt: 'prize' /z/ (giải thưởng) vs 'price' /s/ (giá cả hàng hóa).", ["award", "trophy"], ["penalty"], "Cẩn thận cặp gần âm: 'prize' (/z/: giải thưởng) khác 'price' (/s/: giá bán)."),
    ("A2", "quiz", "/kwɪz/", "noun", ["general"], "A short friendly set of questions checking understanding without heavy exam pressure.", "bài trắc nghiệm ngắn, câu đố", ["quizzes"], [
        "Finishing a quick five-question vocabulary quiz strengthens daily recall.",
        "Never skip reading explanations after finishing a tricky grammar quiz."
    ], [
        "Hoàn thành nhanh bài trắc nghiệm từ vựng năm câu giúp củng cố khả năng nhớ hằng ngày.",
        "Đừng bao giờ bỏ qua phần đọc giải thích sau khi làm xong một bài đố ngữ pháp khó."
    ], ["pop quiz", "take a quiz", "grammar quiz"], "Two quizs were easy.", "Two quizzes were easy.", "Số nhiều của 'quiz' nhân đôi 'z' rồi thêm '-es': 'quizzes'.", ["short test", "trivia"], ["final exam"], "Chính tả đặc biệt: gấp đôi z ở số nhiều -> 'quizzes'."),
    ("A2", "scholarship", "/ˈskɒl.ə.ʃɪp/", "noun", ["general", "business"], "Financial grant money awarded to support a hardworking student's tuition.", "học bổng", ["scholarships"], [
        "Strong English essays helped her earn a full university exchange scholarship.",
        "Apply early for autumn community scholarships before May deadlines close."
    ], [
        "Những bài luận tiếng Anh xuất sắc đã giúp cô ấy giành học bổng trao đổi đại học toàn phần.",
        "Nộp hồ sơ sớm cho học bổng cộng đồng mùa thu trước hạn chót tháng Năm."
    ], ["win a scholarship", "full scholarship", "scholarship application"], "He got scholarship last year.", "He won a scholarship last year.", "Giành học bổng nói tự nhiên nhất là 'win/earn a scholarship' kèm mạo từ 'a'.", ["grant", "fellowship"], ["tuition fee"], "'Scholar' (học giả/người học giỏi) + '-ship' = học bổng."),
    ("A2", "score", "/skɔːr/", "noun", ["general", "daily"], "The total points or percentage earned by a player or student in a game or quiz.", "điểm số, tỷ số", ["scores"], [
        "Celebrate steady improvement rather than chasing high scores on day one.",
        "Final match scores tied cleanly at two goals each before overtime."
    ], [
        "Hãy ăn mừng sự tiến bộ đều đặn thay vì chạy theo điểm cao ngay ngày đầu tiên.",
        "Tỷ số trận đấu chung kết hòa hai đều trước hiệp phụ."
    ], ["high score", "final score", "keep score"], "What is your point score?", "What is your score?", "Không nói thừa 'point score'; chỉ cần hỏi 'What is your score?'.", ["total points", "mark"], [], "'Score' vừa là danh từ điểm số, vừa là động từ ghi bàn/ghi điểm."),
    ("A2", "semester", "/sɪˈmes.tər/", "noun", ["general"], "One half of an academic school or college year, lasting roughly four to five months.", "học kỳ", ["semesters"], [
        "Students pick two new elective workshops at the start of each autumn semester.",
        "By the end of the spring semester, her listening fluency felt noticeably stronger."
    ], [
        "Sinh viên chọn hai hội thảo tự chọn mới vào đầu mỗi học kỳ mùa thu.",
        "Đến cuối học kỳ mùa xuân, độ trôi chảy khi nghe của cô ấy đã vững hơn rõ rệt."
    ], ["spring semester", "this semester", "end of the semester"], "In this semester I study coding.", "This semester I am studying coding.", "Trước 'this/next/last semester' không dùng giới từ 'in'.", ["term", "half-year"], [], "'Semester' (hệ 2 học kỳ/năm, hay dùng ở Mỹ/VN) tương tự 'term' (học kỳ)."),
    ("A2", "signature", "/ˈsɪɡ.nə.tʃər/", "noun", ["business"], "Your personal handwritten name confirming agreement on a letter, form, or contract.", "chữ ký", ["signatures"], [
        "Write your official signature neatly on the bottom line of the passport form.",
        "Digital PDF tools let engineers add verified signatures cleanly online."
    ], [
        "Ký chữ ký chính thức của bạn thật ngay ngắn vào dòng cuối mẫu đơn hộ chiếu.",
        "Công cụ PDF số cho phép kỹ sư thêm chữ ký xác thực gọn gàng trực tuyến."
    ], ["digital signature", "put your signature", "handwritten signature"], "Sign your signature here.", "Put your signature here. / Sign here.", "Không lặp nghĩa 'sign your signature'; dùng 'sign here' hoặc 'put your signature here'.", ["autograph", "endorsement"], [], "Động từ 'sign' (chữ g câm) -> danh từ 'signature' (chữ g đọc rõ /ɡ/)."),
    ("A2", "subject", "/ˈsʌb.dʒɪkt/", "noun", ["general"], "An area of school study like biology or math, or the main noun doing an action.", "môn học, chủ đề, chủ ngữ", ["subjects"], [
        "Match every singular subject cleanly with the right third-person verb ending.",
        "History and computer science are her two favorite school subjects."
    ], [
        "Chia đúng mọi chủ ngữ số ít với đuôi động từ ngôi ba thích hợp.",
        "Lịch sử và tin học là hai môn học yêu thích nhất của cô ấy."
    ], ["school subject", "change the subject", "subject line"], "My best subject is English.", "My favorite subject is English.", "Nói môn yêu thích dùng 'favorite subject', không nói 'best subject'.", ["topic", "course"], [], "3 nghĩa thiết yếu: môn học ở trường, chủ đề email/cuộc nói chuyện, chủ ngữ câu."),
    ("A2", "subtitle", "/ˈsʌbˌtaɪ.təl/", "noun", ["general", "technology"], "Written dialogue lines displayed near the bottom of video frames translating speech.", "phụ đề (phim/video)", ["subtitles"], [
        "Watching short science videos with English subtitles boosts listening speed rapidly.",
        "Try turning off bilingual subtitles on your second viewing to test comprehension."
    ], [
        "Xem video khoa học ngắn có phụ đề tiếng Anh giúp tăng nhanh tốc độ nghe.",
        "Thử tắt phụ đề song ngữ ở lần xem thứ hai để kiểm tra khả năng hiểu thực sự."
    ], ["English subtitles", "turn on subtitles", "with subtitles"], "Watch video with subtitle.", "Watch the video with subtitles.", "Phụ đề xuất hiện suốt video luôn dùng dạng số nhiều 'subtitles'.", ["caption", "transcript line"], [], "Luôn dùng số nhiều 'with subtitles' (có phụ đề)."),
    ("A2", "textbook", "/ˈtekst.bʊk/", "noun", ["general"], "A standard instructional coursebook containing lessons, grammar notes, and exercises.", "sách giáo khoa", ["textbooks"], [
        "Compare your audio notes with clear grammar charts inside the A2 textbook.",
        "Donating clean used textbooks helps younger learners save school costs."
    ], [
        "Đối chiếu ghi chú nghe của bạn với bảng ngữ pháp rõ ràng trong sách giáo khoa A2.",
        "Quyên góp sách giáo khoa cũ còn sạch giúp học sinh lớp dưới tiết kiệm chi phí."
    ], ["English textbook", "textbook example", "school textbook"], "Read text book page five.", "Read page five of the textbook.", "Viết liền một từ 'textbook'.", ["coursebook", "manual"], [], "'Text' + 'book' viết liền thành 'textbook'."),
    ("A2", "uniform", "/ˈjuː.nɪ.fɔːm/", "noun", ["daily", "general"], "Matching clothes worn by every student at a school or staff at a workplace.", "đồng phục", ["uniforms"], [
        "Students wore crisp white shirts and navy ties as clean school uniforms.",
        "Iron your summer uniform neatly every Sunday evening before class."
    ], [
        "Học sinh mặc áo sơ mi trắng phẳng phiu và cà vạt xanh đậm làm đồng phục trường gọn gàng.",
        "Ủi phẳng bộ đồng phục mùa hè mỗi tối Chủ nhật trước tuần học."
    ], ["school uniform", "wear a uniform", "in uniform"], "Wear an uniform cleanly.", "Wear a uniform cleanly.", "Mặc dù bắt đầu bằng chữ 'u', âm đầu là /j/ (phụ âm) nên BẮT BUỘC dùng 'a uniform' (không phải 'an').", ["dress code", "outfit"], [], "Bẫy mạo từ kinh điển A2: 'A uniform' (/ˈjuː.../), giống 'a university'."),
    ("A2", "university", "/ˌjuː.nɪˈvɜː.sə.ti/", "noun", ["general"], "A higher education college awarding bachelor, master, and research degrees.", "trường đại học", ["universities"], [
        "She wants to study software engineering at a public university in Hanoi.",
        "Many universities host free summer language workshops for local students."
    ], [
        "Cô ấy muốn học ngành kỹ thuật phần mềm tại một trường đại học công lập ở Hà Nội.",
        "Nhiều trường đại học tổ chức hội thảo ngoại ngữ mùa hè miễn phí cho học sinh địa phương."
    ], ["go to university", "university campus", "university student"], "He studies at an university.", "He studies at a university.", "Âm đầu /j/ nên dùng 'a university', không dùng 'an'; khi nói đi học đại học nói 'at university'.", ["college", "academy"], [], "Bẫy mạo từ: 'a university' (âm /j/) đối chiếu 'an umbrella' (âm /ʌ/)."),
    ("A2", "vocabulary", "/vəˈkæb.jə.lər.i/", "noun", ["general"], "All the words a person knows and uses effectively in speaking or writing.", "từ vựng, vốn từ", ["vocabularies"], [
        "Learning words together with collocations doubles your active speaking vocabulary.",
        "Every short bilingual story introduces practical A2 travel vocabulary."
    ], [
        "Học từ đi kèm cụm từ kết hợp giúp nhân đôi vốn từ vựng nói chủ động của bạn.",
        "Mỗi câu chuyện song ngữ ngắn đều giới thiệu từ vựng du lịch A2 thực tế."
    ], ["build vocabulary", "active vocabulary", "vocabulary list"], "Learn new vocabularies daily.", "Learn new vocabulary words daily.", "'Vocabulary' là danh từ tập hợp không đếm được khi chỉ vốn từ chung — không nói 'vocabularies' để đếm từng từ lẻ!", ["lexicon", "word stock"], [], "Cảnh báo bẫy: nói 'new words' hoặc 'vocabulary items', không đếm từng từ là 'two vocabularies'!"),
    ("A2", "website", "/ˈweb.saɪt/", "noun", ["technology", "business"], "A connected set of pages on the internet published under one address.", "trang web", ["websites"], [
        "Check trusted public websites ending in dot gov or dot edu for verified safety rules.",
        "Bookmark your favorite practice website so morning study starts in one tap."
    ], [
        "Kiểm tra các trang web công uy tín có đuôi .gov hoặc .edu cho các quy tắc an toàn xác thực.",
        "Đánh dấu trang web luyện tập yêu thích để buổi học sáng bắt đầu chỉ bằng một chạm."
    ], ["visit a website", "educational website", "on the website"], "I read it in the website.", "I read it on the website.", "Truy cập xem thông tin trên mạng/web luôn dùng giới từ 'on': 'on the website'.", ["site", "web portal"], [], "Giới từ mạng: 'ON a website', 'ON the internet'."),

    # --- Everyday A2 Verbs & Adjectives (~110 entries -> ~185 total in file!) ---
    ("A2", "accept", "/əkˈsept/", "verb", ["general", "business"], "To gladly receive a gift, invitation, offer, or apology as valid.", "chấp nhận, nhận lời", ["accepts", "accepted", "accepting"], [
        "They happily accept polite meeting invitations sent two days in advance.",
        "Do all neighborhood bookshops accept contactless phone payments now?"
    ], [
        "Họ vui vẻ nhận lời mời họp lịch sự được gửi trước hai ngày.",
        "Mọi hiệu sách trong khu phố bây giờ có chấp nhận thanh toán chạm bằng điện thoại không?"
    ], ["accept an invitation", "accept payment", "widely accepted"], "Wait vs except vs accept.", "Do not confuse accept with except.", "Phân biệt rõ: 'accept' (chấp nhận, động từ) vs 'except' (ngoại trừ, giới từ).", ["receive", "agree to"], ["refuse", "reject"], "Mẹo nghĩa: 'accept' (nhận vào: A-ccept) vs 'except' (loại trừ ra: EX-cept)."),
    ("A2", "admire", "/ədˈmaɪər/", "verb", ["daily", "general"], "To look at someone or something with warm respect, delight, and appreciation.", "ngưỡng mộ, khâm phục", ["admires", "admired", "admiring"], [
        "Tourists paused along the stone bridge to admire glowing evening lanterns.",
        "I deeply admire learners who practice steadily for fifteen minutes every single day."
    ], [
        "Du khách dừng chân trên cầu đá ngắm nhìn những chiếc đèn lồng buổi tối rực rỡ.",
        "Tôi vô cùng ngưỡng mộ những người học luyện tập bền bỉ mười lăm phút mỗi ngày."
    ], ["admire the view", "deeply admire", "admire someone for"], "I admire his patient.", "I admire him for his patience.", "Ngưỡng mộ ai về điều gì dùng 'admire someone FOR + Danh từ' ('patience' là danh từ).", ["respect", "appreciate"], ["despise"], "Cấu trúc chuẩn: 'admire someone FOR + tính cách/thành tựu'."),
    ("A2", "advise", "/ədˈvaɪz/", "verb", ["business", "general"], "To give thoughtful helpful suggestions about what someone ought to do.", "khuyên bảo, tư vấn", ["advises", "advised", "advising"], [
        "Doctors advise patients to drink warm fluids and rest calmly during fevers.",
        "Mentors advise beginners not to translate word for word while speaking."
    ], [
        "Bác sĩ khuyên bệnh nhân uống nước ấm và nghỉ ngơi yên tĩnh khi bị sốt.",
        "Người hướng dẫn khuyên người mới học không dịch từng chữ một khi đang nói."
    ], ["advise someone to", "strongly advise", "advise against"], "He advised me going early.", "He advised me to go early.", "'Advise + người + TO V' (có người nghe dùng to V), không người nghe mới dùng 'advise + V-ing'.", ["recommend", "counsel"], ["discourage"], "Chú ý chính tả: động từ viết 'adviSe' (/z/), danh từ là 'adviCe' (/s/) và không đếm được!"),
    ("A2", "apologize", "/əˈpɒl.ə.dʒaɪz/", "verb", ["daily", "business"], "To tell someone sincerely that you are sorry for a mistake or delay.", "xin lỗi", ["apologizes", "apologized", "apologizing"], [
        "Always apologize promptly when arriving late to a shared team meeting.",
        "He called right away to apologize for sending the wrong timetable file."
    ], [
        "Luôn xin lỗi kịp thời khi đến trễ một cuộc họp nhóm chung.",
        "Anh ấy gọi điện ngay để xin lỗi vì đã gửi nhầm tệp thời khóa biểu."
    ], ["apologize for", "apologize to someone", "sincerely apologize"], "I apologize you for the delay.", "I apologize to you for the delay.", "Xin lỗi ai dùng 'apologize TO someone', xin lỗi về việc gì dùng 'FOR + V-ing/N'.", ["say sorry"], ["blame"], "Công thức vàng A2: 'apologize TO + người + FOR + việc gì'."),
    ("A2", "bake", "/beɪk/", "verb", ["daily"], "To cook bread, cookies, or cakes using dry heat inside a closed oven.", "nướng (bánh bằng lò)", ["bakes", "baked", "baking"], [
        "Grandma loves to bake warm cinnamon rolls every crisp Saturday morning.",
        "Check golden crust color carefully after baking cookies for ten minutes."
    ], [
        "Bà thích nướng bánh cuộn quế ấm mỗi sáng thứ Bảy se lạnh.",
        "Kiểm tra kỹ màu vỏ vàng ươm sau khi nướng bánh quy được mười phút."
    ], ["bake bread", "bake a cake", "freshly baked"], "Fry cake inside the oven.", "Bake a cake in the oven.", "Làm bánh trong lò nướng dùng 'bake', còn chiên trên chảo dầu mới dùng 'fry'.", ["roast", "toast"], ["freeze"], "Từ cùng họ: 'bake' (nướng bánh) -> 'baker' (thợ làm bánh) -> 'bakery' (tiệm bánh)."),
    ("A2", "belong", "/bɪˈlɒŋ/", "verb", ["general", "daily"], "To be owned by someone, or fit naturally inside a specific group or place.", "thuộc về", ["belongs", "belonged", "belonging"], [
        "Does this green wool scarf belong to anyone in study room four?",
        "Every clear word note belongs neatly inside its matching topic folder."
    ], [
        "Chiếc khăn len xanh lá này có thuộc về ai trong phòng học số bốn không?",
        "Mỗi ghi chú từ rõ ràng nằm gọn gàng trong thư mục chủ đề tương ứng của nó."
    ], ["belong to", "sense of belonging", "belong together"], "This book is belonging to me.", "This book belongs to me.", "'Belong' chỉ trạng thái sở hữu nên KHÔNG chia tiếp diễn ('belongs to me', không dùng 'is belonging').", ["pertain to", "fit"], [], "2 luật sắt cho 'belong': luôn đi với giới từ 'TO' và không dùng thì tiếp diễn!"),
    ("A2", "blame", "/bleɪm/", "verb", ["general"], "To hold someone or something responsible for causing an error or problem.", "đổ lỗi, khiển trách", ["blames", "blamed", "blaming"], [
        "Thoughtful teammates fix bugs calmly instead of stopping to blame others.",
        "Do not blame slow Wi-Fi alone if you forgot to save your draft."
    ], [
        "Đồng đội chu đáo bình tĩnh sửa lỗi thay vì dừng lại đổ lỗi cho người khác.",
        "Đừng chỉ đổ lỗi cho Wi-Fi chậm nếu chính bạn quên lưu bản nháp."
    ], ["blame someone for", "take the blame", "to blame"], "He blamed me about the error.", "He blamed me for the error.", "Đổ lỗi cho ai về việc gì dùng giới từ 'for': 'blame someone FOR something'.", ["accuse", "fault"], ["praise", "forgive"], "Cấu trúc chuẩn: 'blame + người + FOR + lỗi' hoặc 'blame + lỗi + ON + người'."),
    ("A2", "blow", "/bləʊ/", "verb", ["daily", "science"], "To push a steady stream of air from your lungs or moving wind across places.", "thổi", ["blows", "blew", "blown", "blowing"], [
        "Cool northern breezes blow gently across city lakes every late afternoon.",
        "Make a silent birthday wish before you blow out all five candles."
    ], [
        "Làn gió bắc mát thổi nhẹ qua các hồ trong thành phố mỗi buổi chiều muộn.",
        "Ước thầm một điều ước sinh nhật trước khi thổi tắt cả năm ngọn nến."
    ], ["blow out", "wind blows", "blow away"], "Wind blowed hard last night.", "The wind blew hard last night.", "Bất quy tắc quá khứ của 'blow' là 'blew' (phân từ 'blown').", ["gust", "puff"], [], "Chuỗi bất quy tắc '-ow -> -ew -> -own': blow -> blew -> blown (giống grow, know, throw)."),
    ("A2", "bother", "/ˈbɒð.ər/", "verb", ["daily"], "To disturb someone's quiet focus, or take small extra effort to do something.", "làm phiền, bận tâm", ["bothers", "bothered", "bothering"], [
        "Sorry to bother you, could you double-check which platform leads to Hue?",
        "Loud phone ringtones bother quiet readers inside public libraries."
    ], [
        "Xin lỗi đã làm phiền bạn, bạn có thể kiểm tra giúp sân ga nào đi Huế không?",
        "Chuông điện thoại to làm phiền những người đọc yên tĩnh trong thư viện công cộng."
    ], ["sorry to bother you", "bother someone", "don't bother"], "Never bother for ask help.", "Never hesitate to ask for help.", "'Bother' là ngoại động từ đi thẳng với người ('bother you'), hoặc 'Sorry to bother you'.", ["disturb", "annoy"], ["comfort"], "Câu mở đầu nhờ giúp đỡ cực lịch sự: 'Sorry to bother you, could you...?'."),
    ("A2", "breathe", "/briːð/", "verb", ["daily", "science"], "To draw fresh air slowly into your lungs and let it calmly back out.", "hít thở", ["breathes", "breathed", "breathing"], [
        "Take ten seconds to breathe slowly and steadily before recording speaking answers.",
        "Open windows wide to breathe crisp fresh mountain air every morning."
    ], [
        "Dành mười giây hít thở chậm và đều trước khi ghi âm phần trả lời nói.",
        "Mở rộng cửa sổ để hít thở không khí núi trong lành mát mẻ mỗi sáng."
    ], ["breathe deeply", "breathe in", "easy to breathe"], "Take a deep breathe now.", "Take a deep breath now.", "Phân biệt: danh từ 'breath' /breθ/ (không e cuối), động từ 'breathe' /briːð/ (có e cuối).", ["inhale", "respire"], [], "Cặp đọc & viết hay nhầm: 'breath' (danh từ: hơi thở, không e) vs 'breathe' (động từ: thở, có e)."),
    ("A2", "care", "/keər/", "verb", ["daily", "general"], "To look after someone kindly, or feel concerned and interested in results.", "quan tâm, chăm sóc", ["cares", "cared", "caring"], [
        "Thoughtful mentors truly care about helping shy learners build steady confidence.",
        "Friends care for injured street kittens until they grow healthy."
    ], [
        "Những người hướng dẫn chu đáo thực sự quan tâm tới việc giúp người học rụt rè tự tin dần lên.",
        "Bạn bè chăm sóc những chú mèo nhỏ bị thương ngoài phố cho tới khi chúng khỏe mạnh."
    ], ["care about", "care for", "take care of"], "She cares of her grandmother.", "She takes care of her grandmother.", "Dùng 'take care OF' (có 'of') HOẶC 'care FOR / ABOUT' (không nói 'care of' đứng riêng).", ["nurture", "mind"], ["neglect"], "Nhớ công thức giới từ: 'care ABOUT' (quan tâm), 'care FOR' / 'take care OF' (chăm sóc)."),
    ("A2", "cheat", "/tʃiːt/", "verb", ["general"], "To act dishonestly during a quiz, exam, or game to gain an unfair score.", "gian lận, quay cóp", ["cheats", "cheated", "cheating"], [
        "Honest learners never cheat by checking answers early—mistakes help memory grow.",
        "Strict anti-cheat guards keep leaderboard rankings fair for every player."
    ], [
        "Người học trung thực không bao giờ gian lận bằng cách xem đáp án sớm — lỗi sai giúp trí nhớ phát triển.",
        "Cơ chế chống gian lận nghiêm ngặt giữ bảng xếp hạng công bằng cho mọi người chơi."
    ], ["cheat on a test", "cheat sheet", "never cheat"], "Don't cheat in quiz.", "Don't cheat on the quiz.", "Gian lận trong kỳ thi thường dùng giới từ 'on' ('cheat on an exam/test') hoặc 'in a game'.", ["deceive", "trick"], ["play fair"], "Học thật mới bền: lỗi sai giúp nhớ sâu ('Mistakes grow memory!')."),
    ("A2", "cheer", "/tʃɪər/", "verb", ["daily"], "To shout joyful encouraging words or clap warmly for friends and teammates.", "cổ vũ, reo hò", ["cheers", "cheered", "cheering"], [
        "Fans jumped up to cheer warmly as our school relay runner crossed first.",
        "A funny otter sticker always helps cheer up a tired friend."
    ], [
        "Khán giả đứng bật dậy cổ vũ nồng nhiệt khi vận động viên tiếp sức trường về đích đầu tiên.",
        "Nhãn dán rái cá ngộ nghĩnh luôn giúp cổ vũ tinh thần cho người bạn đang mệt mỏi."
    ], ["cheer up", "cheer on", "loud cheer"], "Cheer up with your friend!", "Cheer up, my friend! / Let's cheer up our friend!", "'Cheer up!' đứng một mình mang nghĩa 'Vui lên nào!', có tân ngữ thì nói 'cheer someone up'.", ["applaud", "encourage"], ["boo"], "Cụm động từ đầy năng lượng: 'Cheer up!' (Vui lên nhé!), 'cheer on' (cổ vũ ai)."),
    ("A2", "complain", "/kəmˈpleɪn/", "verb", ["daily", "business"], "To express dissatisfaction politely or loudly when service or weather feels poor.", "phàn nàn, than phiền", ["complains", "complained", "complaining"], [
        "Rather than just complain about cold rain, pack a light waterproof poncho.",
        "Guests complained politely to the reception desk about noisy hallway repairs."
    ], [
        "Thay vì chỉ than phiền về cơn mưa lạnh, hãy mang theo một chiếc áo mưa gọn nhẹ.",
        "Khách đã phàn nàn lịch sự với quầy lễ tân về tiếng sửa chữa ồn ào ngoài hành lang."
    ], ["complain about", "complain to", "never complain"], "He complained me about noise.", "He complained to me about the noise.", "'Complain' không đi thẳng với người nghe; phải dùng 'complain TO someone ABOUT something'.", ["protest", "grumble"], ["praise"], "Cặp giới từ chuẩn: 'complain TO + người + ABOUT + vấn đề'; danh từ là 'complaint'."),
    ("A2", "complete", "/kəmˈpliːt/", "verb", ["general", "business"], "To finish every remaining step cleanly so nothing is missing.", "hoàn thành, hoàn tất", ["completes", "completed", "completing"], [
        "Complete all five short speaking prompts steadily to unlock today's goal.",
        "Reviewers check each form twice before confirming the task is complete."
    ], [
        "Hoàn thành đều đặn cả năm câu nói ngắn để mở khóa mục tiêu hôm nay.",
        "Người kiểm tra xem lại từng biểu mẫu hai lần trước khi xác nhận công việc hoàn tất."
    ], ["complete a task", "complete beginner", "completely finished"], "Finish complete the quiz now.", "Complete the quiz now.", "Không ghép đồng thời 'finish' và 'complete'; chỉ dùng một trong hai động từ.", ["finish", "accomplish"], ["abandon", "start"], "'Complete' vừa là động từ (hoàn thành), vừa là tính từ (đầy đủ hoàn chỉnh)."),
    ("A2", "continue", "/kənˈtɪn.juː/", "verb", ["general"], "To keep going smoothly without stopping after a short pause.", "tiếp tục", ["continues", "continued", "continuing"], [
        "Tap Continue Playing after reading explanations to enter round two smoothly.",
        "Light spring rain continued gently through early afternoon."
    ], [
        "Chạm Tiếp Tục Chơi sau khi đọc giải thích để bước sang vòng hai suôn sẻ.",
        "Mưa xuân nhẹ tiếp tục rơi dịu êm suốt đầu giờ chiều."
    ], ["continue doing", "continue to grow", "to be continued"], "Continue your study ahead.", "Continue studying / Continue your studies.", "Dùng 'continue + V-ing' hoặc 'continue to V', không ghép thừa 'ahead'.", ["proceed", "resume"], ["stop", "halt"], "Từ đồng nghĩa hay thấy trong game: 'Continue' -> tiếp tục vòng tiếp theo."),
    ("A2", "cover", "/ˈkʌv.ər/", "verb", ["daily", "general"], "To place cloth, soil, or lids safely over something, or include a topic.", "che phủ, bao phủ, bao gồm", ["covers", "covered", "covering"], [
        "Cover simmering soup pots loosely with glass lids so steam escapes safely.",
        "Our A2 unit covers everyday travel, shopping, health, and weekend conversations."
    ], [
        "Đậy hờ nồi súp đang sôi liu riu bằng nắp kính để hơi nước thoát ra an toàn.",
        "Bài học A2 của chúng tôi bao gồm hội thoại du lịch, mua sắm, sức khỏe và cuối tuần."
    ], ["cover with", "cover a topic", "book cover"], "Snow covered to the road.", "Snow covered the road.", "Động từ chủ động 'cover' đi trực tiếp với tân ngữ ('cover the road'), bị động mới dùng 'be covered WITH/BY snow'.", ["wrap", "include"], ["uncover", "expose"], "Chủ động: 'Snow covered the hills' (không giới từ); Bị động: 'The hills were covered WITH snow'."),
    ("A2", "cross", "/krɒs/", "verb", ["travel", "daily"], "To walk, drive, or sail cleanly from one side of a road or river to the other.", "băng qua, đi qua", ["crosses", "crossed", "crossing"], [
        "Wait for green pedestrian lights and watch both ways before you cross busy roads.",
        "Small wooden ferries cross the peaceful emerald river every twenty minutes."
    ], [
        "Đợi đèn xanh cho người đi bộ và quan sát hai bên trước khi băng qua đường đông.",
        "Những chuyến phà gỗ nhỏ qua dòng sông xanh êm đềm mỗi hai mươi phút."
    ], ["cross the street", "cross out", "cross your fingers"], "Cross over the bridge carefully.", "Cross the bridge carefully.", "'Cross' bản thân đã mang nghĩa đi qua, không thêm 'over/across' gây thừa.", ["traverse", "pass over"], ["stay"], "Cụm dễ thương: 'Cross your fingers!' = Chúc may mắn nhé!"),
    ("A2", "cycle", "/ˈsaɪ.kəl/", "verb", ["daily", "travel"], "To ride a two-wheeled bicycle smoothly along park lanes or city streets.", "đạp xe", ["cycles", "cycled", "cycling"], [
        "Students cycle together along shaded riverside bike paths every clear morning.",
        "Wear a bright safety vest when cycling home near twilight."
    ], [
        "Học sinh cùng nhau đạp xe dọc theo lối đi ven sông râm mát mỗi sáng trong lành.",
        "Hãy mặc áo phản quang sáng màu khi đạp xe về nhà lúc gần tối."
    ], ["cycle to school", "cycling path", "go cycling"], "He cycles a bicycle daily.", "He cycles to school daily.", "'Cycle' đã nghĩa là đi xe đạp rồi; nếu nhắc xe dùng 'ride a bicycle'.", ["bike", "pedal"], ["walk"], "Từ 'cycle' = chu kỳ / đạp xe -> 'cyclist' (người đi xe đạp), 'bicycle' (xe hai bánh)."),
    ("A2", "decorate", "/ˈdek.ə.reɪt/", "verb", ["daily"], "To make a room, cake, or tree look festive and cheerful using lights or ribbons.", "trang trí", ["decorates", "decorated", "decorating"], [
        "Friends gather cheerfully to decorate pine branches with golden paper stars.",
        "Fresh berries decorate creamy holiday pastries beautifully."
    ], [
        "Bạn bè tụ họp vui vẻ để trang trí cành thông bằng những ngôi sao giấy vàng.",
        "Quả mọng tươi trang trí những chiếc bánh kem ngày lễ thật đẹp mắt."
    ], ["decorate with", "decorate a room", "holiday decorations"], "Decorate room by balloons.", "Decorate the room with balloons.", "Trang trí bằng vật gì luôn dùng giới từ 'with': 'decorate X WITH Y'.", ["adorn", "trim"], [], "Động từ 'decorate' -> danh từ 'decoration' (đồ trang trí)."),
    ("A2", "destroy", "/dɪˈstrɔɪ/", "verb", ["science", "general"], "To damage something so severely that it can no longer be repaired or used.", "phá hủy, tàn phá", ["destroys", "destroyed", "destroying"], [
        "Sudden mountain floods can destroy fragile wooden bridges overnight.",
        "Never destroy ancient forest habitats by leaving unattended campfires."
    ], [
        "Lũ quét vùng núi đột ngột có thể phá hủy những cây cầu gỗ mong manh chỉ sau một đêm.",
        "Không bao giờ tàn phá môi trường sống rừng cổ bằng cách bỏ mặc lửa trại."
    ], ["completely destroy", "destroy evidence", "destroy habitats"], "Storm destroied five trees.", "The storm destroyed five trees.", "Nguyên âm 'o' + '-y' khi chia ngôi 3 hay quá khứ GIỮ NGUYÊN 'y': 'destroys', 'destroyed'.", ["ruin", "wreck"], ["build", "create"], "Lưu ý chính tả: 'o' + 'y' không đổi thành 'i' ('destroyed', không viết 'destroied')."),
    ("A2", "discuss", "/dɪˈskʌs/", "verb", ["general", "business"], "To talk thoughtfully with teammates or classmates about options, views, or solutions.", "thảo luận, bàn bạc", ["discusses", "discussed", "discussing"], [
        "Let us discuss three practical ways to practice speaking clearly every evening.",
        "Book club members meet Fridays to discuss one short story chapter."
    ], [
        "Hãy cùng thảo luận ba cách thực tế để luyện nói rõ ràng mỗi buổi tối.",
        "Thành viên câu lạc bộ sách gặp nhau thứ Sáu để thảo luận một chương truyện ngắn."
    ], ["discuss a topic", "discuss with", "openly discuss"], "Let us discuss about this problem.", "Let us discuss this problem.", "Cảnh báo bẫy thi kinh điển: động từ 'discuss' KHÔNG BAO GIỜ đi với giới từ 'about' ('discuss + vấn đề')!", ["debate", "talk over"], ["ignore"], "Luật sắt: 'talk ABOUT X' (có about) nhưng 'discuss X' (KHÔNG about); danh từ 'discussion about X'."),
    ("A2", "divide", "/dɪˈvaɪd/", "verb", ["general", "science"], "To split a cake, group, or number cleanly into equal smaller parts.", "chia, phân chia", ["divides", "divided", "dividing"], [
        "Divide the warm cinnamon cake evenly into eight neat slices for everyone.",
        "Twenty divided by four equals five exactly."
    ], [
        "Chia đều chiếc bánh quế ấm thành tám lát gọn gàng cho mọi người.",
        "Hai mươi chia cho bốn bằng đúng năm."
    ], ["divide into", "divide by", "evenly divided"], "Divide class to two groups.", "Divide the class into two groups.", "Chia thành các phần dùng giới từ 'into': 'divide A INTO B'; phép chia toán dùng 'divide by'.", ["split", "separate"], ["combine", "multiply"], "Nhớ cặp giới từ: 'divide INTO parts' (chia thành phần) và 'divide BY two' (chia cho 2)."),
    ("A2", "earn", "/ɜːn/", "verb", ["business", "daily"], "To receive money through regular work, or gain XP points and badges via effort.", "kiếm (tiền), đạt được (điểm/lòng tin)", ["earns", "earned", "earning"], [
        "Learners earn steady XP rewards by finishing fresh rounds honestly.",
        "Many college students work part-time at cafes to earn extra pocket money."
    ], [
        "Người học tích lũy điểm XP đều đặn khi hoàn thành trung thực các vòng chơi mới.",
        "Nhiều sinh viên đại học làm thêm bán thời gian ở quán cà phê để kiếm thêm tiền tiêu vặt."
    ], ["earn money", "earn points", "earn trust"], "He earns much wage monthly.", "He earns a good salary monthly.", "'Earn' đi với 'money / a living / a salary / XP points', không ghép 'much wage'.", ["gain", "make"], ["spend", "lose"], "Phát âm âm dài /ɜːn/ giống 'learn' (học) -> 'learn to earn'!"),
    ("A2", "enter", "/ˈen.tər/", "verb", ["general", "daily"], "To walk inside a building or room, type data into a box, or join a contest.", "bước vào, nhập vào, tham gia", ["enters", "entered", "entering"], [
        "Take off muddy rain boots before you enter the clean library reading hall.",
        "Enter your concise English sentence carefully into the writing box."
    ], [
        "Cởi bỏ ủng đi mưa dính bùn trước khi bước vào phòng đọc thư viện sạch sẽ.",
        "Nhập cẩn thận câu tiếng Anh súc tích của bạn vào ô viết bài."
    ], ["enter a room", "enter data", "enter a contest"], "He entered into the room.", "He entered the room.", "Động từ 'enter' mang nghĩa đi vào phòng vật lý KHÔNG dùng giới từ 'into' ('enter the room').", ["step into", "input"], ["exit", "leave"], "Luật sắt: 'enter the room' (không into); chỉ dùng 'enter into' cho hợp đồng/thảo luận trừu tượng."),
    ("A2", "escape", "/ɪˈskeɪp/", "verb", ["daily", "general"], "To break free from danger, cages, or stressful noisy city crowds.", "trốn thoát, thoát khỏi", ["escapes", "escaped", "escaping"], [
        "Families visit cool pine mountain villages to escape summer city heat.",
        "Two tiny goldfish tried to escape while cleaning their glass bowl."
    ], [
        "Các gia đình lên những ngôi làng núi thông mát mẻ để trốn cái nóng mùa hè thành phố.",
        "Hai chú cá vàng nhỏ suýt nhảy ra ngoài trong lúc lau rửa bể kính."
    ], ["escape from", "narrow escape", "escape the heat"], "He escaped from the trap easy.", "He escaped from the trap easily.", "Bổ nghĩa cho động từ 'escaped' phải dùng trạng từ 'easily'.", ["flee", "get away"], ["stay", "get caught"], "Sau 'escape' khi có động từ làm theo sau dùng V-ing: 'escape doing something'."),
    ("A2", "expect", "/ɪkˈspekt/", "verb", ["general", "business"], "To believe calmly that something will happen or someone will arrive soon.", "mong đợi, dự kiến", ["expects", "expected", "expecting"], [
        "We expect crisp sunny skies tomorrow after tonight's rain clears.",
        "Beginners cannot expect instant perfection without steady patient practice."
    ], [
        "Chúng tôi dự kiến ngày mai trời sẽ nắng hanh sau khi cơn mưa tối nay tạnh.",
        "Người mới học không thể mong đợi hoàn hảo ngay lập tức nếu thiếu luyện tập kiên nhẫn."
    ], ["expect to see", "as expected", "expect rain"], "I am expecting you arriving soon.", "I expect you to arrive soon.", "Cấu trúc chuẩn: 'expect + (tân ngữ) + TO + V nguyên mẫu'.", ["anticipate", "await"], ["doubt"], "Phân biệt: 'wait for' (chờ đợi về mặt thời gian) vs 'expect' (dự đoán/kỳ vọng trong đầu)."),
    ("A2", "fail", "/feɪl/", "verb", ["general"], "To not succeed in passing a test, completing a task, or working properly.", "trượt, thất bại, hỏng", ["fails", "failed", "failing"], [
        "Do not worry if you fail a tricky pronunciation check first—listen again and retry.",
        "Old laptop batteries sometimes fail suddenly in freezing winter weather."
    ], [
        "Đừng lo nếu lần đầu bạn chưa qua một bài kiểm tra phát âm khó — hãy nghe lại và thử lại.",
        "Pin máy tính xách tay cũ đôi khi tụt sập đột ngột trong thời tiết mùa đông giá rét."
    ], ["fail an exam", "fail to do", "without fail"], "He failed in the math exam.", "He failed the math exam.", "Trượt kỳ thi dùng trực tiếp 'fail an exam', không cần giới từ 'in'.", ["flunk", "miss"], ["pass", "succeed"], "Cặp thi cử: 'pass an exam' (đỗ) đối lập 'fail an exam' (trượt)."),
    ("A2", "feed", "/fiːd/", "verb", ["daily"], "To give fresh food or milk to a pet, farm animal, or young baby.", "cho ăn, nuôi ăn", ["feeds", "fed", "feeding"], [
        "Children feed clean sliced carrots to fluffy white rabbits every morning.",
        "Never feed sweet chocolate to pet dogs because cocoa harms them."
    ], [
        "Các em nhỏ cho những chú thỏ trắng lông mượt ăn cà rốt thái lát sạch mỗi sáng.",
        "Không bao giờ cho chó cưng ăn sô-cô-la ngọt vì ca cao gây hại cho chúng."
    ], ["feed a pet", "feed the baby", "breastfeed"], "She feeded the cat fish.", "She fed the cat fish.", "Bất quy tắc rút ngắn '-ee-' thành '-e-': 'feed -> fed -> fed'.", ["nourish", "supply"], ["starve"], "Bất quy tắc giống 'meet -> met': 'feed -> fed -> fed'."),
    ("A2", "fill", "/fɪl/", "verb", ["daily", "general"], "To put water, ink, or words inside an empty space until full.", "làm đầy, điền vào", ["fills", "filled", "filling"], [
        "Fill your reusable water bottle cleanly before morning cycling class.",
        "Fill in each missing preposition carefully after reading the whole sentence."
    ], [
        "Đổ đầy bình nước tái sử dụng sạch trước giờ đạp xe buổi sáng.",
        "Điền cẩn thận từng giới từ còn thiếu sau khi đọc trọn vẹn cả câu."
    ], ["fill in", "fill out", "fill with"], "Fill the cup by hot tea.", "Fill the cup with hot tea.", "Đổ đầy bằng chất gì luôn dùng giới từ 'with': 'fill A WITH B' (không dùng 'by').", ["load", "pack"], ["empty"], "Cụm bài tập: 'fill in the blank' (điền vào chỗ trống), 'fill out a form' (điền đơn)."),
    ("A2", "fold", "/fəʊld/", "verb", ["daily"], "To bend paper, cloth, or clothes neatly over onto themselves.", "gấp, xếp gọn", ["folds", "folded", "folding"], [
        "Fold clean cotton towels neatly into square stacks inside the cupboard.",
        "Children learned how to fold crisp white paper into six-point winter stars."
    ], [
        "Gấp gọn khăn bông sạch thành từng chồng vuông vắn trong tủ.",
        "Trẻ em học cách gấp giấy trắng phẳng phiu thành những ngôi sao mùa đông sáu cánh."
    ], ["fold clothes", "fold in half", "folding chair"], "Fold the paper to half.", "Fold the paper in half.", "Gấp đôi dùng giới từ 'in': 'fold it IN half'.", ["crease", "tuck"], ["unfold"], "Tiền tố phủ định 'un-': 'fold' (gấp lại) đối lập 'unfold' (mở ra)."),
    ("A2", "forgive", "/fəˈɡɪv/", "verb", ["daily", "general"], "To stop feeling angry toward someone who made an honest mistake.", "tha thứ", ["forgives", "forgave", "forgiven", "forgiving"], [
        "Good friends forgive honest misunderstandings quickly after talking calmly.",
        "Forgive yourself gently when forgetting an irregular verb—practice builds memory."
    ], [
        "Bạn tốt tha thứ nhanh chóng những hiểu lầm vô ý sau khi trò chuyện bình tĩnh.",
        "Hãy nhẹ nhàng tha thứ cho chính mình khi lỡ quên một động từ bất quy tắc — luyện tập sẽ tạo trí nhớ."
    ], ["forgive someone for", "easy to forgive", "forgive and forget"], "Forgive me about being late.", "Forgive me for being late.", "Tha thứ cho ai về lỗi gì dùng giới từ 'for': 'forgive someone FOR V-ing'.", ["pardon", "excuse"], ["blame"], "Theo mô hình 'give -> gave -> given': 'forgive -> forgave -> forgiven'."),
    ("A2", "freeze", "/friːz/", "verb", ["science", "daily"], "To turn liquid into solid ice at zero degrees, or pause suddenly.", "đóng băng, đông cứng", ["freezes", "froze", "frozen", "freezing"], [
        "Clean pond water begins to freeze into thin clear ice sheets at zero degrees Celsius.",
        "Freeze extra ripe mango cubes inside sealed bags for quick summer smoothies."
    ], [
        "Nước ao sạch bắt đầu đóng băng thành lớp băng mỏng trong suốt ở không độ C.",
        "Đông đá những miếng xoài chín cắt vuông trong túi kín để xay sinh tố mùa hè nhanh chóng."
    ], ["freezing cold", "freeze food", "freeze up"], "Water freezed overnight.", "Water froze overnight.", "Bất quy tắc: 'freeze -> froze -> frozen'; thời tiết cực lạnh gọi là 'freezing cold'.", ["solidify", "chill"], ["melt", "boil"], "Cặp nhiệt độ đối lập: 'freeze' (đóng băng, 0°C) vs 'melt' (tan chảy) / 'boil' (sôi, 100°C)."),
    ("A2", "gather", "/ˈɡæð.ər/", "verb", ["daily", "general"], "To bring scattered items or friends together in one cheerful place.", "tụ họp, thu thập", ["gathers", "gathered", "gathering"], [
        "Families gather happily around warm hotpot tables on crisp December evenings.",
        "Gather all fallen yellow leaves into a compost pile behind the garden."
    ], [
        "Các gia đình sum họp vui vẻ quanh bàn lẩu ấm áp vào những buổi tối tháng Mười Hai se lạnh.",
        "Gom toàn bộ lá vàng rụng thành đống phân ủ phía sau khu vườn."
    ], ["gather together", "gather information", "family gathering"], "People gathered around of fire.", "People gathered around the fire.", "'Around' nối thẳng với 'the fire', không thêm 'of'.", ["collect", "assemble"], ["scatter", "disperse"], "Danh từ chỉ buổi họp mặt ấm cúng: 'family gathering'."),
    ("A2", "greet", "/ɡriːt/", "verb", ["daily"], "To welcome someone politely with a warm smile, handshake, or friendly hello.", "chào hỏi, đón tiếp", ["greets", "greeted", "greeting"], [
        "Friendly hosts greet arriving learners warmly at the welcome screen.",
        "Always greet neighbors politely with a smile when passing in the hallway."
    ], [
        "Chủ nhà thân thiện chào đón nồng hậu người học khi vừa vào màn hình chào mừng.",
        "Hãy luôn mỉm cười chào hỏi hàng xóm lịch sự khi đi ngang hành lang."
    ], ["greet warmly", "greet guests", "greeting card"], "Greet to your teacher politely.", "Greet your teacher politely.", "'Greet' là ngoại động từ đi thẳng với người được chào ('greet your teacher'), không chèn 'to'.", ["welcome", "salute"], ["ignore"], "Động từ 'greet' -> danh từ 'greeting' ('greeting card' = thiệp chúc mừng)."),
    ("A2", "grow", "/ɡrəʊ/", "verb", ["daily", "science"], "To increase in size, height, or skill naturally over time, or plant crops.", "lớn lên, phát triển, trồng trọt", ["grows", "grew", "grown", "growing"], [
        "Young green bamboo shoots grow remarkably tall after warm spring rains.",
        "Confidence grows steadily when learners speak aloud five minutes daily."
    ], [
        "Măng tre xanh non mọc cao lên nhanh chóng sau những cơn mưa xuân ấm áp.",
        "Sự tự tin lớn dần đều đặn khi người học luyện nói thành tiếng năm phút mỗi ngày."
    ], ["grow up", "grow vegetables", "grow stronger"], "She growed five centimeters.", "She grew five centimeters.", "Quá khứ bất quy tắc của 'grow' là 'grew' (phân từ 'grown').", ["expand", "cultivate"], ["shrink"], "Chuỗi bất quy tắc '-ow -> -ew -> -own': 'grow -> grew -> grown'; 'grow up' = lớn lên trưởng thành."),
    ("A2", "guess", "/ɡes/", "verb", ["general"], "To offer a quick answer without being completely sure yet.", "đoán", ["guesses", "guessed", "guessing"], [
        "Try to guess unfamiliar meanings from surrounding sentence clues before peeking.",
        "Educated guesses work far better when you inspect word prefixes carefully."
    ], [
        "Hãy thử đoán nghĩa từ lạ qua manh mối câu xung quanh trước khi xem gợi ý.",
        "Việc đoán có cơ sở hiệu quả hơn nhiều khi bạn quan sát kỹ tiền tố của từ."
    ], ["guess what", "make a guess", "guess the meaning"], "He guesss the right answer.", "He guesses the right answer.", "Tận cùng '-ss' chia ngôi 3 số ít thêm '-es': 'guesses'.", ["estimate", "predict"], ["know"], "Câu cửa miệng hào hứng: 'Guess what!' (Đoán xem chuyện gì vừa xảy ra nè!)."),
    ("A2", "hang", "/hæŋ/", "verb", ["daily"], "To attach a coat, lantern, or picture from above so it stays suspended nicely.", "treo, mắc lên", ["hangs", "hung", "hanging"], [
        "Hang wet winter coats neatly onto wooden hooks beside the hallway door.",
        "Glowing paper lanterns hang gently from high tree branches during festivals."
    ], [
        "Treo áo khoác mùa đông ướt gọn gàng lên móc gỗ bên cạnh cửa hành lang.",
        "Những chiếc đèn lồng giấy phát sáng được treo nhẹ từ cành cây cao trong dịp lễ hội."
    ], ["hang up", "hang out", "hang on the wall"], "She hanged the photo nicely.", "She hung the photo nicely.", "Treo đồ vật/tranh ảnh dùng bất quy tắc 'hang -> hung -> hung' (không dùng 'hanged' cho đồ vật).", ["suspend", "drape"], ["take down"], "Cụm hay gặp: 'hang up' (treo lên / cúp máy điện thoại), 'hang out' (đi chơi thư giãn cùng bạn)."),
    ("A2", "happen", "/ˈhæp.ən/", "verb", ["general", "daily"], "To take place or occur by chance or plan.", "xảy ra, diễn ra", ["happens", "happened", "happening"], [
        "Honest typing mistakes happen easily when writing fast—always proofread calmly.",
        "What interesting events will happen at school during winter holiday week?"
    ], [
        "Lỗi gõ phím vô ý dễ xảy ra khi viết nhanh — hãy luôn đọc soát lại bình tĩnh.",
        "Những sự kiện thú vị nào sẽ diễn ra ở trường trong tuần nghỉ lễ mùa đông?"
    ], ["what happened", "happen to", "as it happens"], "An accident was happened here.", "An accident happened here.", "'Happen' là nội động từ, TUYỆT ĐỐI KHÔNG bao giờ chia ở thể bị động ('was happened' -> SAI!).", ["occur", "take place"], [], "Lỗi kinh điển cần tránh tuyệt đối: KHÔNG bao giờ viết 'it was happened' — chỉ dùng chủ động 'it happened'!"),
    ("A2", "hide", "/haɪd/", "verb", ["daily"], "To put something out of sight secretly, or keep draft lessons hidden safely.", "giấu, ẩn đi, trốn", ["hides", "hid", "hidden", "hiding"], [
        "Draft quizzes stay hidden from learners until human editors sign off.",
        "Playful kittens love to hide behind soft curtains during hide-and-seek."
    ], [
        "Các bài kiểm tra nháp được ẩn khỏi người học cho tới khi biên tập viên ký duyệt.",
        "Mèo con tinh nghịch thích trốn sau tấm rèm mềm khi chơi trò trốn tìm."
    ], ["hide and seek", "hide behind", "keep hidden"], "He hided behind the door.", "He hid behind the door.", "Bất quy tắc: 'hide -> hid -> hidden'; bỏ 'e' khi thêm '-ing': 'hiding'.", ["conceal", "cover"], ["show", "reveal"], "Trò chơi tuổi thơ: 'hide and seek' (trò trốn tìm); V3 là 'hidden' (gấp đôi d)."),
    ("A2", "hurry", "/ˈhʌr.i/", "verb", ["daily", "travel"], "To move or act much faster than usual because time is running short.", "vội vã, khẩn trương", ["hurries", "hurried", "hurrying"], [
        "No need to hurry through explanations—take full time to read every mistake tip.",
        "Commuters hurried gently onto the dry platform when thunder rumbled."
    ], [
        "Không cần phải vội vàng lướt qua phần giải thích — hãy dành đủ thời gian đọc từng mẹo tránh lỗi.",
        "Người đi làm nhanh chân bước lên sân ga khô ráo khi tiếng sấm ầm ầm vang lên."
    ], ["hurry up", "in a hurry", "no hurry"], "I am in hurry now.", "I am in a hurry now.", "Cụm cố định bắt buộc có mạo từ 'a': 'in a hurry' (đang vội).", ["rush", "dash"], ["slow down"], "Nhắc ai nhanh lên dùng 'Hurry up!'; nói bản thân đang vội dùng 'I'm in A hurry'."),
    ("A2", "imagine", "/ɪˈmædʒ.ɪn/", "verb", ["general"], "To form a clear creative picture or scene inside your mind.", "tưởng tượng", ["imagines", "imagined", "imagining"], [
        "Imagine describing a lively Saturday street market aloud in four natural sentences.",
        "Can you imagine living inside a cozy wooden cabin beside snowy pine trees?"
    ], [
        "Hãy tưởng tượng bạn đang mô tả thành tiếng một khu chợ phố thứ Bảy nhộn nhịp bằng bốn câu tự nhiên.",
        "Bạn có thể tưởng tượng việc sống trong ngôi nhà gỗ ấm cúng cạnh rừng thông tuyết không?"
    ], ["imagine doing", "just imagine", "hard to imagine"], "Imagine to live near the sea.", "Imagine living near the sea.", "Sau động từ 'imagine' dùng V-ing ('imagine living'), không dùng 'to V'.", ["picture", "envision"], [], "Động từ 'imagine' -> danh từ 'imagination' (trí tưởng tượng) -> 'imaginative' (giàu trí tưởng tượng)."),
    ("A2", "include", "/ɪnˈkluːd/", "verb", ["general", "business"], "To contain something as an essential part inside a whole set or package.", "bao gồm, gồm có", ["includes", "included", "including"], [
        "Every rich flashcard entry should include IPA, Vietnamese meaning, and two examples.",
        "Our winter tea gift box includes jasmine leaves, honey, and two ceramic cups."
    ], [
        "Mỗi thẻ từ vựng đầy đủ đều cần bao gồm IPA, nghĩa tiếng Việt và hai câu ví dụ.",
        "Hộp quà trà mùa đông gồm lá trà nhài, mật ong và hai tách gốm."
    ], ["include examples", "price includes", "including taxes"], "The book is including five units.", "The book includes five units.", "'Include' diễn tả thành phần cấu tạo tĩnh nên chia Hiện tại đơn ('includes'), không chia tiếp diễn.", ["contain", "comprise"], ["exclude"], "Cặp đối nghĩa rõ ràng: 'include' (bao gồm) đối lập 'exclude' (loại trừ)."),
    ("A2", "introduce", "/ˌɪn.trəˈdʒuːs/", "verb", ["daily", "business"], "To present yourself or two unfamiliar people warmly by name.", "giới thiệu", ["introduces", "introduced", "introducing"], [
        "Practice how to introduce yourself warmly in thirty clear English seconds.",
        "May I introduce my study partner Lan, who runs our Friday book club?"
    ], [
        "Hãy luyện cách tự giới thiệu bản thân nồng hậu trong ba mươi giây tiếng Anh rõ ràng.",
        "Tôi xin phép giới thiệu bạn học của tôi là Lan, người điều hành câu lạc bộ sách thứ Sáu."
    ], ["introduce yourself", "introduce A to B", "briefly introduce"], "Let me introduce you my friend.", "Let me introduce you to my friend.", "Giới thiệu ai với ai bắt buộc có giới từ 'to': 'introduce someone TO someone else'.", ["present", "acquaint"], [], "Mẫu chuẩn giao tiếp: 'May I introduce A TO B?' và 'introduce yourself'."),
    ("A2", "join", "/dʒɔɪn/", "verb", ["daily", "general"], "To become an active member of a team, club, or conversation, or connect two parts.", "tham gia, gia nhập, nối lại", ["joins", "joined", "joining"], [
        "Join our friendly evening speaking room whenever you have fifteen spare minutes.",
        "Stone bridges join both busy riverbanks cleanly across the old town."
    ], [
        "Hãy tham gia phòng luyện nói buổi tối thân thiện bất cứ khi nào bạn có mười lăm phút rảnh.",
        "Những cây cầu đá nối liền hai bờ sông nhộn nhịp xuyên qua phố cổ."
    ], ["join a club", "join in", "join hands"], "Join with us for lunch!", "Join us for lunch!", "'Join' khi mời người khác cùng tham gia đi thẳng với tân ngữ ('join us', 'join the club'), không cần 'with'.", ["participate", "connect"], ["leave", "separate"], "Không nói 'join with us' — nói gọn 'Join us!' hoặc 'join in the game'."),
    ("A2", "knock", "/nɒk/", "verb", ["daily"], "To tap politely with knuckles against a closed wooden door before entering.", "gõ (cửa), va vào", ["knocks", "knocked", "knocking"], [
        "Always knock softly twice on closed office doors before stepping inside.",
        "Do not knock full glass water cups near laptop keyboards."
    ], [
        "Luôn gõ nhẹ hai tiếng lên cửa văn phòng đang đóng trước khi bước vào.",
        "Đừng làm va đổ cốc nước đầy gần bàn phím máy tính xách tay."
    ], ["knock on the door", "knock down", "knock over"], "Knock the door before entering.", "Knock on the door before entering.", "Gõ cửa dùng giới từ 'on' hoặc 'at': 'knock ON/AT the door'; chữ 'k' đầu câm (/nɒk/).", ["tap", "rap"], [], "Âm 'k' đầu câm (/nɒk/), đi kèm giới từ 'on': 'knock on the door'."),
    ("A2", "lend", "/lend/", "verb", ["daily", "business"], "To give someone temporary use of your book, pen, or money expecting it back later.", "cho mượn", ["lends", "lent", "lending"], [
        "Kind classmates often lend spare pens whenever someone forgets theirs.",
        "Could you lend me your A2 grammar workbook until tomorrow morning?"
    ], [
        "Các bạn cùng lớp tốt bụng thường cho mượn bút dự phòng khi có người quên mang.",
        "Bạn có thể cho tôi mượn quyển sách bài tập ngữ pháp A2 tới sáng mai không?"
    ], ["lend a hand", "lend money", "lend someone something"], "Can you lend your pen me?", "Can you lend me your pen? / lend your pen to me?", "Cấu trúc chuẩn: 'lend + người + vật' HOẶC 'lend + vật + TO + người'.", ["loan", "advance"], ["borrow"], "Cặp hay nhầm nhất A2: 'borrow' = đi mượn (từ ai), 'lend' = cho mượn (tới ai); quá khứ 'lent'."),
    ("A2", "lift", "/lɪft/", "verb", ["daily"], "To raise a heavy box, bag, or suitcase smoothly upward off the floor.", "nhấc lên, nâng lên", ["lifts", "lifted", "lifting"], [
        "Bend your knees slightly before lifting heavy rice bags off the floor.",
        "Cool morning sunshine helped lift thick valley fog before nine."
    ], [
        "Khuỵu nhẹ đầu gối trước khi nhấc các bao gạo nặng khỏi sàn nhà.",
        "Ánh nắng sáng dịu đã giúp xua tan lớp sương mù dày ở thung lũng trước chín giờ."
    ], ["lift weights", "give a lift", "lift up"], "Lift up heavy box carefully.", "Lift the heavy box carefully.", "Cần mạo từ 'the' hoặc 'a' trước danh từ đếm được số ít 'box'.", ["raise", "hoist"], ["drop", "lower"], "'Lift' còn là danh từ chỉ thang máy ở Anh-Anh (Mỹ gọi 'elevator') và 'give someone a lift' = cho đi nhờ xe!"),
    ("A2", "lock", "/lɒk/", "verb", ["daily"], "To fasten a door, bike, or suitcase tightly using a key or digital code.", "khóa lại", ["locks", "locked", "locking"], [
        "Lock your bicycle securely to metal park racks using a sturdy steel chain.",
        "Always lock front doors safely before going upstairs to sleep."
    ], [
        "Khóa chặt xe đạp vào giá sắt công viên bằng dây xích thép chắc chắn.",
        "Luôn khóa cửa trước cẩn thận trước khi lên tầng đi ngủ."
    ], ["lock the door", "lock up", "bike lock"], "Close key on the door.", "Lock the door with the key.", "Khóa cửa bằng chìa dùng động từ 'lock the door', không dịch từng chữ 'close key'.", ["fasten", "secure"], ["unlock"], "Tiền tố 'un-': 'lock' (khóa) đối lập 'unlock' (mở khóa)."),
    ("A2", "marry", "/ˈmær.i/", "verb", ["daily"], "To become legally joined as husband and wife in a wedding ceremony.", "kết hôn, cưới", ["marries", "married", "marrying"], [
        "Her elder sister plans to marry her college classmate next spring.",
        "They stayed happily married for over forty joyful years together."
    ], [
        "Chị gái cô ấy dự định kết hôn với người bạn học đại học vào mùa xuân tới.",
        "Họ sống hôn nhân hạnh phúc bên nhau suốt hơn bốn mươi năm vui vẻ."
    ], ["get married", "marry someone", "happily married"], "She married with a doctor.", "She married a doctor. / She got married to a doctor.", "Lỗi kinh điển: động từ chủ động 'marry' KHÔNG dùng 'with' ('marry someone'); nếu dùng 'get married' thì phải đi với 'TO' ('get married TO someone')!", ["wed", "espouse"], ["divorce"], "Luật sắt giới từ: 'marry someone' (không giới từ) | 'be/get married TO someone' (dùng TO, không WITH)."),
    ("A2", "measure", "/ˈmeʒ.ər/", "verb", ["science", "daily"], "To find out exact length, weight, volume, or progress using numbers and units.", "đo lường, đo đạc", ["measures", "measured", "measuring"], [
        "Measure two level cups of cold water carefully before boiling jasmine rice.",
        "Monthly review quizzes measure genuine retention far better than speed alone."
    ], [
        "Đo cẩn thận hai cốc gạt nước lạnh trước khi nấu cơm gạo thơm.",
        "Bài kiểm tra ôn tập hằng tháng đo lường khả năng ghi nhớ thực chất tốt hơn hẳn tốc độ đơn thuần."
    ], ["measure length", "measure progress", "tape measure"], "Measure how tall is it.", "Measure how tall it is.", "Trong mệnh đề tường thuật gián tiếp, giữ trật tự chủ ngữ trước động từ: 'how tall it is' (không đảo 'is it').", ["gauge", "weigh"], ["guess"], "Đọc chữ 's' ở giữa thành /ʒ/: MEA-sure /ˈmeʒ.ər/."),
    ("A2", "mind", "/maɪnd/", "verb", ["daily", "general"], "To feel annoyed or worried by a polite request, or pay careful attention.", "phiền lòng, để ý, chú tâm", ["minds", "minded", "minding"], [
        "Would you mind lowering the speaker volume slightly while I record?",
        "Mind the wet slippery steps beside the stone fountain after rain."
    ], [
        "Bạn có phiền giảm nhẹ âm lượng loa trong lúc tôi ghi âm không?",
        "Chú ý bậc đá ướt trơn bên cạnh đài phun nước sau cơn mưa."
    ], ["would you mind", "never mind", "change one's mind"], "Do you mind if I opening window?", "Do you mind if I open the window? / Would you mind opening the window?", "Phân biệt: 'Would you mind + V-ing?' vs 'Do you mind if I + V nguyên mẫu?'.", ["object to", "care"], [], "Câu nhờ lịch sự nhất tiếng Anh: 'Would you mind + V-ing?'; nếu đồng ý giúp thì trả lời 'Not at all!' (Không phiền chút nào!)."),
    ("A2", "miss", "/mɪs/", "verb", ["daily", "travel"], "To arrive too late for a bus/train, feel sad missing someone, or answer wrongly.", "lỡ (chuyến), nhớ (nhung), bỏ lỡ", ["misses", "missed", "missing"], [
        "Leave ten minutes early so you never miss the morning express bus.",
        "I deeply miss Grandma's warm ginger soup during cold city winters."
    ], [
        "Đi sớm mười phút để không bao giờ bị lỡ chuyến xe buýt nhanh buổi sáng.",
        "Tôi nhớ da diết món canh gừng ấm của bà vào những mùa đông lạnh trên thành phố."
    ], ["miss a train", "miss home", "miss out"], "I missed to catch the train.", "I missed the train.", "'Miss' nhận trực tiếp danh từ ('miss the train') hoặc V-ing ('miss seeing you'), không dùng 'to V'.", ["skip", "long for"], ["catch", "hit"], "3 nghĩa A2: lỡ tàu xe ('miss the bus'), nhớ ai ('miss you'), trượt mục tiêu ('miss the target')."),
    ("A2", "mix", "/mɪks/", "verb", ["daily"], "To stir or blend two or more separate ingredients smoothly together.", "trộn, khuấy đều", ["mixes", "mixed", "mixing"], [
        "Mix warm honey smoothly into fresh lemon juice before adding cool water.",
        "Do not mix wrong CEFR levels silently inside beginner study decks."
    ], [
        "Khuấy đều mật ong ấm vào nước cốt chanh tươi trước khi thêm nước mát.",
        "Không trộn lẫn sai cấp độ CEFR một cách âm thầm vào bộ thẻ học cho người mới."
    ], ["mix up", "mix together", "mixed feelings"], "Mix sugar and flour together with spoon.", "Mix the sugar and flour with a spoon.", "Đơn giản hóa tự nhiên: 'mix' đã là trộn cùng nhau nên hạn chế lặp 'together with'.", ["blend", "stir"], ["separate"], "'Mix up' còn mang nghĩa nhầm lẫn hai thứ giống nhau ('mix up A and B')."),
    ("A2", "notice", "/ˈnəʊ.tɪs/", "verb", ["general"], "To become aware of a small detail, sign, or difference by looking or listening.", "nhận thấy, để ý thấy", ["notices", "noticed", "noticing"], [
        "Notice how final '-s' sounds softly like /z/ after voiced consonants.",
        "Did you notice the helpful Vietnamese memory tip under every explanation?"
    ], [
        "Hãy để ý cách âm '-s' cuối phát nhẹ thành /z/ sau phụ âm hữu thanh.",
        "Bạn có nhận thấy mẹo ghi nhớ tiếng Việt hữu ích bên dưới mỗi phần giải thích không?"
    ], ["notice that", "take notice of", "short notice"], "I didn't notice about the typo.", "I didn't notice the typo.", "'Notice' là ngoại động từ đi thẳng với điều mình thấy ('notice the typo'), không thêm 'about'.", ["spot", "observe"], ["overlook", "miss"], "'Notice' là nhận thấy bất chợt, không dùng 'about' phía sau."),
    ("A2", "offer", "/ˈɒf.ər/", "verb", ["business", "daily"], "To politely ask if someone would like help, tea, a seat, or a job.", "đề nghị, mời, cung cấp", ["offers", "offered", "offering"], [
        "Kind students always offer seats cheerfully to seniors on crowded trains.",
        "Local museums offer free guided audio tours every Sunday afternoon."
    ], [
        "Học sinh tốt bụng luôn vui vẻ nhường ghế cho người lớn tuổi trên tàu đông.",
        "Các bảo tàng địa phương cung cấp tua nghe hướng dẫn miễn phí mỗi chiều Chủ nhật."
    ], ["offer help", "offer a seat", "job offer"], "He offered helping me.", "He offered to help me.", "Động từ 'offer' bắt buộc đi với 'to + V' ('offer to help'), không dùng V-ing.", ["propose", "provide"], ["refuse"], "Luật sắt: 'offer TO help' (to V), đối chiếu với 'suggest helping' (V-ing)."),
    ("A2", "pack", "/pæk/", "verb", ["travel", "daily"], "To place clothes, books, and supplies neatly inside a bag or box before leaving.", "đóng gói, xếp đồ vào va-li", ["packs", "packed", "packing"], [
        "Pack warm wool socks and a folding umbrella before boarding northern night trains.",
        "She packed three light snacks neatly inside her green canvas bag."
    ], [
        "Xếp tất len ấm và ô gấp trước khi lên chuyến tàu đêm đi miền Bắc.",
        "Cô ấy gói gọn ba món ăn nhẹ vào trong chiếc túi vải xanh lá."
    ], ["pack a bag", "pack up", "packed crowd"], "I packed my clothes yesterday night.", "I packed my clothes last night.", "Không nói 'yesterday night'; buổi tối hôm qua luôn là 'last night'.", ["load", "wrap"], ["unpack"], "'Pack' (đóng gói) đối lập 'unpack' (dỡ đồ ra); 'a packed bus' = xe buýt chật ních người."),
    ("A2", "pass", "/pɑːs/", "verb", ["general", "travel"], "To move safely past a spot, hand food across a table, or succeed in a test.", "đi qua, chuyền cho, thi đỗ", ["passes", "passed", "passing"], [
        "Could you pass the black pepper shaker across the dinner table, please?",
        "Daily practice helps calm learners pass their A2 speaking assessment smoothly."
    ], [
        "Bạn có thể chuyền giúp tôi lọ tiêu đen qua bàn ăn được không?",
        "Luyện tập hằng ngày giúp người học bình tĩnh vượt qua bài kiểm tra nói A2 suôn sẻ."
    ], ["pass an exam", "pass by", "boarding pass"], "He past the final test.", "He passed the final test.", "Động từ quá khứ của 'pass' là 'passed' (đừng nhầm với giới từ/danh từ 'past' = quá khứ / đi ngang qua!).", ["succeed", "hand over"], ["fail"], "Cảnh báo bẫy: 'passed' (động từ đã qua/đỗ) vs 'past' (danh từ/giới từ: 'walk past')."),
    ("A2", "pick", "/pɪk/", "verb", ["daily", "general"], "To choose one option carefully, or lift fruit/flowers gently off a tree.", "chọn lựa, hái, nhặt", ["picks", "picked", "picking"], [
        "Pick the CEFR level matching your honest comfort rather than rushing up blindly.",
        "Farmers pick ripe red strawberries early before morning sun warms them."
    ], [
        "Chọn đúng cấp độ CEFR phù hợp với trình độ thực tế của bạn thay vì vội nhảy cóc.",
        "Nông dân hái dâu tây chín đỏ từ sớm trước khi nắng mai làm ấm quả."
    ], ["pick up", "pick out", "pick fruit"], "Pick up me at 5 PM.", "Pick me up at 5 PM.", "Với đại từ 'me/it/them', phải đặt giữa cụm động từ: 'pick me up', không nói 'pick up me'.", ["choose", "pluck"], ["drop"], "Cụm động từ vàng: 'pick up' (nhặt lên / đón ai bằng xe / học lỏm được tự nhiên)."),
    ("A2", "plan", "/plæn/", "verb", ["general", "business"], "To think carefully ahead and arrange future steps, schedules, or trips.", "lên kế hoạch, dự định", ["plans", "planned", "planning"], [
        "Plan twenty quiet study minutes right after breakfast before checking social feeds.",
        "Friends plan to hike across the pine valley together next Sunday."
    ], [
        "Lên kế hoạch hai mươi phút học yên tĩnh ngay sau bữa sáng trước khi lướt mạng xã hội.",
        "Bạn bè dự định cùng nhau leo qua thung lũng thông vào Chủ nhật tới."
    ], ["plan ahead", "plan to do", "study plan"], "We plan visiting Hue next month.", "We plan to visit Hue next month.", "Động từ 'plan' luôn đi với 'to + V' ('plan to visit'), và nhân đôi 'n' trong 'planned/planning'.", ["schedule", "design"], [], "Gấp đôi chữ 'n': 'planned', 'planning'; đi với 'to V' ('plan to go')."),
    ("A2", "point", "/pɔɪnt/", "verb", ["general", "daily"], "To lift your finger toward an object or highlight an important argument clearly.", "chỉ trỏ, chỉ ra", ["points", "pointed", "pointing"], [
        "Point clearly at the matching word card when explaining stress syllables.",
        "Polite travellers avoid pointing directly at strangers in crowded halls."
    ], [
        "Chỉ rõ vào thẻ từ tương ứng khi giải thích âm tiết mang trọng âm.",
        "Du khách lịch sự tránh chỉ tay thẳng vào người lạ trong sảnh đông người."
    ], ["point at", "point out", "main point"], "Don't point people by finger.", "Don't point at people with your finger.", "Chỉ vào ai/vật gì dùng giới từ 'at': 'point AT someone/something'; chỉ ra lỗi dùng 'point out'.", ["indicate", "aim"], [], "Phân biệt: 'point AT' (chỉ tay vào) vs 'point OUT' (chỉ ra một lỗi/điểm quan trọng)."),
    ("A2", "pour", "/pɔːr/", "verb", ["daily"], "To flow tea, milk, soup, or rain smoothly downward from a container or clouds.", "rót, đổ (chất lỏng), mưa trút", ["pours", "poured", "pouring"], [
        "Pour hot water gently over fragrant jasmine tea leaves and steep two minutes.",
        "Sudden afternoon rain began to pour heavily outside the library windows."
    ], [
        "Rót nhẹ nước nóng lên lá trà nhài thơm và hãm trong hai phút.",
        "Cơn mưa chiều đột ngột bắt đầu trút xuống xối xả bên ngoài cửa sổ thư viện."
    ], ["pour tea", "pour down", "pouring rain"], "Pour tea inside the cup.", "Pour tea into the cup.", "Rót chất lỏng vào vật chứa dùng giới từ 'into': 'pour tea INTO the cup'.", ["spill", "stream"], [], "Đồng âm với 'poor' (/pɔːr/ tùy giọng) nhưng chính tả có 'ou': 'pour' (rót nước)."),
    ("A2", "press", "/pres/", "verb", ["technology", "daily"], "To push firmly down on a button, switch, elevator key, or ironed cloth.", "ấn, nhấn, ép", ["presses", "pressed", "pressing"], [
        "Press the blue microphone icon once and speak smoothly at normal speed.",
        "Press fresh cotton shirts lightly while still slightly damp for crisp creases."
    ], [
        "Nhấn biểu tượng micro màu xanh một lần và nói trôi chảy ở tốc độ bình thường.",
        "Ủi ép nhẹ áo sơ mi cotton khi còn hơi ẩm để lên nếp phẳng phiu."
    ], ["press a button", "press down", "press ahead"], "Press on the green button.", "Press the green button.", "Ấn nút nói trực tiếp 'press the button', không cần giới từ 'on'.", ["push", "tap"], ["release"], "Tận cùng '-ss' chia ngôi 3 số ít thêm '-es': 'presses'."),
    ("A2", "print", "/prɪnt/", "verb", ["technology", "business"], "To produce crisp ink words or photos onto paper sheets using a printer.", "in ấn", ["prints", "printed", "printing"], [
        "Check preview pages carefully before you print forty double-sided quiz sheets.",
        "Print train boarding passes early if your phone battery runs low."
    ], [
        "Kiểm tra kỹ trang xem trước trước khi bạn in bốn mươi tờ bài kiểm tra hai mặt.",
        "In sẵn vé lên tàu nếu pin điện thoại của bạn sắp cạn."
    ], ["print out", "printed copy", "laser printer"], "Print out it in color.", "Print it out in color.", "Đặt đại từ 'it' giữa cụm động từ: 'print it out', không nói 'print out it'.", ["publish", "stamp"], [], "Động từ 'print' -> danh từ 'printer' (máy in), 'in print' (đã in thành sách)."),
    ("A2", "reach", "/riːtʃ/", "verb", ["travel", "general"], "To arrive at a destination, stretch your arm to touch something, or achieve a level.", "tới nơi, với tới, đạt tới", ["reaches", "reached", "reaching"], [
        "Our express train will reach Hue central station right around six thirty.",
        "Daily steady practice helps motivated learners reach B1 smoothly."
    ], [
        "Tàu tốc hành của chúng tôi sẽ tới ga trung tâm Huế vào khoảng sáu giờ rưỡi.",
        "Luyện tập đều đặn mỗi ngày giúp người học có động lực đạt mức B1 suôn sẻ."
    ], ["reach a goal", "reach home", "out of reach"], "We reached to Hanoi safely.", "We reached Hanoi safely.", "Cảnh báo bẫy kinh điển: 'arrive IN/AT Hanoi' (có giới từ), nhưng 'reach Hanoi' (KHÔNG có 'to/at/in'!).", ["arrive at", "attain"], ["leave"], "Luật sắt phân biệt: 'arrive at/in' + nơi chốn vs 'reach' + nơi chốn (KHÔNG giới từ)."),
    ("A2", "record", "/rɪˈkɔːd/", "verb", ["technology", "daily"], "To capture voice audio, video, or accurate data scores digitally.", "ghi âm, ghi lại", ["records", "recorded", "recording"], [
        "Record your clear thirty-second answer cleanly and play it back to spot pauses.",
        "Teachers record honest student pronunciation notes inside progress journals."
    ], [
        "Ghi âm câu trả lời ba mươi giây rõ ràng rồi tự phát lại để phát hiện chỗ ngắt nghỉ.",
        "Giáo viên ghi lại nhận xét phát âm trung thực của học sinh vào sổ theo dõi tiến độ."
    ], ["record audio", "record a score", "world record"], "I record my voice by app.", "I record my voice with the app.", "Dùng công cụ/ứng dụng cụ thể dùng giới từ 'with' (hoặc 'using the app / on the app').", ["tape", "log"], ["erase"], "Lưu ý trọng âm đổi nghĩa: danh từ 'RE-cord' (/ˈrek.ɔːd/: kỷ lục/bản ghi), động từ 're-CORD' (/rɪˈkɔːd/: ghi âm)."),
    ("A2", "recycle", "/ˌriːˈsaɪ.kəl/", "verb", ["science", "daily"], "To sort and reprocess glass bottles, clean paper, and cans into fresh new materials.", "tái chế", ["recycles", "recycled", "recycling"], [
        "Rinse empty milk cartons gently before placing them into recycling bins.",
        "Local schools recycle clean scrap notebooks into winter gift cards."
    ], [
        "Tráng nhẹ vỏ hộp sữa rỗng trước khi bỏ vào thùng rác tái chế.",
        "Các trường địa phương tái chế vở nháp sạch thành thiệp chúc mừng mùa đông."
    ], ["recycle paper", "recycling bin", "recycle glass"], "Recycle bottles to new glass.", "Recycle bottles into new glass.", "Biến đổi thành vật liệu mới dùng giới từ 'into': 'recycle A INTO B'.", ["reuse", "reprocess"], ["waste"], "Tiền tố 're-' (làm lại) + 'cycle' (vòng tuần hoàn) = tái chế."),
    ("A2", "refuse", "/rɪˈfjuːz/", "verb", ["general", "business"], "To say no politely or firmly when offered something unacceptable or unsafe.", "từ chối", ["refuses", "refused", "refusing"], [
        "Automated gates refuse to publish draft lessons missing verified source notes.",
        "She had to refuse Friday's dinner invite politely because of an early flight."
    ], [
        "Cổng kiểm duyệt tự động từ chối xuất bản bài nháp thiếu ghi chú nguồn đã xác thực.",
        "Cô ấy đành lịch sự từ chối lời mời ăn tối thứ Sáu vì có chuyến bay sớm."
    ], ["refuse to do", "politely refuse", "refuse an offer"], "He refused helping us today.", "He refused to help us today.", "Động từ 'refuse' BẮT BUỘC đi với 'to + V' ('refuse to help'), không dùng V-ing.", ["decline", "reject"], ["accept", "agree"], "Luật sắt: 'refuse TO V' (to nguyên mẫu), khác 'deny V-ing' (chối đã làm gì)."),
    ("A2", "relax", "/rɪˈlæks/", "verb", ["daily"], "To rest calmly and let tense muscles or stressed worries melt away.", "thư giãn, nghỉ ngơi", ["relaxes", "relaxed", "relaxing"], [
        "Listen to gentle rain sounds and warm tea to relax before midnight sleep.",
        "Relax both shoulders smoothly before starting your timed speaking round."
    ], [
        "Nghe tiếng mưa dịu và nhâm nhi trà ấm để thư giãn trước giấc ngủ nửa đêm.",
        "Thả lỏng nhẹ nhàng cả hai vai trước khi bắt đầu vòng nói tính giờ."
    ], ["relax at home", "feel relaxed", "relaxing music"], "I am relaxing myself now.", "I am relaxing now.", "'Relax' mang nghĩa tự thư giãn không cần thêm đại từ phản thân 'myself' ('just relax').", ["unwind", "rest"], ["stress", "tense up"], "Cẩn thận: 'I feel relaxed' (tôi thấy thư giãn) vs 'The music is relaxing' (âm nhạc thật thư giãn)."),
    ("A2", "remind", "/rɪˈmaɪnd/", "verb", ["daily", "general"], "To help someone remember an upcoming task, rule, or past memory.", "nhắc nhở, gợi nhớ", ["reminds", "reminded", "reminding"], [
        "Kind evening reminders help learners protect their seven-day study streak.",
        "Warm cinnamon smells always remind me of December street markets."
    ], [
        "Lời nhắc nhẹ nhàng buổi tối giúp người học giữ vững chuỗi học bảy ngày.",
        "Mùi quế ấm luôn gợi tôi nhớ tới những khu chợ phố tháng Mười Hai."
    ], ["remind someone to", "remind someone of", "gentle reminder"], "Remind me doing homework.", "Remind me to do my homework.", "Nhắc ai làm việc gì dùng 'remind someone TO V'; gợi nhớ về kỷ niệm dùng 'remind someone OF + N'.", ["prompt", "cue"], ["forget"], "Phân biệt 2 mẫu cực hay: 'remind me TO lock the door' (nhắc làm) vs 'remind me OF Hanoi' (gợi nhớ)."),
    ("A2", "rent", "/rent/", "verb", ["daily", "business"], "To pay regular money to live inside an apartment or temporarily use a bike or car.", "thuê (nhà/xe)", ["rents", "rented", "renting"], [
        "Travellers can rent bright yellow bicycles outside Hoi An hotels for one day.",
        "Three university classmates decided to rent a quiet sunlit apartment together."
    ], [
        "Du khách có thể thuê những chiếc xe đạp vàng tươi ngay bên ngoài khách sạn Hội An trọn một ngày.",
        "Ba bạn sinh viên đại học quyết định thuê chung một căn hộ tràn ngập nắng yên tĩnh."
    ], ["rent an apartment", "for rent", "pay rent"], "We borrowed a car at airport.", "We rented a car at the airport.", "Trả tiền thuê xe/nhà phải dùng 'rent' (hoặc 'hire'), KHÔNG dùng 'borrow' (mượn miễn phí).", ["lease", "hire"], ["buy", "own"], "'Rent' (thuê trả tiền) khác hẳn 'borrow' (mượn nhờ không trả tiền)."),
    ("A2", "repeat", "/rɪˈpiːt/", "verb", ["general"], "To say, play, or perform the exact same words or step once more.", "lặp lại, nhắc lại", ["repeats", "repeated", "repeating"], [
        "Repeat each short polite phrase aloud right after hearing the native speaker.",
        "Never repeat identical sentence templates with swapped names inside quality banks."
    ], [
        "Nhắc lại thành tiếng từng cụm câu lịch sự ngắn ngay sau khi nghe người bản ngữ.",
        "Không bao giờ lặp lại các mẫu câu giống hệt nhau chỉ thay tên riêng trong kho nội dung chất lượng."
    ], ["repeat after me", "repeat a phrase", "repeat the round"], "Could you repeat again please?", "Could you repeat that, please?", "'Repeat' đã mang nghĩa nói lại rồi nên KHÔNG ghép 'repeat again'.", ["echo", "restate"], [], "Lỗi dư từ hay gặp nhất: nói 'repeat that' hoặc 'say it again' — KHÔNG nói 'repeat again'."),
    ("A2", "reply", "/rɪˈplaɪ/", "verb", ["daily", "business"], "To answer a spoken question, polite text message, or written email.", "trả lời, hồi âm", ["replies", "replied", "replying"], [
        "Reply warmly within twenty-four hours when teammates confirm meeting times.",
        "She replied clearly to every reading question using evidence from the passage."
    ], [
        "Phản hồi nồng hậu trong vòng hai mươi bốn giờ khi đồng đội xác nhận lịch họp.",
        "Cô ấy trả lời rõ ràng từng câu hỏi đọc hiểu dựa trên dẫn chứng từ đoạn văn."
    ], ["reply to an email", "quick reply", "reply promptly"], "Please reply my message soon.", "Please reply to my message soon.", "Khác với 'answer', động từ 'reply' BẮT BUỘC có giới từ 'TO' trước thứ mình trả lời ('reply TO an email').", ["respond", "answer"], ["ask"], "Cặp luật vàng: 'answer the email' (KHÔNG to) vs 'reply TO the email' (BẮT BUỘC có to)!"),
    ("A2", "respect", "/rɪˈspekt/", "verb", ["general", "daily"], "To treat people, cultural traditions, and honest privacy rules thoughtfully.", "tôn trọng, kính trọng", ["respects", "respected", "respecting"], [
        "Respect quiet library rules by keeping headphones plugged in cleanly.",
        "Students respect teachers who explain tricky grammar rules patiently."
    ], [
        "Tôn trọng nội quy thư viện yên tĩnh bằng cách cắm tai nghe gọn gàng.",
        "Học sinh kính trọng những thầy cô kiên nhẫn giải thích các quy tắc ngữ pháp khó."
    ], ["respect rules", "mutual respect", "show respect"], "Respect to elder people always.", "Always respect older people.", "'Respect' là ngoại động từ đi thẳng với đối tượng ('respect elders'), không chèn 'to'.", ["honor", "value"], ["disrespect"], "'Respect' vừa là động từ, vừa là danh từ không đếm được ('show respect FOR...')."),
    ("A2", "ride", "/raɪd/", "verb", ["travel", "daily"], "To sit on and steer a bicycle, motorbike, or horse, or travel inside a bus.", "đi (xe đạp/xe máy), cưỡi", ["rides", "rode", "ridden", "riding"], [
        "Always wear a buckled safety helmet whenever you ride a bicycle on busy streets.",
        "He rode his blue mountain bike across three coastal bridges yesterday."
    ], [
        "Luôn đội mũ bảo hiểm cài quai chắc chắn bất cứ khi nào đi xe đạp trên phố đông.",
        "Hôm qua anh ấy đạp chiếc xe đạp leo núi màu xanh qua ba cây cầu ven biển."
    ], ["ride a bike", "ride a horse", "enjoy the ride"], "I drive a bicycle to school.", "I ride a bicycle to school.", "Xe đạp/xe máy/ngựa dùng 'ride', ô tô/xe buýt dùng 'drive'!", ["cycle", "mount"], ["walk"], "Bất quy tắc: ride -> rode -> ridden; 2 bánh dùng 'ride', 4 bánh dùng 'drive'."),
    ("A2", "ring", "/rɪŋ/", "verb", ["daily"], "To make a clear bell sound, or phone someone.", "rung (chuông), gọi điện", ["rings", "rang", "rung", "ringing"], [
        "School bells ring clearly at half past seven marking first morning class.",
        "Golden winter sleigh bells rang softly along holiday market stalls."
    ], [
        "Chuông trường vang lên rõ ràng lúc bảy giờ rưỡi báo hiệu tiết học đầu buổi sáng.",
        "Những chiếc chuông mùa đông màu vàng ngân vang êm ái dọc các gian hàng chợ lễ hội."
    ], ["ring the bell", "ring up", "gold ring"], "The phone ringed three times.", "The phone rang three times.", "Bất quy tắc i-a-u: 'ring -> rang -> rung'.", ["chime", "call"], [], "Chuỗi i-a-u: ring -> rang -> rung (giống sing -> sang -> sung)."),
    ("A2", "rise", "/raɪz/", "verb", ["science", "daily"], "To move upward smoothly like morning sun, warm steam, or mountain prices.", "mọc lên, tăng lên, dâng lên", ["rises", "rose", "risen", "rising"], [
        "The bright golden sun rises gently over misty eastern harbor waves.",
        "Vocabulary scores rise smoothly whenever learners review past mistakes consistently."
    ], [
        "Mặt trời vàng rực mọc lên êm đềm trên những con sóng bến cảng phía đông mờ sương.",
        "Điểm từ vựng tăng đều đặn bất cứ khi nào người học ôn lại lỗi sai cũ thường xuyên."
    ], ["sun rises", "rise sharply", "give rise to"], "Sun raises in the east.", "The sun rises in the east.", "Phân biệt: 'rise' (tự mọc/tăng lên — nội động từ, không tân ngữ) vs 'raise' (nâng thứ gì lên — có tân ngữ).", ["ascend", "climb"], ["fall", "set"], "Cặp hay thi nhất: 'The sun RISES' (tự lên) vs 'RAISE your hand' (giơ tay lên); rise -> rose -> risen."),
    ("A2", "rush", "/rʌʃ/", "verb", ["daily", "travel"], "To move or act too hastily in a hurry, often causing careless slips.", "vội vã, lao nhanh", ["rushes", "rushed", "rushing"], [
        "Do not rush through answer cards—careful reading prevents silly slips.",
        "Afternoon commuters rush toward subway gates around five thirty."
    ], [
        "Đừng vội vàng lướt qua các thẻ đáp án — đọc kỹ giúp tránh những lỗi ngớ ngẩn.",
        "Người đi làm buổi chiều vội vã hướng về cổng tàu điện ngầm lúc khoảng năm giờ rưỡi."
    ], ["rush hour", "in a rush", "no need to rush"], "Rush hour is very crowd.", "Rush hour traffic is very crowded.", "Giờ cao điểm gọi là 'rush hour', và chia tính từ 'crowded'.", ["hurry", "dash"], ["linger", "delay"], "'Rush hour' = giờ cao điểm kẹt xe sáng chiều."),
    ("A2", "search", "/sɜːtʃ/", "verb", ["technology", "general"], "To look carefully through files, bags, or pages trying to find something lost.", "tìm kiếm", ["searches", "searched", "searching"], [
        "Search the staged catalog smoothly by CEFR level or topic tag.",
        "She searched every coat pocket calmly before finding her missing house key."
    ], [
        "Tìm kiếm danh mục chờ kiểm duyệt một cách mượt mà theo cấp độ CEFR hoặc thẻ chủ đề.",
        "Cô ấy tìm kỹ từng túi áo khoác một cách bình tĩnh trước khi thấy chiếc chìa khóa bị rơi."
    ], ["search for", "search engine", "in search of"], "I am searching my glasses.", "I am searching for my glasses.", "Khi tìm kiếm thứ bị mất dùng 'search FOR + vật' ('search the room' mới là lục soát căn phòng).", ["seek", "hunt"], ["find"], "Phân biệt: 'search the bag' (kiểm tra cái túi) vs 'search FOR the key' (tìm cái chìa khóa)."),
    ("A2", "seem", "/siːm/", "verb", ["general"], "To appear or feel a certain way based on first impression or evidence.", "dường như, có vẻ như", ["seems", "seemed", "seeming"], [
        "This B1 email passage seems quite clear once you check the glossary notes.",
        "Morning fog made the distant harbor bridge seem far away."
    ], [
        "Đoạn đọc hiểu email B1 này có vẻ khá rõ ràng khi bạn xem ghi chú từ vựng ngữ cảnh.",
        "Sương mù buổi sáng khiến cây cầu cảng phía xa trông dường như ở rất xa."
    ], ["seem happy", "seem to be", "it seems that"], "He is seeming tired today.", "He seems tired today.", "Động từ liên kết 'seem' KHÔNG chia tiếp diễn ('seems tired') và đi với tính từ.", ["appear", "look"], [], "Theo sau 'seem' dùng Tính từ ('seem clear') hoặc 'to V' ('seem to understand')."),
    ("A2", "serve", "/sɜːv/", "verb", ["daily", "business"], "To bring food or drinks politely to guests, or provide a useful function.", "phục vụ, dọn lên", ["serves", "served", "serving"], [
        "Friendly cafe staff serve warm herbal tea alongside freshly toasted sandwiches.",
        "Clear mistake notes serve beginners far better than vague scores alone."
    ], [
        "Nhân viên quán cà phê thân thiện phục vụ trà thảo mộc ấm cùng bánh mì kẹp nướng giòn.",
        "Ghi chú lỗi rõ ràng phục vụ người mới học hiệu quả hơn nhiều so với chỉ cho điểm chung chung."
    ], ["serve food", "serve customers", "self-service"], "The waiter served us tea.", "The waiter served tea to us. / served us tea.", "Đều đúng chuẩn; 'self-service' = tự phục vụ; danh từ là 'service'.", ["assist", "provide"], [], "Động từ 'serve' -> danh từ 'service' (dịch vụ) -> 'server' (người phục vụ / máy chủ)."),
    ("A2", "shake", "/ʃeɪk/", "verb", ["daily"], "To move rapidly back and forth or up and down, or clasp hands politely.", "lắc, bắt tay, run", ["shakes", "shook", "shaken", "shaking"], [
        "Shake fresh orange juice bottles gently before opening the cap.",
        "Team captains stepped forward to shake hands warmly after the close match."
    ], [
        "Lắc nhẹ chai nước cam tươi trước khi mở nắp.",
        "Đội trưởng hai đội bước lên bắt tay nồng hậu sau trận đấu gay cấn."
    ], ["shake hands", "shake well", "milkshake"], "He shaked my hand warmly.", "He shook my hand warmly.", "Bất quy tắc: 'shake -> shook -> shaken'.", ["rattle", "tremble"], ["steady"], "Cụm chào lịch sự: 'shake hands with someone' (bắt tay ai); thức uống: 'milkshake'."),
    ("A2", "share", "/ʃeər/", "verb", ["daily", "general"], "To divide food, workspaces, notes, or experiences kindly with others.", "chia sẻ, dùng chung", ["shares", "shared", "sharing"], [
        "Always share verified study notes cleanly instead of copying unverified rumors.",
        "Two roommates share bright kitchen space peacefully every morning."
    ], [
        "Luôn chia sẻ ghi chú học tập đã kiểm chứng thay vì sao chép tin đồn chưa kiểm chứng.",
        "Hai bạn cùng phòng dùng chung không gian bếp sáng sủa hòa thuận mỗi sáng."
    ], ["share with", "share a room", "fair share"], "Share the cake to friends.", "Share the cake with friends.", "Chia sẻ với ai dùng giới từ 'with': 'share something WITH someone' (không dùng 'to').", ["split", "divide"], ["hoard", "keep"], "Nhớ giới từ: 'share X WITH Y'."),
    ("A2", "shine", "/ʃaɪn/", "verb", ["daily"], "To emit steady bright natural or warm lamp light across a surface.", "chiếu sáng, tỏa sáng", ["shines", "shone", "shining"], [
        "Warm winter sunbeams shine cheerfully across crisp morning snow.",
        "Polished brass bells shine brightly atop festive wooden booths."
    ], [
        "Những tia nắng mùa đông ấm áp chiếu rọi tươi vui khắp lớp tuyết buổi sáng trong lành.",
        "Những chiếc chuông đồng đánh bóng tỏa sáng rực rỡ trên gian hàng gỗ lễ hội."
    ], ["sun shines", "shine brightly", "rain or shine"], "The sun shined all day.", "The sun shone all day.", "Quá khứ thông dụng khi nói chiếu sáng là 'shone' (/ʃɒn/ hoặc /ʃoʊn/).", ["glow", "gleam"], ["dim", "fade"], "Thành ngữ hay: 'Come rain or shine!' = Dù nắng hay mưa (luôn kiên trì)!"),
    ("A2", "shout", "/ʃaʊt/", "verb", ["daily"], "To speak or call out loudly at high volume across a wide open distance.", "hét lên, gọi to", ["shouts", "shouted", "shouting"], [
        "Do not shout excitedly inside quiet hospital corridors.",
        "Lifeguards had to shout clearly across noisy ocean waves to warn swimmers."
    ], [
        "Không hét lớn trong hành lang bệnh viện yên tĩnh.",
        "Nhân viên cứu hộ phải gọi thật to vượt qua tiếng sóng biển ồn ào để cảnh báo người bơi."
    ], ["shout out", "shout at", "shout for joy"], "She shouted to me angrily.", "She shouted at me angrily.", "Quát mắng giận dữ dùng 'shout AT', gọi to để người ở xa nghe thấy mới dùng 'shout TO'.", ["yell", "call out"], ["whisper"], "Phân biệt tinh tế: 'shout TO' (gọi lớn để nghe thấy) vs 'shout AT' (quát giận dữ); trái nghĩa 'whisper'."),
    ("A2", "shut", "/ʃʌt/", "verb", ["daily"], "To push a door, window, book, or box cleanly into a closed position.", "đóng lại, khép lại", ["shuts", "shutting"], [
        "Shut heavy balcony doors gently so cold night rain stays outside.",
        "Public village markets usually shut around seven o'clock in winter."
    ], [
        "Khép nhẹ cửa ban công nặng để mưa lạnh ban đêm không hắt vào.",
        "Chợ làng thường đóng cửa khoảng bảy giờ tối vào mùa đông."
    ], ["shut down", "shut the window", "shut off"], "Yesterday he shutted the gate.", "Yesterday he shut the gate.", "3 dạng bất quy tắc giữ nguyên: 'shut - shut - shut'; nhân đôi 't' trong 'shutting'.", ["close", "seal"], ["open"], "3 cột giống hệt nhau: shut - shut - shut; 'shut down' = tắt máy hoàn toàn."),
    ("A2", "sign", "/saɪn/", "verb", ["business", "daily"], "To write your official handwritten name on a form, check, or letter.", "ký tên, ra hiệu", ["signs", "signed", "signing"], [
        "Sign the permission slip neatly before handing it to your homeroom teacher.",
        "Check every date carefully before you sign rental agreements."
    ], [
        "Ký tên gọn gàng vào giấy xin phép trước khi nộp cho giáo viên chủ nhiệm.",
        "Kiểm tra kỹ từng ngày tháng trước khi bạn ký hợp đồng thuê nhà."
    ], ["sign in", "sign up", "sign a form"], "Pronounce g in sign.", "Keep g silent in sign.", "Chữ 'g' trong 'sign' là âm câm: đọc /saɪn/, nhưng trong 'signature' lại đọc rõ /ɡ/!", ["autograph", "endorse"], [], "Âm 'g' câm: 'sign' /saɪn/; cụm app: 'sign in' (đăng nhập), 'sign up' (đăng ký mới)."),
    ("A2", "smell", "/smel/", "verb", ["daily"], "To notice an aroma through your nose, or emit a scent like fresh flowers.", "ngửi, có mùi", ["smells", "smelled", "smelt", "smelling"], [
        "Fresh baked cinnamon rolls smell wonderful from three street corners away.",
        "Smell milk lightly first if the carton sat outside the fridge too long."
    ], [
        "Bánh cuộn quế mới nướng thơm nức mũi từ tận ba ngã tư cách đó.",
        "Ngửi nhẹ hộp sữa trước nếu nó đã để ngoài tủ lạnh quá lâu."
    ], ["smell good", "smell like", "sweet smell"], "The rose smells sweetly.", "The rose smells sweet.", "Sau động từ tri giác 'smell' mô tả mùi của vật, dùng tính từ 'sweet', không dùng trạng từ '-ly'.", ["sniff", "scent"], [], "Tri giác (look, sound, smell, taste, feel) + Tính từ ('smell delicious/fresh')."),
    ("A2", "solve", "/sɒlv/", "verb", ["general", "science"], "To figure out the clear right answer to a math puzzle or technical problem.", "giải quyết, giải (bài toán/đố)", ["solves", "solved", "solving"], [
        "Let us solve the tricky preposition puzzle step by step using tense clues.",
        "Calm teamwork helped engineers solve the audio cache delay rapidly."
    ], [
        "Hãy cùng giải câu đố giới từ khó từng bước một bằng manh mối thì động từ.",
        "Làm việc nhóm bình tĩnh giúp các kỹ sư giải quyết nhanh lỗi trễ bộ nhớ đệm âm thanh."
    ], ["solve a problem", "solve a puzzle", "easy to solve"], "Solve out this mystery quickly.", "Solve this mystery quickly.", "'Solve' là ngoại động từ đi thẳng với vấn đề ('solve a problem'), không thêm 'out'.", ["resolve", "figure out"], ["complicate"], "Động từ 'solve' -> danh từ 'solution' ('a solution TO a problem')."),
    ("A2", "sound", "/saʊnd/", "verb", ["general", "daily"], "To give an audible impression when spoken or heard aloud.", "nghe có vẻ, phát ra âm", ["sounds", "sounded", "sounding"], [
        "Your spoken answers sound much smoother once you link words gently.",
        "Warm ginger tea sounds wonderful on such a chilly rainy afternoon!"
    ], [
        "Câu trả lời nói của bạn nghe mượt mà hơn hẳn khi biết nối âm nhẹ nhàng.",
        "Trà gừng ấm nghe thật tuyệt vào một buổi chiều mưa se lạnh thế này!"
    ], ["sound good", "sound like", "sound natural"], "That sounds nicely!", "That sounds nice!", "Theo sau 'sound' dùng tính từ ('sounds nice/great'), hoặc 'sound LIKE + danh từ'.", ["seem", "resound"], [], "Câu tán thành tự nhiên: 'Sounds good!' / 'That sounds like a great plan!'."),
    ("A2", "spill", "/spɪl/", "verb", ["daily"], "To accidentally splash coffee, milk, or rice out over the edge of a container.", "làm đổ, làm tràn", ["spills", "spilled", "spilt", "spilling"], [
        "Never set open tea mugs beside laptops in case elbows spill liquid.",
        "Wipe spilled fruit juice quickly with a clean damp cloth."
    ], [
        "Không bao giờ đặt cốc trà mở nắp sát máy tính xách tay phòng khi khuỷu tay làm đổ nước.",
        "Lau ngay nước trái cây bị đổ bằng khăn ẩm sạch."
    ], ["spill water", "spill over", "wipe a spill"], "Don't drop water on the floor.", "Don't spill water on the floor.", "Chất lỏng tràn ra ngoài dùng 'spill', còn đồ vật rắn rơi xuống sàn mới dùng 'drop'.", ["splash", "overflow"], [], "'Spill' dùng cho chất lỏng/bột tràn đổ, 'drop' dùng cho vật cứng bị rơi."),
    ("A2", "spread", "/spred/", "verb", ["daily", "science"], "To apply butter evenly across toast, or extend smoothly over a wider area.", "phết (bơ), lan tỏa, trải ra", ["spreads", "spreading"], [
        "Spread warm fruit jam evenly across crisp toasted bread slices.",
        "Kind word-of-mouth stories spread helpful study tips across classrooms quickly."
    ], [
        "Phết đều mứt trái cây ấm lên lát bánh mì nướng giòn.",
        "Những câu chuyện truyền miệng tốt bụng lan tỏa mẹo học hữu ích khắp lớp học rất nhanh."
    ], ["spread butter", "spread out", "spread news"], "She spreaded jam on bread.", "She spread jam on the bread.", "3 dạng bất quy tắc giữ nguyên: 'spread - spread - spread', đọc âm /e/ ngắn (/spred/).", ["coat", "expand"], ["gather"], "3 cột giữ nguyên: spread - spread - spread (giống read đọc /e/ khi là quá khứ!)."),
    ("A2", "steal", "/stiːl/", "verb", ["daily", "business"], "To secretly take money, bikes, or copyrighted material that belongs to someone else.", "ăn cắp, đánh cắp", ["steals", "stole", "stolen", "stealing"], [
        "Lock bicycles cleanly and avoid leaving unlocked phones unattended so nobody can steal them.",
        "Original educational content never steals proprietary textbook text."
    ], [
        "Khóa xe đạp gọn gàng và tránh bỏ quên điện thoại không khóa để không ai lấy cắp được.",
        "Nội dung giáo dục tự biên soạn không bao giờ sao chép trái phép sách có bản quyền."
    ], ["steal money", "steal time", "stolen bike"], "Someone stole my wallet bag.", "Someone stole my wallet. / robbed me of my wallet.", "Phân biệt: 'steal + ĐỒ VẬT' ('steal a wallet') vs 'rob + NGƯỜI/NGÂN HÀNG' ('rob a bank').", ["swipe", "pilfer"], ["return", "donate"], "Bất quy tắc: steal -> stole -> stolen; nhớ 'steal an object' vs 'rob a place/person'."),
    ("A2", "stick", "/stɪk/", "verb", ["daily", "general"], "To attach paper notes firmly with glue/tape, or stay consistent with a daily habit.", "dán, dính, kiên trì bám sát", ["sticks", "stuck", "sticking"], [
        "Stick colorful color-coded summary tabs neatly onto tricky grammar pages.",
        "Stick calmly with your fifteen-minute daily habit even during busy weeks."
    ], [
        "Dán các thẻ tóm tắt phân màu gọn gàng lên những trang ngữ pháp khó.",
        "Kiên trì bám sát thói quen mười lăm phút mỗi ngày ngay cả trong những tuần bận rộn."
    ], ["stick to", "sticky note", "stick together"], "Stick the stamp on envelope.", "Stick the stamp onto the envelope.", "Gắn dán vào bề mặt dùng 'stick A onto/on B'; kiên trì kế hoạch dùng 'stick TO a plan'.", ["attach", "adhere"], ["detach"], "Bất quy tắc: stick -> stuck -> stuck; 'stick TO your goal' = kiên định mục tiêu."),
    ("A2", "stir", "/stɜːr/", "verb", ["daily"], "To move a spoon calmly round and round inside soup, tea, or batter to blend.", "khuấy, đảo đều", ["stirs", "stirred", "stirring"], [
        "Stir hot pumpkin soup slowly with a long wooden ladle so it never burns.",
        "Stir one small spoon of golden honey smoothly into warm lemon water."
    ], [
        "Khuấy nhẹ nồi súp bí đỏ nóng bằng chiếc môi gỗ dài để không bị bén nồi.",
        "Khuấy đều một thìa nhỏ mật ong vàng vào nước chanh ấm."
    ], ["stir soup", "stir gently", "stir-fry"], "He stired the coffee fast.", "He stirred the coffee quickly.", "Nhân đôi chữ 'r' khi chia quá khứ hoặc '-ing': 'stirred', 'stirring'.", ["mix", "swirl"], [], "Món Việt hay nhắc: 'stir-fry' (món xào đảo chảo)!"),
    ("A2", "stretch", "/stretʃ/", "verb", ["daily"], "To reach your arms, neck, and back gently outward to ease stiff muscles.", "duỗi, giãn cơ, kéo dài", ["stretches", "stretched", "stretching"], [
        "Stand up and stretch both arms tall toward the ceiling between study sets.",
        "Golden coastal beaches stretch peacefully for ten sunny kilometers."
    ], [
        "Đứng dậy và vươn giãn cả hai tay lên cao giữa các chặng ôn bài.",
        "Những bãi biển cát vàng trải dài yên bình suốt mười ki-lô-mét đầy nắng."
    ], ["stretch out", "stretch muscles", "home stretch"], "Stretch your back body now.", "Stretch your back now.", "Nói thẳng bộ phận 'stretch your back / legs', không thêm thừa 'body'.", ["extend", "reach"], ["shrink"], "Tận cùng '-ch' chia ngôi 3 số ít thêm '-es': 'stretches'."),
    ("A2", "succeed", "/səkˈsiːd/", "verb", ["general", "business"], "To achieve your desired aim or pass an important milestone successfully.", "thành công, đạt được", ["succeeds", "succeeded", "succeeding"], [
        "Patient daily learners consistently succeed in turning passive rules into real speech.",
        "She worked calmly all semester to succeed in the national debate finals."
    ], [
        "Người học kiên trì mỗi ngày luôn thành công trong việc biến quy tắc thụ động thành lời nói thật.",
        "Cô ấy đã chuẩn bị bình tĩnh cả học kỳ để thành công ở vòng chung kết tranh biện toàn quốc."
    ], ["succeed in doing", "succeed at", "likely to succeed"], "He succeeded to pass the test.", "He succeeded in passing the test.", "Cảnh báo bẫy thi kinh điển: 'manage TO V' nhưng 'succeed IN + V-ing'!", ["achieve", "triumph"], ["fail"], "Luật sắt: 'succeed IN + V-ing' (có IN + V-ing); tính từ là 'successful', danh từ 'success'."),
    ("A2", "suit", "/suːt/", "verb", ["daily", "business"], "To look flattering on someone, or match someone's timetable conveniently.", "phù hợp với, hợp với", ["suits", "suited", "suiting"], [
        "Does Wednesday evening at seven thirty suit everyone in our study group?",
        "Warm forest-green wool scarves really suit crisp snowy weather."
    ], [
        "Tối thứ Tư lúc bảy giờ rưỡi có thuận tiện cho tất cả mọi người trong nhóm học không?",
        "Khăn len màu xanh thông ấm áp thực sự hợp với tiết trời tuyết se lạnh."
    ], ["suit your schedule", "suit someone well", "business suit"], "This color suits with you.", "This color suits you.", "'Suit' là ngoại động từ đi thẳng với người ('suits you'), không dùng 'with' (khác 'fit' về kích cỡ).", ["match", "fit"], ["clash"], "Phân biệt chuẩn A2: 'fit' = vừa vặn kích cỡ (size); 'suit' = hợp màu sắc/kiểu dáng/lịch trình!"),
    ("A2", "surprise", "/səˈpraɪz/", "verb", ["daily", "general"], "To cause unexpected joyful wonder or sudden astonishment.", "làm ngạc nhiên, bất ngờ", ["surprises", "surprised", "surprising"], [
        "Rapid listening progress after two steady weeks will pleasantly surprise you.",
        "Friends arranged a warm winter birthday dinner to surprise their classmate."
    ], [
        "Sự tiến bộ nghe nhanh chóng chỉ sau hai tuần đều đặn sẽ khiến bạn ngạc nhiên thú vị.",
        "Bạn bè sắp xếp bữa tối sinh nhật mùa đông ấm áp để gây bất ngờ cho bạn cùng lớp."
    ], ["surprise party", "be surprised at", "by surprise"], "I am surprising at the news.", "I am surprised by the news.", "Người cảm thấy bất ngờ dùng '-ed' ('I am surprised'), điều gây bất ngờ dùng '-ing' ('surprising news').", ["amaze", "astonish"], ["bore"], "'By surprise' = bất ngờ không báo trước; 'in surprise' = vẻ ngạc nhiên."),
    ("A2", "sweep", "/swiːp/", "verb", ["daily"], "To brush dust and fallen leaves cleanly off floors or yards using a broom.", "quét (nhà/sân)", ["sweeps", "swept", "sweeping"], [
        "Sweep crisp golden leaves gently off the front stone steps every morning.",
        "He swept all scattered cookie crumbs cleanly off the wooden kitchen floor."
    ], [
        "Quét sạch lá vàng giòn khỏi bậc đá cửa trước mỗi buổi sáng.",
        "Anh ấy quét sạch vụn bánh quy rơi vãi trên sàn gỗ nhà bếp."
    ], ["sweep the floor", "sweep away", "clean sweep"], "She sweeped the yard early.", "She swept the yard early.", "Bất quy tắc rút ngắn '-ee-' thành '-e-': 'sweep -> swept -> swept'.", ["brush", "clear"], ["litter"], "Bất quy tắc giống 'sleep/keep': 'sweep -> swept -> swept'."),
    ("A2", "taste", "/teɪst/", "verb", ["daily"], "To check the sweet, salty, or spicy flavor of food, or possess a flavor.", "nếm, có vị", ["tastes", "tasted", "tasting"], [
        "Always taste warm soup with a clean spoon before adding extra sea salt.",
        "Ripe summer mangoes taste naturally sweet even without sugar."
    ], [
        "Luôn nếm thử súp ấm bằng chiếc thìa sạch trước khi thêm muối biển.",
        "Xoài chín mùa hè có vị ngọt tự nhiên ngay cả khi không thêm đường."
    ], ["taste delicious", "taste like", "good taste"], "This tea tastes sweetly.", "This tea tastes sweet.", "Động từ tri giác 'taste' nối trực tiếp tính từ 'sweet', không dùng trạng từ '-ly'.", ["sample", "savor"], [], "'Taste' = vị giác; 'sweet taste' (vị ngọt), 'taste delicious' (nếm rất ngon)."),
    ("A2", "tie", "/taɪ/", "verb", ["daily"], "To fasten shoelaces, ribbons, or gift strings neatly into a bow or knot.", "buộc, thắt (nơ/dây giày)", ["ties", "tied", "tying"], [
        "Tie both sneaker laces tightly in double bows before jogging on trails.",
        "Tie a crisp crimson satin ribbon gently around the wrapped book box."
    ], [
        "Buộc chặt cả hai dây giày thể thao kiểu nơ kép trước khi chạy bộ trên đường mòn.",
        "Thắt một dải ruy băng đỏ thẫm gọn gàng quanh hộp sách đã gói."
    ], ["tie shoelaces", "tie a knot", "tie a bow"], "He is tieing his shoes.", "He is tying his shoes.", "Động từ kết thúc '-ie' đổi thành '-ying' khi thêm '-ing': 'tying' (giống 'lying').", ["fasten", "bind"], ["untie"], "Cặp đối nghĩa: 'tie' (buộc) đối lập 'untie' (cởi dây); hiện tại phân từ là 'tying'."),
    ("A2", "tidy", "/ˈtaɪ.di/", "verb", ["daily"], "To put scattered books, pencils, and dishes cleanly back into proper places.", "dọn dẹp gọn gàng", ["tidies", "tidied", "tidying"], [
        "Tidy your study desk smoothly for three minutes every night before bed.",
        "Children helped tidy up wooden blocks inside the bright play corner."
    ], [
        "Dọn dẹp gọn gàng bàn học trong ba phút mỗi tối trước khi đi ngủ.",
        "Các em nhỏ giúp thu dọn gọn các khối gỗ vào góc chơi sáng sủa."
    ], ["tidy up", "tidy room", "neat and tidy"], "Keep your desk tidily.", "Keep your desk tidy.", "Sau 'keep + tân ngữ' dùng tính từ 'tidy', không dùng trạng từ; 'tidy' vừa là động từ vừa là tính từ!", ["organize", "clean up"], ["mess up"], "Động từ & tính từ cùng dạng 'tidy' -> 'tidy up your desk' (dọn bàn), 'a tidy room' (phòng gọn)."),
    ("A2", "touch", "/tʌtʃ/", "verb", ["daily", "general"], "To place fingers or hands gently against a surface, screen, or object.", "chạm vào, cảm động", ["touches", "touched", "touching"], [
        "Do not touch hot oven trays with bare fingers—wear thick cloth gloves.",
        "Keep in touch with friendly study partners through weekly audio chats."
    ], [
        "Không chạm vào khay lò nướng nóng bằng tay trần — hãy đeo găng vải dày.",
        "Giữ liên lạc với các bạn học thân thiện qua các buổi trò chuyện âm thanh hằng tuần."
    ], ["keep in touch", "touch screen", "stay in touch"], "Don't touch on wet paint.", "Don't touch the wet paint.", "'Touch' là ngoại động từ đi thẳng với vật chạm vào ('touch the paint'), không chèn 'on'.", ["tap", "contact"], ["avoid"], "Thành ngữ vàng giao tiếp: 'keep in touch / stay in touch' (giữ liên lạc)."),
    ("A2", "translate", "/trænzˈleɪt/", "verb", ["general"], "To express the natural meaning of words or sentences accurately in another language.", "dịch (ngôn ngữ)", ["translates", "translated", "translating"], [
        "Translate full ideas naturally rather than swapping single words blindly.",
        "Experienced bilingual editors translate subtle idioms with cultural warmth."
    ], [
        "Hãy dịch trọn vẹn ý nghĩa một cách tự nhiên thay vì thay thế từng từ đơn lẻ một cách máy móc.",
        "Biên tập viên song ngữ giàu kinh nghiệm dịch các thành ngữ tinh tế đầy sắc thái văn hóa."
    ], ["translate into", "translate from", "literal translation"], "Translate this sentence to Vietnamese.", "Translate this sentence into Vietnamese.", "Dịch sang ngôn ngữ khác luôn dùng giới từ 'into': 'translate A INTO B' (không dùng 'to').", ["interpret", "render"], [], "Luật giới từ chuẩn: 'translate FROM English INTO Vietnamese'."),
    ("A2", "treat", "/triːt/", "verb", ["daily", "general"], "To behave gently or respectfully toward people, or give medical care.", "đối xử, điều trị, đãi", ["treats", "treated", "treating"], [
        "Treat friendly classmates and online helpers warmly with patient respect.",
        "Warm salt water gargles help treat mild early winter throat irritation."
    ], [
        "Đối xử ấm áp và tôn trọng kiên nhẫn với bạn cùng lớp và người hỗ trợ trực tuyến.",
        "Súc miệng nước muối ấm giúp điều trị cảm giác rát họng nhẹ đầu mùa đông."
    ], ["treat kindly", "treat an illness", "special treat"], "Treat well to animals.", "Treat animals well.", "'Treat' nhận trực tiếp đối tượng được đối xử ('treat animals kindly/well'), không dùng 'to'.", ["handle", "care for"], ["mistreat"], "3 nghĩa A2 hay gặp: đối xử ('treat kindly'), chữa trị ('treat patients'), đãi/món quà nhỏ ('a sweet treat')."),
    ("A2", "trust", "/trʌst/", "verb", ["general", "business"], "To believe reliably in someone's honesty, competence, or verified facts.", "tin tưởng", ["trusts", "trusted", "trusting"], [
        "Learners trust clear educational apps that admit honest technical limits openly.",
        "Trust steady daily practice—small habits compound quietly every week."
    ], [
        "Người học tin tưởng những ứng dụng giáo dục minh bạch dám nói thẳng giới hạn kỹ thuật.",
        "Hãy tin vào việc luyện tập đều đặn hằng ngày — thói quen nhỏ tích lũy âm thầm mỗi tuần."
    ], ["trust someone", "earn trust", "build trust"], "I trust on your advice.", "I trust your advice.", "'Trust' là ngoại động từ đi thẳng với người/điều mình tin, không chèn 'on' (chỉ danh từ dùng 'trust in').", ["rely on", "believe"], ["doubt", "distrust"], "Không dùng 'trust on'; nói thẳng 'trust you' hoặc 'trust in + lý tưởng'."),
    ("A2", "type", "/taɪp/", "verb", ["technology", "daily"], "To enter letters and punctuation smoothly using a computer or phone keyboard.", "gõ phím, đánh máy", ["types", "typed", "typing"], [
        "Type your own concise two-sentence email before viewing the sample outline.",
        "Touch-typing with ten fingers lowers tired wrist strain during study."
    ], [
        "Tự gõ email ngắn hai câu của riêng bạn trước khi xem dàn ý mẫu.",
        "Gõ mười ngón giúp giảm mỏi cổ tay khi học tập."
    ], ["type fast", "type in", "blood type"], "I typed on the keyboard fastly.", "I typed on the keyboard fast.", "'Fast' vừa là tính từ vừa là trạng từ — KHÔNG BAO GIỜ có từ 'fastly'!", ["enter", "key in"], [], "'Type' còn là danh từ chỉ loại/kiểu ('what type of...') và nhóm máu ('blood type')."),
    ("A2", "understand", "/ˌʌn.dəˈstænd/", "verb", ["general"], "To grasp clearly how a grammar rule, spoken message, or person works.", "hiểu, thấu hiểu", ["understands", "understood", "understanding"], [
        "Slowing playback down to 0.75x helps learners understand fast connected vowels.",
        "Now I finally understand why 'despite' takes nouns rather than full clauses!"
    ], [
        "Chỉnh chậm tốc độ phát xuống 0.75x giúp người học hiểu rõ các nguyên âm nối nhanh.",
        "Giờ thì tôi đã hiểu vì sao 'despite' đi với cụm danh từ chứ không đi với cả mệnh đề!"
    ], ["understand clearly", "easy to understand", "make oneself understood"], "I am understanding it now.", "I understand it now.", "Động từ nhận thức 'understand' KHÔNG dùng ở thì tiếp diễn — luôn chia Hiện tại đơn 'I understand'.", ["comprehend", "grasp"], ["misunderstand"], "Bất quy tắc giống 'stand': understand -> understood -> understood; không chia tiếp diễn."),
    ("A2", "warn", "/wɔːn/", "verb", ["daily", "general"], "To alert someone clearly ahead of time about possible danger, fog, or mistakes.", "cảnh báo, nhắc trước", ["warns", "warned", "warning"], [
        "Coastal weather alerts warn fishing boats before strong evening winds arrive.",
        "Grammar notes warn learners early against confusing 'borrow' with 'lend'."
    ], [
        "Bản tin thời tiết ven biển cảnh báo tàu cá trước khi gió lớn buổi tối ập tới.",
        "Ghi chú ngữ pháp cảnh báo sớm cho người học tránh nhầm 'borrow' với 'lend'."
    ], ["warn against", "warn someone of", "warning sign"], "He warned me don't touch it.", "He warned me not to touch it.", "Cảnh báo ai đừng làm gì dùng 'warn someone NOT TO V' (không đặt 'don't' vào câu gián tiếp).", ["caution", "alert"], [], "Cấu trúc chuẩn: 'warn someone NOT TO V' hoặc 'warn against + V-ing'."),
    ("A2", "waste", "/weɪst/", "verb", ["daily", "general"], "To spend precious time, clean water, food, or electricity carelessly without purpose.", "lãng phí", ["wastes", "wasted", "wasting"], [
        "Do not waste study minutes memorizing isolated word lists without context.",
        "Turn off unused lights promptly so empty rooms never waste electricity."
    ], [
        "Đừng lãng phí thời gian học bằng cách nhồi nhét danh sách từ rời rạc thiếu ngữ cảnh.",
        "Tắt ngay đèn không dùng để các phòng trống không lãng phí điện năng."
    ], ["waste time", "waste water", "a waste of time"], "Don't waste time to play.", "Don't waste time playing.", "Cấu trúc chuẩn: 'waste + thời gian/tiền + V-ing' (giống 'spend time V-ing').", ["squander", "throw away"], ["save", "conserve"], "Nhớ cặp đối xứng: 'save time' (tiết kiệm) vs 'waste time V-ing' (lãng phí làm gì)."),
    ("A2", "wave", "/weɪv/", "verb", ["daily"], "To lift and swing one hand warmly to say hello or goodbye from a distance.", "vẫy tay, sóng biển", ["waves", "waved", "waving"], [
        "Smiling friends stood along the train platform to wave goodbye warmly.",
        "Gentle blue ocean waves rolled smoothly across clean white morning sand."
    ], [
        "Bạn bè mỉm cười đứng dọc sân ga vẫy tay tạm biệt nồng hậu.",
        "Những con sóng biển xanh êm đềm lăn nhẹ trên bãi cát trắng buổi sáng sạch đẹp."
    ], ["wave goodbye", "wave at", "ocean wave"], "She waved me goodbye.", "She waved goodbye to me. / waved at me.", "Vẫy tay với ai dùng giới từ 'to' hoặc 'at': 'wave AT/TO someone'.", ["signal", "gesture"], [], "'Wave' vừa là động từ vẫy tay, vừa là danh từ con sóng biển."),
    ("A2", "weigh", "/weɪ/", "verb", ["science", "daily"], "To measure how heavy a suitcase, parcel, or person is in kilograms.", "cân nặng, cân đo", ["weighs", "weighed", "weighing"], [
        "Weigh packed suitcases at home early so airport check-in stays relaxed.",
        "Fresh ripe watermelons often weigh between three and five kilograms."
    ], [
        "Cân trước va-li đã xếp đồ ở nhà sớm để thủ tục sân bay được nhẹ nhàng.",
        "Những quả dưa hấu chín tươi thường nặng từ ba đến năm ki-lô-gam."
    ], ["weigh luggage", "weigh pros and cons", "outweigh"], "How much does it weight?", "How much does it weigh?", "Phân biệt: động từ là 'weigh' /weɪ/ (không có 't'), danh từ mới là 'weight' /weɪt/ (có 't').", ["measure mass"], [], "Chính tả 'gh' câm: động từ 'weigh' (không t) -> danh từ 'weight' (có t) -> 'height' (chiều cao)."),
    ("A2", "whisper", "/ˈwɪs.pər/", "verb", ["daily"], "To speak very softly using breath without vocal loudness so only close ears hear.", "nói thì thầm", ["whispers", "whispered", "whispering"], [
        "Readers whisper softly when checking tricky seats inside quiet study rooms.",
        "Cool pine branches seemed to whisper peacefully in the evening breeze."
    ], [
        "Người đọc nói thầm nhẹ nhàng khi hỏi chỗ ngồi trong phòng tự học yên tĩnh.",
        "Những cành thông mát dường như thì thầm bình yên trong làn gió buổi tối."
    ], ["whisper softly", "in a whisper", "whisper a secret"], "She whispered me a secret.", "She whispered a secret to me.", "Thì thầm với ai cần giới từ 'to': 'whisper something TO someone'.", ["murmur", "mutter"], ["shout", "yell"], "Chữ 'h' trong 'wh' câm: đọc /ˈwɪs.pər/; đối lập 'shout' (hét to)."),
    ("A2", "wipe", "/waɪp/", "verb", ["daily"], "To rub a smooth surface gently with a dry cloth or napkin to remove drops or dust.", "lau chùi, lau khô", ["wipes", "wiped", "wiping"], [
        "Wipe foggy reading glasses gently using a soft microfiber cloth.",
        "Wipe wooden cafe tables dry cleanly before placing paper notebooks down."
    ], [
        "Lau nhẹ cặp kính đọc sách bị mờ hơi nước bằng khăn sợi mềm.",
        "Lau khô sạch bàn gỗ quán cà phê trước khi đặt vở giấy xuống."
    ], ["wipe clean", "wipe off", "wipe away"], "Wipe the table by towel.", "Wipe the table with a towel.", "Lau bằng vật dụng cụ thể dùng 'with a towel/cloth'.", ["clean", "dry"], ["stain"], "Động từ rất hay ghép thêm 'clean': 'wipe it clean' (lau cho sạch)."),
    ("A2", "wonder", "/ˈwʌn.dər/", "verb", ["general"], "To feel curious about something and quietly ask yourself what or why.", "tự hỏi, thắc mắc", ["wonders", "wondered", "wondering"], [
        "I wonder how many unique A2 words we can master comfortably this month.",
        "Curious learners often wonder why English spelling stays quieter than pronunciation."
    ], [
        "Tôi tự hỏi tháng này chúng ta có thể làm chủ thoải mái bao nhiêu từ A2 mới.",
        "Người học tò mò thường thắc mắc vì sao chính tả tiếng Anh có nhiều chữ câm hơn phát âm."
    ], ["wonder if", "no wonder", "world wonder"], "I wonder that if he comes.", "I wonder if / whether he will come.", "Không dùng đồng thời 'that if'; chỉ dùng 'I wonder if / whether...'.", ["ponder", "question"], ["know"], "Phân biệt phát âm 2 chữ gần giống: 'wonder' /ˈwʌn.dər/ (tự hỏi/kỳ quan) vs 'wander' /ˈwɒn.dər/ (đi lang thang)."),
    ("A2", "worry", "/ˈwʌr.i/", "verb", ["daily", "general"], "To feel anxious and keep thinking nervously about possible problems.", "lo lắng", ["worries", "worried", "worrying"], [
        "Do not worry about making small early errors—mistakes show where focus helps next.",
        "Calm preparation reduces test stress so learners worry far less."
    ], [
        "Đừng lo lắng về việc mắc lỗi nhỏ ban đầu — lỗi sai cho thấy bạn cần tập trung vào đâu tiếp theo.",
        "Chuẩn bị bình tĩnh giúp giảm áp lực thi cử nên người học ít lo lắng hơn hẳn."
    ], ["worry about", "don't worry", "worried about"], "Don't worry for the exam.", "Don't worry about the exam.", "Lo lắng về việc gì luôn dùng giới từ 'about': 'worry ABOUT' / 'be worried ABOUT'.", ["fret", "stress"], ["relax", "trust"], "Cấu trúc cố định: 'worry ABOUT...' (không dùng 'for')."),
    ("A2", "wrap", "/ræp/", "verb", ["daily"], "To fold decorative paper or warm cloth cleanly around a parcel or gift.", "gói, bọc lại", ["wraps", "wrapped", "wrapping"], [
        "Wrap warm holiday gift books neatly in recyclable brown craft paper.",
        "Wrap a thick scarf snugly around your neck before stepping into wind."
    ], [
        "Gói những cuốn sách quà tặng mùa lễ thật gọn gàng bằng giấy xi măng nâu tái chế.",
        "Quấn chặt chiếc khăn dày quanh cổ trước khi bước ra gió."
    ], ["wrap a gift", "gift wrap", "wrap up"], "He wraped the box fast.", "He wrapped the box quickly.", "Chữ 'w' đầu câm (/ræp/) và gấp đôi 'p' trong quá khứ: 'wrapped'.", ["package", "cover"], ["unwrap"], "Chữ 'w' trước 'r' câm (/ræp/); ngược lại là 'unwrap' (mở gói quà)."),

    # --- A2 Adjectives & Useful Nouns to comfortably clear >= 170 A2 additions ---
    ("A2", "ancient", "/ˈeɪn.ʃənt/", "adjective", ["travel", "general"], "Belonging to a very distant historical period many hundreds of years ago.", "cổ xưa, cổ đại", [], [
        "Lantern reflections shimmered beside ancient wooden merchant houses in Hoi An.",
        "Ancient stone carvings inside coastal temples preserve vivid folk legends."
    ], [
        "Ánh đèn lồng phản chiếu bên cạnh những ngôi nhà gỗ thương nhân cổ kính ở Hội An.",
        "Những bức chạm khắc đá cổ trong đền ven biển lưu giữ truyền thuyết dân gian sống động."
    ], ["ancient town", "ancient history", "ancient tree"], "Hoi An is a very ancient town.", "Hoi An is an ancient town.", "'Ancient' bắt đầu bằng nguyên âm /eɪ/ nên đi với mạo từ 'an ancient...'.", ["historic", "antique"], ["modern", "new"], "Phân biệt với 'old': 'ancient' cổ xưa hàng trăm/nghìn năm (như Ancient Town)."),
    ("A2", "awful", "/ˈɔː.fəl/", "adjective", ["daily"], "Extremely unpleasant, bad, or disappointing in weather, taste, or quality.", "tồi tệ, kinh khủng", [], [
        "Heavy freezing rain made cycling across open bridges feel awful yesterday.",
        "Burnt garlic smells awful if left unattended inside hot frying oil."
    ], [
        "Cơn mưa lạnh nặng hạt làm việc đạp xe qua các cây cầu thoáng hôm qua thật tồi tệ.",
        "Tỏi cháy có mùi rất tệ nếu bỏ quên trong dầu chiên nóng."
    ], ["awful weather", "feel awful", "taste awful"], "The storm was very awful.", "The storm was awful. / really awful.", "'Awful' là tính từ cực cấp; dùng 'really/absolutely awful' thay vì 'very awful'.", ["terrible", "dreadful"], ["wonderful", "pleasant"], "Chú ý chính tả chỉ 1 chữ 'l' cuối: 'aw-ful' (như 'useful', 'careful')."),
    ("A2", "certain", "/ˈsɜː.tən/", "adjective", ["general"], "Completely sure without doubt, or referring to one specific unnamed item.", "chắc chắn, nhất định nào đó", [], [
        "Check irregular past tenses twice until you feel certain about spelling.",
        "Certain coastal ferries adjust winter timetables during strong northern winds."
    ], [
        "Kiểm tra lại thì quá khứ bất quy tắc hai lần cho tới khi bạn thấy chắc chắn về chính tả.",
        "Một số chuyến phà ven biển nhất định điều chỉnh lịch chạy mùa đông khi có gió bắc mạnh."
    ], ["make certain", "certain about", "for certain"], "I am certain for that rule.", "I am certain about / of that rule.", "Chắc chắn về điều gì dùng 'certain ABOUT/OF', không dùng 'for'.", ["sure", "definite"], ["uncertain", "unsure"], "2 nghĩa chính: chắc chắn ('I'm certain') và một số nhất định ('certain words')."),
    ("A2", "common", "/ˈkɒm.ən/", "adjective", ["general"], "Happening frequently in everyday life, or shared jointly by several people.", "phổ biến, chung", ["commoner", "commonest"], [
        "Confusing 'borrow' and 'lend' is a very common beginner mistake in Vietnamese learners.",
        "English serves as a common bridge language across international airport counters."
    ], [
        "Nhầm lẫn giữa 'borrow' và 'lend' là lỗi rất phổ biến ở người Việt mới học.",
        "Tiếng Anh đóng vai trò ngôn ngữ chung tại các quầy sân bay quốc tế."
    ], ["in common", "common mistake", "common sense"], "We have many in common.", "We have a lot in common.", "Cụm cố định mang nghĩa có điểm chung là 'have a lot / much / things in common'.", ["frequent", "shared"], ["rare", "unusual"], "Cụm vàng giao tiếp: 'have something IN common' (có điểm chung); 'common sense' (lẽ thường)."),
    ("A2", "curious", "/ˈkjʊə.ri.əs/", "adjective", ["general", "science"], "Eager to explore, ask questions, and learn how unfamiliar things actually work.", "tò mò, ham học hỏi", [], [
        "Curious learners read mistake explanations carefully instead of tapping past quickly.",
        "Young otters stay curious around floating river pebbles and shiny shells."
    ], [
        "Người học ham tìm hiểu đọc kỹ phần giải thích lỗi sai thay vì bấm bỏ qua vội.",
        "Những chú rái cá nhỏ luôn tò mò quanh những viên sỏi sông và vỏ sò lấp lánh."
    ], ["curious about", "curious mind", "stay curious"], "She is curious for science.", "She is curious about science.", "Tò mò về điều gì luôn đi với giới từ 'about': 'curious ABOUT'.", ["inquisitive", "eager"], ["indifferent"], "Tính từ 'curious' (tò mò) -> danh từ 'curiosity' (sự tò mò)."),
    ("A2", "daily", "/ˈdeɪ.li/", "adjective", ["daily"], "Happening or practiced consistently every single day of the week.", "hằng ngày", [], [
        "Fifteen minutes of daily spoken shadowing strengthens listening clarity naturally.",
        "Check daily weather forecasts gently before choosing boots or sandals."
    ], [
        "Mười lăm phút luyện nói nhại hằng ngày giúp tăng độ rõ khi nghe một cách tự nhiên.",
        "Xem nhẹ dự báo thời tiết hằng ngày trước khi chọn mang ủng hay dép xăng-đan."
    ], ["daily routine", "daily habit", "daily news"], "I read English news on daily.", "I read English news daily.", "'Daily' tự đóng vai trò trạng từ hoặc tính từ ('daily habit' / 'practice daily'), không ghép 'on daily'.", ["everyday", "regular"], ["monthly", "rare"], "Giống quy tắc 'day -> daily': 'weekly' (hằng tuần), 'monthly' (hằng tháng), 'yearly' (hằng năm)."),
    ("A2", "deep", "/diːp/", "adjective", ["science", "daily"], "Extending far downward below a surface, or showing thorough thoughtful insight.", "sâu, sâu sắc", ["deeper", "deepest"], [
        "Take one calm deep breath before answering longer B1 speaking prompts.",
        "Keep non-swimmers strictly out of the deep end of community pools."
    ], [
        "Hít một hơi thật sâu và bình tĩnh trước khi trả lời các câu hỏi nói B1 dài hơn.",
        "Giữ người chưa biết bơi tránh xa khu vực nước sâu của bể bơi cộng đồng."
    ], ["deep breath", "deep sleep", "deep water"], "The river has ten meters deep.", "The river is ten meters deep.", "Diễn đạt kích thước dùng động từ 'to be + con số + đơn vị + deep/long/tall', không dùng 'has'.", ["profound", "bottomless"], ["shallow"], "Cấu trúc đo đạc: 'It is 10 meters deep' (KHÔNG dùng 'has'); trái nghĩa 'shallow' (nông)."),
]
