
import sqlite3
from datetime import date, timedelta

import pandas as pd
import streamlit as st

with st.sidebar:
    st.markdown(
        """
        <div class="spendly-brand">💳 Spendly</div>
        <div class="spendly-caption">STUDENT EXPENSE TRACKER</div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

DB_NAME = "expenses.db"

CATEGORIES = [
    "Food", "Transport", "Education", "Shopping",
    "Entertainment", "Bills", "Health", "Other"
]


def get_connection():
    return sqlite3.connect(DB_NAME)


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                description TEXT,
                expense_date TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                month TEXT PRIMARY KEY,
                amount REAL NOT NULL
            )
        """)


def load_expenses():
    with get_connection() as conn:
        df = pd.read_sql_query("""
            SELECT id, amount, category, description,
                   expense_date AS date
            FROM expenses
            ORDER BY expense_date DESC, id DESC
        """, conn)

    if not df.empty:
        df["amount"] = pd.to_numeric(
            df["amount"], errors="coerce"
        ).fillna(0)
        df["date"] = pd.to_datetime(
            df["date"], errors="coerce"
        )
        df = df.dropna(subset=["date"])

    return df


def get_budget(month):
    with get_connection() as conn:
        result = conn.execute(
            "SELECT amount FROM budgets WHERE month = ?",
            (month,)
        ).fetchone()

    return float(result[0]) if result else 0.0


def save_budget(month, amount):
    # Insert only: an existing month's budget must never be overwritten.
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO budgets (month, amount) VALUES (?, ?)",
            (month, amount)
        )


def money(amount):
    return f"₹{float(amount):,.0f}"


def month_label(month):
    return date.fromisoformat(
        month + "-01"
    ).strftime("%B %Y")


initialize_database()

today = date.today()
current_month = today.strftime("%Y-%m")
df = load_expenses()

if not df.empty:
    df["month_key"] = df["date"].dt.strftime("%Y-%m")
else:
    df["month_key"] = pd.Series(dtype="object")

current_df = df[df["month_key"] == current_month].copy()
current_spending = float(current_df["amount"].sum())
current_budget = get_budget(current_month)

previous_month_date = (
    date(today.year, today.month, 1) - timedelta(days=1)
)
previous_month = previous_month_date.strftime("%Y-%m")
previous_df = df[df["month_key"] == previous_month]
previous_spending = float(previous_df["amount"].sum())


if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

theme_label = (
    "Light mode"
    if st.session_state.dark_mode
    else "Dark mode"
)

dark_mode = st.sidebar.toggle(
    theme_label,
    key="dark_mode"
)

if dark_mode:
    app_bg = "#0b1120"
    sidebar_bg = "#111827"
    text_color = "#e5e7eb"
    heading_color = "#f8fafc"
    card_bg = "#172033"
    border_color = "#29364b"
    muted_color = "#94a3b8"
    input_bg = "#1f2937"
    accent_color = "#60a5fa"
    hero_bg = "linear-gradient(120deg, #172554, #111827)"
    hero_text = "#bfdbfe"
else:
    app_bg = "#f8fafc"
    sidebar_bg = "#ffffff"
    text_color = "#1f2937"
    heading_color = "#111827"
    card_bg = "#ffffff"
    border_color = "#dbe3ef"
    muted_color = "#64748b"
    input_bg = "#ffffff"
    accent_color = "#2563eb"
    hero_bg = "linear-gradient(120deg, #dbeafe, #ffffff)"
    hero_text = "#334155"

