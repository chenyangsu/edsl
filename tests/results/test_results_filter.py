import pytest

from edsl.results import Results
from edsl.results.exceptions import ResultsFilterError
from edsl.results.results_filter import ResultsFilter


def test_has_single_equals_ignores_equals_inside_string_literals():
    assert ResultsFilter.has_single_equals("x = 1") is True
    assert ResultsFilter.has_single_equals("x == 1 and y = 2") is True
    assert ResultsFilter.has_single_equals("x == 1") is False
    assert ResultsFilter.has_single_equals("x >= 1") is False
    assert ResultsFilter.has_single_equals("x <= 1") is False
    assert ResultsFilter.has_single_equals("x != 1") is False
    assert (
        ResultsFilter.has_single_equals("url == 'https://example.com?a=1&b=2'") is False
    )
    assert ResultsFilter.has_single_equals('formula == "2+2=4"') is False
    assert ResultsFilter.has_single_equals("text == 'a===b'") is False
    assert ResultsFilter.has_single_equals("'k=v' in text") is False
    assert ResultsFilter.has_single_equals("text.split(sep='=')[0] == 'k'") is False
    assert ResultsFilter.has_single_equals("text == 'a=b' and") is False


def test_results_filter_allows_equals_inside_string_literals():
    r = Results.example()
    r = r.mutate("tag = 'k=v' if how_feeling == 'Great' else 'other'")

    filtered = r.filter("tag == 'k=v'")
    assert len(filtered) == 1
    assert filtered.select("tag").to_list() == ["k=v"]

    substr_filtered = r.filter("'=' in tag")
    assert len(substr_filtered) == 1

    with pytest.raises(ResultsFilterError, match="You must use '==' instead of '='"):
        r.filter("tag = 'k=v'")
