from tests.base import ScenarioCase


class BusinessTests(ScenarioCase):
    def test_read_installed_business_record(self):
        response = self.call('coast-record', {'coast': 'west-reef'}, role='viewer')
        self.assertEqual(response['found'], True)

    def test_reject_nonconforming_field(self):
        self.rejected(400, 'survey-coast', {'coast': None, 'sector': 'dune', 'west': -12, 'east': 15, 'low': -5, 'high': 8, 'daily_limit': 12}, role='admin', code='invalid_input')

    def test_reject_writer_with_insufficient_role(self):
        self.rejected(403, 'survey-coast', {'coast': 'west-reef', 'sector': 'dune', 'west': -12, 'east': 15, 'low': -5, 'high': 8, 'daily_limit': 12}, role='viewer', code='forbidden')

    def test_reject_missing_reference(self):
        self.rejected(404, 'coast-record', {'coast': 'not-registered'}, role='viewer', code='missing_record')

    def test_reject_duplicate_business_key(self):
        self.rejected(409, 'survey-coast', {'coast': 'west-reef', 'sector': 'dune', 'west': -12, 'east': 15, 'low': -5, 'high': 8, 'daily_limit': 12}, role='admin', code='constraint')

    def test_sector_grid(self):
        response = self.call('sector-grid', {'sector': 'dune'}, role='viewer')
        self.assertEqual(response['count'], 1)

    def test_area_roster(self):
        response = self.call('area-roster', {'sector': 'dune'}, role='viewer')
        self.assertEqual(response['count'], 1)

    def test_regional_quota(self):
        response = self.call('regional-quota', {'sector': 'dune'}, role='viewer')
        self.assertEqual(response['count'], 1)

    def test_survey_blocks(self):
        response = self.call('survey-blocks', {'sector': 'dune'}, role='operator')
        self.assertEqual(response['count'], 0)

    def test_containing_grids(self):
        response = self.call('containing-grids', {'left': 2, 'right': 2, 'down': 3, 'up': 3}, role='viewer')
        self.assertEqual(response['count'], 1)

    def test_packwide_coast(self):
        response = self.call('packwide-coast', {'width': 25}, role='operator')
        self.assertEqual(response['count'], 1)

    def test_reject_empty_coast_grid(self):
        self.rejected(400, 'survey-coast', {'coast': 'new', 'sector': 'dune', 'west': -12, 'east': -15, 'low': -5, 'high': 8, 'daily_limit': 12}, role='admin', code='invalid_extent')
