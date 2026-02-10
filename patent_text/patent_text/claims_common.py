"""Common routines for patent claims code."""

__author__ = 'rkimble'

from argparse import ArgumentParser
from csv import field_size_limit
from locale import format, LC_ALL, setlocale
from re import compile as re_compile, IGNORECASE
from sys import stderr, stdout
from time import asctime

from patent_text.text_common import blank_punctuation, safe_decode, pat7to8
from patent_text.text_common import pat8to7, text_counter, strip_punctuation
from patent_text.text_common import format_number, time_stamp_message, is_number

from patent_text.text_common import standardize_whitespace

field_size_limit(64 * 1024 * 1024)


def stat_max(a, b):
    if b is None:
        if a is None:
            return 0
        else:
            return stat_max(0, a)
    return max(a, b)


class summary_row(object):
    """
    Used for compiling summary statistics.
    """

    def __init__(self, other={}):
        """
        Populates summary column attributes.
        :return: None
        """
        self.ind_ct = 0  # Independent claim count.
        self.dep_ct = 0  # Dependent claim count.
        self.ind_word_ct = 0  # Independent claims word count.
        self.dep_word_ct = 0  # Dependent claims word count.
        self.ind_word_ct_min = None  # Independent claims word count (min).
        self.dep_word_ct_min = None  # Dependent claims word count (min).
        self.ind_nltk_word_ct = 0  # Independent claims NLTK word count.
        self.dep_nltk_word_ct = 0  # Dependent claims NLTK word count.
        self.ind_nltk_word_ct_min = None  # Independent claims NLTK word count (min).
        self.dep_nltk_word_ct_min = None  # Dependent claims NLTK word count (min).
        self.ind_nltk_uniq_word_ct_min = None  # Independent claims NLTK unique word count (min).
        self.dep_nltk_uniq_word_ct_min = None  # Dependent claims NLTK unique word count (min).
        self.ind_nltk_uniq_stem_ct_min = None  # Independent claims NLTK unique stem count (min).
        self.dep_nltk_uniq_stem_ct_min = None  # Dependent claims NLTK unique stem count (min).
        self.ind_char_ct = 0  # Independent claims character count.
        self.dep_char_ct = 0  # Dependent claims character count.
        self.ind_char_ct_min = None  # Independent claims character count (min).
        self.dep_char_ct_min = None  # Dependent claims character count (min).
        self.ind_or_ct = 0  # Independent claims "or" count.
        self.dep_or_ct = 0  # Dependent claims "or" count.
        self.ind_sf_ct = 0  # Independent claims "selected from" count.
        self.dep_sf_ct = 0  # Dependent claims "selected from" count.
        self.ind_cns_ct = 0  # Independent claims "consisting" count.
        self.dep_cns_ct = 0  # Dependent claims "consisting" count.
        self.cnx_ct = 0  # Canceled claims count.
        self.first_clm_word_ct = None # Word count of first claim.
        self.first_clm_char_ct = None  # Character count of first claim.
        self.first_clm_nltk_word_ct = None # NLTK word count of first claim.
        self.first_clm_nltk_uniq_word_ct = None # NLTK unique word count of first claim.
        self.first_clm_nltk_uniq_stem_ct = None # NLTK unique stem count of first claim.
        self.other = dict(other)

    def add_claim(self, claim_row):
        """
        Adds the data from a claim row to the patent record.
        :param claim_row: Row from claims CSV file extracted from PATFT Zip
        files..
        :return: self
        """
        # This code assumes that the supplied claim text has had the claim
        # number removed and the whitespace standardized.
        try:
            claim_text = claim_row['claim_text']
        except:
            print(type(claim_row), file=stderr)
            print(claim_row, file=stderr)
            raise
        txt_ctr = text_counter(claim_text)
        claim_text = txt_ctr.txt
        claim_txt_plus = ' %s ' % (claim_text.lower(),)
        or_ct = len(claim_txt_plus.split(' or ')) - 1
        sf_ct = len(claim_txt_plus.split(' selected from ')) - 1
        cns_ct = len(claim_txt_plus.split(' consisting ')) - 1
        ind_flg = int(claim_row['ind_flg'])
        try:
            word_ct = int(claim_row['word_ct'])
        except:
            word_ct = None
        try:
            char_ct = int(claim_row['char_ct'])
        except:
            char_ct = None
        try:
            nltk_word_ct = int(claim_row['nltk_word_ct'])
        except:
            nltk_word_ct = None
        try:
            nltk_uniq_word_ct = int(claim_row['nltk_uniq_word_ct'])
        except:
            nltk_uniq_word_ct = None
        try:
            nltk_uniq_stem_ct = int(claim_row['nltk_uniq_stem_ct'])
        except:
            nltk_uniq_stem_ct = None

        cnx_flg = 0
        if 100 >= len(claim_text):
            if '(canceled)' in claim_txt_plus:
                self.cnx_ct += 1
                cnx_flg = 1
            elif '(cancelled)' in claim_txt_plus:
                self.cnx_ct += 1
                cnx_flg = 1

        if cnx_flg:
            word_ct = None
            char_ct = None
            nltk_word_ct = None
            nltk_uniq_word_ct = None
            nltk_uniq_stem_ct = None
            or_ct = None
            sf_ct = None
            cns_ct = None
        else:
            if not self.first_clm_word_ct:
                self.first_clm_word_ct = word_ct
                self.first_clm_char_ct = char_ct
                self.first_clm_nltk_word_ct = nltk_word_ct
                self.first_clm_nltk_uniq_word_ct = nltk_uniq_word_ct
                self.first_clm_nltk_uniq_stem_ct = nltk_uniq_stem_ct
            if ind_flg:
                self.ind_ct += 1
                self.ind_word_ct += stat_max(0, word_ct)
                self.ind_word_ct_min = new_min(self.ind_word_ct_min, word_ct)
                self.ind_nltk_word_ct += stat_max(0, nltk_word_ct)
                self.ind_nltk_word_ct_min = new_min(self.ind_nltk_word_ct_min, 
                    nltk_word_ct)
                self.ind_nltk_uniq_word_ct_min = new_min(
                    self.ind_nltk_uniq_word_ct_min, nltk_uniq_word_ct)
                self.ind_nltk_uniq_stem_ct_min = new_min(
                    self.ind_nltk_uniq_stem_ct_min, nltk_uniq_stem_ct)
                self.ind_char_ct += stat_max(0, char_ct)
                self.ind_char_ct_min = new_min(self.ind_char_ct_min, char_ct)
                self.ind_or_ct += stat_max(0, or_ct)
                self.ind_sf_ct += stat_max(0, sf_ct)
                self.ind_cns_ct += stat_max(0, cns_ct)
            else:
                self.dep_ct += 1
                self.dep_word_ct += stat_max(0, word_ct)
                self.dep_word_ct_min = new_min(self.dep_word_ct_min, word_ct)
                self.dep_nltk_word_ct += stat_max(0, nltk_word_ct)
                self.dep_nltk_word_ct_min = new_min(self.dep_nltk_word_ct_min, 
                    nltk_word_ct)
                self.dep_nltk_uniq_word_ct_min = new_min(
                    self.dep_nltk_uniq_word_ct_min, nltk_uniq_word_ct)
                self.dep_nltk_uniq_stem_ct_min = new_min(
                    self.dep_nltk_uniq_stem_ct_min, nltk_uniq_stem_ct)
                self.dep_char_ct += stat_max(0, char_ct)
                self.dep_char_ct_min = new_min(self.dep_char_ct_min, char_ct)
                self.dep_or_ct += stat_max(0, or_ct)
                self.dep_sf_ct += stat_max(0, sf_ct)
                self.dep_cns_ct += stat_max(0, cns_ct)

        claim_stats = dict(claim_row)
        del claim_stats['claim_text']
        claim_stats.update({
            'word_ct': word_ct,
            'char_ct': char_ct,
            'nltk_word_ct': nltk_word_ct,
            'nltk_uniq_word_ct': nltk_uniq_word_ct,
            'nltk_uniq_stem_ct': nltk_uniq_stem_ct,
            'or_ct': or_ct,
            'sf_ct': sf_ct,
            'cns_ct': cns_ct,
            'cnx_flg': cnx_flg,
        })
        return claim_stats

    def as_row(self):
        """
        Returns a dictionary of attribute input_filename/value pairs.
        :return:
        """
        row = {
            'claim_ct':self.ind_ct + self.dep_ct + self.cnx_ct,
            'ind_ct': self.ind_ct,
            'ind_word_ct': self.ind_word_ct,
            'ind_word_ct_min': self.ind_word_ct_min,
            'ind_nltk_word_ct':self.ind_nltk_word_ct,
            'ind_nltk_word_ct_min':self.ind_nltk_word_ct_min,
            'ind_nltk_uniq_word_ct_min':self.ind_nltk_uniq_word_ct_min,
            'ind_nltk_uniq_stem_ct_min':self.ind_nltk_uniq_stem_ct_min,
            'ind_char_ct': self.ind_char_ct,
            'ind_char_ct_min': self.ind_char_ct_min,
            'ind_or_ct': self.ind_or_ct,
            'ind_sf_ct': self.ind_sf_ct,
            'ind_cns_ct': self.ind_cns_ct,
            'dep_ct': self.dep_ct,
            'dep_word_ct': self.dep_word_ct,
            'dep_word_ct_min': self.dep_word_ct_min,
            'dep_nltk_word_ct':self.dep_nltk_word_ct,
            'dep_nltk_word_ct_min':self.dep_nltk_word_ct_min,
            'dep_nltk_uniq_word_ct_min':self.dep_nltk_uniq_word_ct_min,
            'dep_nltk_uniq_stem_ct_min':self.dep_nltk_uniq_stem_ct_min,
            'dep_char_ct': self.dep_char_ct,
            'dep_char_ct_min': self.dep_char_ct_min,
            'dep_or_ct': self.dep_or_ct,
            'dep_sf_ct': self.dep_sf_ct,
            'dep_cns_ct': self.dep_cns_ct,
            'cnx_ct': self.cnx_ct,
            'first_clm_word_ct':self.first_clm_word_ct,
            'first_clm_char_ct':self.first_clm_char_ct,
            'first_clm_nltk_word_ct':self.first_clm_nltk_word_ct,
            'first_clm_nltk_uniq_word_ct':self.first_clm_nltk_uniq_word_ct,
            'first_clm_nltk_uniq_stem_ct':self.first_clm_nltk_uniq_stem_ct,
        }
        row.update(self.other)
        return row


