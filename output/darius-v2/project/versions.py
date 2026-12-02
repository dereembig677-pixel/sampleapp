"""Version configs. EDL rows: (out_start, out_end, clip_id8, in_point, crop_cx, zoom: 1 push / -1 pull / 2 punch)"""

def chain(g, items, last_t1, fk="sans", size=60, color="white", y=1250, after0=0.0, shadow=1.0, anim="blur", mode="front", halo=True):
    """captions: [(text, start_word, after)] each ends when the next starts"""
    Item, Block, wt = g["Item"], g["Block"], g["wt"]
    starts = [wt(w, a) - 0.03 for _, w, a in items]
    out = []
    for i, (txt, w, a) in enumerate(items):
        t1 = starts[i + 1] if i + 1 < len(items) else last_t1
        out.append(Block([Item(txt, fk, size, color, starts[i], shadow=shadow, anim=anim, halo=halo)], t1, y=y, mode=mode))
    return out

# ======================================================= A: "Hormozi copied" — ref04 mixed type
def text_a(g):
    Item, Block, row, wt, DUR = g["Item"], g["Block"], g["row"], g["wt"], g["DUR"]
    B = []
    hook = row([("Alex", "serif", 132, "off", 0.0, dict(glow=True)), ("Hormozi", "serif", 132, "off", wt("Hormozi") - .03, dict(glow=True))], gap=26)
    hook += [it for it in row([("just", "sans", 64, "white", wt("just") - .03, {}), ("COPIED", "cond", 205, "red", wt("copied") - .03, {})], gap=22)]
    for it in hook[2:]: it.dy += 165
    hook.append(Item("the video I worked on", "sans", 60, "white", wt("the") - .03, dy=300))
    B.append(Block(hook, 2.86, y=520, mode="behind"))
    B += chain(g, [("which is", "which", 0)], 3.18)
    B.append(Block([Item("absolutely", "sans", 60, "white", wt("absolutely") - .03, dy=-130),
                    Item("insane.", "iserif", 210, "red", wt("insane") - .03, dy=10)], 4.80, y=1250, mode="behind"))
    e6 = wt("I", 5.7) - .03
    six = row([("6", "serif", 300, "off", wt("six") - .03, dict(glow=True)), ("months", "sans", 100, "white", wt("months") - .03, {})], gap=26)
    six[1].dy -= 40; six.append(Item("ago", "sans", 70, "white", wt("ago") - .03, dx=six[1].dx + 40, dy=50))
    B.append(Block(six, e6, y=1150))
    B += chain(g, [("I flew to the UK", "I", 5.7), ("to help produce", "to", 6.7)], wt("Shark") - .02)
    B.append(Block([Item("Shark Tank", "serif", 150, "red", wt("Shark") - .03),
                    Item("but for online entrepreneurs.", "sans", 56, "white", wt("but", 8.5) - .03, dy=125)], 9.80, y=1180, mode="behind"))
    B += chain(g, [("and that video pulled", "And", 9.5)], wt("100") - .02)
    B.append(Block([Item("100,000", "cond", 250, "white", wt("100") - .03),
                    Item("views on YouTube", "sans", 60, "white", wt("views") - .03, dy=165)], 12.58, y=1150, mode="behind"))
    B += chain(g, [("on a channel with", "on", 12.5)], wt("5", 13) - .02)
    B.append(Block([Item("5,000", "serif", 220, "off", wt("5", 13) - .03, glow=True),
                    Item("subscribers.", "sans", 64, "white", wt("subscribers") - .03, dy=150)], 15.48, y=1140, mode="behind"))
    B += chain(g, [("it's really crazy", "It's", 15), ("seeing one of", "seeing", 15), ("the greats", "the", 16.6), ("in the industry", "in", 17)], wt("copying") - .02)
    B.append(Block([Item("copying", "iserif", 190, "red", wt("copying") - .03),
                    Item("our style and format.", "sans", 60, "white", wt("our", 18) - .03, dy=145)], 19.88, y=1150, mode="behind"))
    B += chain(g, [("but I came into this life", "But", 19.5)], 20.92)
    B.append(Block([Item("to be a", "sans", 58, "white", wt("to", 20.8) - .03, dy=-125),
                    Item("trendsetter,", "serif", 150, "off", wt("trendsetter") - .03, glow=True),
                    Item("not a trend follower.", "sans", 58, "white", wt("not", 21.5) - .03, dy=130)], 23.18, y=1160, mode="behind"))
    B += chain(g, [("and I want to make", "And", 23), ("these videos", "these", 23), ("so f*cking good", "so", 23)], wt("that", 25) - .02, size=62)
    fin = [Item("that", "sans", 58, "white", wt("that", 25) - .03, dy=-125), Item("nobody", "serif", 150, "off", wt("nobody", 25) - .03, glow=True)]
    r = row([("can", "sans", 64, "white", wt("can", 26) - .03, {}), ("copy", "iserif", 170, "red", wt("copy", 26) - .03, {}), ("us.", "sans", 64, "white", wt("us", 26) - .03, {})], gap=20)
    for it in r: it.dy += 140
    B.append(Block(fin + r, DUR + 1, y=1120, mode="behind"))
    return B

