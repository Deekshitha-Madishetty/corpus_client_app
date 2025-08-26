# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial scaffolding for multi-language support beyond Telugu and English.
- Added a "Copy to Clipboard" button for the generated output.

### Changed
- Improved the prompt for blog post generation for more creative and structured outputs.

### Fixed
- Fixed a bug where the text area wasn't clearing correctly after switching input methods.


## [0.2.0] - 2024-MM-DD

This version expands the project from a single-purpose tool to a more versatile content assistant and improves the development workflow significantly.

### Added
- **New Feature: Blog & Journal Generation:** Users can now choose to generate a blog post or journal entry in addition to a formal email.
- **Improved Code Quality:** Introduced **Ruff** for high-speed code linting and formatting.
- **Developer Documentation:**
    - Added a comprehensive `CONTRIBUTING.md` to guide new contributors.
    - Added templates for Issues and Merge Requests (`issue_template.md`, `MR_template.md`).
    - Added a `.pre-commit-config.yaml` to automate code quality checks.
- **Project Transparency:** Created this `CHANGELOG.md` file to track project history.

### Changed
- **UI Refactor:** Migrated user input handling to `st.session_state` for more robust state management, especially after audio transcription.
- **Updated README:** The main `README.md` was updated to reflect the new blog generation capabilities and project vision.

## [0.1.0] - 2024-MM-DD

The initial Minimum Viable Product (MVP) release of Samvaad Setu. This version establishes the core functionality of the application.

### Added
- **Core Functionality:** Convert informal text or audio (in English or Telugu) into a formal English email.
- **Audio Transcription:** Integrated **OpenAI's Whisper** model for accurate speech-to-text.
- **Content Generation:** Integrated a powerful instruction-tuned LLM (e.g., Llama 3 / Flan-T5) for generating high-quality English content.
- **Bilingual Input:** Support for both text and audio input via `streamlit-webrtc`.
- **Corpus Collection Engine:** Implemented a local corpus collection system that saves all user inputs to a `local_corpus.jsonl` file with language tags and timestamps.
- **Initial UI:** Created the first version of the user interface using Streamlit.
