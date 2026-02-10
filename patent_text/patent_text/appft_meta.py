#!/usr/bin/env python


from sys import stderr


__author__ = 'rkimble'


def fix_date(dt_str):
    if 8 == len(dt_str):
        dt_str = '%s-%s-%s' % (dt_str[:4], dt_str[4:6], dt_str[6:])
    return dt_str


def get_pub_no_and_kind_and_date_pa(soup):
    """
    Finds the patent number, kind code, and issue date of the application
    represented by the soup.
    :param soup: a BeautifulSoup instance containing the XML for a patent
    :return: a tuple containing the patent number, kind code, and issue date
    """
    pub_no = ''
    kind = ''
    pub_dt = ''
    try:
        pub_ref = soup.find_all('subdoc-bibliographic-information')[0]
        try:
            doc_id = pub_ref.find_all('document-id')[0]
            try:
                pub_no = ''.join(doc_id.find_all('doc-number')[0].strings).strip()
            except:
                pass
            try:
                kind = ''.join(doc_id.find_all('kind-code')[0].strings).strip()
            except:
                pass
            try:
                pub_dt = doc_id.find_all('document-date')[0].text.strip()
                pub_dt = fix_date(pub_dt)
            except:
                pass
        except:
            pass
    except:
        pass
    return pub_no, kind, pub_dt


def get_appl_id_and_file_dt_pa(soup):
    """
    Finds the application ID and file date of the application represented by the soup.
    :param soup: a BeautifulSoup instance containing the XML for a patent
    :return: a tuple containing the application ID and file date
    """
    appl_id = ''
    file_dt = ''
    try:
        app_ref = soup.find_all('subdoc-bibliographic-information')[0]
        try:
            doc_id = app_ref.find_all('domestic-filing-data')[0]
            try:
                appl_id = ''.join(doc_id.find_all('doc-number')[0].strings).strip()
            except:
                pass
            try:
                file_dt = doc_id.find_all('filing-date')[0].text.strip()
                file_dt = fix_date(file_dt)
            except:
                pass
        except:
            pass
    except:
        pass
    return appl_id, file_dt


def get_pub_no_and_kind_and_date_ipa(soup):
    """
    Finds the patent number, kind code, and issue date of the application
    represented by the soup.
    :param soup: a BeautifulSoup instance containing the XML for a patent
    :return: a tuple containing the patent number, kind code, and issue date
    """
    pub_no = ''
    kind = ''
    pub_dt = ''
    try:
        pub_ref = soup.find_all('publication-reference')[0]
        try:
            doc_id = pub_ref.find_all('document-id')[0]
            try:
                pub_no = ''.join(doc_id.find_all('doc-number')[0].strings).strip()
            except:
                pass
            try:
                kind = ''.join(doc_id.find_all('kind')[0].strings).strip()
            except:
                pass
            try:
                pub_dt = doc_id.find_all('date')[0].text.strip()
                pub_dt = fix_date(pub_dt)
            except:
                pass
        except:
            pass
    except:
        pass
    return pub_no, kind, pub_dt


def get_appl_id_and_file_dt_ipa(soup):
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
