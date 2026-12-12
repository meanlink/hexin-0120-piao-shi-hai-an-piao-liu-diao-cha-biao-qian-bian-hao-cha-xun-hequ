"""业务命令和角色边界。"""
from domain import coast, tag, sighting, correction, lookup

OPERATIONS = {
    'survey-coast': (coast.survey_coast, ('admin',)),
    'coast-record': (coast.coast_record, ('viewer', 'operator', 'admin')),
    'sector-grid': (coast.sector_grid, ('viewer', 'operator', 'admin')),
    'area-roster': (coast.area_roster, ('viewer', 'operator', 'admin')),
    'regional-quota': (coast.regional_quota, ('viewer', 'operator', 'admin')),
    'survey-blocks': (coast.survey_blocks, ('operator', 'admin')),
    'containing-grids': (coast.containing_grids, ('viewer', 'operator', 'admin')),
    'packwide-coast': (coast.packwide_coast, ('operator', 'admin')),
    'suspend-survey': (coast.suspend_survey, ('admin',)),
    'issue-tag': (tag.issue_tag, ('operator', 'admin')),
    'tag-record': (tag.tag_record, ('viewer', 'operator', 'admin')),
    'coast-inventory': (tag.coast_inventory, ('viewer', 'operator', 'admin')),
    'batch-catalog': (tag.batch_catalog, ('viewer', 'operator', 'admin')),
    'visible-physical-patterns': (tag.visible_physical_patterns, ('viewer', 'operator', 'admin')),
    'tag-materials': (tag.tag_materials, ('viewer', 'operator', 'admin')),
    'scrapped-markers': (tag.scrapped_markers, ('operator', 'admin')),
    'register-by-material': (tag.register_by_material, ('operator', 'admin')),
    'scrap-tag': (tag.scrap_tag, ('admin',)),
    'file-sighting': (sighting.file_sighting, ('operator', 'admin')),
    'sighting-record': (sighting.sighting_record, ('viewer', 'operator', 'admin')),
    'surveyor-log': (sighting.surveyor_log, ('viewer', 'operator', 'admin')),
    'coastal-sequence': (sighting.coastal_sequence, ('viewer', 'operator', 'admin')),
    'weak-sightings': (sighting.weak_sightings, ('operator', 'admin')),
    'survey-daily': (sighting.survey_daily, ('viewer', 'operator', 'admin')),
    'marker-timeline': (sighting.marker_timeline, ('viewer', 'operator', 'admin')),
    'coastal-frontier': (sighting.coastal_frontier, ('operator', 'admin')),
    'adjust-sighting': (correction.adjust_sighting, ('admin',)),
    'correction-record': (correction.correction_record, ('viewer', 'operator', 'admin')),
    'correction-chain': (correction.correction_chain, ('viewer', 'operator', 'admin')),
    'corrected-tags': (correction.corrected_tags, ('operator', 'admin')),
    'current-corrections': (correction.current_corrections, ('operator', 'admin')),
    'reverted-coast-points': (correction.reverted_coast_points, ('operator', 'admin')),
    'location-shifts': (correction.location_shifts, ('admin',)),
    'undo-adjustment': (correction.undo_adjustment, ('admin',)),
    'certify-lookup': (lookup.certify_lookup, ('admin',)),
    'lookup-record': (lookup.lookup_record, ('viewer', 'operator', 'admin')),
    'lookup-log': (lookup.lookup_log, ('viewer', 'operator', 'admin')),
    'prefix-summaries': (lookup.prefix_summaries, ('operator', 'admin')),
    'reconfirmed-regions': (lookup.reconfirmed_regions, ('viewer', 'operator', 'admin')),
    'position-rechecks': (lookup.position_rechecks, ('operator', 'admin')),
    'observation-receipts': (lookup.observation_receipts, ('admin',)),
    'locate-drift-tag': (lookup.locate_drift_tag, ('viewer', 'operator', 'admin')),
}

# Business decisions must be recomputed against current revisions and controls.
NO_REPLAY = frozenset(OPERATIONS)


def worker_once(conn):
    lookup.expire(conn)
