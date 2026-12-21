import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_blog as bb


def post(pid, date, section, topic=None, **kw):
    p = {"id": pid, "date": date, "date_en": date, "date_zh": date,
         "section": section, "topic": topic,
         "title_en": f"T {pid}", "title_zh": f"题 {pid}",
         "summary_en": "s", "summary_zh": "摘", "url": f"../reading/{pid}.html"}
    p.update(kw)
    return p


SAMPLE = [
    post("a", "2026-12", "teaching", "culture"),
    post("b", "2026-12-20", "support", "reading"),
    post("c", "2026-09-19", "research"),
    post("d", "2026-08-18", "research"),
    post("e", "2021", "research"),
]


class BuildTests(unittest.TestCase):
    def test_empty_sections_hidden(self):
        out = bb.build(SAMPLE)
        self.assertIn('data-section="teaching"', out)
        self.assertNotIn('data-section="kitchen"', out)
        self.assertNotIn('data-section="sharing"', out)
        self.assertIn('data-topic="culture"', out)
        self.assertNotIn('data-topic="practicum"', out)

    def test_featured_excludes_support_and_limits_three(self):
        feat = bb.featured(SAMPLE)
        self.assertEqual([p["id"] for p in feat], ["a", "c", "d"])

    def test_sorted_newest_first(self):
        self.assertEqual([p["id"] for p in bb.sort_posts(SAMPLE)], ["b", "a", "c", "d", "e"])

    def test_unknown_key_raises(self):
        with self.assertRaisesRegex(ValueError, "nosuch"):
            bb.build([post("x", "2026", "nosuch")])
        with self.assertRaisesRegex(ValueError, "badtopic"):
            bb.build([post("x", "2026", "teaching", "badtopic")])

    def test_markers_missing_raises(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "index.html"
            f.write_text("<html>no markers</html>", encoding="utf-8")
            with self.assertRaises(ValueError):
                bb.write_index(f, "X")
            self.assertEqual(f.read_text(encoding="utf-8"), "<html>no markers</html>")

    def test_idempotent(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "index.html"
            f.write_text(f"a\n{bb.START}\nold\n{bb.END}\nb", encoding="utf-8")
            frag = bb.build(SAMPLE)
            bb.write_index(f, frag)
            first = f.read_text(encoding="utf-8")
            bb.write_index(f, frag)
            self.assertEqual(first, f.read_text(encoding="utf-8"))
            self.assertTrue(first.startswith("a\n") and first.endswith("\nb"))

    def test_escapes_text(self):
        out = bb.build([post("x", "2026", "teaching", "culture", title_en='A & <b> "q"')])
        self.assertIn("A &amp; &lt;b&gt; &quot;q&quot;", out)
        self.assertNotIn("<b>", out)


class FeatureOverride(unittest.TestCase):
    def test_feature_flag_lets_support_post_into_latest(self):
        posts = [{"id": "s", "date": "2026-12-21", "section": "support", "topic": "phd-start", "feature": True},
                 {"id": "r", "date": "2026-01", "section": "research", "topic": None}]
        self.assertEqual([p["id"] for p in bb.featured(posts)], ["s", "r"])


class AlsoSections(unittest.TestCase):
    P = {"id": "a", "date": "2026-12-21", "section": "support", "topic": "phd-y1",
         "also": [{"section": "teaching", "topic": "assessment"}],
         "title_en": "T", "title_zh": "T", "summary_en": "S", "summary_zh": "S",
         "date_en": "d", "date_zh": "d", "url": "../x.html"}

    def test_also_section_adds_attribute_and_buttons(self):
        out = bb.build([self.P])
        self.assertIn('data-also="teaching:assessment"', out)
        self.assertIn('data-section="teaching" aria-pressed', out)
        self.assertIn('data-section="teaching" data-topic="assessment"', out)

    def test_unknown_also_topic_rejected(self):
        bad = dict(self.P, also=[{"section": "teaching", "topic": "nope"}])
        with self.assertRaises(ValueError):
            bb.build([bad])


if __name__ == "__main__":
    unittest.main()
