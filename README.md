
# Community Data Collection Platform

A web-based client application built with Python and Streamlit to contribute data to the Corpus API. This platform provides a user-friendly interface for authentication, data entry, and media file uploads.


---

##  Features

- **User Authentication:** Secure login and session management.
- **Multi-Page Interface:** A clean, navigable user experience with separate pages for different tasks.
- **Dynamic Content Form:** A form for submitting text-based metadata for any type of content.
- **File Uploads with Chunking:** Robustly handles large file uploads by breaking them into smaller chunks, preventing server timeouts and `400 Bad Request` errors.
- **Dynamic Category Loading:** Fetches and displays available data categories directly from the API.
- **User Profile Page:** Allows users to view their registered information.
- **Real-time Feedback:** Provides instant success, warning, and error messages to the user.

---

##  Tech Stack

- **Backend & Frontend:** Python with [Streamlit](https://streamlit.io/)
- **API Communication:** [Requests](https://requests.readthedocs.io/en/latest/)
- **Environment Management:** [python-dotenv](https://pypi.org/project/python-dotenv/) for handling API configurations.

---

##  Setup and Usage

Follow these steps to get the application running on your local machine.

### Prerequisites

- [Python 3.8+](https://www.python.org/downloads/)
- `pip` (Python package installer)

### 1. Clone the Repository

Clone this project to your local machine.
```bash
git clone <your-repository-url>
cd client_app
```

### 2. Create a Virtual Environment

It is highly recommended to use a virtual environment to manage project dependencies.
```bash
# Create the virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
.\venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

Install all the required Python libraries from the `requirements.txt` file.
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

The application needs to know the URL of the Corpus API.

1.  Create a file named `.env` in the root of the project folder (`client_app`).
2.  Add the following line to the `.env` file:

    ```
    API_BASE_URL=https://api.corpus.swecha.org/api/v1
    ```

### 5. Run the Application

Now you are ready to launch the Streamlit server.
```bash
streamlit run app.py
```
Your web browser should automatically open a new tab with the application running. If not, open your browser and navigate to the "Local URL" displayed in your terminal (usually `http://localhost:8501`).


## 🌐 API Dependency

This is a client-side application and is entirely dependent on the **Swecha Corpus API** being available at the configured `API_BASE_URL`. If the API is down or changes its endpoints, this application may not function correctly.

---

## 💡 Future Improvements

- [ ] Implement a user registration workflow.
- [ ] Add a "My Contributions" page to view a user's past submissions.
- [ ] Implement user profile editing functionality
- [ ] Add more robust error handling and user feedback for different API responses.

```