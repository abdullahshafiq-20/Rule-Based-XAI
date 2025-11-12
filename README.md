# XAI Job Matching System 🎯

An **Explainable AI-Powered Student-Job Matching Platform** that provides transparent and interpretable recommendations for matching students with job opportunities.

## 🌟 Features

- **Transparent Scoring**: Clear breakdown of how match scores are calculated
- **Multi-Factor Analysis**: Evaluates skills, education, projects, coursework, and academic performance
- **Explainable Results**: Human-readable explanations for every recommendation
- **Interactive Dashboard**: Beautiful Streamlit interface for exploring data and results
- **Batch Analysis**: Aggregate statistics across all student-job combinations
- **Visual Analytics**: Charts, graphs, and heatmaps for data visualization

## 📋 Components

### Core Modules

1. **`xai.py`** - Core explainable job matcher class (partial implementation)
2. **`show_results.py`** - Complete implementation with console-based result display
3. **`streamlit_app.py`** - Interactive web dashboard (Streamlit interface)
4. **`demoData.py`** - Demo data generator for testing

### Data Files

- **`demo_data.json`** - Generated demo data (students, jobs, skills, etc.)
- **`demo_data.sql`** - SQL version of demo data

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Generate Demo Data (if not already present)

```bash
python demoData.py
```

This will create:
- `demo_data.json` - JSON format data
- `demo_data.sql` - SQL insert statements

### 3. Run the Streamlit Dashboard

```bash
streamlit run streamlit_app.py
```

The app will open in your browser at `http://localhost:8501`

### 4. (Alternative) Run Console Version

```bash
python show_results.py
```

This shows detailed match analysis in the console with formatted output.

## 📊 Scoring Components

The matching algorithm evaluates candidates across five key components:

| Component | Weight | Description |
|-----------|--------|-------------|
| **Skills Match** | 40% | Alignment of student skills with job requirements |
| **Education** | 20% | Eligibility based on batch, department, and CGPA |
| **Projects** | 15% | Relevant project experience |
| **Coursework** | 15% | Relevant courses and grades |
| **CGPA** | 10% | Overall academic performance |

### Recommendation Types

- **Perfect Match** (85-100): Excellent alignment across all factors
- **Good Match** (70-84): Strong candidate with minor gaps
- **Potential Match** (50-69): Viable with some upskilling
- **Upskill Opportunity** (0-49): Significant skill development needed

## 🎨 Streamlit Dashboard Pages

### 🏠 Home
- Overview of the system
- Quick statistics
- Sample match analysis

### 🔍 Match Analysis
- Select student and job
- View detailed student profile (skills, projects, courses)
- View job details and requirements
- Run match analysis with comprehensive explanations
- Interactive charts and visualizations

### 📊 Data Overview
- Browse all students, jobs, and companies
- View skills master list
- Distribution charts and statistics

### 📈 Batch Analysis
- Analyze all student-job combinations
- Match score heatmaps
- Top matches ranking
- Aggregate statistics

## 📁 Project Structure

```
Rule-Based-XAI/
├── streamlit_app.py      # Main Streamlit dashboard
├── show_results.py       # Console-based results display
├── xai.py                # Core matcher class (partial)
├── demoData.py           # Demo data generator
├── demo_data.json        # Generated demo data
├── demo_data.sql         # SQL version of data
├── requirements.txt      # Python dependencies
└── README.md             # This file
```

## 🎯 Usage Examples

### Match a Specific Student with a Job

```python
from show_results import ExplainableJobMatcher
import json

# Load data
with open('demo_data.json', 'r') as f:
    dataset = json.load(f)

# Select student and job
student = dataset['students'][0]
job = dataset['jobs'][1]

# Create matcher
matcher = ExplainableJobMatcher(student, job, dataset)

# Generate results
result = matcher.generate_match_with_explanation()

print(f"Match Score: {result['match_score']}")
print(f"Recommendation: {result['recommendation_type']}")
print(f"Summary: {result['explanation']['summary']}")
```

## 🔧 Customization

### Adjust Scoring Weights

Modify the weights in the `ExplainableJobMatcher` class:

```python
self.weights = {
    'skills': 0.40,      # 40% weight
    'education': 0.20,   # 20% weight
    'projects': 0.15,    # 15% weight
    'courses': 0.15,     # 15% weight
    'cgpa': 0.10         # 10% weight
}
```

### Change Recommendation Thresholds

Update the `classify_recommendation` method:

```python
def classify_recommendation(self, overall_score, scores):
    if overall_score >= 85 and scores['skills']['score'] >= 80:
        return 'Perfect_Match'
    elif overall_score >= 70:
        return 'Good_Match'
    # ... etc
```

## 📦 Dependencies

- **Python 3.8+**
- **Streamlit**: Web dashboard framework
- **Pandas**: Data manipulation
- **Plotly**: Interactive visualizations

## 🎓 Demo Data

The system includes realistic demo data:

- **10 Students** with varying CGPA (2.5-4.0)
- **15 Jobs** across different roles and companies
- **3 Companies** from various industries
- **50+ Skills** across programming, data science, cloud, and soft skills
- **Projects & Courses** for each student

## 🌐 Running in Production

For production deployment:

1. Replace demo data with real database connections
2. Add authentication and authorization
3. Implement caching for performance
4. Add logging and monitoring
5. Deploy to cloud platform (Streamlit Cloud, AWS, Azure, etc.)

## 📝 License

This project is for educational and demonstration purposes.

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- [ ] Add more sophisticated NLP for course/job matching
- [ ] Implement machine learning for score predictions
- [ ] Add user feedback mechanism
- [ ] Export results to PDF reports
- [ ] Integration with real job boards
- [ ] Student portfolio builder

## 📧 Contact

For questions or feedback, please open an issue in the repository.

---

**Built with ❤️ using Python, Streamlit, and Explainable AI principles**

