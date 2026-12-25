# HaGeZi feeds for UniFi Network Lists

[HaGeZi](https://github.com/hagezi/dns-blocklists) maintains the original blocklists. This independent project makes 17 of those feeds available as 19 plain-text files. The two largest domain lists are divided into pairs to fit UniFi’s 100,000-entry limit per list.

## Choose a feed

Copy the **Raw** link for a subscription. Use **Domain** for the domain files and **IPv4** for TIF IPv4. Import both parts of each Mini list separately. A saved list has no effect until a policy uses it.

| HaGeZi list | Type | Download |
| --- | --- | --- |
| Multi PRO mini 1 of 2 | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/pro-mini-1.txt) |
| Multi PRO mini 2 of 2 | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/pro-mini-2.txt) |
| TIF mini 1 of 2 | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/tif-mini-1.txt) |
| TIF mini 2 of 2 | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/tif-mini-2.txt) |
| TIF IPv4 | IPv4 | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/tif-ipv4.txt) |
| Badware Hoster | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/hoster.txt) |
| DynDNS | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/dyndns.txt) |
| Amazon | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/native-amazon.txt) |
| Apple | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/native-apple.txt) |
| Huawei | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/native-huawei.txt) |
| Microsoft Windows and Office | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/native-winoffice.txt) |
| Samsung | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/native-samsung.txt) |
| TikTok | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/native-tiktok.txt) |
| TikTok Extended (Aggressive) | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/native-tiktok-extended.txt) |
| LG webOS | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/native-lgwebos.txt) |
| Roku | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/native-roku.txt) |
| Vivo | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/native-vivo.txt) |
| OPPO and Realme | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/native-oppo-realme.txt) |
| Xiaomi | Domain | [Raw](https://raw.githubusercontent.com/anotheruserwhowantstohelp/unifi-blocklist-feeds/main/feeds/native-xiaomi.txt) |

A domain firewall rule can affect other websites sharing the same IP address. Test with a limited source before wider use. Badware Hoster and DynDNS can affect legitimate hosted sites. The two TikTok lists overlap.

## Updates and verification

GitHub Actions requests a refresh at 17 minutes past each hour, in UTC. GitHub can delay or skip scheduled runs. You can also start a check manually from Actions. Temporary download failures get up to three retries against the same upstream revision. A failed validation leaves the last verified feeds in place.

Each run checks recent workflow history. GitHub Actions shows a warning when the last scheduled run is at least 90 minutes old, at least two hours have passed since the last successful scheduled or overall check, or history is unavailable. A schedule outage can only be detected once a run starts. The run summary records the upstream revision after verifying the published files and flags any newer revision awaiting publication.

Each gateway has its own download schedule. Refreshing a Network List does not update a separate DNS blocklist that was populated by manual import.

The [builder](build.py) reads one upstream revision at a time. It verifies syntax, entry counts, duplicate entries and the size of each output before committing the entire update. If validation fails, the previous files stay available. The [manifest](feeds/manifest.json) records the revision, original paths, source counts and SHA-256 checksums.

## Source, changes and license

All list data comes from [HaGeZi DNS Blocklists](https://github.com/hagezi/dns-blocklists). Please report classification issues to [HaGeZi](https://github.com/hagezi/dns-blocklists/issues). See the [upstream disclaimer](https://github.com/hagezi/dns-blocklists#disclaimer).

On 2026-12-14 this project introduced a stable, sorted split of Multi PRO mini and TIF mini. The first bit of each domain’s SHA-256 hash selects its part. Each part retains the source notices and adds its own entry count. The other 15 feeds are mirrored unchanged. No warranty is provided.

The feeds, modifications and builder are distributed under the [GNU General Public License version 3](LICENSE). Include the license, attribution and change notices when redistributing.
