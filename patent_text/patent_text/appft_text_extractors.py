#!/usr/bin/env python

from argparse import ArgumentParser
from csv import DictWriter
from glob import glob
from gzip import GzipFile
from os import remove
from os.path import basename, isfile, splitext
from sys import stderr, stdout


from patent_text.claims_common import standardize_whitespace
from patent_text.claims_common import get_deps
from patent_text.claims_common import text_counter

# from patent_text.patft_claims import get_claims_pftaps
# from patent_text.patft_claims import get_claims_pg
# from patent_text.patft_claims import get_claims_ipg
# from patent_text.patft_file import get_claims_log_fp
# from patent_text.patft_file import get_file_ptr
# from patent_text.patft_file import get_first_file_ptr
# from patent_text.patft_file import get_xml_ct
# from patent_text.patft_file import set_claims_log_fp
# from patent_text.patft_file import split_into_sections
# from patent_text.patft_file import split_into_docs_pg
# from patent_text.patft_file import split_into_docs_ipg
# from patent_text.patft_file import split_into_soups
# from patent_text.patft_meta import get_pat_no_and_kind_and_date_pg
# from patent_text.patft_meta import get_appl_id_and_file_dt_pg
# from patent_text.patft_meta import get_pat_no_and_kind_and_date_ipg
# from patent_text.patft_meta import get_appl_id_and_file_dt_ipg

from patent_text.appft_file import get_file_ptr
from patent_text.appft_file import set_claims_log_fp
from patent_text.appft_claims import get_claims_pa
from patent_text.appft_file import split_into_docs_pa
from patent_text.appft_meta import get_pub_no_and_kind_and_date_pa
from patent_text.appft_meta import get_appl_id_and_file_dt_pa
from patent_text.appft_claims import get_claims_ipa
from patent_text.appft_file import split_into_docs_ipa
from patent_text.appft_file import split_into_soups
from patent_text.appft_meta import get_pub_no_and_kind_and_date_ipa
from patent_text.appft_meta import get_appl_id_and_file_dt_ipa
from patent_text.text_common import format_number
from patent_text.text_common import pat7to8, pat8to7
from patent_text.text_common import safe_decode
from patent_text.text_common import text_counter
from patent_text.text_common import time_stamp_message


__author__ = 'rkimble'


class text_data(object):

    def __init__(self):
        self.claim_fields = ('pub_no,appl_id,claim_idx,claim_id'
                             ',claim_no,ind_flg,deps,ref_ids,ref_nos,wrd_ct'
                             ',chr_ct,nltk_wrd_ct,nltk_uniq_wrd_ct'
                             ',nltk_uniq_stm_ct,claim_txt,cnx_flg').split(',')
        self.claim_row_template = dict([(attr, None) for attr in
                                        self.claim_fields])
        self.claim_rows = []
        self.abst_fields = ('filename,doc_idx,pub_no,kind'
                            ',pub_dt,appl_id,file_dt,wrd_ct,chr_ct,nltk_wrd_ct'
                            ',nltk_uniq_wrd_ct,nltk_uniq_stm_ct,abst_txt'
                            ).split(',')
        self.abst_row_template = dict([(attr, None) for attr in
                                       self.abst_fields])
        self.abst_rows = []
        self.desc_fields = ('filename,doc_idx,pub_no,kind'
                            ',pub_dt,appl_id,file_dt,wrd_ct,chr_ct,nltk_wrd_ct'
                            ',nltk_uniq_wrd_ct,nltk_uniq_stm_ct,desc_txt'
                            ).split(',')
        self.desc_row_template = dict([(attr, None) for attr in
                                       self.desc_fields])
        self.desc_rows = []
        self.meta_fields = ('filename,doc_idx,pub_no,kind'
                            ',pub_dt,appl_id,file_dt').split(',')
        self.meta_row_template = dict([(attr, None) for attr in
                                       self.meta_fields])
        self.meta_rows = []
        self.err_fields = ('filename,doc_idx,pub_no,kind,pub_dt'
                           ',appl_id,file_dt,error'.split(','))
        self.err_row_template = dict([(attr, None) for attr in
                                      self.err_fields])
        self.err_rows = []

    # def reset_row(self, r):
    #     r.update(r.fromkeys(r))
    #
    # def reset_rows(self):
    #     for row in (self.claim_row_template, self.abst_row_template,
    #                 self.desc_row_template, self.meta_row_template,
    #                 self.err_row_template):
    #         self.reset_row(row)

    def extend(self, more_data):
        self.claim_rows.extend(more_data.claim_rows)
        self.abst_rows.extend(more_data.abst_rows)
        self.desc_rows.extend(more_data.desc_rows)
        self.meta_rows.extend(more_data.meta_rows)
        self.err_rows.extend(more_data.err_rows)


