#!/usr/bin/env python
"""Module description goes here."""

from sys import stderr

author = 'rkimble'


class Inventor(object):

    def __init__(self):
        self.last = ''
        self.first = ''
        self.middle = ''
        self.suffix = ''
        self.street = ''
        self.city = ''
        self.state = ''
        self.country = ''
        self.postal = ''
        self.r47_in = ''
        self.desc = ''

    def as_row(self):
        row = {
            'last': self.last,
            'first': self.first,
            'middle': self.middle,
            'suffix': self.suffix,
            'street': self.street,
            'city': self.city,
            'state': self.state,
            'country': self.country,
            'postal': self.postal,
            'r47_in': self.r47_in,
            'desc': self.desc,
        }


class PftapsInventor(Inventor):

    def parse(self, lines):
        pass


def main():
    """This is the main entry point when run as a program."""
    print('This module is not designed to be run in a standalone fashion.',
          file=stderr)
    return


if '__main__' == __name__:
    main()
