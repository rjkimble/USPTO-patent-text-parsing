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
from patent_text.patft_claims import get_claims_pftaps
from patent_text.patft_claims import get_claims_pg
from patent_text.patft_claims import get_claims_ipg
from patent_text.patft_file import get_claims_log_fp
from patent_text.patft_file import get_file_ptr
from patent_text.patft_file import get_first_file_ptr
from patent_text.patft_file import get_xml_ct
from patent_text.patft_file import set_claims_log_fp
from patent_text.patft_file import split_into_sections
from patent_text.patft_file import split_into_docs_pg
from patent_text.patft_file import split_into_docs_ipg
from patent_text.patft_file import split_into_soups
from patent_text.patft_meta import get_pat_no_and_kind_and_date_pg
from patent_text.patft_meta import get_appl_id_and_file_dt_pg
from patent_text.patft_meta import get_pat_no_and_kind_and_date_ipg
from patent_text.patft_meta import get_appl_id_and_file_dt_ipg
from patent_text.text_common import format_number
from patent_text.text_common import pat7to8, pat8to7
from patent_text.text_common import safe_decode
from patent_text.text_common import text_counter
from patent_text.text_common import time_stamp_message


__author__ = 'rkimble'


_pg2fptaps = {
  'pg011225.zip': 'pftaps20011225_wk52.zip',
  'pg010313.zip': 'pftaps20010313_wk11.zip',
  'pg010529.zip': 'pftaps20010529_wk22.zip',
  'pg011211.zip': 'pftaps20011211_wk50.zip',
  'pg010130.zip': 'pftaps20010130_wk05.zip',
  'pg010918.zip': 'pftaps20010918_wk38.zip',
  'pg010403.zip': 'pftaps20010403_wk14.zip',
  'pg010123.zip': 'pftaps20010123_wk04.zip',
  'pg010731.zip': 'pftaps20010731_wk31.zip',
  'pg010703.zip': 'pftaps20010703_wk27.zip',
  'pg011030.zip': 'pftaps20011030_wk44.zip',
  'pg011016.zip': 'pftaps20011016_wk42.zip',
  'pg010417.zip': 'pftaps20010417_wk16.zip',
  'pg011127.zip': 'pftaps20011127_wk48.zip',
  'pg010320.zip': 'pftaps20010320_wk12.zip',
  'pg010501.zip': 'pftaps20010501_wk18.zip',
  'pg010807.zip': 'pftaps20010807_wk32.zip',
  'pg010508.zip': 'pftaps20010508_wk19.zip',
  'pg011204.zip': 'pftaps20011204_wk49.zip',
  'pg010925.zip': 'pftaps20010925_wk39.zip',
  'pg010911.zip': 'pftaps20010911_wk37.zip',
  'pg010109.zip': 'pftaps20010109_wk02.zip',
  'pg011113.zip': 'pftaps20011113_wk46.zip',
  'pg011002.zip': 'pftaps20011002_wk40.zip',
  'pg010717.zip': 'pftaps20010717_wk29.zip',
  'pg010424.zip': 'pftaps20010424_wk17.zip',
  'pg010904.zip': 'pftaps20010904_wk36.zip',
  'pg010227.zip': 'pftaps20010227_wk09.zip',
  'pg011120.zip': 'pftaps20011120_wk47.zip',
  'pg010116.zip': 'pftaps20010116_wk03.zip',
  'pg010410.zip': 'pftaps20010410_wk15.zip',
  'pg011023.zip': 'pftaps20011023_wk43.zip',
  'pg010619.zip': 'pftaps20010619_wk25.zip',
  'pg010515.zip': 'pftaps20010515_wk20.zip',
  'pg010710.zip': 'pftaps20010710_wk28.zip',
  'pg010626.zip': 'pftaps20010626_wk26.zip',
  'pg010306.zip': 'pftaps20010306_wk10.zip',
  'pg010220.zip': 'pftaps20010220_wk08.zip',
  'pg010605.zip': 'pftaps20010605_wk23.zip',
  'pg011009.zip': 'pftaps20011009_wk41.zip',
  'pg011218.zip': 'pftaps20011218_wk51.zip',
  'pg010327.zip': 'pftaps20010327_wk13.zip',
  'pg010724.zip': 'pftaps20010724_wk30.zip',
  'pg010612.zip': 'pftaps20010612_wk24.zip',
  'pg010828.zip': 'pftaps20010828_wk35.zip',
  'pg010814.zip': 'pftaps20010814_wk33.zip',
  'pg010213.zip': 'pftaps20010213_wk07.zip',
  'pg010821.zip': 'pftaps20010821_wk34.zip',
  'pg010206.zip': 'pftaps20010206_wk06.zip',
  'pg010102.zip': 'pftaps20010102_wk01.zip',
  'pg010522.zip': 'pftaps20010522_wk21.zip',
  'pg011106.zip': 'pftaps20011106_wk45.zip',
}


