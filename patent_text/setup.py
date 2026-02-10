#!/usr/bin/env python

__author__ = 'rkimble'


from setuptools import setup


def readme():
    with open('README.rst') as f:
        return f.read()


def main():
    # Main routine goes here.
    setup(name='patent_text',
          version='0.2.31',
          description='Routines for extracting USPTO patent text',
          long_description=readme(),
          classifiers=[
              'Development Status :: 3 - Alpha',
              'License :: OSI Approved :: MIT License',
              'Programming Language :: Python :: 2.7',
              'Topic :: Text Processing :: XML Parsing',
          ],
          author='Bob Kimble',
          author_email='robert.kimble@uspto.gov',
          license='MIT',
          packages=['patent_text'],
          install_requires=['beautifulsoup4', 'lxml', 'mechanize', 'nltk',
                            'unidecode'],
          scripts=[
              'bin/combine_csv_files.py',
              'bin/dl_patft.py',
              'bin/extract_appft_claims.py',
              'bin/extract_patft_claims.py',
              'bin/extract_patft_claims.sh',
              'bin/summarize_patft_claims.py',
          ],
          zip_safe=False)
    return


if '__main__' == __name__:
    main()
