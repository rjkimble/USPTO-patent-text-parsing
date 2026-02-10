#!/usr/bin/env python
"""Module description goes here."""

from collections import defaultdict, OrderedDict
from datetime import datetime
from os.path import basename
from re import compile as re_compile
from string import whitespace
from sys import stderr

from bs4 import BeautifulSoup

from patent_text.claims_common import get_deps, standardize_whitespace
from patent_text.claims_common import summary_row
from patent_text.text_common import pat7to8, pat8to7, safe_decode, text_counter
from patent_text.text_common import PatentText
from patent_text.patft_claims import get_claims_pftaps
from patent_text.patft_meta import get_pat_no_and_kind_and_date_pg
from patent_text.patft_meta import get_appl_id_and_file_dt_pg
from patent_text.patft_meta import get_pat_no_and_kind_and_date_ipg
from patent_text.patft_meta import get_appl_id_and_file_dt_ipg
from patent_text.appft_meta import get_pub_no_and_kind_and_date_pa
from patent_text.appft_meta import get_appl_id_and_file_dt_pa
from patent_text.appft_meta import get_pub_no_and_kind_and_date_ipa
from patent_text.appft_meta import get_appl_id_and_file_dt_ipa

author = 'rkimble'


class PatentDocument(object):
    """
    Holds data for one patent.
    """

    def __init__(self):
        self.pat_no = ''
        self.pat_no7 = ''
        self.pat_no8 = ''
        self.pub_no = ''
        self.appl_id = ''
        self.file_dt = ''
        self.iss_dt = ''
        self.pub_dt = ''
        self.kind = ''
        self.title = ''
        self.source = ''
        self.claims = []
        self.abstract = PatentText('abstract', '')
        self.description = PatentText('description', '')
        self.brief_summary = PatentText('brief_summary', '')
        self.drawing_description = PatentText('drawing_descripton', '')
        self.summary = summary_row()
        self.stats = []
        self.other = {}

    def set_source(self, source):
        self.source = source

    def meta_plus(self):
        return {
            'pat_no':self.pat_no,
            'pat_no7':self.pat_no7,
            'pat_no8': self.pat_no8,
            'iss_dt':self.iss_dt,
            'pub_no': self.pub_no,
            'pub_dt': self.pub_dt,
            'kind':self.kind,
            'appl_id':self.appl_id,
            'file_dt':self.file_dt,
            'title':self.title,
            'source':self.source,
        }

    def pat_meta(self):
        return {
            'pat_no':self.pat_no,
            'pat_no7':self.pat_no7,
            'pat_no8': self.pat_no8,
            'iss_dt':self.iss_dt,
            'kind':self.kind,
            'appl_id':self.appl_id,
            'file_dt':self.file_dt,
            'title':self.title,
            'source': self.source,
        }

    def pub_meta(self):
        return {
            'pub_no': self.pub_no,
            'pub_dt': self.pub_dt,
            'kind':self.kind,
            'appl_id':self.appl_id,
            'file_dt':self.file_dt,
            'title':self.title,
            'source': self.source,
        }

    def filter_claim_deps(self):
        claims = self.claims
        # Build a set of actual claim numbers:
        claim_nos = set()
        for claim in claims:
            for attr in 'claim_idx,claim_id,claim_no':
                try:
                    claim_num = int(claim[attr])
                    claim_nos.add(claim_num)
                except:
                    pass
        # Filter claim deps:
        for claim in claims:
            deps = claim['deps'].split(',')
            valid_deps = []
            for dep in deps:
                try:
                    if int(dep) in claim_nos:
                        valid_deps.append(dep)
                except:
                    pass
            claim['deps'] = ','.join(valid_deps)
            claim['deps_ct'] = len(valid_deps)



    def compute_stats(self):
        self.stats = []
        for claim in self.claims:
            if claim:
                self.stats.append(self.summary.add_claim(claim))


class GrantDocument(PatentDocument):

    def __init__(self):
        super().__init__()
        self.meta = self.pat_meta()


class PubDocument(PatentDocument):

    def __init__(self):
        super().__init__()
        self.meta = self.pub_meta()


def main():
    """This is the main entry point when run as a program."""
    print('This module is not designed to be run in a standalone fashion.',
          file=stderr)
    return


if '__main__' == __name__:
    main()
