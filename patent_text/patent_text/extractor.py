#!/usr/bin/env python
"""Base class for granted patent and published application text extraction."""


from collections import defaultdict, OrderedDict
# from datetime import datetime
from errno import ENOENT
from io import TextIOWrapper
from os import strerror
from os.path import basename
# from re import compile as re_compile
# from string import whitespace
from sys import stderr
from zipfile import is_zipfile, ZipFile

# from bs4 import BeautifulSoup
#
# from patent_text.claims_common import get_deps, standardize_whitespace
# from patent_text.text_common import pat7to8, pat8to7, safe_decode, text_counter
# from patent_text.patft_claims import get_claims_pftaps
# from patent_text.patft_meta import get_pat_no_and_kind_and_date_pg
# from patent_text.patft_meta import get_appl_id_and_file_dt_pg
# from patent_text.patft_meta import get_pat_no_and_kind_and_date_ipg
# from patent_text.patft_meta import get_appl_id_and_file_dt_ipg


author = 'rkimble'


# class DocumentParserFactory(object):
#     """
#     Factory that teturns an instance of the correct document extractor class for
#     the given PATFT or APPFT Zip file.
#     """
#
#     @classmethod
#     def get_document_parser(cls, uspto_zip_prefix):
#         """
#         Using the value of the uspto_zip_filepath argument, returns an instance
#         of the correct document_extractor class.
#         :param uspto_zip_filepath: string representing path to USPTO patent or
#         application full text file
#         :return: DocumentParser instance
#         """