class text_extractor(object):

    def __init__(self, filename):
        self.data = text_data()
        bn = basename(filename).lower()
        #self.wrapper = ipa_text_wrapper(filename, self.data)
        if bn.startswith('pa'):
            self.wrapper = pa_text_wrapper(filename, self.data)
        elif bn.startswith('ipa'):
            self.wrapper = ipa_text_wrapper(filename, self.data)
        else:
            raise ValueError('File %s is an unknown APPFT filename.' % (
                filename,))
        self.input_filename = filename
        self.claims_filename = splitext(filename)[0] + '_claims.csv.gz'
        self.claims_log_filename = splitext(filename)[0] + '_claims.log.gz'
        set_claims_log_fp(GzipFile(self.claims_log_filename, 'w'))
        self.abst_filename = splitext(filename)[0] + '_abst.csv.gz'
        self.desc_filename = splitext(filename)[0] + '_desc.csv.gz'
        self.meta_filename = splitext(filename)[0] + '_meta.csv.gz'
        self.err_filename = splitext(filename)[0] + '_err.csv.gz'

    def extract_claims(self):
        # self.data = text_data()
        self.wrapper.extract_claims(self.data)

    def write_claims_file(self, claims_filename=None):
        if not claims_filename:
            claims_filename = self.claims_filename
        if claims_filename.lower().endswith('.gz'):
            claimsfp = GzipFile(claims_filename, 'w')
        else:
            claimsfp = open(claims_filename, 'w')
        writer = DictWriter(claimsfp, self.data.claim_fields)
        writer.writeheader()
        writer.writerows(self.data.claim_rows)
        claimsfp.close()

    def write_abst_file(self, abst_filename=None):
        if not abst_filename:
            abst_filename = self.abst_filename
        if abst_filename.lower().endswith('.gz'):
            abstfp = GzipFile(abst_filename, 'w')
        else:
            abstfp = open(abst_filename, 'w')
        writer = DictWriter(abstfp, self.data.abst_fields)
        writer.writeheader()
        writer.writerows(self.data.abst_rows)
        abstfp.close()

    def write_desc_file(self, desc_filename=None):
        if not desc_filename:
            desc_filename = self.desc_filename
        if desc_filename.lower().endswith('.gz'):
            descfp = GzipFile(desc_filename, 'w')
        else:
            descfp = open(desc_filename, 'w')
        writer = DictWriter(descfp, self.data.desc_fields)
        writer.writeheader()
        writer.writerows(self.data.desc_rows)
        descfp.close()

    def write_err_file(self, err_filename=None):
        if not err_filename:
            err_filename = self.err_filename
        if err_filename.lower().endswith('.gz'):
            errfp = GzipFile(err_filename, 'w')
        else:
            errfp = open(err_filename, 'w')
        writer = DictWriter(errfp, self.data.err_fields)
        writer.writeheader()
        writer.writerows(self.data.err_rows)
        errfp.close()

    def write_meta_file(self, meta_filename=None):
        if not meta_filename:
            meta_filename = self.meta_filename
        if meta_filename.lower().endswith('.gz'):
            metafp = GzipFile(meta_filename, 'w')
        else:
            metafp = open(meta_filename, 'w')
        writer = DictWriter(metafp, self.data.meta_fields)
        writer.writeheader()
        writer.writerows(self.data.meta_rows)
        metafp.close()


