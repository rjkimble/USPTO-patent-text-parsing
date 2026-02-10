#!/usr/bin/env python
"""Reads the argument, which must be an XML file, and counts the processing instructions."""

from collections import Counter
from sys import argv
from xml.sax import parse
from xml.sax.handler import ContentHandler


author = 'rkimble'


class Handler(ContentHandler):
    """Parses an XML file and counts the processing instructions."""

    def __init__(self):
        """Sets essential instance variables."""
        ContentHandler.__init__(self)
        self.tag_counter = Counter()
        self.pi_counter = Counter()

    def processingInstruction(self, target, data):
        #print(target, data)
        self.pi_counter.update([(target, data)])

    def startElement(self, name, attrs):
        #print(name, attrs.copy().items())
        self.tag_counter.update([name])

def main():
    """This is the main entry point when run as a program."""
    handler = Handler()
    xmlfn = argv[1]
    xmlfp = open(xmlfn, 'rt')
    parse(xmlfp, handler)
    print('Tags found:')
    for tag in sorted(handler.tag_counter):
        print(' ', tag, ':', handler.tag_counter[tag])
    print('Processing instructions found:')
    for pi in sorted(handler.pi_counter):
        print(' ', pi, ':', handler.pi_counter[pi])
    return


if '__main__' == __name__:
    main()
