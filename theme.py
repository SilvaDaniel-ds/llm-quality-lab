"""A small style sheet for the Streamlit interface."""

import streamlit as st

CSS = """
<style>
  .block-container {max-width: 1280px; padding-top: 1.8rem; padding-bottom: 3.5rem;}
  [data-testid="stAppViewContainer"] {background: #f4f7fb;}
  [data-testid="stSidebar"] {background: #ffffff; border-right: 1px solid #e2e8f0;}
  [data-testid="stSidebar"] .stMarkdown p {line-height: 1.6;}
  .lab-hero {background: linear-gradient(120deg, #142641, #15506a);
      color: #fff; border-radius: 18px; padding: 28px 34px; margin: 0 0 22px;
      box-shadow: 0 12px 28px rgba(16, 40, 68, .10);}
  .lab-kicker {color: #a3e1e9; font-size: 12px; font-weight: 700;
      letter-spacing: 1.5px; text-transform: uppercase;}
  .lab-hero h1 {font-size: 32px; font-weight: 780; letter-spacing: -.7px;
      color: #fff; margin: 9px 0 8px;}
  .lab-hero p {font-size: 15px; color: #edf6fa; margin: 0; line-height: 1.5;}
  .lab-tags {margin-top: 15px; display: flex; gap: 8px; flex-wrap: wrap;}
  .lab-tag {border: 1px solid rgba(255,255,255,.3); border-radius: 20px;
      padding: 4px 10px; font-size: 12px; color: #eefbff;}
  .lab-section {font-size: 12px; color: #536b86; font-weight: 750;
      text-transform: uppercase; letter-spacing: 1.2px; margin: 20px 0 10px;}
  .lab-card {background: white; border: 1px solid #dce5ef; border-radius: 14px;
      padding: 20px 22px; box-shadow: 0 3px 12px rgba(20,45,75,.035);}
  .lab-prompt {min-height: 100px; max-height: 230px; overflow-y: auto;}
  .lab-answer {height: 330px; overflow-y: auto; border-top: 3px solid #6daabf;}
  .lab-text {font-size: 15px; line-height: 1.7; color: #1f2d41;
      white-space: pre-wrap; overflow-wrap: anywhere;}
  .lab-answer-title {font-size: 16px; color: #172c46; font-weight: 700; margin: 8px 0 12px;}
  .lab-letter {display: inline-block; background: #e4eef6; color: #18465e;
      border-radius: 8px; padding: 4px 11px; margin-right: 8px; font-weight: 800;}
  .lab-note {font-size: 12px; line-height: 1.6; color: #60758e; margin-top: 8px;}
  [data-testid="stForm"], [data-testid="stMetric"] {background: #fff;
      border: 1px solid #dce5ef; border-radius: 14px; padding: 16px 18px;}
  [data-testid="stMetricValue"] {color: #15354a;}
  div.stButton > button[kind="primary"], div.stFormSubmitButton > button[kind="primary"] {
      background-color: #126b79; border-color: #126b79; color: white;}
  div.stButton > button[kind="primary"]:hover,
  div.stFormSubmitButton > button[kind="primary"]:hover {
      background-color: #0f5360; border-color: #0f5360; color: white;}
  .lab-footer {margin-top: 30px; border-top: 1px solid #dce5ef; padding-top: 14px;
      font-size: 12px; color: #697c90;}
  @media (max-width: 760px) {
      .block-container {padding-top: 1rem;}
      .lab-hero {padding: 22px;}
      .lab-hero h1 {font-size: 27px;}
      .lab-answer {height: 270px;}
  }
</style>
"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)
