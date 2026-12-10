
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# استيراد ملفات الخوارزميات بتاعة إمامة وحياة
from decision_matrix import solve_decision_matrix
from decision_analysis import solve_decision_analysis

# إعدادات الصفحة
st.set_page_config(
    page_title="DSS Project",
    page_icon="🧭",
    layout="wide"
)

# ==============================================================================
# CSS: ترتيب السكاشن والألوان
# ==============================================================================

st.html("""
<style>

/* ترتيب السكاشن في اللابتوب */
.st-key-top_sections > div[data-testid="stVerticalBlock"] {
    display: grid !important;
    grid-template-columns: 1fr 1.15fr !important;
    grid-template-areas:
        "section_a section_b"
        "section_c section_b";
    gap: 1rem !important;
    align-items: start !important;
}

/* تحديد مكان كل سكشن */
.st-key-section_a {
    grid-area: section_a;
}

.st-key-section_b {
    grid-area: section_b;
}

.st-key-section_c {
    grid-area: section_c;
}

/* ألوان السكاشن */
.st-key-section_a,
.st-key-section_b,
.st-key-section_c,
.st-key-section_d {
    background-color: #D5E3F2 !important;
    border: 1px solid #B8CBE0 !important;
    border-radius: 16px !important;
    padding: 16px !important;
}

/* لون العناوين */
.st-key-section_a h2,
.st-key-section_b h2,
.st-key-section_c h2,
.st-key-section_d h2,
.st-key-section_a h3,
.st-key-section_b h3,
.st-key-section_c h3,
.st-key-section_d h3 {
    color: #354D6D !important;
}

/* ترتيب السكاشن في التلفون */
@media screen and (max-width: 640px) {

    .st-key-top_sections > div[data-testid="stVerticalBlock"] {
        display: flex !important;
        flex-direction: column !important;
    }

    .st-key-section_a {
        order: 1 !important;
    }

    .st-key-section_b {
        order: 2 !important;
    }

    .st-key-section_c {
        order: 3 !important;
    }
}

</style>
""")


# ==============================================================================
# دالة مساعدة لتوسيط الكلام والأرقام في جداول Streamlit
# ==============================================================================

def get_centered_config(df: pd.DataFrame, format_dict: dict = None):
    cfg = {}

    for col in df.columns:
        if format_dict and col in format_dict:
            cfg[col] = st.column_config.NumberColumn(
                alignment="center",
                format=format_dict[col]
            )
        else:
            cfg[col] = st.column_config.Column(alignment="center")

    return cfg


# ==============================================================================
# ترويسة الصفحة
# ==============================================================================

st.title("🧭 Decision Support System")
st.caption(
    "Complete steps A to C and click Calculate to generate rankings, charts, and recommendations."
)


# ==============================================================================
# السكاشن A + B + C
# ==============================================================================

