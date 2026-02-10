#!/usr/bin/env python


from re import compile as re_compile
from string import whitespace
from sys import stderr


from patent_text.claims_common import get_deps, standardize_whitespace


__author__ = 'rkimble'


_lstrip_chars = whitespace + '0'
def get_claims_pg(soup):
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
    global _lstrip_chars
    clm_idx = 0
    for claims in soup.find_all('SDOCL'):
        for claim in claims.find_all('CLM'):
            clm_idx += 1
            clm_ref_ids = []
            clm_ref_nos = []
            clm_id = claim.attrs.get('ID', '')
            clm_no = clm_id[4:].lstrip(_lstrip_chars)
            clm_txt = claim.text
            clm_txt = standardize_whitespace(clm_txt, remove_leading_number=True)
            for claim_ref in claim.find_all('CLREF'):
                clm_ref_ids.append(claim_ref.attrs.get('ID', '').strip())
                clm_ref_nos.append(standardize_whitespace(
                    claim_ref.text))
            clm_chr_ct = len(clm_txt)
            clm_wrd_ct = len(clm_txt.split())
            clm_ind_flg = 1
            clm_deps = get_deps(clm_txt)
            if clm_deps:
                clm_ind_flg = 0
            yield (clm_idx, clm_id, clm_no, clm_ind_flg, clm_txt, clm_wrd_ct,
                clm_chr_ct, ','.join(clm_deps), ','.join(clm_ref_ids),
                ','.join(clm_ref_nos))


#-------------------------------------------------------------------------------


def get_raw_claims_pftaps(groups):
    """
    Finds the claims and returns the claim index, ID, number, text, and references.
    :param soup:
    :return:
    """
    clm_idx = 0
    claims = []
    for (group, index) in groups:
        if 'DCLM' == group:
            claims.append('NUM  1.')
            claims.extend(groups[(group, index)])
        if 'CLMS' == group:
            claims.extend(groups[(group, index)])
    claim_no = 0
    claim_txt = []

    for line in claims:
        if line.startswith('NUM  '):
            if claim_no and claim_txt:
                yield claim_no, standardize_whitespace(' '.join(claim_txt))
            try:
                claim_no = int(float(line[5:].strip().split()[0]))
            except:
                claim_no = 0
            claim_txt = []
        else:
            claim_txt.append(line[5:])

    if claim_no and claim_txt:
        yield claim_no, standardize_whitespace(' '.join(claim_txt))


def contains_added_text(claim_text):
    if not '.Iadd.' in claim_text:
        return False
    if not '.Iaddend.' in claim_text:
        return False
    if not claim_text.find('.Iadd.') < claim_text.find('.Iaddend.'):
        return False
    return True


def expand_claim(claim, no_clms):
    claim_no, claim_txt = claim
    claim_txt = replace_brackets(claim_txt)
    if not contains_added_text(claim_txt):
        # print 'Does not contain added text.'
        yield claim_no, claim_txt
        return
    if claim_no >= no_clms:
        # print 'Claim number is greater than or equal to number of claims.'
        yield claim_no, claim_txt
        return
    re_iadd_num = re_compile(r'''\.Iadd\.\s*''' + str(1 + claim_no) + r'''\.?\s+''')
    m = re_iadd_num.search(claim_txt)
    if not m:
        # print 'No match for first added claim.'
        # print claim_txt
        yield claim_no, claim_txt
        return
    yield claim_no, claim_txt[:m.start()]
    claim_txt = claim_txt[m.start():]
    for claim_no in range(1 + claim_no, 1 + no_clms):
        re_clm_no = re_compile(r'''\.Iadd\.\s*''' + str(claim_no) + r'''[ .].*?\.Iaddend\.''')
        m = re_clm_no.search(claim_txt)
        if m:
            yield claim_no, claim_txt[m.start():m.end()]


def remove_claim_no(claim_text, claim_no):
    re_clm_no = re_compile(r'^' + str(claim_no) + r'\s*\.\s*')
    m = re_clm_no.search(claim_text)
    if not m:
        return claim_text
    return claim_text[m.end():]


def get_claims_pftaps(groups):
    """
    Processes the output of get_raw_claims_pftaps to remove markers for additions.
    :param sections:
    :return:
    """
    global _DEBUG
    claims = list(get_raw_claims_pftaps(groups))

    no_clms = 0

    if ('PATN', 1) in groups:
        for line in groups[('PATN', 1)]:
            if line.startswith('NCL'):
                try:
                    no_clms = int(line[5:].trim())
                except:
                    no_clms = 0

    if no_clms > len(claims) and groups['pat_no'].startswith('RE'):
        # print 'Expanding claims.'
        # print 'no_claims:'
        # pprint(no_clms)
        # print 'claims:'
        # pprint(claims)
        # print 'len(claims):'
        # pprint(len(claims))
        # print 'claims[-1]'
        # pprint(claims[-1])
        claims[-1:] = expand_claim(claims[-1], no_clms)
        # print 'SUCCESS!!!'

    for claim_no, claim_txt in claims:
        yield claim_no, remove_claim_no(fix_claim_text(claim_txt), claim_no)


def fix_claim_text(claim_text):
    """
    Replaces the "added text" markers with whitespace.
    :param claim_text:
    :return:
    """
    return standardize_whitespace(claim_text.replace('.[.', ' ').replace(
        '.].', ' ').replace('.Iadd.', ' ').replace('.Iaddend.', ' '))


def replace_brackets(claim_text):
    """
    Replaces the .[. and .]. markers with .Iadd. and .Iaddend. markers.
    :param claim_text:
    :return:
    """
    return standardize_whitespace(claim_text.replace('.[.', '.Iadd.').replace(
        '.].', '.Iaddend.'))

#-------------------------------------------------------------------------------


def get_claims_ipg(soup):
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
            clm_idx += 1
            clm_ref_ids = []
            clm_ref_nos = []
            clm_id = claim.attrs.get('id', '')
            clm_no = claim.attrs.get('num', '')
            clm_txt = claim.text
            clm_txt = standardize_whitespace(clm_txt, remove_leading_number=True)
            for claim_ref in claim.find_all('claim-ref'):
                clm_ref_ids.append(claim_ref.attrs.get('idref', '').strip())
                clm_ref_nos.append(standardize_whitespace(claim_ref.text))
            clm_chr_ct = len(clm_txt)
            clm_wrd_ct = len(clm_txt.split())
            clm_ind_flg = 1
            clm_deps = get_deps(clm_txt)
            if clm_deps:
                clm_ind_flg = 0
            yield (clm_idx, clm_id, clm_no, clm_ind_flg, clm_txt, clm_wrd_ct,
                   clm_chr_ct, ','.join(clm_deps), ','.join(clm_ref_ids),
                   ','.join(clm_ref_nos))


def main():
    """Main routine."""
    print('This module is not designed to be run in a standalone fashion.',
          file=stderr)
    return


if '__main__' == __name__:
    main()
