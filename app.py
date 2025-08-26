import streamlit as st
import requests
import uuid
import json
import math

# --- Configuration and Helper Functions (No changes here) ---
API_BASE_URL = "https://api.corpus.swecha.org/api/v1"

def login_user(phone, password):
    # ... (same as before)
    try:
        response = requests.post(f"{API_BASE_URL}/auth/login", json={"phone": phone, "password": password})
        response.raise_for_status()
        data = response.json()
        token = data.get('access_token')
        headers = {"Authorization": f"Bearer {token}"}
        user_response = requests.get(f"{API_BASE_URL}/auth/me", headers=headers)
        user_response.raise_for_status()
        user_data = user_response.json()
        return token, user_data
    except Exception:
        st.error(f"Login failed. Please check your credentials.")
        return None, None

def get_categories(token):
    # ... (same as before)
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{API_BASE_URL}/categories/", headers=headers)
        response.raise_for_status()
        return response.json()
    except Exception:
        st.error("Could not load categories.")
        return []

# ===================================================================
# UPGRADED CHUNK UPLOAD FUNCTION
# ===================================================================
def upload_file_in_chunks(token, upload_uuid, file):
    """Breaks a file into chunks and uploads them one by one."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        # Read the entire file into memory
        file_bytes = file.read()
        file_size = len(file_bytes)
        
        # Define the chunk size (e.g., 5MB)
        chunk_size = 5 * 1024 * 1024 
        total_chunks = math.ceil(file_size / chunk_size)
        
        st.info(f"Uploading '{file.name}' ({file_size / (1024*1024):.2f} MB) in {total_chunks} chunk(s)...")
        progress_bar = st.progress(0)

        for i in range(total_chunks):
            # Get the chunk of data
            start = i * chunk_size
            end = start + chunk_size
            chunk_data = file_bytes[start:end]
            
            # Prepare the request for this specific chunk
            files = {'chunk': (file.name, chunk_data, file.type)}
            data = {
                "upload_uuid": upload_uuid,
                "chunk_index": i,
                "total_chunks": total_chunks,
                "filename": file.name,
            }

            response = requests.post(f"{API_BASE_URL}/records/upload/chunk", headers=headers, data=data, files=files)
            response.raise_for_status()
            
            # Update the progress bar
            progress_bar.progress((i + 1) / total_chunks)

        st.success(f"All {total_chunks} chunks for '{file.name}' uploaded successfully.")
        return True # Return True on success

    except Exception as e:
        st.error(f"File Chunk Upload failed for {file.name}: {e}")
        return False


def finalize_record(token, record_data):
    # ... (same as before)
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.post(f"{API_BASE_URL}/records/", headers=headers, json=record_data)
        response.raise_for_status()
        st.info(f"Finalizing record for: {record_data['filename']}")
        return response.json()
    except Exception as e:
        st.error(f"Finalization failed for {record_data['filename']}: {e}")
        return None

# --- Streamlit Session State and Login Page (No changes here) ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'page' not in st.session_state:
    st.session_state['page'] = 'Home'

def show_login_page():
    # ... (same as before)
    st.title("Community Data Collection Platform")
    st.write("Please log in to contribute.")
    with st.form("login_form"):
        phone = st.text_input("Phone Number")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")
        if submitted:
            token, user = login_user(phone, password)
            if token and user:
                st.session_state['logged_in'] = True
                st.session_state['token'] = token
                st.session_state['user'] = user
                st.session_state['page'] = 'Home'
                st.rerun()

# --- NEW CONTRIBUTION PAGE (Updated Logic) ---
def show_contribution_page():
    st.title("📝 New Contribution")
    st.write("Fill out the form below to add new data to the collection.")

    token = st.session_state['token']
    categories = get_categories(token)
    if not categories:
        st.warning("Could not load categories. Please try again later.")
        return

    category_options = {cat['name']: cat['id'] for cat in categories}
    release_rights_map = { "This work is created by me...": "creator", "I have permission...": "family_or_friend", "I downloaded this...": "downloaded" }
    language_map = { "English": "english", "Telugu": "telugu", "Hindi": "hindi", "Tamil": "tamil" }

    with st.form("content_form"):
        st.subheader("Content Details")
        title = st.text_input("Content Title *")
        short_desc = st.text_area("Short Description *")
        detailed_content = st.text_area("Detailed Content / Transcript *", height=200)
        
        st.subheader("Classification")
        category_name = st.selectbox("Category *", options=list(category_options.keys()))
        language_ui = st.selectbox("Language *", options=list(language_map.keys()))
        release_rights_ui = st.radio("Release Rights *", options=list(release_rights_map.keys()))

        st.subheader("Media Files *")
        uploaded_files = st.file_uploader("Upload one or more files", accept_multiple_files=True)
        
        submitted = st.form_submit_button("Submit Contribution")

        if submitted:
            if not all([title, short_desc, detailed_content, category_name, uploaded_files]):
                st.warning("Please fill out all required fields and select at least one file.")
            else:
                successful_uploads = 0
                for file in uploaded_files:
                    st.write(f"--- Starting upload for {file.name} ---")
                    upload_uuid = str(uuid.uuid4())
                    
                    # STEP 1: Upload the file using the new chunking function
                    is_chunk_upload_successful = upload_file_in_chunks(token, upload_uuid, file)
                    
                    if is_chunk_upload_successful:
                        # STEP 2: Finalize the record
                        combined_description = f"Short Description: {short_desc}\nDetailed Content: {detailed_content}"
                        file_size = file.tell()
                        file.seek(0) # Reset file pointer after reading
                        total_chunks = math.ceil(file_size / (5 * 1024 * 1024))
                        
                        record_data = {
                            "title": title, "description": combined_description, "content": detailed_content,
                            "category_id": category_options[category_name],
                            "user_id": st.session_state['user']['id'],
                            "upload_uuid": upload_uuid, "filename": file.name,
                            "media_type": file.type.split('/')[0], "total_chunks": total_chunks,
                            "language": language_map.get(language_ui),
                            "release_rights": release_rights_map.get(release_rights_ui),
                        }
                        final_response = finalize_record(token, record_data)
                        if final_response:
                            successful_uploads += 1
                
                if successful_uploads > 0:
                    st.success(f"{successful_uploads} file(s) submitted successfully!")
                    st.balloons()
                else:
                    st.error("Submission failed. Please check the messages above and try again.")

# --- Home, Profile, and Main App Router (No changes needed here) ---
def show_home_page():
    # ... (same as before)
    st.title("🏠 Home")
    st.write(f"Welcome back, **{st.session_state['user'].get('name', 'Contributor')}**!")
    st.markdown("---")
    st.subheader("About this Platform")
    st.write("""
    This platform is a collaborative space for collecting and organizing diverse data. 
    Your contributions help build a rich, multilingual corpus that can be used for research, training, and cultural preservation.
    """)

def show_profile_page():
    # ... (same as before)
    st.title("👤 My Profile")
    user_data = st.session_state.get('user')
    if user_data:
        st.subheader("Your Information")
        st.text_input("Name", value=user_data.get('name'), disabled=True)
        st.text_input("Email", value=user_data.get('email'), disabled=True)
        st.text_input("Phone Number", value=user_data.get('phone'), disabled=True)
        st.text_input("Location / Place", value=user_data.get('place'), disabled=True)
        st.info("User profile editing is not yet available through this API.")

def main_app():
    with st.sidebar:
        st.subheader(f"Welcome, {st.session_state['user'].get('name', 'User')}!")
        page_options = ["Home", "New Contribution", "My Profile"]
        page = st.radio("Navigation", page_options)
        st.session_state['page'] = page
        if st.button("Logout"):
            st.session_state.clear()
            st.rerun()

    if st.session_state['page'] == 'Home':
        show_home_page()
    elif st.session_state['page'] == 'New Contribution':
        show_contribution_page()
    elif st.session_state['page'] == 'My Profile':
        show_profile_page()

# --- Main Execution Block ---
if st.session_state.get('logged_in', False):
    main_app()
else:
    show_login_page()