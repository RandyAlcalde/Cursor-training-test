"""Every schema field for sourced / output-bound data must appear in a manifest."""

from typing import get_args, get_origin, get_type_hints

from charter_poc.manifests.kickoff_template_v1 import (
    KICKOFF_DECK_TEMPLATE_MANIFEST_V1,
    KickoffSectionId,
)
from charter_poc.manifests.source_charter_v1 import SOURCE_CHARTER_MANIFEST_V1
from charter_poc.manifests.timeline_template_v1 import DETAILED_TIMELINE_TEMPLATE_MANIFEST_V1
from charter_poc.schema.project import GeneratedSections, SourceFacts, TimelineTemplateWriteValues


def test_source_facts_fields_match_source_manifest() -> None:
    manifest_ids = {m.field_id for m in SOURCE_CHARTER_MANIFEST_V1.mappings}
    assert set(SourceFacts.model_fields.keys()) == manifest_ids


def test_timeline_write_model_fields_match_manifest() -> None:
    manifest_ids = {m.field_id for m in DETAILED_TIMELINE_TEMPLATE_MANIFEST_V1.write_mappings}
    assert set(TimelineTemplateWriteValues.model_fields.keys()) == manifest_ids


def test_kickoff_section_ids_match_generated_sections_enum() -> None:
    manifest_ids = {s.section_id for s in KICKOFF_DECK_TEMPLATE_MANIFEST_V1.sections}
    assert manifest_ids == {e.value for e in KickoffSectionId}


def test_generated_sections_kickoff_keys_use_same_enum() -> None:
    ann = get_type_hints(GeneratedSections, include_extras=True)["kickoff_sections"]
    origin = get_origin(ann)
    assert origin is dict
    key_t, _ = get_args(ann)
    assert key_t is KickoffSectionId
