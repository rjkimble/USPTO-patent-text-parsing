#!/usr/bin/env python
"""Simple program to analyze CSV files and generate sample headers CSV file."""

__author__ = 'rkimble'


from collections import defaultdict, OrderedDict
from csv import DictReader, DictWriter, Sniffer, field_size_limit, excel
from csv import QUOTE_NONE
from glob import glob
from gzip import open as gzopen
from os.path import basename, isfile, splitext
from sys import argv, stderr, stdout
from time import asctime, strptime
from xml.sax import parse
from xml.sax.handler import ContentHandler
from zipfile import is_zipfile, ZipFile


BLOCK_SIZE = 100000


DATE_FORMATS = r'''
%Y-%m-%d 00:00:00
%Y-%b-%d 00:00:00
%Y%m%d
%Y%b%d
%Y-%m-%d
%Y-%b-%d
%d-%b-%y
%m/%d/%Y
%Y-%m-%d 00:00
'''.strip().splitlines()


TIMESTAMP_FORMATS = r'''
%Y%m%d%H%M
%Y%m%d%H%M%S
%Y-%m-%d %H:%M
%Y-%m-%d %H:%M:%S
%a %b %d %H:%M:%S %Z %Y
'''.strip().splitlines()


def is_date(s):
    """Tests input string to see if it represents a date value."""
    global DATE_FORMATS
    if 8 > len(s):
        return False
    for place, dt_fmt in enumerate(DATE_FORMATS):
        try:
            dt = strptime(s, dt_fmt)
            if place:
                DATE_FORMATS.remove(dt_fmt)
                DATE_FORMATS = [dt_fmt] + DATE_FORMATS
            return True
        except:
            pass
    return False


def is_timestamp(s):
    """Tests input string to see if it represents a timestamp value."""
    global TIMESTAMP_FORMATS
    if 12 > len(s):
        return False
    for place, ts_fmt in enumerate(TIMESTAMP_FORMATS):
        try:
            ts = strptime(s, ts_fmt)
            if place:
                TIMESTAMP_FORMATS.remove(ts_fmt)
                TIMESTAMP_FORMATS = [ts_fmt] + TIMESTAMP_FORMATS
            return True
        except:
            pass
    return False


def zero():
    return 0


class FieldAnalyzer(object):
    """Analyzes contents passed to it."""

    def __init__(self):
        self.instance_count = 0
        self.empty_str_count = 0
        self.int_value_count = 0
        self.float_value_count = 0
        self.date_value_count = 0
        self.timestamp_value_count = 0
        self.date_or_timestamp_value_count = 0
        self.min_int_value = None
        self.max_int_value = None
        self.min_float_value = None
        self.max_float_value = None
        self.max_str_len = 0

    def analyze(self, contents):
        """Analyzes the contents and updates the instance variables."""
        # Normalize and convert to ASCII:
        if contents is None:
            contents = ''
        contents = str(contents).strip()
        self.instance_count += 1
        if not contents:
            self.empty_str_count += 1
            return
        self.max_str_len = max(self.max_str_len, len(contents))
        int_value = None
        try:
            int_value = int(contents)
            is_int = True
            self.int_value_count += 1
        except ValueError:
            is_int = False
        float_value = None
        try:
            float_value = float(contents)
            is_float = True
            self.float_value_count += 1
        except ValueError:
            is_float = False
        if is_int:
            if self.min_int_value is None:
                self.min_int_value = int_value
                self.max_int_value = int_value
            else:
                self.min_int_value = min(self.min_int_value, int_value)
                self.max_int_value = max(self.max_int_value, int_value)
        if is_float:
            if self.min_float_value is None:
                self.min_float_value = float_value
                self.max_float_value = float_value
            else:
                self.min_float_value = min(self.min_float_value, float_value)
                self.max_float_value = max(self.max_float_value, float_value)
        is_date_or_timestamp = 0
        if is_date(contents):
            self.date_value_count += 1
            is_date_or_timestamp = 1
        if is_timestamp(contents):
            self.timestamp_value_count += 1
            is_date_or_timestamp = 1
        self.date_or_timestamp_value_count += is_date_or_timestamp

    def to_columns(self):
        """Returns a dictionary for updating a row with values recorded."""
        columns = OrderedDict()
        for key, value in (
            ('instance_count', self.instance_count),
            ('empty_str_count', self.empty_str_count),
            ('int_value_count', self.int_value_count),
            ('float_value_count', self.float_value_count),
            ('date_value_count', self.date_value_count),
            ('timestamp_value_count', self.timestamp_value_count),
            ('date_or_timestamp_value_count',
                self.date_or_timestamp_value_count),
            ('min_int_value', self.min_int_value),
            ('max_int_value', self.max_int_value),
            ('min_float_value', self.min_float_value),
            ('max_float_value', self.max_float_value),
            ('max_str_len', self.max_str_len),
        ):
            columns[key] = value
        return columns

    def stata_type(self):
        """Returns the best guess of the appropriate Stata type."""
        if self.instance_count == self.empty_str_count:
            return 'str1'
        DATE = 1
        TIMESTAMP = 2
        INT = 3
        FLOAT = 4
        STR = 5
        nonempty_str_ct = self.instance_count - self.empty_str_count
        counts = [(-nonempty_str_ct, STR)]
        counts.append((-self.int_value_count, INT))
        counts.append((-self.float_value_count, FLOAT))
        counts.append((-self.date_value_count, DATE))
        counts.append((-self.date_or_timestamp_value_count, TIMESTAMP))
        TYPE = list(sorted(counts))[0][-1]
        if STR == TYPE:
            if 20 < self.max_str_len:
                typ_ = 'strL'
            else:
                typ_ = 'str%d' % (self.max_str_len,)
        elif DATE == TYPE:
            typ_ = 'date'
        elif TIMESTAMP == TYPE:
            typ_ = 'datetime'
        elif FLOAT == TYPE:
            typ_ = 'float'
        elif INT == TYPE:
            if -127 <= self.min_int_value and 100 >= self.max_int_value:
                typ_ = 'byte'
            elif -32767 <= self.min_int_value and 32740 >= self.max_int_value:
                typ_ = 'int'
            elif -2147483647 <= self.min_int_value and 2147483620 >= self.max_int_value:
                typ_ = 'long'
            else:
                typ_ = 'float'
        return typ_


