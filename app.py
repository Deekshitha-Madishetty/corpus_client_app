import streamlit as st
import requests
import uuid
from datetime import datetime

# --- Configuration ---
API_BASE_URL = "https://api.corpus.swecha.org/api/v1"

# --- API Helper Functions ---

def login_user(phone, password):
    """Logs in and returns the token and user data."""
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
        st.error("Login failed. Please check your credentials.")
        return None, None

def get_categories(token):
    """Fetches the list of categories."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{API_BASE_URL}/categories/", headers=headers)
        response.raise_for_status()
        return response.json()
    except Exception:
        st.error("Could not load categories.")
        return []

def get_user_contributions(token, user_id):
    """Fetch contributions + stats for a user."""
    headers = {"Authorization": f"Bearer {token}"}
    stats = {
        "text": {"count": 0, "duration": 0},
        "image": {"count": 0, "duration": 0},
        "audio": {"count": 0, "duration": 0},
        "video": {"count": 0, "duration": 0}
    }
    all_contributions = []

    try:
        response = requests.get(f"{API_BASE_URL}/users/{user_id}/contributions", headers=headers)
        response.raise_for_status()
        data = response.json()

        # Counts
        counts = data["contributions_by_media_type"]
        stats["text"]["count"] = counts["text"]
        stats["image"]["count"] = counts["image"]
        stats["audio"]["count"] = counts["audio"]
        stats["video"]["count"] = counts["video"]

        # Durations
        stats["audio"]["duration"] = data.get("audio_duration", 0)
        stats["video"]["duration"] = data.get("video_duration", 0)

        # Flatten contributions
        for media in ["audio_contributions","video_contributions","text_contributions","image_contributions"]:
            if data.get(media):
                all_contributions.extend(data[media])

    except Exception as e:
        st.error(f"Error loading contributions: {e}")

    return stats, all_contributions

def upload_chunk(token, upload_uuid, file):
    """Uploads a single file chunk."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        files = {'chunk': (file.name, file.getvalue(), file.type)}
        data = {
            "upload_uuid": upload_uuid,
            "chunk_index": 0,
            "total_chunks": 1,
            "filename": file.name
        }
        response = requests.post(f"{API_BASE_URL}/records/upload/chunk", headers=headers, data=data, files=files)
        response.raise_for_status()
        st.info(f"Chunk for '{file.name}' uploaded successfully.")
        return response.json()
    except Exception as e:
        st.error(f"File Chunk Upload failed: {e}")
        return None

