#!/usr/bin/env python
"""
Provides useful methods for parsing PGPubs XML.
"""

from collections import defaultdict
#import patent_text as pt
from csv import DictReader, DictWriter, reader, writer
from gzip import open as gzopen
from os.path import abspath, basename, isdir, join, splitext
from random import seed, sample, choice

from bs4 import BeautifulSoup
from bs4.element import NavigableString, Tag

import patent_text.extractor


class TagWalker():

    def __init__(self):
        self.stack = []
        self.names_seen = defaultdict(int)
        self.child_counts = defaultdict(int)
        self.current_counts = defaultdict(int)
        self.child_names = defaultdict(set)
        self.max_depth = 0
        return

    def stack_name(self, stack):
        return '.'.join([tag.name for tag in stack])

    def walk(self, tag):
        # Start tag:
        parent_stack = tuple(self.stack)
        parent_name = self.stack_name(parent_stack)
        self.stack.append(tag)
        current_stack = tuple(self.stack)
        current_name = self.stack_name(current_stack)
        self.names_seen[current_name] += 1
        self.max_depth = max(self.max_depth, len(current_stack))
        self.current_counts[current_name] += 1
        if parent_stack:
            self.child_names[parent_name].add(current_name)
        
        # Handle attributes
        for attr in tag.attrs:
            self.max_depth = max(self.max_depth, 1 + len(current_stack))
            attr_name = current_name + '.@' + attr
            self.names_seen[attr_name] += 1
            self.child_names[current_name].add(attr_name)
            self.current_counts[attr_name] += 1
        
        # Walk children:
        for child in tag.children:
            if type(child) is Tag:
                self.walk(child)
        
        # End tag:
        for name in self.child_names[current_name]:
            self.child_counts[name] = max(self.child_counts[name], self.current_counts[name])
            self.current_counts[name] = 0
        self.stack.pop()


class DataWalker():

    def __init__(self, tagspecs):
        self.stack = []
        #self.names_seen = defaultdict(int)
        #self.child_counts = defaultdict(int)
        #self.current_counts = defaultdict(int)
        self.child_names = defaultdict(set)
        self.child_tags = defaultdict(set)
        #self.max_depth = 0
        #self.element_stack = []
        self.tagspecs = tagspecs
        return

    def stack_name(self, stack):
        return '.'.join([tag.name for tag in stack])
    
    def get_csv_value(self, val):
        if not val:
            return ''
        return ' '.join(val.split())

    def walk(self, tag, appl_id, pub_no):
        # Start tag:
        parent_tag = tuple(self.stack)
        parent_name = self.stack_name(parent_tag)
        self.stack.append(tag)
        current_tag = tuple(self.stack)
        current_name = self.stack_name(current_tag)
        current_key = tuple(current_name.split('.'))
        if self.tagspecs.isTableTag(current_key):
            table_name = self.tagspecs[current_key]['table']
            self.tagspecs.setTableRow(table_name, self.tagspecs.getNewRow(
                current_key))        
        if parent_tag:
            self.child_names[parent_name].add(current_name)
            self.child_tags[parent_tag].add(current_tag)
        
        # Handle attributes
        for attr in tag.attrs:
            #self.max_depth = max(self.max_depth, 1 + len(current_stack))
            attr_name = current_name + '.@' + attr
            attr_tag = current_tag + ('@' + attr,)
            attr_key = tuple(attr_name.split('.'))
            #table_name = self.tagspecs[attr_name]['table']
            #column_name = self.tagspecs[attr_name]['column']
            if attr_key in self.tagspecs:
                table_name = self.tagspecs[attr_key]['table']
                column_name = self.tagspecs[attr_key]['column']
                #print(self.tagspecs.table_rows)
                row = self.tagspecs.getTableRow(table_name)
                value = self.get_csv_value(tag[attr])
                row[column_name] = value
                #self.names_seen[attr_name] += 1
                self.child_names[current_name].add(attr_name)
                self.child_tags[current_tag].add(attr_tag)
                #self.current_counts[attr_name] += 1
        
        # Walk children:
        for child in tag.children:
            if type(child) is Tag:
                self.walk(child, appl_id, pub_no)
        
        # End tag:
        if current_key in self.tagspecs:
            table_name = self.tagspecs[current_key]['table']
            column_name = self.tagspecs[current_key]['column']
            if table_name and column_name != 'new_row':
                row = self.tagspecs.getTableRow(table_name)
                value = self.get_csv_value(tag.text)
                row[column_name] = value
        #for name in self.child_names[current_name]:
        #    self.child_counts[name] = max(self.child_counts[name], self.current_counts[name])
        #    self.current_counts[name] = 0
        if self.tagspecs.isTableTag(current_key):
            table_name = self.tagspecs[current_key]['table']
            writer = self.tagspecs.getWriter(current_key)
            #print(self.tagspecs.table_rows)
            row = self.tagspecs.getTableRow(table_name)
            row['appl_id'] = appl_id
            row['pub_no'] = pub_no
            #print(row)
            #print(writer.fieldnames)
            writer.writerow(row)
        self.stack.pop()