st.markdown(
    f"""
    <style>
    :root {{ color-scheme: {'dark' if dark_mode else 'light'}; }}
    .stApp {{ background: {app_bg}; color: {text_color}; }}
    [data-testid="stSidebar"] {{
        background: {sidebar_bg};
        border-right: 1px solid {border_color};
    }}
    [data-testid="stHeader"] {{ background: {app_bg}; }}
    .block-container {{ padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1440px; }}
    h1, h2, h3, h4 {{ color: {heading_color} !important; letter-spacing: -0.025em; }}
    h1 {{ font-weight: 750 !important; }}
    p, label, [data-testid="stMarkdownContainer"] {{ color: {text_color}; }}
    .spendly-brand {{ font-size: 1.55rem; font-weight: 800; letter-spacing: -0.04em; color: {heading_color}; padding-top: .4rem; }}
    .spendly-caption {{ font-size: .68rem; font-weight: 700; letter-spacing: .15em; color: {muted_color}; margin-top: .2rem; }}
    [data-testid="stMetric"] {{
        background: {card_bg};
        border: 1px solid {border_color};
        padding: 20px 20px 16px;
        border-radius: 18px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.06);
        min-height: 118px;
    }}
    [data-testid="stMetricLabel"] {{ font-size: .85rem; font-weight: 600; color: {muted_color}; }}
    [data-testid="stMetricValue"] {{ color: {accent_color}; font-weight: 750; }}
    [data-testid="stMetricDelta"] {{ font-size: .8rem; }}
    [data-testid="stCaptionContainer"] {{ color: {muted_color}; }}
    input, textarea, [data-baseweb="select"] > div,
    [data-baseweb="input"] > div {{
        background-color: {input_bg};
        color: {text_color};
        border-color: {border_color};
        border-radius: 10px;
    }}
    .stButton > button, .stFormSubmitButton > button {{
        background: {accent_color};
        color: #ffffff;
        border-radius: 11px;
        border: 1px solid {accent_color};
        padding: .55rem 1rem;
        font-weight: 650;
        transition: transform .15s ease, filter .15s ease;
    }}
    .stButton > button:hover, .stFormSubmitButton > button:hover {{
        filter: brightness(1.06);
        color: #ffffff;
        border-color: {accent_color};
        transform: translateY(-1px);
    }}
    [data-testid="stRadio"] label {{ padding: .25rem .15rem; font-weight: 550; }}
    [data-testid="stTabs"] [data-baseweb="tab-list"] {{ gap: .5rem; }}
    [data-testid="stTabs"] [data-baseweb="tab"] {{ border-radius: 10px 10px 0 0; padding: .65rem 1rem; }}
    .hero {{
        padding: 30px 32px;
        border-radius: 22px;
        border: 1px solid {border_color};
        background: {hero_bg};
        margin-bottom: 24px;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.08);
    }}
    .hero .eyebrow {{ color: {hero_text}; font-size: .75rem; text-transform: uppercase; letter-spacing: .16em; font-weight: 800; margin-bottom: .65rem; }}
    .hero h1 {{ color: {heading_color} !important; margin: 0 0 .35rem 0; font-size: clamp(1.8rem, 3vw, 2.65rem); }}
    .hero p {{ color: {hero_text} !important; font-size: 1rem; margin: .6rem 0 0 0; max-width: 680px; line-height: 1.6; }}
    [data-testid="stDataFrame"], [data-testid="stTable"] {{
        border: 1px solid {border_color};
        border-radius: 14px;
        overflow: hidden;
    }}
    [data-testid="stAlert"] {{ border-radius: 12px; border: 1px solid {border_color}; }}
    [data-testid="stForm"] {{ background: {card_bg}; border: 1px solid {border_color}; border-radius: 16px; padding: 1.1rem; }}
    [data-testid="stTabs"] [data-baseweb="tab-highlight"] {{ background: {accent_color}; }}
    [data-testid="stProgressBar"] > div > div {{ background: {accent_color}; }}
    [data-testid="stSelectbox"] label, [data-testid="stTextInput"] label,
    [data-testid="stNumberInput"] label, [data-testid="stDateInput"] label {{ font-weight: 650; }}
    div[data-testid="stVerticalBlock"] > div:has(> [data-testid="stMetric"]) {{ min-width: 0; }}
    .section-note {{ color: {muted_color}; font-size: .92rem; margin-top: -.45rem; margin-bottom: 1rem; }}
    .page-kicker {{ color: {accent_color}; text-transform: uppercase; letter-spacing: .14em; font-size: .72rem; font-weight: 800; margin-bottom: .25rem; }}
    hr {{ border-color: {border_color}; margin: 1.5rem 0; }}
    @media (max-width: 768px) {{
        .block-container {{ padding: 1rem 1rem 2rem; }}
        .hero {{ padding: 22px; border-radius: 16px; }}
        [data-testid="stMetric"] {{ padding: 14px; border-radius: 14px; }}
    }}
    </style>
    """,
    unsafe_allow_html=True
)

with st.sidebar:
    st.markdown("### Your money, in focus")
    st.caption("A simple view of your spending.")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        ["Overview", "Manage Expense", "Budget", "Expense History"],
        key="main_navigation"
    )

    st.divider()
    st.caption("Python · Streamlit · SQLite")
    st.caption(today.strftime("%d %B %Y"))