with st.container(key="top_sections"):

    # --------------------------------------------------------------------------
    # A. Problem Definition
    # --------------------------------------------------------------------------

    with st.container(border=True, key="section_a"):

        st.subheader("A. Problem Definition")

        col_a1, col_a2, col_a3 = st.columns([1.4, 2, 0.9])

        with col_a1:
            company_name = st.text_input(
                "Company Name",
                value="Nile Textiles Manufacturing"
            )

        with col_a2:
            problem_desc = st.text_input(
                "Problem to Solve",
                value="2027 Cotton Yarn Supplier Selection (60 tons)"
            )

        with col_a3:
            num_alternatives = st.number_input(
                "Alternatives",
                min_value=2,
                max_value=8,
                value=4,
                step=1
            )

        st.markdown("**Alternative Names:**")

        default_names = [
            "S1: Nile Delta Yarns",
            "S2: Alexandria Spinning",
            "S3: Delta Cotton Traders",
            "S4: Cairo Fibers"
        ]

        alt_cols = st.columns(int(num_alternatives))
        alternatives = []

        for i in range(int(num_alternatives)):

            default_val = (
                default_names[i]
                if i < len(default_names)
                else f"Option {i+1}"
            )

            with alt_cols[i]:
                name = st.text_input(
                    f"#{i+1}",
                    value=default_val,
                    key=f"alt_{i}"
                )

                alternatives.append(name)


    # --------------------------------------------------------------------------
    # B. Data Input
    # --------------------------------------------------------------------------

    with st.container(border=True, key="section_b"):

        st.subheader("B. Data Input")

        default_scores = [
            [1, 5, 5, 2, 1],
            [4, 1, 2, 3, 3],
            [3, 4, 1, 4, 2],
            [5, 3, 1, 4, 4]
        ]

        default_payoffs = [
            [200.0, 110.0, -20.0],
            [150.0, 130.0, 110.0],
            [180.0, 120.0, 40.0],
            [190.0, 150.0, 90.0]
        ]

        dm_rows, da_rows = [], []

        for i, alt in enumerate(alternatives):

            s = (
                default_scores[i]
                if i < len(default_scores)
                else [3, 3, 3, 3, 3]
            )

            p = (
                default_payoffs[i]
                if i < len(default_payoffs)
                else [100.0, 80.0, 50.0]
            )

            dm_rows.append([alt] + s)
            da_rows.append([alt] + p)

        dm_df_init = pd.DataFrame(
            dm_rows,
            columns=[
                "Alternative",
                "Quality",
                "Cost",
                "Payment",
                "Reliability",
                "Location"
            ]
        )

        da_df_init = pd.DataFrame(
            da_rows,
            columns=[
                "Alternative",
                "High",
                "Moderate",
                "Low"
            ]
        )

        tab_in1, tab_in2 = st.tabs([
            "1️⃣ Decision Matrix Inputs",
            "2️⃣ Decision Analysis Inputs"
        ])

        with tab_in1:

            st.caption(
                "Edit supplier scores (1 = Worst, 5 = Best) and criteria weights:"
            )

            edited_dm_df = st.data_editor(
                dm_df_init,
                use_container_width=True,
                hide_index=True,
                column_config=get_centered_config(dm_df_init),
                key="dm_table"
            )

            w_cols = st.columns(5)

            w_quality = w_cols[0].number_input(
                "Quality Wt",
                min_value=0.0,
                value=5.0,
                step=1.0
            )

            w_cost = w_cols[1].number_input(
                "Cost Wt",
                min_value=0.0,
                value=4.0,
                step=1.0
            )

            w_payment = w_cols[2].number_input(
                "Payment Wt",
                min_value=0.0,
                value=3.0,
                step=1.0
            )

            w_reliability = w_cols[3].number_input(
                "Reliability Wt",
                min_value=0.0,
                value=2.0,
                step=1.0
            )

            w_location = w_cols[4].number_input(
                "Location Wt",
                min_value=0.0,
                value=1.0,
                step=1.0
            )

            weights = [
                w_quality,
                w_cost,
                w_payment,
                w_reliability,
                w_location
            ]

        with tab_in2:

            st.caption(
                "Edit expected profits (Thousand EGP), probabilities, and Hurwicz alpha:"
            )

            edited_da_df = st.data_editor(
                da_df_init,
                use_container_width=True,
                hide_index=True,
                column_config=get_centered_config(da_df_init),
                key="da_table"
            )

            p_cols = st.columns(4)

            p_high = p_cols[0].number_input(
                "High (p1)",
                min_value=0.0,
                max_value=1.0,
                value=0.50,
                step=0.05
            )

            p_mod = p_cols[1].number_input(
                "Mod (p2)",
                min_value=0.0,
                max_value=1.0,
                value=0.30,
                step=0.05
            )

            p_low = p_cols[2].number_input(
                "Low (p3)",
                min_value=0.0,
                max_value=1.0,
                value=0.20,
                step=0.05
            )

            alpha = p_cols[3].number_input(
                "Alpha (α)",
                min_value=0.0,
                max_value=1.0,
                value=0.60,
                step=0.05
            )

            probs = [p_high, p_mod, p_low]

            if round(sum(probs), 2) != 1.0:
                st.error(
                    f"⚠️ Probabilities sum to {sum(probs):.2f}. Must equal 1.00!"
                )


    # --------------------------------------------------------------------------
    # C. Apply Decision Techniques
    # --------------------------------------------------------------------------

    with st.container(border=True, key="section_c"):

        st.subheader("C. Apply Decision Techniques")

        col_c1, col_c2 = st.columns([2.2, 1])

        with col_c1:

            selected_techniques = st.multiselect(
                "Choose Techniques:",
                options=[
                    "Decision Matrix",
                    "Decision Analysis"
                ],
                default=[
                    "Decision Matrix",
                    "Decision Analysis"
                ],
                label_visibility="collapsed"
            )

        with col_c2:

            calculate_clicked = st.button(
                "🚀 Calculate",
                type="primary",
                use_container_width=True
            )