class FileExtractorFactory(object):
    """
    Factory that teturns an instance of the correct file extractor class for
    the given PATFT or APPFT Zip file.
    """

    _pg2pftaps = OrderedDict((
        ('pg010102.zip', 'pftaps20010102_wk01.zip'),
        ('pg010109.zip', 'pftaps20010109_wk02.zip'),
        ('pg010116.zip', 'pftaps20010116_wk03.zip'),
        ('pg010123.zip', 'pftaps20010123_wk04.zip'),
        ('pg010130.zip', 'pftaps20010130_wk05.zip'),
        ('pg010206.zip', 'pftaps20010206_wk06.zip'),
        ('pg010213.zip', 'pftaps20010213_wk07.zip'),
        ('pg010220.zip', 'pftaps20010220_wk08.zip'),
        ('pg010227.zip', 'pftaps20010227_wk09.zip'),
        ('pg010306.zip', 'pftaps20010306_wk10.zip'),
        ('pg010313.zip', 'pftaps20010313_wk11.zip'),
        ('pg010320.zip', 'pftaps20010320_wk12.zip'),
        ('pg010327.zip', 'pftaps20010327_wk13.zip'),
        ('pg010403.zip', 'pftaps20010403_wk14.zip'),
        ('pg010410.zip', 'pftaps20010410_wk15.zip'),
        ('pg010417.zip', 'pftaps20010417_wk16.zip'),
        ('pg010424.zip', 'pftaps20010424_wk17.zip'),
        ('pg010501.zip', 'pftaps20010501_wk18.zip'),
        ('pg010508.zip', 'pftaps20010508_wk19.zip'),
        ('pg010515.zip', 'pftaps20010515_wk20.zip'),
        ('pg010522.zip', 'pftaps20010522_wk21.zip'),
        ('pg010529.zip', 'pftaps20010529_wk22.zip'),
        ('pg010605.zip', 'pftaps20010605_wk23.zip'),
        ('pg010612.zip', 'pftaps20010612_wk24.zip'),
        ('pg010619.zip', 'pftaps20010619_wk25.zip'),
        ('pg010626.zip', 'pftaps20010626_wk26.zip'),
        ('pg010703.zip', 'pftaps20010703_wk27.zip'),
        ('pg010710.zip', 'pftaps20010710_wk28.zip'),
        ('pg010717.zip', 'pftaps20010717_wk29.zip'),
        ('pg010724.zip', 'pftaps20010724_wk30.zip'),
        ('pg010731.zip', 'pftaps20010731_wk31.zip'),
        ('pg010807.zip', 'pftaps20010807_wk32.zip'),
        ('pg010814.zip', 'pftaps20010814_wk33.zip'),
        ('pg010821.zip', 'pftaps20010821_wk34.zip'),
        ('pg010828.zip', 'pftaps20010828_wk35.zip'),
        ('pg010904.zip', 'pftaps20010904_wk36.zip'),
        ('pg010911.zip', 'pftaps20010911_wk37.zip'),
        ('pg010918.zip', 'pftaps20010918_wk38.zip'),
        ('pg010925.zip', 'pftaps20010925_wk39.zip'),
        ('pg011002.zip', 'pftaps20011002_wk40.zip'),
        ('pg011009.zip', 'pftaps20011009_wk41.zip'),
        ('pg011016.zip', 'pftaps20011016_wk42.zip'),
        ('pg011023.zip', 'pftaps20011023_wk43.zip'),
        ('pg011030.zip', 'pftaps20011030_wk44.zip'),
        ('pg011106.zip', 'pftaps20011106_wk45.zip'),
        ('pg011113.zip', 'pftaps20011113_wk46.zip'),
        ('pg011120.zip', 'pftaps20011120_wk47.zip'),
        ('pg011127.zip', 'pftaps20011127_wk48.zip'),
        ('pg011204.zip', 'pftaps20011204_wk49.zip'),
        ('pg011211.zip', 'pftaps20011211_wk50.zip'),
        ('pg011218.zip', 'pftaps20011218_wk51.zip'),
        ('pg011225.zip', 'pftaps20011225_wk52.zip'),
        ))

    pg2pftaps = _pg2pftaps

    @classmethod
    def get_file_extractor(cls, uspto_zip_filepath):
        """
        Using the value of the uspto_zip_filepath argument, returns an instance
        of the correct document_extractor class.
        :param uspto_zip_filepath: string representing path to USPTO patent or
        application full text file
        :return: document_extractor instance
        """
        zipfn_base = basename(uspto_zip_filepath).lower()
        if zipfn_base in cls._pg2pftaps:
            raise (RuntimeWarning, 'Unable to extract patent information from '
                                   '%s. Please use %s instead.' % (zipfn_base,
                                                                   cls._pg2pftaps[zipfn_base]))
        if zipfn_base.lower().startswith('pftaps'):
            return PftapsExtractor(uspto_zip_filepath)
        if zipfn_base.lower().startswith('pg'):
            return PgExtractor(uspto_zip_filepath)
        if zipfn_base.lower().startswith('ipg'):
            return IpgExtractor(uspto_zip_filepath)
        if zipfn_base.lower().startswith('pa'):
            return PaExtractor(uspto_zip_filepath)
        if zipfn_base.lower().startswith('ipa'):
            return IpaExtractor(uspto_zip_filepath)


