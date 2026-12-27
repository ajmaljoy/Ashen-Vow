"""The six Ashen Vow levels, authored with the level kit."""
import sys
from levelkit import Canvas, check, export

P = sys.argv[1] if len(sys.argv) > 1 else None

SHRINES = {
    'dash': ["Shard Echo|A faint echo of the forge-heart answers your touch...",
             "Shard Echo|Your feet remember the heat of the forge. Press SHIFT to DASH - nothing can touch you mid-dash.",
             "Kael|I can feel it... the hammer feels lighter."],
    'firestrike': ["Shard Echo|The anvil remembers the flame you once tended.",
                   "Shard Echo|Press K or RIGHT CLICK to unleash FIRE STRIKE - a fire-infused hammer blow that flies true.",
                   "Kael|Good. I'll need it for what's behind that gate."],
    'climb': ["Shard Echo|Roots grip stone, and so can you.",
              "Shard Echo|Press W or UP on hanging vines to CLIMB. Jump to let go."],
    'swim': ["Shard Echo|The tide no longer drags you down.",
             "Shard Echo|In deep water press SPACE or W to SWIM upward. Hold S to dive deeper."],
    'shieldbreak': ["Shard Echo|Stone breaks along its cracks.",
                    "Shard Echo|Press Q for SHIELD BREAK - a charged slam that shatters shields and cracked walls."],
    'windgust': ["Shard Echo|The wind carries those who trust it.",
                 "Shard Echo|HOLD SPACE while falling to GLIDE. Glide into updrafts to ride them skyward."],
}


def arena(cv, x0, width, floor, ceil, final=False):
    x1 = x0 + width
    cv.ground(x0, cv.w - 1, floor)
    cv.fill(x0, 0, x0, floor - 5)                 # wall above the gate
    cv.fill(x0, 0, x1, ceil)                      # ceiling
    cv.fill(x1 - 2, 0, cv.w - 1, cv.h - 1)        # right wall
    cv.put(x0, floor - 1, 'G')
    cv.put(x0 + 1, ceil + 1, '[')
    cv.put(x1 - 3, ceil + 1, ']')
    cv.put(x0 + 5, floor - 1, 'K')
    cv.put(x1 - 11, floor - 1, 'Z')
    cv.put(x1 - 6, floor - 1, 'Q')
    cv.plank(x0 + 8, x0 + 12, floor - 5)
    cv.plank(x1 - 16, x1 - 12, floor - 5)
    if final:
        cv.plank(x0 + 20, x0 + 26, floor - 8)
    for tx in range(x0 + 4, x1 - 3, 9):
        cv.put(tx, ceil + 3, 't')
    for bx in range(x0 + 8, x1 - 4, 12):
        cv.put(bx, ceil + 1, 'b')


def torches(cv, xs, y):
    for x in xs:
        if cv.get(x, y) == ' ':
            cv.put(x, y, 't')


