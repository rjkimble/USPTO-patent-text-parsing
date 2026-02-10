#!/usr/bin/env python


from collections import defaultdict
from datetime import datetime
from io import TextIOWrapper
from sys import stderr
from zipfile import is_zipfile, ZipFile

from bs4 import BeautifulSoup

from patent_text.text_common import pat8to7, safe_decode


__author__ = 'rkimble'


xml_ct = None
claims_log_fp = None


def set_xml_ct(ct):
    global xml_ct
    xml_ct = ct


def get_xml_ct():
    global xml_ct
    return xml_ct


def set_claims_log_fp(fp):
    global claims_log_fp
    claims_log_fp = fp


def get_claims_log_fp():
    global claims_log_fp
    return claims_log_fp


def split_into_docs_pftaps(file_ptr):
    """
    Reads the data from the file referenced by the argument and generates
    individual patent documents as lists of lines of text.
    :param file_ptr: a file opened for reading
    :return: a PATFT-formatted text document as a list of text lines. See the
    Patent Full Text APS Doc (Green Book) documentation at
    https://bulkdata.uspto.gov/data/patent/grant/redbook/fulltext/1976/PatentFullTextAPSDoc_GreenBook.pdf.
    """
    global xml_ct
    global claims_log_fp
    xml_ct = 0
    lines = []
    no_patn_so_far = True
    for line in file_ptr:
        line = line.rstrip()
        if line == 'PATN': # Logical Group: Patent Bibliographic Information
            no_patn_so_far = False
            xml_ct += 1
            if lines:
                yield lines
            lines = [line]
        elif no_patn_so_far:
            continue
        else:
            lines.append(line)
    if lines:
        yield lines


def split_into_docs_pg(file_ptr):
    """
    Reads the data from the file referenced by the argument and generates
    individual patent documents as lists of lines of text.
    :param file_ptr: a file opened for reading
    :return: an XML document as a string. See the Patent Grant Full Text
    Data/XML Version 2.5 DTD and other documentation at
    https://bulkdata.uspto.gov/data/patent/grant/redbook/2002/GrantV2-5DTD.zip.
    """
    global xml_ct
    global claims_log_fp
    xml_ct = 0
    lines = []
    for line in file_ptr:
        if str == type(line):
            line = safe_decode(line)
        if line.strip().startswith('<?xml'):
            xml_ct += 1
            if lines:
                if ('</PATDOC>'
                        == lines[-1].strip()):
                    # Only process patent applications. Ignore sequences.
                    yield ''.join(lines)
                else:
                    for line2 in lines:
                        claims_log_fp.write(line2)
            lines = []
        if line.strip():
            lines.append(line)
    if lines:
        if ('</PATDOC>'
                == lines[-1].strip()):
            # Only process patent applications. Ignore sequences.
            yield ''.join(lines)
        else:
            for line2 in lines:
                claims_log_fp.write(line2)


def split_into_docs_ipg(file_ptr):
    """
    Reads the data from the file referenced by the argument and generates
    individual patent documents as lists of lines of text.
    :param file_ptr: a file opened for reading
    :return: an XML document as a string. See the Patent Grant Full Text
    Data/XML Version 4.5 ICE DTD and other documentation at
    https://bulkdata.uspto.gov/data/patent/grant/redbook/2015/us-patent-grant-v45-2014-04-03.dtd.
    """
    global xml_ct
    global claims_log_fp
    xml_ct = 0
    lines = []
    for line in file_ptr:
        if type(line) == type(''):
            line = safe_decode(line)
        if line.strip().startswith('<?xml'):
            xml_ct += 1
            if lines:
                if '</us-patent-grant>' == lines[-1].strip():
                    # Only process patent applications. Ignore sequences.
                    yield ''.join(lines)
                elif ('</sequence-cwu>' == lines[-1].strip()):
                    # Only process patent applications. Ignore sequences.
                    pass
                else:
                    for line2 in lines:
                        claims_log_fp.write(line2)
            lines = []
        if line.strip():
            lines.append(line)
    if lines:
        if '</us-patent-grant>' == lines[-1].strip():
            # Only process patent applications. Ignore sequences.
            yield ''.join(lines)
        elif ('</sequence-cwu>' == lines[-1].strip()):
            # Only process patent applications. Ignore sequences.
            pass
        else:
            for line2 in lines:
                claims_log_fp.write(line2)


