"""
Google Sites Automation - AI Site Planner (Stage B)
===================================================
Translates a ContentUnderstanding model into a fully validated SiteDefinition
and an associated AssetPlan (list of AssetRequests).
"""

from typing import Tuple, List
from models.site import (
    SiteDefinition,
    ThemeConfig,
    HeaderConfig,
    SectionConfig,
    PageConfig,
    FooterConfig,
)
from models.elements import (
    TextElement,
    ButtonElement,
    ImageElement,
    FormattingRule,
    TOCElement,
    SocialLinksElement,
    DividerElement,
    SpacerElement,
)
from models.enums import (
    ThemeName,
    HeaderType,
    SectionShade,
    ButtonStyle,
    AssetKind,
)
from models.assets import AssetRequest
from ai.analyzer import ContentUnderstanding


class SitePlanner:
    """
    Transforms structured content understanding into a SiteDefinition + AssetPlan.
    """

    def plan_site(self, understanding: ContentUnderstanding) -> Tuple[SiteDefinition, List[AssetRequest]]:
        """
        Generate a complete SiteDefinition and list of AssetRequests from ContentUnderstanding.
        """
        asset_requests: List[AssetRequest] = []

        # 1. Theme Configuration
        theme_name = ThemeName.VISION
        try:
            theme_name = ThemeName(understanding.recommended_theme.lower())
        except Exception:
            pass

        theme = ThemeConfig(name=theme_name, color_index=0)

        # 2. Header
        header = HeaderConfig(
            title=understanding.purpose,
            type=HeaderType.BANNER,
        )

        # 3. Home Sections
        home_sections: List[SectionConfig] = []

        # Section 1: Hero Overview
        hero_elements = [
            TOCElement(),
            TextElement(
                text=f"Overview: {understanding.purpose}. Designed specifically for {understanding.audience}.",
                formatting=[
                    FormattingRule(phrase="Overview:", bold=True, color="blue"),
                ],
            ),
        ]
        home_sections.append(SectionConfig(name="hero_overview", shade=SectionShade.STYLE_1, elements=hero_elements))

        # Section 2: Details & Content
        content_elements = [
            DividerElement(),
            TextElement(
                text="Key Focus Areas and Objectives",
                formatting=[FormattingRule(phrase="Key Focus Areas and Objectives", bold=True)],
            ),
            SpacerElement(height=30),
        ]

        # 2a. Embed Planned Graphs (Priority 2)
        for g_spec in understanding.planned_graphs:
            gid = g_spec.get("id", "math_graph")
            asset_requests.append(
                AssetRequest(
                    id=gid,
                    kind=AssetKind.GRAPH,
                    spec=g_spec,
                    purpose=g_spec.get("title", "Mathematical Graph"),
                )
            )
            content_elements.append(
                TextElement(
                    text=f"Mathematical Analysis: {g_spec.get('title', 'Function Graph')}",
                    formatting=[FormattingRule(phrase="Mathematical Analysis:", bold=True)],
                )
            )
            content_elements.append(
                ImageElement(
                    asset_id=gid,
                    alt=g_spec.get("title", "Mathematical Function Plot"),
                    caption=f"Plot of {g_spec.get('expression', 'f(x)')}",
                )
            )

        # 2b. Embed Planned Charts (Priority 2)
        for c_spec in understanding.planned_charts:
            cid = c_spec.get("id", "data_chart")
            asset_requests.append(
                AssetRequest(
                    id=cid,
                    kind=AssetKind.CHART,
                    spec=c_spec,
                    purpose=c_spec.get("title", "Data Chart"),
                )
            )
            content_elements.append(
                TextElement(
                    text=f"Data Metrics: {c_spec.get('title', 'System Performance')}",
                    formatting=[FormattingRule(phrase="Data Metrics:", bold=True)],
                )
            )
            content_elements.append(
                ImageElement(
                    asset_id=cid,
                    alt=c_spec.get("title", "Data Chart"),
                    caption="System Performance & Data Metrics",
                )
            )

        # 2c. Embed Planned Tinkercad Circuits (Priority 3)
        for circ in understanding.planned_circuits:
            asset_requests.append(
                AssetRequest(
                    id=circ.id,
                    kind=AssetKind.CIRCUIT,
                    spec=circ.model_dump(),
                    purpose=circ.title or "Tinkercad Circuit",
                )
            )
            content_elements.append(
                TextElement(
                    text=f"Tinkercad Circuit: {circ.title or 'Hardware Wiring'}",
                    formatting=[FormattingRule(phrase="Tinkercad Circuit:", bold=True, color="blue")],
                )
            )
            content_elements.append(
                ImageElement(
                    asset_id=circ.id,
                    alt=circ.title or "Tinkercad Circuit Diagram",
                    caption=f"Autodesk Tinkercad Circuit: {len(circ.components)} Components, {len(circ.connections)} Connections",
                )
            )

        home_sections.append(SectionConfig(name="details_section", shade=SectionShade.STYLE_2, elements=content_elements))

        # Section 3: Social / Footer connect
        social_elements = [
            TextElement(text="Connect & Learn More", formatting=[FormattingRule(phrase="Connect & Learn More", bold=True)]),
            SocialLinksElement(links=["https://github.com", "https://linkedin.com"]),
        ]
        home_sections.append(SectionConfig(name="connect_section", shade=SectionShade.STYLE_3, elements=social_elements))

        # 4. Pages
        pages: List[PageConfig] = []
        for page_name in understanding.suggested_pages:
            p_sections = [
                SectionConfig(
                    name=f"{page_name.lower()}_intro",
                    shade=SectionShade.STYLE_1,
                    elements=[
                        TextElement(text=f"Welcome to the {page_name} section. Explore details below.")
                    ],
                )
            ]
            pages.append(
                PageConfig(
                    name=page_name,
                    header=HeaderConfig(title=f"{page_name} - {understanding.purpose}", type=HeaderType.BANNER),
                    sections=p_sections,
                )
            )

        # 5. Footer
        footer = FooterConfig(
            text=f"© 2026 {understanding.purpose}. Built with Google Sites Automation.",
            style=SectionShade.STYLE_3,
        )

        site_def = SiteDefinition(
            site_name=understanding.purpose[:30] if len(understanding.purpose) > 30 else understanding.purpose,
            theme=theme,
            header=header,
            sections=home_sections,
            pages=pages,
            footer=footer,
        )

        return site_def, asset_requests