# class PatentClaims(list):
#     """
#     Holds patent claims data for one patent and calculates various metrics.
#     """
#
# class PatentClaim(object):
#     """
#     Holds information for one patent claim and calculates various metrics
#     """
#
#     def __init__(self, clm_idx, clm_id, clm_no, clm_txt, clm_ind_flg):
#         self.claim_idx = clm_idx
#         self.claim_id = clm_id
#         self.claim_no = clm_no
#         self.claim_txt = clm_txt
#         self.ind_flg = clm_ind_flg
#         self.claim_chr_ct = None
#         self.claim_wrd_ct = None
#         self.claim_ind_flg = None
#
# class PatentText(dict):
#     """
#     Holds information for one patent text object (e.g. description, abstract)
#     and calculates various metrics.
#     """
#
#     def __init__(self, name, text, other={}):
#         super().__init__()
#         text_ctr = text_counter(standardize_whitespace(text))
#         self.update({
#             name:text_ctr.txt,
#             'char_ct':text_ctr.chr_ct,
#             'word_ct':text_ctr.wrd_ct,
#             'nltk_word_ct':text_ctr.nltk_wrd_ct,
#             'nltk_uniq_word_ct':text_ctr.nltk_uniq_wrd_ct,
#             'nltk_uniq_stem_ct':text_ctr.nltk_uniq_stm_ct,
#         })
#         self.update(other)
#
#
# class PatentDocument(object):
#     """
#     Holds data for one patent.
#     """
#
#     def __init__(self):
#         self.pat_no = ''
#         self.pat_no7 = ''
#         self.pat_no8 = ''
#         self.appl_id = ''
#         self.file_dt = ''
#         self.iss_dt = ''
#         self.kind = ''
#         self.title = ''
#         self.claims = PatentClaims()
#         self.abstract = PatentText('abstract', '')
#         self.description = PatentText('description', '')
#
#
# class DocumentParser(object):
#     """
#     Superclass for document extractor classes.
#     """
#
#     def __init__(self):
#         self.pat_doc = PatentDocument()
#         self.lstrip_chars = whitespace + '0'
#
#
# class PftapsParser(DocumentParser):
#     """
#     Parses Pftaps documents.
#     """
#
#     def parse(self, lines):
#         sections = defaultdict(list)
#         pat_no = ''
#         iss_dt = ''
#         series_cd = ''
#         appl_no = ''
#         appl_id = ''
#         file_dt = ''
#         no_clms = 0
#         appl_ty = ''
#         pub_lvl = ''
#         title = ''
#         section = None
#         for line in lines:
#             line = line.rstrip()
#             sections['doc'].append(line)
#             if 4 == len(line) and ' ' not in line:
#                 section = line
#             elif None == section:
#                 continue
#             else:
#                 sections[section].append(line)
#                 if 'PATN' == section:
#                     if line.startswith('WKU  '):
#                         pat_no = line[5:13]
#                     elif line.startswith('ISD  '):
#                         iss_dt = line[5:13]
#                         try:
#                             iss_dt = datetime.strptime(iss_dt, '%Y%m%d'
#                                 ).isoformat()[:10]
#                         except:
#                             iss_dt = ''
#                     elif line.startswith('SRC  '):
#                         series_cd = line[5]
#                     elif line.startswith('APN  '):
#                         appl_no = line[5:11]
#                     elif line.startswith('APT  '):
#                         appl_ty = line[5]
#                     elif line.startswith('APD  '):
#                         file_dt = line[5:13]
#                         try:
#                             file_dt = datetime.strptime(file_dt, '%Y%m%d'
#                                 ).isoformat()[:10]
#                         except:
#                             file_dt = ''
#                     elif line.startswith(('PBL  ')):
#                         pub_lvl = line[5]
#                     elif line.startswith('NCL  '):
#                         try:
#                             no_clms = int(line[5:].strip())
#                         except:
#                             pass
#                     elif line.startswith('TTL  '):
#                         title = line[5:]
#         self.meta = {}
#         if sections:
#             sections['pat_no'] = pat8to7(pat_no)
#             sections['iss_dt'] = iss_dt
#             sections['appl_ty'] = appl_ty
#             sections['pub_lvl'] = pub_lvl
#             if series_cd and appl_no:
#                 appl_id = '%s%s' % (('0%s' % (series_cd,))[-2:], appl_no)
#             sections['appl_id'] = appl_id
#             sections['file_dt'] = file_dt
#             sections['no_clms'] = no_clms
#             sections['title'] = title
#             self.meta.update(sections)
#
#         pat_no = sections['pat_no']
#         pat_no7 = pat8to7(pat_no)
#         pat_no8 = pat7to8(pat_no)
#         self.pat_doc.pat_no = pat_no
#         self.pat_doc.pat_no7 = pat_no7
#         self.pat_doc.pat_no8 = pat_no8
#         self.pat_doc.iss_dt = sections['iss_dt']
#         self.pat_doc.kind = ''
#         self.pat_doc.appl_id = sections['appl_id']
#         self.pat_doc.title = sections['title']
#         if 'ABST' in sections:
#             abst_txt = standardize_whitespace(' '.join([line[5:] for
#                                                         line in sections['ABST']]))
#             # This next line is needed to produce CSV files that can be
#             # read by the Python 3 csv module.
#             self.pat_doc.abstract = PatentText('abstract', abst_txt)
#         if 'DETD' in sections:
#             desc_txt = standardize_whitespace(' '.join([line[5:] for
#                                                         line in sections['DETD']]))
#             # This next line is needed to produce CSV files that can be
#             # read by the Python 3 csv module.
#             self.pat_doc.description = PatentText('description', desc_txt)
#         # claim_ct = 0
#         clm_idx = 0
#         try:
#             for clm_no, clm_txt in get_claims_pftaps(sections):
#                 clm_idx += 1
#                 # This next line is needed to produce CSV files that can
#                 # be read by the Python 3 csv module.
#                 clm_txt = safe_decode(clm_txt)
#                 others = {}
#                 others['claim_idx'] = clm_idx
#                 others['claim_id'] = ''
#                 others['claim_no'] = clm_no
#                 clm_ind_flg = 1
#                 clm_deps = get_deps(clm_txt)
#                 if clm_deps:
#                     clm_ind_flg = 0
#                 others['ind_flg'] = clm_ind_flg
#                 others['deps'] = ','.join(clm_deps)
#                 others['ref_ids'] = ''
#                 others['ref_nos'] = ''
#                 claim = PatentText('claim_text', clm_txt, others)
#                 self.pat_doc.claims.append(claim)
#         except:
#             raise
#
#
# class PgParser(DocumentParser):
#     """
#     Parses Pg documents.
#     """
#
#     def parse(self, xml):
#         soup = BeautifulSoup(xml, 'xml')
#         pat_no, kind, iss_dt = get_pat_no_and_kind_and_date_pg(soup)
#         pat_no7 = pat8to7(pat_no)
#         pat_no8 = pat7to8(pat_no)
#         appl_id, file_dt = get_appl_id_and_file_dt_pg(soup)
#         self.pat_doc.pat_no = pat_no
#         self.pat_doc.pat_no7 = pat_no7
#         self.pat_doc.pat_no8 = pat_no8
#         self.pat_doc.iss_dt = iss_dt
#         self.pat_doc.kind = kind
#         self.pat_doc.appl_id = appl_id
#         self.pat_doc.file_dt = file_dt
#         b540 = soup('B540')
#         if b540:
#             self.pat_doc.title = b540[0].text.strip()
#         self.meta = {
#             'pat_no':self.pat_doc.pat_no,
#             'pat_no8':self.pat_doc.pat_no8,
#             'pat_no7':self.pat_doc.pat_no7,
#             'kind':self.pat_doc.kind,
#             'iss_dt':self.pat_doc.iss_dt,
#             'appl_id':self.pat_doc.appl_id,
#             'file_dt':self.pat_doc.file_dt,
#             'title':self.pat_doc.title,
#         }
#
#         abst_txt = []
#         for abst in soup('SDOAB'):
#             abst_txt.append(abst.text)
#         abst_txt = standardize_whitespace(' '.join(
#             abst_txt))
#         self.pat_doc.abstract = abst_txt
#
#         desc_txt = []
#         for desc in soup('SDODE'):
#             desc_txt.append(desc.text)
#         desc_txt = standardize_whitespace(' '.join(
#             desc_txt))
#         self.pat_doc.description = desc_txt
#
#         clm_idx = 0
#         for claims in soup.find_all('SDOCL'):
#             for claim in claims.find_all('CLM'):
#                 clm_txt = claim.text
#                 clm_txt = standardize_whitespace(clm_txt, remove_leading_number=True)
#                 others = {}
#                 clm_idx += 1
#                 clm_ref_ids = []
#                 clm_ref_nos = []
#                 clm_id = claim.attrs.get('ID', '')
#                 clm_no = clm_id[4:].lstrip(self.lstrip_chars)
#                 for claim_ref in claim.find_all('CLREF'):
#                     clm_ref_ids.append(claim_ref.attrs.get('ID', '').strip())
#                     clm_ref_nos.append(standardize_whitespace(
#                         claim_ref.text))
#                 clm_ind_flg = 1
#                 clm_deps = get_deps(clm_txt)
#                 if clm_deps:
#                     clm_ind_flg = 0
#                 others['claim_idx'] = clm_idx
#                 others['claim_id'] = ''
#                 others['claim_no'] = clm_no
#                 others['ind_flg'] = clm_ind_flg
#                 others['deps'] = ','.join(clm_deps)
#                 others['ref_ids'] = ','.join(clm_ref_ids)
#                 others['ref_nos'] = ','.join(clm_ref_nos)
#                 claim = PatentText('claim_text', clm_txt, others)
#                 self.pat_doc.claims.append(claim)
#
#
# class IpgParser(DocumentParser):
#     """
#     Parses Ipg documents.
#     """
#
#     def parse(self, xml):
#         soup = BeautifulSoup(xml, 'xml')
#         pat_no, kind, iss_dt = get_pat_no_and_kind_and_date_ipg(soup)
#         pat_no7 = pat8to7(pat_no)
#         pat_no8 = pat7to8(pat_no)
#         appl_id, file_dt = get_appl_id_and_file_dt_ipg(soup)
#         self.pat_doc.pat_no = pat_no
#         self.pat_doc.pat_no7 = pat_no7
#         self.pat_doc.pat_no8 = pat_no8
#         self.pat_doc.iss_dt = iss_dt
#         self.pat_doc.kind = kind
#         self.pat_doc.appl_id = appl_id
#         self.pat_doc.file_dt = file_dt
#         title = soup('invention-title')
#         if title:
#             self.pat_doc.title = title[0].text.strip()
#         self.meta = {
#             'pat_no':self.pat_doc.pat_no,
#             'pat_no8':self.pat_doc.pat_no8,
#             'pat_no7':self.pat_doc.pat_no7,
#             'kind':self.pat_doc.kind,
#             'iss_dt':self.pat_doc.iss_dt,
#             'appl_id':self.pat_doc.appl_id,
#             'file_dt':self.pat_doc.file_dt,
#             'title':self.pat_doc.title,
#         }
#
#         abst_txt = []
#         for abst in soup('abstract'):
#             abst_txt.append(abst.text)
#         abst_txt = standardize_whitespace(' '.join(
#             abst_txt))
#         self.pat_doc.abstract = abst_txt
#
#         desc_txt = []
#         for desc in soup('description'):
#             desc_txt.append(desc.text)
#         desc_txt = standardize_whitespace(' '.join(
#             desc_txt))
#         self.pat_doc.description = desc_txt
#
#         clm_idx = 0
#         for claims in soup.find_all('claims'):
#             for claim in claims.find_all('claim'):
#                 others = {}
#                 clm_idx += 1
#                 clm_ref_ids = []
#                 clm_ref_nos = []
#                 clm_id = claim.attrs.get('id', '')
#                 clm_no = claim.attrs.get('num', '')
#                 clm_txt = claim.text
#                 clm_txt = standardize_whitespace(clm_txt, remove_leading_number=True)
#                 for claim_ref in claim.find_all('claim-ref'):
#                     clm_ref_ids.append(claim_ref.attrs.get('idref', '').strip())
#                     clm_ref_nos.append(standardize_whitespace(claim_ref.text))
#                 clm_ind_flg = 1
#                 clm_deps = get_deps(clm_txt)
#                 if clm_deps:
#                     clm_ind_flg = 0
#                 others['claim_idx'] = clm_idx
#                 others['claim_id'] = clm_id
#                 others['claim_no'] = clm_no
#                 others['ind_flg'] = clm_ind_flg
#                 others['deps'] = ','.join(clm_deps)
#                 others['ref_ids'] = ','.join(clm_ref_ids)
#                 others['ref_nos'] = ','.join(clm_ref_nos)
#                 claim = PatentText('claim_text', clm_txt, others)
#                 self.pat_doc.claims.append(claim)


