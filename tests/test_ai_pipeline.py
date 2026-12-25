"""
Tests for AI Content Analyzer, Site Planner, and Tinkercad Pipeline
"""

import pytest
from pathlib import Path
from PIL import Image

from ai.analyzer import ContentAnalyzer
from ai.planner import SitePlanner
from validation.validator import validate_site_definition
from models.enums import AssetKind, AssetStatus
from models.circuits import TinkercadCircuitSpec, TinkercadComponent, TinkercadConnection
from models.assets import AssetRequest
from assets.providers.tinkercad import TinkercadProvider
from assets.manager import AssetManager


def test_ai_pipeline_end_to_end():
    analyzer = ContentAnalyzer()
    understanding = analyzer.analyze(
        prompt="Create a personal portfolio for an AI systems engineer",
        sources=["Resume: Alex Mercer, Distributed Systems Architect. Projects: Nexus Swarm."],
    )

    assert understanding.purpose is not None
    assert len(understanding.suggested_pages) > 0

    planner = SitePlanner()
    site_def, asset_requests = planner.plan_site(understanding)

    assert site_def.site_name is not None
    assert len(site_def.sections) >= 2
    assert len(site_def.pages) > 0

    # Verify that AI planner output passes strict validation 100%
    val_result = validate_site_definition(site_def.model_dump())
    assert val_result.valid is True
    assert len(val_result.errors) == 0


def test_ai_pipeline_with_math_graphs():
    analyzer = ContentAnalyzer()
    understanding = analyzer.analyze(
        prompt="Create a math page explaining functions: y = sin(x) and y = x^2",
    )
    assert len(understanding.planned_graphs) == 2

    planner = SitePlanner()
    site_def, asset_requests = planner.plan_site(understanding)

    graph_requests = [r for r in asset_requests if r.kind == AssetKind.GRAPH]
    assert len(graph_requests) == 2

    val_result = validate_site_definition(site_def.model_dump())
    assert val_result.valid is True


def test_ai_pipeline_with_tinkercad_circuit():
    analyzer = ContentAnalyzer()
    understanding = analyzer.analyze(
        prompt="Create a site for an IoT weather node with Arduino Uno and DHT11",
        sources=["Wiring: DHT11.VCC to Arduino.5V, DHT11.GND to Arduino.GND, DHT11.DATA to Arduino.D2"],
    )
    assert len(understanding.planned_circuits) == 1
    circ = understanding.planned_circuits[0]
    assert circ.platform == "tinkercad"
    assert len(circ.components) >= 2
    assert len(circ.connections) >= 3

    planner = SitePlanner()
    site_def, asset_requests = planner.plan_site(understanding)
    circuit_requests = [r for r in asset_requests if r.kind == AssetKind.CIRCUIT]
    assert len(circuit_requests) == 1

    val_result = validate_site_definition(site_def.model_dump())
    assert val_result.valid is True


def test_tinkercad_provider_generation(tmp_path):
    provider = TinkercadProvider()
    spec = TinkercadCircuitSpec(
        id="soil_sensor_circuit",
        title="Automated Soil & Climate Monitor",
        components=[
            TinkercadComponent(id="arduino", type="Arduino Uno R3"),
            TinkercadComponent(id="sensor", type="DHT11"),
        ],
        connections=[
            TinkercadConnection(from_pin="sensor.VCC", to_pin="arduino.5V"),
            TinkercadConnection(from_pin="sensor.GND", to_pin="arduino.GND"),
            TinkercadConnection(from_pin="sensor.DATA", to_pin="arduino.D2"),
        ],
    )
    req = AssetRequest(
        id=spec.id,
        kind=AssetKind.CIRCUIT,
        purpose=spec.title,
        spec=spec.model_dump(),
    )
    result = provider.resolve(req, tmp_path)

    assert result.status == AssetStatus.RESOLVED
    assert result.path is not None
    assert Path(result.path).exists()

    # Verify that .json spec was also exported
    json_path = tmp_path / f"{spec.id}.json"
    assert json_path.exists()
    assert result.metadata["platform"] == "tinkercad"
    assert result.metadata["components_count"] == 2
    assert result.metadata["connections_count"] == 3

    # Verify PNG image
    with Image.open(result.path) as img:
        assert img.format == "PNG"
        assert img.size[0] > 0 and img.size[1] > 0