# =================================================================== LEVEL 1
def level1():
    cv = Canvas(214, 26)
    F = 21
    cv.ground(0, 213, F)
    cv.fill(0, 0, 1, 25)
    cv.put(4, 20, 'P')
    cv.put(9, 20, 'A', ability='dash')
    cv.sign(13, 20, "A / D to move.  SPACE to jump.")
    cv.sparks(5, 11, 18, 3)
    cv.fill(17, 19, 19, 20)
    cv.sparks(17, 19, 17, 1)
    cv.sign(21, 20, "Press SPACE again in mid-air to DOUBLE JUMP.")
    cv.fill(24, 16, 26, 20)
    cv.sparks(24, 26, 14, 1)
    cv.sign(30, 20, "J or LEFT CLICK swings your forge hammer.")
    cv.put(37, 20, 'S')
    cv.pit(43, 46, 'L')
    cv.arc_sparks(42, 47, 18, 3)
    cv.fill(52, 18, 57, 20)
    cv.put(55, 17, 'T')
    cv.sparks(49, 51, 19, 2)
    # forge hall
    cv.fill(62, 0, 88, 12)
    torches(cv, [65, 75, 85], 15)
    cv.plank(66, 70, 17)
    cv.sparks(66, 70, 16, 2)
    cv.put(78, 20, 'D')
    cv.plank(81, 85, 17)
    cv.put(83, 16, 'h')
    cv.put(70, 13, 'b'); cv.put(80, 13, 'b')
    cv.put(91, 20, 'C')
    cv.sign(94, 20, "SHIFT to DASH. You can't be hurt mid-dash - jump, then dash across wide gaps!")
    cv.pit(98, 103, 'L')
    cv.arc_sparks(97, 104, 18, 2)
    cv.fill(108, 18, 111, 20)
    cv.fill(114, 15, 117, 20)
    cv.fill(120, 18, 123, 20)
    cv.sparks(108, 111, 16, 3); cv.sparks(114, 117, 13, 1); cv.sparks(120, 123, 16, 3)
    cv.put(113, 11, 'F')
    # lava river with moving platforms
    cv.pit(130, 146, 'L')
    cv.put(132, 18, 'M', tiles=6, period=4.0)
    cv.fill(140, 19, 141, 25)
    cv.put(143, 18, 'M', tiles=3, period=3.0)
    cv.sparks(133, 139, 15, 2)
    cv.put(152, 20, 'T')
    cv.put(157, 20, 'S')
    cv.sparks(150, 158, 19, 4)
    cv.put(161, 20, 'C')
    cv.put(164, 20, 'a', ability='firestrike')
    cv.sign(167, 20, "Wardens WIND UP before attacking. Dash THROUGH a charge - you can't be hurt mid-dash.")
    cv.put(169, 19, 'h')
    torches(cv, [6, 33, 50, 92, 126, 148, 160], 20)
    arena(cv, 171, 40, F, 6)
    return cv


# =================================================================== LEVEL 2
def level2():
    cv = Canvas(226, 30)
    F = 25
    cv.ground(0, 225, F)
    cv.fill(0, 0, 1, 29)
    cv.put(4, 24, 'P')
    cv.put(8, 24, 'A', ability='climb')
    cv.sign(12, 24, "Press W / UP on hanging vines to CLIMB.")
    cv.fill(16, 15, 19, 24)
    cv.fill(15, 12, 15, 24, 'V')
    cv.sparks(16, 19, 13, 1)
    cv.plank(21, 25, 15)
    cv.put(24, 10, 'F')
    cv.sparks(21, 25, 13, 2)
    cv.fill(29, 12, 31, 24)
    cv.sparks(29, 31, 10, 1)
    cv.fill(33, 25, 40, 25, '^')
    cv.plank(34, 36, 21)
    cv.plank(38, 40, 18)
    cv.sparks(34, 36, 19, 1)
    cv.sign(44, 24, "Venom-Stags shudder, then CHARGE. Jump over them or dash through!")
    cv.put(50, 24, 'D')
    cv.fill(54, 22, 58, 24)
    cv.put(56, 21, 'T')
    # greenhouse hall
    cv.fill(62, 0, 100, 8)
    cv.fill(70, 9, 70, 21, 'V')
    cv.fill(80, 9, 80, 19, 'V')
    cv.plank(72, 76, 14)
    cv.sparks(72, 76, 13, 2)
    cv.put(75, 13, 'h')
    cv.plank(82, 86, 12)
    cv.sparks(82, 86, 11, 1)
    cv.put(75, 24, 'S')
    cv.put(90, 24, 'S')
    cv.fill(92, 25, 95, 25, '^')
    cv.sparks(64, 68, 22, 2)
    cv.put(102, 24, 'C')
    # great cliff
    cv.fill(108, 10, 140, 24)
    cv.fill(107, 7, 107, 24, 'V')
    cv.put(104, 24, 'N', tiles=13, period=6.0)
    cv.put(118, 9, 'D')
    cv.fill(122, 10, 124, 10, '^')
    cv.put(130, 9, 'T')
    cv.sparks(110, 120, 8, 2)
    cv.sparks(126, 138, 8, 3)
    cv.put(144, 24, 'S')
    cv.fill(150, 13, 153, 24)
    cv.fill(149, 10, 149, 24, 'V')
    cv.plank(157, 160, 14)
    cv.plank(164, 167, 12)
    cv.put(162, 8, 'F'); cv.put(170, 9, 'F')
    cv.sparks(157, 160, 13, 1); cv.sparks(164, 167, 11, 1)
    cv.put(176, 24, 'C')
    cv.sign(179, 24, "The Warden of Root summons thorn wasps. Clear them, then punish the Warden!")
    torches(cv, [10, 46, 104, 146, 174], 24)
    arena(cv, 182, 40, F, 10)
    return cv