# ==============================================================================
# التحكم في زر Calculate
# النتائج لا تظهر ولا تتحدث إلا عند الضغط على الزر
# ==============================================================================

if "calculated" not in st.session_state:
    st.session_state.calculated = False


if calculate_clicked:

    st.session_state.calculated = True

    st.session_state.saved_data = {
        "company_name": company_name,
        "techniques": list(selected_techniques),
        "dm_df": edited_dm_df.copy(),
        "weights": list(weights),
        "da_df": edited_da_df.copy(),
        "probs": list(probs),
        "alpha": alpha
    }


# ==============================================================================
# D. Results & Recommendation
# ==============================================================================

with st.container(border=True, key="section_d"):

    if not st.session_state.calculated:

        st.subheader("D. Results & Recommendation")

        st.info(
            "👆 Enter your data in sections A & B, select your techniques in section C, then click **Calculate** to view the results."
        )

    else:

        data = st.session_state.saved_data

        st.subheader(
            f"D. Results & Recommendation — {data['company_name']}"
        )

        my_palette = [
            "#526D91",
            "#83A58C",
            "#C58D9B",
            "#A58BB9",
            "#D99D7D",
            "#C6AC69"
        ]

        if not data["techniques"]:

            st.warning(
                "Select at least one technique in Section C and click Calculate."
            )

        elif (
            "Decision Analysis" in data["techniques"]
            and round(sum(data["probs"]), 2) != 1.0
        ):

            st.error(
                "Fix probabilities in Section B (must sum to 1.00) then click Calculate."
            )

        else:

            dm_winner, emv_winner = None, None

            # ------------------------------------------------------------------
            # 1. Decision Matrix
            # ------------------------------------------------------------------

            if "Decision Matrix" in data["techniques"]:

                st.markdown("#### 1️⃣ Decision Matrix")

                dm_res = solve_decision_matrix(
                    data["dm_df"],
                    data["weights"]
                )

                dm_winner = dm_res.iloc[0]['Alternative']
                dm_top_score = dm_res.iloc[0]['Total_Score']

                max_possible = sum(data["weights"]) * 5

                dm_display = dm_res[
                    ['Rank', 'Alternative', 'Total_Score']
                ]

                c1, c2 = st.columns([1.1, 1.3], gap="large")

                with c1:

                    st.dataframe(
                        dm_display,
                        use_container_width=True,
                        hide_index=True,
                        column_config=get_centered_config(
                            dm_display,
                            {
                                'Rank': '%d',
                                'Total_Score': '%.0f'
                            }
                        )
                    )

                    st.success(
                        f"🏆 **Winner:** {dm_winner} ({dm_top_score:.0f}/{max_possible:.0f})"
                    )

                with c2:

                    fig_dm = px.bar(
                        dm_res,
                        x='Alternative',
                        y='Total_Score',
                        color='Alternative',
                        text='Total_Score',
                        color_discrete_sequence=my_palette
                    )

                    fig_dm.update_layout(
                        showlegend=False,
                        height=250,
                        margin=dict(
                            l=10,
                            r=10,
                            t=10,
                            b=10
                        ),
                        xaxis_title="",
                        yaxis_title="Score",
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)"
                    )

                    st.plotly_chart(
                        fig_dm,
                        use_container_width=True
                    )


            # ------------------------------------------------------------------
            # 2. Decision Analysis
            # ------------------------------------------------------------------

            if "Decision Analysis" in data["techniques"]:

                st.markdown(
                    "#### 2️⃣ Decision Analysis (Uncertainty & Risk)"
                )

                da_input_for_haya = data["da_df"].set_index("Alternative")

                da_summary_raw, _, da_winners = solve_decision_analysis(
                    da_input_for_haya,
                    data["probs"],
                    data["alpha"]
                )

                da_summary = da_summary_raw.reset_index()

                da_summary.rename(
                    columns={
                        f"Hurwicz (a={data['alpha']})":
                            f"Hurwicz (α={data['alpha']:.2f})",
                        "Max Regret": "Max_Regret"
                    },
                    inplace=True
                )

                emv_winner = da_winners['EMV']

                emv_top_val = da_summary.loc[
                    da_summary['Alternative'] == emv_winner,
                    'EMV'
                ].values[0]

                num_fmt = {
                    c: '%.1f'
                    for c in da_summary.columns
                    if c != 'Alternative'
                }

                c_da_left, c_da_right = st.columns(
                    [1.65, 1],
                    gap="medium"
                )

                with c_da_left:

                    st.dataframe(
                        da_summary,
                        use_container_width=True,
                        hide_index=True,
                        column_config=get_centered_config(
                            da_summary,
                            num_fmt
                        )
                    )

                with c_da_right:

                    winners_df = pd.DataFrame(
                        list(da_winners.items()),
                        columns=["Criterion", "Winner"]
                    )

                    st.dataframe(
                        winners_df,
                        use_container_width=True,
                        hide_index=True,
                        column_config=get_centered_config(winners_df)
                    )

                    st.success(
                        f"💰 **EMV Winner:** {emv_winner} ({emv_top_val:.1f}K)"
                    )


                # ------------------------------------------------------------------
                # الرسم والتفسير النهائي
                # ------------------------------------------------------------------

                if (
                    len(data["techniques"]) == 2
                    and dm_winner
                    and emv_winner
                ):

                    c_chart, c_exp = st.columns(
                        [1.65, 1],
                        gap="medium"
                    )

                else:

                    c_chart = st.container()
                    c_exp = None


                with c_chart:

                    hurwicz_col = f"Hurwicz (α={data['alpha']:.2f})"

                    melted = da_summary.melt(
                        id_vars='Alternative',
                        value_vars=[
                            'Maximax',
                            'Maximin',
                            hurwicz_col,
                            'Laplace',
                            'EMV'
                        ],
                        var_name='Rule',
                        value_name='Profit'
                    )

                    fig_da = px.bar(
                        melted,
                        x='Alternative',
                        y='Profit',
                        color='Rule',
                        barmode='group',
                        color_discrete_sequence=my_palette
                    )

                    fig_da.update_layout(
                        height=300,
                        margin=dict(
                            l=10,
                            r=10,
                            t=10,
                            b=10
                        ),
                        xaxis_title="",
                        yaxis_title="Profit (K)",
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)"
                    )

                    st.plotly_chart(
                        fig_da,
                        use_container_width=True
                    )


                if c_exp is not None:

                    with c_exp:

                        st.markdown(
                            "<div style='height: 38px;'></div>",
                            unsafe_allow_html=True
                        )

                        st.markdown("#### 💡 Decision Explanation")

                        if dm_winner == emv_winner:

                            st.info(
                                f"Both techniques recommend **{dm_winner}**, combining the highest weighted operational score with the strongest expected financial profit (**EMV**)."
                            )

                        else:

                            st.warning(
                                f"**Decision Matrix** selects **{dm_winner}** (best weighted criteria), while **EMV** selects **{emv_winner}** (highest expected profit)."
                            )
