#!/usr/bin/env python
"""Unit tests for text_common."""

import pytest
import warnings

from patent_text.text_common import text_counter
from patent_text.text_common import format_number
from patent_text.text_common import is_punctuation
from patent_text.text_common import pat8to7
from patent_text.text_common import pat7to8
from patent_text.text_common import is_number


author = 'rkimble'


_pat8to7_in = '''
00123456
0123456
123456
12345
D0012345
D012345
D12345
D1234
PP001234
PP01234
PP1234
PP123
12345678
D1234567
PP123456
'''.split()
_pat8to7_out = '''
0123456
0123456
0123456
0012345
D012345
D012345
D012345
D001234
PP01234
PP01234
PP01234
PP00123
12345678
D1234567
PP123456
'''.split()
def test_pat8to7():
    assert [pat8to7(x) for x in _pat8to7_in] == _pat8to7_out
    return


_pat7to8_in = '''
00123456
0123456
123456
12345
D0012345
D012345
D12345
D1234
PP001234
PP01234
PP1234
PP123
12345678
D1234567
PP123456
'''.split()
_pat7to8_out = '''
00123456
00123456
00123456
00012345
D0012345
D0012345
D0012345
D0001234
PP001234
PP001234
PP001234
PP000123
12345678
D1234567
PP123456
'''.split()
def test_pat7to8():
    assert [pat7to8(x) for x in _pat7to8_in] == _pat7to8_out
    return


def test_is_punctuation():
    assert not is_punctuation('abc_,.')
    assert is_punctuation('_,.')
    assert not is_punctuation(b'abc_,.')
    assert is_punctuation(b'_,.')
    return


def test_text_counter():
    words = ['now',
             'is',
             'the',
             'time',
             'for',
             'all',
             'good',
             'men',
             'to',
             'come',
             'to',
             'the',
             'aid',
             'of',
             'their',
             'party']
    test_text = 'Now is the time for all good men to come to the aid of their party.'
    ctr = text_counter(test_text)
    assert ctr.txt == test_text
    assert ctr.words == words
    assert ctr.nltk_words == words
    btest_text = b'Now is the time for all good men to come to the aid of their party.'
    bctr = text_counter(btest_text)
    assert bctr.txt == test_text
    assert bctr.words == words
    assert bctr.nltk_words == words
    return


def test_is_number():
    assert is_number('1.756')
    assert not is_number('1.53a')
    assert is_number('1.3e7')
    assert is_number('1.3e-7')
    return


def test_format_number():
    assert '1,234' == format_number(1234)
    assert '13,000,000' == format_number(1.3e7)
    assert '1,234,567' == format_number(1234567)
    return


def main():
    """This is the main entry point when run as a program."""
    return


if '__main__' == __name__:
    main()
