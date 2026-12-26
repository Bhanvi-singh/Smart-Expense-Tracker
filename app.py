
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💜",
    layout="wide"
)

FILE = "expenses.csv"


# ---------------- CUSTOM CSS THEME ----------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #eef2ff 0%,
        #fce7f3 50%,
        #e0f2fe 100%
    );
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.main-title {
    font-size: 42px;
    font-weight: 850;
    color: #4f46e5;
    text-align: center;
    padding: 15px;
}

.subtitle {
    text-align: center;
    font-size: 17px;
    color: #64748b;
    margin-bottom: 25px;
}

h2, h3 {
    color: #5b21b6 !important;
    font-weight: 750 !important;
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #ffffff, #e0e7ff);
    padding: 22px;
    border-radius: 18px;
    border: 1px solid #c4b5fd;
    box-shadow: 0 5px 15px rgba(79, 70, 229, 0.12);
}

[data-testid="stMetricLabel"] {
    color: #6d28d9 !important;
    font-weight: 700;
}

[data-testid="stMetricValue"] {
    color: #4338ca !important;
    font-weight: 800;
}

[data-testid="stForm"] {
    background: rgba(255, 255, 255, 0.85);
    padding: 25px;
    border-radius: 20px;
    border: 1px solid #ddd6fe;
    box-shadow: 0 5px 15px rgba(139, 92, 246, 0.08);
}

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(90deg, #6366f1, #a855f7);
    color: white !important;
    border: none;
    border-radius: 12px;
    font-weight: 700;
    min-height: 42px;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: linear-gradient(90deg, #ec4899, #8b5cf6);
    border: none;
    color: white !important;
}

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div {
    border-radius: 10px;
    border-color: #c4b5fd;
}

[data-testid="stDataFrame"] {
    border: 1px solid #c4b5fd;
    border-radius: 15px;
    overflow: hidden;
}

hr {
    border-color: #c4b5fd;
}

.footer {
    text-align: center;
    color: #7c3aed;
    font-size: 14px;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- LOAD EXPENSE DATA ----------------

def load_data():

    if os.path.exists(FILE) and os.path.getsize(FILE) > 0:

        return pd.read_csv(FILE)

    return pd.DataFrame(
        columns=[
            "Date",
            "Category",
            "Amount",
            "Description"
        ]
    )


# ---------------- SAVE EXPENSE DATA ----------------

def save_data(data):

    data.to_csv(FILE, index=False)


df = load_data()


# ---------------- APP TITLE ----------------

st.markdown(
    '<div class="main-title">💜 Smart Expense Tracker</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">✨ Track your money • Manage your budget • Save smarter ✨</div>',
    unsafe_allow_html=True
)

st.divider()


# ---------------- ADD EXPENSE ----------------

st.header("➕ Add New Expense")

with st.form("expense_form", clear_on_submit=True):

    col1, col2 = st.columns(2)

    with col1:

        date = st.date_input("📅 Expense Date")

        category = st.selectbox(
            "🗂️ Select Category",
            [
                "Food",
                "Travel",
                "Shopping",
                "Education",
                "Bills",
                "Entertainment",
                "Other"
            ]
        )

    with col2:

        amount = st.number_input(
            "💰 Amount (₹)",
            min_value=1.0,
            step=10.0
        )

        description = st.text_input("📝 Description")

    submitted = st.form_submit_button(
        "💜 Add Expense",
        use_container_width=True
    )

    if submitted:

        new_expense = pd.DataFrame([{
            "Date": str(date),
            "Category": category,
            "Amount": amount,
            "Description": description if description.strip() else "-"
        }])

        df = pd.concat(
            [df, new_expense],
            ignore_index=True
        )

        save_data(df)

        st.success("Expense added successfully! 🎉")

        st.rerun()


st.divider()


# ---------------- EXPENSE DASHBOARD ----------------

st.header("📊 Your Expense Dashboard")

if not df.empty:

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    df["Amount"] = pd.to_numeric(
        df["Amount"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["Date", "Amount"]
    )

    if not df.empty:

        months = sorted(
            df["Date"].dt.strftime("%Y-%m").unique(),
            reverse=True
        )

        selected_month = st.selectbox(
            "📅 Select Month",
            months
        )

        filtered_df = df[
            df["Date"].dt.strftime("%Y-%m") == selected_month
        ].copy()


        # ---------------- SUMMARY CARDS ----------------

        total_expense = filtered_df["Amount"].sum()

        total_transactions = len(filtered_df)

        average_expense = (
            total_expense / total_transactions
            if total_transactions > 0
            else 0
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "💸 Total Expenses",
            f"₹{total_expense:,.2f}"
        )

        col2.metric(
            "🧾 Transactions",
            total_transactions
        )

        col3.metric(
            "📈 Average Expense",
            f"₹{average_expense:,.2f}"
        )


        st.divider()


        # ---------------- CATEGORY-WISE EXPENSE CHART ----------------

        st.subheader("📊 Expense Breakdown by Category")

        category_data = (
            filtered_df.groupby("Category")["Amount"]
            .sum()
            .sort_values(ascending=True)
        )

        if not category_data.empty:

            chart_colors = [
                "#A78BFA",
                "#F9A8D4",
                "#7DD3FC",
                "#FDBA74",
                "#86EFAC",
                "#C4B5FD",
                "#FDA4AF"
            ]

            fig, ax = plt.subplots(figsize=(11, 5))

            fig.patch.set_facecolor("#FFFFFF")
            ax.set_facecolor("#FFFFFF")

            bars = ax.barh(
                category_data.index,
                category_data.values,
                color=chart_colors[:len(category_data)],
                height=0.55,
                edgecolor="white",
                linewidth=2
            )

            ax.set_title(
                "Your Monthly Spending Analysis",
                fontsize=17,
                fontweight="bold",
                color="#5B21B6",
                pad=22
            )

            ax.set_xlabel(
                "Amount Spent (₹)",
                fontsize=11,
                color="#64748B",
                labelpad=12
            )

            ax.set_ylabel("")

            ax.bar_label(
                bars,
                labels=[
                    f"₹{value:,.0f}"
                    for value in category_data.values
                ],
                padding=8,
                fontsize=10,
                fontweight="bold",
                color="#6D28D9"
            )

            ax.grid(
                axis="x",
                linestyle="--",
                alpha=0.18,
                color="#A78BFA"
            )

            ax.set_axisbelow(True)

            for spine in ["top", "right", "left"]:
                ax.spines[spine].set_visible(False)

            ax.spines["bottom"].set_color("#DDD6FE")

            ax.tick_params(
                axis="both",
                length=0,
                labelsize=10,
                colors="#64748B"
            )

            ax.margins(x=0.20)

            plt.tight_layout()

            st.pyplot(
                fig,
                use_container_width=True
            )

            plt.close(fig)

        else:

            st.info(
                "💜 Add expenses to see your category-wise graph."
            )


        st.divider()


        # ---------------- EXPENSE HISTORY ----------------

        st.subheader("📋 Expense History")

        display_df = filtered_df.copy()

        display_df["Description"] = (
            display_df["Description"].fillna("-")
        )

        display_df["Date"] = (
            display_df["Date"].dt.strftime("%Y-%m-%d")
        )

        st.dataframe(
            display_df,
            width="stretch",
            hide_index=True
        )


        st.divider()


        # ---------------- DELETE EXPENSE ----------------

        st.subheader("🗑️ Manage Expenses")

        if not filtered_df.empty:

            delete_index = st.selectbox(
                "Select expense to delete",

                filtered_df.index,

                format_func=lambda i: (
                    f"{filtered_df.loc[i, 'Date'].strftime('%Y-%m-%d')} | "
                    f"{filtered_df.loc[i, 'Category']} | "
                    f"₹{filtered_df.loc[i, 'Amount']:,.2f}"
                )
            )

            if st.button(
                "🗑️ Delete Selected Expense",
                use_container_width=True
            ):

                df = df.drop(delete_index).reset_index(
                    drop=True
                )

                save_data(df)

                st.success(
                    "Expense deleted successfully!"
                )

                st.rerun()

    else:

        st.info(
            "No valid expenses available. Add your first expense! 😊"
        )

else:

    st.info(
        "No expenses available. Add your first expense above! 💜"
    )


# ---------------- FOOTER ----------------

st.divider()

st.markdown(
    '<div class="footer">💜 Smart Expense Tracker | Built with Python, Streamlit & Pandas | Made with ❤️ by Bhanvi</div>',
    unsafe_allow_html=True
)