def finalize_record(token, record_data):
    """Finalize chunk upload and create a record."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.post(f"{API_BASE_URL}/records/upload", headers=headers, data=record_data)
        response.raise_for_status()
        st.info(f"Finalizing record for: {record_data['filename']}")
        return response.json()
    except Exception as e:
        st.error(f"Finalization failed for {record_data['filename']}: {e}")
        return None


# --- Streamlit Session State ---
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
if 'page' not in st.session_state: st.session_state['page'] = 'Home'


# --- PAGE 1: LOGIN ---
def show_login_page():
    st.title("Community Data Collection Platform")
    st.write("Please log in to contribute.")
    with st.form("login_form"):
        phone = st.text_input("Phone Number")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")
        if submitted:
            token, user = login_user(phone, password)
            if token and user:
                st.session_state.update({'logged_in': True, 'token': token, 'user': user, 'page': 'My Profile'})
                st.rerun()


# --- PAGE 2: NEW CONTRIBUTION ---
def show_contribution_page():
    st.title("📤 Upload Content")
    st.write("Choose how you'd like to contribute.")
    
    with st.form("content_form"):
        title = st.text_input("Title *")
        description = st.text_area("Description *", help="Provide a detailed description (minimum 32 characters)")
        uploaded_file = st.file_uploader("Upload Your File", type=['mp4','mov','png','jpg','jpeg','mp3','wav','aac'])

        # ✅ Ask for Language
        language = st.selectbox(
            "Language *",
            ["assamese","bengali","bodo","dogri","gujarati","hindi","kannada",
             "kashmiri","konkani","maithili","malayalam","marathi","meitei",
             "nepali","odia","punjabi","sanskrit","santali","sindhi",
             "tamil","telugu","urdu"]
        )

        # ✅ Ask for Rights
        release_rights = st.selectbox(
            "Release Rights *",
            ["creator","family_or_friend","downloaded","NA"]
        )

        submitted = st.form_submit_button("Submit Contribution")

        if submitted:
            if not all([title, description, uploaded_file]):
                st.warning("Please provide a title, description, and select a file.")
            elif len(description) < 32:
                st.warning("Description must be at least 32 characters long.")
            else:
                with st.spinner(f"Processing '{uploaded_file.name}'..."):
                    token = st.session_state['token']
                    categories = get_categories(token)
                    if not categories:
                        st.error("Cannot proceed: Failed to load categories.")
                        return
                    default_category_id = categories[0]['id']

                    upload_uuid = str(uuid.uuid4())
                    chunk_response = upload_chunk(token, upload_uuid, uploaded_file)
                    
                    if chunk_response:
                        record_data = {
                            "title": title,
                            "description": description,
                            "category_id": default_category_id,
                            "user_id": st.session_state['user']['id'],
                            "upload_uuid": upload_uuid,
                            "filename": uploaded_file.name,
                            "media_type": uploaded_file.type.split('/')[0],
                            "total_chunks": 1,
                            "language": language,
                            "release_rights": release_rights,
                            "use_uid_filename": False
                        }
                        
                        final_response = finalize_record(token, record_data)
                        if final_response:
                            st.success("Contribution submitted successfully!")
                            st.balloons()


# --- PAGE 3: MY PROFILE ---
def show_profile_page():
    st.title("👤 My Profile")
    user = st.session_state.get('user')
    token = st.session_state.get('token')

    if not user or not token:
        st.warning("Could not load user data. Please log in again.")
        return

    # User info
    st.markdown(f"**{user.get('name', 'User Name')}**")
    st.caption(f"@{user.get('id')}")
    st.success("Active")

    st.header("PROFILE INFORMATION")
    email = user.get('email', 'N/A')
    phone = user.get('phone', 'N/A')
    st.text_input("EMAIL", value=f"{email[:2]}***********{email.split('@')[1] if '@' in email else ''}", disabled=True, key="email_prof")
    st.text_input("PHONE", value=f"{phone[:3]}******{phone[-2:]}", disabled=True, key="phone_prof")
    
    col1, col2 = st.columns(2)
    with col1:
        st.text_input("GENDER", value=user.get('gender', 'Not specified'), disabled=True, key="gender_prof")
        st.text_input("LOCATION", value=user.get('place', 'Not specified'), disabled=True, key="loc_prof")
    with col2:
        dob = user.get('date_of_birth', 'Not specified')
        st.text_input("DATE OF BIRTH", value=dob, disabled=True, key="dob_prof")

    st.markdown("---")

    # Contributions
    st.header("Contributions by Media Type")
    with st.spinner("Loading your contribution stats..."):
        stats, contributions = get_user_contributions(token, user['id'])

    col1, col2, col3, col4 = st.columns(4)
    with col1: st.metric("Text Contributions", stats['text']['count'])
    with col2: st.metric("Image Contributions", stats['image']['count'])
    with col3: st.metric("Audio Contributions", stats['audio']['count'], f"{stats['audio']['duration']/3600:.1f} hours")
    with col4: st.metric("Video Contributions", stats['video']['count'], f"{stats['video']['duration']/3600:.1f} hours")
    
    st.metric("Total Contributions", len(contributions))
    
    st.header("MY CONTRIBUTIONS")
    
    if not contributions:
        st.info("You haven't made any contributions yet.")
    else:
        for c in contributions:
            with st.container(border=True):
                st.markdown(f"**{c.get('title', 'No Title')}** (`{c.get('id')}`)")
                st.caption(f"Category: {c.get('category_id')} | Media: {c.get('media_type','')} | Reviewed: {c.get('reviewed')}")
                st.markdown("---")


# --- Main Router ---
def main_app():
    with st.sidebar:
        user_name = st.session_state.get('user', {}).get('name', 'User')
        st.subheader(f"Welcome, {user_name}!")
        
        page_options = {"My Profile": "👤","New Contribution": "📤"}
        page = st.radio("Navigation", list(page_options.keys()), format_func=lambda x: f"{page_options[x]} {x}")
        st.session_state['page'] = page

        if st.button("Logout"):
            st.session_state.clear()
            st.rerun()
            
    if st.session_state['page'] == 'New Contribution':
        show_contribution_page()
    elif st.session_state['page'] == 'My Profile':
        show_profile_page()


# --- Main Execution ---
if st.session_state.get('logged_in', False):
    main_app()
else:
    show_login_page()
