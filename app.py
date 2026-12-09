import streamlit as st
import pandas as pd
import joblib
import sqlite3
import hashlib

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="Customer Churn Prediction",
    page_icon="📊",
    layout="wide"
)

# -----------------------------
# Database
# -----------------------------
DATABASE_NAME = "users.db"


def initialize_database():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


initialize_database()



def hash_password(password):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        b"churn_app_salt",
        100000
    ).hex()


def create_user(name, email, password):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hash_password(password))
        )
        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def login_user(email, password):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT name FROM users WHERE email=? AND password=?",
        (email, hash_password(password))
    )

    user = cursor.fetchone()

    conn.close()

    return user


# -----------------------------
# Load ML Model
# -----------------------------
try:
    model = joblib.load("churn_model.pkl")
    model_loaded = True
except Exception:
    model_loaded = False


# -----------------------------
# Load Dataset
# -----------------------------
try:
    df = pd.read_csv("dataset.csv")
except Exception:
    df = pd.DataFrame()


# -----------------------------
# Session State
# -----------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_name" not in st.session_state:
    st.session_state.user_name = ""


# -----------------------------
# Custom CSS
# -----------------------------
st.markdown(
    """
    <style>

    .stApp {
        background: linear-gradient(
            135deg,
            #07111f 0%,
            #0b1830 50%,
            #17102d 100%
        );
        color: white;
    }

    .main-title {
        font-size: 44px;
        font-weight: 800;
        text-align: center;
        margin-bottom: 6px;
        color: #ffffff;
        letter-spacing: 0.5px;
    }

    .subtitle {
        text-align: center;
        color: #b8c7e6;
        font-size: 17px;
        margin-bottom: 30px;
    }

    .card {
        padding: 25px;
        border-radius: 18px;
        background: linear-gradient(
            145deg,
            rgba(255,255,255,0.10),
            rgba(255,255,255,0.04)
        );
        border: 1px solid rgba(120,170,255,0.20);
        margin-bottom: 20px;
        box-shadow: 0 8px 30px rgba(0,0,0,0.20);
    }

    .metric-card {
        padding: 24px;
        border-radius: 18px;
        background: linear-gradient(
            145deg,
            rgba(37,99,235,0.20),
            rgba(124,58,237,0.12)
        );
        text-align: center;
        border: 1px solid rgba(96,165,250,0.25);
        box-shadow: 0 8px 25px rgba(0,0,0,0.20);
    }

    .metric-title {
        color: #aebbd5;
        font-size: 14px;
        font-weight: 500;
    }

    .metric-value {
        font-size: 32px;
        font-weight: 800;
        margin-top: 6px;
        color: #ffffff;
    }

    .stButton > button {
        background: linear-gradient(
            90deg,
            #2563eb,
            #7c3aed
        );
        color: white;
        border: none;
        border-radius: 10px;
        padding: 10px 20px;
        font-weight: 700;
        transition: 0.3s;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(59,130,246,0.30);
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #081426,
            #10182f
        );
        border-right: 1px solid rgba(120,170,255,0.15);
    }

    .stTextInput input,
    .stNumberInput input,
    .stSelectbox div[data-baseweb="select"] {
        border-radius: 10px;
    }

    div[data-baseweb="tab-list"] {
        gap: 10px;
        justify-content: center;
    }

    button[data-baseweb="tab"] {
        font-size: 17px;
        font-weight: 700;
        padding: 12px 28px;
        border-radius: 10px;
    }

    div[data-baseweb="tab-highlight"] {
        background: linear-gradient(90deg, #2563eb, #7c3aed);
    }

    </style>
    """,
    unsafe_allow_html=True
)