class TableSpec(object):
    'Holds information about a table.'

    def __init__(self):
        'Initializes a TableSpec instance.'
        self.table = None
        self.columns = 'appl_id,pub_no'.split(',')
        self.csv_columns = 'appl_id,pub_no'.split(',')
        self.parent_row_ids = []
        self.empty_row = {'appl_id':'', 'pub_no':''}
        self.all_columns = list(self.columns)
        self.all_csv_columns = list(self.csv_columns)
#         self.row_id = 0

    def setTable(self, table_name):
        'Records the table name.'
        self.table = table_name

    def addColumn(self, column):
        'Adds a column to the table spec.'
        self.columns.append(column)
        self.all_columns = list(self.columns)
        #print(self.columns)
        #self.empty_row[column] = ''
        if column and column != 'new_row':
            self.csv_columns.append(column)
            self.all_csv_columns = list(self.csv_columns)
            self.empty_row[column] = ''
        #print(self.csv_columns)

#     def addParentRowId(self, column):
#         self.parent_row_ids.append(column)
#         self.empty_row[column] = None

    def getColumns(self):
        #if not self.all_columns:
        #    self.all_columns = tuple(self.columns + self.parent_row_ids)
        #return self.all_columns
        return self.columns

    def getCSVColumns(self):
        #if not self.all_csv_columns:
        #    self.all_csv_columns = tuple(self.csv_columns + self.parent_row_ids)
        #return self.all_csv_columns
        return self.csv_columns

    def emptyRow(self):
        'Returns a copy of an empty row.'
        empty_row = {}
        empty_row.update(self.empty_row)
        return empty_row

    def newRow(self, tagspecs):
        'Returns a copy of an empty row, incrementing the row_id column.'
        new_row = self.emptyRow()
        # Increment the row_id value and store it:
#         self.row_id += 1
#         new_row['row_id'] = self.row_id
#         tagspecs.parent_row_ids[self.table + '_row_id'] = self.row_id
        # Set the current parent row_id values:
#         for column in self.parent_row_ids:
#             new_row[column] = tagspecs.parent_row_ids[column]
        return new_row

    def getHeaderRow(self):
        'Returns the header row for a CSV file.'
        return dict(zip(self.getCSVColumns(), self.getCSVColumns()))


class TagSpecs(dict):
    "Holds information about tags."

    def __init__(self, specsrdr, workdir='.', prefix=''):
        'Reads specs rows and populates the dict.'
        self.workdir = workdir
        if not isdir(self.workdir):
            makedirs(self.workdir)
        self.prefix = prefix
        # self.parent_row_ids = {}
        # Indexed by tag:
        self.table_names = {}
        self.table_rows = {}
        self.writers = {}
        self.name2table = {}
        dict.__init__(self)
        self.tables = defaultdict(TableSpec)
        self.tablefps = {}
        for row in sorted([row for row in specsrdr], key=lambda row:
                row['tag']):
            tag = tuple(row['tag'].split('.'))
            self[tag] = row
            if row['table']:
                # Add the current column to the table spec:
                self.tables[row['table']].setTable(row['table'])
                self.tables[row['table']].addColumn(row['column'])
            if 'new_row' == row['column']:
                # Add the parent row id columns to the table spec:
                self.table_names[tag] = row['table']
                for iii in range(len(tag)):
                    if tag[:iii] in self and 'new_row' == self[tag[:iii]][
                        'column']:
                        self.tables[row['table']].setTable(row['table'])
                        # self.tables[row['table']].addParentRowId(
                        #     self[tag[:iii]]['table'] + '_row_id'
                        # )
                # # Also add it to the parent row ID's:
                # self.parent_row_ids[row['table'] + '_row_id'] = 0
                # The above line might be unnecessary. I'll think about it.

    @staticmethod
    def specs_key(row, fieldnames):
        return tuple([row[fieldname] for fieldname in fieldnames])

    def getTables(self):
        return self.tables

    def getTable(self, tag):
        return self.tables[self[tag]['table']]

    def isTableTag(self, tag):
        return tag in self.table_names

    def getTableName(self, tag):
        return self.table_names.get(tag, None)

    def setTableRow(self, table, row):
        self.table_rows[table] = row

    def getTableRow(self, table):
        return self.table_rows[table]

    def getNewRow(self, tag):
        return self.tables[self.table_names[tag]].newRow(self)

    def getWriter(self, tag):
        if tag in self.writers:
            return self.writers[tag]
        tablefp = gzopen(join(self.workdir, self.prefix + self.getTableName(tag)
            + '.csv.gz'), 'wt', encoding='utf-8', errors='replace')
        self.tablefps[tag] = tablefp
        #pprint((tag, self.getTable(tag).table, self[tag]['table']))
        tablewriter = DictWriter(tablefp,
            fieldnames=self.getTable(tag).getCSVColumns(), extrasaction='ignore')
        #print('************')
        #print(tablewriter.fieldnames)
        #print('************')
        tablewriter.writerow(self.getTable(tag).getHeaderRow())
        tablefp.flush()
        self.writers[tag] = tablewriter
        return tablewriter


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


def natural_key(astr):
    """See http://www.codinghorror.com/blog/archives/001018.html"""
    nat_key = reSplit(r'(\d+)', astr.lower())
    nat_key[1::2] = map(int, nat_key[1::2])
    return nat_key


def naturally_sorted(alist):
    return sorted(alist, key=natural_key)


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


