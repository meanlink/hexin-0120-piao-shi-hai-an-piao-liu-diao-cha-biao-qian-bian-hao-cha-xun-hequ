from tests.base import ScenarioCase


class BusinessTests(ScenarioCase):
    def test_read_installed_business_record(self):
        response = self.call('tag-record', {'tag': 'drip69'}, role='viewer')
        self.assertEqual(response['found'], True)

    def test_reject_nonconforming_field(self):
        self.rejected(400, 'issue-tag', {'tag': None, 'coast': 'west-reef', 'material': 'polymer', 'batch': 'p-44', 'pattern': '3 yellow rings'}, role='operator', code='invalid_input')

    def test_reject_missing_reference(self):
        self.rejected(404, 'tag-record', {'tag': 'not-registered'}, role='viewer', code='missing_record')

    def test_reject_duplicate_business_key(self):
        self.rejected(409, 'issue-tag', {'tag': 'drip69', 'coast': 'west-reef', 'material': 'polymer', 'batch': 'p-44', 'pattern': '3 yellow rings'}, role='operator', code='constraint')

    def test_coast_inventory(self):
        response = self.call('coast-inventory', {'coast': 'west-reef'}, role='viewer')
        self.assertEqual(response['count'], 1)

    def test_batch_catalog(self):
        response = self.call('batch-catalog', {'batch': 'p-44'}, role='viewer')
        self.assertEqual(response['count'], 1)

    def test_visible_physical_patterns(self):
        response = self.call('visible-physical-patterns', {'coast': 'west-reef', 'mark': 'yellow'}, role='viewer')
        self.assertEqual(response['count'], 1)

    def test_tag_materials(self):
        response = self.call('tag-materials', {'coast': 'west-reef'}, role='viewer')
        self.assertEqual(response['count'], 1)

    def test_scrapped_markers(self):
        response = self.call('scrapped-markers', {'coast': 'west-reef'}, role='operator')
        self.assertEqual(response['count'], 0)

    def test_register_by_material(self):
        response = self.call('register-by-material', {'material': 'polymer'}, role='operator')
        self.assertEqual(response['count'], 1)

    def test_reject_unknown_tide_marker(self):
        self.rejected(400, 'issue-tag', {'tag': 'other', 'coast': 'west-reef', 'material': 'steel', 'batch': 'p-44', 'pattern': '3 yellow rings'}, role='operator', code='bad_marker_material')