class FileExtractor(object):
    """
    Superclass for file extractor classes.
    """

    def __init__(self, uspto_zip_filepath):
        """
        Initializer for file extractor objects.
        """
        self.zip_filename = basename(uspto_zip_filepath)
        self.doc_filename = 'undetermined'
        zip_file = ZipFile(uspto_zip_filepath, 'r')
        self.zip_file = zip_file
        self.archived_fp = None
        self.file_ptr = None

        # Find the first non SGML filename in the zip file and open that:
        for name in sorted(set(zip_file.namelist())):
            if name.lower().endswith('.sgm'):
                continue
            self.doc_filename = name
            archived_fp = zip_file.open(name, 'r')
            self.archived_fp = archived_fp
            self.file_ptr = TextIOWrapper(archived_fp, encoding='utf-8', 
                errors='replace')

        if self.file_ptr is None:
            raise FileNotFoundError(ENOENT, strerror(ENOENT), self.doc_filename)

        self.logfp = None

        self.iterator = self.gen_docs()

    def set_log(self, logfp):
        self.logfp = logfp

    def gen_docs(self):
        raise StopIteration

    def __iter__(self):
        return self.iterator


class PftapsExtractor(FileExtractor):
    """
    Extracts documents from USPTO PFTAPS formatted files:
    """

    def gen_docs(self):
        self.line_ct = 0
        self.doc_ct = 0
        lines = []
        no_patn_so_far = True
        for line in self.file_ptr:
            line = line.rstrip()
            self.line_ct += 1
            if line == 'PATN':  # Logical Group: Patent Bibliographic Information
                no_patn_so_far = False
                self.doc_ct += 1
                if lines:
                    yield lines
                lines = [line]
            elif no_patn_so_far:
                continue
            else:
                lines.append(line)
        if lines:
            yield lines
        self.file_ptr.close()
        self.zip_file.close()