class text_wrapper(object):

    def __init__(self, filename, data):
        self.doc_type = None
        self.filename = filename
        self.data = data
        self.file_type = None
        if  basename(filename).lower().startswith('pa'):
            self.file_type = 'pa'
        elif basename(filename).lower().startswith('ipa'):
            self.file_type = 'ipa'
        else:
            raise ValueError('File %s is an unknown APPFT filename.' % (
                filename,))


class pa_ipa_text_wrapper(text_wrapper):

    def __init__(self, filename, data):
        super(pa_ipa_text_wrapper, self).__init__(filename, data)
        self.doc_type = None

    def extract_claims(self, text_rows):
        # self.reset_rows()
        for file_ptr, name in get_file_ptr(self.filename):
            doc_idx = 0
        max_soup_no = 0
        for soup_no, soup in enumerate(split_into_soups(file_ptr,
                                                        self.split_into_docs)):
            self.meta_row = dict(self.data.meta_row_template)
            self.meta_row['filename'] = basename(self.filename.lower())
            self.meta_row['doc_idx'] = 1 + soup_no
            max_soup_no = 1 + soup_no
            pub_no, kind, pub_dt = self.get_pub_no_and_kind_and_date(soup)
            appl_id, file_dt = self.get_appl_id_and_file_dt(soup)
            # if not pat_no or not appl_id:
            #     print str(soup)[:1000]
            #     exit()
            self.meta_row['pub_no'], self.meta_row['kind'], self.meta_row[
                'pub_dt'] = (pub_no, kind, pub_dt)
            self.meta_row['appl_id'], self.meta_row['file_dt'] = (appl_id,
                                                                  file_dt)
            self.data.meta_rows.append(dict(self.meta_row))
            self.abst_txt = ''
            self.get_abst(soup)
            if self.abst_txt:
                self.abst_row = dict(self.data.abst_row_template)
                self.abst_row.update(self.meta_row)
                self.abst_row['abst_txt'] = self.abst_txt
                abst_tc = text_counter(self.abst_txt)
                abst_chr_ct = abst_tc.chr_ct
                abst_wrd_ct = abst_tc.wrd_ct
                abst_nltk_wrd_ct = abst_tc.nltk_wrd_ct
                abst_nltk_uniq_wrd_ct = abst_tc.nltk_uniq_wrd_ct
                abst_nltk_uniq_stm_ct = abst_tc.nltk_uniq_stm_ct
                self.abst_row.update({
                    'chr_ct': abst_chr_ct,
                    'wrd_ct': abst_wrd_ct,
                    'nltk_wrd_ct': abst_nltk_wrd_ct,
                    'nltk_uniq_wrd_ct': abst_nltk_uniq_wrd_ct,
                    'nltk_uniq_stm_ct': abst_nltk_uniq_stm_ct,
                    'abst_txt': self.abst_txt,
                })
                self.data.abst_rows.append(dict(self.abst_row))
            self.desc_txt = ''
            self.get_desc(soup)
            if self.desc_txt:
                self.desc_row = dict(self.data.desc_row_template)
                self.desc_row.update(self.meta_row)
                self.desc_row['desc_txt'] = self.desc_txt
                desc_tc = text_counter(self.desc_txt)
                desc_chr_ct = desc_tc.chr_ct
                desc_wrd_ct = desc_tc.wrd_ct
                desc_nltk_wrd_ct = desc_tc.nltk_wrd_ct
                desc_nltk_uniq_wrd_ct = desc_tc.nltk_uniq_wrd_ct
                desc_nltk_uniq_stm_ct = desc_tc.nltk_uniq_stm_ct
                self.desc_row.update({
                    'chr_ct': desc_chr_ct,
                    'wrd_ct': desc_wrd_ct,
                    'nltk_wrd_ct': desc_nltk_wrd_ct,
                    'nltk_uniq_wrd_ct': desc_nltk_uniq_wrd_ct,
                    'nltk_uniq_stm_ct': desc_nltk_uniq_stm_ct,
                    'desc_txt': self.desc_txt,
                })
                self.data.desc_rows.append(dict(self.desc_row))
            self.claim_row = dict(self.data.claim_row_template)
            self.claim_row['pub_no'], self.claim_row['appl_id'] = (pub_no,
                                                                   appl_id)
            self.err_row = {'filename': basename(name).split('(')[0]}
            for field in ('doc_idx,pub_no,kind,pub_dt'
                          ',appl_id,file_dt'.split(',')):
                self.err_row[field] = self.meta_row[field]
            claim_ct = 0
            for (clm_idx, clm_id, clm_no, clm_ind_flg, clm_txt, clm_wrd_ct,
                 clm_chr_ct, clm_deps, clm_ref_ids, clm_ref_nos, clm_cnx_flg) in (
                    self.get_claims(soup)):
                # self.claim_row = dict(self.data.claim_row_template)
                claim_ct += 1
                claim_tc = text_counter(clm_txt)
                clm_chr_ct = claim_tc.chr_ct
                clm_wrd_ct = claim_tc.wrd_ct
                clm_nltk_wrd_ct = claim_tc.nltk_wrd_ct
                clm_nltk_uniq_wrd_ct = claim_tc.nltk_uniq_wrd_ct
                clm_nltk_uniq_stm_ct = claim_tc.nltk_uniq_stm_ct
                self.claim_row.update({
                    'claim_idx': clm_idx,
                    'claim_id': clm_id,
                    'claim_no': clm_no,
                    'ind_flg': clm_ind_flg,
                    'deps': clm_deps,
                    'ref_ids': clm_ref_ids,
                    'ref_nos': clm_ref_nos,
                    'wrd_ct': clm_wrd_ct,
                    'chr_ct': clm_chr_ct,
                    'nltk_wrd_ct': clm_nltk_wrd_ct,
                    'nltk_uniq_wrd_ct': clm_nltk_uniq_wrd_ct,
                    'nltk_uniq_stm_ct': clm_nltk_uniq_stm_ct,
                    'claim_txt': clm_txt,
                    'cnx_flg': clm_cnx_flg,
                })
                self.data.claim_rows.append(dict(self.claim_row))
            if not claim_ct:
                self.err_row = dict(self.data.err_row_template)
                self.err_row.update(self.meta_row)
                self.err_row['error'] = (
                    'No claims found for doc %d, pub no %s.' % (1 + soup_no,
                        self.claim_row['pub_no']))
                self.data.err_rows.append(self.err_row)


