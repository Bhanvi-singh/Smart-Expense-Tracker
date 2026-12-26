
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

FILE = "expenses.csv"

# ---------------- LOAD EXPENSE DATA ----------------

def load_data():
    if os.path.exists(FILE) and os.path.getsize(FILE) > 0:
        return pd.read_csv(FILE)

    return pd.DataFrame(
        columns=["Date", "Category", "Amount", "Description"]
    )


def save_data(data):
    data.to_csv(FILE, index=False)


df = load_data()

# ---------------- APP TITLE ----------------

st.title("💰 Smart Expense Tracker")
st.write("Track your daily expenses and manage your money smartly.")

st.divider()

# ---------------- ADD EXPENSE ----------------

st.header("➕ Add New Expense")

with st.form("expense_form", clear_on_submit=True):

    col1, col2 = st.columns(2)

    with col1:
        date = st.date_input("Expense Date")

        category = st.selectbox(
            "Select Category",
            ["Food", "Travel", "Shopping", "Education", "Bills", "Entertainment", "Other"]
        )

    with col2:
        amount = st.number_input(
            "Amount (₹)",
            min_value=1.0,
            step=10.0
        )

        description = st.text_input("Description")

    submitted = st.form_submit_button("Add Expense")

    if submitted:

        new_expense = pd.DataFrame([{
            "Date": str(date),
            "Category": category,
            "Amount": amount,
            "Description": description
        }])

        df = pd.concat([df, new_expense], ignore_index=True)

        save_data(df)

        st.success("Expense added successfully! 🎉")
        st.rerun()

st.divider()

# ---------------- EXPENSE DASHBOARD ----------------

st.header("📊 Expense Dashboard")

if not df.empty:

    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    df = df.dropna(subset=["Date", "Amount"])

    # Monthly Filter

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

    # Summary Cards

    total_expense = filtered_df["Amount"].sum()
    total_transactions = len(filtered_df)
    average_expense = (
        total_expense / total_transactions
        if total_transactions > 0 else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("💸 Total Expenses", f"₹{total_expense:,.2f}")
    col2.metric("🧾 Transactions", total_transactions)
    col3.metric("📈 Average Expense", f"₹{average_expense:,.2f}")

    st.divider()

    # Category Chart

    st.subheader("📊 Category-wise Expenses")

    category_data = filtered_df.groupby("Category")["Amount"].sum()

    if not category_data.empty:

        fig, ax = plt.subplots(figsize=(9, 4))

        category_data.plot(
            kind="bar",
            ax=ax
        )

        ax.set_xlabel("Category")
        ax.set_ylabel("Amount (₹)")
        ax.set_title("Monthly Expense Analysis")

        plt.xticks(rotation=30)
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

    # Expense History

    st.subheader("📋 Expense History")

    display_df = filtered_df.copy()
    display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")

    st.dataframe(
    display_df,
    width="stretch",
    hide_index=True
   )

    # Delete Expense

    st.subheader("🗑️ Delete an Expense")

    if not filtered_df.empty:

        delete_index = st.selectbox(
            "Select expense to delete",
            filtered_df.index,
            format_func=lambda i: (
                f"{filtered_df.loc[i, 'Date'].strftime('%Y-%m-%d')} | "
                f"{filtered_df.loc[i, 'Category']} | "
                f"₹{filtered_df.loc[i, 'Amount']}"
            )
        )

        if st.button("Delete Selected Expense"):

            df = df.drop(delete_index).reset_index(drop=True)

            save_data(df)

            st.success("Expense deleted successfully!")
            st.rerun()

else:

    st.info("No expenses available. Add your first expense above! 😊")

# ---------------- FOOTER ----------------

st.divider()

st.caption("Smart Expense Tracker | Built with Python, Streamlit & Pandas 💙")
