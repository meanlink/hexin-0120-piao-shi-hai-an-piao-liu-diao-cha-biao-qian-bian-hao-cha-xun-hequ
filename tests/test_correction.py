from tests.base import ScenarioCase


class BusinessTests(ScenarioCase):
    def test_reject_nonconforming_field(self):
        self.rejected(400, 'adjust-sighting', {'correction': None, 'sighting': 'note1', 'old_revision': 1, 'x': 5, 'y': 3, 'reason': 'wind pushed buoy along raster'}, role='admin', code='invalid_input')

    def test_reject_writer_with_insufficient_role(self):
        self.rejected(403, 'adjust-sighting', {'correction': 'am-corr', 'sighting': 'note1', 'old_revision': 1, 'x': 5, 'y': 3, 'reason': 'wind pushed buoy along raster'}, role='viewer', code='forbidden')

    def test_reject_missing_reference(self):
        self.rejected(404, 'correction-record', {'correction': 'not-registered'}, role='viewer', code='missing_record')

    def test_correction_chain(self):
        response = self.call('correction-chain', {'sighting': 'note1'}, role='viewer')
        self.assertEqual(response['count'], 0)

    def test_corrected_tags(self):
        response = self.call('corrected-tags', {'coast': 'west-reef'}, role='operator')
        self.assertEqual(response['count'], 0)

    def test_current_corrections(self):
        response = self.call('current-corrections', {}, role='operator')
        self.assertEqual(response['count'], 0)

    def test_reverted_coast_points(self):
        response = self.call('reverted-coast-points', {'coast': 'west-reef'}, role='operator')
        self.assertEqual(response['count'], 0)

    def test_location_shifts(self):
        response = self.call('location-shifts', {'sighting': 'note1'}, role='admin')
        self.assertEqual(response['count'], 0)

    def test_reject_unchanged_coordinate(self):
        self.rejected(409, 'adjust-sighting', {'correction': 'am-corr', 'sighting': 'note1', 'old_revision': 1, 'x': 2, 'y': 3, 'reason': 'wind pushed buoy along raster'}, role='admin', code='unchanged_position')

    def test_append_reversal_increases_sighting_revision(self):
        response = self.call('adjust-sighting', {'correction': 'am-corr', 'sighting': 'note1', 'old_revision': 1, 'x': 5, 'y': 3, 'reason': 'wind pushed buoy along raster'}, role='admin')

        response = self.call('undo-adjustment', {'correction': 'am-corr'}, role='admin')
        self.assertEqual(response['state'], 'reverted')
        response = self.call('sighting-record', {'sighting': 'note1'}, role='viewer')
        self.assertEqual(response['revision'], 3)
        self.assertEqual(response['x'], 2)
