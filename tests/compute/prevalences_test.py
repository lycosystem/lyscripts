"""Test the computation of the prevalences."""

import numpy as np
import pandas as pd
import pytest
from lydata import load_datasets
from lymph.models.midline import COHORT_COL, EXT_DIST_COL

from lyscripts.compute.prevalences import compute_prevalences, observe_prevalence
from lyscripts.configs import (
    DiagnosisConfig,
    GraphConfig,
    ModelConfig,
    ScenarioConfig,
    construct_model,
)

RNG = np.random.default_rng(42)


@pytest.fixture
def scenario_config() -> ScenarioConfig:
    """Create a simple scenario config."""
    return ScenarioConfig(
        t_stages=["early"],
        diagnosis=DiagnosisConfig(
            ipsi={"max_llh": {"II": "involved", "III": False}},
            contra={"max_llh": {"II": 0}},
        ),
    )


@pytest.fixture
def data() -> pd.DataFrame:
    """Load one of the lyDATA datasets."""
    data = next(load_datasets(year=2021, institution="usz"))
    return data.ly.enhance()


def test_observe_prevalence(
    data: pd.DataFrame,
    scenario_config: ScenarioConfig,
) -> None:
    """Ensure that observing the prevalence works."""
    portion = observe_prevalence(
        data=data,
        scenario_config=scenario_config,
    )

    assert portion.match == 66
    assert portion.total == 150


BINS = [-np.inf, 0, np.inf]


@pytest.fixture
def cohort_data() -> pd.DataFrame:
    """Four patients: lateral, extended, missing distance, exactly on the bin edge."""
    columns = pd.MultiIndex.from_tuples(
        [
            ("tumor", "core", "t_stage"),
            ("tumor", "core", "extension"),
            EXT_DIST_COL,
            ("CT", "contra", "II"),
        ],
    )
    return pd.DataFrame(
        [
            [3, False, -5.0, True],
            [3, True, 4.0, False],
            [1, False, np.nan, True],
            [2, False, 0.0, False],
        ],
        columns=columns,
    )


def make_scenario(cohort: int) -> ScenarioConfig:
    """Scenario over all T-stages, asking for contralateral CT involvement in II."""
    return ScenarioConfig(
        t_stages=["early", "late"],
        cohort=cohort,
        diagnosis=DiagnosisConfig(contra={"CT": {"II": True}}),
    )


@pytest.mark.parametrize(
    ("cohort", "match", "total"),
    [(0, 1, 2), (1, 0, 1)],
)
def test_observe_prevalence_cohort(cohort_data, cohort, match, total) -> None:
    """Patients are binned into cohorts, and those without a distance are left out."""
    portion = observe_prevalence(
        data=cohort_data,
        scenario_config=make_scenario(cohort),
        cohort_bins=BINS,
    )
    assert (portion.match, portion.total) == (match, total)


@pytest.mark.parametrize(
    ("bins", "expected"),
    [
        (None, [1, np.nan, 0, np.nan]),
        (BINS, [1, 1, 0, 0]),
    ],
)
def test_cohort_column_takes_precedence(cohort_data, bins, expected) -> None:
    """A given cohort column wins over binning; binning only fills its gaps."""
    cohort_data[COHORT_COL] = [1.0, np.nan, 0.0, np.nan]

    observe_prevalence(
        data=cohort_data,
        scenario_config=make_scenario(cohort=0),
        cohort_bins=bins,
    )
    np.testing.assert_array_equal(cohort_data[COHORT_COL], expected)


@pytest.fixture()
def midline_model_config() -> ModelConfig:
    """Create midline model config."""
    return ModelConfig(class_name="Midline", kwargs={"cohorts": [False, True]})


@pytest.fixture
def midline_graph_config() -> GraphConfig:
    """Create simple graph."""
    return GraphConfig(
        tumor={"T": ["II"]},
        lnl={"II": []},
    )


@pytest.mark.parametrize("bins", [BINS, [-5, 0, 10]])
def test_cohort_matches_lymph_routing(
    cohort_data,
    midline_model_config,
    midline_graph_config,
    bins,
) -> None:
    """Test that cohorts match model routing."""
    observed = cohort_data.copy()
    observe_prevalence(
        data=observed,
        scenario_config=make_scenario(cohort=0),
        cohort_bins=bins,
    )

    model = construct_model(midline_model_config, midline_graph_config)
    route = model._route_patients(cohort_data, bins)
    routed = route.str.removeprefix("cohort").astype(float)
    has_dist = cohort_data[EXT_DIST_COL].notna()
    np.testing.assert_array_equal(
        observed.loc[has_dist, COHORT_COL],
        routed[has_dist],
    )


def test_cohort_without_bins_or_column(cohort_data) -> None:
    """Without bins and without a cohort column, no cohort can be assigned."""
    with pytest.raises(ValueError, match="must define cohort_bins"):
        observe_prevalence(
            data=cohort_data,
            scenario_config=make_scenario(cohort=0),
            cohort_bins=None,
        )


def test_cohort_bins_without_distance_raises(cohort_data) -> None:
    """Bins are useless if the distance column is missing."""
    data = cohort_data.drop(columns=[EXT_DIST_COL])
    with pytest.raises(ValueError, match="is missing"):
        observe_prevalence(
            data=data,
            scenario_config=make_scenario(cohort=0),
            cohort_bins=BINS,
        )


def test_compute_prevalences_cohort(
    midline_config,
    graph_config,
    dist_configs,
    modality_config,
    diagnosis_config,
    midline_priors,
) -> None:
    """Prevalences differ between cohorts, and cohort 0 equals ``midext=False``."""

    def prevalences(**kwargs):
        return compute_prevalences(
            model_config=midline_config,
            graph_config=graph_config,
            dist_configs=dist_configs,
            modality_configs={"D": modality_config},
            priors=midline_priors,
            diagnosis=diagnosis_config.model_dump(),
            **kwargs,
        )

    cohort0, cohort1, cohort2 = (prevalences(cohort=c) for c in range(3))
    np.testing.assert_allclose(cohort0, prevalences(midext=False))
    assert not np.allclose(cohort1, cohort2)

    with pytest.raises(ValueError, match="Inconsistent"):
        prevalences(cohort=0, midext=True)

    for values in (cohort0, cohort1, cohort2):
        assert np.all((values >= 0) & (values <= 1))
