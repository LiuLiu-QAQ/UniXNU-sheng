# sheng Android/macOS build candidate

Branch android-macos-8gb-256gb-v1.1.0 merges device v1.1.0 (f9d82c2) with the
8 GiB / 256 GB dual-boot branch (70b5ecf). It targets the existing 116 GiB unixnu
partition with 96 GiB of persistent Data. See configs/companion-pins.toml for revisions.

For upgrades, run package with os=macos, page_size=16k, ram=8gb, init_data=false
and data_size_gib=96, or use Codemagic macos-dualboot with INIT_DATA=false.
Keep the original platform ID. Set DATA_SEED_SHA256 to the original data.dbr hash
from inputs.json. If the cache is empty, supply a temporary private HTTPS link
as DATA_SEED_URL. Store both values in CI secrets. Enable initialization only
when creating a new installation. Preserve the existing root and Data on upgrades.
The workflow patches the pinned ShengUfs root selector in its checkout, records the
changed source hash, and limits boot images to 192 MiB.

Python 3.14 streams OS, SystemOS and App from their read-only IPSW disks into a
SHNGROOT v2 Zstandard image. It verifies the shipped RSA3072 policies, original
image hashes, ordered block tables, kernel owner anchor and storage bounds. No
intermediate raw root image or tablet access is required.

Keep images-macos-16k-8gb, root-macos-16k-8gb and installation-seed-macos-16k from
the same successful job. Artifacts expire after one day. Use
scripts/decompress-sheng-root.py with Python 3.14 to decompress and verify the root.

Synthetic Zstandard/container/signature checks and rejection cases passed. macOS
CI and tablet boot remain untested. Recovery boot, root ADB, six GPT copies and
current startup backups were checked on the tablet. Repartitioning, Android
filesystem preparation and a permanent two-system menu are separate steps. The
single-system userdata flashing instructions do not apply. See the Chinese guide
for exact host commands.
