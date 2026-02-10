#!/usr/bin/env python
"""Contains the patent_text parser classes."""

from collections import defaultdict, OrderedDict
from datetime import datetime
from os.path import basename
from re import compile as re_compile
from string import whitespace

from bs4 import BeautifulSoup
from bs4.element import XMLProcessingInstruction

from patent_text.claims_common import get_deps, standardize_whitespace
from patent_text.claims_common import summary_row
from patent_text.text_common import pat7to8, pat8to7, safe_decode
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
from patent_text.document import PatentDocument, GrantDocument, PubDocument


author = 'rkimble'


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


def get_xml_proc_inst_text(tag, name):
    """
    Locate the processing instruction boundaries and retrieve the text contained between:
    :param tag: tag containing the processing instructions
    :param name: processing instruction name
    :return: text
    """
    # Make a copy of the tag:
    try:
        tag_name = tag.name
    except:
        return ''
    soup = BeautifulSoup(tag.prettify(), 'xml')
    new_tag = soup.find(tag_name)

    # It's important to make a list of the children in order to iterate on them.
    # Once we start "extracting" them, the tag's children will change and screw
    # up the iteration.
    new_tag_children = list(new_tag.children)
    # Find the boundaries of the processing instruction:
    bounds = [n for (n, c) in enumerate(new_tag_children) if type(c) is
        XMLProcessingInstruction and name.lower() in c.title().lower()]
    if 2 != len(bounds):
        # We haven't found what we're looking for.
        return ''
    for (n, child) in enumerate(new_tag_children):
        if bounds[0] < n < bounds[1]:
            # Retain only the children BETWEEN the bookend processing
            # instructions.
            continue
        junk = child.extract()
    return(standardize_whitespace((new_tag.text)))


def get_doc_type(parser_type):
    if parser_type in (PftapsParser, PgParser, IpgParser):
        return 'grant'
    return 'pgpub'


# class PatentClaims(list):
#     """
#     Holds patent claims data for one patent and calculates various metrics.
#     """
#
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