EDL_A = [
    (0.00, 1.04, "5e267c51", 24.0, .47, 1), (1.04, 1.78, "0848e30b", 63.0, .30, 1),
    (1.78, 2.88, "6fded0a6", 2.4, .42, -1), (2.88, 3.18, "792553ac", 11.0, .22, 1),
    (3.18, 4.80, "83f5c3ff", 0.10, .43, 1), (4.80, 5.96, "d22ac556", 11.0, .5, 1),
    (5.96, 6.96, "06623218", 9.0, .5, -1), (6.96, 8.76, "bbbfc130", 6.0, .56, 1),
    (8.76, 9.84, "d8001264", 20.0, .50, -1), (9.84, 11.62, "c1856615", 25.5, .62, 1),
    (11.62, 12.58, "06edf686", 0.3, .5, 1), (12.58, 15.48, "00882c5a", 22.0, .55, -1),
    (15.48, 17.84, "2c86a559", 1.3, .45, 1), (17.84, 19.88, "141ab623", 4.0, .50, 1),
    (19.88, 20.92, "51638f6f", 1.0, .25, -1), (20.92, 22.32, "716d1270", 0.2, .42, 1),
    (22.32, 23.18, "6fded0a6", 13.2, .55, 1),
    (23.18, 23.66, "5e267c51", 60.6, .45, 2), (23.66, 24.08, "0848e30b", 21.0, .40, 2),
    (24.08, 24.42, "00882c5a", 44.0, .40, 2), (24.42, 24.88, "bbbfc130", 29.7, .40, 2),
    (24.88, 25.40, "d8001264", 59.8, .55, 2), (25.40, 26.24, "792553ac", 43.9, .55, 2),
    (26.24, 28.39, "6fded0a6", 15.8, .55, 1),
]

# ======================================================= B: Darius's story — ref03 serif, fast cuts, text behind head
def text_b(g):
    Item, Block, row, wt, DUR = g["Item"], g["Block"], g["row"], g["wt"], g["DUR"]
    S = "rserif"; B = []
    B.append(Block([Item("At", S, 250, "off", 0.0, dx=-150, glow=True, anim="cut"),
                    Item("18,", S, 250, "off", wt("18") - .03, dx=120, glow=True, anim="cut")], 1.12, y=520, mode="behind"))
    cap = dict(fk=S, size=76, shadow=1.5, anim="cut")
    B += chain(g, [("I was scared", "I", 1), ("to chase my dreams,", "to", 1.5), ("but I still", "but", 2.4), ("did it anyway.", "did", 3),
                   ("So I decided", "So", 4), ("to bet on myself", "to", 5), ("and took a", "and", 6.3)], wt("gap") - .02, **cap)
    B.append(Block([Item("gap year", S, 190, "off", wt("gap") - .03, glow=True, anim="cut"),
                    Item("2023", S, 110, "white", wt("2023") - .03, dy=140, anim="cut")], wt("borrowed") - .02, y=560, mode="behind"))
    B += chain(g, [("borrowed my friend's camera", "borrowed", 8), ("and started shooting", "and", 9.8), ("every moment of my life.", "every", 10.5),
                   ("I was making", "I", 12)], wt("$1") - .02, **cap)
    B.append(Block([Item("$1,000", S, 250, "off", wt("$1") - .03, glow=True, anim="cut"),
                    Item("in a single gig", S, 76, "white", wt("in", 13.3) - .03, dy=165, anim="cut")], wt("and", 15) - .02, y=1100, mode="behind"))
    B += chain(g, [("and it inspired me", "and", 15), ("so much", "so", 16.5)], wt("I", 17.3) - .02, **cap)
    B.append(Block([Item("I", S, 120, "white", wt("I", 17.3) - .03, dy=-130, anim="cut"),
                    Item("dropped out.", S, 190, "off", wt("dropped") - .03, glow=True, anim="cut")], wt("So", 18.5) - .02, y=1000, mode="behind"))
    B += chain(g, [("So I completely left", "So", 18.5), ("Australia", "Australia", 19.5), ("to travel the world.", "to", 20.3),
                   ("I was invited to go to Miami", "I", 21.6), ("and help with the 1v10.", "and", 23)], wt("million") - .02, **cap)
    B.append(Block([Item("a million", S, 200, "off", wt("million") - .25, glow=True, anim="cut"),
                    Item("views on YouTube.", S, 80, "white", wt("views", 25.5) - .03, dy=150, anim="cut")], DUR + 1, y=1050, mode="behind"))
    return B

