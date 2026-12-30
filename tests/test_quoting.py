import sys
import warnings

import pytest

import graphviz
from graphviz import quoting


@pytest.mark.parametrize(
    'char', ['G', 'E', 'T', 'H', 'L', 'l'])
def test_deprecated_escape(recwarn, char):
    warnings.simplefilter('always')

    escape = eval(rf'"\{char}"')

    assert len(recwarn) == 1
    w = recwarn.pop(DeprecationWarning if sys.version_info < (3, 12)
                    else SyntaxWarning)
    assert 'invalid escape sequence' in str(w.message)

    assert escape == f'\\{char}'
    assert quoting.quote(escape) == f'"\\{char}"'


@pytest.mark.parametrize(
    'identifier, expected',
    [('"spam"', r'"\"spam\""'),
     ('node', '"node"'),
     ('EDGE', '"EDGE"'),
     ('Graph', '"Graph"'),
     ('\\G \\N \\E \\T \\H \\L', '"\\G \\N \\E \\T \\H \\L"'),
     ('\\n \\l \\r', '"\\n \\l \\r"'),
     ('\r\n', '"\r\n"'),
     ('\\\\n', r'"\\n"'),
     ('\u0665.\u0660', '"\u0665.\u0660"'),
     ('\\"spam', r'"\"spam"'),
     ('\\\\"spam', r'"\\\"spam"'),
     ('\\\\\\"spam', r'"\\\"spam"'),
     ('\\\\\\\\"spam', r'"\\\\\"spam"')])
def test_quote(identifier, expected):
    assert quoting.quote(identifier) == expected


@pytest.mark.parametrize(
    'attributes, expected',
    [([('spam', 'eggs')], ' [spam=eggs]'),
     ({'spam': 'eggs'}, ' [spam=eggs]')])
def test_attr_list(attributes, expected):
    assert quoting.attr_list(attributes=attributes) == expected


@pytest.mark.parametrize(
    'string, expected, expected_quoted',
    [('spam', 'spam', 'spam'),
     ('<>-*-<>', '<>-*-<>', '"<>-*-<>"')])
def test_nohtml(string, expected, expected_quoted):
    result = graphviz.nohtml(string)
    assert isinstance(result, str)
    assert isinstance(result, quoting.NoHtml)
    assert result == expected

    quoted = quoting.quote(result)
    assert isinstance(quoted, str)
    assert quoted == expected_quoted


@pytest.mark.parametrize(
    'identifier, expected',
    [('spam', 'spam'),
     ('spam:eggs', 'spam:eggs'),
     ('spam:eggs:s', 'spam:eggs:s'),
     ('spam spam:eggs eggs', '"spam spam":"eggs eggs"'),
     # Literal colons: these cannot be split into node[:port[:compass]],
     # so the whole identifier is quoted as a single node name.
     ('::', '"::"'),
     ('a::b', '"a::b"'),
     ("'B::C'", '''"'B::C'"'''),
     ('a:b:c:d', '"a:b:c:d"'),
     ('a:', '"a:"'),
     (':b', '":b"'),
     # Already-quoted parts keep their colons literal.
     ('"a:b"', '"a:b"'),
     ('"a:b":c', '"a:b":c'),
     ('a:"b:c"', 'a:"b:c"'),
     # An escaped quote does not end the quoted part.
     (r'"a\"b:c"', r'"a\"b:c"'),
     # An unterminated quote is not a quoted part, so it is quoted.
     ('"a:b', r'"\"a:b"'),
     # HTML-like identifiers are a single node name.
     ('<a:b>', '<a:b>')])
def test_quote_edge(identifier, expected):
    assert quoting.quote_edge(identifier) == expected


def test_edge_to_node_name_with_literal_colons():
    dot = graphviz.Digraph()
    dot.node('A')
    dot.node('::')
    dot.edge('A', '::')
    assert 'A -> "::"' in dot.source
