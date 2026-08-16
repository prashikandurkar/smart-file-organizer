import streamlit as st
import os
import shutil
import time
from pathlib import Path
from datetime import datetime
from collections import Counter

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

IGNORE_FILES = ['.organizer_log.txt', '.DS_Store', 'Thumbs.db']

def get_file_category(filename):
    file_ext = Path(filename).suffix.lower()
    for category, data in FILE_TYPES.items():
        if file_ext in data['extensions']:
            return category
    return 'Others'

def scan_directory(directory_path):
    """Scan directory and return file statistics"""
    directory = Path(directory_path)
    
    # Check if directory exists
    if not directory.exists():
        return {}, [], 0
    
    # Get all files (excluding ignored ones)
    files = []
    try:
        for f in directory.iterdir():
            if f.is_file() and f.name not in IGNORE_FILES:
                files.append(f)
    except PermissionError:
        st.warning(f"⚠️ Permission denied for some files in {directory_path}")
    
    stats = Counter()
    file_details = []
    
    for file_path in files:
        category = get_file_category(file_path.name)
        stats[category] += 1
        try:
            file_size = file_path.stat().st_size
        except:
            file_size = 0
        file_details.append({
            'path': str(file_path),
            'name': file_path.name,
            'category': category,
            'size': file_size
        })
    
    return stats, file_details, len(files)

def organize_files(directory_path, progress_bar=None, status_text=None):
    """Organize files with progress tracking"""
    directory = Path(directory_path)
    
    if not directory.exists() or not directory.is_dir():
        return False, "Invalid directory", 0, 0, 0, 0
    
    stats, file_details, total_files = scan_directory(directory_path)
    
    if total_files == 0:
        return True, "No files to organize", 0, 0, 0, 0
    
    organized_files = []
    moved_count = 0
    errors = 0
    duplicate_count = 0
    start_time = time.time()
    
    for i, item in enumerate(file_details):
        file_path = Path(item['path'])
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
        
        try:
            shutil.move(str(file_path), str(dest_path))
            organized_files.append({
                'original': str(file_path),
                'destination': str(dest_path),
                'category': category
            })
            moved_count += 1
        except Exception as e:
            errors += 1
        
        if progress_bar:
            progress_bar.progress((i + 1) / total_files)
        if status_text:
            status_text.text(f"Processing {i+1}/{total_files}...")
    
    if moved_count > 0:
        log_file = directory / '.organizer_log.txt'
        with open(log_file, 'w') as f:
            for item in organized_files:
                f.write(f"{item['original']}|{item['destination']}|{item['category']}\n")
    
    elapsed_time = time.time() - start_time
    
    return True, "Organization complete!", moved_count, duplicate_count, errors, elapsed_time

def undo_organization(directory_path):
    """Undo the last organization"""
    directory = Path(directory_path)
    log_file = directory / '.organizer_log.txt'
    
    if not log_file.exists():
        return False, "No organization log found to undo.", 0, 0
    
    undone = 0
    errors = 0
    
    try:
        with open(log_file, 'r') as f:
            for line in f:
                parts = line.strip().split('|')
                if len(parts) == 3:
                    original, destination, category = parts
                    src_path = Path(destination)
                    dest_path = Path(original)
                    
                    try:
                        shutil.move(str(src_path), str(dest_path))
                        undone += 1
                    except Exception as e:
                        errors += 1
        
        if errors == 0:
            log_file.unlink()
            return True, f"Successfully undone {undone} files!", undone, 0
        else:
            return True, f"{undone} files undone, {errors} errors", undone, errors
    except:
        return False, "Error reading log file", 0, 0

def create_demo_files():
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
    
    return test_folder, len(test_files)