EDL_B = [
    (0.00, 1.12, "ab04f8da", 115.0, .45, 1), (1.12, 2.52, "2ca524f5", 88.0, .20, 1),
    (2.52, 3.32, "903f02ff", 200.0, .50, 1), (3.32, 4.36, "ba1d45cb", 100.0, .50, -1),
    (4.36, 5.98, "0e5094f9", 320.0, .45, 1), (5.98, 7.34, "0a0b6910", 300.0, .40, 1),
    (7.34, 8.68, "0e5094f9", 401.0, .45, 1), (8.68, 10.12, "46add6b0", 8.8, .45, 1),
    (10.12, 11.66, "52bc1eec", 38.0, .50, -1), (11.66, 12.42, "0a8c13c4", 6.0, .5, 1),
    (12.42, 14.80, "1de5924b", 3.0, .5, 1), (14.80, 17.46, "903f02ff", 600.0, .50, 1),
    (17.46, 18.96, "7069147d", 60.0, .5, 1), (18.96, 20.10, "892e389d", 3.0, .5, 1),
    (20.10, 21.80, "9be12398", 20.0, .5, -1), (21.80, 23.86, "00882c5a", 22.0, .55, 1),
    (23.86, 25.04, "2c86a559", 1.3, .45, 1), (25.04, 27.64, "159965dd", 1.5, .5, 1),
]

# ======================================================= C: "AI can't make these videos" — ref05 red marker + film frame
def text_c(g):
    Item, Block, row, wt, DUR = g["Item"], g["Block"], g["row"], g["wt"], g["DUR"]
    M = "marker"; B = []
    def two(l1, w1, a1, l2, w2, a2, t1, y=1150, mode="behind", s2=120):
        B.append(Block([Item(l1, M, 68, "red", wt(w1, a1) - .03, dy=-75, shadow=1.4),
                        Item(l2, M, s2, "red", wt(w2, a2) - .03, dy=40, shadow=1.4)], t1, y=y, mode=mode))
    two("AI can't make", "AI", 0, "these videos.", "these", 1, 2.54, y=560)
    cap = dict(fk=M, size=66, color="red", shadow=1.4, y=1180)
    B += chain(g, [("these videos involve", "These", 2.4)], wt("different", 3.5) - .02, **cap)
    two("different", "different", 3.5, "creators,", "creators", 4, wt("different", 5) - .02)
    B += chain(g, [("different people.", "different", 5)], wt("These", 6) - .02, **cap)
    two("these videos rely on", "These", 6, "the community,", "the", 7.5, wt("and", 8.5) - .02)
    B += chain(g, [("and the community is something", "and", 8.5), ("you can't really build", "you", 9.8)], wt("an", 11) - .02, **cap)
    two("an", "an", 11, "artificial intelligence.", "artificial", 11, wt("And", 12.5) - .02, s2=104)
    B += chain(g, [("and when you make a video", "And", 12.5), ("with multiple", "with", 13.5)], wt("different", 14) - .02, **cap)
    lst = [Item("different creators,", M, 86, "red", wt("different", 14) - .03, dy=-150, shadow=1.4),
           Item("founders,", M, 86, "red", wt("founders") - .03, dy=-50, shadow=1.4),
           Item("business owners,", M, 86, "red", wt("business") - .03, dy=50, shadow=1.4),
           Item("and influencers,", M, 86, "red", wt("and", 17) - .03, dy=150, shadow=1.4)]
    B.append(Block(lst, wt("it's", 18.5) - .02, y=1080, mode="behind"))
    B += chain(g, [("it's no longer just building", "it's", 18.5), ("a content piece", "a", 20.5)], wt("for", 21.3) - .02, **cap)
    two("for a", "for", 21.3, "personal brand,", "personal", 21.5, wt("but", 22.5) - .02)
    B += chain(g, [("but it's creating", "but", 22.5), ("a piece of content", "a", 23.2)], wt("that", 23.9) - .02, **cap)
    two("that builds a", "that", 23.9, "community,", "community", 24.5, wt("bringing") - .02, s2=150)
    two("bringing different", "bringing", 25.5, "people together.", "people", 26.8, DUR + 1)
    return B

