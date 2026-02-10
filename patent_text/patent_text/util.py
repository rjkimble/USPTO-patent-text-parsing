#!/usr/bin/env python
"""Module description goes here."""


from _collections import defaultdict
from csv import DictReader
from gzip import open as gzopen
from os.path import isfile, join

from patent_text.extractor import FileExtractorFactory
from patent_text.text_common import pat7to8


author = 'rjkimble'


# Configurable items:
_grants_meta_path = '/repository/patent_text/grants_meta.csv.gz'
_pgpubs_meta_path = '/repository/patent_text/pgpubs_meta.csv.gz'
_appft_dir = '/repository/programming/downloads/appft'
_patft_dir = '/repository/programming/downloads/patft'


def read_grants_meta():
    """
    Reads grants_meta.csv.gz into memory.
    :return: grants_meta -- a list of rows
    """
    if not isfile(_grants_meta_path):
        raise ValueError('Grants metadata file not found at', _grants_meta_path)

    with gzopen(_grants_meta_path, 'rt', encoding='utf-8', errors='replace') as gmpfp:
        grants_meta = list(DictReader(gmpfp))

    return grants_meta


_grants_meta = read_grants_meta()
_grants_meta_by_pat_no = defaultdict(list)
_grants_meta_by_appl_id = defaultdict(list)
for row in _grants_meta:
    _grants_meta_by_pat_no[row['pat_no8']].append(row)
    _grants_meta_by_appl_id[row['appl_id']].append(row)


def read_pgpubs_meta():
    """
    Reads grants_meta.csv.gz into memory.
    :return: grants_meta -- a list of rows
    """
    if not isfile(_pgpubs_meta_path):
        raise ValueError('PGPubs metadata file not found at', _pgpubs_meta_path)

    with gzopen(_pgpubs_meta_path, 'rt', encoding='utf-8', errors='replace') as pmpfp:
        pgpubs_meta = list(DictReader(pmpfp))

    return pgpubs_meta


_pgpubs_meta = read_pgpubs_meta()
_pgpubs_meta_by_pub_no = defaultdict(list)
_pgpubs_meta_by_appl_id = defaultdict(list)
for row in _pgpubs_meta:
    _pgpubs_meta_by_pub_no[row['pub_no']].append(row)
    _pgpubs_meta_by_appl_id[row['appl_id']].append(row)


_pub_nos = set(_pgpubs_meta_by_pub_no)
_pat_nos = set(_grants_meta_by_pat_no)
_appl_ids = set(_pgpubs_meta_by_appl_id)
_appl_ids.update(_grants_meta_by_appl_id)


def get_appl_paths(appl_id):
    paths = []
    for row in _grants_meta_by_appl_id.get(appl_id, []):
        paths.append(('grant', join(_appft_dir, row['source']), row['source_idx']))
    for row in _pgpubs_meta_by_appl_id.get(appl_id, []):
        paths.append(('pgpub', join(_patft_dir, row['source']), row['source_idx']))
    return paths


def get_grant_paths(pat_no):
    paths = []
    for row in _grants_meta_by_pat_no.get(pat7to8(pat_no), []):
        paths.append(('grant', join(_patft_dir, row['source']), row['source_idx']))
    return paths


def get_pgpub_paths(pub_no):
    paths = []
    for row in _pgpubs_meta_by_pub_no.get(pub_no, []):
        paths.append(('pgpub', join(_appft_dir, row['source']), row['source_idx']))
    return paths


def main():
    """This is the main entry point when run as a program."""
    return


if '__main__' == __name__:
    main()
