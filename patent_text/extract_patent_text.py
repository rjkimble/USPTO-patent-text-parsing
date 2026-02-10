#!/usr/bin/env python
"""This program extracts various text elements from downloaded USPTO ."""


from argparse import ArgumentParser
from collections import defaultdict
from csv import DictWriter, field_size_limit
from glob import glob
from gzip import open as gzopen
from os.path import basename, dirname, isfile, join, splitext
from sys import argv, stderr

from patent_text.extractor import FileExtractorFactory
from patent_text.parser import DocumentParserFactory, get_doc_type
from patent_text.text_common import time_stamp_message


author = 'rjkimble'


field_size_limit(64 * 1024 * 1024)

grant_fields = defaultdict(list)
for entity, field in  [tuple(line.strip().split(',')) for line in '''
meta,appl_id
meta,pat_no
meta,pat_no7
meta,pat_no8
meta,iss_dt
meta,kind
meta,file_dt
meta,title
meta,abst_flg
meta,bsum_flg
meta,detd_flg
meta,draw_flg
meta,claims_ct
meta,source
meta,source_idx
abst,appl_id
abst,pat_no
abst,pat_no7
abst,pat_no8
abst,char_ct
abst,word_ct
abst,nltk_word_ct
abst,nltk_uniq_word_ct
abst,nltk_uniq_stem_ct
abst,abstract
detd,appl_id
detd,pat_no
detd,pat_no7
detd,pat_no8
detd,char_ct
detd,word_ct
detd,nltk_word_ct
detd,nltk_uniq_word_ct
detd,nltk_uniq_stem_ct
detd,description
bsum,appl_id
bsum,pat_no
bsum,pat_no7
bsum,pat_no8
bsum,char_ct
bsum,word_ct
bsum,nltk_word_ct
bsum,nltk_uniq_word_ct
bsum,nltk_uniq_stem_ct
bsum,brief_summary
draw,appl_id
draw,pat_no
draw,pat_no7
draw,pat_no8
draw,char_ct
draw,word_ct
draw,nltk_word_ct
draw,nltk_uniq_word_ct
draw,nltk_uniq_stem_ct
draw,drawing_description
claims,appl_id
claims,pat_no
claims,pat_no7
claims,pat_no8
claims,char_ct
claims,word_ct
claims,nltk_word_ct
claims,nltk_uniq_word_ct
claims,nltk_uniq_stem_ct
claims,or_ct
claims,sf_ct
claims,cns_ct
claims,claim_idx
claims,claim_id
claims,claim_no
claims,ind_flg
claims,deps_ct
claims,ref_ids
claims,ref_nos
claims,deps
claims,claim_text
claim_summaries,appl_id
claim_summaries,pat_no
claim_summaries,pat_no7
claim_summaries,pat_no8
claim_summaries,claim_ct
claim_summaries,ind_ct
claim_summaries,ind_word_ct
claim_summaries,ind_word_ct_min
claim_summaries,ind_nltk_word_ct
claim_summaries,ind_nltk_word_ct_min
claim_summaries,ind_nltk_uniq_word_ct_min
claim_summaries,ind_nltk_uniq_stem_ct_min
claim_summaries,ind_char_ct
claim_summaries,ind_char_ct_min
claim_summaries,ind_or_ct
claim_summaries,ind_sf_ct
claim_summaries,ind_cns_ct
claim_summaries,dep_ct
claim_summaries,dep_word_ct
claim_summaries,dep_word_ct_min
claim_summaries,dep_nltk_word_ct
claim_summaries,dep_nltk_word_ct_min
claim_summaries,dep_nltk_uniq_word_ct_min
claim_summaries,dep_nltk_uniq_stem_ct_min
claim_summaries,dep_char_ct
claim_summaries,dep_char_ct_min
claim_summaries,dep_or_ct
claim_summaries,dep_sf_ct
claim_summaries,dep_cns_ct
claim_summaries,first_clm_word_ct
claim_summaries,first_clm_char_ct
claim_summaries,first_clm_nltk_word_ct
claim_summaries,first_clm_nltk_uniq_word_ct
claim_summaries,first_clm_nltk_uniq_stem_ct
'''.strip().splitlines()]:
    grant_fields[entity].append(field)

