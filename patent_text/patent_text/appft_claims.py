#!/usr/bin/env python


from re import compile as re_compile
from string import whitespace
from sys import stderr


from patent_text.claims_common import get_deps, standardize_whitespace


__author__ = 'rkimble'


_re_cnx_num = re_compile(r'^\d+-\d+$')
_re_num = re_compile(r'^\d+$')
_re_cnx_id = re_compile(r'^CLM-\d+-\d+$')
_re_id = re_compile(r'^CLM-\d+$')
_re_leading = re_compile(r'^\d+(-\d+)?\.?$')
def get_nums(snum):
    snum = snum.strip()
    if _re_cnx_num.match(snum):
        smin, smax = map(int, snum.split('-'))
        return range(smin, 1 + smax)
    elif _re_num.match(snum):
        return [int(snum)]
    else:
        return [0]


def get_ids(sid):
    sid = sid.strip()
    if _re_cnx_id.match(sid):
        smin, smax = map(int, sid[4:].split('-'))
        return range(smin, 1 + smax)
    elif _re_id.match(sid):
        return [int(sid[4:])]
    else:
        return[0]


def get_clm_num_id(num):
    clm_num = '%05d' % (num,)
    clm_id = 'CLM-%05d' % (num,)
    return clm_num, clm_id


_lstrip_chars = whitespace + '0'
def get_claims_pa(soup):
    """
    Finds the claims and returns the claim index, ID, number, text, and references.
    :param soup: a BeautifulSoup instance containing the XML for a patent
    :return: a generator that returns a tuple containing the following items:
        clm_idx: claim index
        clm_id: claim ID
        clm_no: claim number
        clm_ind_flg: 0-1 flag indicating whether or not the claim is independent
        clm_txt: claim text
        clm_wrd_ct: claim word count
        clm_chr_ct: claim character count
        a comma separated list of claim dependencies
        a comma spearated list of claim reference ID's
        a comma separated list of claim reference numbers
    """
    clm_idx = 0
    for claims in soup.find_all('subdoc-claims'):
        for claim in claims.find_all('claim'):
            #clm_idx += 1
            clm_ref_ids = []
            clm_ref_nos = []
            clm_id = claim.attrs.get('id', '')
            #clm_no = claim.attrs.get('num', '')
            clm_txt = claim.text
            clm_txt = standardize_whitespace(clm_txt, remove_leading_number=True)
            if len(clm_txt) < 20 and ('canceled' in clm_txt.lower() or 'cancelled' in
                clm_txt.lower()):
                clm_cnx_flg = 1
            else:
                clm_cnx_flg = 0
            for claim_ref in claim.find_all('dependent-claim-reference'):
                clm_ref_ids.append(claim_ref.attrs.get('depends_on', '').strip())
                clm_ref_nos.append(standardize_whitespace((' ' +
                    claim_ref.text).split()[-1]))
            clm_chr_ct = len(clm_txt)
            clm_wrd_ct = len(clm_txt.split())
            clm_ind_flg = 1
            clm_deps = get_deps(clm_txt)
            if clm_deps:
                clm_ind_flg = 0
            for id in get_ids(clm_id):
                clm_idx += 1
                clm_num, clm_id = get_clm_num_id(id)
                yield (clm_idx, clm_id, clm_num, clm_ind_flg, clm_txt, clm_wrd_ct,
                       clm_chr_ct, ','.join(clm_deps), ','.join(clm_ref_ids),
                       ','.join(clm_ref_nos), clm_cnx_flg)


def get_claims_ipa(soup):
    """
    Finds the claims and returns the claim index, ID, number, text, and references.
    :param soup: a BeautifulSoup instance containing the XML for a patent
    :return: a generator that returns a tuple containing the following items:
        clm_idx: claim index
        clm_id: claim ID
        clm_no: claim number
        clm_ind_flg: 0-1 flag indicating whether or not the claim is independent
        clm_txt: claim text
        clm_wrd_ct: claim word count
        clm_chr_ct: claim character count
        a comma separated list of claim dependencies
        a comma spearated list of claim reference ID's
        a comma separated list of claim reference numbers
    """
    clm_idx = 0
    for claims in soup.find_all('claims'):
        for claim in claims.find_all('claim'):
            #clm_idx += 1
            clm_ref_ids = []
            clm_ref_nos = []
            #clm_id = claim.attrs.get('id', '')
            clm_no = claim.attrs.get('num', '')
            clm_txt = claim.text
            clm_txt = standardize_whitespace(clm_txt, remove_leading_number=True)
            if len(clm_txt) < 20 and ('canceled' in clm_txt.lower() or 'cancelled' in
                clm_txt.lower()):
                clm_cnx_flg = 1
            else:
                clm_cnx_flg = 0
            for claim_ref in claim.find_all('claim-ref'):
                clm_ref_ids.append(claim_ref.attrs.get('idref', '').strip())
                clm_ref_nos.append(standardize_whitespace(claim_ref.text))
            clm_chr_ct = len(clm_txt)
            clm_wrd_ct = len(clm_txt.split())
            clm_ind_flg = 1
            clm_deps = get_deps(clm_txt)
            if clm_deps:
                clm_ind_flg = 0
            for num in get_nums(clm_no):
                clm_idx += 1
                clm_num, clm_id = get_clm_num_id(num)
                yield (clm_idx, clm_id, clm_num, clm_ind_flg, clm_txt, clm_wrd_ct,
                       clm_chr_ct, ','.join(clm_deps), ','.join(clm_ref_ids),
                       ','.join(clm_ref_nos), clm_cnx_flg)


def main():
    """Main routine."""
    print('This module is not designed to be run in a standalone fashion.',
          file=stderr)
    return


if '__main__' == __name__:
    main()