class pa_text_wrapper(pa_ipa_text_wrapper):

    def __init__(self, filename, data):
        super(pa_text_wrapper, self).__init__(filename, data)
        self.doc_type = 'pa'
        self.split_into_docs = split_into_docs_pa
        self.get_pub_no_and_kind_and_date = get_pub_no_and_kind_and_date_pa
        self.get_appl_id_and_file_dt = get_appl_id_and_file_dt_pa
        self.get_claims = get_claims_pa

    def get_abst(self, soup):
        self.abst_txt = []
        for abst in soup('subdoc-abstract'):
            self.abst_txt.append(abst.text)
        self.abst_txt = standardize_whitespace(' '.join(
            self.abst_txt))

    def get_desc(self, soup):
        self.desc_txt = []
        for desc in soup('subdoc-description'):
            self.desc_txt.append(desc.text)
        self.desc_txt = standardize_whitespace(' '.join(
            self.desc_txt))


class ipa_text_wrapper(pa_ipa_text_wrapper):

    def __init__(self, filename, data):
        super(ipa_text_wrapper, self).__init__(filename, data)
        self.doc_type = 'ipa'
        self.split_into_docs = split_into_docs_ipa
        self.get_pub_no_and_kind_and_date = get_pub_no_and_kind_and_date_ipa
        self.get_appl_id_and_file_dt = get_appl_id_and_file_dt_ipa
        self.get_claims = get_claims_ipa

    def get_abst(self, soup):
        self.abst_txt = []
        for abst in soup('abstract'):
            self.abst_txt.append(abst.text)
        self.abst_txt = standardize_whitespace(' '.join(
            self.abst_txt))

    def get_desc(self, soup):
        self.desc_txt = []
        for desc in soup('description'):
            self.desc_txt.append(desc.text)
        self.desc_txt = standardize_whitespace(' '.join(
            self.desc_txt))


def main():
    # Main routine goes here.
    print('This module is not designed to be run in a standalone fashion.',
          file=stderr)
    return


if '__main__' == __name__:
    main()
