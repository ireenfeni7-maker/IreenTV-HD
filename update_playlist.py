import glob
import os
import re

NEW_MAC = os.environ.get("NEW_MAC", "").strip()

# সাধারণ MAC (00:1A:79:XX:XX:XX) এবং URL-encoded MAC (00%3A1A%3A...) ধরার প্যাটার্ন
MAC_REGEX = re.compile(r"\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b")
ENCODED_MAC_REGEX = re.compile(r"(?:[0-9A-Fa-f]{2}%3A){5}[0-9A-Fa-f]{2}", re.IGNORECASE)


def replace_mac(text: str, new_mac: str) -> str:
    if not new_mac:
        return text
    encoded_mac = new_mac.replace(":", "%3A").replace("-", "%3A")
    text = ENCODED_MAC_REGEX.sub(encoded_mac, text)
    text = MAC_REGEX.sub(new_mac, text)
    return text


playlist_lines = ["#EXTM3U"]
files = sorted(glob.glob("*.m3u8"))

for file_path in files:
    # ফাইলের নাম থেকে চ্যানেলের নাম তৈরি (Sony_Ten_Sports_2_HD.m3u8 -> Sony Ten Sports 2 HD)
    raw_name = os.path.splitext(os.path.basename(file_path))[0]
    channel_name = raw_name.replace("_", " ").strip()

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        original_content = f.read()

    # নতুন MAC দেওয়া থাকলে মূল .m3u8 ফাইলের ভেতরেও MAC আপডেট করা হবে
    updated_content = replace_mac(original_content, NEW_MAC)
    if updated_content != original_content:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(updated_content)

    # ফাইল থেকে শুধু http/https স্ট্রিম URL গুলো আলাদা করা
    urls = [
        line.strip()
        for line in updated_content.splitlines()
        if line.strip().startswith(("http://", "https://"))
    ]

    for idx, url in enumerate(urls, start=1):
        display_name = channel_name if idx == 1 else f"{channel_name} (Link {idx})"
        playlist_lines.append(f'#EXTINF:-1 tvg-name="{display_name}",{display_name}')
        playlist_lines.append(url)

with open("playlist.m3u", "w", encoding="utf-8") as out:
    out.write("\n".join(playlist_lines) + "\n")

print(f"Processed {len(files)} .m3u8 files. playlist.m3u updated.")
