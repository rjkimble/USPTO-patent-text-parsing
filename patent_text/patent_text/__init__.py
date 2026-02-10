#!/usr/bin/env python

__author__ = 'rkimble'


from patent_text import appft_claims
from patent_text import appft_file
from patent_text import appft_meta
from patent_text import appft_text_extractors
from patent_text import claims_common
from patent_text import document
from patent_text import extractor
from patent_text import inventor
from patent_text import patft_claims
from patent_text import patft_file
from patent_text import patft_meta
from patent_text import patft_text_extractors
from patent_text import text_common
#from patent_text import util


__all__ = '''
appft_claims
appft_file
appft_meta
appft_text_extractors
claims_common
document
extractor
inventor
patft_claims
patft_file
patft_meta
patft_text_extractors
text_common
util
'''.strip().split()


def main():
    # Main routine goes here.
    return


if '__main__' == __name__:
    main()
