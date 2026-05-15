from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Final, Tuple

from charter_poc.manifests.types import MANIFEST_SPEC_VERSION, validate_posix_relative_path

MANIFEST_VERSION: Final[str] = "1.0.0"


class KickoffSectionId(StrEnum):
    TITLE_SLIDE = "title_slide"
    AGENDA_SLIDE = "agenda_slide"
    PROJECT_OVERVIEW_SLIDE = "project_overview_slide"
    HIGH_LEVEL_SCHEDULE_SLIDE = "high_level_schedule_slide"
    BUDGET_OVERVIEW_SLIDE = "budget_overview_slide"
    KEY_RISKS_SLIDE = "key_risks_slide"
    PROJECT_ORGANIZATION_SLIDE = "project_organization_slide"
    PROJECT_CADENCES_SLIDE = "project_cadences_slide"
    KEY_NEXT_STEPS_SLIDE = "key_next_steps_slide"
    CLOSING_SLIDE = "closing_slide"


@dataclass(frozen=True)
class KickoffSlideSpec:
    slide_number: int
    section_id: KickoffSectionId
    display_name: str


_KICKOFF_SLIDES: Tuple[KickoffSlideSpec, ...] = (
    KickoffSlideSpec(1, KickoffSectionId.TITLE_SLIDE, "Title slide"),
    KickoffSlideSpec(2, KickoffSectionId.AGENDA_SLIDE, "Agenda slide"),
    KickoffSlideSpec(3, KickoffSectionId.PROJECT_OVERVIEW_SLIDE, "Project overview slide"),
    KickoffSlideSpec(4, KickoffSectionId.HIGH_LEVEL_SCHEDULE_SLIDE, "High level schedule slide"),
    KickoffSlideSpec(5, KickoffSectionId.BUDGET_OVERVIEW_SLIDE, "Budget overview slide"),
    KickoffSlideSpec(6, KickoffSectionId.KEY_RISKS_SLIDE, "Key risks slide"),
    KickoffSlideSpec(7, KickoffSectionId.PROJECT_ORGANIZATION_SLIDE, "Project organization slide"),
    KickoffSlideSpec(8, KickoffSectionId.PROJECT_CADENCES_SLIDE, "Project cadences slide"),
    KickoffSlideSpec(9, KickoffSectionId.KEY_NEXT_STEPS_SLIDE, "Key next steps slide"),
    KickoffSlideSpec(10, KickoffSectionId.CLOSING_SLIDE, "Closing slide"),
)


@dataclass(frozen=True)
class KickoffDeckTemplateManifestV1:
    """Kickoff deck template — slide section contract (F-01).

    Placeholder / shape bindings per slide are deferred until export (F-10).
    """

    manifest_spec_version: str
    manifest_version: str
    template_role: str
    fixture_template_path: str
    sections: Tuple[KickoffSlideSpec, ...]


KICKOFF_DECK_TEMPLATE_MANIFEST_V1 = KickoffDeckTemplateManifestV1(
    manifest_spec_version=MANIFEST_SPEC_VERSION,
    manifest_version=MANIFEST_VERSION,
    template_role="kickoff_deck",
    fixture_template_path=validate_posix_relative_path("fixtures/output/kickoff_deck_template.pptx"),
    sections=_KICKOFF_SLIDES,
)
