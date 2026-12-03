import streamlit as st
import pandas as pd
import joblib
import io
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables from the .env file
load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")

# Initialize the Gemini client
client = genai.Client(api_key=gemini_api_key)

# 1. Page Configuration (Must be the very first Streamlit command)
st.set_page_config(
    page_title="Student Risk Early Warning System",
    layout="wide"
)

# 2. Load the trained hybrid model efficiently
@st.cache_resource
def load_model():
    # Ensure 'student_risk_hybrid_model.pkl' is in the same folder as app.py
    return joblib.load('student_risk_hybrid_model.pkl')

model = load_model()

# Title of the App
st.title("🎓 Student Risk Assessment & Early Warning System")
st.markdown("Predict student risk zones, quarantine incomplete records, and generate cloud-powered AI intervention reports.")

# --- SIDEBAR NAVIGATION ---
st.sidebar.header("⚙️ Operation Mode")
app_mode = st.sidebar.selectbox("Choose Mode", ["Single Student Evaluation", "Batch / Bulk Upload (CSV)"])

# ==========================================
# MODE 1: SINGLE STUDENT EVALUATION
# ==========================================
if app_mode == "Single Student Evaluation":
    st.sidebar.header("📝 Student Input Features")

    def user_input_features():
        # Numerical Inputs (Sliders)
        hours_studied = st.sidebar.slider("Hours Studied (Weekly)", 0, 40, 15)
        attendance = st.sidebar.slider("Attendance Rate (%)", 0, 100, 85)
        sleep_hours = st.sidebar.slider("Average Sleep Hours", 3, 10, 7)
        previous_scores = st.sidebar.slider("Previous Scores Average", 0, 100, 70)
        tutoring_sessions = st.sidebar.slider("Tutoring Sessions Attended", 0, 10, 2)
        physical_activity = st.sidebar.slider("Physical Activity (Hours/Week)", 0, 15, 4)
        distance_from_home = st.sidebar.slider("Distance From Home (KM)", 1, 50, 10)
        
        # Categorical / Encoded Inputs (Dropdowns)
        gender = st.sidebar.selectbox("Gender", [0, 1], format_func=lambda x: "Female" if x == 0 else "Male")
        family_income = st.sidebar.selectbox("Family Income Level", [1, 2, 3], format_func=lambda x: ["Low", "Medium", "High"][x-1])
        parental_education = st.sidebar.selectbox("Parental Education Level", [1, 2, 3], format_func=lambda x: ["High School", "College", "Postgraduate"][x-1])
        school_type = st.sidebar.selectbox("School Type", [0, 1], format_func=lambda x: "Public" if x == 0 else "Private")
        teacher_quality = st.sidebar.selectbox("Teacher Quality", [1, 2, 3], format_func=lambda x: ["Low", "Medium", "High"][x-1])
        peer_influence = st.sidebar.selectbox("Peer Influence", [1, 2, 3], format_func=lambda x: ["Negative", "Neutral", "Positive"][x-1])
        access_to_resources = st.sidebar.selectbox("Access to Resources", [1, 2, 3], format_func=lambda x: ["Low", "Medium", "High"][x-1])
        parental_involvement = st.sidebar.selectbox("Parental Involvement", [1, 2, 3], format_func=lambda x: ["Low", "Medium", "High"][x-1])

        data = {
            'HOURS_STUDIED': hours_studied,
            'ATTENDANCE': attendance,
            'SLEEP_HOURS': sleep_hours,
            'PREVIOUS_SCORES': previous_scores,
            'TUTORING_SESSIONS': tutoring_sessions,
            'PHYSICAL_ACTIVITY': physical_activity,
            'GENDER': gender,
            'FAMILY_INCOME': family_income,
            'PARENTAL_EDUCATION_LEVEL': parental_education,
            'DISTANCE_FROM_HOME': distance_from_home,
            'SCHOOL_TYPE': school_type,
            'TEACHER_QUALITY': teacher_quality,
            'PEER_INFLUENCE': peer_influence,
            'ACCESS_TO_RESOURCES': access_to_resources,
            'PARENTAL_INVOLVEMENT': parental_involvement
        }
        return pd.DataFrame(data, index=[0])

    input_df = user_input_features()

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("📊 Current Student Profile")
        st.dataframe(input_df.T, use_container_width=True)

    with col2:
        st.subheader("🎯 Model Prediction")
        if st.button("Generate Risk Assessment", type="primary"):
            prediction = model.predict(input_df)[0]
            
            if prediction == "Red":
                st.error(f"🚨 Risk Zone: **{prediction.upper()}** (Immediate Intervention Required)")
            elif prediction == "Yellow":
                st.warning(f"⚠️ Risk Zone: **{prediction.upper()}** (Close Monitoring Advised)")
            else:
                st.success(f"✅ Risk Zone: **{prediction.upper()}** (On Track)")

            st.markdown("---")
            st.subheader("🤖 Gemini AI Counselor Insights")
            
            with st.spinner("Generating AI counselor guidance via Gemini..."):
                try:
                    if not gemini_api_key:
                        st.error("❌ GEMINI_API_KEY not found in your .env file.")
                    else:
                        prompt = f"""
                        You are an expert school counselor and educational psychologist. 
                        Analyze this student's performance data and provide a concise, professional, and compassionate recommendation for teachers and counselors.
                        
                        Student Profile:
                        - Risk Zone: {prediction}
                        - Hours Studied Weekly: {input_df['HOURS_STUDIED'].values[0]} hrs
                        - Attendance Rate: {input_df['ATTENDANCE'].values[0]}%
                        - Sleep Hours: {input_df['SLEEP_HOURS'].values[0]} hrs
                        - Previous Scores Average: {input_df['PREVIOUS_SCORES'].values[0]}
                        - Tutoring Sessions Attended: {input_df['TUTORING_SESSIONS'].values[0]}
                        - Parental Involvement Level (1-3): {input_df['PARENTAL_INVOLVEMENT'].values[0]}
                        
                        Provide a 2-sentence actionable intervention strategy tailored to this student.
                        """
                        
                        response = client.models.generate_content(
                            model='gemini-3.8-flash',
                            contents=prompt,
                        )
                        
                        st.info(response.text.strip())
                except Exception as e:
                    st.warning(f"⚠️ Could not generate Gemini insight: {e}")

