#!/usr/bin/env python
"""Common text methods and classes."""


from locale import format_string, LC_ALL, setlocale
from re import compile as re_compile
from sys import maxunicode, stderr, stdout
from time import asctime
from unicodedata import category

from nltk import word_tokenize
from nltk.stem import PorterStemmer


__author__ = 'rkimble'


setlocale(LC_ALL, '')


class text_counter(object):
    """
    Class that takes a text string and counts various aspects, such as
    characters and words.
    """
    
    def __init__(self, text):
        """
        Initialize the class variables using the supplied text.
        :param text (basestr): a string containing the text to be counted.
        """
        if bytes == type(text):
            self.txt = safe_decode(text)
        else:
            self.txt = text
        self.txt = replace_bad_chars(self.txt)
        self.chr_ct = len(text)
        self.words = [strip_punctuation(word) for word in text.lower().split()]
        self.wrd_ct = len(self.words)
        self.nltk_processed = False
        self.__nltk_words = None
        self.__nltk_wrd_ct = None
        self.__nltk_uniq_wrd_ct = None
        self.__nltk_uniq_stm_ct = None
        
    def process_nltk(self):
        """
        Using NLTK methods, computes various counts of various aspects of the
        supplied text.
        :return: None
        """
        if self.nltk_processed:
            # Only process the text once.
            return
        tokens = word_tokenize(self.txt.lower())
        # Remove punctuation:
        words = [strip_punctuation(token) for token in tokens if
                 strip_punctuation(token)]
        self.nltk_words = words
        self.nltk_wrd_ct = len(words)
        uniq_words = set(words)
        self.nltk_uniq_wrd_ct = len(uniq_words)
        # Stem:
        uniq_stems = set([stem_word(word) for word in uniq_words])
        self.nltk_uniq_stm_ct = len(uniq_stems)
        self.nltk_processed = True

    @property
    def nltk_words(self):
        """
        Returns the NLTK word count.
        :return:
        """
        self.process_nltk()
        return self.__nltk_words

    @nltk_words.setter
    def nltk_words(self, words):
        """
        Sets the NLTK word list.
        :param words (list): the list of words.
        :return: None
        """
        self.__nltk_words = words

    @property
    def nltk_wrd_ct(self):
        """
        Returns the NLTK word count.
        :return:
        """
        self.process_nltk()
        return self.__nltk_wrd_ct

    @nltk_wrd_ct.setter
    def nltk_wrd_ct(self, ct):
        """
        Sets the NLTK word count.
        :param ct (int): the count.
        :return: None
        """
        self.__nltk_wrd_ct = ct

    @property
    def nltk_uniq_wrd_ct(self):
        """
        Returns the NLTK unique word count.
        :return:
        """
        self.process_nltk()
        return self.__nltk_uniq_wrd_ct
    
    @nltk_uniq_wrd_ct.setter
    def nltk_uniq_wrd_ct(self, ct):
        """
        Sets the NLTK unique word count.
        :param ct (int): the count.
        :return: None
        """
        self.__nltk_uniq_wrd_ct = ct
    
    @property
    def nltk_uniq_stm_ct(self):
        """
        Returns the NLTK unique stem count.
        :return:
        """
        self.process_nltk()
        return self.__nltk_uniq_stm_ct

    @nltk_uniq_stm_ct.setter
    def nltk_uniq_stm_ct(self, ct):
        """
        Sets the NLTK unique stem count.
        :param ct (int): the count.
        :return:
        """
        self.__nltk_uniq_stm_ct = ct
    

class PatentText(dict):
    """
    Holds information for one patent text object (e.g. description, abstract)
    and calculates various metrics.
    """

    def __init__(self, name, text, other={}):
        super().__init__()
        if not text.strip():
            self.clear()
            return
        text_ctr = text_counter(standardize_whitespace(text))
        self.update({
            name:text_ctr.txt,
            'char_ct':text_ctr.chr_ct,
            'word_ct':text_ctr.wrd_ct,
            'nltk_word_ct':text_ctr.nltk_wrd_ct,
            'nltk_uniq_word_ct':text_ctr.nltk_uniq_wrd_ct,
            'nltk_uniq_stem_ct':text_ctr.nltk_uniq_stm_ct,
        })
        self.update(other)


_stemmer = PorterStemmer()
# Lookup table for already stemmed words:
_stemmed_words = {}
def stem_word(token):
    """
    Uses the Porter Stemmer to stem the given token.
    :param token:
    :return:
    """
    global _stemmer
    global _stemmed_words
    if token in _stemmed_words:
        return _stemmed_words[token]
    stem = _stemmer.stem(token)
    # Remember the stem for future use:
    _stemmed_words[token] = stem
    return stem


# Characters that should not end up in the output:
_bad_char_codes = [0] + list(range(55296, 57344))
_bad_char_tbl = dict([(code, '?') for code in _bad_char_codes])
def replace_bad_chars(s):
    return s.translate(_bad_char_tbl)


# Find all the unicode punctuation characters:
_punctuation_codes = [code for code in range(1 + maxunicode) if category(
    chr(code)).startswith('P')]
