import unittest
from reading_paths import GUIDES, guides_for, recommendations, render_guides


def record(n):
    return dict(id=f'{n:03d}', issue_number=n, title=f'Essay {n}', description='Public policy',
                search_text='government responsibility', topics=['government'], genre='analysis',
                original_date='2024-02-01', original_url=f'https://example.org/{n}',
                route=f'essays/{n:03d}/')


class ReadingPathsTest(unittest.TestCase):
    def test_only_complete_guides_with_eligible_essays(self):
        rows = [record(n) for n in (164,165,166)]
        self.assertFalse(guides_for(rows[:2]))
        groups = guides_for(rows)
        page = render_guides(groups, lambda x:'/'+x, lambda x:x, lambda r:'A & B')
        self.assertEqual(page.count('datetime="2024-02-01"'),3)
        self.assertEqual(page.count('A &amp; B'),3)
        for row in rows:
            self.assertIn('href="/'+row['route']+'"',page)
            self.assertIn('href="'+row['original_url']+'"',page)

    def test_unique_fragments_and_readings(self):
        self.assertEqual(len({g[0] for g in GUIDES}),len(GUIDES))
        ids = [n for g in GUIDES for n, note in g[-1] if note.strip()]
        self.assertEqual(len(set(ids)),3*len(GUIDES))

    def test_three_distinct_links_and_curated_neighbours(self):
        rows = [record(n) for n in (1,166,164,165,7,8)]
        links = recommendations(rows,guides_for(rows))
        for key, items in links.items():
            targets = [i['id'] for i in items]
            self.assertNotIn(key,targets)
            self.assertEqual(len(set(targets)),3)
        self.assertEqual({i['id'] for i in links['166'][:2]}, {'164','165'})

    def test_small_selection(self):
        self.assertEqual(recommendations([record(1)],[]),{'001':[]})
