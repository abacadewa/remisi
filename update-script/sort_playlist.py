
#!/usr/bin/env python3
import re
import sys
import os

input_file = "test.m3u"
output_file = "test.m3u.sorted"

# Read the playlist
with open(input_file, "r", encoding="utf-8", errors="replace") as f:
    content = f.read()

# Parse EXTINF lines and channel URLs
entries = []
current_name = None
current_url = None
current_title_params = {}

for line in content.split("\n"):
    line = line.rstrip("\n")
    # Check for EXTINF line
    if line.startswith("#EXTINF:"):
        # Extract tvg-name if present
        tvg_name_match = re.search(r'tvg-name="([^"]*)"', line)
        current_name = tvg_name_match.group(1) if tvg_name_match else None
        # Also extract other title parameters
        current_title_params = {}
        # Parse group-title, etc.
        gt_match = re.search(r'group-title="([^"]*)"', line)
        if gt_match:
            current_title_params["group-title"] = gt_match.group(1)
        # Extract tvg-id
        tid_match = re.search(r'tvg-id="([^"]*)"', line)
        if tid_match:
            current_title_params["tvg-id"] = tid_match.group(1)
        # Extract logo
        logo_match = re.search(r'tvg-logo="([^"]*)"', line)
        if logo_match:
            current_title_params["tvg-logo"] = logo_match.group(1)
        current_url = None  # URL comes on next line
    elif line and not line.startswith("#"):
        # This is a URL line
        current_url = line
        # Add entry if we have both name and url
        if current_name or current_url:
            entries.append({
                "name": current_name or f"channel_{len(entries)}",
                "url": current_url,
                "title_params": current_title_params.copy()
            })
        current_name = None
        current_url = None
        current_title_params = {}

# Sort entries by name (case-insensitive), then by group-title, then by tvg-id
entries.sort(key=lambda e: (
    (e["name"] or "").lower(),
    (e["title_params"].get("group-title") or "").lower(),
    (e["title_params"].get("tvg-id") or "").lower()
))

# Rebuild playlist content
output_lines = []
for i, entry in enumerate(entries):
    # Reconstruct EXTINF line with original title params
    extinf_parts = ["#EXTINF"]
    param_parts = []
    for k, v in entry["title_params"].items():
        param_parts.append(f'{k}="{v}"')
    if param_parts:
        extinf_parts.append(" " + ",".join(param_parts))
    else:
        extinf_parts.append(" -1")
    extinf_parts.append(",")
    extinf_parts.append(entry["name"])
    output_lines.append("".join(extinf_parts))
    output_lines.append(entry["url"])

# Write sorted playlist
with open(output_file, "w", encoding="utf-8") as f:
    f.write("\n".join(output_lines) + "\n")

# Replace original with sorted
import shutil
shutil.copy(output_file, input_file)

# Clean up
os.remove(output_file)

print(f"Sorted {len(entries)} channels. Playlist sorted by name (case-insensitive).")