# ============================================================
# STREAMLIT UI
# ============================================================
st.set_page_config(
    page_title="Smart File Organizer",
    page_icon="📁",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
    }
    .stat-card {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
    .category-box {
        background: #f8f9fa;
        padding: 0.8rem;
        border-radius: 8px;
        margin: 0.2rem;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>📁 Smart File Organizer</h1>
    <p>Intelligent File Automation Tool</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("## 🎯 Actions")
    
    folder_path = st.text_input("📂 Folder Path", "test_folder")
    
    # Scan button
    scan_clicked = st.button("📊 Scan", use_container_width=True)
    
    st.divider()
    
    preview_clicked = st.button("🔍 Preview", use_container_width=True, type="secondary")
    organize_clicked = st.button("🚀 Organize", use_container_width=True, type="primary")
    undo_clicked = st.button("↩️ Undo", use_container_width=True, type="secondary")
    
    st.divider()
    
    if st.button("🎯 Create Demo Files", use_container_width=True):
        demo_folder, count = create_demo_files()
        st.success(f"✅ Created {count} demo files in test_folder/")
        st.session_state.scan = True

# Initialize session state
if 'scan' not in st.session_state:
    st.session_state.scan = False
if 'stats' not in st.session_state:
    st.session_state.stats = {}
if 'file_details' not in st.session_state:
    st.session_state.file_details = []
if 'total_files' not in st.session_state:
    st.session_state.total_files = 0
if 'action' not in st.session_state:
    st.session_state.action = None

# Handle scan
if scan_clicked or st.session_state.scan:
    if folder_path and os.path.exists(folder_path) and os.path.isdir(folder_path):
        with st.spinner("Scanning folder..."):
            stats, file_details, total = scan_directory(folder_path)
            st.session_state.stats = stats
            st.session_state.file_details = file_details
            st.session_state.total_files = total
            st.session_state.scan = False
            st.rerun()
    else:
        st.error(f"❌ Folder not found: {folder_path}")
        st.session_state.scan = False

# Main content
if st.session_state.total_files > 0:
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <h3>📊 {st.session_state.total_files}</h3>
            <p>Files Found</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        categories = len([c for c in st.session_state.stats if st.session_state.stats[c] > 0])
        st.markdown(f"""
        <div class="stat-card">
            <h3>📁 {categories}</h3>
            <p>Categories</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        total_size = sum([f.get('size', 0) for f in st.session_state.file_details])
        size_mb = total_size / (1024 * 1024)
        st.markdown(f"""
        <div class="stat-card">
            <h3>💾 {size_mb:.2f} MB</h3>
            <p>Total Size</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Category breakdown
    st.markdown("### 📁 File Categories")
    
    cols = st.columns(4)
    category_list = list(st.session_state.stats.items())
    for i, (category, count) in enumerate(category_list):
        if count > 0:
            icon = FILE_TYPES.get(category, {}).get('icon', '📂')
            with cols[i % 4]:
                st.markdown(f"""
                <div class="category-box">
                    <h2>{icon}</h2>
                    <strong>{category}</strong>
                    <p style="font-size:1.5rem;margin:0;">{count}</p>
                </div>
                """, unsafe_allow_html=True)
    
    # Handle actions
    if preview_clicked:
        st.markdown("### 🔍 Preview Mode")
        st.info("The following files would be moved:")
        
        preview_data = {}
        for item in st.session_state.file_details:
            cat = item['category']
            if cat not in preview_data:
                preview_data[cat] = []
            preview_data[cat].append(item['name'])
        
        for category, files in preview_data.items():
            icon = FILE_TYPES.get(category, {}).get('icon', '📂')
            with st.expander(f"{icon} {category} ({len(files)} files)"):
                for f in files[:20]:  # Show first 20 files
                    st.write(f"→ {f}")
                if len(files) > 20:
                    st.write(f"... and {len(files) - 20} more")
        
        st.success(f"📍 Would move {st.session_state.total_files} files")
    
    if organize_clicked:
        st.markdown("### 🚀 Organizing Files")
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        success, message, moved, duplicates, errors, elapsed = organize_files(
            folder_path, progress_bar, status_text
        )
        
        if success:
            st.success(f"✅ {message}")
            st.info(f"📁 Files organized: {moved}")
            if duplicates > 0:
                st.warning(f"📋 Duplicates renamed: {duplicates}")
            if errors > 0:
                st.error(f"❌ Errors: {errors}")
            st.success(f"⏱️ Time: {elapsed:.2f} seconds")
            
            st.session_state.scan = True
            st.rerun()
        else:
            st.error(f"❌ {message}")
    
    if undo_clicked:
        st.markdown("### ↩️ Undo Organization")
        
        success, message, undone, errors = undo_organization(folder_path)
        
        if success:
            st.success(f"✅ {message}")
            if errors > 0:
                st.warning(f"⚠️ {errors} errors")
            
            st.session_state.scan = True
            st.rerun()
        else:
            st.error(f"❌ {message}")

elif folder_path:
    st.info("📂 Click 'Scan' to analyze this folder")

st.divider()
st.markdown("""
<div style="text-align:center;color:#666;font-size:0.9rem;">
    🔥 Built with Python & Streamlit | Smart File Organizer v3.0
</div>
""", unsafe_allow_html=True)
