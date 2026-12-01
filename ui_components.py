"""Small UI parts used by the main page."""

from html import escape

import streamlit as st


def show_header():
    st.markdown("""
    <div class="lab-hero">
      <div class="lab-kicker">Human review / public data</div>
      <h1>LLM Quality Lab</h1>
      <p>Compare two real model responses. Save your choice and check the dataset label.</p>
      <div class="lab-tags">
        <span class="lab-tag">Human review</span>
        <span class="lab-tag">Public datasets</span>
        <span class="lab-tag">Python + Streamlit</span>
      </div>
    </div>
    """, unsafe_allow_html=True)


def show_section(number, title):
    st.markdown(
        f'<div class="lab-section">{escape(number)} / {escape(title)}</div>',
        unsafe_allow_html=True,
    )


def show_text_card(text, is_prompt=False):
    card_type = "lab-prompt" if is_prompt else "lab-answer"
    # Never render dataset text as active HTML.
    st.markdown(
        f'<div class="lab-card {card_type}"><div class="lab-text">'
        f'{escape(str(text), quote=True)}</div></div>',
        unsafe_allow_html=True,
    )


def show_response(letter, content):
    st.markdown(
        f'<div class="lab-answer-title"><span class="lab-letter">{escape(letter)}</span>'
        f'Response {escape(letter)}</div>',
        unsafe_allow_html=True,
    )
    show_text_card(content)


def show_footer():
    st.markdown(
        '<div class="lab-footer">Independent portfolio project by Daniel Silva. '
        'Uses public Hugging Face datasets. No private employer data.</div>',
        unsafe_allow_html=True,
    )