_punctuation = set([chr(code) for code in _punctuation_codes])
def is_punctuation(s):
    """
    Returns a flag indicating whether or not the supplied character is a
    punctuation character.
    :param s:
    :return (bool): Flag indicating whether or not the supplied character is
    punctuation.
    """
    for ch in safe_decode(s):
        if not ch in _punctuation:
            return False
    return True


# def strip_ascii_punctuation(s):
#     return s.translate(None, _ascii_punctuation_string)


def standardize_whitespace(s, remove_leading_number=False):
    """
    Returns a string equivalent to the input with all whitespace sequences
    replaced by a single space. Also removes leading claim number if present.
    :param s: the input string
    :return: the output string
    """
    tokens = s.split()
    if remove_leading_number and tokens and is_number(tokens[0]):
        tokens = tokens[1:]
    return ' '.join(tokens)


_tbl = dict.fromkeys(_punctuation_codes)
def strip_punctuation(u):
    u = safe_decode(u)
    return u.translate(_tbl)

_tbl2 = dict([(code, ' ') for code in _punctuation_codes])
def blank_punctuation(u):
    u = safe_decode(u)
    return u.translate(_tbl2)


# def safe_encode(unicode_str):
#     """
#     Encodes input unicode string into ASCII, replacing bad characters with
#     a question mark (?).
#     """
#     if bytes == type(unicode_str):
#         return unicode_str
#     #normalized = normalize('NFKD', unicode_str)
#     normalized = unidecode(unicode_str)
#     ascii = normalized.encode('utf-8', 'ignore')
#     return ascii


def safe_decode(bytes_str):
    """
    Decodes input ASCII string into unicode, replacing bad characters with
    a question mark (?).
    """
    if str == type(bytes_str):
        return bytes_str
    try:
        unicode_str = bytes_str.decode('utf-8', 'replace')
        return unicode_str
    except:
        unicode_buffer = []
        for ch in bytes_str:
            try:
                unicode_buffer.append(str(ch).decode('utf-8', 'replace'))
            except:
                unicode_buffer.append('?')
        return replace_bad_chars(''.join(unicode_buffer))


_re8to7 = re_compile('([^0-9]+)')
def pat8to7(patno8):
    """
    Computes the 7 digit version of an 8 digit patent number.
    :param patno8 (str): A string containing the 8 digit patent number.
    :return: A string containing the 7 digit version.
    """
    # Lengthen it to 8 characters:
    patno8 = pat7to8(patno8)
    # Now shorten it to 7, if possible:
    alpha, num = _re8to7.split('X' + patno8, maxsplit=1)[-2:]
    if 8 <= len(patno8) and num.startswith('0'):
        return patno8.replace('0', '', 1)[:7]
    return patno8


def pat2min(patno):
    """
    Computes the minimum digit version of a patent number.
    :param patno (str): A string containing the patent number.
    :return: A string containing the minimum digit version.
    """
    # Lengthen it to 8 characters:
    patno8 = pat7to8(patno)
    # Now shorten it to as much as possible:
    alpha, num = _re8to7.split('X' + patno8, maxsplit=1)[-2:]
    return (alpha + num.lstrip('0'))[1:]


_re7to8 = re_compile('([^0-9]+)')
def pat7to8(patno7):
    """
    Computes the 8 digit version of a 7 digit patent number.
    :param patno7 (str): A string containing the 7 digit patent number.
    :return: A string containing the 8 digit version.
    """
    if 7 >= len(patno7):
        return pat7to8('0'.join(_re7to8.split('X' + patno7, maxsplit=1))[2:10])
    return patno7


def pat2docdb(patno, kind):
    """
    Computes the DOCDB document number from the supplied patent number and kind code.
    :param patno (str): A string containing the patent number.
    :param kind (str): A string containing the kind code.
    :return: A string containing the DOCDB number with an 8 digit patent number.
    """
    return 'US-' + pat7to8(patno) + '-' + kind


def pat2docdbmin(patno, kind):
    """
    Computes the DOCDB document number from the supplied patent number and kind code.
    :param patno (str): A string containing the patent number.
    :param kind (str): A string containing the kind code.
    :return: A string containing the DOCDB number with a min length patent number.
    """
    return 'US-' + pat2min(patno) + '-' + kind


def is_number(s):
    """
    Returns True if s is a string representation of a numeric value, False
    otherwise.
    :param s: a string.
    :return: True or False
    """
    try:
        float(s)
        return True
    except:
        return False


def format_number(n):
    """
    Formats n with commas.
    :param n (int): the number to be formatted.
    :return: a formatted string representing the number.
    """
    return format_string('%d', n, grouping=True)


def time_stamp_message(msg, out=stdout):
    """
    Prints a time stamped message. Intended to be used to display progress
    reports to stdout.
    :param msg (str): a message to be printed.
    :param out (file): a file pointer to which the time stamped message is to be
    written.
    :return: None.
    """
    """Prints a timestamped message."""
    print(asctime() + ': ' + msg, file=out)
    out.flush()


def main():
    """Main routine."""
    print('This module is not designed to be run in a standalone fashion.',
          file=stderr)
    return


if '__main__' == __name__:
    main()

