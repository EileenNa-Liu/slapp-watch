from datetime import date
from io import BytesIO
import unittest
from unittest.mock import patch

from watch import fetch_feed, ingest


class FeedResponse(BytesIO):
    url = "https://example.org/rss"


class FeedParsing(unittest.TestCase):
    @patch("watch.urlopen")
    def test_atom_alternate_link(self, request):
        request.return_value = FeedResponse(b"""
            <feed xmlns="http://www.w3.org/2005/Atom">
            <entry><title>New entry</title><link rel="self" href="https://example.org/atom"/>
            <link rel="alternate" href="https://example.org/story"/>
            <summary>&lt;p&gt;Case summary&lt;/p&gt;</summary></entry></feed>
        """)
        item, = fetch_feed(dict(name="Example", url=FeedResponse.url))
        self.assertEqual(item["url"], "https://example.org/story")
        self.assertEqual(item["snippet"], "Case summary")

    @patch("watch.urlopen")
    def test_rss_link(self, request):
        request.return_value = FeedResponse(b"""
            <rss version="2.0"><channel><item><title>New case</title>
            <link>https://example.org/opinion</link><description>First paragraph</description>
            </item></channel></rss>
        """)
        item, = fetch_feed(dict(name="Example", url=FeedResponse.url))
        self.assertEqual(item["url"], "https://example.org/opinion")


class AlertHistory(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 12, 18)
        self.since = date(2026, 12, 1)
        self.item = dict(title="Example decision", url="https://example.org/one",
                         source="Example court", published="2026-12-12", kind="Reasons",
                         date_of_event="", deadline="", identity="2026 ONCA 700",
                         summary="Fictional summary", who="", effect="",
                         evidence="Fictional evidence", uncertainty="")

    def test_case_citation_deduplicates_alternate_links(self):
        current, changes, skipped = ingest({"items": [self.item]}, {}, self.today, self.since, "cases")
        self.assertEqual(len(changes), 1)
        self.assertFalse(skipped)
        mirror = dict(self.item, url="https://example.org/mirror")
        _, changes, _ = ingest({"items": [mirror]}, current, self.today, self.since, "cases")
        self.assertFalse(changes)

    def test_expired_deadline_is_skipped(self):
        call = dict(self.item, kind="Call for papers", date_of_event="2027-06-10", deadline="2026-12-17")
        _, changes, skipped = ingest({"items": [call]}, {}, self.today, self.since, "events")
        self.assertFalse(changes)
        self.assertEqual(len(skipped), 1)

    def test_deadline_change_generates_update(self):
        call = dict(self.item, kind="Call for papers", deadline="2027-01-02")
        current, _, _ = ingest({"items": [call]}, {}, self.today, self.since, "events")
        revised = dict(call, deadline="2027-01-05")
        _, changes, _ = ingest({"items": [revised]}, current, self.today, self.since, "events")
        self.assertEqual(changes, [(revised, True)])

    def test_old_government_notice_is_skipped(self):
        notice = dict(self.item, kind="Assessment", published="2026-11-18")
        _, changes, skipped = ingest({"items": [notice]}, {}, self.today, self.since, "government")
        self.assertFalse(changes)
        self.assertEqual(len(skipped), 1)


if __name__ == "__main__":
    unittest.main()
