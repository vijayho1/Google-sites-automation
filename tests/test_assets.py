"""
Tests for AssetManager and Asset Resolution
"""

import pytest
from pathlib import Path

from models.enums import AssetKind, AssetStatus
from models.assets import AssetRequest, Asset
from models.site import SiteDefinition, SectionConfig, HeaderConfig
from models.elements import ImageElement
from assets.manager import AssetManager


def test_asset_registration_and_lookup(tmp_path):
    manager = AssetManager(output_dir=tmp_path)
    asset = Asset(
        id="sample_img",
        kind=AssetKind.WEB_IMAGE,
        status=AssetStatus.READY,
        path=str(tmp_path / "sample.png"),
        metadata={"source": "test"},
    )
    manager.manifest.add_asset(asset)

    found = manager.manifest.get_asset("sample_img")
    assert found is not None
    assert found.id == "sample_img"
    assert manager.get_resolved_path("sample_img") == str(tmp_path / "sample.png")


def test_missing_asset_resolution(tmp_path):
    manager = AssetManager(output_dir=tmp_path)
    assert manager.get_resolved_path("non_existent") is None


def test_resolve_site_assets(tmp_path):
    manager = AssetManager(output_dir=tmp_path)
    # Register an asset
    test_file = tmp_path / "hero.png"
    test_file.write_text("fake_png_data")

    manager.manifest.add_asset(
        Asset(
            id="hero_asset",
            kind=AssetKind.GENERATED_IMAGE,
            status=AssetStatus.READY,
            path=str(test_file),
        )
    )

    site = SiteDefinition(
        site_name="Asset Test",
        header=HeaderConfig(title="Header", image_asset_id="hero_asset"),
        sections=[
            SectionConfig(
                name="hero",
                elements=[
                    ImageElement(asset_id="hero_asset")
                ]
            )
        ],
    )

    resolved_site, errors = manager.resolve_site_assets(site)
    assert len(errors) == 0
    assert resolved_site.header.image == str(test_file)
    assert resolved_site.sections[0].elements[0].path == str(test_file)


def test_unresolved_asset_error_reporting(tmp_path):
    manager = AssetManager(output_dir=tmp_path)
    site = SiteDefinition(
        site_name="Missing Asset Test",
        sections=[
            SectionConfig(
                name="hero",
                elements=[
                    ImageElement(asset_id="unknown_asset_id")
                ]
            )
        ],
    )

    resolved_site, errors = manager.resolve_site_assets(site)
    assert len(errors) > 0
    assert "unknown_asset_id" in errors[0]
