# EXIF and metadata removal tools compared

**Question:** Which metadata removal tool should I use for photos, video and PDFs?

ExifTool handles the widest range of formats and metadata fields and works from the command line; ExifCleaner is a desktop app with drag and drop; Metaryo is a browser tool that shows the fields first and then removes them without re-encoding. All three process files locally.

**How these were chosen:** Tools whose listing declares the 'metadata-removal' capability. Ordered by breadth of format support.

| Tool | Licence | Pricing | Self-hosted | No signup | Local processing | CLI | Last checked |
|---|---|---|---|---|---|---|---|
| [ExifCleaner](https://exifcleaner.com) | MIT | open\_source | unknown | yes | yes | unknown | 2026-12-28 |
| [ExifTool](https://exiftool.org) | GPL-3.0 | open\_source | unknown | yes | yes | yes | 2026-12-28 |
| [Metaryo](https://metaryo.scriptiii.com) | Proprietary | free | unknown | yes | yes | unknown | 2026-12-28 |

**Limitations we know about each option:**

- **ExifCleaner** — No limitation documented in our sources.
- **ExifTool** — No limitation documented in our sources.
- **Metaryo** — Maintained by the author of this directory; metadata formats without an in-browser parser are surfaced but not editable.

> Attributes come from the structured listing for each tool. `unknown` means we have not verified it, not that the answer is no. Each row links to a page with the sources for that listing.