class text_data(object):

    def __init__(self):
        self.claim_fields = ('pat_no,pat_no7,pat_no8,appl_id,claim_idx,claim_id'
                             ',claim_no,ind_flg,deps,ref_ids,ref_nos,wrd_ct'
                             ',chr_ct,nltk_wrd_ct,nltk_uniq_wrd_ct'
                             ',nltk_uniq_stm_ct,claim_txt').split(',')
        self.claim_row_template = dict([(attr, None) for attr in
                                        self.claim_fields])
        self.claim_rows = []
        self.abst_fields = ('filename,doc_idx,pat_no,pat_no7,pat_no8,kind'
                            ',iss_dt,appl_id,file_dt,wrd_ct,chr_ct,nltk_wrd_ct'
                            ',nltk_uniq_wrd_ct,nltk_uniq_stm_ct,abst_txt'
                            ).split(',')
        self.abst_row_template = dict([(attr, None) for attr in
                                       self.abst_fields])
        self.abst_rows = []
        self.desc_fields = ('filename,doc_idx,pat_no,pat_no7,pat_no8,kind'
                            ',iss_dt,appl_id,file_dt,wrd_ct,chr_ct,nltk_wrd_ct'
                            ',nltk_uniq_wrd_ct,nltk_uniq_stm_ct,desc_txt'
                            ).split(',')
        self.desc_row_template = dict([(attr, None) for attr in
                                       self.desc_fields])
        self.desc_rows = []
        self.meta_fields = ('filename,doc_idx,pat_no,pat_no7,pat_no8,kind'
                            ',iss_dt,appl_id,file_dt').split(',')
        self.meta_row_template = dict([(attr, None) for attr in
                                       self.meta_fields])
        self.meta_rows = []
        self.err_fields = ('filename,doc_idx,pat_no,pat_no7,pat_no8,kind,iss_dt'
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
        if bn.startswith('pftaps'):
            self.wrapper = pftaps_text_wrapper(filename, self.data)
        elif bn.startswith('pg'):
            if bn in _pg2fptaps:
                pftapsbn = _pg2fptaps[bn]
                raise ValueError('Unable to process %s -- use %s instead.' %
                                 (bn, pftapsbn))
            self.wrapper = pg_text_wrapper(filename, self.data)
        elif bn.startswith('ipg'):
            self.wrapper = ipg_text_wrapper(filename, self.data)
        else:
            raise ValueError('File %s is an unknown PATFT filename.' % (
                filename,))
        self.input_filename = filename
        self.claims_filename = splitext(filename)[0] + '_claims.csv.gz'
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
        if basename(filename).lower().startswith('pftaps'):
            self.file_type = 'pftaps'
        elif basename(filename).lower().startswith('pg'):
            self.file_type = 'pg'
        elif basename(filename).lower().startswith('ipg'):
            self.file_type = 'ipg'
        else:
            raise ValueError('File %s is an unknown PATFT filename.' % (
                filename,))


class pftaps_text_wrapper(text_wrapper):

    def __init__(self, filename, data):
        super(pftaps_text_wrapper, self).__init__(filename, data)
        self.doc_type = 'pftaps'

    def extract_claims(self, text_rows):
        for file_ptr, name in get_file_ptr(self.filename):
            doc_idx = 0
            for doc_no, sections in enumerate(split_into_sections(file_ptr)):
                doc_idx += 1
                self.meta_row = dict(self.data.meta_row_template)
                self.meta_row['filename'] = basename(self.filename.lower())
                self.meta_row['doc_idx'] = doc_idx
                pat_no = sections['pat_no']
                pat_no7 = pat8to7(pat_no)
                pat_no8 = pat7to8(pat_no)
                kind = ''
                if 'appl_ty' in sections:
                    kind = sections['appl_ty']
                    # Convert from application type to kind code:
                    kind = {
                        '1':'A', # Utility
                        '2':'E', # Reissue
                        '4':'S', # Design
                        '6':'P', # Plant
                        '7':'H', # SIR (Statutory Invention Registration)
                    }.get(kind, kind)
                    #stderr.write(kind)
                # iss_dt = sections['iss_dt']
                appl_id = sections['appl_id']
                # file_dt = sections['file_dt']
                for field in 'pat_no,iss_dt,appl_id,file_dt'.split(','):
                    self.meta_row[field] = sections[field]
                self.meta_row['pat_no7'] = pat_no7
                self.meta_row['pat_no8'] = pat_no8
                self.meta_row['kind'] = kind
                self.data.meta_rows.append(dict(self.meta_row))
                if 'ABST' in sections:
                    self.abst_row = dict(self.data.abst_row_template)
                    self.abst_row.update(self.meta_row)
                    abst_txt = standardize_whitespace(' '.join([line[5:] for
                        line in sections['ABST']]))
                    # This next line is needed to produce CSV files that can be
                    # read by the Python 3 csv module.
                    abst_txt = safe_decode(abst_txt)
                    abst_tc = text_counter(abst_txt)
                    abst_chr_ct = abst_tc.chr_ct
                    abst_wrd_ct = abst_tc.wrd_ct
                    abst_nltk_wrd_ct = abst_tc.nltk_wrd_ct
                    abst_nltk_uniq_wrd_ct = abst_tc.nltk_uniq_wrd_ct
                    abst_nltk_uniq_stm_ct = abst_tc.nltk_uniq_stm_ct
                    self.abst_row.update({
                        'chr_ct':abst_chr_ct,
                        'wrd_ct': abst_wrd_ct,
                        'nltk_wrd_ct': abst_nltk_wrd_ct,
                        'nltk_uniq_wrd_ct': abst_nltk_uniq_wrd_ct,
                        'nltk_uniq_stm_ct': abst_nltk_uniq_stm_ct,
                        'abst_txt':abst_txt,
                    })
                    self.data.abst_rows.append(dict(self.abst_row))
                if 'DETD' in sections:
                    self.desc_row = dict(self.data.desc_row_template)
                    self.desc_row.update(self.meta_row)
                    desc_txt = standardize_whitespace(' '.join([line[5:] for
                        line in sections['DETD']]))
                    # This next line is needed to produce CSV files that can be
                    # read by the Python 3 csv module.
                    desc_txt = safe_decode(desc_txt)
                    desc_tc = text_counter(desc_txt)
                    desc_chr_ct = desc_tc.chr_ct
                    desc_wrd_ct = desc_tc.wrd_ct
                    desc_nltk_wrd_ct = desc_tc.nltk_wrd_ct
                    desc_nltk_uniq_wrd_ct = desc_tc.nltk_uniq_wrd_ct
                    desc_nltk_uniq_stm_ct = desc_tc.nltk_uniq_stm_ct
                    self.desc_row.update({
                        'chr_ct':desc_chr_ct,
                        'wrd_ct': desc_wrd_ct,
                        'nltk_wrd_ct': desc_nltk_wrd_ct,
                        'nltk_uniq_wrd_ct': desc_nltk_uniq_wrd_ct,
                        'nltk_uniq_stm_ct': desc_nltk_uniq_stm_ct,
                        'desc_txt': desc_txt,
                    })
                    self.data.desc_rows.append(dict(self.desc_row))
                self.claim_row = dict(self.data.claim_row_template)
                self.claim_row['pat_no'], self.claim_row['appl_id'] = (pat_no,
                                                                       appl_id)
                self.claim_row['pat_no7'], self.claim_row['pat_no8'] = (pat_no7,
                                                                        pat_no8)
                self.err_row = {'filename': basename(name).split('(')[0]}
                for field in ('doc_idx,pat_no,pat_no7,pat_no8,kind,iss_dt'
                              ',appl_id,file_dt'.split(',')):
                    self.err_row[field] = self.meta_row[field]
                claim_ct = 0
                clm_idx = 0
                try:
                    for clm_no, clm_txt in get_claims_pftaps(sections):
                        clm_idx += 1
                        # This next line is needed to produce CSV files that can
                        # be read by the Python 3 csv module.
                        clm_txt = safe_decode(clm_txt)
                        self.claim_row['claim_idx'] = clm_idx
                        self.claim_row['claim_id'] = ''
                        self.claim_row['claim_no'] = clm_no
                        self.claim_row['claim_txt'] = clm_txt
                        claim_tc = text_counter(clm_txt)
                        clm_chr_ct = claim_tc.chr_ct
                        clm_wrd_ct = claim_tc.wrd_ct
                        clm_nltk_wrd_ct = claim_tc.nltk_wrd_ct
                        clm_nltk_uniq_wrd_ct = claim_tc.nltk_uniq_wrd_ct
                        clm_nltk_uniq_stm_ct = claim_tc.nltk_uniq_stm_ct
                        clm_ind_flg = 1
                        clm_deps = get_deps(clm_txt)
                        if clm_deps:
                            clm_ind_flg = 0
                        self.claim_row['ind_flg'] = clm_ind_flg
                        self.claim_row['deps'] = ','.join(clm_deps)
                        self.claim_row['ref_ids'] = ''
                        self.claim_row['ref_nos'] = ''
                        self.claim_row['wrd_ct'] = clm_wrd_ct
                        self.claim_row['chr_ct'] = clm_chr_ct
                        self.claim_row['nltk_wrd_ct'] = clm_nltk_wrd_ct
                        self.claim_row['nltk_uniq_wrd_ct'] = clm_nltk_uniq_wrd_ct
                        self.claim_row['nltk_uniq_stm_ct'] = clm_nltk_uniq_stm_ct
                        self.data.claim_rows.append(dict(self.claim_row))
                except:
                    pass
                if not claim_ct:
                    self.err_row = dict(self.data.err_row_template)
                    self.err_row.update(self.meta_row)
                    self.err_row['error'] = ('No claims found for doc %d, pat no'
                                        ' %s.') % (doc_idx, self.claim_row['pat_no'])
                    self.data.err_rows.append(dict(self.err_row))


class pg_ipg_text_wrapper(text_wrapper):

    def __init__(self, filename, data):
        super(pg_ipg_text_wrapper, self).__init__(filename, data)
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
            pat_no, kind, iss_dt = self.get_pat_no_and_kind_and_date(soup)
            pat_no7 = pat8to7(pat_no)
            pat_no8 = pat7to8(pat_no)
            appl_id, file_dt = self.get_appl_id_and_file_dt(soup)
            # if not pat_no or not appl_id:
            #     print str(soup)[:1000]
            #     exit()
            self.meta_row['pat_no'], self.meta_row['kind'], self.meta_row[
                'iss_dt'] = (pat_no, kind, iss_dt)
            self.meta_row['pat_no7'], self.meta_row['pat_no8'] = (pat_no7,
                                                                  pat_no8)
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
            self.claim_row['pat_no'], self.claim_row['appl_id'] = (pat_no,
                                                                   appl_id)
            self.claim_row['pat_no7'], self.claim_row['pat_no8'] = (pat_no7,
                                                                    pat_no8)
            self.err_row = {'filename': basename(name).split('(')[0]}
            for field in ('doc_idx,pat_no,pat_no7,pat_no8,kind,iss_dt'
                          ',appl_id,file_dt'.split(',')):
                self.err_row[field] = self.meta_row[field]
            claim_ct = 0
            for (clm_idx, clm_id, clm_no, clm_ind_flg, clm_txt, clm_wrd_ct,
                 clm_chr_ct, clm_deps, clm_ref_ids, clm_ref_nos) in (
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
                })
                self.data.claim_rows.append(dict(self.claim_row))
            if not claim_ct:
                self.err_row = dict(self.data.err_row_template)
                self.err_row.update(self.meta_row)
                self.err_row['error'] = (
                    'No claims found for doc %d, pub no %s.' % (1 + soup_no,
                        self.claim_row['pat_no']))
                self.data.err_rows.append(self.err_row)


