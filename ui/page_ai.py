"""AI Assistant page (Part 7)."""

import streamlit as st

from modules.ai_advisor import AIAdvisor
from ui.components import empty_state, hero


def page_ai():
    analysis = st.session_state.farm_analysis

    hero(analysis)

    if not analysis:
        empty_state("Run an assessment first, then the assistant can explain it in plain language.")
    else:
        left, right = st.columns([1, 1.6])
        with left:
            with st.container(border=True):
                st.markdown("#### Assessment to explain")
                st.write(f"**Crop:** {analysis['crop'].name}")
                st.write(
                    f"**Location:** {analysis['location'].get('name', 'your location')}"
                )
                st.write(f"**Recommendations:** {len(analysis['recommendations'])}")
                label = (
                    "Regenerate explanation"
                    if st.session_state.ai_explanation
                    else "Explain my assessment"
                )
                if st.button(label, type="primary", width="stretch"):
                    with st.spinner("Preparing your explanation..."):
                        try:
                            st.session_state.ai_explanation = AIAdvisor().generate_explanation(
                                analysis["crop"],
                                analysis["weather"],
                                analysis["recommendations"],
                            )
                        except Exception as error:
                            st.error(f"The AI service didn't respond: {error}")
        with right:
            with st.container(border=True):
                st.markdown("#### Your explanation")
                if st.session_state.ai_explanation:
                    st.markdown(st.session_state.ai_explanation)
                    st.download_button(
                        "Download as text",
                        data=str(st.session_state.ai_explanation),
                        file_name="farm_advice.txt",
                    )
                else:
                    st.caption(
                        "Select “Explain my assessment” and the advice will appear here."
                    )

    st.caption(
        "AI-generated advice is for guidance. Confirm important planting decisions "
        "with local agricultural experts."
    )
