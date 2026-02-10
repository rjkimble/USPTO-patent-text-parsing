#!/usr/bin/env python


from argparse import ArgumentParser
from csv import DictWriter
from glob import glob
from gzip import GzipFile
from os import remove
from os.path import basename, isfile, splitext
from sys import stderr, stdout


from patent_text.appft_text_extractors import text_extractor
from patent_text.text_common import time_stamp_message


__author__ = 'rkimble'


def get_args():
    """
    Parses the command line arguments.
    :return: args
    """
    parser = ArgumentParser(description='Extract claims from APPFT zip files.')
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
    return


if '__main__' == __name__:
    main()