EDL_C = [
    (0.00, 1.28, "486da18d", 2.0, .50, 1), (1.28, 2.56, "05d01a15", 137.0, .50, 1),
    (2.56, 3.72, "7f8445e3", 20.0, .50, 1), (3.72, 5.16, "8157c55f", 30.0, .50, -1),
    (5.16, 6.38, "0a8c13c4", 3.0, .5, 1), (6.38, 8.60, "06612397", 50.0, .50, 1),
    (8.60, 10.22, "159965dd", 1.0, .5, -1), (10.22, 12.64, "07c3c914", 0.2, .50, 1),
    (12.64, 14.26, "52bc1eec", 38.0, .50, 1), (14.26, 15.50, "538aecd8", 33.0, .50, 2),
    (15.50, 16.26, "7f8445e3", 90.0, .45, 2), (16.26, 17.10, "5e267c51", 36.0, .50, 2),
    (17.10, 18.84, "05755de8", 1.5, .50, 1), (18.84, 20.70, "0848e30b", 63.0, .30, 1),
    (20.70, 22.64, "6fded0a6", 2.4, .42, -1), (22.64, 24.74, "05d01a15", 92.0, .50, 1),
    (24.74, 26.62, "792553ac", 11.0, .30, 1), (26.62, 28.70, "00882c5a", 22.0, .55, 1),
]

# ======================================================= D: "Nobody can copy you" — ref06 cinematic, italic subs, red word in scene
def text_d(g):
    Item, Block, row, wt, DUR = g["Item"], g["Block"], g["row"], g["wt"], g["DUR"]
    B = []
    sub = dict(fk="iserif", size=72, shadow=1.4, anim="fade", y=1390)
    def red(txt, w, a, t1, y=600, size=130):
        B.append(Block([Item(txt, "sans", size, "red", wt(w, a) - .03, shadow=0.6, anim="fade")], t1, y=y, mode="behind"))
    red("copying us", "copying", 2, 3.6, y=520, size=150)
    B += chain(g, [("the best in the industry", "The", 0), ("are literally copying us.", "are", 1.8), ("how do you come up with ideas", "How", 3.5),
                   ("that people just copy", "that", 5.2), ("because you're so cracked?", "because", 6.5), ("and I realize it's just", "And", 8.5),
                   ("making things that people", "making", 9.9), ("are too afraid to make.", "are", 12)], wt("I", 13.6) - .02, **sub)
    red("too afraid", "too", 12.3, wt("I", 13.6) - .02)
    B += chain(g, [("I realized early on that I don't want", "I", 13.6), ("to come to this earth", "to", 15.6), ("to just copy what works.", "to", 16.5),
                   ("but I came into this life to innovate,", "But", 18.9), ("to be a trendsetter,", "to", 21), ("not a trend follower.", "not", 22)],
                 wt("Nobody") - .02, **sub)
    red("copy what works", "copy", 17.2, wt("But", 18.9) - .02)
    red("trendsetter", "trendsetter", 21.2, wt("Nobody") - .02, size=140)
    B += chain(g, [("nobody can copy", "Nobody", 23.4), ("that human aspect of you.", "that", 24.3)], DUR + 1, **sub)
    red("human", "human", 24.5, DUR + 1, size=170)
    return B

EDL_D = [
    (0.00, 1.92, "05d01a15", 92.0, .50, 1), (1.92, 3.66, "05755de8", 0.3, .50, 1),
    (3.66, 5.58, "0848e30b", 63.0, .30, 1), (5.58, 7.16, "07c3c914", 0.2, .50, 1),
    (7.16, 8.62, "486da18d", 2.0, .50, -1), (8.62, 10.68, "892e389d", 4.0, .5, 1),
    (10.68, 13.74, "903f02ff", 290.0, .50, 1), (13.74, 16.30, "9be12398", 30.0, .5, 1),
    (16.30, 18.98, "06623218", 9.0, .5, -1), (18.98, 21.04, "d22ac556", 11.0, .5, 1),
    (21.04, 23.52, "5e267c51", 24.0, .47, 1), (23.52, 26.95, "ba1d45cb", 100.0, .50, 1),
]

VERSIONS = {
    "a_copied": dict(edl=EDL_A, text=text_a, look="warm", whips=[4.80, 23.18], music=("dl/music/258.mp3", 6.82)),
    "b_story":  dict(edl=EDL_B, text=text_b, look="warm", whips=[18.96], music=("dl/music/224.mp3", 0.0)),
    "c_ai":     dict(edl=EDL_C, text=text_c, look="sepia", whips=[12.64], filmframe=True, grain=0.03, music=("dl/music/267.mp3", 9.0)),
    "d_trend":  dict(edl=EDL_D, text=text_d, look="teal", whips=[], letterbox=130, grain=0.025, music=("dl/music/739.mp3", 0.0)),
}
