import streamlit as st

from research import search_web, write_report

st.set_page_config(page_title="Research Desk", page_icon="🔎", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,700&display=swap');
.hero {padding: 1rem 0 1.5rem;}
.hero h1 {font-family: 'Fraunces', Georgia, serif; font-size: clamp(2.4rem, 8vw, 3.8rem);
  line-height: 1.1; margin: 0; color: #14213D;
  background: linear-gradient(transparent 68%, #FFE566 68%, #FFE566 92%, transparent 92%);
  display: inline;}
.hero p {font-size: 1.1rem; color: #46557A; margin-top: .8rem;}
.stButton button, .stDownloadButton button {min-height: 3rem; font-weight: 600;}
</style>
<div class="hero"><h1>Research Desk</h1>
<p>Give me a topic. I’ll search the web and write you a report with sources.</p></div>
""", unsafe_allow_html=True)


def secret_key() -> str:
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:  # no secrets file yet
        return ""


# Caching saves your free quota: the same topic is not generated twice.
@st.cache_data(ttl=6 * 3600, max_entries=100, show_spinner=False)
def cached_search(topic, per_query):
    sources = search_web(topic, per_query)
    if not sources:  # raising stops an empty result from being cached
        raise RuntimeError("Search returned nothing. Wait a minute and try again.")
    return sources


@st.cache_data(ttl=6 * 3600, max_entries=100, show_spinner=False)
def cached_report(_api_key, topic, sources, words):  # "_" keeps the key out of the cache
    return write_report(_api_key, topic, sources, words)


def use_example():
    if st.session_state.example:
        st.session_state.topic = st.session_state.example


with st.sidebar:
    st.header("Settings")
    own_key = st.text_input("Your Gemini API key (optional)", type="password",
                            help="Use your own free key if the shared limit is reached.")
    st.link_button("Get a free key", "https://aistudio.google.com/apikey")
    st.caption("Free-tier prompts may be used by Google, so don’t enter private information.")

topic = st.text_input("Research topic", key="topic", max_chars=200,
                      placeholder="e.g. Solar energy adoption in Pakistan")
st.pills("Or try an example", key="example", on_change=use_example,
         options=["Solar energy in Pakistan", "AI in healthcare", "Future of remote work"])
depth = st.radio("Report length", ["Quick", "Standard", "Detailed"], index=1, horizontal=True)

if st.button("Write my report", type="primary", use_container_width=True):
    api_key = own_key.strip() or secret_key()
    clean = " ".join(topic.split())
    if not clean:
        st.warning("Type a research topic first.")
    elif not api_key:
        st.error("No API key found. Paste your Gemini key in the sidebar.")
    else:
        per_query, words = {"Quick": (3, 500), "Standard": (5, 900), "Detailed": (7, 1500)}[depth]
        try:
            with st.status("Working on your report…", expanded=True) as status:
                st.write("Searching the web")
                sources = cached_search(clean, per_query)
                st.write(f"Found {len(sources)} sources. Writing, this can take a minute or two")
                report, model = cached_report(api_key, clean, sources, words)
                status.update(label="Report ready", state="complete", expanded=False)
            st.session_state.result = (clean, report, model, sources)
        except Exception as error:
            status_text = str(error)
            if "api key" in status_text.lower() or "api_key" in status_text.lower():
                st.error("That API key was rejected. Check it and try again.")
            else:
                st.error(f"Couldn’t finish the report. {status_text[:300]}")

if "result" in st.session_state:
    title, report, model, sources = st.session_state.result
    links = "\n".join(
        f"{i}. [{s['title'].replace('[', '(').replace(']', ')')}](<{s['url']}>)"
        for i, s in enumerate(sources, 1)
    )
    report_tab, source_tab = st.tabs(["Report", f"Sources ({len(sources)})"])
    with report_tab:
        with st.container(border=True):
            st.markdown(report)
        st.caption(f"Written by {model}. AI can make mistakes, so check important facts.")
        st.download_button("Download report", f"{report}\n\n## Sources\n{links}",
                           file_name="research_report.md", mime="text/markdown",
                           on_click="ignore", use_container_width=True)
    with source_tab:
        st.markdown(links)