# =================================================================== LEVEL 3
def level3():
    cv = Canvas(220, 28)
    F = 22
    cv.ground(0, 219, F)
    cv.fill(0, 0, 1, 27)
    cv.put(4, 21, 'P')
    cv.put(8, 21, 'A', ability='swim')
    cv.sign(12, 21, "In deep water press SPACE or W to SWIM up. Hold S to dive.")
    # pool 1
    cv.pit(16, 30)
    cv.fill(16, 27, 30, 27)
    cv.fill(16, 22, 30, 26, 'W')
    cv.put(23, 24, 'F')
    cv.sparks(18, 28, 25, 2)
    # dive under a wall
    cv.sign(33, 21, "The way is blocked above... DIVE beneath the wall.")
    cv.pit(36, 46)
    cv.fill(36, 27, 46, 27)
    cv.fill(36, 22, 46, 26, 'W')
    cv.fill(39, 4, 41, 24)
    cv.sparks(38, 43, 25, 1)
    # harbour docks
    cv.put(49, 21, 'S')
    cv.pit(52, 80)
    cv.fill(52, 27, 80, 27)
    cv.fill(52, 22, 80, 26, 'W')
    cv.plank(54, 58, 19)
    cv.plank(62, 66, 18)
    cv.plank(70, 74, 19)
    cv.put(64, 17, 'T')
    cv.put(60, 24, 'F'); cv.put(73, 25, 'F')
    cv.sparks(54, 58, 18, 2); cv.sparks(70, 74, 18, 2); cv.sparks(66, 70, 25, 2)
    cv.put(84, 21, 'C')
    cv.sign(87, 21, "Harpoon-Marines fire straight at you. Duck under the water to dodge!")
    # flooded warehouse
    cv.fill(92, 0, 130, 10)
    cv.pit(95, 127)
    cv.fill(95, 27, 127, 27)
    cv.fill(95, 22, 127, 26, 'W')
    cv.plank(98, 101, 18)
    cv.plank(106, 109, 16)
    cv.plank(114, 117, 18)
    cv.plank(121, 124, 17)
    cv.put(108, 15, 'T')
    cv.put(116, 17, 'S')
    cv.put(103, 24, 'F'); cv.put(119, 25, 'F')
    for x in (100, 101, 111, 112):
        cv.put(x, 26, '^')
    cv.sparks(104, 110, 24, 2); cv.put(99, 17, 'o'); cv.put(115, 17, 'o'); cv.put(122, 16, 'h')
    torches(cv, [96, 104, 112, 120, 128], 14)
    # islands
    cv.put(134, 21, 'D')
    cv.pit(140, 150)
    cv.fill(140, 27, 150, 27)
    cv.fill(140, 22, 150, 26, 'W')
    cv.put(141, 19, 'M', tiles=6, period=4.0)
    cv.put(145, 25, 'F')
    cv.put(155, 21, 'S')
    cv.put(162, 21, 'T')
    cv.pit(165, 170)
    cv.fill(165, 27, 170, 27)
    cv.fill(165, 22, 170, 26, 'W')
    cv.sparks(141, 149, 17, 2); cv.sparks(165, 170, 25, 2)
    cv.put(173, 21, 'C')
    cv.sign(175, 21, "The Warden of Tide calls down a deluge. Watch for the red markers!")
    torches(cv, [6, 34, 50, 82, 132, 152, 172], 21)
    arena(cv, 178, 40, F, 7)
    return cv


