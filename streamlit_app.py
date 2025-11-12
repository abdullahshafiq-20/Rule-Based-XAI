"""
XAI Job Matching - Interactive Streamlit Dashboard
===================================================
A comprehensive web interface for the Explainable AI Job Matching system
"""

import streamlit as st
import json
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import sys

# Import the matcher from show_results
from show_results import ExplainableJobMatcher


# Page configuration
st.set_page_config(
    page_title="XAI Job Matching System",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stAlert {
        margin-top: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    h1 {
        color: #1f77b4;
    }
    h2 {
        color: #2ca02c;
        margin-top: 2rem;
    }
    h3 {
        color: #ff7f0e;
    }
    .skill-matched {
        background-color: #d4edda;
        padding: 0.3rem 0.6rem;
        border-radius: 0.3rem;
        margin: 0.2rem;
        display: inline-block;
    }
    .skill-missing {
        background-color: #f8d7da;
        padding: 0.3rem 0.6rem;
        border-radius: 0.3rem;
        margin: 0.2rem;
        display: inline-block;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    """Load demo data from JSON file"""
    try:
        with open('demo_data.json', 'r') as f:
            dataset = json.load(f)
        
        # Enrich student data with department names
        for student in dataset['students']:
            dept = next((d for d in dataset['departments'] 
                        if d['dept_id'] == student['dept_id']), None)
            student['dept_name'] = dept['name'] if dept else 'Unknown'
        
        return dataset
    except FileNotFoundError:
        st.error("⚠️ demo_data.json not found! Please run demoData.py first.")
        st.stop()


def create_score_gauge(score, title):
    """Create a gauge chart for scores"""
    
    # Determine color based on score
    if score >= 85:
        color = "#2ecc71"  # Green
    elif score >= 70:
        color = "#f39c12"  # Orange
    elif score >= 50:
        color = "#e67e22"  # Dark orange
    else:
        color = "#e74c3c"  # Red
    
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': title, 'font': {'size': 16}},
        delta = {'reference': 70, 'increasing': {'color': "green"}},
        gauge = {
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': color},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 50], 'color': '#ffebee'},
                {'range': [50, 70], 'color': '#fff3e0'},
                {'range': [70, 85], 'color': '#e8f5e9'},
                {'range': [85, 100], 'color': '#c8e6c9'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 70
            }
        }
    ))
    
    fig.update_layout(
        height=250,
        margin=dict(l=20, r=20, t=60, b=20)
    )
    
    return fig


def create_component_breakdown_chart(scores, weights):
    """Create a horizontal bar chart showing component breakdown"""
    
    components = ['Skills', 'Education', 'Projects', 'Courses', 'CGPA']
    component_keys = ['skills', 'education', 'projects', 'courses', 'cgpa']
    
    raw_scores = [scores[key]['score'] for key in component_keys]
    weighted_scores = [scores[key]['score'] * weights[key] for key in component_keys]
    weight_values = [weights[key] * 100 for key in component_keys]
    
    fig = go.Figure()
    
    # Add raw scores
    fig.add_trace(go.Bar(
        y=components,
        x=raw_scores,
        name='Raw Score',
        orientation='h',
        marker=dict(color='lightblue'),
        text=[f"{s:.1f}" for s in raw_scores],
        textposition='inside',
    ))
    
    # Add weighted contribution
    fig.add_trace(go.Bar(
        y=components,
        x=weighted_scores,
        name='Weighted Contribution',
        orientation='h',
        marker=dict(color='darkblue'),
        text=[f"{s:.2f}" for s in weighted_scores],
        textposition='inside',
        visible='legendonly'
    ))
    
    fig.update_layout(
        title="Component Score Breakdown",
        xaxis_title="Score",
        yaxis_title="Component",
        barmode='group',
        height=400,
        showlegend=True,
        hovermode='y unified'
    )
    
    return fig


def create_skills_comparison_chart(matched_skills, missing_skills):
    """Create a pie chart showing skills match"""
    
    labels = ['Matched Skills', 'Missing Skills']
    values = [len(matched_skills), len(missing_skills)]
    colors = ['#2ecc71', '#e74c3c']
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        marker=dict(colors=colors),
        hole=0.4,
        textinfo='label+percent+value',
        textfont=dict(size=14)
    )])
    
    fig.update_layout(
        title="Skills Match Overview",
        height=300,
        showlegend=True,
        annotations=[dict(text=f'{len(matched_skills)}/{len(matched_skills)+len(missing_skills)}', 
                         x=0.5, y=0.5, font_size=20, showarrow=False)]
    )
    
    return fig


