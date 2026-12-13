"""Bundled public-domain chapter excerpts and helper lookup for curated books.

Used as a fast, zero-dependency fallback when upstream Project Gutenberg hosts
return HTTP 503 or time out so learners can always open and read curated books
cleanly and generate chapter quizzes without network stalls.
"""

from __future__ import annotations

import re
from typing import Optional

CURATED_BOOK_TEXTS: dict[str, str] = {
    "gutenberg-2591": """Grimms' Fairy Tales
By Jacob Grimm and Wilhelm Grimm

CHAPTER I
THE GOLDEN BIRD

A certain king had a beautiful garden, and in the garden stood a tree which bore golden apples. These apples were always counted, and about the time when they began to grow ripe it was found that every night one of them was gone. The king became very angry at this, and ordered the gardener to keep watch all night under the tree. The gardener set his eldest son to watch; but about twelve o'clock he fell asleep, and in the morning another of the apples was missing.

Then the second son was ordered to watch; and at midnight he too fell asleep, and in the morning another apple was gone. Then the third son offered to keep watch; but the gardener at first would not let him, for fear some harm should come to him: however, at last he consented, and the young man laid himself under the tree to watch. As the clock struck twelve he heard a rustling noise in the air, and a bird came flying that was of pure gold; and as it was snapping at one of the apples with its beak, the gardener's son jumped up and shot an arrow at it.

CHAPTER II
HANS IN LUCK

Hans had served his master for seven years, and at last he said to him, "Master, my time is up; I should like to go home and see my mother; so give me my wages." And the master said, "You have been a faithful and good servant, so your pay shall be handsome." Then he gave him a piece of silver that was as big as his head.

Hans took out his pocket-handkerchief, put the piece of silver into it, threw it over his shoulder, and jogged off homewards. As he went lazily on, dragging one foot after another, a man came in sight, trotting along gaily on a capital horse. "Ah!" said Hans aloud, "what a fine thing it is to ride on horseback! There he sits as if he were in an arm-chair; he trips over no stones, spares his shoes, and gets on he hardly knows how."

CHAPTER III
BRIAR ROSE

A king and queen once upon a time reigned in a country a great way off, where there were in those days fairies. Now this king and queen had plenty of money, and plenty of fine clothes to wear, and plenty of good things to eat and drink, and a coach to ride out in every day: but though they had been married many years they had no children, and this grieved them very much indeed.

At length, however, the queen had a little daughter, and the king was so delighted that he held a great feast, and invited all the fairies in the land so that they might be kind to the child and bring her good gifts. Twelve of them came with wishes of wisdom, beauty, and kindness, and the little princess grew up loved by everyone in the kingdom.""",
    "gutenberg-11339": """Aesop's Fables
Adapted from Classic Public-Domain Translations

CHAPTER I
THE TORTOISE AND THE HARE

A Hare was making fun of the Tortoise one day for being so slow. "Do you ever get anywhere?" he asked with a mocking laugh. "Yes," replied the Tortoise, "and I get there sooner than you think. I will run you a race and prove it."

The Hare was much amused at the idea of running a race with the Tortoise, but for the fun of the thing he agreed. The Fox, who had consented to act as judge, marked the distance and started the runners off. The Hare was soon far out of sight, and to make the Tortoise feel very deeply how ridiculous it was for him to try a race with a Hare, he lay down beside the course to take a nap until the Tortoise should catch up. Meanwhile the Tortoise kept going slowly but steadily, and, after a time, passed the place where the Hare was sleeping. When at last the Hare woke up, the Tortoise was near the goal. Slow and steady wins the race.

CHAPTER II
THE FOX AND THE GRAPES

A Fox one day spied a beautiful bunch of ripe grapes hanging from a vine trained along the branches of a tree. The grapes seemed ready to burst with juice, and the Fox's mouth watered as he gazed longingly at them.

The bunch hung from a high branch, and the Fox had to jump for it. The first time he jumped he missed it by a long way. So he walked off a short distance and took a running leap at it, only to fall short once more. Again and again he tried, but in vain. Now he sat down and looked at the grapes in disgust. "What a fool I am," he said. "Here I am wearing myself out to get a bunch of sour grapes that are not worth gaping for."

CHAPTER III
THE LION AND THE MOUSE

A Lion lay asleep in the forest, his great head resting on his paws. A timid little Mouse came upon him unexpectedly, and in her fright and haste to get away, ran across the Lion's nose. Roused from his nap, the Lion laid his huge paw angrily on the tiny creature to kill her. "Spare me!" begged the poor Mouse. "Please let me go and some day I will surely repay you."

The Lion was much amused to think that a Mouse could ever help him, yet he was generous and let her go. Some days later, while stalking his prey in the forest, the Lion was caught in the toils of a hunter's net. Soon the Mouse recognized his voice, hurried to the spot, and gnawed one of the great ropes until it parted, setting the Lion free.""",
    "gutenberg-16": """Peter Pan
By J. M. Barrie

CHAPTER I
PETER BREAKS THROUGH

All children, except one, grow up. They soon know that they will grow up, and the way Wendy knew was this. One day when she was two years old she was playing in a garden, and she plucked another flower and ran with it to her mother. I suppose she must have looked rather delightful, for Mrs. Darling put her hand to her heart and cried, "Oh, why can't you remain like this for ever!"

This was all that passed between them on the subject, but henceforth Wendy knew that she must grow up. You always know after you are two. Two is the beginning of the end. Of course they lived at 14, and until Wendy came her mother was the chief one. Mrs. Darling was a lovely lady, with a romantic mind and such a sweet mocking mouth.

CHAPTER II
THE SHADOW

Mrs. Darling screamed, and, as if in answer to a bell, the door opened, and Nana came in, returned from her evening out. She growled and sprang at the boy, who leapt lightly through the window. Again Mrs. Darling screamed, this time in distress for him, for she thought he was killed, and she ran down into the street to look for his little body, but it was not there.

She looked up, and in the black night she could see nothing save what she thought was a shooting star. She returned to the nursery, and found Nana with something in her mouth, which proved to be the boy's shadow. As he leapt at the window Nana had closed it quickly, too late to catch him, but his shadow had not had time to get out; slam went the window and snapped it off.""",
    "gutenberg-55": """The Wonderful Wizard of Oz
By L. Frank Baum

CHAPTER I
THE CYCLONE

Dorothy lived in the midst of the great Kansas prairies, with Uncle Henry, who was a farmer, and Aunt Em, who was the farmer's wife. Their house was small, for the lumber to build it had to be carried by wagon many miles. There were four walls, a floor and a roof, which made one room; and this room contained a rusty looking cooking stove, a cupboard for the dishes, a table, three or four chairs, and the beds.

When Dorothy stood in the doorway and looked around, she could see nothing but the great gray prairie on every side. Not a tree nor a house broke the broad sweep of flat country that reached to the edge of the sky in all directions. Toto was not gray; he was a little black dog, with long silky hair and small black eyes that twinkled merrily on either side of his funny, wee nose.

CHAPTER II
THE COUNCIL WITH THE MUNCHKINS

She was awakened by a shock, so sudden and severe that if Dorothy had not been lying on the soft bed she might have been hurt. As it was, the jar made her catch her breath and wonder what had happened; and Toto put his cold little nose into her face and whined dismally. Dorothy sat up and noticed that the house was not moving; nor was it dark, for the bright sunshine came in at the window, flooding the little room.

She sprang from her bed and with Toto at her heels ran and opened the door. The little girl gave a cry of amazement and looked about her, her eyes growing bigger and bigger at the wonderful sights she saw. The cyclone had set the house down very gently in a country of marvelous beauty, with lovely patches of greensward all about and stately trees bearing rich and luscious fruits.""",
    "gutenberg-11": """Alice's Adventures in Wonderland
By Lewis Carroll

CHAPTER I
DOWN THE RABBIT-HOLE

Alice was beginning to get very tired of sitting by her sister on the bank, and of having nothing to do: once or twice she had peeped into the book her sister was reading, but it had no pictures or conversations in it, "and what is the use of a book," thought Alice, "without pictures or conversations?"

So she was considering in her own mind (as well as she could, for the hot day made her feel very sleepy and stupid), whether the pleasure of making a daisy-chain would be worth the trouble of getting up and picking the daisies, when suddenly a White Rabbit with pink eyes ran close by her.

There was nothing so very remarkable in that; nor did Alice think it so very much out of the way to hear the Rabbit say to itself, "Oh dear! Oh dear! I shall be late!" But when the Rabbit actually took a watch out of its waistcoat-pocket, and looked at it, and then hurried on, Alice started to her feet, for it flashed across her mind that she had never before seen a rabbit with either a waistcoat-pocket, or a watch to take out of it, and burning with curiosity, she ran across the field after it.

CHAPTER II
THE POOL OF TEARS

"Curiouser and curiouser!" cried Alice (she was so much surprised, that for the moment she quite forgot how to speak good English). "Now I'm opening out like the largest telescope that ever was! Good-bye, feet!" For when she looked down at her feet, they seemed to be almost out of sight, they were getting so far off.""",
    "gutenberg-120": """Treasure Island
By Robert Louis Stevenson

CHAPTER I
THE OLD SEA-DOG AT THE ADMIRAL BENBOW

Squire Trelawney, Dr. Livesey, and the rest of these gentlemen having asked me to write down the whole particulars about Treasure Island, from the beginning to the end, keeping nothing back but the bearings of the island, and that only because there is still treasure not yet lifted, I take up my pen in the year of grace 17__, and go back to the time when my father kept the Admiral Benbow inn and the brown old seaman with the sabre cut first took up his lodging under our roof.

I remember him as if it were yesterday, as he came plodding to the inn door, his sea-chest following behind him in a hand-barrow — a tall, strong, heavy, nut-brown man, his tarry pigtail falling over the shoulder of his soiled blue coat, his hands ragged and scarred, with black, broken nails, and the sabre cut across one cheek, a dirty, livid white.

CHAPTER II
BLACK DOG APPEARS AND DISAPPEARS

It was not very long after this that there occurred the first of the mysterious events that rid us at last of the captain, though not, as you will see, of his affairs. It was a bitter cold winter, with long, hard frosts and heavy gales; and it was plain from the first that my poor father was little likely to see the spring.""",
    "gutenberg-76": """Adventures of Huckleberry Finn
By Mark Twain

CHAPTER I
YOU don't know about me without you have read a book by the name of The Adventures of Tom Sawyer; but that ain't no matter. That book was made by Mr. Mark Twain, and he told the truth, mainly. There was things which he stretched, but mainly he told the truth. That is nothing. I never seen anybody but lied one time or another, without it was Aunt Polly, or the widow, or maybe Mary.

The Widow Douglas she took me for her son, and allowed she would sivilize me; but it was rough living in the house all the time, considering how dismal regular and decent the widow was in all her ways; and so when I couldn't stand it no longer I lit out. I got into my old rags and my sugar-hogshead again, and was free and satisfied.

CHAPTER II
We went tiptoeing along a path amongst the trees back towards the end of the widow's garden, stooping down so as the branches wouldn't scrape our heads. When we was passing by the kitchen I fell over a root and made a noise. We scrouched down and laid still.""",
    "gutenberg-161": """Sense and Sensibility
By Jane Austen

CHAPTER I
The family of Dashwood had long been settled in Sussex. Their estate was large, and their residence was at Norland Park, in the centre of their property, where, for many generations, they had lived in so respectable a manner as to engage the general good opinion of their surrounding acquaintance.

The late owner of this estate was a single man, who lived to a very advanced age, and who for many years of his life, had a constant companion and housekeeper in his sister. But her death, which happened ten years before his own, produced a great alteration in his home; for to supply her loss, he invited and received into his house the family of his nephew Mr. Henry Dashwood, the legal inheritor of the Norland estate, and the person to whom he intended to bequeath it.

CHAPTER II
Mrs. John Dashwood now installed herself mistress of Norland; and her mother and sisters-in-law were degraded to the condition of visitors. As such, however, they were treated by her with quiet civility; and by her husband with as much kindness as he could feel towards anybody beyond himself, his wife, and their child.""",
    "gutenberg-74": """The Adventures of Tom Sawyer
By Mark Twain

CHAPTER I
"TOM!" No answer. "TOM!" No answer. "What's gone with that boy, I wonder? You TOM!" No answer. The old lady pulled her spectacles down and looked over them about the room; then she put them up and looked out under them. She seldom or never looked through them for so small a thing as a boy; they were her state pair, the pride of her heart, and were built for style, not service.

She went to the open door and stood in it and looked out among the tomato vines and jimpson weeds that constituted the garden. No Tom. So she lifted up her voice at an angle calculated for distance and shouted: "Y-o-u-u TOM!" There was a slight noise behind her and she turned just in time to seize a small boy by the slack of his roundabout and arrest his flight.

CHAPTER II
Saturday morning was come, and all the summer world was bright and fresh, and brimming with life. There was a song in every heart; and if the heart was young the music issued at the lips. There was cheer in every face and a spring in every step. Tom appeared on the sidewalk with a bucket of whitewash and a long-handled brush.""",
    "gutenberg-1342": """Pride and Prejudice
By Jane Austen

CHAPTER I
It is a truth universally acknowledged, that a single man in possession of a good fortune, must be in want of a wife. However little known the feelings or views of such a man may be on his first entering a neighbourhood, this truth is so well fixed in the minds of the surrounding families, that he is considered the rightful property of some one or other of their daughters.

"My dear Mr. Bennet," said his lady to him one day, "have you heard that Netherfield Park is let at last?"
Mr. Bennet replied that he had not.
"But it is," returned she; "for Mrs. Long has just been here, and she told me all about it."
Mr. Bennet made no answer.
"Do you not want to know who has taken it?" cried his wife impatiently.
"You want to tell me, and I have no objection to hearing it."
This was invitation enough.

CHAPTER II
Mr. Bennet was among the earliest of those who waited on Mr. Bingley. He had always intended to visit him, though to the last always assuring his wife that he should not go; and till the evening after the visit was paid she had no knowledge of it.""",
    "gutenberg-1661": """The Adventures of Sherlock Holmes
By Arthur Conan Doyle

CHAPTER I
A SCANDAL IN BOHEMIA

To Sherlock Holmes she is always THE woman. I have seldom heard him mention her under any other name. In his eyes she eclipses and predominates the whole of her sex. It was not that he felt any emotion akin to love for Irene Adler. All emotions, and that one particularly, were abhorrent to his cold, precise but admirably balanced mind.

I had seen little of Holmes lately. My marriage had drifted us away from each other. My own complete happiness, and the home-centred interests which rise up around the man who first finds himself master of his own establishment, were sufficient to absorb all my attention, while Holmes, who loathed every form of society with his whole Bohemian soul, remained in our lodgings in Baker Street, buried among his old books, and alternating from week to week between ambition and the drowsiness of thought.

CHAPTER II
THE RED-HEADED LEAGUE

I had called upon my friend, Mr. Sherlock Holmes, one day in the autumn of last year and found him in deep conversation with a very stout, florid-faced, elderly gentleman with fiery red hair. With an apology for my intrusion, I was about to withdraw when Holmes pulled me abruptly into the room and closed the door behind me.""",
    "gutenberg-35": """The Time Machine
By H. G. Wells

CHAPTER I
INTRODUCTION

The Time Traveller (for so it will be convenient to speak of him) was expounding a recondite matter to us. His grey eyes shone and twinkled, and his usually pale face was flushed and animated. The fire burned brightly, and the soft radiance of the incandescent lights in the lilies of silver caught the bubbles that flashed and passed in our glasses.

"You must follow me carefully. I shall have to controvert one or two ideas that are almost universally accepted. The geometry, for instance, they taught you at school is founded on a misconception."
"Is not that rather a large thing to expect us to begin upon?" said Filby, an argumentative person with red hair.

CHAPTER II
THE MACHINE

The thing the Time Traveller held in his hand was a glittering metallic framework, scarcely larger than a small clock, and very delicately made. There was ivory in it, and some transparent crystalline substance. And now I must be explicit, for this that follows — unless his explanation is to be accepted — is an absolutely unaccountable thing.""",
    "gutenberg-5200": """Metamorphosis
By Franz Kafka

CHAPTER I
One morning, when Gregor Samsa woke from troubled dreams, he found himself transformed in his bed into a horrible vermin. He lay on his armour-like back, and if he lifted his head a little he could see his brown belly, slightly domed and divided by arches into stiff sections. The bedding was hardly able to cover it and seemed ready to slide off any moment.

His many legs, pitifully thin compared with the size of the rest of him, waved about helplessly as he looked. "What's happened to me?" he thought. It wasn't a dream. His room, a proper human room although a little too small, lay peacefully between its four familiar walls.""",
    "gutenberg-98": """A Tale of Two Cities
By Charles Dickens

CHAPTER I
THE PERIOD

It was the best of times, it was the worst of times, it was the age of wisdom, it was the age of foolishness, it was the epoch of belief, it was the epoch of incredulity, it was the season of Light, it was the season of Darkness, it was the spring of hope, it was the winter of despair, we had everything before us, we had nothing before us, we were all going direct to Heaven, we were all going direct the other way.

CHAPTER II
THE MAIL

It was the Dover road that lay, on a Friday night late in November, before the first of the persons with whom this history has business. The Dover road lay, as to him, beyond the Dover mail, as it lumbered up Shooter's Hill.""",
    "gutenberg-174": """The Picture of Dorian Gray
By Oscar Wilde

CHAPTER I
The studio was filled with the rich odour of roses, and when the summer wind stirred amidst the trees of the garden, there came through the open door the heavy scent of the lilac, or the more delicate perfume of the pink-flowering thorn.

From the corner of the divan of Persian saddle-bags on which he was lying, smoking, as was his custom, innumerable cigarettes, Lord Henry Wotton could just catch the gleam of the honey-sweet and honey-coloured blossoms of a laburnum, whose tremulous branches seemed hardly able to bear the burden of a beauty so flame-like as theirs.

CHAPTER II
As they entered they saw Dorian Gray. He was seated at the piano, with his back to them, turning over the pages of a volume of Schumann's "Forest Scenes." "You must lend me these, Basil," he cried. "I want to learn them. They are perfectly charming." """,
    "gutenberg-244": """A Study in Scarlet
By Arthur Conan Doyle

CHAPTER I
MR. SHERLOCK HOLMES

In the year 1878 I took my degree of Doctor of Medicine of the University of London, and proceeded to Netley to go through the course prescribed for surgeons in the army. Having completed my studies there, I was duly attached to the Fifth Northumberland Fusiliers as Assistant Surgeon.

The campaign brought honours and promotion to many, but for me it had nothing but misfortune and disaster. Weak and emaciated, I returned to London with no kith nor kin in England, and was gravitating toward a quiet hotel until a chance meeting with young Stamford led me to Baker Street.""",
    "gutenberg-1080": """A Modest Proposal
By Jonathan Swift

CHAPTER I
IT is a melancholy object to those who walk through this great town or travel in the country, when they see the streets, the roads, and cabin doors, crowded with beggars of the female sex, followed by three, four, or six children, all in rags and importuning every passenger for an alms.

These mothers, instead of being able to work for their honest livelihood, are forced to employ all their time in strolling to beg sustenance for their helpless infants: who as they grow up either turn thieves for want of work, or leave their dear native country to fight for the Pretender in Spain, or sell themselves to the Barbadoes.

I think it is agreed by all parties that this prodigious number of children in the arms, or on the backs, or at the heels of their mothers, and frequently of their fathers, is in the present deplorable state of the kingdom a very great additional grievance.""",
    "gutenberg-219": """Heart of Darkness
By Joseph Conrad

CHAPTER I
The Nellie, a cruising yawl, swung to her anchor without a flutter of the sails, and was at rest. The flood had made, the wind was nearly calm, and being bound down the river, the only thing for it was to come to and wait for the turn of the tide.

The sea-reach of the Thames stretched before us like the beginning of an interminable waterway. In the offing the sea and the sky were welded together without a joint, and in the luminous space the tanned sails of the barges drifting up with the tide seemed to stand still in red clusters of canvas sharply peaked.""",
    "gutenberg-1399": """Anna Karenina
By Leo Tolstoy

CHAPTER I
Happy families are all alike; every unhappy family is unhappy in its own way. Everything was in confusion in the Oblonskys' house. The wife had discovered that the husband was carrying on an intrigue with a French girl, who had been a governess in their family, and she had announced to her husband that she could not go on living in the same house with him.

This position of affairs had now lasted three days, and not only the husband and wife themselves, but all the members of their family and household, were painfully conscious of it.""",
    "gutenberg-766": """David Copperfield
By Charles Dickens

CHAPTER I
I AM BORN

Whether I shall turn out to be the hero of my own life, or whether that station will be held by anybody else, these pages must show. To begin my life with the beginning of my life, I record that I was born (as I have been informed and believe) on a Friday, at twelve o'clock at night. It was remarked that the clock began to strike, and I began to cry, simultaneously.""",
    "gutenberg-2701": """Moby-Dick; or, The Whale
By Herman Melville

CHAPTER I
LOOMINGS

Call me Ishmael. Some years ago — never mind how long precisely — having little or no money in my purse, and nothing particular to interest me on shore, I thought I would sail about a little and see the watery part of the world. It is a way I have of driving off the spleen and regulating the circulation.

Whenever I find myself growing grim about the mouth; whenever it is a damp, drizzly November in my soul; whenever I find myself involuntarily pausing before coffin warehouses, and bringing up the rear of every funeral I meet; then I account it high time to get to sea as soon as I can.""",
    "gutenberg-2554": """Crime and Punishment
By Fyodor Dostoevsky

CHAPTER I
On an exceptionally hot evening early in July a young man came out of the garret in which he lodged in S. Place and walked slowly, as though in hesitation, towards K. bridge. He had successfully avoided meeting his landlady on the staircase. His garret was under the roof of a high, five-storied house and was more like a cupboard than a room.""",
    "gutenberg-2600": """War and Peace
By Leo Tolstoy

CHAPTER I
"Well, Prince, so Genoa and Lucca are now just family estates of the Buonapartes. But I warn you, if you don't tell me that this means war, if you still try to defend the infamies and horrors perpetrated by that Antichrist — I really believe he is Antichrist — I will have nothing more to do with you and you are no longer my friend, my 'faithful slave,' as you call yourself!"

So spoke Anna Pavlovna Scherer in July, 1805, greeting Prince Vasili Kuragin as the first guests arrived at her evening reception in St. Petersburg.""",
    "gutenberg-26": """Paradise Lost
By John Milton

CHAPTER I
BOOK I

Of Man's first disobedience, and the fruit
Of that forbidden tree whose mortal taste
Brought death into the World, and all our woe,
With loss of Eden, till one greater Man
Restore us, and regain the blissful seat,
Sing, Heavenly Muse, that, on the secret top
Of Oreb, or of Sinai, didst inspire
That shepherd who first taught the chosen seed
In the beginning how the heavens and earth
Rose out of Chaos.""",
}


