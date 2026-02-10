#!/usr/bin/env python


from argparse import ArgumentParser
from csv import DictWriter
from glob import glob
from gzip import GzipFile
from os import remove
from os.path import basename, isfile, splitext
from sys import stderr, stdout


from patent_text.patft_text_extractors import text_extractor
from patent_text.text_common import time_stamp_message


__author__ = 'rkimble'


def get_args():
    """
    Parses the command line arguments.
    :return: args
    """
    parser = ArgumentParser(description='Extract claims from PATFT zip files.')
    parser.add_argument('zip_files', metavar='zipfn', type=str, nargs='+',
                        help='a zip file input_filename')
    parser.add_argument('-f', '--force', dest='force', action='store_true',
                        default=False,
                        help='force overwrite of existing output files')
    args = parser.parse_args()
    return args


def main():
    """Main routine."""
    args = get_args()
    filenames = set()
    for filename in args.zip_files:
        filenames.update(glob(filename))
    filenames = list(sorted(filenames))
    for filename in filenames:
        time_stamp_message('Reading %s:' % (filename,))
        extractor = text_extractor(filename)
        if isfile(extractor.claims_filename) and not args.force:
            time_stamp_message('-- output file exists - skipping.')
            continue
        time_stamp_message('Processing %s' % (extractor.input_filename,))
        extractor.extract_claims()
        extractor.write_claims_file()
        extractor.write_abst_file()
        extractor.write_desc_file()
        extractor.write_meta_file()
        if extractor.data.err_rows:
            extractor.write_err_file()


    #     is_pftaps = False
    #     if basename(filename).lower().startswith('pg01'):
    #         print >> stderr, 'Ignoring', filename, '-- please use the corresponding pftaps file instead.'
    #         continue
    #     elif basename(filename).lower().startswith('pg'):
    #         split_into_docs = split_into_docs_pg
    #         get_pat_no_and_kind_and_date = get_pat_no_and_kind_and_date_pg
    #         get_appl_id_and_file_dt = get_appl_id_and_file_dt_pg
    #         get_claims = get_claims_pg
    #     elif basename(filename).lower().startswith('ipg'):
    #         split_into_docs = split_into_docs_ipg
    #         get_pat_no_and_kind_and_date = get_pat_no_and_kind_and_date_ipg
    #         get_appl_id_and_file_dt = get_appl_id_and_file_dt_ipg
    #         get_claims = get_claims_ipg
    #     elif basename(filename).lower().startswith('pftaps'):
    #         is_pftaps = True
    #     else:
    #         # Log some kind of error.
    #         pass
    #     for file_ptr, input_filename in get_file_ptr(filename):
    #         claims_out_fn = '%s_claims.%s' % (splitext(filename)[0], 'csv.gz')
    #         claims_err_fn = '%s_claims.%s' % (splitext(filename)[0], 'err.gz')
    #         claims_log_fn = '%s_claims.%s' % (splitext(filename)[0], 'log')
    #         meta_out_fn = '%s_meta.%s' % (splitext(filename)[0], 'csv.gz')
    #         meta_err_fn = '%s_meta.%s' % (splitext(filename)[0], 'err.gz')
    #         meta_log_fn = '%s_meta.%s' % (splitext(filename)[0], 'log')
    #         time_stamp_message('Processing %s:' % (input_filename,))
    #         if isfile(claims_out_fn) and not args.force:
    #             time_stamp_message('-- output file exists - skipping.')
    #             continue
    #         if isfile(claims_err_fn):
    #             remove(claims_err_fn)
    #         claims_out_fp = GzipFile(claims_out_fn, 'w')
    #         claims_log_fp = open(claims_log_fn, 'w')
    #         set_claims_log_fp(claims_log_fp)
    #         claims_writer = DictWriter(claims_out_fp, claim_fields)
    #         try:
    #             claims_writer.writeheader()
    #         except:
    #             claims_writer.writerow(dict(zip(claim_fields, claim_fields)))
    #         meta_out_fp = GzipFile(meta_out_fn, 'w')
    #         meta_log_fp = open(meta_log_fn, 'w')
    #         meta_writer = DictWriter(meta_out_fp, meta_fields)
    #         try:
    #             meta_writer.writeheader()
    #         except:
    #             meta_writer.writerow(dict(zip(meta_fields, meta_fields)))
    #         claim_row_template = {}
    #         meta_row_template = {'filename': basename(input_filename).split('(')[0]}
    #         err_row_template = {'filename': basename(input_filename).split('(')[0]}
    #         err_rows = []
    #         if is_pftaps:
    #             doc_idx = 0
    #             for doc_no, sections in enumerate(split_into_sections(file_ptr)):
    #                 doc_idx += 1
    #                 meta_row_template['doc_idx'] = doc_idx
    #                 pat_no = sections['pat_no']
    #                 pat_no7 = pat8to7(pat_no)
    #                 pat_no8 = pat7to8(pat_no)
    #                 kind = ''
    #                 # iss_dt = sections['iss_dt']
    #                 appl_id = sections['appl_id']
    #                 # file_dt = sections['file_dt']
    #                 for field in 'pat_no,iss_dt,appl_id,file_dt'.split(','):
    #                     meta_row_template[field] = sections[field]
    #                 meta_row_template['pat_no7'] = pat_no7
    #                 meta_row_template['pat_no8'] = pat_no8
    #                 meta_row_template['kind'] = kind
    #                 meta_writer.writerow(meta_row_template)
    #                 claim_row_template['pat_no'], claim_row_template['appl_id'] = pat_no, appl_id
    #                 claim_row_template['pat_no7'], claim_row_template['pat_no8'] = pat_no7, pat_no8
    #                 err_row_template = dict(err_row_template)
    #                 for field in ('doc_idx,pat_no,pat_no7,pat_no8,kind,iss_dt'
    #                     ',appl_id,file_dt'.split(',')):
    #                     err_row_template[field] = meta_row_template[field]
    #                 claim_ct = 0
    #                 clm_idx = 0
    #                 try:
    #                     for clm_no, clm_txt in get_claims_pftaps(sections):
    #                         clm_idx += 1
    #                         claim_row_template['claim_idx'] = clm_idx
    #                         claim_row_template['claim_id'] = ''
    #                         claim_row_template['claim_no'] = clm_no
    #                         claim_row_template['claim_txt'] = clm_txt
    #                         claim_tc = text_counter(clm_txt)
    #                         clm_chr_ct = claim_tc.chr_ct
    #                         clm_wrd_ct = claim_tc.wrd_ct
    #                         clm_nltk_wrd_ct = claim_tc.nltk_wrd_ct
    #                         clm_nltk_uniq_wrd_ct = claim_tc.nltk_uniq_wrd_ct
    #                         clm_nltk_uniq_stm_ct = claim_tc.nltk_uniq_stm_ct
    #                         clm_ind_flg = 1
    #                         clm_deps = get_deps(clm_txt)
    #                         if clm_deps:
    #                             clm_ind_flg = 0
    #                         claim_row_template['ind_flg'] = clm_ind_flg
    #                         claim_row_template['deps'] = ','.join(clm_deps)
    #                         claim_row_template['ref_ids'] = ''
    #                         claim_row_template['ref_nos'] = ''
    #                         claim_row_template['wrd_ct'] = clm_wrd_ct
    #                         claim_row_template['chr_ct'] = clm_chr_ct
    #                         claim_row_template['nltk_wrd_ct'] = clm_nltk_wrd_ct
    #                         claim_row_template['nltk_uniq_wrd_ct'] = clm_nltk_uniq_wrd_ct
    #                         claim_row_template['nltk_uniq_stm_ct'] = clm_nltk_uniq_stm_ct
    #                         claims_writer.writerow(claim_row_template)
    #                 except:
    #                     pass
    #                 if not claim_ct:
    #                     err_row_template['error'] = ('No claims found for doc %d, pat no'
    #                                         ' %s.') % (doc_idx, claim_row_template['pat_no'])
    #                     err_rows.append(err_row_template)
    #             claims_out_fp.close()
    #             if err_rows:
    #                 err_fp = GzipFile(claims_err_fn, 'w')
    #                 err_writer = DictWriter(err_fp, err_fields)
    #                 try:
    #                     err_writer.writeheader()
    #                 except:
    #                     err_writer.writerow(dict(zip(err_fields, err_fields)))
    #                 err_writer.writerows(err_rows)
    #                 err_fp.close()
    #             time_stamp_message('-- %s PFTAPS documents processed.' % (
    #                 format_number(doc_idx),))
    #             time_stamp_message('-- %s PFTAPS documents found.' % (format_number(
    #                 get_xml_ct()),))
    #             print >> claims_log_fp, '%s PFTAPS documents processed.' % (format_number(
    #                 doc_idx),)
    #             print >> claims_log_fp, '%s PFTAPS documents found.' % (format_number(
    #                 get_xml_ct()),)
    #             claims_log_fp.close()
    #         else:
    #             max_soup_no = 0
    #             for soup_no, soup in enumerate(split_into_soups(file_ptr, split_into_docs)):
    #                 meta_row_template['doc_idx'] = 1 + soup_no
    #                 max_soup_no = 1 + soup_no
    #                 pat_no, kind, iss_dt = get_pat_no_and_kind_and_date(soup)
    #                 pat_no7 = pat8to7(pat_no)
    #                 pat_no8 = pat7to8(pat_no)
    #                 appl_id, file_dt = get_appl_id_and_file_dt(soup)
    #                 # if not pat_no or not appl_id:
    #                 #     print str(soup)[:1000]
    #                 #     exit()
    #                 meta_row_template['pat_no'], meta_row_template['kind'], meta_row_template['iss_dt'] = (
    #                     pat_no, kind, iss_dt
    #                 )
    #                 meta_row_template['pat_no7'], meta_row_template['pat_no8'] = pat_no7, pat_no8
    #                 meta_row_template['appl_id'], meta_row_template['file_dt'] = appl_id, file_dt
    #                 meta_writer.writerow(meta_row_template)
    #                 claim_row_template['pat_no'], claim_row_template['appl_id'] = pat_no, appl_id
    #                 claim_row_template['pat_no7'], claim_row_template['pat_no8'] = pat_no7, pat_no8
    #                 err_row_template = dict(err_row_template)
    #                 for field in ('doc_idx,pat_no,pat_no7,pat_no8,kind,iss_dt'
    #                     ',appl_id,file_dt'.split(',')):
    #                     err_row_template[field] = meta_row_template[field]
    #                 claim_ct = 0
    #                 for (clm_idx, clm_id, clm_no, clm_ind_flg, clm_txt, clm_wrd_ct,
    #                     clm_chr_ct, clm_deps, clm_ref_ids, clm_ref_nos) in (
    #                     get_claims(soup)):
    #                     claim_ct += 1
    #                     claim_tc = text_counter(clm_txt)
    #                     clm_chr_ct = claim_tc.chr_ct
    #                     clm_wrd_ct = claim_tc.wrd_ct
    #                     clm_nltk_wrd_ct = claim_tc.nltk_wrd_ct
    #                     clm_nltk_uniq_wrd_ct = claim_tc.nltk_uniq_wrd_ct
    #                     clm_nltk_uniq_stm_ct = claim_tc.nltk_uniq_stm_ct
    #                     claim_row_template.update({
    #                         'claim_idx': clm_idx,
    #                         'claim_id': safe_encode(clm_id),
    #                         'claim_no': safe_encode(clm_no),
    #                         'ind_flg': clm_ind_flg,
    #                         'deps': safe_encode(clm_deps),
    #                         'ref_ids': safe_encode(clm_ref_ids),
    #                         'ref_nos': safe_encode(clm_ref_nos),
    #                         'wrd_ct':clm_wrd_ct,
    #                         'chr_ct':clm_chr_ct,
    #                         'nltk_wrd_ct':clm_nltk_wrd_ct,
    #                         'nltk_uniq_wrd_ct':clm_nltk_uniq_wrd_ct,
    #                         'nltk_uniq_stm_ct':clm_nltk_uniq_stm_ct,
    #                         'claim_txt': safe_encode(clm_txt),
    #                     })
    #                     claims_writer.writerow(claim_row_template)
    #                 if not claim_ct:
    #                     err_row_template['error'] = 'No claims found for doc %d, pub no %s.' % (1
    #                         + soup_no, claim_row_template['pat_no'])
    #                     err_rows.append(err_row_template)
    #             if err_rows:
    #                 err_fp = GzipFile(claims_err_fn, 'w')
    #                 err_writer = DictWriter(err_fp, err_fields)
    #                 try:
    #                     err_writer.writeheader()
    #                 except:
    #                     err_writer.writerow(dict(zip(err_fields, err_fields)))
    #                 err_writer.writerows(err_rows)
    #                 err_fp.close()
    #             claims_out_fp.close()
    #             time_stamp_message('-- %s XML documents processed.' % (
    #                 format_number(max_soup_no),))
    #             time_stamp_message('-- %s XML documents found.' % (format_number(
    #                 get_xml_ct()),))
    #             print >> claims_log_fp, '%s XML documents processed.' % (format_number(
    #                 max_soup_no),)
    #             print >> claims_log_fp, '%s XML documents found.' % (format_number(
    #                 get_xml_ct()),)
    #             claims_log_fp.close()
    # stdout.flush()
    return


if '__main__' == __name__:
    main()