# =================================================================== LEVEL 4
def level4():
    cv = Canvas(224, 26)
    F = 21
    cv.ground(0, 223, F)
    cv.fill(0, 0, 1, 25)
    cv.put(4, 20, 'P')
    cv.put(8, 20, 'A', ability='shieldbreak')
    cv.sign(11, 20, "Press Q for SHIELD BREAK. It shatters cracked stone and Shield-Bearer guards.")
    # tunnel 1
    cv.fill(14, 0, 30, 16)
    cv.put(17, 17, '#')
    cv.put(17, 20, 'X')
    cv.put(24, 20, 'S')
    cv.sparks(19, 28, 19, 3)
    torches(cv, [20, 27], 18)
    cv.put(36, 20, 'D')
    cv.fill(42, 17, 46, 20)
    cv.put(44, 16, 'T')
    cv.fill(50, 18, 53, 20)
    cv.fill(56, 15, 59, 20)
    cv.fill(62, 12, 70, 20)
    cv.sparks(50, 53, 16, 3); cv.sparks(56, 59, 13, 3)
    cv.put(65, 11, 'D')
    cv.put(68, 12, '^'); cv.put(69, 12, '^')
    # collapsed bridge
    cv.pit(71, 84, '^')
    cv.put(73, 12, 'M', tiles=7, period=5.0)
    cv.put(79, 8, 'F')
    cv.fill(85, 12, 92, 20)
    cv.sparks(74, 82, 9, 2)
    cv.sign(88, 11, "Shield-Bearers block from the front. Strike from behind - or SHIELD BREAK!")
    cv.put(96, 20, 'C')
    # tunnel 2
    cv.fill(100, 0, 140, 15)
    cv.put(106, 16, '#'); cv.put(106, 17, '#'); cv.put(106, 20, 'X')
    cv.put(112, 20, 'S')
    cv.put(118, 19, 'h')
    cv.put(124, 20, 'S')
    cv.put(130, 16, '#'); cv.put(130, 17, '#'); cv.put(130, 20, 'X')
    cv.sparks(108, 128, 19, 4)
    torches(cv, [103, 110, 117, 124, 135], 17)
    cv.fill(148, 18, 152, 20)
    cv.put(150, 17, 'T')
    cv.fill(155, 21, 160, 21, '^')
    cv.plank(156, 158, 17)
    cv.sparks(156, 158, 16, 1)
    cv.put(166, 20, 'D')
    cv.put(172, 20, 'S')
    cv.put(176, 20, 'C')
    cv.sign(179, 20, "The Warden of Stone is armoured and slow. SHIELD BREAK hits it hardest!")
    torches(cv, [6, 33, 94, 144, 164, 175], 20)
    arena(cv, 182, 40, F, 6)
    return cv


# =================================================================== LEVEL 5
def island(cv, x0, x1, top, depth=4):
    cv.fill(x0, top, x1, min(cv.h - 1, top + depth))