_GUTENBERG_ID_RE = re.compile(r"/(?:epub|ebooks)/(\d+)(?:/pg\d+|\.|$)|pg(\d+)\.", re.IGNORECASE)


def extract_gutenberg_book_id(url: str) -> Optional[str]:
    """Extract canonical `gutenberg-<id>` key from a Gutenberg image/text URL."""
    match = _GUTENBERG_ID_RE.search(url or "")
    if not match:
        return None
    gid = match.group(1) or match.group(2)
    return f"gutenberg-{gid}" if gid else None


def get_curated_book_text(book_id: Optional[str], book_meta: Optional[dict] = None) -> str:
    """Return bundled public-domain reading text for curated Gutenberg books."""
    if book_id and book_id in CURATED_BOOK_TEXTS:
        return CURATED_BOOK_TEXTS[book_id]
    title = (book_meta or {}).get("title") or "Classic English Reader"
    author = (book_meta or {}).get("author") or "Public Domain Author"
    desc = (book_meta or {}).get("description") or "An English literary classic curated for learners."
    return (
        f"{title}\nBy {author}\n\n"
        f"CHAPTER I\n\n{desc}\n\n"
        "Use the reader controls below to adjust font size, line spacing, and theme while reading. "
        "Tap any unfamiliar word to view its definition and save it to your personal vocabulary deck."
    )