def split_into_sections(file_ptr):
    """
    Reads the data from the file referenced by the argument and generates
    individual XML documents parsed by BeautifulSoup.
    :param file_ptr: a file opened for reading
    :return: a dictionary of claim attributes
    """
    for doc in split_into_docs_pftaps(file_ptr):
        sections = defaultdict(list)
        pat_no = ''
        iss_dt = ''
        series_cd = ''
        appl_no = ''
        appl_id = ''
        file_dt = ''
        no_clms = 0
        appl_ty = ''
        pub_lvl = ''
        section = None
        for line in doc:
            line = line.rstrip()
            sections['doc'].append(line)
            if 4 == len(line) and not ' ' in line:
                section = line
            elif None == section:
                continue
            else:
                sections[section].append(line)
                if 'PATN' == section:
                    if line.startswith('WKU  '):
                        pat_no = line[5:13]
                    elif line.startswith('ISD  '):
                        iss_dt = line[5:13]
                        try:
                            iss_dt = datetime.strptime(iss_dt, '%Y%m%d'
                                ).isoformat()[:10]
                        except:
                            iss_dt = ''
                    elif line.startswith('SRC  '):
                        series_cd = line[5]
                    elif line.startswith('APN  '):
                        appl_no = line[5:11]
                    elif line.startswith('APT  '):
                        appl_ty = line[5]
                    elif line.startswith('APD  '):
                        file_dt = line[5:13]
                        try:
                            file_dt = datetime.strptime(file_dt, '%Y%m%d'
                                ).isoformat()[:10]
                        except:
                            file_dt = ''
                    elif line.startswith(('PBL  ')):
                        pub_lvl = line[5]
                    elif line.startswith('NCL  '):
                        try:
                            no_clms = int(line[5:].strip())
                        except:
                            pass
        if sections:
            sections['pat_no'] = pat8to7(pat_no)
            sections['iss_dt'] = iss_dt
            sections['appl_ty'] = appl_ty
            sections['pub_lvl'] = pub_lvl
            if series_cd and appl_no:
                appl_id = '%s%s' % (('0%s' % (series_cd,))[-2:], appl_no)
            sections['appl_id'] = appl_id
            sections['file_dt'] = file_dt
            sections['no_clms'] = no_clms
            yield sections


def split_into_soups(file_ptr, split_into_docs):
    """
    Reads the data from the file referenced by the argument and generates
    individual XML documents parsed by BeautifulSoup.
    :param file_ptr: a file opened for reading
    :return: a BeautifulSoup instance
    """
    for doc in split_into_docs(file_ptr):
        soup = BeautifulSoup(doc, 'xml')
        yield soup


def get_file_ptr(filename):
    """
    Checks the file referred to by filename. If it's a zip file, opens the
    contained XML file for reading. Otherwise just opens the file for reading.
    :param filename: file input_filename
    :return: file pointer, input_filename of file
    """
    if is_zipfile(filename):
        zip_file = ZipFile(filename, 'r')
        for name in sorted(set(zip_file.namelist())):
            if name.lower().endswith('.sgm'):
                continue
            file_ptr = zip_file.open(name, 'r')
            file_ptr = TextIOWrapper(file_ptr, encoding='utf-8', errors='replace')
            yield file_ptr, '%s(%s)' % (filename, name)
    else:
        file_ptr = open(filename, 'rt', encoding='utf-8', errors='replace')
        yield file_ptr, filename


def get_first_file_ptr(filename):
    """
    Checks the file referred to by filename. If it's a zip file, opens the
    contained XML file for reading. Otherwise just opens the file for reading.
    :param filename: file input_filename
    :return: file pointer, input_filename of file
    """
    if is_zipfile(filename):
        zip_file = ZipFile(filename, 'r')
        for name in sorted(set(zip_file.namelist())):
            if name.lower().endswith('.sgm'):
                continue
            file_ptr = zip_file.open(name, 'r')
            file_ptr = TextIOWrapper(file_ptr, encoding='utf-8', errors='replace')
            return file_ptr, '%s(%s)' % (filename, name)
    else:
        file_ptr = open(filename, 'rt', encoding='utf-8', errors='replace')
        return file_ptr, filename


def main():
    """Main routine."""
    print('This module is not designed to be run in a standalone fashion.',
          file=stderr)
    return


if '__main__' == __name__:
    main()