class PgExtractor(FileExtractor):
    """
    Extracts documents from USPTO PG formatted files:
    """

    # def __init__(self, uspto_zip_filepath):
    #     super().__init__(uspto_zip_filepath)

    def gen_docs(self):
        self.doc_ct = 0
        lines = []
        for line in self.file_ptr:
            if line.strip().startswith('<?xml'):
                self.doc_ct += 1
                if lines:
                    if ('</PATDOC>'
                            == lines[-1].strip()):
                        # Only process patent applications. Ignore sequences.
                        xml = ''.join(lines)
                        start = xml.index('<PATDOC')
                        yield xml[start:]
                    else:
                        if self.logfp:
                            for line2 in lines:
                                self.logfp.write(line2)
                lines = []
            if line.strip():
                lines.append(line)
        if lines:
            if ('</PATDOC>'
                    == lines[-1].strip()):
                # Only process patent applications. Ignore sequences.
                xml = ''.join(lines)
                start = xml.index('<PATDOC')
                yield xml[start:]
            else:
                if self.logfp:
                    for line2 in lines:
                        self.logfp.write(line2)
        self.file_ptr.close()
        self.zip_file.close()


class IpgExtractor(FileExtractor):
    """
    Extracts documents from USPTO PG formatted files:
    """

    # def __init__(self, uspto_zip_filepath):
    #     super().__init__(uspto_zip_filepath)

    def gen_docs(self):
        self.doc_ct = 0
        lines = []
        for line in self.file_ptr:
            if line.strip().startswith('<?xml'):
                self.doc_ct += 1
                if lines:
                    if '</us-patent-grant>' == lines[-1].strip():
                        # Only process patent applications. Ignore sequences.
                        xml = ''.join(lines)
                        start = xml.index('<us-patent-grant')
                        yield xml[start:]
                    elif ('</sequence-cwu>' == lines[-1].strip()):
                        # Only process patent applications. Ignore sequences.
                        pass
                    else:
                        if self.logfp:
                            for line2 in lines:
                                self.logfp.write(line2)
                lines = []
            if line.strip():
                lines.append(line)
        if lines:
            if '</us-patent-grant>' == lines[-1].strip():
                # Only process patent applications. Ignore sequences.
                xml = ''.join(lines)
                start = xml.index('<us-patent-grant')
                yield xml[start:]
            elif ('</sequence-cwu>' == lines[-1].strip()):
                # Only process patent applications. Ignore sequences.
                pass
            else:
                if self.logfp:
                    for line2 in lines:
                        self.logfp.write(line2)
        self.file_ptr.close()
        self.zip_file.close()


