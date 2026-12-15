"""Test the configs module."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml
from lydata.utils import ModalityConfig
from lymph.models.midline import EXT_DIST_COL
from pydantic import ValidationError

from lyscripts.configs import (
    DataConfig,
    DistributionConfig,
    GraphConfig,
    ModelConfig,
    add_distributions,
    add_modalities,
    construct_model,
    modalityconfig_from_model,
)


@pytest.fixture
def yaml_config_dict() -> dict:
    """Load the YAML params file."""
    with open("tests/test_params_v1.yaml") as file:
        return yaml.safe_load(file)


@pytest.fixture
def external_model_config() -> ModelConfig:
    return ModelConfig(external_file=Path("tests/_dummy_model.py"))


@pytest.fixture
def model_config() -> ModelConfig:
    return ModelConfig(
        class_name="Bilateral",
        constructor="trinary",
        named_params=["spread", "TtoII_spread", "late_p"],
    )


@pytest.fixture
def graph_config() -> GraphConfig:
    return GraphConfig(
        tumor={"T": ["II", "III"]},
        lnl={"II": ["III"], "III": []},
    )


@pytest.fixture
def distribution_configs() -> dict[str, DistributionConfig]:
    return {
        "early": DistributionConfig(kind="frozen", params={"p": 0.3}),
        "late": DistributionConfig(kind="parametric", params={"p": 0.7}),
    }


def test_model_from_external(
    external_model_config: ModelConfig,
    graph_config: GraphConfig,
):
    """Check if loading model from external file works."""
    model = construct_model(external_model_config, graph_config)
    assert model.was_externally_loaded


def test_no_model_from_external() -> None:
    """Ensure a `ValidationError` is raised when no model is provided."""
    with pytest.raises(ValidationError):
        ModelConfig(external_file=Path("tests/_dummy_no_model.py"))


def test_model_from_no_file() -> None:
    """Ensure a `ValidationError` is raised when the file does not exist."""
    with pytest.raises(ValidationError):
        ModelConfig(external_file=Path("tests/_no_file.py"))


def test_model_from_config(
    model_config: ModelConfig,
    graph_config: GraphConfig,
    distribution_configs: dict[str, DistributionConfig],
):
    """Check that loading the model works correctly. Especially the named params."""
    model = construct_model(
        model_config=model_config,
        graph_config=graph_config,
    )
    model = add_distributions(
        model=model,
        configs=distribution_configs,
    )
    assert model.ipsi.get_distribution(t_stage="late") == model.contra.get_distribution(
        t_stage="late",
    )
    assert model.get_num_dims() == len(model_config.named_params)


def test_config_recovery(yaml_config_dict: dict) -> None:
    """Ensure the round trip config -> mode -> config works."""
    model = construct_model(
        model_config=ModelConfig(**yaml_config_dict["model"]),
        graph_config=GraphConfig(**yaml_config_dict["graph"]),
    )
    model = add_modalities(
        model=model,
        modalities={
            name: ModalityConfig(**config)
            for name, config in yaml_config_dict["modalities"].items()
        },
    )

    recovered_config = {}
    recovered_config["model"] = ModelConfig.from_model(model).model_dump(
        exclude_none=True,
    )
    recovered_config["graph"] = GraphConfig.from_model(model).model_dump()
    recovered_config["modalities"] = {
        name: modalityconfig_from_model(model, name).model_dump()
        for name in model.get_all_modalities()
    }

    yaml_config_dict.pop("distributions")
    yaml_config_dict.pop("version")
    assert recovered_config == yaml_config_dict


@pytest.mark.parametrize(
    "midline_kwargs",
    [
        {},
        {"cohorts": [False, True, True]},
        {"cohorts": [False, False, True]},
        {"use_mixing": False},
    ],
)
def test_midline_config_recovery(
    graph_config: GraphConfig,
    midline_kwargs: dict,
) -> None:
    """Recovering a Midline config.

    Check that it keeps cohorts and mixing, and rebuilds the model.
    """
    original_config = ModelConfig(class_name="Midline", kwargs=midline_kwargs)
    model = construct_model(original_config, graph_config)

    with pytest.warns(UserWarning, match="Not all kwargs"):
        recovered_config = ModelConfig.from_model(model)
    recovered_graph = GraphConfig.from_model(model)

    for key, value in midline_kwargs.items():
        assert recovered_config.kwargs[key] == value
    if "cohorts" not in midline_kwargs:
        assert "cohorts" not in recovered_config.kwargs

    rebuilt = construct_model(recovered_config, recovered_graph)
    assert list(rebuilt.get_params()) == list(model.get_params())


@pytest.fixture
def cohort_csv(tmp_path: Path) -> Path:
    """Write four patients with extension distances to a CSV file."""
    data = pd.DataFrame(
        {
            ("tumor", "core", "t_stage"): [1, 3, 2, 4],
            ("tumor", "core", "extension"): [False, True, True, False],
            EXT_DIST_COL: [-4.0, 2.0, 8.0, np.nan],
            ("CT", "ipsi", "II"): [True, True, False, True],
            ("CT", "ipsi", "III"): [False, True, False, False],
            ("CT", "contra", "II"): [False, True, True, False],
            ("CT", "contra", "III"): [False, False, True, False],
        },
    )
    path = tmp_path / "data.csv"
    data.to_csv(path, index=False)
    return path


COHORT_BINS = [-np.inf, 0.0, 5.0, np.inf]


@pytest.mark.parametrize("cohort_bins", [None, COHORT_BINS])
def test_data_config_passes_cohort_bins(cohort_csv: Path, cohort_bins) -> None:
    """``cohort_bins`` is only passed on when set (``Bilateral`` doesn't accept it)."""
    kwargs = DataConfig(source=cohort_csv, cohort_bins=cohort_bins).get_load_kwargs()

    if cohort_bins is None:
        assert "cohort_bins" not in kwargs
    else:
        assert kwargs["cohort_bins"] == cohort_bins


def test_cohort_bins_route_patients(
    cohort_csv: Path,
    graph_config: GraphConfig,
) -> None:
    """Data loaded via ``DataConfig`` ends up in the cohort its distance bins to."""
    model = construct_model(
        ModelConfig(class_name="Midline", kwargs={"cohorts": [False, True, True]}),
        graph_config,
    )
    model = add_modalities(model, {"CT": ModalityConfig(spec=0.9, sens=0.8)})
    kwargs = DataConfig(source=cohort_csv, cohort_bins=COHORT_BINS).get_load_kwargs()

    model.load_patient_data(**kwargs)

    # `_loaded` maps each child model to the row numbers of its patients
    loaded = {name: list(rows) for name, (_, rows) in model._loaded.items()}
    assert loaded["cohort0"] == [0, 3]
    assert loaded["cohort1"] == [1]
    assert loaded["cohort2"] == [2]