# def get_args():
#     """
#     Parses the command line arguments.
#     :return: args
#     """
#     parser = ArgumentParser(description='Extract claims from PGPubs zip files.')
#     parser.add_argument('zip_files', metavar='zipfn', type=str, nargs='+',
#                         help='a zip file input_filename')
#     parser.add_argument('-f', '--force', dest='force', action='store_true',
#                         default=False, help='force overwrite of existing output files')
#     args = parser.parse_args()
#     return args
#
#
# Regular expressions used to find claim dependencies:


_re_claims = re_compile(r'(claims?( \d+( ?- ?\d+)?,?)+(( (or|and|to|through))? \d+)?)',
                        IGNORECASE)
_re_range = re_compile(r'\d+ ?- ?\d+')
_re_range_dot = re_compile(r'\d+-\d+\.?')
_re_range2 = re_compile(r'\d+ to \d+', IGNORECASE)
_re_range3 = re_compile(r'\d+ through \d+', IGNORECASE)
_re_pct = re_compile(r' \d+(\.\d+)?(-\d+(\.\d+)?)?%')
_re_num = re_compile(r'\d+')


def get_deps(claim_text):
    """
    Computes the claim dependencies from the supplied claim text.
    :param claim_text (str): Claim text.
    :return: list of dependencies as strings.
    """
    global _re_claims, _re_range, _re_range2, _re_range3, _re_range4,  _re_num
    # print(standardize_whitespace(claim_text))
    claim_text = claim_text.lower()
    result = set()
    deps = ' '.join([x[0] for x in _re_claims.findall(standardize_whitespace(claim_text))])
    for n1_n2 in _re_range.findall(deps):
        n1, n2 = n1_n2.split('-')
        n1 = int(n1.strip())
        n2 = int(n2.strip())
        if n1 <= n2:
            result.update(range(n1, n2 + 1))
    for n1_n2 in _re_range2.findall(deps):
        n1, n2 = n1_n2.lower().split(' to ')
        n1 = int(n1)
        n2 = int(n2)
        if n1 <= n2:
            result.update(range(n1, n2 + 1))
    for n1_n2 in _re_range3.findall(deps):
        n1, n2 = n1_n2.split(' through ')
        n1 = int(n1.strip())
        n2 = int(n2.strip())
        if n1 <= n2:
            result.update(range(n1, n2 + 1))
    for n1 in _re_num.findall(deps):
        result.add(int(n1))
    return list(map(str, list(sorted(result))))