def write_analysis(vars, analyzers, analysis_fn):
    """Writes the analysis contained in the analyzers in vars order."""
    analysis_fp = open(analysis_fn, 'w', encoding='utf-8', errors='replace')
    fieldnames = ['var']
    fieldnames.extend(analyzers[vars[0]].to_columns().keys())
    writer = DictWriter(analysis_fp, fieldnames)
    writer.writerow(dict(zip(fieldnames, fieldnames)))
    for var in vars:
        row = {'var': var}
        analyzer = analyzers[var]
        row.update(analyzer.to_columns())
        writer.writerow(row)
    analysis_fp.close()
    return


def write_headers(vars, analyzers, headers_fn):
    """
    Writes a header file based on the analysis contained in the analyzers.
    """
    headers_fp = open(headers_fn, 'wt', encoding='utf-8', errors='replace')
    fieldnames = 'var,new_varname,type,format,label'.split(',')
    writer = DictWriter(headers_fp, fieldnames)
    writer.writeheader()
    for var in vars:
        row = {'var':var, 'new_varname':var.lower(), 'format':'', 'label':var}
        analyzer = analyzers[var]
        row['type'] = analyzer.stata_type()
        writer.writerow(row)
    headers_fp.close()
    return


def analyze(fn):
    """Analyzes the named CSV file data."""
    if fn.endswith('.gz'):
        root0, ext0 = splitext(fn)
        root, ext1 = splitext(root0)
        ext = ext1 + ext0
        fp = gzopen(fn, 'rt', encoding='utf-8', errors='replace')
    else:
        root, ext = splitext(fn)
        fp = open(fn, 'rt', encoding='utf-8', errors='replace')
    analysis_fn = root + '_analysis.csv'
    hdrs_fn = root + '_hdrs.csv'
    try:
        dia = Sniffer().sniff(fp.read(100000), delimiters=',\t;')
    except:
        dia = excel
    if '\t' == dia.delimiter:
        dia.quoting = QUOTE_NONE
    fp.seek(0)
    reader = DictReader(fp, dialect=dia)
    analyzers = defaultdict(FieldAnalyzer)
    # Read the data:
    gap = 1
    counter = 0
    block_count = 0
    try:
        for rownum, row in enumerate(reader):
            counter += 1
            if gap == counter:
                counter = 0
                block_count += 1
                if BLOCK_SIZE == block_count:
                    block_count = 0
                    gap *= 2
                for field in reader.fieldnames:
                    analyzers[field].analyze(row[field])
    except:
        print('Last read row number: '+ str(1 + rownum))
        raise
    fp.close()
    # Write the analysis and proposed header files:
    write_analysis(reader.fieldnames, analyzers, analysis_fn)
    write_headers(reader.fieldnames, analyzers, hdrs_fn)
    return


def main():
    """Main routine."""
    fns = set()
    for fn in argv[1:]:
        fns.update(glob(fn))
    fns = list(sorted(fns))
    goodfns = []
    for fn in fns:
        if not isfile(fn):
            print('*** %s not found' % (fn,), file=stderr)
        elif fn.endswith('_analysis.csv') or fn.endswith('_hdrs.csv'):
            # Cowardly skipping files generated by this program.
            pass
        else:
            goodfns.append(fn)
    for fn in goodfns:
        analyze(fn)
    return


field_size_limit(64 * 1024 * 1024)
if '__main__' == __name__:
    main()
