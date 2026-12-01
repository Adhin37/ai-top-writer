"""tools/brief.py - the writer's brief, chosen by code from the approved beat sheet."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from novel_fixture import NovelFixture  # noqa: E402
import brief  # noqa: E402

SHEET = """# Ch 2 — "The Bar"
event    Nessa rows the Harrow boy's skiff out past the bar at the boathouse slip
learns   the bar (world.md § The bar): Tam says it at the slip
voices   Nessa → cast/nessa.md · Quell → bible/_voices.md · the net mender → cast/net-mender.md ·
         Tam → _extras.md

## Scene 1 — the boathouse slip
Nessa and Tam at the slip; the old mender watches. The mender's wife is named, not seen
(cast/mender-wife.md).
"""

WORLD = """# World

## Places

### The bar
A sand bar across the harbour mouth, dry at the lowest ebb.

### The boathouse slip
Where the skiffs go down to the water.

### The lighthouse
Not in this chapter.

### Other
Everything else.

## The central rule
The sea gives back what it takes, a tide later.
"""

PROFILE = """---
name: "%s"
role: %s
first_appears: 1
---
# %s

wants     %s
"""

CH1 = """The tally was chalked on the boathouse door.

* * *

A short scene.

* * *

The last scene. Quell's lamp was lit when she came back, and it was the only light on the quay
that night, and she watched it a long while before she went in.
"""


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class BriefTest(unittest.TestCase):
    def setUp(self):
        self.fx = NovelFixture().__enter__()
        fx = self.fx
        fx.write("work/ch0002/beats.md", SHEET)
        fx.write("bible/world.md", WORLD)
        fx.write("bible/premise.md", "# Premise\n\nThe sea gives back.\n")
        fx.write("bible/cast/nessa.md", PROFILE % ("Nessa Vane", "protagonist", "Nessa", "x"))
        fx.write("bible/cast/quell.md", PROFILE % ("Harbourmaster Quell", "antagonist", "Quell",
                                                   "the tally kept"))
        fx.write("bible/cast/net-mender.md", PROFILE % ("the net mender", "minor", "Mender", "y"))
        fx.write("bible/cast/mender-wife.md", PROFILE % ("the mender's wife", "minor", "Wife", "z"))
        fx.write("bible/cast/rope-man.md", PROFILE % ("the rope man", "minor", "Rope", "w"))
        fx.chapter(1, body=CH1, title="The Tally")
        fx.state(blocks=(1,))

    def tearDown(self):
        self.fx.__exit__()

    def build(self, n=2):
        path, line = brief.build(self.fx.root, n)
        return read(path), line

    def parts(self, text):
        return [l[len('<part from="'):-2] for l in text.splitlines() if l.startswith("<part from=")]

    def test_holds_the_sheet_the_novel_and_the_speakers_in_order(self):
        text, line = self.build()
        parts = self.parts(text)
        self.assertEqual(parts[:4], ["work/ch0002/beats.md", "novel.md", "bible/premise.md",
                                     "bible/lexicon.md"])
        self.assertIn("bible/cast/_voices.md, the rows of this chapter's speakers", parts)
        # a path on the voices line, and a speaker named by the proper noun of `name`
        self.assertIn("bible/cast/nessa.md", parts)
        self.assertIn("bible/cast/quell.md", parts)
        self.assertIn("bible/cast/net-mender.md", parts)
        self.assertTrue(any(p.startswith("bible/cast/_extras.md") for p in parts), parts)
        self.assertIn("files 4", line)
        self.assertTrue(line.split(":")[0].endswith("k") or line.split(":")[0].isdigit())

    def test_a_profile_named_off_the_voices_line_is_left_to_grep(self):
        parts = self.parts(self.build()[0])
        self.assertNotIn("bible/cast/mender-wife.md", parts)      # named in a scene, not a speaker
        self.assertNotIn("bible/cast/rope-man.md", parts)         # 'man' alone is not his name

    def test_voice_rows_are_only_the_speakers(self):
        text = self.build()[0]
        rows = text.split('<part from="bible/cast/_voices.md')[1].split("</part>")[0]
        self.assertIn("| Nessa Vane |", rows)
        self.assertIn("| Harbourmaster Quell |", rows)
        self.assertIn("| character |", rows)                       # the header stays

    def test_sections_named_or_matched_by_heading_and_not_the_rest(self):
        text = self.build()[0]
        parts = self.parts(text)
        self.assertIn("bible/world.md lines 5-6", parts)           # § The bar, named
        self.assertIn("bible/world.md lines 8-9", parts)           # 'boathouse slip' is used
        self.assertNotIn("The lighthouse", text)
        self.assertNotIn("Everything else.", text)                 # '### Other' never matches
        self.assertNotIn("The sea gives back what it takes", text) # '## The central rule' unused

    def test_a_section_over_the_cap_is_listed_not_copied(self):
        self.fx.write("bible/world.md", WORLD.replace(
            "Where the skiffs go down to the water.",
            "Where the skiffs go down.\n" * (brief.SECTION_MAX // 20)))
        text = self.build()[0]
        self.assertIn("too long to copy here", text)
        self.assertIn("bible/world.md § The boathouse slip", text)
        self.assertNotIn("Where the skiffs go down.\nWhere", text)

    def test_from_chapter_2_the_last_block_and_the_final_scene(self):
        text = self.build()[0]
        parts = self.parts(text)
        self.assertTrue(any(p.startswith("state/continuity.md lines 3-") for p in parts), parts)
        self.assertIn("Quell's lamp is lit when she comes back", text)
        scene = next(p for p in parts if p.startswith("chapters/0001-"))
        self.assertIn("how chapter 1 ends", scene)
        self.assertIn("The last scene.", text)
        self.assertNotIn("chalked on the boathouse door", text)    # earlier scenes stay out

    def test_a_short_final_scene_brings_the_one_before(self):
        self.fx.chapter(1, body=CH1.replace(
            "The last scene. Quell's lamp was lit when she came back, and it was the only light "
            "on the quay\nthat night, and she watched it a long while before she went in.",
            "Dark."), title="The Tally")
        text = self.build()[0]
        self.assertIn("A short scene.", text)
        self.assertNotIn("chalked on the boathouse door", text)

    def test_a_long_history_keeps_its_newest_entries_and_the_chapters_the_sheet_names(self):
        entries = "".join("ch %d      day %d: Nessa entry %d\n          goes on %d\n"
                          % (c, c, c, c) for c in range(1, 9))
        self.fx.write("bible/cast/nessa.md", PROFILE % ("Nessa Vane", "protagonist", "Nessa", "x")
                      + "wants     the tally\n" + entries + "voice     _voices.md row\n")
        self.fx.write("work/ch0002/beats.md", SHEET + "\nAs in ch 3, the bar.\n")
        text, line = self.build()
        nessa = text.split('<part from="bible/cast/nessa.md')[1].split("</part>")[0]
        self.assertTrue(nessa.startswith(", its older history by line range"), nessa[:80])
        for kept in ("wants     the tally", "Nessa entry 3", "Nessa entry 7", "goes on 8",
                     "voice     _voices.md row"):
            self.assertIn(kept, nessa)
        for cut in ("Nessa entry 1", "Nessa entry 2", "Nessa entry 4", "Nessa entry 6"):
            self.assertNotIn(cut, nessa)
        self.assertRegex(nessa, r"\[lines \d+-\d+: older history \(ch 1-2\), left out")
        self.assertRegex(nessa, r"\[lines \d+-\d+: older history \(ch 4-6\), left out")
        self.assertIn("5 history entries by line range", line)

    def test_a_short_history_stays_whole(self):
        entries = "".join("ch %d      Nessa entry %d\n" % (c, c) for c in range(1, 4))
        self.fx.write("bible/cast/nessa.md", PROFILE % ("Nessa Vane", "protagonist", "Nessa", "x")
                      + entries)
        text = self.build()[0]
        self.assertIn("Nessa entry 1", text)
        self.assertIn('<part from="bible/cast/nessa.md">', text)

    def test_the_roster_keeps_the_walk_ons_the_sheet_names(self):
        self.fx.write("bible/cast/_extras.md", """# Walk-ons

Tam Orrin — boathouse lad — ch 1 — alive
  quick hands
the dock boatman — the quay — ch 1 — alive
  ferries the tally
the lamp woman — the lighthouse — ch 1 — alive
  never seen here
""")
        self.fx.write("work/ch0002/beats.md", SHEET + "\nThe boatman waits at the slip.\n")
        text = self.build()[0]
        roster = text.split('<part from="bible/cast/_extras.md')[1].split("</part>")[0]
        self.assertIn("quick hands", roster)                       # Tam, by name
        self.assertIn("ferries the tally", roster)                 # 'the boatman'
        self.assertNotIn("never seen here", roster)
        self.assertIn("[1 other walk-ons, left out of the brief; Grep for one: the lamp woman]",
                      roster)

    def test_chapter_1_has_no_state(self):
        self.fx.write("work/ch0001/beats.md", SHEET)
        text, line = self.build(1)
        self.assertNotIn("continuity.md", text)
        self.assertNotIn("final scene", line)

    def test_no_beat_sheet_stops(self):
        with self.assertRaises(ValueError):
            brief.build(self.fx.root, 3)


if __name__ == "__main__":
    unittest.main()
