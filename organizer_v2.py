import os
import shutil
import time
from pathlib import Path
from datetime import datetime
from collections import Counter
import sys

# ============================================================
# STYLISH HEADER
# ============================================================
def print_header():
    print("\n" + "═" * 50)
    print("║" + " " * 18 + "📁 SMART FILE ORGANIZER" + " " * 18 + "║")
    print("║" + " " * 20 + "Python Automation" + " " * 20 + "║")
    print("═" * 50 + "\n")

# ============================================================
# COLORS
# ============================================================
class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

# ============================================================
# FILE TYPES
# ============================================================
FILE_TYPES = {
    'Images': {
        'extensions': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp', '.ico', '.tiff'],
        'icon': '📷'
    },
    'Documents': {
        'extensions': ['.pdf', '.doc', '.docx', '.txt', '.xls', '.xlsx', '.ppt', '.pptx', '.odt', '.rtf', '.tex', '.md', '.csv'],
        'icon': '📄'
    },
    'Videos': {
        'extensions': ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v', '.mpg'],
        'icon': '🎬'
    },
    'Music': {
        'extensions': ['.mp3', '.wav', '.aac', '.flac', '.ogg', '.wma', '.m4a', '.aiff'],
        'icon': '🎵'
    },
    'Archives': {
        'extensions': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz', '.iso'],
        'icon': '📦'
    },
    'Code': {
        'extensions': ['.py', '.js', '.html', '.css', '.cpp', '.java', '.json', '.xml', '.c', '.h', '.php', '.rb', '.go', '.rs', '.ts', '.jsx', '.tsx'],
        'icon': '💻'
    },
    'Applications': {
        'extensions': ['.exe', '.msi', '.app', '.deb', '.rpm', '.dmg', '.pkg'],
        'icon': '⚙️'
    },
    'Others': {
        'extensions': [],
        'icon': '📂'
    }
}

# ============================================================
# IGNORE THESE FILES
# ============================================================
IGNORE_FILES = ['.organizer_log.txt', '.DS_Store', 'Thumbs.db']

# ============================================================
# GET FILE CATEGORY
# ============================================================
def get_file_category(filename):
    file_ext = Path(filename).suffix.lower()
    for category, data in FILE_TYPES.items():
        if file_ext in data['extensions']:
            return category
    return 'Others'

# ============================================================
# SCAN AND STATISTICS
# ============================================================
def scan_directory(directory_path):
    """Scan directory and return file statistics"""
    directory = Path(directory_path)
    
    # Filter out ignored files
    files = [
        f for f in directory.iterdir() 
        if f.is_file() and f.name not in IGNORE_FILES
    ]
    
    stats = Counter()
    file_details = []
    
    for file_path in files:
        category = get_file_category(file_path.name)
        stats[category] += 1
        file_details.append({
            'path': file_path,
            'name': file_path.name,
            'category': category,
            'size': file_path.stat().st_size
        })
    
    return stats, file_details

# ============================================================
# ORGANIZE FILES
# ============================================================
def organize_files(directory_path, dry_run=False, undo=False):
    """Organize files with preview, duplicate protection, and stats"""
    directory = Path(directory_path)
    
    if not directory.exists() or not directory.is_dir():
        print(f"{Colors.RED}❌ Invalid directory: {directory_path}{Colors.RESET}")
        return False
    
    if undo:
        return undo_organization(directory)
    
    start_time = time.time()
    stats, file_details = scan_directory(directory_path)
    total_files = len(file_details)
    
    print_header()
    
    print(f"{Colors.CYAN}📊 Files scanned: {total_files}{Colors.RESET}")
    print("\n" + "─" * 40)
    print(f"{Colors.BOLD}📁 File Categories:{Colors.RESET}")
    
    for category, count in stats.items():
        icon = FILE_TYPES.get(category, {}).get('icon', '📂')
        print(f"  {icon} {category:<12} : {count}")
    
    print("─" * 40)
    
    if total_files == 0:
        print(f"{Colors.YELLOW}ℹ️ No files found to organize.{Colors.RESET}")
        return True
    
    if dry_run:
        print(f"\n{Colors.YELLOW}🔍 PREVIEW MODE - No changes will be made{Colors.RESET}\n")
        
        organized = {}
        for item in file_details:
            category = item['category']
            if category not in organized:
                organized[category] = []
            organized[category].append(item['name'])
        
        for category, files in organized.items():
            icon = FILE_TYPES.get(category, {}).get('icon', '📂')
            print(f"\n{Colors.BLUE}{icon} {category}:{Colors.RESET}")
            for f in files:
                print(f"  → {f}")
        
        print(f"\n{Colors.CYAN}{'='*40}{Colors.RESET}")
        print(f"{Colors.YELLOW}📍 Would move {total_files} files{Colors.RESET}")
        print(f"{Colors.CYAN}{'='*40}{Colors.RESET}")
        return True
    
    print(f"\n{Colors.YELLOW}Ready to organize {total_files} files?{Colors.RESET}")
    confirm = input(f"{Colors.BOLD}[Y/N]: {Colors.RESET}").strip().lower()
    
    if confirm != 'y':
        print(f"\n{Colors.RED}❌ Operation cancelled.{Colors.RESET}")
        return False
    
    print(f"\n{Colors.CYAN}📁 Organizing files...{Colors.RESET}\n")
    
    organized_files = []
    moved_count = 0
    errors = 0
    duplicate_count = 0
    
    for item in file_details:
        file_path = item['path']
        category = item['category']
        category_folder = directory / category
        category_folder.mkdir(exist_ok=True)
        
        dest_path = category_folder / file_path.name
        
        if dest_path.exists():
            duplicate_count += 1
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name_parts = file_path.stem, file_path.suffix
            new_name = f"{name_parts[0]}_{timestamp}{name_parts[1]}"
            dest_path = category_folder / new_name
            print(f"{Colors.YELLOW}⚠️ Duplicate: {file_path.name} → {new_name}{Colors.RESET}")
        
        try:
            shutil.move(str(file_path), str(dest_path))
            organized_files.append({
                'original': str(file_path),
                'destination': str(dest_path),
                'category': category
            })
            print(f"{Colors.GREEN}✅ Moved: {file_path.name} → {category}/{Colors.RESET}")
            moved_count += 1
        except Exception as e:
            print(f"{Colors.RED}❌ Error moving {file_path.name}: {e}{Colors.RESET}")
            errors += 1
    
    if moved_count > 0:
        log_file = directory / '.organizer_log.txt'
        with open(log_file, 'w') as f:
            for item in organized_files:
                f.write(f"{item['original']}|{item['destination']}|{item['category']}\n")
    
    elapsed_time = time.time() - start_time
    
    print("\n" + "═" * 50)
    print(f"{Colors.BOLD}{Colors.GREEN}✅ ORGANIZATION COMPLETE!{Colors.RESET}")
    print("═" * 50)
    print(f"{Colors.CYAN}📊 Statistics:{Colors.RESET}")
    print(f"  📁 Files organized: {moved_count}")
    if duplicate_count > 0:
        print(f"  📋 Duplicates renamed: {duplicate_count}")
    if errors > 0:
        print(f"  ❌ Errors: {errors}")
    print(f"  ⏱️  Time: {elapsed_time:.2f} seconds")
    print("═" * 50 + "\n")
    
    return True