# OVERVIEW
if page == "Overview":
    st.markdown(f"""
    <div class="hero">
        <div class="eyebrow">Your personal finance space</div>
        <h1>Hi Sisir 👋</h1>
        <p>Stay on top of your spending, keep your budget in view, and build better money habits throughout {today.strftime("%B %Y")}.</p>
    </div>
    """, unsafe_allow_html=True)

    total = float(df["amount"].sum()) if not df.empty else 0
    transactions = len(df)
    highest = float(df["amount"].max()) if not df.empty else 0

    if not df.empty:
        first_date = df["date"].min().date()
        days = max((today - first_date).days + 1, 1)
        daily_average = total / days
    else:
        daily_average = 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Spending", money(total))
    c2.metric("This Month", money(current_spending))
    c3.metric("Transactions", transactions)
    c4.metric("Daily Average", money(daily_average))

    st.divider()
    st.subheader("Monthly Budget")

    if current_budget > 0:
        remaining = current_budget - current_spending

        b1, b2, b3 = st.columns(3)
        b1.metric("Budget", money(current_budget))
        b2.metric("Spent", money(current_spending))
        b3.metric("Remaining", money(remaining))

        st.progress(min(current_spending / current_budget, 1.0))

        if current_spending > current_budget:
            st.error(
                f"Budget exceeded by "
                f"{money(current_spending - current_budget)}."
            )
        elif current_spending >= current_budget * 0.8:
            st.warning("You have used at least 80% of your budget.")
        else:
            st.success("You are within your budget.")
    else:
        st.info("Set a monthly budget in the Budgets section.")

    left, right = st.columns(2)

    with left:
        st.subheader("Monthly Spending Trend")
        if not df.empty:
            monthly = (
                df.groupby("month_key")["amount"]
                .sum().sort_index().tail(6)
            )
            monthly.index = [
                month_label(m) for m in monthly.index
            ]
            st.line_chart(monthly)
        else:
            st.info("Add expenses to see your spending trend.")

    with right:
        st.subheader("Spending by Category")
        if not current_df.empty:
            category_totals = (
                current_df.groupby("category")["amount"]
                .sum().sort_values(ascending=False)
            )
            st.bar_chart(category_totals)
        else:
            st.info("No expenses recorded this month.")

    st.divider()
    recent_left, recent_right = st.columns([1.25, 1])
    with recent_left:
        st.subheader("Recent transactions")
        if df.empty:
            st.info("Your latest expenses will appear here after you add one.")
        else:
            recent = df.head(5).copy()
            recent["date"] = recent["date"].dt.strftime("%d %b %Y")
            recent = recent.rename(columns={
                "date": "Date",
                "category": "Category",
                "description": "Description",
                "amount": "Amount (₹)"
            })
            st.dataframe(
                recent[["Date", "Category", "Description", "Amount (₹)"]],
                use_container_width=True,
                hide_index=True
            )
    with recent_right:
        st.subheader("Quick summary")
        if current_budget > 0:
            usage = current_spending / current_budget * 100
            st.metric("Budget used this month", f"{usage:.0f}%")
            st.progress(min(usage / 100, 1.0))
            st.caption(f"{money(max(current_budget - current_spending, 0))} left in your monthly budget" if current_spending <= current_budget else f"You are {money(current_spending - current_budget)} over budget")
        else:
            st.info("Set a monthly budget to see your budget usage here.")
        if not current_df.empty:
            st.metric("Expenses this month", len(current_df))
            st.caption(f"Average transaction: {money(current_spending / len(current_df))}")

    st.divider()
    st.subheader("Smart Spending Insights")

    if current_df.empty:
        st.info("Add expenses to see personalized insights.")
    else:
        totals = current_df.groupby("category")["amount"].sum()
        top_category = totals.idxmax()
        top_amount = float(totals.max())
        share = top_amount / current_spending * 100

        st.write(
            f"Your highest spending category is **{top_category}**: "
            f"{money(top_amount)} ({share:.1f}% of this month's spending)."
        )

        if previous_spending > 0:
            change = current_spending - previous_spending
            percentage = abs(change) / previous_spending * 100

            if change > 0:
                st.warning(
                    f"Spending is {percentage:.1f}% higher than "
                    f"{month_label(previous_month)}."
                )
            elif change < 0:
                st.success(
                    f"Spending is {percentage:.1f}% lower than "
                    f"{month_label(previous_month)}."
                )
            else:
                st.info("Spending matches the previous month.")

        if current_budget > 0:
            if current_spending > current_budget:
                st.warning("Review your expenses: you exceeded your budget.")
            elif current_spending >= current_budget * 0.8:
                st.warning("You are approaching your budget limit.")
            else:
                st.success(
                    "You are within budget. A planning estimate for a "
                    f"similar month is {money(current_spending * 1.1)}."
                )

    st.caption(f"Largest recorded expense: {money(highest)}")



