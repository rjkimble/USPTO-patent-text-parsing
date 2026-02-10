#!/usr/bin/env python
"""Module description goes here."""

from sys import stderr

author = 'rkimble'


class PatentClaims(list):
    """
    Holds patent claims data for one patent and calculates various metrics.
    """

class PatentClaim(object):
    """
    Holds information for one patent claim and calculates various metrics
    """

    def __init__(self, clm_idx, clm_id, clm_no, clm_txt, clm_ind_flg):
        self.claim_idx = clm_idx
        self.claim_id = clm_id
        self.claim_no = clm_no
        self.claim_txt = clm_txt
        self.ind_flg = clm_ind_flg
        self.claim_chr_ct = None
        self.claim_wrd_ct = None
        self.claim_ind_flg = None


def main():
    """This is the main entry point when run as a program."""
    print('This module is not designed to be run in a standalone fashion.',
          file=stderr)
    return


if '__main__' == __name__:
    main()
