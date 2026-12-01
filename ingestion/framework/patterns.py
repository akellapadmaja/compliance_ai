import re

HEADING_PATTERNS = [
    re.compile(
    r'^(?P<id>\d+(?:\.\d+)*)\.?[ \t]+(?P<title>.+)$',
    re.MULTILINE
    ),

    re.compile(
    r'^(?P<id>[IVXLCDM]+(?:\.\d+)*)\.?[ \t]+(?P<title>.+)$',
    re.MULTILINE
    ),

    re.compile(
        r'^Section\s+(?P<id>\d+(?:\.\d+)*)\s*(?P<title>.*)$',
        re.IGNORECASE | re.MULTILINE
    ),

    
    re.compile(
        r'^Clause\s+(?P<id>\d+(?:\.\d+)*)\s*(?P<title>.*)$',
        re.IGNORECASE | re.MULTILINE
    ),


    re.compile(
        r'^Chapter\s+(?P<id>\d+)\s*(?P<title>.*)$',
        re.IGNORECASE | re.MULTILINE
    ),

    re.compile(
        r'^Article\s+(?P<id>\d+)\s*(?P<title>.*)$',
        re.IGNORECASE | re.MULTILINE
    ),

  
    re.compile(
        r'^Annex\s+(?P<id>[A-Z])\s*(?P<title>.*)$',
        re.IGNORECASE | re.MULTILINE
    ),


    re.compile(
        r'^Annexure\s+(?P<id>[A-Z])\s*(?P<title>.*)$',
        re.IGNORECASE | re.MULTILINE
    ),


    re.compile(
        r'^Appendix\s+(?P<id>[A-Z])\s*(?P<title>.*)$',
        re.IGNORECASE | re.MULTILINE
    ),

  
    re.compile(
        r'^Schedule\s+(?P<id>[A-Z0-9]+)\s*(?P<title>.*)$',
        re.IGNORECASE | re.MULTILINE
    ),


    re.compile(
        r'^(?P<id>[A-Z](?:\.\d+)*)\s+(?P<title>.+)$',
        re.MULTILINE
    ),
]