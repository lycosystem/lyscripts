"""Shared fixtures for the compute tests."""

import numpy as np
import pytest
from lydata.utils import ModalityConfig

from lyscripts.compute.priors import compute_priors
from lyscripts.configs import (
    DiagnosisConfig,
    DistributionConfig,
    GraphConfig,
    ModelConfig,
    add_distributions,
    construct_model,
)

RNG = np.random.default_rng(42)


@pytest.fixture
def graph_config() -> GraphConfig:
    """Create simple graph."""
    return GraphConfig(
        tumor={"T": ["I", "II", "III"]},
        lnl={"I": ["II"], "II": ["III"], "III": []},
    )


@pytest.fixture
def dist_configs() -> dict[str, DistributionConfig]:
    """Provide early and late distributions."""
    return {
        "early": DistributionConfig(kind="frozen", func="binomial"),
        "late": DistributionConfig(kind="parametric", func="binomial"),
    }


@pytest.fixture
def modality_config() -> ModalityConfig:
    """Create modality config."""
    return ModalityConfig(spec=0.9, sens=0.8)


@pytest.fixture
def diagnosis_config() -> DiagnosisConfig:
    """Create a simple diagnosis config."""
    return DiagnosisConfig(
        ipsi={"D": {"I": True, "II": True, "III": False}},
        contra={"D": {"I": False, "II": True, "III": False}},
    )


@pytest.fixture
def midline_config() -> ModelConfig:
    """Midline model with one lateralised and two extended cohorts."""
    return ModelConfig(class_name="Midline", kwargs={"cohorts": [False, True, True]})


@pytest.fixture
def midline_priors(midline_config, graph_config, dist_configs) -> np.ndarray:
    """Compute midline priors for model with three cohorts."""
    model = construct_model(midline_config, graph_config)
    model = add_distributions(model, dist_configs)
    samples = RNG.uniform(size=(10, model.get_num_dims()))
    return compute_priors(
        model_config=midline_config,
        graph_config=graph_config,
        dist_configs=dist_configs,
        samples=samples,
        t_stages=["late"],
        t_stages_dist=[1.0],
    )
