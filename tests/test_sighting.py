from tests.base import ScenarioCase


class BusinessTests(ScenarioCase):
    def test_read_installed_business_record(self):
        response = self.call('sighting-record', {'sighting': 'note1'}, role='viewer')
        self.assertEqual(response['found'], True)

    def test_reject_nonconforming_field(self):
        self.rejected(400, 'file-sighting', {'sighting': None, 'tag': 'drip69', 'coast': 'west-reef', 'sequence': 1, 'day': 4, 'x': 2, 'y': 3, 'certainty': 75, 'surveyor': 'Isla'}, role='operator', code='invalid_input')

    def test_reject_missing_reference(self):
        self.rejected(404, 'sighting-record', {'sighting': 'not-registered'}, role='viewer', code='missing_record')

    def test_reject_duplicate_business_key(self):
        self.rejected(409, 'file-sighting', {'sighting': 'note1', 'tag': 'drip69', 'coast': 'west-reef', 'sequence': 1, 'day': 4, 'x': 2, 'y': 3, 'certainty': 75, 'surveyor': 'Isla'}, role='operator', code='constraint')

    def test_surveyor_log(self):
        response = self.call('surveyor-log', {'surveyor': 'Isla'}, role='viewer')
        self.assertEqual(response['count'], 1)

    def test_coastal_sequence(self):
        response = self.call('coastal-sequence', {'coast': 'west-reef'}, role='viewer')
        self.assertEqual(response['count'], 1)

    def test_weak_sightings(self):
        response = self.call('weak-sightings', {'coast': 'west-reef', 'cutoff': 70}, role='operator')
        self.assertEqual(response['count'], 0)

    def test_survey_daily(self):
        response = self.call('survey-daily', {'coast': 'west-reef'}, role='viewer')
        self.assertEqual(response['count'], 1)

    def test_marker_timeline(self):
        response = self.call('marker-timeline', {'tag': 'drip69'}, role='viewer')
        self.assertEqual(response['count'], 1)

    def test_reject_outside_coast_raster(self):
        self.rejected(409, 'file-sighting', {'sighting': 'lost', 'tag': 'drip69', 'coast': 'west-reef', 'sequence': 1, 'day': 4, 'x': 40, 'y': 3, 'certainty': 75, 'surveyor': 'Isla'}, role='operator', code='invalid_grid')