# ============================================================
# UNDO ORGANIZATION
# ============================================================
def undo_organization(directory):
    """Undo the last organization"""
    log_file = directory / '.organizer_log.txt'
    
    if not log_file.exists():
        print(f"{Colors.RED}❌ No organization log found to undo.{Colors.RESET}")
        return False
    
    print_header()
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
                    print(f"{Colors.GREEN}↩️ Restored: {src_path.name}{Colors.RESET}")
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

# ============================================================
# DEMO MODE
# ============================================================
def create_test_files():
    """Create test files for demonstration"""
    test_folder = Path('test_folder')
    test_folder.mkdir(exist_ok=True)
    
    test_files = [
        'photo.jpg', 'pic.png', 'image.gif', 'photo2.webp',
        'resume.pdf', 'notes.txt', 'data.csv', 'document.docx', 'presentation.pptx',
        'song.mp3', 'music.wav', 'audio.m4a',
        'video.mp4', 'movie.avi', 'clip.mov',
        'script.py', 'style.css', 'app.js', 'data.json',
        'archive.zip', 'data.rar',
        'setup.exe', 'game.msi'
    ]
    
    for filename in test_files:
        file_path = test_folder / filename
        file_path.write_text(f"Sample file: {filename}")
    
    print(f"{Colors.GREEN}✅ Created {len(test_files)} test files in test_folder/{Colors.RESET}")
    return test_folder

# ============================================================
# MAIN
# ============================================================
def main():
    """Main CLI interface"""
    args = sys.argv[1:]
    
    if len(args) == 0 or args[0] in ['-h', '--help']:
        print_header()
        print(f"{Colors.BOLD}Usage:{Colors.RESET}")
        print(f"  python organizer_v2.py /path/to/folder")
        print(f"  python organizer_v2.py /path/to/folder --preview")
        print(f"  python organizer_v2.py /path/to/folder --undo")
        print(f"  python organizer_v2.py --demo")
        print(f"\n{Colors.BOLD}Options:{Colors.RESET}")
        print(f"  --preview    Preview what would be moved")
        print(f"  --undo       Undo the last organization")
        print(f"  --demo       Create test files and organize them")
        print(f"  -h, --help   Show this help message")
        return
    
    if '--demo' in args:
        test_folder = create_test_files()
        print(f"\n{Colors.CYAN}📂 Demo created at: {test_folder}{Colors.RESET}")
        response = input(f"\n{Colors.YELLOW}Run organization on test_folder? (y/n): {Colors.RESET}").strip().lower()
        if response == 'y':
            organize_files(str(test_folder))
        return
    
    folder_path = args[0]
    preview = '--preview' in args
    undo = '--undo' in args
    
    if not os.path.exists(folder_path):
        print(f"{Colors.RED}❌ Error: Path '{folder_path}' does not exist{Colors.RESET}")
        return
    
    if undo:
        organize_files(folder_path, undo=True)
    else:
        organize_files(folder_path, dry_run=preview)

if __name__ == "__main__":
    main()