def level5():
    cv = Canvas(234, 30)
    island(cv, 0, 14, 20, 9)
    cv.fill(0, 0, 1, 29)
    cv.put(4, 19, 'P')
    cv.put(8, 19, 'A', ability='windgust')
    cv.sign(12, 19, "HOLD SPACE while falling to GLIDE across the broken bridges.")
    island(cv, 21, 34, 20)
    cv.arc_sparks(15, 20, 18, 2)
    cv.sign(30, 19, "Glide INTO the rising wind to ride it upward.")
    cv.fill(36, 4, 37, 22, 'U')
    island(cv, 39, 48, 8, 3)
    cv.put(44, 7, 'S')
    cv.sparks(40, 47, 6, 2)
    cv.put(56, 10, 'F'); cv.put(66, 9, 'F')
    cv.arc_sparks(50, 62, 12, 2)
    island(cv, 63, 72, 16)
    cv.put(65, 15, 'C')
    cv.put(70, 15, 'T')
    cv.plank(75, 79, 16)
    cv.plank(84, 88, 17)
    cv.plank(93, 97, 15)
    cv.sparks(75, 79, 15, 2); cv.sparks(84, 88, 16, 2); cv.sparks(93, 97, 14, 2)
    island(cv, 100, 112, 18)
    cv.put(104, 17, 'C')
    cv.sign(107, 17, "Gust-Callers' wind bolts push you back. Keep your footing near edges!")
    cv.put(110, 17, 'D')
    cv.fill(114, 2, 115, 24, 'U')
    island(cv, 118, 128, 6, 3)
    cv.sparks(119, 127, 4, 2)
    cv.put(125, 5, 'T')
    cv.put(130, 8, 'M', tiles=6, period=4.5)
    cv.put(135, 4, 'F')
    island(cv, 140, 150, 10, 3)
    cv.put(146, 9, 'S')
    cv.put(158, 12, 'F')
    cv.arc_sparks(151, 163, 14, 2)
    island(cv, 164, 175, 20)
    cv.put(170, 19, 'S'); cv.put(173, 19, 'D'); cv.put(166, 19, 'h')
    island(cv, 182, 191, 20, 9)
    cv.arc_sparks(176, 181, 18, 2)
    cv.put(186, 19, 'C')
    cv.sign(189, 19, "The Warden of Gale summons storm-hawks. Stay on the move!")
    arena(cv, 192, 40, 20, 6)
    return cv


# =================================================================== LEVEL 6
def level6():
    cv = Canvas(250, 28)
    F = 23
    cv.ground(0, 249, F)
    cv.fill(0, 0, 1, 27)
    cv.put(4, 22, 'P')
    cv.sign(8, 22, "Everything you have learned is tested here. Good luck, smith.")
    cv.put(16, 22, 'S')
    cv.fill(22, 19, 26, 22)
    cv.put(24, 18, 'T')
    cv.pit(30, 35, 'L')
    cv.arc_sparks(29, 36, 20, 2)
    cv.fill(42, 10, 45, 22)
    cv.fill(41, 7, 41, 22, 'V')
    cv.plank(48, 52, 12)
    cv.put(50, 7, 'F')
    cv.sparks(42, 45, 8, 1); cv.sparks(48, 52, 11, 2)
    # flooded pit with dive
    cv.pit(58, 72)
    cv.fill(58, 27, 72, 27)
    cv.fill(58, 23, 72, 26, 'W')
    cv.fill(64, 6, 66, 24)
    cv.sparks(60, 70, 25, 2)
    cv.put(76, 22, 'C')
    # breakable tunnel
    cv.fill(80, 0, 100, 18)
    cv.put(86, 19, '#'); cv.put(86, 22, 'X')
    cv.put(92, 22, 'S')
    cv.put(97, 19, '#'); cv.put(97, 22, 'X')
    cv.sparks(88, 95, 21, 3)
    # updraft chasm
    cv.pit(103, 111)
    cv.fill(106, 5, 107, 27, 'U')
    cv.fill(112, 9, 124, 22)
    cv.put(118, 8, 'D'); cv.put(122, 8, 'T')
    cv.sparks(113, 121, 7, 2)
    # lava river
    cv.pit(128, 146, 'L')
    cv.put(130, 19, 'M', tiles=6, period=4.0)
    cv.fill(139, 20, 140, 27)
    cv.put(142, 19, 'M', tiles=3, period=3.0)
    cv.sparks(131, 138, 16, 2)
    cv.put(150, 22, 'C')
    cv.put(152, 21, 'h')
    cv.sign(154, 22, "The Warden of the Forge-Heart wields every Warden's power. Read. React. Reforge.")
    # elite gauntlet hall
    cv.fill(158, 0, 190, 12)
    cv.put(166, 22, 'S'); cv.put(172, 22, 'D'); cv.put(178, 22, 'T'); cv.put(184, 22, 'S')
    cv.put(170, 16, 'F'); cv.put(182, 15, 'F')
    cv.plank(168, 172, 18); cv.plank(178, 182, 18)
    cv.sparks(168, 172, 17, 2); cv.sparks(178, 182, 17, 2)
    torches(cv, [162, 170, 178, 186], 15)
    cv.put(175, 13, 'b', color='c89020')
    cv.put(194, 22, 'C')
    cv.put(196, 21, 'h')
    torches(cv, [6, 20, 38, 78, 126, 148], 22)
    arena(cv, 198, 48, F, 7, final=True)
    return cv


