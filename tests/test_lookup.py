from tests.base import ScenarioCase


class BusinessTests(ScenarioCase):
    def test_reject_nonconforming_field(self):
        self.rejected(400, 'certify-lookup', {'lookup': None, 'coast': 'west-reef', 'prefix': 'drip6', 'near_x': 2, 'near_y': 3, 'day': 4, 'radius': 5}, role='admin', code='invalid_input')

    def test_reject_writer_with_insufficient_role(self):
        self.rejected(403, 'certify-lookup', {'lookup': 'lookup-9', 'coast': 'west-reef', 'prefix': 'drip6', 'near_x': 2, 'near_y': 3, 'day': 4, 'radius': 5}, role='viewer', code='forbidden')

    def test_reject_missing_reference(self):
        self.rejected(404, 'lookup-record', {'lookup': 'not-registered'}, role='viewer', code='missing_record')

    def test_lookup_log(self):
        response = self.call('lookup-log', {'coast': 'west-reef'}, role='viewer')
        self.assertEqual(response['count'], 0)

    def test_prefix_summaries(self):
        response = self.call('prefix-summaries', {'coast': 'west-reef'}, role='operator')
        self.assertEqual(response['count'], 0)

    def test_reconfirmed_regions(self):
        response = self.call('reconfirmed-regions', {}, role='viewer')
        self.assertEqual(response['count'], 0)

    def test_position_rechecks(self):
        response = self.call('position-rechecks', {'coast': 'west-reef'}, role='operator')
        self.assertEqual(response['count'], 0)

    def test_observation_receipts(self):
        response = self.call('observation-receipts', {'resolved': 'note1'}, role='admin')
        self.assertEqual(response['count'], 0)

    def test_reject_untraceable_tag(self):
        self.rejected(409, 'certify-lookup', {'lookup': 'lookup-9', 'coast': 'west-reef', 'prefix': 'x', 'near_x': 2, 'near_y': 3, 'day': 4, 'radius': 5}, role='admin', code='uncertain_drift')

    def test_exclude_out_of_order_sightings(self):
        response = self.call('file-sighting', {'sighting': 'ahead', 'tag': 'drip69', 'coast': 'west-reef', 'sequence': 3, 'day': 4, 'x': 1, 'y': 3, 'certainty': 75, 'surveyor': 'Isla'}, role='operator')

        response = self.call('locate-drift-tag', {'lookup': 'lookup-9', 'coast': 'west-reef', 'prefix': 'drip6', 'near_x': 2, 'near_y': 3, 'day': 4, 'radius': 5}, role='viewer')
        self.assertEqual(response['reason'], 'sequence_gap')
        self.assertEqual(response['through'], 1)