pgpub_fields = defaultdict(list)
for entity, field in  [tuple(line.strip().split(',')) for line in '''
meta,appl_id
meta,pub_no
meta,pub_dt
meta,kind
meta,file_dt
meta,title
meta,abst_flg
meta,bsum_flg
meta,detd_flg
meta,draw_flg
meta,claims_ct
meta,source
meta,source_idx
abst,appl_id
abst,pub_no
abst,char_ct
abst,word_ct
abst,nltk_word_ct
abst,nltk_uniq_word_ct
abst,nltk_uniq_stem_ct
abst,abstract
detd,appl_id
detd,pub_no
detd,char_ct
detd,word_ct
detd,nltk_word_ct
detd,nltk_uniq_word_ct
detd,nltk_uniq_stem_ct
detd,description
bsum,appl_id
bsum,pub_no
bsum,char_ct
bsum,word_ct
bsum,nltk_word_ct
bsum,nltk_uniq_word_ct
bsum,nltk_uniq_stem_ct
bsum,brief_summary
draw,appl_id
draw,pub_no
draw,char_ct
draw,word_ct
draw,nltk_word_ct
draw,nltk_uniq_word_ct
draw,nltk_uniq_stem_ct
draw,drawing_description
claims,appl_id
claims,pub_no
claims,char_ct
claims,word_ct
claims,nltk_word_ct
claims,nltk_uniq_word_ct
claims,nltk_uniq_stem_ct
claims,or_ct
claims,sf_ct
claims,cns_ct
claims,claim_idx
claims,claim_id
claims,claim_no
claims,cnx_flg
claims,ind_flg
claims,deps_ct
claims,ref_ids
claims,ref_nos
claims,deps
claims,claim_text
claim_summaries,appl_id
claim_summaries,pub_no
claim_summaries,claim_ct
claim_summaries,ind_ct
claim_summaries,ind_word_ct
claim_summaries,ind_word_ct_min
claim_summaries,ind_nltk_word_ct
claim_summaries,ind_nltk_word_ct_min
claim_summaries,ind_nltk_uniq_word_ct_min
claim_summaries,ind_nltk_uniq_stem_ct_min
claim_summaries,ind_char_ct
claim_summaries,ind_char_ct_min
claim_summaries,ind_or_ct
claim_summaries,ind_sf_ct
claim_summaries,ind_cns_ct
claim_summaries,dep_ct
claim_summaries,dep_word_ct
claim_summaries,dep_word_ct_min
claim_summaries,dep_nltk_word_ct
claim_summaries,dep_nltk_word_ct_min
claim_summaries,dep_nltk_uniq_word_ct_min
claim_summaries,dep_nltk_uniq_stem_ct_min
claim_summaries,dep_char_ct
claim_summaries,dep_char_ct_min
claim_summaries,dep_or_ct
claim_summaries,dep_sf_ct
claim_summaries,dep_cns_ct
claim_summaries,cnx_ct
claim_summaries,first_clm_word_ct
claim_summaries,first_clm_char_ct
claim_summaries,first_clm_nltk_word_ct
claim_summaries,first_clm_nltk_uniq_word_ct
claim_summaries,first_clm_nltk_uniq_stem_ct
'''.strip().splitlines()]:
    pgpub_fields[entity].append(field)


def get_args():
    """
    Parses the command line arguments.
    :return: args
    """
    parser = ArgumentParser(description=
        'Extract claims from USPTO patent grant and application zip files.')
    parser.add_argument('zip_files', metavar='zipfn', type=str, nargs='+',
                        help='a zip file input_filename')
    parser.add_argument('-f', '--force', dest='force', action='store_true',
                        default=False,
                        help='force overwrite of existing output files')
    parser.add_argument('-o', '--outdir', dest='outdir', type=str, default='',
                        help='output directory (instead of same directory as '
                             'imput file')
    args = parser.parse_args()
    return args


def get_output_file(filename, entity_name, outdir):
    """
    Computes the path name of the output file for the given input filename and
    entity.
    """
    dn = dirname(filename)
    bn = basename(filename)
    root, ext = splitext(bn)
    if outdir:
        dn = outdir
    fn = '%s_%s.csv.gz' % (root, entity_name)
    return join(dn, fn)


def get_open(filename):
    if filename.lower().endswith('.gz'):
        return gzopen
    return open


def get_writer(output_file, fieldnames):
    fp = get_open(output_file)(output_file, 'wt', encoding='utf-8',
        errors='replace')
    writer = DictWriter(fp, fieldnames, extrasaction='ignore')
    writer.writeheader()
    return writer


def main():
    """This is the main entry point when run as a program."""
    print(argv)
    args = get_args()
    outdir = args.outdir
    filenames = set()
    for filename in args.zip_files:
        filenames.update(glob(filename))
    filenames = list(sorted(filenames))
    for filename in filenames:
        time_stamp_message('Reading %s:' % (filename,))
        file_extractor = FileExtractorFactory.get_file_extractor(filename)
        doc_parser = DocumentParserFactory.get_document_parser(filename)
        doc_type = get_doc_type(type(doc_parser))
        if 'grant' == doc_type:
            doc_fields = grant_fields
        else:
            doc_fields = pgpub_fields
        writers = {}
        for entity in doc_fields:
            output_file = get_output_file(filename, entity, outdir)
            writers[entity] = get_writer(output_file, doc_fields[entity])
        for source_idx, source in enumerate(file_extractor):
            doc_parser.reset()
            doc_parser.parse(source)
            doc = doc_parser.pat_doc
            meta = {
                'filename':basename(filename),
                'source_idx':(source_idx + 1),
                'abst_flg': 0,
                'bsum_flg': 0,
                'detd_flg': 0,
                'draw_flg': 0,
            }
            meta.update(doc.meta)
            if doc.abstract:
                writers['abst'].writerow(doc.abstract)
                meta['abst_flg'] = 1
            if doc.brief_summary:
                writers['bsum'].writerow(doc.brief_summary)
                meta['bsum_flg'] = 1
            if doc.description:
                writers['detd'].writerow(doc.description)
                meta['detd_flg'] = 1
            if doc.drawing_description:
                writers['draw'].writerow(doc.drawing_description)
                meta['draw_flg'] = 1
            writers['claims'].writerows(doc.claims)
            meta['claims_ct'] = len(doc.claims)
            doc.compute_stats()
            writers['claim_summaries'].writerow(doc.summary.as_row())
            writers['meta'].writerow(meta)
        file_extractor.file_ptr.close()
        file_extractor.archived_fp.close()
        file_extractor.zip_file.close()
        time_stamp_message('%s documents parsed.' % (1 + source_idx,))
    return


if '__main__' == __name__:
    main()
