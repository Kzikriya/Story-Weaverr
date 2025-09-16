import streamlit as st
import google.generativeai as genai

# App UI
st.set_page_config(page_title="Story Weaver", page_icon="📖")
st.title("📖 Story Weaver - Interactive Story Builder")
st.markdown("Co-create stories with AI - start with an idea and watch it unfold")

# API key input
api_key = st.sidebar.text_input("Enter your Gemini API Key:", type="password")
if not api_key:
    st.info("👈 Please enter your Gemini API key in the sidebar to continue")
    st.stop()

# Configure Gemini
try:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-pro')
except Exception as e:
    st.error("Invalid API key. Please check your API key and try again.")
    st.stop()

# Initialize session state for story
if "story_history" not in st.session_state:
    st.session_state.story_history = []
if "current_story" not in st.session_state:
    st.session_state.current_story = ""

# Sidebar for story management
with st.sidebar:
    st.header("Story Settings")
    genre = st.selectbox(
        "Genre",
        ["Fantasy", "Sci-Fi", "Mystery", "Romance", "Adventure", "Horror", "Historical"]
    )
    
    st.subheader("Story Elements")
    character = st.text_input("Main Character (optional):")
    setting = st.text_input("Setting (optional):")
    
    st.subheader("Manage Your Story")
    if st.button("New Story"):
        st.session_state.story_history = []
        st.session_state.current_story = ""
        st.experimental_rerun()
    
    if st.session_state.story_history:
        st.info("Previous story parts:")
        for i, part in enumerate(st.session_state.story_history):
            st.caption(f"Part {i+1}: {part[:50]}...")

# Main story area
st.subheader("Your Story")

if st.session_state.current_story:
    st.markdown(st.session_state.current_story)
else:
    st.info("Start a new story by entering an idea below")

# Story progression
st.subheader("Continue the Story")
col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    direction = st.text_input(
        "What should happen next? (or leave blank for AI to continue):",
        placeholder="e.g., Suddenly, a mysterious door appears..."
    )

with col2:
    action = st.selectbox(
        "Story Action",
        ["Continue", "Add Twist", "Introduce Character", "Create Conflict", "Resolve"]
    )

with col3:
    st.write("")
    st.write("")
    continue_btn = st.button("Continue Story →")

if continue_btn:
    with st.spinner("Writing the next part of your story..."):
        if not st.session_state.current_story:
            # Starting a new story
            prompt = f"""
            Write the beginning of a {genre} story.
            Main character: {character if character else 'Create an interesting character'}
            Setting: {setting if setting else 'Create an engaging setting'}
            
            Write an engaging opening paragraph that sets the scene and introduces the character.
            End with a hook that makes the reader want to continue.
            """
        else:
            # Continuing existing story
            prompt = f"""
            Continue this {genre} story:
            {st.session_state.current_story}
            
            Next action: {action}
            Direction: {direction if direction else 'Continue the story naturally'}
            
            Write the next paragraph of the story, maintaining consistency with what's already written.
            End with something that creates anticipation for what might happen next.
            """
        
        try:
            response = model.generate_content(prompt)
            new_content = response.text
            
            # Update story history
            st.session_state.story_history.append(st.session_state.current_story)
            st.session_state.current_story += "\n\n" + new_content if st.session_state.current_story else new_content
            
            st.experimental_rerun()
            
        except Exception as e:
            st.error("Failed to generate story content. Please try again.")

# Story tools
if st.session_state.current_story:
    st.subheader("Story Tools")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Suggest Title"):
            with st.spinner("Generating title ideas..."):
                prompt = f"""
                Suggest 5 compelling titles for this story:
                {st.session_state.current_story}
                
                Make the titles engaging and appropriate for the {genre} genre.
                """
                
                try:
                    response = model.generate_content(prompt)
                    st.success("Title Suggestions:")
                    st.write(response.text)
                except:
                    st.error("Couldn't generate titles")
    
    with col2:
        st.download_button(
            label="Download Story",
            data=st.session_state.current_story,
            file_name="my_story.txt",
            mime="text/plain"
        )

# Footer
st.markdown("---")
st.caption("Powered by Google Gemini • Story Weaver © 2023")