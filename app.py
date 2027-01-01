
"""Streamlit frontend for the Student Social Media and Mental Health Prediction API.

Requires streamlit>=1.52 (for st.html with unsafe_allow_javascript).
"""
import math
import random

import plotly.graph_objects as go
import requests
import streamlit as st

API_URL = "https://human-mental-health-score.onrender.com/predict"

PLATFORMS = ["Facebook", "LinkedIn", "Instagram", "Snapchat", "Twitter", "YouTube",
             "TikTok", "LINE", "KakaoTalk", "VKontakte", "WhatsApp", "WeChat"]

COUNTRIES = [
    "India",
    "USA",
    "Canada",
    "Australia",
    "UK",
    "Germany",
    "Mexico",
    "Turkey",
    "France",
    "Other"
]
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Inter:wght@400;500;600&display=swap');

.stApp {
  background:
    radial-gradient(1px 1px at 20px 30px, #ffffff99, transparent) 0 0/190px 170px,
    radial-gradient(1px 1px at 90px 120px, #c4b5fd80, transparent) 0 0/260px 230px,
    radial-gradient(ellipse at 50% -10%, #2b1d5c, transparent 60%),
    #070a1c;
  color: #ece9ff;
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1150px; padding-top: 3rem; position: relative; z-index: 1; }
html, body, p, label, input, button { font-family: 'Inter', sans-serif; }

.hero { text-align: center; margin-bottom: 2rem; }
.hero .brand { color: #b9a7ff; font-weight: 600; letter-spacing: .28em; font-size: .8rem; }
.hero h1 { font-family: 'Fraunces', serif; font-size: clamp(2rem, 4.5vw, 3.2rem); color: #fff; }
.hero p { color: #b7b3d6; max-width: 620px; margin: 0 auto; }

/* Glass cards */
.st-key-about, .st-key-rhythm, .st-key-digital, .st-key-result {
  background: rgba(30, 27, 70, .55);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(167, 139, 250, .25) !important;
  border-radius: 18px;
  padding: 1.4rem;
  transition: border-color .25s, box-shadow .25s;
}
.st-key-about:hover, .st-key-rhythm:hover, .st-key-digital:hover, .st-key-result:hover {
  border-color: rgba(167, 139, 250, .65) !important;
  box-shadow: 0 10px 35px rgba(124, 58, 237, .22);
}
h3 { font-family: 'Fraunces', serif !important; color: #d8ccff !important; }

.stFormSubmitButton, .stFormSubmitButton button { width: 100%; }
.stFormSubmitButton button {
  background: linear-gradient(90deg, #6d28d9, #9d6cff) !important;
  border: 0 !important; border-radius: 14px; padding: .85rem; color: #fff !important;
  transition: transform .2s, box-shadow .2s;
}
.stFormSubmitButton button:hover { transform: translateY(-2px); box-shadow: 0 8px 28px #7c3aed99; }

.empty { text-align: center; padding: 2.5rem .5rem; color: #b7b3d6; }
.empty .q {
  width: 90px; height: 90px; margin: 0 auto 1.2rem; border-radius: 50%;
  display: grid; place-items: center; font-size: 2.6rem; color: #c4b5fd;
  border: 2px dashed #8b5cf6; background: #8b5cf61f;
}

/* Keeps the result card clear of Streamlit's top bar after auto-scroll */
.st-key-result { scroll-margin-top: 4.5rem; }

/* Snowfall: behind the content and never catches clicks */
.snow { position: fixed; inset: 0; overflow: hidden; pointer-events: none; z-index: -1; }
.snow i { position: absolute; top: -12px; border-radius: 50%; animation: fall linear infinite; }
@keyframes fall {
  0%   { transform: translate3d(0, 0, 0); }
  50%  { transform: translate3d(var(--drift), 52vh, 0); }
  100% { transform: translate3d(0, 105vh, 0); }
}
@media (prefers-reduced-motion: reduce) { .snow { display: none; } }
</style>
"""


# ---------- UI components ----------
def snowfall(count: int = 70) -> str:
    """Build the snow HTML. The fixed seed gives identical HTML on every rerun,
    so the browser keeps the animation running instead of restarting it."""
    rng = random.Random(7)
    flakes = []
    for _ in range(count):
        size = rng.uniform(2, 6)
        duration = rng.uniform(9, 22)
        flakes.append(
            f'<i style="left:{rng.uniform(0, 100):.1f}%;width:{size:.1f}px;height:{size:.1f}px;'
            f'background:{rng.choice(["#ffffff", "#d8ccff"])};opacity:{rng.uniform(.3, .75):.2f};'
            f'--drift:{rng.choice([0, -35, 25, 45])}px;animation-duration:{duration:.1f}s;'
            f'animation-delay:-{rng.uniform(0, duration):.1f}s"></i>'
        )
    return f'<div class="snow">{"".join(flakes)}</div>'


def header():
    st.markdown(
        '<div class="hero"><div class="brand">STUDENT WELLBEING LAB</div>'
        "<h1>How's your digital rhythm treating you?</h1>"
        "<p>Answer a few questions about your habits, sleep, and screen time. Our machine "
        "learning model will estimate your Mental Health Score from 0–10.</p></div>",
        unsafe_allow_html=True,
    )


def input_form():
    """Draw the form. Returns (submitted, payload)."""

    with st.form("student_form", border=False):

        with st.container(border=True, key="about"):
            st.subheader("About you")

            left, right = st.columns(2)

            age = left.number_input(
                "Age",
                min_value=10,
                max_value=100,
                value=21
            )

            gender = right.selectbox(
                "Gender",
                ["Male", "Female"]
            )

            country = left.selectbox(
                "Country",
                options=COUNTRIES,
                index=0
            )

            level = right.selectbox(
                "Academic Level",
                ["Undergraduate", "Graduate", "High School"]
            )

        with st.container(border=True, key="rhythm"):
            st.subheader("Daily rhythm")

            sleep = st.slider(
                "Sleep Hours Per Night", 0.0, 24.0, 7.0, 0.5
            )

            study = st.slider(
                "Study Hours", 0.0, 24.0, 4.0, 0.5
            )

            activity = st.slider(
                "Physical Activity Hours", 0.0, 24.0, 2.0, 0.5
            )

            stress = st.selectbox(
                "Stress Level",
                ["Low", "Medium", "High", "Very High"],
                index=1
            )

        with st.container(border=True, key="digital"):
            st.subheader("Digital habits")

            left, right = st.columns(2)

            platform = left.selectbox(
                "Most Used Platform",
                PLATFORMS,
                index=2
            )

            purpose = right.selectbox(
                "Purpose of Use",
                ["Networking", "Education", "Entertainment", "News"],
                index=2
            )

            usage = st.slider(
                "Average Daily Usage Hours",
                0.0, 24.0, 4.0, 0.5
            )

            unlocks = st.number_input(
                "Daily Unlocks",
                min_value=0,
                value=100,
                step=5
            )

        submitted = st.form_submit_button(
            "Predict My Mental Health Score",
            type="primary"
        )

    payload = {
        "Age": int(age),
        "Gender": gender,
        "country": country,
        "Academic_Level": level,
        "Most_Used_Platform": platform,
        "Purpose_Of_Use": purpose,
        "Avg_Daily_Usage_Hours": float(usage),
        "Daily_Unlocks": int(unlocks),
        "Study_Hours": float(study),
        "Physical_Activity_Hours": float(activity),
        "Sleep_Hours_Per_Night": float(sleep),
        "Stress_Level": stress,
    }

    return submitted, payload


def score_gauge(score: float) -> go.Figure:
    filled = min(max(score, 0), 10)  # keeps the ring within 0-10
    fig = go.Figure(go.Pie(
        values=[filled, 10 - filled], hole=0.78, sort=False, direction="clockwise",
        marker=dict(colors=["#a78bfa", "rgba(167,139,250,0.15)"]),
        textinfo="none", hoverinfo="skip",
    ))
    fig.add_annotation(
        text=f"<b>{score:.2f}</b><br><span style='font-size:15px'>out of 10</span>",
        showarrow=False, font=dict(size=46, color="#ffffff"))
    fig.update_layout(showlegend=False, height=290, margin=dict(l=10, r=10, t=10, b=10),
                      paper_bgcolor="rgba(0,0,0,0)")
    return fig


def reveal_result(run_id: int):
    """Scroll to the result card and play the reveal animation.

    run_id changes on every successful prediction. That gives the keyframes a new
    name (so the animation replays) and new HTML (so the script runs again).
    """
    st.html(
        f"""
<style>
@keyframes reveal-{run_id} {{
  from {{ opacity: 0; transform: translateY(18px) scale(.94); }}
  to   {{ opacity: 1; transform: none; }}
}}
@keyframes glow-{run_id} {{
  35% {{ box-shadow: 0 0 45px rgba(167, 139, 250, .55); }}
}}
.st-key-result {{ animation: glow-{run_id} 1.6s ease-out .3s; }}
.st-key-result [data-testid="stPlotlyChart"] {{
  animation: reveal-{run_id} .8s cubic-bezier(.2, .8, .2, 1) .35s both;
}}
.st-key-result [data-testid="stCaptionContainer"] {{
  animation: reveal-{run_id} .6s ease-out .7s both;
}}
@media (prefers-reduced-motion: reduce) {{
  .st-key-result, .st-key-result * {{ animation: none !important; }}
}}
</style>
<script>
(() => {{
  const runId = {run_id};
  let tries = 0;
  const scrollWhenReady = () => {{
    const card = document.querySelector(".st-key-result");
    const chart = card && card.querySelector(".js-plotly-plot");
    // Wait for the gauge to be drawn (at most about 2 seconds)
    if (!chart && tries++ < 40) {{
      setTimeout(scrollWhenReady, 50);
      return;
    }}
    if (card) {{
      const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      card.scrollIntoView({{ behavior: calm ? "auto" : "smooth", block: "start" }});
    }}
  }};
  setTimeout(scrollWhenReady, 100);
}})();
</script>
""",
        unsafe_allow_javascript=True,
    )


# ---------- API communication ----------
def get_prediction(payload: dict) -> float:
    """Call FastAPI and return the score. Raises RuntimeError with a readable message."""
    try:
        response = requests.post(API_URL, json=payload, timeout=15)
        response.raise_for_status()
        score = float(response.json()["predicted_mental_health_score"])
    except requests.exceptions.ConnectionError:
        raise RuntimeError("Cannot reach the API. Start FastAPI with: uvicorn main:app --reload")
    except requests.exceptions.Timeout:
        raise RuntimeError("The API took too long to respond. Please try again.")
    except requests.exceptions.HTTPError:
        raise RuntimeError(f"API error {response.status_code}: {response.text[:300]}")
    except requests.exceptions.JSONDecodeError:
        raise RuntimeError("The API did not return valid JSON.")
    except requests.exceptions.RequestException as error:
        raise RuntimeError(f"Request failed: {error}")
    except (KeyError, TypeError, ValueError):
        raise RuntimeError("The API response has no numeric 'predicted_mental_health_score'.")
    if not math.isfinite(score):
        raise RuntimeError("The API returned a score that is not a finite number.")
    return score


# ---------- Page ----------
def main():
    st.set_page_config(page_title="Student Wellbeing Lab", page_icon="❄️", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(snowfall(), unsafe_allow_html=True)
    header()

    form_col, result_col = st.columns([1.7, 1], gap="large")

    with form_col:
        submitted, payload = input_form()
        status = st.empty()  # spinner and errors appear right under the button

    with result_col, st.container(border=True, key="result"):
        st.subheader("Your score")
        body = st.empty()  # emptied on each new prediction, so no old gauge stays

    new_result = False
    if submitted:
        st.session_state.pop("score", None)  # never show an outdated result
        if not payload["country"]:
            status.warning("Enter your country, then predict again.")
        else:
            try:
                with status, st.spinner("Reading your digital rhythm..."):
                    st.session_state["score"] = get_prediction(payload)
                st.session_state["run_id"] = st.session_state.get("run_id", 0) + 1
                new_result = True
            except RuntimeError as error:
                status.error(str(error))

    with body.container():
        if "score" in st.session_state:
            st.plotly_chart(score_gauge(st.session_state["score"]),
                            config={"displayModeBar": False})
            st.caption("Mental Health Score estimated by the model.")
            if new_result:  # only right after a successful click
                reveal_result(st.session_state["run_id"])
        else:
            st.markdown(
                '<div class="empty"><div class="q">?</div>'
                "Fill in the form and your predicted score will appear here.</div>",
                unsafe_allow_html=True,
            )


if __name__ == "__main__":
    main()