LEVELS = [
    (level1, 'Level1_Ember', 'ember', {'double', 'dash'},
     ["Kael|The Forge District... it's still burning.", "Kael|The Warden of Ember is somewhere past these foundries. Time to move."],
     ["Warden of Ember|Little smith... you dare return to MY forge?", "Kael|It was never yours. Give back the shard!"],
     ["Kael|One shard reclaimed. Five to go."]),
    (level2, 'Level2_Root', 'root', {'double', 'dash', 'climb'},
     ["Kael|The royal greenhouse... the vines have swallowed everything."],
     ["Warden of Root|Everything grows wild now. Even you will take root here.", "Kael|Then I'll cut my way through."],
     ["Kael|The Root Shard. The vines are already withering."]),
    (level3, 'Level3_Tide', 'tide', {'double', 'dash', 'climb', 'swim'},
     ["Kael|The harbour's drowned. I'll have to go under."],
     ["Warden of Tide|The sea takes all things back, apprentice.", "Kael|Not this kingdom."],
     ["Kael|The water's calming... three shards."]),
    (level4, 'Level4_Stone', 'stone', {'double', 'dash', 'climb', 'swim', 'shieldbreak'},
     ["Kael|The mountain pass collapsed... the Warden of Stone sealed the road."],
     ["Warden of Stone|None shall pass. The mountain is a wall, and I am the mountain.", "Kael|Mountains crack too."],
     ["Kael|Four. The road home is open again."]),
    (level5, 'Level5_Gale', 'gale', {'double', 'dash', 'climb', 'swim', 'shieldbreak', 'windgust'},
     ["Kael|The sky-bridges... broken. One wrong step and it's a long fall."],
     ["Warden of Gale|Up here there is nothing to stand on, little smith.", "Kael|I don't need to stand. I need to fly."],
     ["Kael|Five shards. Only the throne room remains."]),
    (level6, 'Level6_ForgeHeart', 'forge', {'double', 'dash', 'climb', 'swim', 'shieldbreak', 'windgust'},
     ["Kael|The throne room. The last fragment of the forge-heart is here...", "Kael|Everything I've learned... I'll need all of it."],
     ["Warden of the Forge-Heart|You carry five of my fragments. Give them to me, and I will be WHOLE.",
      "Kael|No. I'll forge the heart myself - as it was always meant to be."],
     ["Kael|It's over... the last fragment."]),
]

if __name__ == '__main__':
    ok_all = True
    for i, (fn, name, region, abil, intro, bl, vic) in enumerate(LEVELS):
        cv = fn()
        seen, ok, goals = check(cv, abil)
        sparks = sum(row.count('o') for row in cv.g)
        unreached = [(x, y) for y in range(cv.h) for x in range(cv.w) if cv.g[y][x] in 'oCAahi' and not any((x + dx, y + dy) in seen for dx in (-1, 0, 1) for dy in (-1, 0, 1))]
        print('%-20s %dx%d sparks=%d goal_reachable=%s unreached_items=%s' % (name, cv.w, cv.h, sparks, ok, unreached[:12]))
        ok_all &= ok
        if P:
            export(cv, '%s/Scenes/Levels/%s.tscn' % (P, name), name, region, i, intro, bl, vic, SHRINES)
        with open('/tmp/claude-0/-home-claude/c0d290b0-474b-52ae-8feb-67a9208707f4/scratchpad/%s.txt' % name, 'w') as f:
            for y, row in enumerate(cv.g):
                f.write(''.join('.' if (c == ' ' and (x, y) in seen) else c for x, c in enumerate(row)) + '\n')
    print('ALL OK' if ok_all else 'SOME LEVELS UNREACHABLE')
