import sys
import yt_dlp

def progress_hook(d):
    """Prints a dynamic download progress bar in the terminal"""
    if d['status'] == 'downloading':
        total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
        downloaded = d.get('downloaded_bytes', 0)
        speed = d.get('speed', 0)
        
        if total > 0:
            percent = (downloaded / total) * 100
            bar_length = 30
            filled_length = int(round(bar_length * downloaded / float(total)))
            bar = '█' * filled_length + '-' * (bar_length - filled_length)
            
            speed_mb = speed / (1024 * 1024) if speed else 0
            size_mb = total / (1024 * 1024)
            
            sys.stdout.write(f"\r|{bar}| {percent:.1f}% of {size_mb:.1f}MB @ {speed_mb:.1f} MB/s   ")
            sys.stdout.flush()
            
    elif d['status'] == 'finished':
        print("\n\n✨ Download finished! Merging/Processing files...")

def main():
    url = input("🔗 Enter YouTube Video URL: ").strip()
    if not url:
        print("❌ URL cannot be empty.")
        return

    print("\n🔍 Fetching formats and mapping resolutions... Please wait...\n")

    base_opts = {
        'quiet': True,
        'no_warnings': True,
        'noplaylist': True,
    }

    try:
        with yt_dlp.YoutubeDL(base_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            formats = info.get('formats', [])
            
            if not formats:
                print("❌ No formats found.")
                return

            print(f"🎬 Title: {info.get('title')}\n")
            print(f"{'Index':<6}{'Format Type':<16}{'Quality Label':<18}{'Estimated Size'}")
            print("-" * 60)

            valid_indices = {}
            for idx, f in enumerate(formats):
                vcodec = f.get('vcodec', 'none')
                acodec = f.get('acodec', 'none')
                format_id = f.get('format_id')
                
                if not format_id:
                    continue

                # 1. Map Audio-Only tracks
                if vcodec == 'none' and acodec != 'none':
                    f_type = "🎵 Audio Only"
                    abr = f.get('abr') or f.get('tbr') or "Unknown"
                    q_label = f"High Quality ({int(abr)}kbps)" if abr != "Unknown" and abr > 120 else f"Standard ({abr}kbps)"
                    download_target = format_id

                # 2. Map Video Tracks
                elif vcodec != 'none':
                    # Extract the height (e.g., 1080 from 1920x1080) to make clean 'p' labels
                    height = f.get('height') or f.get('resolution')
                    if not height:
                        continue
                        
                    # Normalize string representations to raw integers
                    if isinstance(height, str):
                        height = int(height.split('x')[-1]) if 'x' in height else 0
                    
                    if height == 0:
                        continue

                    # Determine frame rate (fps) if available
                    fps = f.get('fps', '')
                    fps_str = f"fps{fps}" if fps and fps > 30 else ""
                    
                    p_label = f"{height}p{fps_str}"

                    if acodec != 'none':
                        f_type = "🎬 Video + Audio"
                        q_label = f"{p_label} (Pre-Merged)"
                        download_target = format_id
                    else:
                        f_type = "📺 Pure Video"
                        q_label = f"{p_label} + Auto Best Audio"
                        # CRITICAL: If they choose a pure video track, tell yt-dlp to pair it with best audio automatically
                        download_target = f"{format_id}+bestaudio/best"
                else:
                    continue

                # Clean file size strings
                filesize = f.get('filesize') or f.get('filesize_approx')
                size_str = f"{filesize / (1024 * 1024):.1f} MB" if filesize else "Unknown Size"

                print(f"[{idx}]".ljust(6) + f"{f_type:<16}{q_label:<18}{size_str}")
                valid_indices[str(idx)] = download_target

            print("-" * 60)
            
            while True:
                choice = input("\n👉 Enter the format index number: ").strip()
                if choice in valid_indices:
                    selected_target = valid_indices[choice]
                    break
                print("❌ Invalid selection. Please choose a valid index from the table.")

            # Finalize downloader options
            download_opts = base_opts.copy()
            download_opts.update({
                'format': selected_target,
                'progress_hooks': [progress_hook],
                'outtmpl': '%(title)s.%(ext)s',
            })

            print(f"\n🚀 Initiating stream downloads...")
            with yt_dlp.YoutubeDL(download_opts) as ydl_downloader:
                ydl_downloader.download([url])
                print("🎉 Done! Media file saved successfully to your folder.")

    except Exception as e:
        print(f"\n❌ An error occurred: {e}")

if __name__ == "__main__":
    main()