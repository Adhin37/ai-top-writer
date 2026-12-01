"""tools/precheck.py - what the state and the bible hold on everything a draft names."""
import contextlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from novel_fixture import NovelFixture  # noqa: E402
import precheck  # noqa: E402

EXTRAS = """# Extras

Tam Orrin — boathouse lad — ch 1, 3 — alive
  wants: x | tic: y
the net mender — the quay — ch 1 — drowned on the Long Ebb (day 2)
  old
the rope man — the chandlery — ch 1 — alive
  quiet
"""

PROFILE = """---
name: "Harbourmaster Quell"
role: antagonist
first_appears: 1
---
# Quell
"""

CONTINUITY = """# Continuity

=C0001= day 1, dusk | words 900
ev    Nessa finds the tally
at    Nessa: the boathouse · Quell: the harbour office · the rope man: the chandlery
kno   Nessa+ the tally
has   Nessa: the Calder tally, folded in her boot · the boathouse key: on its nail
thr   ~T1
hook  the lamp

=C0002= day 3, night | words 900
ev    Nessa rows out
at    Nessa: the bar · Quell: the harbour office, at his window
kno   none
has   Tam Orrin: the boathouse key
cost  Nessa: two fingers frostbitten, no grip in her left hand for days
thr   ^T1
hook  the lamp
""" + "".join("""
=C%04d= day %d, noon | words 900
ev    Nessa waits
at    Nessa: the quay
kno   none
thr   ^T1
hook  the lamp
""" % (n, n + 2) for n in range(3, 9))

TIMELINE = """# Timeline

| day | ch | where | what happens |
|---|---|---|---|
| 1 | 1 | the quay | the tally is chalked |
| 3 | 2 | the bar | Nessa rows the boy out |
| 10 | 8 | the quay | Nessa waits |
"""

SOCIETY = """# Society

- A loaf at the bakehouse: 2 coppers. The ferry costs three coppers a head.
- The lamp oil: at dawn Nessa draws forty dips from the store.
"""

BEATS = """# Ch 9 — "The Key"
event    Nessa takes the key back
day      11, the morning after the ebb
"""

DRAFT = """---
number: 9
title: "The Key"
---

Nessa drew her forty dips at first light, two days after the ebb.

The boathouse key hung where it always had. Quell watched from the office.

"Four coppers for the ferry," said the rope man, yesterday's tar on his hands.

The net mender was mending at the slip, and Tam Orrin brought the bread.

She asked the harbourmaster, and Quel shook his head. Three Quells had held that office.
"""


class PrecheckTest(unittest.TestCase):
    def setUp(self):
        self.fx = NovelFixture().__enter__()
        fx = self.fx
        fx.write("bible/cast/_extras.md", EXTRAS)
        fx.write("bible/cast/quell.md", PROFILE)
        fx.write("bible/society.md", SOCIETY)
        fx.write("state/continuity.md", CONTINUITY)
        fx.write("state/timeline.md", TIMELINE)
        fx.write("work/ch0009/beats.md", BEATS)
        self.draft = fx.write("work/ch0009/draft-r0.md", DRAFT)
        self.out = precheck.run(fx.novel(), 9, self.draft)
        self.lines = self.out.splitlines()

    def tearDown(self):
        self.fx.__exit__()

    def find(self, prefix):
        return [l for l in self.lines if l.startswith(prefix)]

    def test_a_person_gets_their_file_and_newest_state_from_every_block(self):
        quell = self.find("note person: Harbourmaster Quell")
        self.assertEqual(len(quell), 1)
        self.assertIn("bible/cast/quell.md", quell[0])
        self.assertIn('at C0002 "the harbour office, at his window"', quell[0])
        nessa = self.find("note person: Nessa Vane")[0]
        self.assertIn('at C0008 "the quay"', nessa)
        self.assertIn('cost C0002 "two fingers frostbitten', nessa)   # six blocks back
        self.assertIn('has C0001 "the Calder tally', nessa)
        self.assertIn("bible/cast/_extras.md:3", self.find("note person: Tam Orrin")[0])

    def test_absent_when_the_state_last_placed_them_chapters_back(self):
        absent = self.find("warn absent:")
        self.assertEqual([l.split(" on the page")[0] for l in absent],
                         ["warn absent: Harbourmaster Quell", "warn absent: the rope man",
                          "warn absent: Tam Orrin"])          # Nessa is in every block
        self.assertIn('last in a block C0001, at C0001: "the chandlery"', absent[1])

    def test_dead_from_the_roster(self):
        dead = self.find("warn dead:")
        self.assertEqual(len(dead), 1, dead)
        self.assertIn("the net mender", dead[0])
        self.assertIn("drowned on the Long Ebb", dead[0])

    def test_near_drowned_is_not_dead(self):
        self.assertFalse(precheck.DEATH.search("a cut along the scalp, near drowned"))
        self.assertTrue(precheck.DEATH.search("drowned on the Long Ebb"))

    def test_an_object_with_its_newest_holder(self):
        objects = self.find("note object:")
        self.assertEqual(len(objects), 1, objects)
        self.assertIn('"boathouse key" line 8 — C0002 has: "Tam Orrin: the boathouse key"',
                      objects[0])

    def test_time_words_under_the_chapter_day_and_the_last_rows(self):
        time = self.find("note time:")
        self.assertIn("note time: this chapter: 11, the morning after the ebb", time)
        self.assertTrue(any("timeline day 10 (ch 8)" in l for l in time))
        said = [l.split('"')[1] for l in time if l.startswith("note time: line")]
        self.assertEqual(said, ["two days after", "yesterday"])

    def test_a_figure_the_bible_counts_with_its_line(self):
        figures = self.find("note figure:")
        dips = [l for l in figures if '"forty dips"' in l]
        self.assertEqual(len(dips), 1, figures)
        self.assertIn("bible/society.md:4", dips[0])
        coppers = [l for l in figures if '"Four coppers"' in l][0]
        self.assertIn("ferry costs three coppers", coppers.split(" · ")[0])   # the closer line

    def test_a_name_one_letter_off_but_not_a_plural(self):
        names = self.find("warn name:")
        self.assertEqual(len(names), 1, names)
        self.assertIn('"Quel", near Quell', names[0])

    def test_the_count_line_and_the_cli(self):
        self.assertRegex(self.lines[-1], r"^\d+ warn · \d+ note$")
        out = self.fx.path("work", "ch0009", "precheck-r0.txt")
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            self.assertEqual(precheck.main([self.fx.root, "9", self.draft, "--out", out]), 0)
        self.assertEqual(printed.getvalue(), "%s: %s\n" % (out, self.lines[-1]))
        with open(out, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), self.out)