# BUDGETS
elif page == "Budget":
    st.markdown('<div class="page-kicker">Plan with confidence</div>', unsafe_allow_html=True)
    st.title("Monthly budget")
    st.markdown('<div class="section-note">Choose a month, set a spending limit, and keep track of your progress.</div>', unsafe_allow_html=True)

    selected_date = st.date_input(
        "Budget month",
        value=date(today.year, today.month, 1),
        key="budget_month"
    )
    selected_month = selected_date.strftime("%Y-%m")
    saved_budget = get_budget(selected_month)
    month_df = df[df["month_key"] == selected_month]
    spending = float(month_df["amount"].sum())
    remaining = saved_budget - spending

    top1, top2, top3 = st.columns(3)
    top1.metric("Monthly limit", money(saved_budget) if saved_budget else "Not set")
    top2.metric("Spent so far", money(spending))
    top3.metric("Available", money(remaining) if saved_budget else "—")

    if saved_budget > 0:
        usage = spending / saved_budget
        st.markdown("#### Budget progress")
        st.progress(min(usage, 1.0))
        st.caption(f"{usage:.1%} of your monthly budget used")
        if spending > saved_budget:
            st.error(f"You are {money(spending - saved_budget)} over budget. Review recent transactions to find opportunities to save.")
        elif usage >= 0.8:
            st.warning(f"You have used {usage:.0%} of your budget. There is {money(remaining)} left for the rest of the month.")
        else:
            st.success(f"You're within budget, with {money(remaining)} remaining.")
        st.info("Budgets are locked after saving in this version, so you can review your limit without accidentally changing it.")
    else:
        st.info(f"No budget has been set for {month_label(selected_month)} yet.")
        st.markdown("#### Set your monthly limit")
        with st.form("budget_form", clear_on_submit=True):
            budget_text = st.text_input("Monthly budget (₹)", placeholder="e.g. 8000", help="Enter a positive amount. This budget cannot be edited after saving.")
            confirm_budget = st.checkbox("I have checked the month and amount. I understand this budget cannot be changed later.")
            submitted = st.form_submit_button("Save budget", use_container_width=True, disabled=not confirm_budget)
            if submitted:
                try:
                    budget = float(budget_text.strip())
                    if budget <= 0:
                        st.error("Budget must be greater than ₹0.")
                    else:
                        try:
                            save_budget(selected_month, budget)
                            st.success("Budget saved successfully.")
                            st.rerun()
                        except sqlite3.IntegrityError:
                            st.error("A budget already exists for this month and cannot be changed.")
                except ValueError:
                    st.error("Enter a valid amount, such as 5000 or 2500.50.")

    st.divider()
    st.subheader("Spending breakdown")
    if month_df.empty:
        st.caption("Your category breakdown will appear after you add expenses for this month.")
    else:
        category_totals = month_df.groupby("category")["amount"].sum().sort_values(ascending=False)
        breakdown_col, list_col = st.columns([1.1, 1])
        with breakdown_col:
            st.bar_chart(category_totals, use_container_width=True)
        with list_col:
            breakdown = category_totals.rename_axis("Category").reset_index(name="Amount (₹)")
            breakdown["Amount (₹)"] = breakdown["Amount (₹)"].map(money)
            st.dataframe(breakdown, use_container_width=True, hide_index=True)

