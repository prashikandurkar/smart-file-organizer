import os
import shutil
from pathlib import Path
from datetime import datetime

class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

FILE_TYPES = {
    'Images': {'extensions': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp', '.ico', '.tiff'], 'icon': '📷'},
    'Documents': {'extensions': ['.pdf', '.doc', '.docx', '.txt', '.xls', '.xlsx', '.ppt', '.pptx', '.odt', '.rtf', '.tex', '.md', '.csv'], 'icon': '📄'},
    'Videos': {'extensions': ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v', '.mpg'], 'icon': '🎬'},
    'Music': {'extensions': ['.mp3', '.wav', '.aac', '.flac', '.ogg', '.wma', '.m4a', '.aiff'], 'icon': '🎵'},
    'Archives': {'extensions': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz', '.iso'], 'icon': '📦'},
    'Code': {'extensions': ['.py', '.js', '.html', '.css', '.cpp', '.java', '.json', '.xml', '.c', '.h', '.php', '.rb', '.go', '.rs', '.ts', '.jsx', '.tsx'], 'icon': '💻'},
    'Applications': {'extensions': ['.exe', '.msi', '.app', '.deb', '.rpm', '.dmg', '.pkg'], 'icon': '⚙️'},
    'Others': {'extensions': [], 'icon': '📂'}
}

def get_file_category(filename):
    file_ext = Path(filename).suffix.lower()
    for category, data in FILE_TYPES.items():
        if file_ext in data['extensions']:
            return category
    return 'Others'

def organize_files(directory_path, dry_run=False, undo=False):
    directory = Path(directory_path)
    if not directory.exists() or not directory.is_dir():
        print(f"{Colors.RED}❌ Invalid directory: {directory_path}{Colors.RESET}")
        return False
    if undo:
        return undo_organization(directory)
    print(f"\n{Colors.CYAN}📁 Organizing: {directory}{Colors.RESET}\n")
    files = [f for f in directory.iterdir() if f.is_file()]
    if not files:
        print(f"{Colors.YELLOW}ℹ️ No files found to organize.{Colors.RESET}")
        return True
    print(f"{Colors.BOLD}Found {len(files)} files to organize{Colors.RESET}\n")
    organized_files = []
    moved_count = 0
    errors = 0
    for file_path in files:
        category = get_file_category(file_path.name)
        category_folder = directory / category
        category_folder.mkdir(exist_ok=True)
        dest_path = category_folder / file_path.name
        if dest_path.exists():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            new_name = f"{file_path.stem}_{timestamp}{file_path.suffix}"
            dest_path = category_folder / new_name
        if dry_run:
            print(f"{Colors.BLUE}📌 Would move: {file_path.name} → {category}/{Colors.RESET}")
        else:
            try:
                shutil.move(str(file_path), str(dest_path))
                organized_files.append({'original': str(file_path), 'destination': str(dest_path), 'category': category})
                print(f"{Colors.GREEN}✅ Moved: {file_path.name} → {category}/{Colors.RESET}")
                moved_count += 1
            except Exception as e:
                print(f"{Colors.RED}❌ Error moving {file_path.name}: {e}{Colors.RESET}")
                errors += 1
    if not dry_run and moved_count > 0:
        log_file = directory / '.organizer_log.txt'
        with open(log_file, 'w') as f:
            for item in organized_files:
                f.write(f"{item['original']}|{item['destination']}|{item['category']}\n")
    print(f"\n{Colors.CYAN}{'='*50}{Colors.RESET}")
    if dry_run:
        print(f"{Colors.YELLOW}📍 Dry run completed - {len(files)} files would be organized{Colors.RESET}")
    else:
        print(f"{Colors.GREEN}✅ Successfully organized {moved_count} files!{Colors.RESET}")
        if errors > 0:
            print(f"{Colors.RED}⚠️ {errors} errors occurred{Colors.RESET}")
    print(f"{Colors.CYAN}{'='*50}{Colors.RESET}")
    return True

def undo_organization(directory):
    log_file = directory / '.organizer_log.txt'
    if not log_file.exists():
        print(f"{Colors.RED}❌ No organization log found to undo.{Colors.RESET}")
        return False
    print(f"{Colors.YELLOW}↩️ Undoing last organization...{Colors.RESET}\n")
    undone = 0
    errors = 0
    with open(log_file, 'r') as f:
        for line in f:
            parts = line.strip().split('|')
            if len(parts) == 3:
                original, destination, category = parts
                src_path = Path(destination)
                dest_path = Path(original)
                try:
                    shutil.move(str(src_path), str(dest_path))
                    print(f"{Colors.GREEN}↩️ Restored: {src_path.name} → {dest_path.parent}{Colors.RESET}")
                    undone += 1
                except Exception as e:
                    print(f"{Colors.RED}❌ Error restoring {src_path.name}: {e}{Colors.RESET}")
                    errors += 1
    if errors == 0:
        log_file.unlink()
        print(f"\n{Colors.GREEN}✅ Successfully undone {undone} files!{Colors.RESET}")
    else:
        print(f"\n{Colors.YELLOW}⚠️ {undone} files undone, {errors} errors{Colors.RESET}")
    return True

def create_test_files():
    test_folder = Path('test_folder')
    test_folder.mkdir(exist_ok=True)
    test_files = ['photo.jpg', 'pic.png', 'image.gif', 'photo2.webp', 'resume.pdf', 'notes.txt', 'data.csv', 'document.docx', 'presentation.pptx', 'song.mp3', 'music.wav', 'audio.m4a', 'video.mp4', 'movie.avi', 'clip.mov', 'script.py', 'style.css', 'app.js', 'data.json', 'archive.zip', 'data.rar', 'setup.exe']
    for filename in test_files:
        file_path = test_folder / filename
        file_path.write_text(f"Sample file: {filename}")
    print(f"{Colors.GREEN}✅ Created {len(test_files)} test files in test_folder/{Colors.RESET}")
    return test_folder

def main():
    print(f"\n{Colors.CYAN}{'='*60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.MAGENTA}📁 SMART FILE ORGANIZER v1.0{Colors.RESET}")
    print(f"{Colors.CYAN}{'='*60}{Colors.RESET}")
    print(f"{Colors.BOLD}Organize your files automatically with zero effort!{Colors.RESET}")
    print(f"\n{Colors.BLUE}Categories:{Colors.RESET}")
    for category, data in FILE_TYPES.items():
        if category != 'Others':
            print(f"  {data['icon']} {category}")
    print(f"  📂 Others\n")
    
    import sys
    args = sys.argv[1:]
    
    if len(args) == 0 or args[0] in ['-h', '--help']:
        print(f"{Colors.BOLD}Usage:{Colors.RESET}")
        print(f"  python organizer.py /path/to/folder")
        print(f"  python organizer.py /path/to/folder --dry-run")
        print(f"  python organizer.py /path/to/folder --undo")
        print(f"  python organizer.py --demo")
        print(f"\n{Colors.BOLD}Options:{Colors.RESET}")
        print(f"  --demo       Create test files and organize them")
        print(f"  --dry-run    Preview what would be moved")
        print(f"  --undo       Undo the last organization")
        print(f"  -h, --help   Show this help message")
        return
    
    if '--demo' in args:
        test_folder = create_test_files()
        print(f"\n{Colors.BLUE}📂 Demo created at: {test_folder}{Colors.RESET}")
        response = input(f"\n{Colors.YELLOW}Run organization on test_folder? (y/n): {Colors.RESET}").strip().lower()
        if response == 'y':
            organize_files(str(test_folder))
        return
    
    folder_path = args[0]
    dry_run = '--dry-run' in args
    undo = '--undo' in args
    
    if not os.path.exists(folder_path):
        print(f"{Colors.RED}❌ Error: Path '{folder_path}' does not exist{Colors.RESET}")
        print(f"\n{Colors.YELLOW}💡 Tip: Use absolute path like C:\\Users\\YourName\\Downloads{Colors.RESET}")
        return
    
    if undo:
        organize_files(folder_path, undo=True)
    else:
        organize_files(folder_path, dry_run=dry_run)

if __name__ == "__main__":
    main()
