#!/usr/bin/env python


from sys import stderr

from patent_text.text_common import pat8to7


__author__ = 'rkimble'


def fix_date(dt_str):
    if 8 == len(dt_str):
        dt_str = '%s-%s-%s' % (dt_str[:4], dt_str[4:6], dt_str[6:])
    return dt_str


def get_pat_no_and_kind_and_date_pg(soup):
    """
    Finds the patent number, kind code, and issue date of the application
    represented by the soup.
    :param soup: a BeautifulSoup instance containing the XML for a patent
    :return: a tuple containing the patent number, kind code, and issue date
    """
    pat_no= ''
    kind = ''
    iss_dt = ''
    sdobi = soup('SDOBI')
    if sdobi:
        # Get the document identification:
        b100 = sdobi[0]('B100')
        if b100:
            # Get the publication number (patent number)
            b110 = b100[0]('B110')
            if b110:
                dnum = b110[0]('DNUM')
                if dnum:
                    pat_no = dnum[0].text.strip()
                    pat_no = pat8to7(pat_no)
            # Get the kind of document:
            b130 = b100[0]('B130')
            if b130:
                kind = b130[0].text.strip()
            # Get the issue date:
            b140 = b100[0]('B140')
            if b140:
                iss_dt = b140[0].text.strip()
                iss_dt = fix_date(iss_dt)
    return pat_no, kind, iss_dt


def get_pat_no_and_kind_and_date_ipg(soup):
    """
    Finds the patent number, kind code, and issue date of the application
    represented by the soup.
    :param soup: a BeautifulSoup instance containing the XML for a patent
    :return: a tuple containing the patent number, kind code, and issue date
    """
    pat_no = ''
    kind = ''
    iss_dt = ''
    try:
        pub_ref = soup.find_all('publication-reference')[0]
        try:
            doc_id = pub_ref.find_all('document-id')[0]
            try:
                pat_no = ''.join(doc_id.find_all('doc-number')[0].strings).strip()
                pat_no = pat8to7(pat_no)
            except:
                pass
            try:
                kind = ''.join(doc_id.find_all('kind')[0].strings).strip()
            except:
                pass
            try:
                iss_dt = doc_id.find_all('date')[0].text.strip()
                iss_dt = fix_date(iss_dt)
            except:
                pass
        except:
            pass
    except:
        pass
    return pat_no, kind, iss_dt


def get_appl_id_and_file_dt_pg(soup):
    """
    Finds the application ID and file date of the application represented by the soup.
    :param soup: a BeautifulSoup instance containing the XML for a patent
    :return: a tuple containing the application ID and file date
    """
    appl_id = ''
    file_dt = ''
    sdobi = soup('SDOBI')
    if sdobi:
        # Get the domestic filing data:
        b200 = sdobi[0]('B200')
        if b200:
            # Get the publication number (patent number)
            b210 = b200[0]('B210')
            if b210:
                dnum = b210[0]('DNUM')
                if dnum:
                    appl_id = dnum[0].text.strip()
            # Get the filing date:
            b220 = b200[0]('B220')
            if b220:
                file_dt = b220[0].text.strip()
                file_dt = fix_date(file_dt)
    return appl_id, file_dt


def get_appl_id_and_file_dt_ipg(soup):
    """
    Finds the application ID and file date of the application represented by the soup.
    :param soup: a BeautifulSoup instance containing the XML for a patent
    :return: a tuple containing the application ID and file date
    """
    appl_id = ''
    file_dt = ''
    try:
        app_ref = soup.find_all('application-reference')[0]
        try:
            doc_id = app_ref.find_all('document-id')[0]
            try:
                appl_id = ''.join(doc_id.find_all('doc-number')[0].strings).strip()
            except:
                pass
            try:
                file_dt = doc_id.find_all('date')[0].text.strip()
                file_dt = fix_date(file_dt)
            except:
                pass
        except:
            pass
    except:
        pass
    return appl_id, file_dt


def main():
    """Main routine."""
    print('This module is not designed to be run in a standalone fashion.',
          file=stderr)
    return


if '__main__' == __name__:
    main()
