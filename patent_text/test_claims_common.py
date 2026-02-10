#!/usr/bin/env python
"""Unit tests for claims_common."""

from bs4 import BeautifulSoup
import pytest
import warnings

from patent_text.claims_common import get_deps
from patent_text.claims_common import new_min


author = 'rkimble'


def test_get_deps():
    xml = '''
<CLM ID="CLM-00006">
<PARA ID="P-00069" LVL="0"><PTEXT><PDAT>6. The process of </PDAT><CLREF ID="CLM-00004"><PDAT>claim 4</PDAT></CLREF><PDAT> wherein said municipal solid waste is construction lumber.</PDAT></PTEXT></PARA>
</CLM>
'''.strip()
    soup = BeautifulSoup(xml, 'xml')
    claim_text = soup.find_all('CLM')[0].text
    assert ['4'] == get_deps(claim_text)
    xml = '''
<CLM ID="CLM-00001">
<PARA ID="P-00177" LVL="0"><PTEXT><PDAT>1. A light source comprising:</PDAT></PTEXT></PARA>
<CLMSTEP LVL="2"><PTEXT><PDAT>a discharge lamp in which a pair of main discharge electrodes are located opposite a discharge space; </PDAT></PTEXT></CLMSTEP>
<CLMSTEP LVL="2"><PTEXT><PDAT>an auxiliary electrode arranged such that it does not come into contact with the discharge space; </PDAT></PTEXT></CLMSTEP>
<CLMSTEP LVL="2"><PTEXT><PDAT>a feed circuit that supplies a discharge current to the main discharge electrodes; and </PDAT></PTEXT></CLMSTEP>
<CLMSTEP LVL="2"><PTEXT><PDAT>a starter that produces a high voltage between one of the main discharge electrodes and the auxiliary electrode, wherein, during a time interval during which the starter produces said high voltage, a high voltage is also applied to the main discharge electrodes at least during a portion of the time interval. </PDAT></PTEXT></CLMSTEP>
</CLM>
'''.strip()
    soup = BeautifulSoup(xml, 'xml')
    claim_text = soup.find_all('CLM')[0].text
    assert [] == get_deps(claim_text)
    xml = '''
    <CLM ID="CLM-00009">
    <PARA ID="P-00160" LVL="0"><PTEXT><PDAT>9. A monolithic ceramic capacitor according to any one of claims </PDAT><HIL><BOLD><PDAT>3</PDAT></BOLD></HIL><PDAT> through </PDAT><HIL><BOLD><PDAT>7</PDAT></BOLD></HIL><PDAT>, wherein in each terminal member the plural terminal elements are formed in a comb-teeth shape.</PDAT></PTEXT></PARA>
    </CLM>
    '''.strip()
    soup = BeautifulSoup(xml, 'xml')
    claim_text = soup.find_all('CLM')[0].text
    assert ['3', '4', '5', '6', '7'] == get_deps(claim_text)
    xml = '''
    <CLM ID="CLM-00009">
    <PARA ID="P-00160" LVL="0"><PTEXT><PDAT>9. A monolithic ceramic capacitor according to any one of claims </PDAT><HIL><BOLD><PDAT>3</PDAT></BOLD></HIL><PDAT> - </PDAT><HIL><BOLD><PDAT>7</PDAT></BOLD></HIL><PDAT>, wherein in each terminal member the plural terminal elements are formed in a comb-teeth shape.</PDAT></PTEXT></PARA>
    </CLM>
    '''.strip()
    soup = BeautifulSoup(xml, 'xml')
    claim_text = soup.find_all('CLM')[0].text
    assert ['3', '4', '5', '6', '7'] == get_deps(claim_text)
    xml = '''
    <CLM ID="CLM-00009">
    <PARA ID="P-00160" LVL="0"><PTEXT><PDAT>9. A monolithic ceramic capacitor according to any one of claims </PDAT><HIL><BOLD><PDAT>3</PDAT></BOLD></HIL><PDAT>-</PDAT><HIL><BOLD><PDAT>7</PDAT></BOLD></HIL><PDAT>, wherein in each terminal member the plural terminal elements are formed in a comb-teeth shape.</PDAT></PTEXT></PARA>
    </CLM>
    '''.strip()
    soup = BeautifulSoup(xml, 'xml')
    claim_text = soup.find_all('CLM')[0].text
    assert ['3', '4', '5', '6', '7'] == get_deps(claim_text)
    xml = '''
    <CLM ID="CLM-00009">
    <PARA ID="P-00160" LVL="0"><PTEXT><PDAT>9. A monolithic ceramic capacitor according to any one of claims </PDAT><HIL><BOLD><PDAT>3</PDAT></BOLD></HIL><PDAT> -</PDAT><HIL><BOLD><PDAT>7</PDAT></BOLD></HIL><PDAT>, wherein in each terminal member the plural terminal elements are formed in a comb-teeth shape.</PDAT></PTEXT></PARA>
    </CLM>
    '''.strip()
    soup = BeautifulSoup(xml, 'xml')
    claim_text = soup.find_all('CLM')[0].text
    assert ['3', '4', '5', '6', '7'] == get_deps(claim_text)
    xml = '''
    <CLM ID="CLM-00009">
    <PARA ID="P-00160" LVL="0"><PTEXT><PDAT>9. A monolithic ceramic capacitor according to any one of claims </PDAT><HIL><BOLD><PDAT>3</PDAT></BOLD></HIL><PDAT>- </PDAT><HIL><BOLD><PDAT>7</PDAT></BOLD></HIL><PDAT>, wherein in each terminal member the plural terminal elements are formed in a comb-teeth shape.</PDAT></PTEXT></PARA>
    </CLM>
    '''.strip()
    soup = BeautifulSoup(xml, 'xml')
    claim_text = soup.find_all('CLM')[0].text
    assert ['3', '4', '5', '6', '7'] == get_deps(claim_text)
    xml = '''
    <CLM ID="CLM-00009">
    <PARA ID="P-00160" LVL="0"><PTEXT><PDAT>9. A monolithic ceramic capacitor according to any one of claims 3, 4 and 7, wherein in each terminal member the plural terminal elements are formed in a comb-teeth shape.</PDAT></PTEXT></PARA>
    </CLM>
    '''.strip()
    soup = BeautifulSoup(xml, 'xml')
    claim_text = soup.find_all('CLM')[0].text
    assert ['3', '4', '7'] == get_deps(claim_text)
    return


def test_new_min():
    assert 3 == new_min(None, 3)
    assert 4 == new_min(4, None)
    assert 5 == new_min(6, 5)
    return

def main():
    """This is the main entry point when run as a program."""
    return


if '__main__' == __name__:
    main()
