import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai
import os
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound

# ------------------ LOAD ENV ------------------
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# ------------------ HEADER ------------------
header = '''
<div class="header" style="text-align:center; padding:10px;">
    <h2>YouTube Summarizer by Edureka</h2>
</div>
'''
st.markdown(header, unsafe_allow_html=True)

# ------------------ INPUT ------------------
st.markdown(
    "<h3 style='text-align:center; color:green;'>Enter YouTube Video Link to get Detailed Notes</h3>",
    unsafe_allow_html=True
)
youtube_link = st.text_input("")

# ------------------ FUNCTIONS ------------------

def get_video_id(url):
    """
    Extracts the video ID from standard YouTube URLs or youtu.be links
    """
    try:
        if "youtu.be" in url:
            return url.split("/")[-1]
        elif "youtube.com" in url:
            return url.split("v=")[1].split("&")[0]
        else:
            return None
    except IndexError:
        return None

def extract_transcript_details(video_id):
    """
    Fetches the transcript of a YouTube video using stable get_transcript method
    """
    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        transcript_text = " ".join([t['text'] for t in transcript_list])
        return transcript_text
    except TranscriptsDisabled:
        st.error("Transcript is disabled for this video.")
    except NoTranscriptFound:
        st.error("No transcript found for this video.")
    except Exception as e:
        st.error(f"Error fetching transcript: {e}")
    return None

def generate_gemini_content(transcript_text, prompt):
    """
    Generates a summary using Google Gemini Pro API
    """
    try:
        model = genai.GenerativeModel("gemini-pro")
        response = model.generate_content(prompt + "\n\n" + transcript_text)
        return response.text
    except Exception as e:
        st.error(f"Error generating summary: {e}")
        return None

# ------------------ DISPLAY VIDEO THUMBNAIL ------------------
if youtube_link:
    video_id = get_video_id(youtube_link)
    if video_id:
        st.image(f"http://img.youtube.com/vi/{video_id}/0.jpg", use_column_width=True)
    else:
        st.error("Please provide a valid YouTube link.")

# ------------------ BUTTON ------------------
prompt = "Please summarize this video transcript into 250 words or less, highlighting key points."

if st.button("Get Detailed Notes"):
    if not youtube_link:
        st.warning("Please enter a YouTube link first!")
    else:
        video_id = get_video_id(youtube_link)
        if video_id:
            transcript_text = extract_transcript_details(video_id)
            if transcript_text:
                with st.spinner("Generating summary..."):
                    summary = generate_gemini_content(transcript_text, prompt)
                if summary:
                    st.markdown("## Detailed Notes:")
                    st.write(summary)
        else:
            st.error("Invalid YouTube link.")

# ------------------ FOOTER ------------------
footer = '''
<div class="footer" style="text-align:center; padding:10px;">
    <p>Learn more about AI & Machine Learning at  
       <a href="https://github.com/MahendarC/" target="_blank">Mahendar</a>
    </p>
</div>
'''
st.markdown(footer, unsafe_allow_html=True)
