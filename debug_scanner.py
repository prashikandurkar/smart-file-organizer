import streamlit as st
import os
from pathlib import Path

st.set_page_config(page_title="Debug Scanner", layout="wide")

st.title("🔍 Debug Scanner - Test Your Paths")

folder = st.text_input("📂 Enter folder path:", "C:/Users/prash/Downloads")

if st.button("📊 Test Scan"):
    st.write("---")
    st.write(f"**Testing path:** {folder}")
    
    # Check if path exists
    exists = os.path.exists(folder)
    st.write(f"**Path exists:** {exists}")
    
    if exists:
        # Check if it's a directory
        is_dir = os.path.isdir(folder)
        st.write(f"**Is directory:** {is_dir}")
        
        if is_dir:
            # Count files
            try:
                items = list(Path(folder).iterdir())
                files = [f for f in items if f.is_file()]
                folders = [f for f in items if f.is_dir()]
                
                st.success(f"✅ Found {len(files)} files and {len(folders)} folders")
                
                # Show sample files
                if files:
                    st.write("**Sample files (first 5):**")
                    for f in files[:5]:
                        st.write(f"  - {f.name}")
                else:
                    st.warning("⚠️ No files found in this folder")
                    
            except PermissionError:
                st.error("❌ Permission denied! Try running as administrator.")
            except Exception as e:
                st.error(f"❌ Error: {e}")
    else:
        st.error(f"❌ Folder not found: {folder}")
        st.info("💡 Try different path formats: C:/Users/prash/Downloads")

st.write("---")
st.info("Try different path formats until one works")