# EXPENSE HISTORY
elif page == "Expense History":
    st.markdown('<div class="page-kicker">Every transaction, in one place</div>', unsafe_allow_html=True)
    st.title("Expense history")
    st.markdown('<div class="section-note">Filter, search, and export your spending records.</div>', unsafe_allow_html=True)

    if df.empty:
        st.info("No expenses recorded yet. Add your first transaction in Manage Expense.")
        if st.button("Go to Manage Expense", use_container_width=False):
            st.session_state.main_navigation = "Manage Expense"
            st.rerun()
    else:
        available_months = sorted(df["month_key"].dropna().unique().tolist(), reverse=True)
        controls1, controls2, controls3 = st.columns([1, 1, 1.3])
        with controls1:
            selected_month = st.selectbox(
                "Month", available_months,
                index=available_months.index(current_month) if current_month in available_months else 0,
                format_func=month_label,
                key="history_month_filter"
            )
        with controls2:
            category_options = ["All categories"] + sorted(df["category"].dropna().unique().tolist())
            selected_category = st.selectbox("Category", category_options, key="history_category_filter")
        with controls3:
            search_text = st.text_input("Search description", placeholder="e.g. lunch, bus, books", key="history_search")

        history = df[df["month_key"] == selected_month].copy()
        if selected_category != "All categories":
            history = history[history["category"] == selected_category]
        if search_text.strip():
            needle = search_text.strip()
            history = history[history["description"].fillna("").str.contains(needle, case=False, regex=False)]

        total_filtered = float(history["amount"].sum()) if not history.empty else 0.0
        m1, m2, m3 = st.columns(3)
        m1.metric("Filtered total", money(total_filtered))
        m2.metric("Transactions", len(history))
        m3.metric("Average transaction", money(total_filtered / len(history)) if not history.empty else money(0))

        if history.empty:
            st.info("No transactions match these filters. Try a different month, category, or search term.")
        else:
            display = history.copy()
            display["date"] = display["date"].dt.strftime("%d %b %Y")
            display = display.rename(columns={
                "id": "ID", "date": "Date", "category": "Category",
                "description": "Description", "amount": "Amount (₹)"
            })
            display = display[["ID", "Date", "Category", "Description", "Amount (₹)"]]
            st.dataframe(display, use_container_width=True, hide_index=True, column_config={
                "Amount (₹)": st.column_config.NumberColumn("Amount (₹)", format="₹%.2f")
            })
            csv_data = history[["id", "date", "category", "description", "amount"]].copy()
            csv_data["date"] = csv_data["date"].dt.strftime("%Y-%m-%d")
            st.download_button(
                "⬇️ Export filtered transactions (CSV)",
                data=csv_data.to_csv(index=False).encode("utf-8-sig"),
                file_name=f"spendly_expenses_{selected_month}.csv",
                mime="text/csv",
                use_container_width=True
            )

            st.divider()
            chart_col, details_col = st.columns([1.15, 1])
            with chart_col:
                st.subheader("Category breakdown")
                st.bar_chart(history.groupby("category")["amount"].sum().sort_values(ascending=False), use_container_width=True)
            with details_col:
                st.subheader("Largest transactions")
                largest = history.nlargest(5, "amount")[["date", "category", "description", "amount"]].copy()
                largest["date"] = largest["date"].dt.strftime("%d %b %Y")
                largest = largest.rename(columns={"date": "Date", "category": "Category", "description": "Description", "amount": "Amount (₹)"})
                st.dataframe(largest, use_container_width=True, hide_index=True)


