import pytest

from utils.string_utils import to_title_case


@pytest.mark.parametrize(
    ("sentence", "expected"),
    [
        ("hello world", "Hello World"),
        ("openai gpt-4", "Openai Gpt-4"),
        ("this is a title", "This Is A Title"),
        ("THE QUICK BROWN FOX", "The Quick Brown Fox"),
        ("JUMPs ovER a LAZy dog", "Jumps Over A Lazy Dog"),
        ("typescript is great", "Typescript Is Great"),
        ("the answer is 42", "The Answer Is 42"),
        ("to be or not to be", "To Be Or Not To Be"),
        ("that is the question", "That Is The Question"),
        ("", ""),
    ],
)
def test_to_title_case_examples(sentence, expected):
    assert to_title_case(sentence) == expected


@pytest.mark.parametrize(
    ("sentence", "expected"),
    [
        ("  hello   world  ", "  Hello   World  "),
        ("42 answer", "42 Answer"),
    ],
)
def test_to_title_case_preserves_space_separated_shape(sentence, expected):
    assert to_title_case(sentence) == expected