def display_student_profile(student, dataset):
    """Display detailed student profile"""
    
    st.subheader(f"👤 {student['name']}")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("CGPA", f"{student['cgpa']:.2f}/4.00")
    
    with col2:
        st.metric("Batch", student['batch'])
    
    with col3:
        st.metric("Semester", student['semester'])
    
    with col4:
        st.metric("Graduation", student['graduation_year'])
    
    # Student details
    with st.expander("📋 Student Details", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Email:**", student['email'])
            st.write("**Department:**", student['dept_name'])
            st.write("**University:**", next((u['name'] for u in dataset['universities'] 
                                             if u['university_id'] == student['university_id']), 'N/A'))
        
        with col2:
            st.write("**Profile Status:**", "✅ Complete" if student['is_profile_complete'] else "⚠️ Incomplete")
            st.write("**Verification:**", "✅ Verified" if student['is_verified'] else "❌ Not Verified")
            st.write("**Account Status:**", student['account_status'])
    
    # Skills
    student_skills = [s for s in dataset['student_skills'] if s['s_id'] == student['s_id']]
    if student_skills:
        with st.expander(f"🎯 Skills ({len(student_skills)})", expanded=False):
            skills_df = pd.DataFrame([{
                'Skill': s['skill_name'],
                'Proficiency': s['proficiency_level'],
                'Test Score': f"{s['test_score']:.1f}",
                'Experience': f"{s['years_of_experience']:.1f} years",
                'Verified': '✅' if s['is_verified'] else '❌'
            } for s in student_skills])
            st.dataframe(skills_df, use_container_width=True, hide_index=True)
    
    # Projects
    student_projects = [p for p in dataset['projects'] if p['std_id'] == student['s_id']]
    if student_projects:
        with st.expander(f"💼 Projects ({len(student_projects)})", expanded=False):
            for proj in student_projects:
                st.write(f"**{proj['title']}** {'✅' if proj['is_verified'] else '❌'}")
                st.write(f"_{proj['description']}_")
                st.write(f"**Skills:** {', '.join(proj['skills'])}")
                st.write(f"**Duration:** {proj['start_date']} to {proj['end_date']}")
                if proj.get('github_link'):
                    st.write(f"**GitHub:** [{proj['github_link']}]({proj['github_link']})")
                st.divider()
    
    # Courses
    student_courses = [c for c in dataset['courses'] if c['s_id'] == student['s_id']]
    if student_courses:
        with st.expander(f"📚 Courses ({len(student_courses)})", expanded=False):
            courses_df = pd.DataFrame([{
                'Course': c['course_name'],
                'Code': c['course_code'],
                'Grade': c['grade'],
                'GPA': f"{c['gpa']:.2f}",
                'Credits': c['credit_hours'],
                'Year': c['year_taken']
            } for c in student_courses])
            
            # Sort by GPA descending
            courses_df = courses_df.sort_values('GPA', ascending=False)
            st.dataframe(courses_df, use_container_width=True, hide_index=True)
            
            avg_gpa = sum(c['gpa'] for c in student_courses) / len(student_courses)
            st.info(f"**Average Course GPA:** {avg_gpa:.2f}/4.00")


def display_job_details(job, company):
    """Display detailed job information"""
    
    st.subheader(f"💼 {job['title']}")
    st.write(f"**Company:** {company['name']} ({company['industry']} - {company['size']})")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Job Type", job['job_type'])
    
    with col2:
        st.metric("Work Mode", job['work_mode'])
    
    with col3:
        st.metric("Min CGPA", f"{job['eligible_cgpa_min']:.2f}")
    
    with col4:
        st.metric("Experience", job['experience_required'])
    
    # Job details
    with st.expander("📋 Job Details", expanded=False):
        st.write("**Description:**")
        st.write(job['description'])
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Salary Range:**", f"${job['salary_range_min']:,} - ${job['salary_range_max']:,}")
            st.write("**Status:**", job['status'])
            st.write("**Application Deadline:**", job['application_deadline'][:10])
        
        with col2:
            st.write("**Eligible Batches:**", ', '.join(map(str, job['eligible_batches'])))
            st.write("**Eligible Departments:**", ', '.join(job['eligible_departments']))
    
    # Required skills
    if job.get('required_skills'):
        with st.expander(f"🎯 Required Skills ({len(job['required_skills'])})", expanded=True):
            skills_df = pd.DataFrame([{
                'Skill': s['skill_name'],
                'Required Level': s['required_level'],
                'Mandatory': '⚠️ Yes' if s['is_mandatory'] else '○ No',
                'Weight': f"{s['weight']:.1f}x"
            } for s in job['required_skills']])
            st.dataframe(skills_df, use_container_width=True, hide_index=True)


def display_match_analysis(result, student, job, company):
    """Display comprehensive match analysis"""
    
    st.header("📊 Match Analysis Results")
    
    # Overall score with gauge
    col1, col2, col3 = st.columns([2, 2, 3])
    
    with col1:
        fig = create_score_gauge(result['match_score'], "Overall Match Score")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Recommendation type
        recommendation = result['recommendation_type']
        
        if recommendation == 'Perfect_Match':
            st.success("### 🌟 Perfect Match!")
            st.write("This is an excellent opportunity for you!")
        elif recommendation == 'Good_Match':
            st.success("### ✅ Good Match")
            st.write("You're well-suited for this role!")
        elif recommendation == 'Potential_Match':
            st.warning("### 🟡 Potential Match")
            st.write("Consider upskilling to improve your chances.")
        else:
            st.info("### 💡 Upskill Opportunity")
            st.write("Focus on developing key skills.")
        
        st.write("")
        st.metric("Match Score", f"{result['match_score']:.1f}/100")
    
    with col3:
        # Summary
        st.info(f"**Summary:** {result['explanation']['summary']}")
        
        # Quick stats
        scores = result['scores_breakdown']
        st.write("**Quick Stats:**")
        st.write(f"✓ Skills Match: {scores['skills']['score']:.1f}%")
        st.write(f"✓ Education: {scores['education']['score']:.1f}%")
        st.write(f"✓ Projects: {scores['projects']['relevant_projects_count']} relevant")
        st.write(f"✓ Courses: {scores['courses']['relevant_courses_count']} relevant")
    
    st.divider()
    
    # Component breakdown
    col1, col2 = st.columns([3, 2])
    
    with col1:
        fig = create_component_breakdown_chart(result['scores_breakdown'], 
                                              {'skills': 0.40, 'education': 0.20, 
                                               'projects': 0.15, 'courses': 0.15, 'cgpa': 0.10})
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        skills_data = result['scores_breakdown']['skills']
        fig = create_skills_comparison_chart(skills_data['matched_skills'], 
                                            skills_data['missing_skills'])
        st.plotly_chart(fig, use_container_width=True)
    
    # Detailed explanations
    st.divider()
    
    # Primary Reasons
    if result['explanation']['primary_reasons']:
        st.subheader("✨ Primary Strengths")
        for reason in result['explanation']['primary_reasons']:
            with st.container():
                col1, col2 = st.columns([1, 20])
                with col1:
                    st.write(reason['icon'])
                with col2:
                    st.write(f"**{reason['title']}**")
                    st.write(reason['description'])
                    if 'details' in reason:
                        st.caption(reason['details'])
                    st.caption(f"_Contributes {reason['score_contribution']:.2f} points_")
                st.write("")
    
    # Supporting Reasons
    if result['explanation']['supporting_reasons']:
        st.subheader("➕ Supporting Factors")
        cols = st.columns(2)
        for idx, reason in enumerate(result['explanation']['supporting_reasons']):
            with cols[idx % 2]:
                with st.container():
                    st.write(f"{reason['icon']} **{reason['title']}**")
                    st.write(reason['description'])
                    if 'details' in reason:
                        st.caption(reason['details'])
                    st.caption(f"_Contributes {reason['score_contribution']:.2f} points_")
                st.write("")
    
    # Concerns
    if result['explanation']['concerns']:
        st.subheader("⚠️ Areas for Improvement")
        for concern in result['explanation']['concerns']:
            details_line = f"_{concern['details']}_  \n" if 'details' in concern else ""
            st.warning(f"""
**{concern['title']}**  
{concern['description']}  
{details_line}💡 **Action:** {concern.get('action', 'N/A')}
            """)
    
    st.divider()
    
    # Detailed breakdowns
    tabs = st.tabs(["🎯 Skills", "💼 Projects", "📚 Courses", "🎓 Education"])
    
    # Skills tab
    with tabs[0]:
        skills_data = result['scores_breakdown']['skills']
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Skills Score", f"{skills_data['score']:.1f}/100")
        with col2:
            st.metric("Match Rate", f"{skills_data['match_percentage']:.1f}%")
        with col3:
            st.metric("Avg Proficiency", f"{skills_data['avg_proficiency_match']:.1%}")
        
        if skills_data['matched_skills']:
            st.write("**✅ Matched Skills:**")
            matched_df = pd.DataFrame([{
                'Skill': s['name'],
                'Your Level': s['student_level'],
                'Required': s['required_level'],
                'Match': f"{s['proficiency_match']*100:.0f}%",
                'Verified': '✅' if s['is_verified'] else '❌',
                'Weight': f"{s['weight']:.1f}x"
            } for s in skills_data['matched_skills']])
            st.dataframe(matched_df, use_container_width=True, hide_index=True)
        
        if skills_data['missing_skills']:
            st.write("**❌ Missing Skills:**")
            missing_df = pd.DataFrame([{
                'Skill': s['name'],
                'Required Level': s['required_level'],
                'Priority': '🔴 Mandatory' if s['is_mandatory'] else '🟡 Optional'
            } for s in skills_data['missing_skills']])
            st.dataframe(missing_df, use_container_width=True, hide_index=True)
    
    # Projects tab
    with tabs[1]:
        projects_data = result['scores_breakdown']['projects']
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Projects Score", f"{projects_data['score']:.1f}/100")
        with col2:
            st.metric("Relevant Projects", f"{projects_data['relevant_projects_count']}/{projects_data['total_projects']}")
        
        if projects_data['projects']:
            for proj in projects_data['projects']:
                st.write(f"**{proj['title']}** {'✅' if proj['is_verified'] else '❌'}")
                st.write(f"Matched {proj['matched_skills_count']} skills: {', '.join(proj['matched_skills'])}")
                st.divider()
    
    # Courses tab
    with tabs[2]:
        courses_data = result['scores_breakdown']['courses']
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Courses Score", f"{courses_data['score']:.1f}/100")
        with col2:
            st.metric("Avg Grade", f"{courses_data['average_grade']:.2f}/4.00")
        
        if courses_data['courses']:
            st.write(f"**Relevant Courses ({courses_data['relevant_courses_count']}):**")
            courses_df = pd.DataFrame(courses_data['courses'])
            if 'name' in courses_df.columns:
                courses_df = courses_df.rename(columns={'name': 'Course', 'grade': 'Grade'})
                st.dataframe(courses_df, use_container_width=True, hide_index=True)
    
    # Education tab
    with tabs[3]:
        edu_data = result['scores_breakdown']['education']
        cgpa_data = result['scores_breakdown']['cgpa']
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Education Score", f"{edu_data['score']:.1f}/100")
        with col2:
            st.metric("Your CGPA", f"{cgpa_data['student_cgpa']:.2f}")
        with col3:
            st.metric("Required CGPA", f"{cgpa_data['required_cgpa']:.2f}")
        
        st.write("")
        st.write("**Eligibility Check:**")
        
        eligibility = [
            ("Batch", edu_data['batch_eligible']),
            ("Department", edu_data['department_eligible']),
            ("CGPA", edu_data['cgpa_eligible'])
        ]
        
        for criterion, eligible in eligibility:
            if eligible:
                st.success(f"✅ {criterion} Requirement Met")
            else:
                st.error(f"❌ {criterion} Requirement Not Met")
        
        if edu_data['cgpa_difference'] > 0:
            st.info(f"💡 Your CGPA exceeds the requirement by {edu_data['cgpa_difference']:.2f} points")
        elif edu_data['cgpa_difference'] < 0:
            st.warning(f"⚠️ Your CGPA is {abs(edu_data['cgpa_difference']):.2f} points below the requirement")


def show_data_overview(dataset):
    """Show overview of all data in the system"""
    
    st.header("📊 Dataset Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Students", len(dataset['students']))
    with col2:
        st.metric("Jobs", len(dataset['jobs']))
    with col3:
        st.metric("Companies", len(dataset['companies']))
    with col4:
        st.metric("Skills", len(dataset['skill_master']))
    
    st.divider()
    
    # Students overview
    with st.expander("👥 Students Overview", expanded=False):
        students_df = pd.DataFrame([{
            'Name': s['name'],
            'Department': s['dept_name'],
            'Batch': s['batch'],
            'CGPA': f"{s['cgpa']:.2f}",
            'Semester': s['semester'],
            'Status': s['account_status']
        } for s in dataset['students']])
        st.dataframe(students_df, use_container_width=True, hide_index=True)
        
        # CGPA distribution
        cgpa_values = [s['cgpa'] for s in dataset['students']]
        fig = px.histogram(x=cgpa_values, nbins=20, title="CGPA Distribution",
                          labels={'x': 'CGPA', 'y': 'Count'})
        st.plotly_chart(fig, use_container_width=True)
    
    # Jobs overview
    with st.expander("💼 Jobs Overview", expanded=False):
        jobs_df = pd.DataFrame([{
            'Title': j['title'],
            'Company': next((c['name'] for c in dataset['companies'] 
                           if c['company_id'] == j['company_id']), 'N/A'),
            'Type': j['job_type'],
            'Mode': j['work_mode'],
            'Min CGPA': f"{j['eligible_cgpa_min']:.2f}",
            'Salary Range': f"${j['salary_range_min']:,} - ${j['salary_range_max']:,}",
            'Status': j['status']
        } for j in dataset['jobs']])
        st.dataframe(jobs_df, use_container_width=True, hide_index=True)
        
        # Job type distribution
        job_types = [j['job_type'] for j in dataset['jobs']]
        fig = px.pie(names=job_types, title="Job Type Distribution")
        st.plotly_chart(fig, use_container_width=True)
    
    # Companies overview
    with st.expander("🏢 Companies Overview", expanded=False):
        companies_df = pd.DataFrame([{
            'Name': c['name'],
            'Industry': c['industry'],
            'Size': c['size'],
            'Verified': '✅' if c['is_verified'] else '❌'
        } for c in dataset['companies']])
        st.dataframe(companies_df, use_container_width=True, hide_index=True)
    
    # Skills overview
    with st.expander("🎯 Skills Master List", expanded=False):
        skills_df = pd.DataFrame([{
            'Skill': s['name'],
            'Category': s['category']
        } for s in dataset['skill_master']])
        st.dataframe(skills_df, use_container_width=True, hide_index=True)
        
        # Skills by category
        category_counts = {}
        for skill in dataset['skill_master']:
            category = skill['category']
            category_counts[category] = category_counts.get(category, 0) + 1
        
        fig = px.bar(x=list(category_counts.keys()), y=list(category_counts.values()),
                    title="Skills by Category", labels={'x': 'Category', 'y': 'Count'})
        st.plotly_chart(fig, use_container_width=True)


def show_batch_analysis(dataset):
    """Show batch analysis of all students vs all jobs"""
    
    st.header("📈 Batch Analysis")
    st.write("Analyzing match scores across multiple student-job combinations...")
    
    # Run analysis
    with st.spinner("Computing match scores..."):
        results = []
        
        for student in dataset['students']:
            for job in dataset['jobs']:
                matcher = ExplainableJobMatcher(student, job, dataset)
                result = matcher.generate_match_with_explanation()
                
                company = next((c for c in dataset['companies'] 
                              if c['company_id'] == job['company_id']), None)
                
                results.append({
                    'student_name': student['name'],
                    'student_cgpa': student['cgpa'],
                    'job_title': job['title'],
                    'company': company['name'] if company else 'N/A',
                    'match_score': result['match_score'],
                    'recommendation': result['recommendation_type']
                })
        
        results_df = pd.DataFrame(results)
    
    st.success(f"✅ Analyzed {len(results)} student-job combinations")
    
    # Summary statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Average Match", f"{results_df['match_score'].mean():.1f}")
    with col2:
        st.metric("Highest Match", f"{results_df['match_score'].max():.1f}")
    with col3:
        st.metric("Lowest Match", f"{results_df['match_score'].min():.1f}")
    with col4:
        st.metric("Std Dev", f"{results_df['match_score'].std():.1f}")
    
    # Recommendation distribution
    st.subheader("Recommendation Type Distribution")
    rec_counts = results_df['recommendation'].value_counts()
    
    fig = px.pie(values=rec_counts.values, names=rec_counts.index, 
                title="Match Quality Distribution",
                color_discrete_sequence=px.colors.qualitative.Set3)
    st.plotly_chart(fig, use_container_width=True)
    
    # Match score distribution
    st.subheader("Match Score Distribution")
    fig = px.histogram(results_df, x='match_score', nbins=20,
                      title="Distribution of Match Scores",
                      labels={'match_score': 'Match Score', 'count': 'Frequency'})
    st.plotly_chart(fig, use_container_width=True)
    
    # Heatmap: Students vs Jobs
    st.subheader("Student-Job Match Heatmap")
    
    pivot_table = results_df.pivot_table(
        values='match_score',
        index='student_name',
        columns='job_title',
        aggfunc='mean'
    )
    
    fig = px.imshow(pivot_table, 
                   labels=dict(x="Job", y="Student", color="Match Score"),
                   title="Match Scores: Students vs Jobs",
                   color_continuous_scale="RdYlGn",
                   aspect="auto")
    st.plotly_chart(fig, use_container_width=True)
    
    # Top matches
    st.subheader("🌟 Top 10 Matches")
    top_matches = results_df.nlargest(10, 'match_score')[['student_name', 'job_title', 
                                                           'company', 'match_score', 'recommendation']]
    st.dataframe(top_matches, use_container_width=True, hide_index=True)
    
    # Full results table
    with st.expander("📋 View All Results", expanded=False):
        st.dataframe(results_df.sort_values('match_score', ascending=False), 
                    use_container_width=True, hide_index=True)


def main():
    """Main application"""
    
    # Title
    st.title("🎯 XAI Job Matching System")
    st.markdown("### Explainable AI-Powered Student-Job Matching Platform")
    
    # Load data
    dataset = load_data()
    
    # Sidebar navigation
    st.sidebar.title("🧭 Navigation")
    page = st.sidebar.radio(
        "Select Page",
        ["🏠 Home", "🔍 Match Analysis", "📊 Data Overview", "📈 Batch Analysis"]
    )
    
    st.sidebar.divider()
    st.sidebar.info("""
    **About this system:**
    
    This is a Rule-Based Explainable AI system for matching students with job opportunities.
    
    The system provides transparent explanations for match scores based on:
    - Skills alignment
    - Education eligibility
    - Project experience
    - Relevant coursework
    - Academic performance
    """)
    
    # Page routing
    if page == "🏠 Home":
        st.header("Welcome to the XAI Job Matching System! 👋")
        
        st.write("""
        This platform uses explainable AI to match students with job opportunities while providing
        clear, transparent explanations for every recommendation.
        
        ### 🌟 Key Features:
        - **Transparent Scoring**: Understand exactly how match scores are calculated
        - **Component Breakdown**: See scores for skills, education, projects, courses, and CGPA
        - **Actionable Insights**: Get specific recommendations for improvement
        - **Interactive Dashboard**: Explore data and results visually
        
        ### 📱 How to Use:
        1. **Match Analysis**: Select a student and job to see detailed match results
        2. **Data Overview**: Explore all students, jobs, and companies in the system
        3. **Batch Analysis**: View aggregate statistics across all combinations
        
        ### 📊 Quick Stats:
        """)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("👥 Students", len(dataset['students']))
        with col2:
            st.metric("💼 Jobs", len(dataset['jobs']))
        with col3:
            st.metric("🏢 Companies", len(dataset['companies']))
        with col4:
            st.metric("🎯 Skills", len(dataset['skill_master']))
        
        st.divider()
        
        # Sample match
        st.subheader("🎬 Try a Sample Match")
        if st.button("Show Sample Analysis", type="primary"):
            student = dataset['students'][0]
            job = dataset['jobs'][1]
            company = next((c for c in dataset['companies'] 
                          if c['company_id'] == job['company_id']), None)
            
            matcher = ExplainableJobMatcher(student, job, dataset)
            result = matcher.generate_match_with_explanation()
            
            st.divider()
            display_match_analysis(result, student, job, company)
    
    elif page == "🔍 Match Analysis":
        st.header("🔍 Job Match Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Select Student")
            student_options = {f"{s['name']} (CGPA: {s['cgpa']}, {s['dept_name']})": s 
                             for s in dataset['students']}
            selected_student_key = st.selectbox(
                "Choose a student",
                options=list(student_options.keys())
            )
            selected_student = student_options[selected_student_key]
            
            display_student_profile(selected_student, dataset)
        
        with col2:
            st.subheader("Select Job")
            job_options = {}
            for j in dataset['jobs']:
                company = next((c for c in dataset['companies'] 
                              if c['company_id'] == j['company_id']), None)
                job_options[f"{j['title']} at {company['name'] if company else 'N/A'}"] = (j, company)
            
            selected_job_key = st.selectbox(
                "Choose a job",
                options=list(job_options.keys())
            )
            selected_job, selected_company = job_options[selected_job_key]
            
            display_job_details(selected_job, selected_company)
        
        st.divider()
        
        # Run analysis
        if st.button("🚀 Run Match Analysis", type="primary", use_container_width=True):
            with st.spinner("Analyzing match..."):
                matcher = ExplainableJobMatcher(selected_student, selected_job, dataset)
                result = matcher.generate_match_with_explanation()
            
            display_match_analysis(result, selected_student, selected_job, selected_company)
    
    elif page == "📊 Data Overview":
        show_data_overview(dataset)
    
    elif page == "📈 Batch Analysis":
        show_batch_analysis(dataset)
    
    # Footer
    st.divider()
    st.caption("© 2024 XAI Job Matching System | Built with Streamlit & Python")


if __name__ == "__main__":
    main()