# MANAGE EXPENSES
elif page == "Manage Expense":
    st.markdown('<div class="page-kicker">Keep your records up to date</div>', unsafe_allow_html=True)
    st.title("Manage expenses")
    st.markdown('<div class="section-note">Add a transaction, make corrections, or remove an expense you no longer need.</div>', unsafe_allow_html=True)

    add_tab, edit_tab, delete_tab = st.tabs([
        "➕ Add",
        "✏️ Edit",
        "🗑️ Delete"
    ])

    # ADD EXPENSE
    with add_tab:
        st.subheader("Add a new expense")
        st.caption("Record what you spent, where it belongs, and when it happened.")

        with st.form("manage_add_expense_form", clear_on_submit=True):
            amount_col, category_col = st.columns(2)
            with amount_col:
                amount_text = st.text_input(
                    "Amount (₹)",
                    placeholder="e.g. 250.00",
                    key="manage_new_expense_amount"
                )
            with category_col:
                category = st.selectbox(
                    "Category",
                    CATEGORIES,
                    key="manage_new_expense_category"
                )
            description = st.text_input(
                "Description",
                placeholder="e.g. Lunch at college",
                key="manage_new_expense_description"
            )
            expense_date = st.date_input(
                "Expense date",
                value=today,
                max_value=today,
                key="manage_new_expense_date"
            )
            submitted = st.form_submit_button(
                "Save Expense",
                use_container_width=True
            )

            if submitted:
                try:
                    amount_text = amount_text.strip()
                    if not amount_text:
                        st.error("Please enter an amount.")
                    else:
                        amount = float(amount_text)
                        if amount <= 0:
                            st.error("Amount must be greater than ₹0.")
                        else:
                            with get_connection() as conn:
                                conn.execute("""
                                    INSERT INTO expenses
                                    (amount, category, description, expense_date)
                                    VALUES (?, ?, ?, ?)
                                """, (
                                    amount,
                                    category,
                                    description.strip(),
                                    expense_date.isoformat()
                                ))
                            st.success("Expense saved successfully!")
                            st.rerun()
                except ValueError:
                    st.error("Please enter a valid number, such as 150 or 99.50.")

    # EDIT EXPENSE
    with edit_tab:
        st.subheader("Edit an Existing Expense")

        if df.empty:
            st.info("There are no expenses to edit yet. Add an expense first.")
        else:
            ids = df["id"].tolist()

            def expense_label(expense_id):
                selected_row = df[df["id"] == expense_id].iloc[0]
                return (
                    f"ID {expense_id} | "
                    f"{selected_row['date'].strftime('%Y-%m-%d')} | "
                    f"{selected_row['category']} | "
                    f"{money(selected_row['amount'])}"
                )

            edit_id = st.selectbox(
                "Select expense to edit",
                ids,
                format_func=expense_label,
                key="manage_edit_expense_id"
            )
            row = df[df["id"] == edit_id].iloc[0]

            edit_categories = list(CATEGORIES)
            if row["category"] not in edit_categories:
                edit_categories.append(row["category"])

            with st.form("manage_edit_expense_form"):
                edit_amount_text = st.text_input(
                    "Amount (₹)",
                    value=f"{float(row['amount']):.2f}",
                    key=f"manage_edit_amount_{edit_id}"
                )
                edit_category = st.selectbox(
                    "Category",
                    edit_categories,
                    index=edit_categories.index(row["category"]),
                    key=f"manage_edit_category_{edit_id}"
                )
                edit_description = st.text_input(
                    "Description",
                    value=str(row["description"] or ""),
                    key=f"manage_edit_description_{edit_id}"
                )
                edit_date = st.date_input(
                    "Date",
                    value=row["date"].date(),
                    key=f"manage_edit_date_{edit_id}"
                )
                update = st.form_submit_button(
                    "Save Changes",
                    use_container_width=True
                )

                if update:
                    try:
                        edit_amount_text = edit_amount_text.strip()
                        if not edit_amount_text:
                            st.error("Please enter an amount.")
                        else:
                            edit_amount = float(edit_amount_text)
                            if edit_amount <= 0:
                                st.error("Amount must be greater than ₹0.")
                            else:
                                with get_connection() as conn:
                                    conn.execute("""
                                        UPDATE expenses
                                        SET amount = ?, category = ?,
                                            description = ?, expense_date = ?
                                        WHERE id = ?
                                    """, (
                                        edit_amount,
                                        edit_category,
                                        edit_description.strip(),
                                        edit_date.isoformat(),
                                        int(edit_id)
                                    ))
                                st.success("Expense updated successfully!")
                                st.rerun()
                    except ValueError:
                        st.error("Please enter a valid number, such as 150 or 99.50.")

    # DELETE EXPENSE
    with delete_tab:
        st.subheader("Delete an Expense")

        if df.empty:
            st.info("There are no expenses to delete.")
        else:
            delete_ids = df["id"].tolist()
            delete_id = st.selectbox(
                "Select expense to delete",
                delete_ids,
                format_func=expense_label,
                key="manage_delete_expense_id"
            )

            st.warning(
                f"Selected: {expense_label(delete_id)}. "
                "This action cannot be undone."
            )
            confirm = st.checkbox(
                "I confirm that I want to delete this expense.",
                key=f"manage_confirm_delete_{delete_id}"
            )

            if st.button(
                "Delete Expense",
                disabled=not confirm,
                use_container_width=True,
                key="manage_delete_expense_button"
            ):
                with get_connection() as conn:
                    conn.execute(
                        "DELETE FROM expenses WHERE id = ?",
                        (int(delete_id),)
                    )
                st.success("Expense deleted successfully.")
                st.rerun()
