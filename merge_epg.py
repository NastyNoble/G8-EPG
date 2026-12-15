import requests
import gzip
import xml.etree.ElementTree as ET

EPGSHARE_BASE = "https://epgshare01.online/epgshare01/"

# Verified epgshare01 feeds
epgshare_files = [
    # --- UNITED STATES (NATIONAL, LOCALS & SPORTS) ---
    "epg_ripper_US2.xml.gz",               # Main US Cable & National
    "epg_ripper_US_LOCALS2.xml.gz",        # US Broadcast Local Affiliates (ABC/CBS/NBC/FOX/CW/PBS)
    "epg_ripper_US_SPORTS1.xml.gz",        # US Sports
    "epg_ripper_FANDUEL1.xml.gz",          # FanDuel Sports Network (formerly Bally)
    "epg_ripper_DRAFTKINGS1.xml.gz",       # DraftKings Network

    # --- STREAMING & FAST (EPGSHARE) ---
    "epg_ripper_PLEX1.xml.gz",             # Plex FAST channels
    "epg_ripper_DISTROTV1.xml.gz",         # DistroTV FAST channels
    "epg_ripper_DUMMY_CHANNELS.xml.gz",    # Placeholders for 24/7, PPV & unmapped feeds

    # --- CANADA & ANGLOSPHERE ---
    "epg_ripper_CA2.xml.gz",
    "epg_ripper_UK1.xml.gz",
    "epg_ripper_AU1.xml.gz",
    "epg_ripper_NZ1.xml.gz",
    "epg_ripper_IE1.xml.gz",
    "epg_ripper_ZA1.xml.gz",
]

# External FAST feeds (not hosted on epgshare01)
external_urls = [
    "https://i.mjh.nz/PlutoTV/us.xml.gz",       # Pluto TV US
    "https://i.mjh.nz/SamsungTVPlus/us.xml.gz", # Samsung TV Plus US
    "https://i.mjh.nz/Roku/all.xml.gz",         # The Roku Channel
]

all_urls = [f"{EPGSHARE_BASE}{f}" for f in epgshare_files] + external_urls

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

channels = []
programmes = []
seen_channel_ids = set()

print("🔄 Initializing Robust EPG Merge Engine...\n")

for url in all_urls:
    name = url.split("/")[-1]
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
                if ch_id and ch_id not in seen_channel_ids:
                    seen_channel_ids.add(ch_id)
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

master_root = ET.Element("tv")
for ch in channels:
    master_root.append(ch)
for prog in programmes:
    master_root.append(prog)

output_filename = "my_combined_epg.xml.gz"
print(f"\n💾 Packaging {len(channels)} channels and {len(programmes)} programmes into {output_filename}...")
with gzip.open(output_filename, "wb") as f:
    f.write(b'<?xml version="1.0" encoding="UTF-8"?>\n')
    f.write(ET.tostring(master_root, encoding="utf-8"))

print("\n🎉 Custom EPG compiled successfully.")
