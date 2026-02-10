#!/usr/bin/env python
"""Module description goes here."""

__author__ = 'rkimble'


from argparse import ArgumentParser
from collections import defaultdict
from csv import DictReader, DictWriter, field_size_limit
from glob import glob
from gzip import GzipFile


from patent_text.text_common import format_number, time_stamp_message
from patent_text.text_common import pat7to8, pat8to7
from patent_text.claims_common import summary_row, get_deps


field_size_limit(64 * 1024 * 1024)


def get_args():
    """
    Parses the command line arguments.
    :return: args
    """
    parser = ArgumentParser(description='Compute PATFT claims statistics.')
    parser.add_argument('claims_fn', metavar='claims_fn', type=str,
                        help='claims file input_filename')
    parser.add_argument('stats_fn', metavar='stats_fn', type=str,
                        help='stats file input_filename')
    parser.add_argument('sums_fn', metavar='sums_fn', type=str,
                        help='summaries file input_filename')
    args = parser.parse_args()
    return args


def main():
    """Main routine."""
    args = get_args()
    in_fn = args.claims_fn
    # in_fn = 'patft_claims.csv'
    if in_fn.lower().endswith('.gz'):
        in_fp = GzipFile(in_fn, 'r')
    else:
        in_fp = open(in_fn, 'r')
    reader = DictReader(in_fp)

    time_stamp_message('Starting.')

    time_stamp_message('Writing PATFT stat records.')
    stat_fields = ('pat_no,pat_no7,pat_no8,appl_id,claim_no,ind_flg,word_ct'
        ',char_ct,or_ct,sf_ct,cns_ct,nltk_word_ct,nltk_uniq_word_ct'
        ',nltk_uniq_stem_ct').split(',')
    stat_fn = args.stats_fn
    # stat_fn = 'patft_claim_stats.csv'
    stat_fp = open(stat_fn, 'w')
    stat_writer = DictWriter(stat_fp, stat_fields, extrasaction='ignore')
    try:
        stat_writer.writeheader()
    except:
        stat_writer.writerow(dict(zip(stat_fields, stat_fields)))
    summary_rows = defaultdict(summary_row)
    claim_count = 0
    msg_count = 0
    for claim_row in reader:
        if 'pub_no' in claim_row and not 'pat_no' in claim_row:
            claim_row['pat_no'] = claim_row['pub_no']
        if not 'ind_flg' in claim_row:
            if not 'deps' in claim_row:
                claim_row['deps'] = get_deps(claim_row['claim_txt'])
            if claim_row['deps']:
                claim_row['ind_flg'] = '0'
            else:
                claim_row['ind_flg'] = '1'
        if not 'wrd_ct' in claim_row:
            claim_row['wrd_ct'] = len(claim_row['claim_txt'].split())
        if not 'chr_ct' in claim_row:
            claim_row['chr_ct'] = len(claim_row['claim_txt'])
        stat_row = dict(claim_row)
        pat_no = claim_row['pat_no']
        appl_id = claim_row['appl_id']
        stat_row.update(summary_rows[(pat_no, appl_id)].add_claim(claim_row))
        #stat_row['pat_no7'] = pat8to7(pat_no)
        #stat_row['pat_no8'] = pat7to8(pat_no)
        stat_writer.writerow(stat_row)
        claim_count += 1
        msg_count += 1
        if 1000000 <= msg_count:
            time_stamp_message('%s claims processed.' % (format_number(claim_count),))
            msg_count = 0
    if msg_count:
        time_stamp_message('%s claims processed.' % (format_number(claim_count),))

    time_stamp_message('Writing PATFT summary records.')
    fields = 'pat_no,pat_no7,pat_no8,appl_id,first_clm_word_ct'.split(',')
    fields.extend('first_clm_char_ct,first_clm_nltk_word_ct'.split(','))
    fields.extend('first_clm_nltk_uniq_word_ct'.split(','))
    fields.extend('ind_ct,ind_word_ct,ind_word_ct_min'.split(','))
    fields.extend('ind_char_ct,ind_char_ct_min'.split(','))
    fields.extend('ind_or_ct,ind_sf_ct,ind_cns_ct'.split(','))
    fields.extend('dep_ct,dep_word_ct,dep_word_ct_min'.split(','))
    fields.extend('dep_char_ct_min,dep_char_ct'.split(','))
    fields.extend('dep_or_ct,dep_sf_ct,dep_cns_ct'.split(','))
    summary_fn = args.sums_fn
    # summary_fn = 'patft_claim_summaries.csv'
    summary_fp = open(summary_fn, 'w')
    summary_writer = DictWriter(summary_fp, fields, extrasaction='ignore')
    try:
        summary_writer.writeheader()
    except:
        summary_writer.writerow(dict(zip(fields, fields)))
    row_count = 0
    msg_count = 0
    for pat_no, appl_id in sorted(summary_rows.keys()):
        row = {'pat_no':pat_no, 'appl_id':appl_id,}
        row['pat_no7'] = pat8to7(pat_no)
        row['pat_no8'] = pat7to8(pat_no)
        row.update(summary_rows[(pat_no, appl_id)].as_row())
        summary_writer.writerow(row)
        row_count += 1
        msg_count += 1
        if 100000 <= msg_count:
            time_stamp_message('%s summary data written.' % (format_number(
                row_count),))
            msg_count = 0
    if msg_count:
        time_stamp_message('%s summary data written.' % (format_number(
            row_count),))
    time_stamp_message('Finished.')
    return


if '__main__' == __name__:
    main()
