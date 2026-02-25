# VERSION: 0.1
# AUTHORS: juicybrain

# -*- coding: utf-8 -*-
"""
jkt.py - qBittorrent Nova search plugin for local Jackett at http://jkt:80
"""

from novaprinter import prettyPrinter
from helpers import retrieve_url
import xml.etree.ElementTree as ET
import sys

JACKETT_URL = 'http://jkt' 
JACKETT_APIKEY =  '4o7t90fh2kvmrs5beom6bpj6rr050tri'
JACKETT_FILTERS = 'test:pass,status:healthy'
#JACKETT_FILTERS = 'tag:qb,test:pass,status:healthy'
NS = {
    'rss': 'http://www.w3.org/2000/09/RDF/rss/1.0/',
    'atom': 'http://www.w3.org/2005/Atom',
    'torznab': 'http://torznab.com/schemas/2015/feed',
    'newznab': 'http://www.newznab.com/DTD/2010/feeds/import/'
}

class jkt(object):
    url = JACKETT_URL
    name = 'Jkt'
    categories = {
        'all':          0,
        'movies':       2000,
        'tv':           5000,
        'music':        1000,
        'games':        4000,
        'anime':        5070,
        'software':     3000,
        'books':        7000
    }

    def search(self, what, cat='all'):
        # If nothing to search, exit
        if not what:
            return

        # Build Jackett URL
        search_url = (
            f"{JACKETT_URL}/api/v2.0/indexers/{JACKETT_FILTERS}/results/torznab/api"
            f"?apikey={JACKETT_APIKEY}"
            f"&t=search"
            f"&q={what.replace(' ', '+')}"
        )

        # Map qBittorrent category to Jackett Torznab category
        cat_id = self.categories.get(cat, 0)
        # Add category if not 'all'
        if cat_id != 0:
            search_url += f"&cat={cat_id}"

        # Get JSON response from Jackett
        response_text = retrieve_url(search_url)
        try:
            root = ET.fromstring(response_text)
        except ET.ParseError:
            print(f'XML Parse error {e}', file=sys.stderr)
            exit(1)
        except Exception::
            print(f'Error {e}', file=sys.stderr)
            exit(1)

            # Put all search results in a list
        results = root.findall('.//item', NS)
        for torrent in results:
            indexer = torrent.find('jackettindexer').text
            title = torrent.find('title').text
            title = f'[{indexer}] {title}'
            link = torrent.find('enclosure').get('url') or None
            size = torrent.find('size').text or 0
            seeders = torrent.get('torznab:attr[@name=seeders]', 0)
            leechers = torrent.get('torznab:attr[@name=leechers]', 0)
            magnet = torrent.find("torznab:attr[@name='magneturi']", NS) or torrent.find("torznab:attr[@name='magneturl']", NS) or None

            if not (magnet or link):
                continue
            
            prettyPrinter({
                'link':       magnet or link,
                'name':       title,
                'size':       size,                
                'seeds':      seeders,
                'leech':      leechers,
                'engine_url': JACKETT_URL 
                'desc_link':  ''
            })
