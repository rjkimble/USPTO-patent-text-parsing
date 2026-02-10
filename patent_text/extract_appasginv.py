#!/usr/bin/env python

from csv import DictReader
from os.path import basename
from sys import argv

from bs4 import BeautifulSoup

from patent_text.extractor import FileExtractorFactory
from patent_text.appasginv.datawalker import DataWalker
from patent_text.appasginv.tagspecs import TagSpecs


def get_appl_id(soup):
    appl_id = 'NOT FOUND'
    doc_id = None
    app_ref = soup.find('subdoc-bibliographic-information')
    if app_ref:
        doc_id = app_ref.find('domestic-filing-data')
    else:
        app_ref = soup.find('application-reference')
        if app_ref:
            doc_id = app_ref.find('document-id')
    if doc_id:
        doc_nr = doc_id.find('doc-number')
        if doc_nr:
            appl_id = doc_nr.text
    return appl_id


def get_pub_no(soup):
    pub_no = 'NOT FOUND'
    pub_ref = soup.find('subdoc-bibliographic-information')
    if pub_ref:
        pass
    else:
        pub_ref = soup.find('publication-reference')
    if pub_ref:
        doc_id = pub_ref.find('document-id')
        if doc_id:
            doc_nr = doc_id.find('doc-number')
            if doc_nr:
                pub_no = doc_nr.text
    return pub_no


def main():
    """Main routine."""
    source_fn = argv[1]
    specsfp = open('appasginv_tags_plus.csv', 'rt')
    specs_reader = DictReader(specsfp)
    outdir = 'appasginv_data'
    prefix = basename(source_fn).split('.')[0] + '_'
    tagspecs = TagSpecs(specs_reader, outdir, prefix)
    specsfp.close()
    print('tagspecs created.')
    dw = DataWalker(tagspecs)
    print('dw created.')
    ext = FileExtractorFactory.get_file_extractor(source_fn)
    print('ext created.')
    usapps_ct = 0
    for idx, doc in enumerate(ext):
        soup = BeautifulSoup(doc, 'xml')
        appl_id = get_appl_id(soup)
        pub_no = get_pub_no(soup)
        # apps_tag = soup.find('applicants')
        # if apps_tag:
        #     dw.walk(apps_tag, appl_id, pub_no)
        # asgs_tag = soup.find('assignees')
        # if asgs_tag:
        #     dw.walk(asgs_tag, appl_id, pub_no)
        # invs_tag = soup.find('inventors')
        # if invs_tag:
        #     dw.walk(invs_tag, appl_id, pub_no)
        usapps_tag = soup.find('us-applicants')
        if usapps_tag:
            usapps_ct += 1
            dw.walk(usapps_tag, appl_id, pub_no)
        # if 10 <= usapps_ct:
        #     break
    tagspecs.close()
    return


if '__main__' == __name__:
    main()
