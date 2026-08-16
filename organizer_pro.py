import streamlit as st
import os
import shutil
import time
from pathlib import Path
from datetime import datetime
from collections import Counter
import json
import requests

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="Smart File Organizer Pro",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CUSTOM CSS WITH ANIMATIONS
# ============================================================
st.markdown("""
<style>
    /* Animated Gradient Background */
    @keyframes gradient {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    .main-header {
        background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab);
        background-size: 400% 400%;
        animation: gradient 15s ease infinite;
        padding: 2.5rem;
        border-radius: 20px;
        text-align: center;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 40px rgba(0,0,0,0.3);
        position: relative;
        overflow: hidden;
    }
    
    /* Floating Particles */
    .main-header::before {
        content: '✨';
        position: absolute;
        font-size: 2rem;
        animation: float 3s ease-in-out infinite;
        top: 10%;
        left: 5%;
    }
    .main-header::after {
        content: '🚀';
        position: absolute;
        font-size: 2rem;
        animation: float 4s ease-in-out infinite;
        bottom: 10%;
        right: 5%;
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        50% { transform: translateY(-20px) rotate(10deg); }
    }
    
    .main-header h1 {
        font-size: 3.5rem;
        font-weight: 800;
        text-shadow: 2px 2px 20px rgba(0,0,0,0.3);
        animation: pulse 2s ease-in-out infinite;
    }
    
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.02); }
    }
    
    .main-header p {
        font-size: 1.2rem;
        opacity: 0.95;
        animation: fadeInUp 1s ease;
    }
    
    /* Animated Stat Cards */
    @keyframes slideInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        color: white;
        animation: slideInUp 0.6s ease forwards;
        box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .stat-card:hover {
        transform: translateY(-5px) scale(1.02);
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.6);
    }
    
    .stat-card h3 {
        font-size: 2.5rem;
        font-weight: 800;
        margin: 0;
        animation: counter 1s ease;
    }
    
    .stat-card p {
        margin: 0;
        opacity: 0.9;
        font-size: 1rem;
    }
    
    /* Category Boxes with Hover Effects */
    @keyframes scaleIn {
        from { transform: scale(0.8); opacity: 0; }
        to { transform: scale(1); opacity: 1; }
    }
    
    .category-box {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 1rem;
        border-radius: 12px;
        text-align: center;
        color: white;
        animation: scaleIn 0.5s ease forwards;
        transition: all 0.3s ease;
        box-shadow: 0 3px 15px rgba(245, 87, 108, 0.3);
        cursor: pointer;
    }
    
    .category-box:hover {
        transform: scale(1.05) rotate(-2deg);
        box-shadow: 0 8px 30px rgba(245, 87, 108, 0.5);
    }
    
    .category-box h2 {
        font-size: 2.5rem;
        margin: 0;
    }
    
    .category-box strong {
        display: block;
        font-size: 0.9rem;
    }
    
    .category-box p {
        font-size: 2rem;
        font-weight: 800;
        margin: 0.2rem 0 0 0;
    }
    
    /* Custom Colors for each category */
    .cat-images { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }
    .cat-documents { background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); }
    .cat-videos { background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); }
    .cat-music { background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); }
    .cat-archives { background: linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%); }
    .cat-code { background: linear-gradient(135deg, #fccb90 0%, #d57eeb 100%); }
    .cat-applications { background: linear-gradient(135deg, #89f7fe 0%, #66a6ff 100%); }
    .cat-others { background: linear-gradient(135deg, #c3cfe2 0%, #f5f7fa 100%); }
    
    /* Animated Button */
    @keyframes glow {
        0%, 100% { box-shadow: 0 0 5px #667eea, 0 0 10px #667eea; }
        50% { box-shadow: 0 0 20px #667eea, 0 0 40px #667eea, 0 0 60px #667eea; }
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.8rem 2rem !important;
        font-size: 1.1rem !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        animation: glow 2s ease-in-out infinite;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px) scale(1.02);
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.5) !important;
    }
    
    /* Progress Bar Animation */
    .stProgress > div > div {
        background: linear-gradient(90deg, #667eea, #764ba2, #f093fb) !important;
        background-size: 200% 100% !important;
        animation: progressGradient 2s ease infinite !important;
        border-radius: 10px !important;
    }
    
    @keyframes progressGradient {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Sidebar Styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%) !important;
        color: white !important;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 1.5rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        color: white;
        margin-top: 2rem;
        animation: pulse 3s ease-in-out infinite;
    }
    
    /* Confetti Animation */
    @keyframes confettiFall {
        0% { transform: translateY(-100px) rotate(0deg); opacity: 1; }
        100% { transform: translateY(100vh) rotate(720deg); opacity: 0; }
    }
    
    .confetti {
        position: fixed;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        animation: confettiFall 3s ease-in forwards;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# FILE TYPES
# ============================================================
FILE_TYPES = {
    'Images': {
        'extensions': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp', '.ico', '.tiff'],
        'icon': '🖼️',
        'class': 'cat-images'
    },
    'Documents': {
        'extensions': ['.pdf', '.doc', '.docx', '.txt', '.xls', '.xlsx', '.ppt', '.pptx', '.odt', '.rtf', '.tex', '.md', '.csv'],
        'icon': '📄',
        'class': 'cat-documents'
    },
    'Videos': {
        'extensions': ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v', '.mpg'],
        'icon': '🎬',
        'class': 'cat-videos'
    },
    'Music': {
        'extensions': ['.mp3', '.wav', '.aac', '.flac', '.ogg', '.wma', '.m4a', '.aiff'],
        'icon': '🎵',
        'class': 'cat-music'
    },
    'Archives': {
        'extensions': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz', '.iso'],
        'icon': '📦',
        'class': 'cat-archives'
    },
    'Code': {
        'extensions': ['.py', '.js', '.html', '.css', '.cpp', '.java', '.json', '.xml', '.c', '.h', '.php', '.rb', '.go', '.rs', '.ts', '.jsx', '.tsx'],
        'icon': '💻',
        'class': 'cat-code'
    },
    'Applications': {
        'extensions': ['.exe', '.msi', '.app', '.deb', '.rpm', '.dmg', '.pkg'],
        'icon': '⚙️',
        'class': 'cat-applications'
    },
    'Others': {
        'extensions': [],
        'icon': '📂',
        'class': 'cat-others'
    }
}

IGNORE_FILES = ['.organizer_log.txt', '.DS_Store', 'Thumbs.db']

# ============================================================
# FUNCTIONS
# ============================================================
def get_file_category(filename):
    file_ext = Path(filename).suffix.lower()
    for category, data in FILE_TYPES.items():
        if file_ext in data['extensions']:
            return category
    return 'Others'

def scan_directory(directory_path):
    directory = Path(directory_path)
    if not directory.exists():
        return {}, [], 0
    files = []
    try:
        for f in directory.iterdir():
            if f.is_file() and f.name not in IGNORE_FILES:
                files.append(f)
    except PermissionError:
        st.warning("⚠️ Permission denied for some files")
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
            status_text.text(f"✨ Processing {i+1}/{total_files}...")
    if moved_count > 0:
        log_file = directory / '.organizer_log.txt'
        with open(log_file, 'w', encoding='utf-8') as f:
            for item in organized_files:
                f.write(f"{item['original']}|{item['destination']}|{item['category']}\n")
    elapsed_time = time.time() - start_time
    return True, "Organization complete!", moved_count, duplicate_count, errors, elapsed_time

def undo_organization(directory_path):
    directory = Path(directory_path)
    log_file = directory / '.organizer_log.txt'
    if not log_file.exists():
        return False, "No organization log found to undo.", 0, 0
    undone = 0
    errors = 0
    try:
        with open(log_file, 'r', encoding='utf-8') as f:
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
# MAIN UI
# ============================================================

# Header
st.markdown("""
<div class="main-header">
    <h1>✨ SMART FILE ORGANIZER PRO</h1>
    <p>🚀 Intelligent File Automation with Style</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### 🎯 Actions")
    
    folder_path = st.text_input("📂 Folder Path", "test_folder", placeholder="Enter folder path...")
    
    st.markdown("---")
    
    scan_clicked = st.button("📊 Scan", use_container_width=True)
    preview_clicked = st.button("🔍 Preview", use_container_width=True, type="secondary")
    organize_clicked = st.button("🚀 Organize", use_container_width=True, type="primary")
    undo_clicked = st.button("↩️ Undo", use_container_width=True, type="secondary")
    
    st.markdown("---")
    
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
if 'organized' not in st.session_state:
    st.session_state.organized = False

# Handle scan
if scan_clicked or st.session_state.scan:
    if folder_path and os.path.exists(folder_path) and os.path.isdir(folder_path):
        with st.spinner("🔍 Scanning folder..."):
            stats, file_details, total = scan_directory(folder_path)
            st.session_state.stats = stats
            st.session_state.file_details = file_details
            st.session_state.total_files = total
            st.session_state.scan = False
            st.session_state.organized = False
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
        <div class="stat-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
            <h3>📁 {categories}</h3>
            <p>Categories</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        total_size = sum([f.get('size', 0) for f in st.session_state.file_details])
        size_mb = total_size / (1024 * 1024)
        st.markdown(f"""
        <div class="stat-card" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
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
            cat_class = FILE_TYPES.get(category, {}).get('class', 'cat-others')
            with cols[i % 4]:
                st.markdown(f"""
                <div class="category-box {cat_class}">
                    <h2>{icon}</h2>
                    <strong>{category}</strong>
                    <p>{count}</p>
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
                for f in files[:20]:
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
            st.balloons()
            st.success(f"✅ {message}")
            st.info(f"📁 Files organized: {moved}")
            if duplicates > 0:
                st.warning(f"📋 Duplicates renamed: {duplicates}")
            if errors > 0:
                st.error(f"❌ Errors: {errors}")
            st.success(f"⏱️ Time: {elapsed:.2f} seconds")
            st.session_state.organized = True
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
    st.info("📂 Enter a folder path and click 'Scan' to analyze it")
else:
    st.info("📂 Please enter a folder path in the sidebar")

# Footer
st.markdown("""
<div class="footer">
    🔥 Built with Python & Streamlit | Smart File Organizer Pro v4.0
</div>
""", unsafe_allow_html=True)
