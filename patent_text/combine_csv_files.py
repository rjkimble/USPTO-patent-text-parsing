#!/usr/bin/env python
"""
Combines compatible CSV files into one output file. Reads the field names from
the first file unless the --no-field-names flag is passed or the --field-names
option is used to provide a comma separated list of field names.
"""

__author__ = 'rkimble'


from argparse import ArgumentParser
from bz2 import open as bz2open
from csv import DictReader, DictWriter, field_size_limit, reader, writer
from glob import glob
from gzip import open as gzopen
from locale import format_string, LC_ALL, setlocale
from sys import stderr, stdout
from time import asctime


# The default is too small for the files we use around here:
field_size_limit(64 * 1024 * 1024)
# Yes, it's too small by a LOT. Even 16 * 1024 * 1024 is too small!


def get_args():
    """
    Parses the command line arguments.
    :return: args
    """
    parser = ArgumentParser(description='Combines compatible CSV files.',
        epilog='File compression is determined by the input and output file '
               'extensions.')
    parser.add_argument('filenames', metavar='filenames', type=str, nargs='+',
                        help='CSV file names - (.gz and .bz2 compression OK)')
    parser.add_argument('-n', '--no-field-names', dest='nofieldnames',
        action='store_const', const=True, default=False,
        help='Input files have no field names.')
    parser.add_argument('-f', '--field-names', dest='fieldnames', type=str,
        default='', help='Field names for the output file.')
    parser.add_argument('-o', '--output', dest='output', default='-',
        help='Output file (default is stdout).')
    parser.add_argument('-a', '--append', dest='append', action='store_true',
        help='Append to output file rather than overwrite.')
    parser.add_argument('-q', '--quiet', dest='quiet', action='store_const',
        const=True, default=False, help='''Don't print progress reports.''')
    args = parser.parse_args()
    return args


def format_number(n):
    """
    Formats n with commas.
    :param n (int): the number to be formatted.
    :return: a formatted string representing the number.
    """
    return format_string('%d', n, grouping=True)


def time_stamp_message(msg, out=stdout):
    """
    Prints a time stamped message. Intended to be used to display progress
    reports to stdout.
    :param msg (str): a message to be printed.
    :param out (file): a file pointer to which the time stamped message is to be
    written.
    :return: None.
    """
    """Prints a timestamped message."""
    print(asctime() + ': ' + msg, file=out)
    out.flush()


def main():
    """Main routine."""
    args = get_args()

    verbose = True

    time_stamp_message('Starting.', out=stderr)

    thefilenames = set()
    for filename in args.filenames:
        thefilenames.update(glob(filename))
    thefilenames = list(sorted(thefilenames))

    output = args.output

    if args.append:
        out_mode = 'at'
    else:
        out_mode = 'wt'

    if '-' == output:
        outfp = stdout
    elif output.lower().endswith('.gz'):
        outfp = gzopen(output, out_mode, encoding='utf-8',
            errors='replace')
    elif output.lower().endswith('.bz2'):
        outfp = bz2open(output, out_mode, encoding='utf-8',
            errors='replace')
    else:
        outfp = open(output, out_mode, encoding='utf-8',
            errors='replace')

    csv_writer = None

    row_ct = 0
    for filename in thefilenames:
        time_stamp_message('Reading %s.' % (filename,), out=stderr)
        if filename.lower().endswith('.gz'):
            csv_in = gzopen(filename, 'rt', encoding='utf-8', 
                errors='replace')
        elif filename.lower().endswith('.bz2'):
            csv_in = bz2open(filename, 'rt', encoding='utf-8', 
                errors='replace')
        else:
            csv_in = open(filename, 'rt', encoding='utf-8', 
                errors='replace')

        if args.nofieldnames:
            csv_reader = reader(csv_in)
        else:
            csv_reader = DictReader(csv_in)

        # For the first input file, open the writer:
        if not csv_writer:
            if args.nofieldnames:
                csv_writer = writer(outfp)
                if not args.append:
                    if args.fieldnames:
                        csv_writer.writerow(args.fieldnames.split(','))
            else:
                if args.fieldnames:
                    csv_writer = DictWriter(outfp, args.fieldnames.split(','), extrasaction='ignore')
                else:
                    csv_writer = DictWriter(outfp, csv_reader.fieldnames, extrasaction='ignore')
                if not args.append:
                    try:
                        csv_writer.writeheader()
                    except:
                        csv_writer.writerow(dict(zip(csv_reader.fieldnames,
                            csv_reader.fieldnames)))

        for row in csv_reader:
            row_ct += 1
            csv_writer.writerow(row)
            
        csv_in.close()
        del csv_in

        time_stamp_message('-- %s rows read.' % (format_number(row_ct),),
                           out=stderr)

    time_stamp_message('Finished.', out=stderr)
    outfp.flush()
    outfp.close()

    return


if '__main__' == __name__:
    main()