class PaExtractor(FileExtractor):
    """
    Extracts documents from USPTO PG formatted files:
    """

    # def __init__(self, uspto_zip_filepath):
    #     super().__init__(uspto_zip_filepath)

    def gen_docs(self):
        self.doc_ct = 0
        lines = []
        for line in self.file_ptr:
            if line.strip().startswith('<?xml'):
                self.doc_ct += 1
                if lines:
                    if ('</patent-application-publication>'
                            == lines[-1].strip()):
                        # Only process patent applications. Ignore sequences.
                        xml = ''.join(lines)
                        start = xml.index('<patent-application-publication')
                        yield xml[start:]
                    elif ('</sequence-cwu>' == lines[-1].strip()):
                        # Only process patent applications. Ignore sequences.
                        pass
                    else:
                        if self.logfp:
                            for line2 in lines:
                                self.logfp.write(line2)
                lines = []
            if line.strip():
                lines.append(line)
        if lines:
            if ('</patent-application-publication>'
                    == lines[-1].strip()):
                # Only process patent applications. Ignore sequences.
                xml = ''.join(lines)
                start = xml.index('<patent-application-publication')
                yield xml[start:]
            elif ('</sequence-cwu>' == lines[-1].strip()):
                # Only process patent applications. Ignore sequences.
                pass
            else:
                if self.logfp:
                    for line2 in lines:
                        self.logfp.write(line2)
        self.file_ptr.close()
        self.zip_file.close()