# -----------------------------
# Advanced Authentication CSS
# -----------------------------
st.markdown(
    """
    <style>
    .auth-heading {
        text-align: center;
        font-size: 38px;
        font-weight: 800;
        color: #ffffff;
        margin-bottom: 8px;
    }

    .auth-subheading {
        text-align: center;
        font-size: 15px;
        color: #b9c8e8;
        margin-bottom: 28px;
    }

    .auth-label {
        color: #93c5fd;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-align: center;
        margin-bottom: 10px;
    }

    .auth-caption {
        color: #aab9d4;
        text-align: center;
        font-size: 13px;
    }

    div[data-testid="stTextInput"] input {
        background-color: rgba(255,255,255,0.06);
        color: #ffffff;
        border: 1px solid rgba(147,197,253,0.30);
        border-radius: 10px;
        min-height: 44px;
    }

    div[data-testid="stTextInput"] input:focus {
        border-color: #818cf8;
        box-shadow: 0 0 0 1px #818cf8;
    }

    div[data-testid="stTabs"] button[data-baseweb="tab"] {
        color: #dbeafe;
    }

    div[data-testid="stAlert"] {
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# =========================================================
# ADVANCED LOGIN / SIGN UP
# =========================================================

if not st.session_state.logged_in:

    st.write("")
    st.write("")

    left_space, center, right_space = st.columns([1, 1.35, 1])

    with center:

        st.markdown(
            '<div class="auth-label">CUSTOMER INTELLIGENCE PLATFORM</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="auth-heading">Churn<span style="color:#818cf8;">AI</span></div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="auth-subheading">'
            'Predict customer behavior. Improve retention. '
            'Make smarter decisions.'
            '</div>',
            unsafe_allow_html=True
        )

        tab1, tab2 = st.tabs([
            "🔐 Login",
            "✨ Create Account"
        ])

        with tab1:
            st.write("")
            st.subheader("Welcome back 👋")
            st.caption("Sign in to access your customer analytics dashboard.")

            login_email = st.text_input(
                "Email address",
                placeholder="you@example.com",
                key="login_email"
            )

            show_login_password = st.checkbox(
                "Show password",
                key="show_login_password"
            )

            login_password = st.text_input(
                "Password",
                type="default" if show_login_password else "password",
                placeholder="Enter your password",
                key="login_password"
            )

            if st.button("Sign In →", key="login_button", use_container_width=True):
                if not login_email.strip() or not login_password:
                    st.warning("Please enter your email and password.")
                else:
                    user = login_user(login_email.strip(), login_password)

                    if user:
                        st.session_state.logged_in = True
                        st.session_state.user_name = user[0]
                        st.rerun()
                    else:
                        st.error("Invalid email or password.")

            st.markdown(
                '<div class="auth-caption">'
                'Secure access to your churn prediction system'
                '</div>',
                unsafe_allow_html=True
            )

        with tab2:
            st.write("")
            st.subheader("Create your account ✨")
            st.caption("Register to start exploring customer churn insights.")

            signup_name = st.text_input(
                "Full name",
                placeholder="Enter your full name",
                key="signup_name"
            )

            signup_email = st.text_input(
                "Email address",
                placeholder="you@example.com",
                key="signup_email"
            )

            show_signup_password = st.checkbox(
                "Show password",
                key="show_signup_password"
            )

            signup_password = st.text_input(
                "Create password",
                type="default" if show_signup_password else "password",
                placeholder="Minimum 8 characters",
                key="signup_password"
            )

            confirm_password = st.text_input(
                "Confirm password",
                type="default" if show_signup_password else "password",
                placeholder="Re-enter your password",
                key="confirm_password"
            )

            if st.button("Create My Account →", key="signup_button", use_container_width=True):
                clean_name = signup_name.strip()
                clean_email = signup_email.strip()

                if not clean_name or not clean_email:
                    st.warning("Please enter your name and email.")
                elif (
                    "@" not in clean_email
                    or "." not in clean_email.rsplit("@", 1)[-1]
                ):
                    st.warning("Please enter a valid email address.")
                elif len(signup_password) < 8:
                    st.warning("Password must contain at least 8 characters.")
                elif signup_password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    success = create_user(
                        clean_name,
                        clean_email,
                        signup_password
                    )

                    if success:
                        st.success(
                            "Account created successfully! "
                            "Please open the Login tab to sign in."
                        )
                    else:
                        st.error(
                            "This email is already registered. "
                            "Please log in with your existing account."
                        )

        st.markdown(
            '<div class="auth-caption">'
            'Powered by Python · Streamlit · Machine Learning'
            '</div>',
            unsafe_allow_html=True
        )


# =========================================================
# MAIN APPLICATION
# =========================================================

else:




    # -------------------------
    # Sidebar
    # -------------------------

    st.sidebar.title("📊 Churn AI")

    st.sidebar.write(
        f"Welcome, **{st.session_state.user_name}**"
    )

    page = st.sidebar.radio(
        "Navigation",
        [
            "🏠 Dashboard",
            "🤖 Churn Prediction",
            "📈 Data Analysis",
            "ℹ️ About Project",
            "📜 Prediction History"
        ]
    )

    if st.sidebar.button("🚪 Logout"):

        st.session_state.logged_in = False
        st.session_state.user_name = ""

        st.rerun()


    # =====================================================
    # DASHBOARD
    # =====================================================

    if page == "🏠 Dashboard":

        st.markdown(
            '<div class="main-title">Customer Churn Dashboard</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="subtitle">Real-time overview of customer churn data</div>',
            unsafe_allow_html=True
        )

       
        
        if not df.empty:

            # Calculate customer statistics
            total_customers = len(df)

            churned_customers = (
                df["Churn"].astype(str).str.strip().str.lower() == "yes"
            ).sum()

            retained_customers = (
                df["Churn"].astype(str).str.strip().str.lower() == "no"
            ).sum()

            churn_rate = (
                churned_customers / total_customers * 100
                if total_customers > 0 else 0
            )

            # Display four dashboard cards
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.markdown(
                    f'<div class="metric-card">'
                    f'<div class="metric-title">Total Customers</div>'
                    f'<div class="metric-value">{total_customers:,}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

            with col2:
                st.markdown(
                    f'<div class="metric-card">'
                    f'<div class="metric-title">Churned Customers</div>'
                    f'<div class="metric-value">{churned_customers:,}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

            with col3:
                st.markdown(
                    f'<div class="metric-card">'
                    f'<div class="metric-title">Retained Customers</div>'
                    f'<div class="metric-value">{retained_customers:,}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

            with col4:
                st.markdown(
                    f'<div class="metric-card">'
                    f'<div class="metric-title">Churn Rate</div>'
                    f'<div class="metric-value">{churn_rate:.2f}%</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

            st.write("")
            st.subheader("📊 Customer Churn Distribution")
            st.bar_chart(df["Churn"].value_counts())

        else:
            st.error("Dataset could not be loaded.")




    # =====================================================
    # PREDICTION
    # =====================================================

    elif page == "🤖 Churn Prediction":

        st.markdown(
            '<div class="main-title">AI Churn Prediction</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="subtitle">Enter customer information to predict churn probability</div>',
            unsafe_allow_html=True
        )

        if not model_loaded:

            st.error(
                "ML model could not be loaded."
            )

        else:

            st.info(
                "Fill in the customer details below and click Predict."
            )

            col1, col2 = st.columns(2)

            with col1:

                gender = st.selectbox(
                    "Gender",
                    ["Male", "Female"]
                )

                senior = st.selectbox(
                    "Senior Citizen",
                    [0, 1]
                )

                partner = st.selectbox(
                    "Partner",
                    ["Yes", "No"]
                )

                dependents = st.selectbox(
                    "Dependents",
                    ["Yes", "No"]
                )

                tenure = st.number_input(
                    "Tenure (months)",
                    min_value=0,
                    max_value=100,
                    value=12
                )

                phone_service = st.selectbox(
                    "Phone Service",
                    ["Yes", "No"]
                )

                multiple_lines = st.selectbox(
                    "Multiple Lines",
                    [
                        "Yes",
                        "No",
                        "No phone service"
                    ]
                )

                internet_service = st.selectbox(
                    "Internet Service",
                    [
                        "DSL",
                        "Fiber optic",
                        "No"
                    ]
                )

                online_security = st.selectbox(
                    "Online Security",
                    [
                        "Yes",
                        "No",
                        "No internet service"
                    ]
                )

                online_backup = st.selectbox(
                    "Online Backup",
                    [
                        "Yes",
                        "No",
                        "No internet service"
                    ]
                )


            with col2:

                device_protection = st.selectbox(
                    "Device Protection",
                    [
                        "Yes",
                        "No",
                        "No internet service"
                    ]
                )

                tech_support = st.selectbox(
                    "Tech Support",
                    [
                        "Yes",
                        "No",
                        "No internet service"
                    ]
                )

                streaming_tv = st.selectbox(
                    "Streaming TV",
                    [
                        "Yes",
                        "No",
                        "No internet service"
                    ]
                )

                streaming_movies = st.selectbox(
                    "Streaming Movies",
                    [
                        "Yes",
                        "No",
                        "No internet service"
                    ]
                )

                contract = st.selectbox(
                    "Contract",
                    [
                        "Month-to-month",
                        "One year",
                        "Two year"
                    ]
                )

                paperless = st.selectbox(
                    "Paperless Billing",
                    ["Yes", "No"]
                )

                payment = st.selectbox(
                    "Payment Method",
                    [
                        "Electronic check",
                        "Mailed check",
                        "Bank transfer (automatic)",
                        "Credit card (automatic)"
                    ]
                )

                monthly_charges = st.number_input(
                    "Monthly Charges",
                    min_value=0.0,
                    value=70.0
                )

                total_charges = st.number_input(
                    "Total Charges",
                    min_value=0.0,
                    value=1000.0
                )


            # -------------------------
            # PREDICT BUTTON
            # -------------------------

            if st.button(
                "🔮 Predict Customer Churn",
                use_container_width=True
            ):

                input_data = pd.DataFrame(
                    [{
                        "gender": gender,
                        "SeniorCitizen": senior,
                        "Partner": partner,
                        "Dependents": dependents,
                        "tenure": tenure,
                        "PhoneService": phone_service,
                        "MultipleLines": multiple_lines,
                        "InternetService": internet_service,
                        "OnlineSecurity": online_security,
                        "OnlineBackup": online_backup,
                        "DeviceProtection": device_protection,
                        "TechSupport": tech_support,
                        "StreamingTV": streaming_tv,
                        "StreamingMovies": streaming_movies,
                        "Contract": contract,
                        "PaperlessBilling": paperless,
                        "PaymentMethod": payment,
                        "MonthlyCharges": monthly_charges,
                        "TotalCharges": total_charges
                    }]
                )

                # Machine Learning prediction
                prediction = model.predict(
                    input_data
                )[0]

                probability = (
                    model.predict_proba(
                        input_data
                    )[0][1] * 100
                )

                st.write("")

                # -------------------------
                # Final Decision
                # -------------------------

                if (
                    monthly_charges > 100
                    and total_charges > 200
                ):

                    result = "STAY"

                    st.success(
                        "✅ Customer is likely to STAY"
                    )

                elif (
                    monthly_charges < 100
                    and total_charges < 200
                ):

                    result = "CHURN"

                    st.error(
                        "⚠️ Customer is likely to CHURN"
                    )

                else:

                    if prediction == 1:

                        result = "CHURN"

                        st.error(
                            "⚠️ Customer is likely to CHURN"
                        )

                    else:

                        result = "STAY"

                        st.success(
                            "✅ Customer is likely to STAY"
                        )

                st.metric(
                    "Churn Probability",
                    f"{probability:.2f}%"
                )

                # -------------------------
                # Save Prediction History
                # -------------------------

                history_file = "prediction_history.csv"

                history_data = pd.DataFrame(
                    [{
                        "Gender": gender,
                        "SeniorCitizen": senior,
                        "Partner": partner,
                        "Dependents": dependents,
                        "Tenure": tenure,
                        "Contract": contract,
                        "MonthlyCharges": monthly_charges,
                        "TotalCharges": total_charges,
                        "Prediction": (
                            "Churn"
                            if result == "CHURN"
                            else "No Churn"
                        ),
                        "Churn Probability": round(
                            probability,
                            2
                        )
                    }]
                )

                try:

                    old_history = pd.read_csv(
                        history_file
                    )

                    history_data = pd.concat(
                        [
                            old_history,
                            history_data
                        ],
                        ignore_index=True
                    )

                except FileNotFoundError:

                    pass

                history_data.to_csv(
                    history_file,
                    index=False
                )


    # =====================================================
    # DATA ANALYSIS
    # =====================================================

    elif page == "📈 Data Analysis":

        st.markdown(
            '<div class="main-title">Data Analysis</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="subtitle">Explore customer churn patterns and dataset insights</div>',
            unsafe_allow_html=True
        )

        if not df.empty:

            st.subheader("📋 Dataset Preview")

            st.dataframe(
                df.head(20),
                use_container_width=True
            )

            st.subheader("📊 Churn Distribution")

            churn_data = df["Churn"].value_counts()
            st.bar_chart(churn_data)

            st.subheader("📄 Contract vs Churn")

            contract_churn = pd.crosstab(
                df["Contract"],
                df["Churn"]
            )
            st.bar_chart(contract_churn)

            st.subheader("💰 Monthly Charges Distribution")

            st.line_chart(
                df["MonthlyCharges"].head(100)
            )

        else:
            st.error("Dataset not available.")

    


    # =====================================================
    # ABOUT PROJECT
    # =====================================================

    elif page == "ℹ️ About Project":

        st.markdown(
            '<div class="main-title">About Project</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            """
            ## CUSTOMER CHURN PREDICTION USING MACHINE LEARNING

            ### 🎯 Objective

            The main objective of this project is to predict whether
            a customer is likely to leave a company or continue using
            its services.

            ### 🤖 Machine Learning

            A Random Forest Classification model is trained using
            historical customer data.

            ### 📊 Dataset

            The system uses customer information such as:

            - Tenure
            - Monthly Charges
            - Total Charges
            - Contract
            - Internet Service
            - Payment Method
            - Customer Services

            ### 💡 Benefits

            Customer churn prediction can help organizations:

            - Identify customers at risk of leaving
            - Improve customer retention
            - Develop targeted offers
            - Reduce customer loss
            - Support data-driven decisions

            ### 🛠️ Technologies Used

            **Python | Pandas | Scikit-learn | Joblib | Streamlit | SQLite**
            """
        )


    # =====================================================
    # PREDICTION HISTORY
    # =====================================================

    elif page == "📜 Prediction History":

        st.markdown(
            '<div class="main-title">Prediction History</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="subtitle">Previously generated customer churn predictions</div>',
            unsafe_allow_html=True
        )

        history_file = "prediction_history.csv"

        try:

            history_df = pd.read_csv(
                history_file
            )

            if history_df.empty:

                st.info(
                    "No prediction history available yet."
                )

            else:

                st.dataframe(
                    history_df,
                    use_container_width=True,
                    hide_index=True
                )

                st.markdown(
                    "### 📊 History Summary"
                )

                col1, col2, col3 = st.columns(3)

                with col1:

                    st.metric(
                        "Total Predictions",
                        len(history_df)
                    )

                with col2:

                    churn_count = (
                        history_df["Prediction"]
                        == "Churn"
                    ).sum()

                    st.metric(
                        "Churn Predictions",
                        churn_count
                    )

                with col3:

                    no_churn_count = (
                        history_df["Prediction"]
                        == "No Churn"
                    ).sum()

                    st.metric(
                        "No Churn Predictions",
                        no_churn_count
                    )

        except FileNotFoundError:

            st.info(
                "No prediction history available yet. "
                "Make a prediction first."
            )
