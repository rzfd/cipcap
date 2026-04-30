import sys
from pathlib import Path

# Ensure project root is on sys.path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

st.set_page_config(page_title="AI Video Auto-Cutter", page_icon="🎬", layout="wide")

st.title("AI Video Auto-Cutter")
st.markdown(
    "Paste a YouTube or TikTok URL, describe what moments you want, "
    "and get a highlight reel — powered by Claude CLI."
)

url = st.text_input("Paste YouTube or TikTok URL", placeholder="https://youtube.com/watch?v=...")

if url:
    st.video(url)

user_prompt = st.text_area(
    "What moments do you want?",
    placeholder='e.g. "funniest jokes" or "scenes where she wears the Spider-Man suit"',
)

mode_choice = st.selectbox("Mode", ["Auto-detect", "Audio", "Visual", "Both"])

MODE_MAP = {
    "Auto-detect": None,
    "Audio": "audio",
    "Visual": "visual",
    "Both": "both",
}

if st.button("Generate Highlight", type="primary", disabled=not (url and user_prompt)):
    from app.pipeline.orchestrator import run

    mode_override = MODE_MAP[mode_choice]

    status = st.status("Processing...", expanded=True)
    output_path = None

    try:
        gen = run(url, user_prompt, mode_override)
        while True:
            try:
                progress_msg = next(gen)
                status.write(progress_msg)
            except StopIteration as e:
                output_path = e.value
                break

        status.update(label="Done!", state="complete")

        if output_path and Path(output_path).exists():
            st.success("Highlight reel ready!")
            st.video(str(output_path))

            with open(output_path, "rb") as f:
                st.download_button(
                    label="Download Highlight Reel",
                    data=f,
                    file_name=Path(output_path).name,
                    mime="video/mp4",
                )
    except Exception as e:
        status.update(label="Error", state="error")
        st.error(f"Pipeline failed: {e}")