class DocumentParserFactory(object):
    """
    Factory that teturns an instance of the correct DocumentParser class for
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
    def get_document_parser(cls, uspto_zip_filepath):
        """
        Using the value of the uspto_zip_filepath argument, returns an instance
        of the correct document_extractor class.
        :param uspto_zip_filepath: string representing path to USPTO patent or
        application full text file
        :return: DocumentParser instance
        """
        zipfn_base = basename(uspto_zip_filepath).lower()
        if zipfn_base in cls._pg2pftaps:
            raise (RuntimeWarning, 'Unable to extract patent information from '
                                   '%s. Please use %s instead.' % (zipfn_base,
                                                                   cls._pg2pftaps[zipfn_base]))
        if zipfn_base.startswith('pftaps'):
            parser = PftapsParser()
        if zipfn_base.startswith('pg'):
            parser = PgParser()
        if zipfn_base.startswith('ipg'):
            parser = IpgParser()
        if zipfn_base.startswith('pa'):
            parser = PaParser()
        if zipfn_base.startswith('ipa'):
            parser = IpaParser()
        parser.set_source(zipfn_base)
        return parser


class DocumentParser(object):
    """
    Superclass for document extractor classes.
    """

    def __init__(self):
        self.pat_doc = PatentDocument()
        self.lstrip_chars = whitespace + '0'
        self.summary = []
        self.stats = []

    def reset(self):
        self.pat_doc = PatentDocument()
        self.pat_doc.source = self.source
        self.lstrip_chars = whitespace + '0'
        self.summary = []
        self.stats = []

    def set_source(self, source):
        self.source = source
        self.pat_doc.source = source


class PftapsParser(DocumentParser):
    """
    Parses Pftaps documents.
    """

    def __init__(self):
        super().__init__()
        self.pat_doc = GrantDocument()

    def reset(self):
        super().reset()
        self.pat_doc = GrantDocument()
        self.pat_doc.source = self.source

    def create_groups(self):
        lines2 = []
        for line in self.lines:
            if not line[:5].strip():
                lines2[-1] += line[5:].rstrip()
            else:
                lines2.append(line)
        self.lines = lines2
        groups = defaultdict(list)
        indices = defaultdict(int)
        group = None
        for line in self.lines:
            if 4 == len(line.rstrip()):
                group = line.rstrip()
                indices[group] += 1
                index = indices[group]
            else:
                groups[(group, index)].append(line)
        self.pat_doc.groups = groups
    def parse(self, lines):
        groups = defaultdict(list)
        self.lines = lines
        self.create_groups()
        self.pat_doc.pat_no = ''
        self.pat_doc.iss_dt = ''
        self.pat_doc.series_cd = ''
        self.pat_doc.appl_no = ''
        self.pat_doc.appl_id = ''
        self.pat_doc.file_dt = ''
        self.pat_doc.no_clms = 0
        self.pat_doc.appl_ty = ''
        self.pat_doc.pub_lvl = ''
        self.pat_doc.title = ''
        if ('PATN', 1) in self.pat_doc.groups:
            for line in self.pat_doc.groups[('PATN', 1)]:
                if line.startswith('WKU  '):
                    self.pat_doc.pat_no = line[5:13]
                    self.pat_doc.pat_no = pat8to7(self.pat_doc.pat_no)
                    self.pat_doc.pat_no7 = self.pat_doc.pat_no
                    self.pat_doc.pat_no8 = pat7to8(self.pat_doc.pat_no)
                elif line.startswith('ISD  '):
                    self.pat_doc.iss_dt = line[5:13]
                    try:
                        self.pat_doc.iss_dt = datetime.strptime(self.pat_doc.iss_dt, '%Y%m%d'
                            ).isoformat()[:10]
                    except:
                        self.pat_doc.iss_dt = ''
                elif line.startswith('SRC  '):
                    self.pat_doc.series_cd = line[5]
                elif line.startswith('APN  '):
                    self.pat_doc.appl_no = line[5:11]
                elif line.startswith('APT  '):
                    self.pat_doc.appl_ty = line[5]
                elif line.startswith('APD  '):
                    self.pat_doc.file_dt = line[5:13]
                    try:
                        yyyy = self.pat_doc.file_dt[:4]
                        if not self.pat_doc.series_cd:
                            if '1900' <= yyyy <= '1947':
                                self.pat_doc.series_cd = '2'
                            elif '1948' <= yyyy <= '1959':
                                self.pat_doc.series_cd = '3'
                            elif '1960' <= yyyy <= '1969':
                                self.pat_doc.series_cd = '4'
                            elif '1970' <= yyyy <= '1978':
                                self.pat_doc.series_cd = '5'
                            elif '1979' <= yyyy <= '1986':
                                self.pat_doc.series_cd = '6'
                            elif '1987' <= yyyy:
                                self.pat_doc.series_cd = '7'
                        self.pat_doc.file_dt = datetime.strptime(self.pat_doc.file_dt, '%Y%m%d'
                            ).isoformat()[:10]
                    except:
                        self.pat_doc.file_dt = ''
                elif line.startswith(('PBL  ')):
                    self.pat_doc.pub_lvl = line[5]
                elif line.startswith('NCL  '):
                    try:
                        self.pat_doc.no_clms = int(line[5:].strip())
                    except:
                        pass
                elif line.startswith('TTL  '):
                    self.pat_doc.title = line[5:]
        kind = self.pat_doc.appl_ty
        kind = {
            '1': 'A',  # Utility
            '2': 'E',  # Reissue
            '4': 'S',  # Design
            '6': 'P',  # Plant
            '7': 'H',  # SIR (Statutory Invention Registration)
        }.get(kind, kind)
        self.pat_doc.kind = kind
        if self.pat_doc.series_cd and self.pat_doc.appl_no:
            self.pat_doc.appl_id = '%s%s' % (('0%s' % (self.pat_doc.series_cd,))[-2:],
                self.pat_doc.appl_no)
        self.pat_doc.meta = self.pat_doc.pat_meta()
        other = {
            'appl_id':self.pat_doc.appl_id,
            'pat_no':self.pat_doc.pat_no,
            'pat_no7':self.pat_doc.pat_no7,
            'pat_no8': self.pat_doc.pat_no8,
        }
        self.pat_doc.summary = summary_row(other)
        self.other = other
        abst_txt = ''
        if ('ABST', 1) in self.pat_doc.groups:
            abst_txt = standardize_whitespace(' '.join([line[5:] for
                line in self.pat_doc.groups[('ABST', 1)]]))
            # This next line is needed to produce CSV files that can be
            # read by the Python 3 csv module.
        self.pat_doc.abstract = PatentText('abstract', abst_txt, other=other)
        desc_txt = ''
        if ('DETD', 1) in self.pat_doc.groups:
            desc_txt = standardize_whitespace(' '.join([line[5:] for
                line in self.pat_doc.groups[('DETD', 1)]]))
            # This next line is needed to produce CSV files that can be
            # read by the Python 3 csv module.
        self.pat_doc.description = PatentText('description', desc_txt, other=other)
        bsum_txt = ''
        if ('BSUM', 1) in self.pat_doc.groups:
            bsum_txt = standardize_whitespace(' '.join([line[5:] for
                line in self.pat_doc.groups[('BSUM', 1)]]))
            # This next line is needed to produce CSV files that can be
            # read by the Python 3 csv module.
        self.pat_doc.brief_summary = PatentText('brief_summary', bsum_txt, other=other)
        drwd_txt = ''
        if ('DRWD', 1) in self.pat_doc.groups:
            drwd_txt = standardize_whitespace(' '.join([line[5:] for
                line in self.pat_doc.groups[('DRWD', 1)]]))
            # This next line is needed to produce CSV files that can be
            # read by the Python 3 csv module.
        self.pat_doc.drawing_description = PatentText('drawing_description', drwd_txt, other=other)
        # claim_ct = 0
        clm_idx = 0
        try:
            for clm_no, clm_txt in get_claims_pftaps(self.pat_doc.groups):
                clm_idx += 1
                # This next line is needed to produce CSV files that can
                # be read by the Python 3 csv module.
                clm_txt = safe_decode(clm_txt)
                other['claim_idx'] = clm_idx
                other['claim_id'] = ''
                other['claim_no'] = clm_no
                clm_ind_flg = 1
                clm_deps = get_deps(clm_txt)
                if clm_deps:
                    clm_ind_flg = 0
                other['ind_flg'] = clm_ind_flg
                other['deps'] = ','.join(clm_deps)
                other['deps_ct'] = len(clm_deps)
                other['ref_ids'] = ''
                other['ref_nos'] = ''
                clm_txt_plus = ' '.join(clm_txt.lower().split())
                clm_txt_plus = ' ' + clm_txt_plus + ' '
                other['or_ct'] = len(clm_txt_plus.split(' or ')) - 1
                other['sf_ct'] = len(clm_txt_plus.split(' selected from ')) - 1
                other['cns_ct'] = len(clm_txt_plus.split(' consisting ')) - 1
                claim = PatentText('claim_text', clm_txt, other=other)
                self.pat_doc.claims.append(claim)
        except:
            raise
        self.groups = self.pat_doc.groups


class PgParser(DocumentParser):
    """
    Parses Pg documents.
    """

    def __init__(self):
        super().__init__()
        self.pat_doc = GrantDocument()

    def reset(self):
        super().reset()
        self.pat_doc = GrantDocument()
        self.pat_doc.source = self.source

    def parse(self, xml):
        soup = BeautifulSoup(xml, 'xml')
        pat_no, kind, iss_dt = get_pat_no_and_kind_and_date_pg(soup)
        pat_no7 = pat8to7(pat_no)
        pat_no8 = pat7to8(pat_no)
        appl_id, file_dt = get_appl_id_and_file_dt_pg(soup)
        self.pat_doc.pat_no = pat_no
        self.pat_doc.pat_no7 = pat_no7
        self.pat_doc.pat_no8 = pat_no8
        self.pat_doc.iss_dt = iss_dt
        self.pat_doc.kind = kind
        self.pat_doc.appl_id = appl_id
        self.pat_doc.file_dt = file_dt
        b540 = soup('B540')
        if b540:
            self.pat_doc.title = standardize_whitespace(b540[0].text.strip())
        other = {
            'appl_id':self.pat_doc.appl_id,
            'pat_no':self.pat_doc.pat_no,
            'pat_no7':self.pat_doc.pat_no7,
            'pat_no8': self.pat_doc.pat_no8,
        }
        self.pat_doc.summary = summary_row(other)
        self.other = other
        self.pat_doc.meta = self.pat_doc.pat_meta()
        abst_txt = []
        for abst in soup('SDOAB'):
            abst_txt.append(abst.text)
        abst_txt = standardize_whitespace(' '.join(
            abst_txt))
        self.pat_doc.abstract = PatentText('abstract', abst_txt, other=other)
        desc_txt = []
        for desc in soup('DETDESC'):
            desc_txt.append(desc.text)
        desc_txt = standardize_whitespace(' '.join(
            desc_txt))
        self.pat_doc.description = PatentText('description', desc_txt, other=other)
        bsum_txt = []
        for bsum in soup('BRFSUM'):
            bsum_txt.append(bsum.text)
        bsum_txt = standardize_whitespace(' '.join(
            bsum_txt))
        self.pat_doc.brief_summary = PatentText('brief_summary', bsum_txt, other=other)
        drwd_txt = []
        for drwd in soup('DRWDESC'):
            drwd_txt.append(drwd.text)
        drwd_txt = standardize_whitespace(' '.join(
            drwd_txt))
        self.pat_doc.drawing_description = PatentText('drawing_description', drwd_txt, other=other)
        clm_idx = 0
        for claims in soup.find_all('SDOCL'):
            for claim in claims.find_all('CLM'):
                clm_txt = claim.text
                clm_txt = standardize_whitespace(clm_txt, remove_leading_number=True)
                clm_idx += 1
                clm_ref_ids = []
                clm_ref_nos = []
                clm_id = claim.attrs.get('ID', '')
                clm_no = clm_id[4:].lstrip(self.lstrip_chars)
                for claim_ref in claim.find_all('CLREF'):
                    clm_ref_ids.append(claim_ref.attrs.get('ID', '').strip())
                    clm_ref_nos.append(standardize_whitespace(
                        claim_ref.text))
                clm_ind_flg = 1
                clm_deps = get_deps(clm_txt)
                if clm_deps:
                    clm_ind_flg = 0
                other['claim_idx'] = clm_idx
                other['claim_id'] = ''
                other['claim_no'] = clm_no
                other['ind_flg'] = clm_ind_flg
                other['deps'] = ','.join(clm_deps)
                other['deps_ct'] = len(clm_deps)
                other['ref_ids'] = ','.join(clm_ref_ids)
                other['ref_nos'] = ','.join(clm_ref_nos)
                clm_txt_plus = ' '.join(clm_txt.lower().split())
                clm_txt_plus = ' ' + clm_txt_plus + ' '
                other['or_ct'] = len(clm_txt_plus.split(' or ')) - 1
                other['sf_ct'] = len(clm_txt_plus.split(' selected from ')) - 1
                other['cns_ct'] = len(clm_txt_plus.split(' consisting ')) - 1
                claim = PatentText('claim_text', clm_txt, other=other)
                self.pat_doc.claims.append(claim)


class IpgParser(DocumentParser):
    """
    Parses Ipg documents.
    """

    def __init__(self):
        super().__init__()
        self.pat_doc = GrantDocument()

    def reset(self):
        super().reset()
        self.pat_doc = GrantDocument()
        self.pat_doc.source = self.source

    def parse(self, xml):
        soup = BeautifulSoup(xml, 'xml')
        pat_no, kind, iss_dt = get_pat_no_and_kind_and_date_ipg(soup)
        pat_no7 = pat8to7(pat_no)
        pat_no8 = pat7to8(pat_no)
        appl_id, file_dt = get_appl_id_and_file_dt_ipg(soup)
        self.pat_doc.pat_no = pat_no
        self.pat_doc.pat_no7 = pat_no7
        self.pat_doc.pat_no8 = pat_no8
        self.pat_doc.iss_dt = iss_dt
        self.pat_doc.kind = kind
        self.pat_doc.appl_id = appl_id
        self.pat_doc.file_dt = file_dt
        title = soup('invention-title')
        if title:
            self.pat_doc.title = standardize_whitespace(title[0].text.strip())
        other = {
            'appl_id':self.pat_doc.appl_id,
            'pat_no':self.pat_doc.pat_no,
            'pat_no7':self.pat_doc.pat_no7,
            'pat_no8': self.pat_doc.pat_no8,
        }
        self.pat_doc.summary = summary_row(other)
        self.other = other
        self.pat_doc.meta = self.pat_doc.pat_meta()
        abst_txt = []
        for abst in soup('abstract'):
            abst_txt.append(abst.text)
        abst_txt = standardize_whitespace(' '.join(
            abst_txt))
        self.pat_doc.abstract = PatentText('abstract', abst_txt, other=other)
        desc = soup.find('description')
        desc_txt = get_xml_proc_inst_text(desc, 'detdesc')
        self.pat_doc.description = PatentText('description', desc_txt, other=other)
        bsum_txt = get_xml_proc_inst_text(desc, 'brfsum')
        self.pat_doc.brief_summary = PatentText('brief_summary', bsum_txt, other=other)
        drwd_txt = []
        for drwd in soup('description-of-drawings'):
            drwd_txt.append(drwd.text)
        drwd_txt = standardize_whitespace(' '.join(
            drwd_txt))
        if not drwd_txt:
            drwd_txt = get_xml_proc_inst_text(desc, 'brief-description-of-drawings')
        self.pat_doc.drawing_description = PatentText('drawing_description', drwd_txt, other=other)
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
                clm_ind_flg = 1
                clm_deps = get_deps(clm_txt)
                if clm_deps:
                    clm_ind_flg = 0
                other['claim_idx'] = clm_idx
                other['claim_id'] = clm_id
                other['claim_no'] = clm_no
                other['ind_flg'] = clm_ind_flg
                other['deps'] = ','.join(clm_deps)
                other['deps_ct'] = len(clm_deps)
                other['ref_ids'] = ','.join(clm_ref_ids)
                other['ref_nos'] = ','.join(clm_ref_nos)
                clm_txt_plus = ' '.join(clm_txt.lower().split())
                clm_txt_plus = ' ' + clm_txt_plus + ' '
                other['or_ct'] = len(clm_txt_plus.split(' or ')) - 1
                other['sf_ct'] = len(clm_txt_plus.split(' selected from ')) - 1
                other['cns_ct'] = len(clm_txt_plus.split(' consisting ')) - 1
                claim = PatentText('claim_text', clm_txt, other=other)
                self.pat_doc.claims.append(claim)


class PaParser(DocumentParser):
    """
    Parses Pa documents.
    """

    def __init__(self):
        super().__init__()
        self.pat_doc = PubDocument()

    def reset(self):
        super().reset()
        self.pat_doc = PubDocument()
        self.pat_doc.source = self.source

    def parse(self, xml):
        soup = BeautifulSoup(xml, 'xml')
        pub_no, kind, pub_dt = get_pub_no_and_kind_and_date_pa(soup)
        appl_id, file_dt = get_appl_id_and_file_dt_pa(soup)
        self.pat_doc.pub_no = pub_no
        self.pat_doc.pub_dt = pub_dt
        self.pat_doc.kind = kind
        self.pat_doc.appl_id = appl_id
        self.pat_doc.file_dt = file_dt
        title = soup('title-of-invention')
        if title:
            self.pat_doc.title = standardize_whitespace(title[0].text.strip())
        other = {
            'appl_id':self.pat_doc.appl_id,
            'pub_no':self.pat_doc.pub_no,
        }
        self.pat_doc.summary = summary_row(other)
        self.other = other
        self.pat_doc.meta = self.pat_doc.pub_meta()
        abst_txt = []
        for abst in soup('subdoc-abstract'):
            abst_txt.append(abst.text)
        abst_txt = standardize_whitespace(' '.join(
            abst_txt))
        self.pat_doc.abstract = PatentText('abstract', abst_txt, other=other)
        desc_txt = []
        for desc in soup('detailed-description'):
            desc_txt.append(desc.text)
        desc_txt = standardize_whitespace(' '.join(
            desc_txt))
        self.pat_doc.description = PatentText('description', desc_txt, other=other)
        bsum_txt = []
        for bsum in soup('summary-of-invention'):
            bsum_txt.append(bsum.text)
        bsum_txt = standardize_whitespace(' '.join(
            bsum_txt))
        self.pat_doc.brief_summary = PatentText('brief_summary', bsum_txt, other=other)
        drwd_txt = []
        for drwd in soup('brief-description-of-drawings'):
            drwd_txt.append(drwd.text)
        drwd_txt = standardize_whitespace(' '.join(
            drwd_txt))
        self.pat_doc.drawing_description = PatentText('drawing_description', drwd_txt, other=other)
        clm_idx = 0
        for claims in soup.find_all('subdoc-claims'):
            for claim in claims.find_all('claim'):
                clm_txt = claim.text
                clm_txt = standardize_whitespace(clm_txt, remove_leading_number=True)
                clm_ref_ids = []
                clm_ref_nos = []
                clm_id = claim.attrs.get('id', '')
                if len(clm_txt) < 20 and ('canceled' in clm_txt.lower() or 'cancelled' in
                    clm_txt.lower()):
                    clm_cnx_flg = 1
                else:
                    clm_cnx_flg = 0
                for claim_ref in claim.find_all('dependent-claim-reference'):
                    clm_ref_ids.append(claim_ref.attrs.get('depends_on', '').strip())
                    clm_ref_nos.append(standardize_whitespace((' ' +
                        claim_ref.text).split()[-1]))
                clm_ind_flg = 1
                clm_deps = get_deps(clm_txt)
                if clm_deps:
                    clm_ind_flg = 0
                for id in get_ids(clm_id):
                    clm_idx += 1
                    clm_num, clm_id = get_clm_num_id(id)
                    other['claim_idx'] = clm_idx
                    other['claim_id'] = clm_id
                    other['claim_no'] = id
                    other['cnx_flg'] = clm_cnx_flg
                    other['ind_flg'] = clm_ind_flg
                    other['deps'] = ','.join(clm_deps)
                    other['deps_ct'] = len(clm_deps)
                    other['ref_ids'] = ','.join(clm_ref_ids)
                    other['ref_nos'] = ','.join(clm_ref_nos)
                    clm_txt_plus = ' '.join(clm_txt.lower().split())
                    clm_txt_plus = ' ' + clm_txt_plus + ' '
                    other['or_ct'] = len(clm_txt_plus.split(' or ')) - 1
                    other['sf_ct'] = len(clm_txt_plus.split(' selected from ')) - 1
                    other['cns_ct'] = len(clm_txt_plus.split(' consisting ')) - 1
                    claim = PatentText('claim_text', clm_txt, other=other)
                    self.pat_doc.claims.append(claim)


class IpaParser(DocumentParser):
    """
    Parses Ipg documents.
    """

    def __init__(self):
        super().__init__()
        self.pat_doc = PubDocument()

    def reset(self):
        super().reset()
        self.pat_doc = PubDocument()
        self.pat_doc.source = self.source

    def parse(self, xml):
        soup = BeautifulSoup(xml, 'xml')
        pub_no, kind, pub_dt = get_pub_no_and_kind_and_date_ipa(soup)
        appl_id, file_dt = get_appl_id_and_file_dt_ipa(soup)
        self.pat_doc.pub_no = pub_no
        self.pat_doc.pub_dt = pub_dt
        self.pat_doc.kind = kind
        self.pat_doc.appl_id = appl_id
        self.pat_doc.file_dt = file_dt
        title = soup('invention-title')
        if title:
            self.pat_doc.title = standardize_whitespace(title[0].text.strip())
        other = {
            'appl_id':self.pat_doc.appl_id,
            'pub_no':self.pat_doc.pub_no,
        }
        self.pat_doc.summary = summary_row(other)
        self.other = other
        self.pat_doc.meta = self.pat_doc.pub_meta()
        abst_txt = []
        for abst in soup('abstract'):
            abst_txt.append(abst.text)
        abst_txt = standardize_whitespace(' '.join(
            abst_txt))
        self.pat_doc.abstract = PatentText('abstract', abst_txt, other=other)
        desc = soup.find('description')
        desc_txt = get_xml_proc_inst_text(desc, 'detailed-description')
        self.pat_doc.description = PatentText('description', desc_txt, other=other)
        bsum_txt = get_xml_proc_inst_text(desc, 'summary-of-invention')
        self.pat_doc.brief_summary = PatentText('brief_summary', bsum_txt, other=other)
        drwd_txt = []
        for drwd in soup('description-of-drawings'):
            drwd_txt.append(drwd.text)
        drwd_txt = standardize_whitespace(' '.join(
            drwd_txt))
        if not drwd_txt:
            drwd_txt = get_xml_proc_inst_text(desc, 'brief-description-of-drawings')
        self.pat_doc.drawing_description = PatentText('drawing_description', drwd_txt, other=other)
        clm_idx = 0
        for claims in soup.find_all('claims'):
            for claim in claims.find_all('claim'):
                clm_txt = claim.text
                clm_txt = standardize_whitespace(clm_txt, remove_leading_number=True)
                clm_ref_ids = []
                clm_ref_nos = []
                clm_no = claim.attrs.get('num', '')
                if len(clm_txt) < 20 and ('canceled' in clm_txt.lower() or 'cancelled' in
                    clm_txt.lower()):
                    clm_cnx_flg = 1
                else:
                    clm_cnx_flg = 0
                for claim_ref in claim.find_all('claim-ref'):
                    clm_ref_ids.append(claim_ref.attrs.get('idref', '').strip())
                    clm_ref_nos.append(standardize_whitespace(claim_ref.text))
                clm_ind_flg = 1
                clm_deps = get_deps(clm_txt)
                if clm_deps:
                    clm_ind_flg = 0
                for num in get_nums(clm_no):
                    clm_idx += 1
                    clm_num, clm_id = get_clm_num_id(num)
                    other['claim_idx'] = clm_idx
                    other['claim_id'] = clm_id
                    other['claim_no'] = num
                    other['cnx_flg'] = clm_cnx_flg
                    other['ind_flg'] = clm_ind_flg
                    other['deps'] = ','.join(clm_deps)
                    other['deps_ct'] = ','.join(clm_deps)
                    other['ref_ids'] = ','.join(clm_ref_ids)
                    other['ref_nos'] = ','.join(clm_ref_nos)
                    clm_txt_plus = ' '.join(clm_txt.lower().split())
                    clm_txt_plus = ' ' + clm_txt_plus + ' '
                    other['or_ct'] = len(clm_txt_plus.split(' or ')) - 1
                    other['sf_ct'] = len(clm_txt_plus.split(' selected from ')) - 1
                    other['cns_ct'] = len(clm_txt_plus.split(' consisting ')) - 1
                    claim = PatentText('claim_text', clm_txt, other=other)
                    self.pat_doc.claims.append(claim)


def main():
    """This is the main entry point when run as a program."""
    return


if '__main__' == __name__:
    main()