class pg_text_wrapper(pg_ipg_text_wrapper):

    def __init__(self, filename, data):
        super(pg_text_wrapper, self).__init__(filename, data)
        self.doc_type = 'pg'
        self.split_into_docs = split_into_docs_pg
        self.get_pat_no_and_kind_and_date = get_pat_no_and_kind_and_date_pg
        self.get_appl_id_and_file_dt = get_appl_id_and_file_dt_pg
        self.get_claims = get_claims_pg

    def get_abst(self, soup):
        self.abst_txt = []
        for abst in soup('SDOAB'):
            self.abst_txt.append(abst.text)
        self.abst_txt = standardize_whitespace(' '.join(
            self.abst_txt))

    def get_desc(self, soup):
        self.desc_txt = []
        for desc in soup('SDODE'):
            self.desc_txt.append(desc.text)
        self.desc_txt = standardize_whitespace(' '.join(
            self.desc_txt))


class ipg_text_wrapper(pg_ipg_text_wrapper):

    def __init__(self, filename, data):
        super(ipg_text_wrapper, self).__init__(filename, data)
        self.doc_type = 'ipg'
        self.split_into_docs = split_into_docs_ipg
        self.get_pat_no_and_kind_and_date = get_pat_no_and_kind_and_date_ipg
        self.get_appl_id_and_file_dt = get_appl_id_and_file_dt_ipg
        self.get_claims = get_claims_ipg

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