class IpaExtractor(FileExtractor):
    """
    Extracts documents from USPTO PG formatted files:
    """

    # def __init__(self, uspto_zip_filepath):
    #     super().__init__(uspto_zip_filepath)

    def gen_docs(self):
        self.doc_ct = 0
        lines = []
        for line in self.file_ptr:
            if line.strip().startswith('<?xml'):
                self.doc_ct += 1
                if lines:
                    if ('</us-patent-application>'
                            == lines[-1].strip()):
                        # Only process patent applications. Ignore sequences.
                        xml = ''.join(lines)
                        start = xml.index('<us-patent-application')
                        yield xml[start:]
                    elif ('</sequence-cwu>' == lines[-1].strip()):
                        # Only process patent applications. Ignore sequences.
                        pass
                    else:
                        if self.logfp:
                            for line2 in lines:
                                self.logfp.write(line2)
                lines = []
            if line.strip():
                lines.append(line)
        if lines:
            if ('</us-patent-application>'
                    == lines[-1].strip()):
                # Only process patent applications. Ignore sequences.
                xml = ''.join(lines)
                start = xml.index('<us-patent-application')
                yield xml[start:]
            elif ('</sequence-cwu>' == lines[-1].strip()):
                # Only process patent applications. Ignore sequences.
                pass
            else:
                if self.logfp:
                    for line2 in lines:
                        self.logfp.write(line2)
        self.file_ptr.close()
        self.zip_file.close()


def main():
    """This is the main entry point when run as a program."""
    return


if '__main__' == __name__:
    main()
