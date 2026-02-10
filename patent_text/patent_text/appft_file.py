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


def split_into_docs_pa(file_ptr):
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
                if '</patent-application-publication>' == lines[-1].strip():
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
        if '</patent-application-publication>' == lines[-1].strip():
            # Only process patent applications. Ignore sequences.
            yield ''.join(lines)
        elif ('</sequence-cwu>' == lines[-1].strip()):
            # Only process patent applications. Ignore sequences.
            pass
        else:
            for line2 in lines:
                claims_log_fp.write(line2)


def split_into_docs_ipa(file_ptr):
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
                if '</us-patent-application>' == lines[-1].strip():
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
        if '</us-patent-application>' == lines[-1].strip():
            # Only process patent applications. Ignore sequences.
            yield ''.join(lines)
        elif ('</sequence-cwu>' == lines[-1].strip()):
            # Only process patent applications. Ignore sequences.
            pass
        else:
            for line2 in lines:
                claims_log_fp.write(line2)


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
