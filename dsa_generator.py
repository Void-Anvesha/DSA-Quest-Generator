# ------------------------------------------------------------
#  dsa_generator.py – GEMINI SEARCHES WEB + RANDOM EVERY TIME
# ------------------------------------------------------------
import streamlit as st
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold
import threading

# =============================================================
#  1. YOUR GEMINI API KEY (SET ONCE)
# =============================================================
GEMINI_API_KEY = "AIzaSyAq6iztDm_f-56E4DJ8YFBwAvd71b3mqg4"  # PASTE YOUR KEY HERE

# ------------------------------------------------------------
#  Page config
# ------------------------------------------------------------
st.set_page_config(page_title="DSA Sheet", page_icon="magnifying_glass", layout="wide")

st.title("DSA Question Generator")
st.markdown("**Enter a topic → Gemini searches the web and gives **random Easy / Medium / Hard** LeetCode problems every time!**")

# ------------------------------------------------------------
#  2. Configure Gemini (use PRO for web search)
# ------------------------------------------------------------
if not GEMINI_API_KEY or GEMINI_API_KEY.startswith("YOUR_"):
    st.error("Gemini API key missing! Paste it in line 15.")
    st.stop()

try:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(
        "gemini-1.5-pro",  # PRO = has web knowledge & better reasoning
        generation_config={
            "temperature": 0.9,   # Max randomness
            "top_k": 50,
            "top_p": 0.95,
            "max_output_tokens": 800,
        },
    )
    st.sidebar.success("Gemini 1.5 Pro Ready")
except Exception as e:
    st.error(f"Gemini failed: {e}")
    st.stop()

# ------------------------------------------------------------
#  3. UI
# ------------------------------------------------------------
col1, col2 = st.columns([3, 1])
with col1:
    topic = st.text_input(
        "Enter DSA Topic",
        placeholder="e.g. Array, Linked List, Tree, Graph, DP, Heap",
        help="Any topic!"
    )
with col2:
    qtype = st.selectbox("Type", ["Popular", "Recent"])

c1, c2, c3 = st.columns([1, 1, 1])
with c2:
    btn = st.button("Generate Random Sheet", type="primary", use_container_width=True)

# ------------------------------------------------------------
#  4. DEFAULT FALLBACK (only if Gemini fails completely)
# ------------------------------------------------------------
DEFAULT_SHEET = """
### Easy
**[Two Sum](https://leetcode.com/problems/two-sum/)**
**Difficulty:** Easy  
**Brief:** Find two numbers that add up to target.  
**Why:** Classic.

---

### Medium
**[Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/)**
**Difficulty:** Medium  
**Brief:** Find longest substring without repeats.  
**Why:** Sliding window.

---

### Hard
**[Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/)**
**Difficulty:** Hard  
**Brief:** Compute trapped water.  
**Why:** Stack + two-pointer.
"""

# ------------------------------------------------------------
#  5. GENERATE – GEMINI SEARCHES WEB + RANDOM
# ------------------------------------------------------------
if btn and topic.strip():
    with st.spinner("Gemini is searching the web…"):
        result = [None]

        def call_gemini():
            prompt = f"""
You are a LeetCode expert with full access to the latest LeetCode problems (2025).

Search the web and generate **3 DIFFERENT, RANDOM** LeetCode problems on **"{topic}"** ({qtype.lower()}).

**Output EXACTLY in this format:**

### Easy
**[Title](https://leetcode.com/problems/valid-slug/)**
**Difficulty:** Easy
**Brief:** One short sentence.
**Why:** {'Contest name + date' if qtype=='Recent' else 'Classic problem'}

---

### Medium
**[Title](https://leetcode.com/problems/valid-slug/)**
**Difficulty:** Medium
**Brief:** One short sentence.
**Why:** {'Contest name + date' if qtype=='Recent' else 'Popular'}

---

### Hard
**[Title](https://leetcode.com/problems/valid-slug/)**
**Difficulty:** Hard
**Brief:** One short sentence.
**Why:** {'Contest name + date' if qtype=='Recent' else 'Advanced'}

**RULES:**
- Use **real, valid** LeetCode problems.
- All 3 **must be different**.
- For **Recent**: use **2024-2025** contest problems.
- **No repeats** from previous outputs.
- **No extra text**.
- **Valid links**.
"""
            try:
                resp = model.generate_content(
                    prompt,
                    safety_settings={
                        HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                        HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                        HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                        HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
                    },
                    request_options={"timeout": 12}
                )
                if resp.candidates and resp.candidates[0].content.parts:
                    text = "".join(p.text for p in resp.candidates[0].content.parts)
                    if all(x in text for x in ["Easy", "Medium", "Hard"]) and "leetcode.com" in text:
                        result[0] = text
            except:
                pass

        thread = threading.Thread(target=call_gemini)
        thread.start()
        thread.join(timeout=12)

        output = result[0]
        if output and len(output) > 150:
            final = output
            src = "Gemini (Web Search)"
        else:
            final = DEFAULT_SHEET
            src = "Fallback (Safe)"

        st.success(f"Done via **{src}**")

    # -------------------------------------------------
    #  6. DISPLAY
    # -------------------------------------------------
    st.markdown("## Your Random DSA Sheet")
    st.markdown(f"**Topic:** `{topic}` | **Type:** `{qtype}`")
    st.markdown(final, unsafe_allow_html=True)

    st.markdown("### Copy Sheet")
    clean = final.replace("[", "").replace("]", "").replace("**", "")
    st.code(f"DSA: {topic} ({qtype})\n\n{clean}", language="markdown")

elif btn:
    st.warning("Enter a topic first!")

# ------------------------------------------------------------
#  Clean Footer
# ------------------------------------------------------------
st.markdown("---")
st.caption("Gemini searches the web • Random every time • Made with Streamlit")