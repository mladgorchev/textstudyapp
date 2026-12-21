"""Outline of ཀུན་བཟང་བླ་མའི་ཞལ་ལུང་ with the printed start page of each section
(from the དཀར་ཆག of the Sera Jey 2023 edition). English titles follow the
usual translation ("The Words of My Perfect Teacher")."""

# (level, start_page, tibetan, english)
SECTIONS = [
    (0, 1,   "མཆོད་བརྗོད།", "Opening homage & introduction"),
    (0, 2,   "ཐུན་མོང་ཕྱིའི་སྔོན་འགྲོ།", "PART ONE · The ordinary (outer) preliminaries"),
    (1, 2,   "དལ་འབྱོར་རྙེད་པར་དཀའ་བའི་ཁྲིད།", "1 · The difficulty of finding the freedoms and advantages"),
    (1, 39,  "ཚེ་མི་རྟག་པའི་ཁྲིད།", "2 · The impermanence of life"),
    (2, 39,  "ཕྱི་སྣོད་ཀྱི་འཇིག་རྟེན་ལ་བསམས་ཏེ་མི་རྟག་པ་བསྒོམ་པ།", "2.1 · Impermanence of the outer universe"),
    (2, 41,  "ནང་བཅུད་ཀྱི་སེམས་ཅན་ལ་བསམས་ཏེ་མི་རྟག་པ་བསྒོམ་པ།", "2.2 · Impermanence of the beings within it"),
    (2, 43,  "དམ་པའི་སྐྱེས་བུ་ལ་བསམས་ཏེ་མི་རྟག་པ་བསྒོམ་པ།", "2.3 · Impermanence of holy beings"),
    (2, 45,  "སྐྱེ་དགུའི་བདག་པོ་ལ་བསམས་ཏེ་མི་རྟག་པ་བསྒོམ་པ།", "2.4 · Impermanence of those in power"),
    (2, 47,  "དཔེ་དོན་སྣ་ཚོགས་ལ་བསམས་ཏེ་མི་རྟག་པ་བསྒོམ་པ།", "2.5 · Various examples of impermanence"),
    (2, 57,  "འཆི་རྐྱེན་ངེས་མེད་ལ་བསམས་ཏེ་མི་རྟག་པ་བསྒོམ་པ།", "2.6 · The uncertainty of the circumstances of death"),
    (2, 59,  "འདུན་པ་དྲག་པོ་ལ་བསམས་ཏེ་མི་རྟག་པ་བསྒོམ་པ།", "2.7 · Intense awareness of impermanence"),
    (1, 65,  "འཁོར་བའི་ཉེས་དམིགས་ཀྱི་ཁྲིད།", "3 · The defects of saṃsāra"),
    (2, 65,  "འཁོར་བའི་སྡུག་བསྔལ་སྤྱིར་བསམ་པ།", "3.1 · The sufferings of saṃsāra in general"),
    (2, 68,  "རིགས་དྲུག་སོ་སོའི་སྡུག་བསྔལ་བྱེ་བྲག་ཏུ་བསམ་པ།", "3.2 · The particular sufferings of the six realms"),
    (1, 116, "ལས་རྒྱུ་འབྲས་ཀྱི་ཁྲིད།", "4 · Actions: the principle of cause and effect"),
    (2, 117, "སྤང་བྱ་མི་དགེ་བའི་ལས།", "4.1 · Negative actions to be abandoned"),
    (2, 138, "བསྒྲུབ་བྱ་དགེ་བའི་ལས།", "4.2 · Positive actions to be adopted"),
    (2, 140, "ཐམས་ཅད་ལས་ཀྱི་རང་བཞིན་དུ་བསྟན་པ།", "4.3 · How actions determine everything"),
    (1, 158, "ཐར་པའི་ཕན་ཡོན་གྱི་ཁྲིད།", "5 · The benefits of liberation"),
    (1, 159, "བཤེས་གཉེན་བསྟེན་པའི་ཁྲིད།", "6 · How to follow a spiritual friend"),
    (2, 160, "བླ་མ་བརྟག་པ།", "6.1 · Examining the teacher"),
    (2, 167, "བླ་མ་བསྟེན་པའི་ཚུལ།", "6.2 · Following the teacher"),
    (2, 174, "དགོངས་སྤྱོད་བསླབ་པ།", "6.3 · Emulating the teacher's realization and actions"),
    (0, 200, "ཐུན་མིན་ནང་གི་སྔོན་འགྲོ།", "PART TWO · The extraordinary (inner) preliminaries"),
    (1, 200, "སྐྱབས་སུ་འགྲོ་བའི་ཁྲིད།", "1 · Taking refuge"),
    (2, 200, "སྐྱབས་འགྲོའི་དབྱེ་བ།", "1.1 · The different kinds of refuge"),
    (2, 208, "སྐྱབས་སུ་འགྲོ་བའི་ཚུལ།", "1.2 · How to take refuge"),
    (2, 215, "སྐྱབས་འགྲོའི་བསླབ་བྱ་དང་ཕན་ཡོན།", "1.3 · Precepts and benefits of refuge"),
    (1, 228, "བྱང་ཆུབ་མཆོག་ཏུ་སེམས་བསྐྱེད་པའི་ཁྲིད།", "2 · Arousing bodhicitta"),
    (2, 228, "ཚད་མེད་བཞིའི་བློ་སྦྱོང་བ།", "2.1 · Training in the four boundless qualities"),
    (2, 259, "སེམས་བསྐྱེད་པ་དངོས།", "2.2 · Arousing bodhicitta itself"),
    (2, 265, "བྱང་ཆུབ་ཀྱི་སེམས་བསྐྱེད་པའི་བསླབ་བྱ།", "2.3 · The bodhisattva precepts"),
    (1, 315, "སྒྲིབ་པ་སྦྱོང་བ་རྡོར་སེམས་སྒོམ་བཟླས་ཀྱི་ཁྲིད།", "3 · Vajrasattva meditation and recitation"),
    (2, 316, "གཉེན་པོ་སྟོབས་བཞི།", "3.1 · The four powers"),
    (2, 319, "རྡོར་སེམས་སྒོམ་བཟླས་བྱེད་པ་དངོས།", "3.2 · The actual meditation and recitation"),
    (1, 336, "ཚོགས་གསོག་པ་མཎྜལ་གྱི་ཁྲིད།", "4 · Offering the maṇḍala"),
    (1, 351, "བདུད་བཞི་ཅིག་ཅར་དུ་གཅོད་པ་ཀུ་སཱ་ལིའི་ཚོགས་གསོག", "5 · The kusāli's accumulation (chöd)"),
    (1, 364, "བྱིན་རླབས་ཀྱི་འཇུག་སྒོ་བླ་མའི་རྣལ་འབྱོར་གྱི་ཁྲིད།", "6 · Guru yoga"),
    (2, 364, "བླ་མའི་རྣལ་འབྱོར་གྱི་དགོས་པ།", "6.1 · Why guru yoga is needed"),
    (2, 368, "ཟབ་ལམ་བླ་མའི་རྣལ་འབྱོར་ཉམས་སུ་བླང་བ།", "6.2 · Practising the profound path of guru yoga"),
    (2, 391, "བསྟན་པའི་བྱུང་ཚུལ་ལོ་རྒྱུས་ཅུང་ཟད་འགོད་པ།", "6.3 · A brief history of the teachings"),
    (0, 408, "འཕོ་བ་མ་བསྒོམས་སངས་རྒྱས་ཀྱི་ཁྲིད།", "PART THREE · Phowa: buddhahood without meditation"),
    (0, 424, "གདམས་ངག་གི་གནད་ཐམས་ཅད་བསྡུས་པ།", "Summary of the key points of the instructions"),
    (0, 434, "པར་བྱང་སྨོན་ཚིག", "Colophon & aspiration"),
]


def section_for(page: int):
    """Most specific (deepest, latest-starting) section containing `page`."""
    best = None
    for s in SECTIONS:
        if s[1] <= page and (best is None or s[1] > best[1] or (s[1] == best[1] and s[0] >= best[0])):
            best = s
    return best