class PrecheckFalseAlarmTest(unittest.TestCase):
    """What the first runs on two real novels flagged wrongly or missed."""

    EXTRAS = """# Extras

the ferryman — the slip — ch 1 — dead, ch 12 (drowned at the bar)
  old
"""

    LEXICON = """# Lexicon

| canonical | who/what | never write as |
|---|---|---|
| Nessa Vane | the rower | Nesa |
| the Wardens' Hall | the guild house | Warden Hall |
| Tanner's Row | a street | Tanners Row |
"""

    CONTINUITY = """# Continuity

=C0001= day 1, dusk | words 900
ev    Nessa finds the tally
at    Nessa: the boathouse
kno   none
has   Nessa: the Calder tally, folded in her inside pocket · the brass rule · the oar: on its rack
thr   ~T1
hook  the lamp
"""

    SOCIETY = """# Society

- The rice board read 25 with the 15 crossed out.
- A lamp takes one breath to light.
"""

    DRAFT = """---
number: 2
title: "The Bar"
---

The ferryman was at the slip. Nessa kept her hand in her inside pocket and the brass rule on
the bench.

She took one breath. The board read fifteen crossed out, a Warden at the door of Tanner's Row.

The Sallows were there, and the Wardens, and a Tanner. Four years, she said. Four years.
"""

    def setUp(self):
        self.fx = NovelFixture().__enter__()
        fx = self.fx
        fx.write("bible/cast/_extras.md", self.EXTRAS)
        fx.write("bible/lexicon.md", self.LEXICON)
        fx.write("bible/society.md", self.SOCIETY)
        fx.write("state/continuity.md", self.CONTINUITY)
        fx.write("work/ch0002/beats.md", "# Ch 2\nday      2\n")
        draft = fx.write("work/ch0002/draft-r0.md", self.DRAFT)
        self.lines = precheck.run(fx.novel(), 2, draft).splitlines()

    def tearDown(self):
        self.fx.__exit__()

    def find(self, prefix):
        return [l for l in self.lines if l.startswith(prefix)]

    def test_a_death_dated_after_the_chapter_is_not_news(self):
        self.assertEqual(self.find("warn dead:"), [])

    def test_a_holder_carries_to_the_items_after_it(self):
        objects = self.find("note object:")
        self.assertEqual(len(objects), 1, objects)
        self.assertIn('"brass rule"', objects[0])      # Nessa's, with no colon of its own
        nessa = self.find("note person: Nessa Vane")[0]
        self.assertIn("the Calder tally, folded in her inside pocket · the brass rule", nessa)
        self.assertNotIn("the oar", nessa)

    def test_where_an_item_is_kept_is_not_an_object(self):
        self.assertFalse([l for l in self.lines if "inside pocket\" line" in l])

    def test_plurals_and_possessives_of_known_names_are_not_misspellings(self):
        self.assertEqual(self.find("warn name:"), [])

    def test_one_and_a_past_tense_are_not_figures(self):
        figures = " ".join(self.find("note figure:"))
        self.assertNotIn("one breath", figures)
        self.assertNotIn("fifteen crossed", figures)

    def test_a_time_word_twice_on_a_line_is_one_note(self):
        self.assertEqual(len([l for l in self.lines if '"Four years"' in l]), 1)


if __name__ == "__main__":
    unittest.main()
