import requests
import gzip
import xml.etree.ElementTree as ET

EPGSHARE_BASE = "https://epgshare01.online/epgshare01/"

# --- US, SPORTS & FAST FEEDS (Included in BOTH files) ---
us_epgshare_files = [
    "epg_ripper_US2.xml.gz",               # Main US Cable & National
    "epg_ripper_US_LOCALS2.xml.gz",        # US Broadcast Local Affiliates
    "epg_ripper_US_SPORTS1.xml.gz",        # US Sports
    "epg_ripper_FANDUEL1.xml.gz",          # FanDuel Sports Network (formerly Bally)
    "epg_ripper_DRAFTKINGS1.xml.gz",       # DraftKings Network
    "epg_ripper_PLEX1.xml.gz",             # Plex FAST channels
    "epg_ripper_DISTROTV1.xml.gz",         # DistroTV FAST channels
    "epg_ripper_DUMMY_CHANNELS.xml.gz",    # Placeholders for 24/7, PPV & unmapped feeds
]

us_external_urls = [
    "https://i.mjh.nz/PlutoTV/us.xml.gz",       # Pluto TV US
    "https://i.mjh.nz/SamsungTVPlus/us.xml.gz", # Samsung TV Plus US
    "https://i.mjh.nz/Roku/all.xml.gz",         # The Roku Channel
]

# --- INTERNATIONAL FEEDS (Included ONLY in my_combined_epg.xml.gz) ---
intl_epgshare_files = [
    "epg_ripper_CA2.xml.gz",
    "epg_ripper_UK1.xml.gz",
    "epg_ripper_AU1.xml.gz",
    "epg_ripper_NZ1.xml.gz",
    "epg_ripper_IE1.xml.gz",
    "epg_ripper_ZA1.xml.gz",
]

us_urls = [f"{EPGSHARE_BASE}{f}" for f in us_epgshare_files] + us_external_urls
intl_urls = [f"{EPGSHARE_BASE}{f}" for f in intl_epgshare_files]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def fetch_feeds(urls, channels, programmes, seen_ids):
    for url in urls:
        print(f"📥 Pulling: {url}")
        try:
            response = requests.get(url, headers=headers, timeout=30)
            if response.status_code != 200:
                print(f"   ⚠️ HTTP {response.status_code} — skipped")
                continue

            try:
                xml_data = gzip.decompress(response.content) if url.endswith(".gz") else response.content
                root = ET.fromstring(xml_data, parser=ET.XMLParser(encoding="utf-8"))

                ch_added = 0
                prog_added = 0
                for ch in root.findall("channel"):
                    ch_id = ch.get("id")
                    if ch_id and ch_id not in seen_ids:
                        seen_ids.add(ch_id)
                        channels.append(ch)
                        ch_added += 1

                for prog in root.findall("programme"):
                    programmes.append(prog)
                    prog_added += 1

                print(f"   ✓ Added {ch_added} unique channels & {prog_added} programmes.")
            except (gzip.BadGzipFile, ET.ParseError) as parse_err:
                print(f"   ⚠️ Corrupted or unparseable XML: {parse_err}")
        except Exception as e:
            print(f"   ⚠️ Request failed: {e}")


def write_epg(filename, channels, programmes):
    root = ET.Element("tv")
    for ch in channels:
        root.append(ch)
    for prog in programmes:
        root.append(prog)

    print(f"💾 Packaging {len(channels)} channels and {len(programmes)} programmes into {filename}...")
    with gzip.open(filename, "wb") as f:
        f.write(b'<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write(ET.tostring(root, encoding="utf-8"))


print("🔄 Initializing Dual-Output EPG Merge Engine...\n")

channels = []
programmes = []
seen_channel_ids = set()

# 1. Pull US, Sports & FAST feeds and save US-only file
print("--- PHASE 1: US, SPORTS & FAST ---")
fetch_feeds(us_urls, channels, programmes, seen_channel_ids)
write_epg("us_only_epg.xml.gz", channels, programmes)

# 2. Pull International feeds and save full combined file
print("\n--- PHASE 2: INTERNATIONAL ---")
fetch_feeds(intl_urls, channels, programmes, seen_channel_ids)
write_epg("my_combined_epg.xml.gz", channels, programmes)

print("\n🎉 Both EPG files compiled successfully.")