# def is_number(s):
#     """
#     Returns True if s is a string representation of a numeric value, False
#     otherwise.
#     :param s: a string.
#     :return: True or False
#     """
#     try:
#         float(s)
#         return True
#     except:
#         return False


# _punctuation = set(r'!"#$&()*+,/:;?@[\]{|}')


# def blank_punctuation(text):
#     """
#     Replaces each punctuation character in text with a space.
#     :param text: Text potentionally containing punctuation.
#     :return: Punctuation free text:
#     """
#     for punct in set(text).intersection(_punctuation):
#         text = text.replace(punct, ' ')
#     return ' '.join(text.split())


# def drop_punctuation(text):
#     """
#     Replaces each punctuation character in text with an empty string.
#     :param text: Text potentionally containing punctuation.
#     :return: Punctuation free text:
#     """
#     for punct in set(text).intersection(_punctuation):
#         text = text.replace(punct, '')
#     return ' '.join(text.split())


drop_punctuation = strip_punctuation


def new_min(old, new):
    """
    Computes the new minimum of two numbers with special handling if the old
    one is None
    :param old (int):
    :param new (int):
    :return: the new minimum value.
    """
    if old is None:
        return new
    elif new is None:
        return old
    return min(old, new)


def main():
    """Main routine."""
    print('This module is not designed to be run in a standalone fashion.',
          file=stderr)
    return


if '__main__' == __name__:
    main()