# ==========================================
# MODE 2: BATCH / BULK UPLOAD (EXCEL & CSV)
# ==========================================
elif app_mode == "Batch / Bulk Upload (CSV)":
    st.header("📂 Batch Student Risk Prediction & Data Cleansing Triage")
    st.markdown("Upload an Excel or CSV file. Complete records will be processed for predictions, while records with missing data are isolated into a separate quarantine report for data cleaning.")

    # 1. Provide a Downloadable Excel Template
    sample_data = {
        'HOURS_STUDIED': [15, 5, 25],
        'ATTENDANCE': [90, 60, 95],
        'SLEEP_HOURS': [7, 4, 8],
        'PREVIOUS_SCORES': [75, 45, 88],
        'TUTORING_SESSIONS': [2, 0, 4],
        'PHYSICAL_ACTIVITY': [3, 1, 5],
        'GENDER': [1, 0, 1],
        'FAMILY_INCOME': [2, 1, 3],
        'PARENTAL_EDUCATION_LEVEL': [2, 1, 3],
        'DISTANCE_FROM_HOME': [10, 25, 5],
        'SCHOOL_TYPE': [1, 0, 1],
        'TEACHER_QUALITY': [2, 1, 3],
        'PEER_INFLUENCE': [2, 1, 3],
        'ACCESS_TO_RESOURCES': [2, 1, 3],
        'PARENTAL_INVOLVEMENT': [2, 1, 3]
    }
    sample_df = pd.DataFrame(sample_data)
    
    output_template = io.BytesIO()
    with pd.ExcelWriter(output_template, engine='openpyxl') as writer:
        sample_df.to_excel(writer, index=False, sheet_name='Student_Template')
    output_template.seek(0)

    st.download_button(
        label="📥 Download Excel Template for Bulk Upload",
        data=output_template,
        file_name="student_batch_template.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

    st.markdown("---")

    # 2. File Uploader
    uploaded_file = st.file_uploader("Upload your filled Excel or CSV file", type=["xlsx", "csv"])

    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith('.csv'):
                batch_df = pd.read_csv(uploaded_file)
            else:
                batch_df = pd.read_excel(uploaded_file)
        except Exception as e:
            st.error(f"❌ Error reading file: {e}")
            st.stop()

        # --- GUARDRAIL 1: COLUMN VALIDATION ---
        required_cols = list(sample_df.columns)
        missing_cols = [col for col in required_cols if col not in batch_df.columns]

        if missing_cols:
            st.error(f"❌ **Validation Error:** Your uploaded file is missing required columns: `{missing_cols}`. Please check your template.")
        else:
            # --- GUARDRAIL 2: QUARANTINE BAD / NULL DATA ---
            null_mask = batch_df.isnull().any(axis=1)
            
            if null_mask.sum() > 0:
                quarantine_df = batch_df[null_mask].copy()
                clean_df = batch_df[~null_mask].copy()
                
                st.warning(f"⚠️ **Data Quality Notice:** Detected **{len(quarantine_df)}** student record(s) with missing (null) values. These have been isolated for data cleansing.")
                
                bad_data_output = io.BytesIO()
                with pd.ExcelWriter(bad_data_output, engine='openpyxl') as writer:
                    quarantine_df.to_excel(writer, index=False, sheet_name='Records_To_Clean')
                bad_data_output.seek(0)
                
                st.download_button(
                    label="📥 Download Records Requiring Cleansing (Excel)",
                    data=bad_data_output,
                    file_name="student_records_needing_cleansing.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            else:
                clean_df = batch_df.copy()
                st.success("✅ File uploaded and validated successfully! Zero missing values detected.")

            st.subheader("📋 Clean Data Preview (Ready for Prediction)")
            st.dataframe(clean_df.head(), use_container_width=True)

            # Run button or check session state so filters don't wipe results
            if st.button("Run Batch Predictions on Clean Data", type="primary") or 'predictions_done' in st.session_state:
                if 'predictions_done' not in st.session_state:
                    try:
                        predictions = model.predict(clean_df)
                        clean_df['PREDICTED_RISK_ZONE'] = predictions

                        # Rule-based fast recommendations for instant Excel export
                        def generate_bulk_recommendations(row):
                            recs = []
                            if row['ATTENDANCE'] < 80:
                                recs.append("Low Attendance (<80%)")
                            if row['HOURS_STUDIED'] < 10:
                                recs.append("Low Study Hours (<10 hrs)")
                            if row['SLEEP_HOURS'] < 6:
                                recs.append("Low Sleep (<6 hrs)")
                            if row['TUTORING_SESSIONS'] == 0 and row['PREDICTED_RISK_ZONE'] != "Green":
                                recs.append("Needs Tutoring")
                            
                            if not recs:
                                if row['PREDICTED_RISK_ZONE'] == "Green":
                                    return "On Track - Maintain Habits"
                                else:
                                    return "General Monitoring Advised"
                            return "; ".join(recs)

                        clean_df['RECOMMENDED_INTERVENTION'] = clean_df.apply(generate_bulk_recommendations, axis=1)

                        st.session_state.predicted_batch_df = clean_df
                        st.session_state.predictions_done = True
                    except Exception as e:
                        st.error(f"❌ An error occurred during model prediction: {e}")
                        st.stop()

                active_df = st.session_state.predicted_batch_df

                st.markdown("---")
                st.subheader("📊 Batch Results & Visual Summary")
                
                risk_counts = active_df['PREDICTED_RISK_ZONE'].value_counts()
                st.bar_chart(risk_counts)

                # --- ACTIONABLE TRIAGE FILTER ---
                st.markdown("### 🔍 Filter Clean Students by Risk Zone")
                selected_risk_filter = st.selectbox("Select Risk Zone to View", ["All", "Red", "Yellow", "Green"], key="risk_filter_box")

                if selected_risk_filter != "All":
                    filtered_df = active_df[active_df['PREDICTED_RISK_ZONE'] == selected_risk_filter]
                else:
                    filtered_df = active_df

                st.write(f"Showing **{len(filtered_df)}** student(s) for filter: **{selected_risk_filter}**")
                st.dataframe(filtered_df, use_container_width=True)

                # --- SMART AI DEEP-DIVE FOR INDIVIDUAL BATCH STUDENTS ---
                st.markdown("---")
                st.subheader("🤖 Interactive AI Counselor Deep-Dive (Selected Student)")
                st.markdown("Select a row index from your filtered batch above to generate an on-demand AI counseling breakdown for that specific learner.")
                
                if not filtered_df.empty:
                    selected_row_idx = st.selectbox("Select Student Row Index", filtered_df.index)
                    selected_student = filtered_df.loc[selected_row_idx]
                    
                    if st.button("Generate AI Deep-Dive for Selected Student", type="secondary"):
                        with st.spinner("Consulting Gemini AI for student deep-dive..."):
                            try:
                                deep_prompt = f"""
                                You are an expert school counselor. Analyze this individual student from the batch report:
                                - Risk Zone: {selected_student['PREDICTED_RISK_ZONE']}
                                - Weekly Study Hours: {selected_student['HOURS_STUDIED']}
                                - Attendance Rate: {selected_student['ATTENDANCE']}%
                                - Sleep Hours: {selected_student['SLEEP_HOURS']}
                                - Previous Scores: {selected_student['PREVIOUS_SCORES']}
                                - Tutoring Sessions: {selected_student['TUTORING_SESSIONS']}
                                
                                Provide a concise, professional 2-sentence intervention strategy for the teacher.
                                """
                                deep_response = client.models.generate_content(
                                    model='gemini-3.8-flash',
                                    contents=deep_prompt,
                                )
                                st.info(deep_response.text.strip())
                            except Exception as e:
                                st.warning(f"⚠️ Could not generate deep-dive: {e}")

                # 3. Export Enriched Clean Data as Excel
                output_results = io.BytesIO()
                with pd.ExcelWriter(output_results, engine='openpyxl') as writer:
                    active_df.to_excel(writer, index=False, sheet_name='Risk_Predictions')
                output_results.seek(0)

                st.download_button(
                    label="📥 Download Full Enriched Results (Excel)",
                    data=output_results,
                    file_name="student_risk_predictions_output.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )