"""
XAI Job Matching - Results Demonstration
=========================================
This script demonstrates the Explainable AI Job Matching system
by showing detailed match results between students and jobs.
"""

import json
import sys
from datetime import datetime

# Set UTF-8 encoding for console output
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass


class ExplainableJobMatcher:
    """
    Rule-based explainable job matcher with complete implementation
    """

    def __init__(self, student_data, job_data, dataset):
        self.student = student_data
        self.job = job_data
        self.dataset = dataset
        self.weights = {
            'skills': 0.40,
            'education': 0.20,
            'projects': 0.15,
            'courses': 0.15,
            'cgpa': 0.10
        }
        # Initialize graduation year multiplier
        self.graduation_year_multiplier = self.calculate_graduation_year_multiplier()

    def calculate_graduation_year_multiplier(self):
        """
        Calculate a multiplier based on graduation year/batch to prioritize seniors.
        Earlier batch years (seniors) get higher multipliers.
        
        Batch year ranges (assuming current year is 2025):
        - 2021 batch (Senior/4th year+): 1.15x multiplier
        - 2022 batch (3rd year): 1.10x multiplier
        - 2023 batch (2nd year): 1.05x multiplier
        - 2024 batch (Freshman/1st year): 1.00x multiplier (base)
        """
        from datetime import datetime
        current_year = datetime.now().year  # Dynamic current year
        batch_year = self.student.get('batch', current_year)
        
        # Calculate years in program (higher = more senior)
        years_in_program = current_year - batch_year
        
        # Define multipliers based on seniority
        if years_in_program >= 4:  # Senior (4th year or higher)
            return 1.15
        elif years_in_program == 3:  # 3rd year
            return 1.10
        elif years_in_program == 2:  # 2nd year
            return 1.05
        else:  # Freshman or 1st year
            return 1.00

    def generate_match_with_explanation(self):
        """
        Main function to generate match score and detailed explanation
        """
        scores = self.calculate_component_scores()
        base_score = sum(scores[component]['score'] * self.weights[component]
                        for component in self.weights.keys())
        overall_score = base_score * self.graduation_year_multiplier
        overall_score = round(min(overall_score, 100), 2)
        
        explanation = self.build_explanation(scores)
        recommendation_type = self.classify_recommendation(overall_score, scores)

        return {
            'match_score': overall_score,
            'base_score': round(base_score, 2),
            'graduation_year_multiplier': self.graduation_year_multiplier,
            'batch_year': self.student.get('batch'),
            'recommendation_type': recommendation_type,
            'explanation': explanation,
            'scores_breakdown': scores
        }

    def calculate_component_scores(self):
        """
        Calculate individual component scores
        """
        return {
            'skills': self.score_skills(),
            'education': self.score_education(),
            'projects': self.score_projects(),
            'courses': self.score_courses(),
            'cgpa': self.score_cgpa()
        }

    def calculate_weighted_score(self, scores):
        """
        Calculate overall weighted score with graduation year multiplier applied
        """
        base_score = sum(scores[component]['score'] * self.weights[component]
                        for component in self.weights.keys())
        
        # Apply graduation year multiplier
        final_score = base_score * self.graduation_year_multiplier
        
        # Cap at 100
        return round(min(final_score, 100), 2)

    def score_skills(self):
        """
        Score skills match with detailed breakdown
        """
        required_skills = self.job.get('required_skills', [])
        student_skills = self.get_student_skills()

        matched_skills = []
        missing_skills = []
        proficiency_matches = []

        for req_skill in required_skills:
            student_skill = next(
                (s for s in student_skills 
                 if s['skill_master_id'] == req_skill['skill_master_id']),
                None
            )

            if student_skill:
                proficiency_match = self.compare_proficiency(
                    student_skill['proficiency_level'],
                    req_skill['required_level']
                )
                matched_skills.append({
                    'name': req_skill['skill_name'],
                    'required_level': req_skill['required_level'],
                    'student_level': student_skill['proficiency_level'],
                    'proficiency_match': proficiency_match,
                    'is_verified': student_skill['is_verified'],
                    'weight': req_skill['weight']
                })
                proficiency_matches.append(proficiency_match)
            else:
                missing_skills.append({
                    'name': req_skill['skill_name'],
                    'required_level': req_skill['required_level'],
                    'is_mandatory': req_skill['is_mandatory']
                })

        # Calculate score
        total_weight = sum(s['weight'] for s in required_skills)
        matched_weight = sum(
            skill['weight'] * skill['proficiency_match']
            for skill in matched_skills
        )
        score = (matched_weight / total_weight) * 100 if total_weight > 0 else 0

        return {
            'score': round(score, 2),
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'match_percentage': (len(matched_skills) / len(required_skills) * 100) if required_skills else 0,
            'avg_proficiency_match': (sum(proficiency_matches) / len(proficiency_matches)) if proficiency_matches else 0
        }

    def compare_proficiency(self, student_level, required_level):
        """
        Compare student proficiency with required level
        Returns a score from 0 to 1
        """
        levels = {
            'Beginner': 1,
            'Intermediate': 2,
            'Advanced': 3,
            'Expert': 4
        }

        student_score = levels.get(student_level, 0)
        required_score = levels.get(required_level, 0)

        if student_score >= required_score:
            return 1.0
        elif student_score == required_score - 1:
            return 0.7
        elif student_score == required_score - 2:
            return 0.4
        else:
            return 0.2

    def score_education(self):
        """
        Score education eligibility
        """
        batch_eligible = self.student['batch'] in self.job['eligible_batches']
        dept_name = self.get_department_name(self.student['dept_id'])
        dept_eligible = dept_name in self.job['eligible_departments']
        cgpa_eligible = self.student['cgpa'] >= self.job['eligible_cgpa_min']

        score = 0
        if batch_eligible: score += 40
        if dept_eligible: score += 40
        if cgpa_eligible: score += 20

        return {
            'score': score,
            'batch_eligible': batch_eligible,
            'department_eligible': dept_eligible,
            'cgpa_eligible': cgpa_eligible,
            'cgpa_difference': round(self.student['cgpa'] - self.job['eligible_cgpa_min'], 2),
            'department': dept_name
        }

    def score_projects(self):
        """
        Score relevant projects
        """
        student_projects = self.get_student_projects()
        job_skills = self.job.get('required_skills', [])
        job_skill_ids = set(js['skill_master_id'] for js in job_skills)

        relevant_projects = []
        for project in student_projects:
            # Get skills from project
            project_skill_names = set(project.get('skills', []))
            
            # Find matching skills
            matching_skills = []
            for skill_name in project_skill_names:
                skill_master = next(
                    (s for s in self.dataset['skill_master'] if s['name'] == skill_name),
                    None
                )
                if skill_master and skill_master['skill_master_id'] in job_skill_ids:
                    matching_skills.append(skill_name)

            if matching_skills:
                relevant_projects.append({
                    'title': project['title'],
                    'matched_skills_count': len(matching_skills),
                    'matched_skills': matching_skills,
                    'is_verified': project['is_verified']
                })

        score = min(len(relevant_projects) * 25, 100)

        return {
            'score': score,
            'relevant_projects_count': len(relevant_projects),
            'projects': relevant_projects,
            'total_projects': len(student_projects)
        }

    def score_courses(self):
        """
        Score relevant coursework
        """
        student_courses = self.get_student_courses()
        relevant_courses = self.find_relevant_courses(student_courses)

        avg_grade = self.calculate_average_grade(relevant_courses)
        score = min((len(relevant_courses) * 20 + avg_grade * 20), 100)

        return {
            'score': round(score, 2),
            'relevant_courses_count': len(relevant_courses),
            'courses': [{'name': c['course_name'], 'grade': c['grade']} 
                       for c in relevant_courses],
            'average_grade': round(avg_grade, 2)
        }

    def score_cgpa(self):
        """
        Score CGPA performance
        """
        min_cgpa = self.job['eligible_cgpa_min'] or 0
        student_cgpa = self.student['cgpa']

        if student_cgpa < min_cgpa:
            score = 0
        else:
            # Normalize: exceeding minimum gives higher scores
            score = min((student_cgpa / 4.0) * 100, 100)

        return {
            'score': round(score, 2),
            'student_cgpa': student_cgpa,
            'required_cgpa': min_cgpa,
            'exceeds_by': round(student_cgpa - min_cgpa, 2)
        }

    def build_explanation(self, scores):
        """
        Generate human-readable explanation
        """
        primary_reasons = []
        supporting_reasons = []
        concerns = []

        # Add graduation year/seniority explanation
        if self.graduation_year_multiplier > 1.0:
            from datetime import datetime
            batch_year = self.student.get('batch')
            current_year = datetime.now().year
            years_in_program = current_year - batch_year
            year_labels = {4: 'Senior', 3: 'Third Year', 2: 'Second Year'}
            year_label = year_labels.get(years_in_program, f'{years_in_program}th Year')
            
            # Calculate contribution as a numeric value for sorting
            bonus_contribution = (self.graduation_year_multiplier - 1) * 100
            
            supporting_reasons.append({
                'icon': '🎓',
                'title': f'Seniority Advantage ({year_label})',
                'description': f'Batch {batch_year} - {self.graduation_year_multiplier}x score multiplier',
                'details': f'Priority given to senior students with more experience ({bonus_contribution:.0f}% bonus)',
                'score_contribution': round(bonus_contribution, 2)
            })

        # Skills explanation
        if scores['skills']['score'] >= 70:
            matched = [s['name'] for s in scores['skills']['matched_skills'][:5]]
            primary_reasons.append({
                'icon': '🎯',
                'title': 'Strong Skills Match',
                'description': f"You have {len(scores['skills']['matched_skills'])} out of {len(scores['skills']['matched_skills']) + len(scores['skills']['missing_skills'])} required skills",
                'details': f"Matched skills: {', '.join(matched)}",
                'score_contribution': round(scores['skills']['score'] * self.weights['skills'], 2)
            })
        elif scores['skills']['missing_skills']:
            missing_mandatory = [s['name'] for s in scores['skills']['missing_skills'] if s['is_mandatory']]
            if missing_mandatory:
                concerns.append({
                    'icon': '⚠️',
                    'title': 'Missing Required Skills',
                    'description': f"You're missing {len(missing_mandatory)} mandatory skills",
                    'details': f"Missing: {', '.join(missing_mandatory[:3])}",
                    'action': 'Consider upskilling in these areas'
                })

        # Education explanation
        if scores['education']['score'] == 100:
            primary_reasons.append({
                'icon': '🎓',
                'title': 'Eligible Candidate',
                'description': 'You meet all education requirements',
                'details': f"Batch: ✓, Department: {scores['education']['department']}, CGPA: {self.student['cgpa']} (required: {self.job['eligible_cgpa_min']})",
                'score_contribution': round(scores['education']['score'] * self.weights['education'], 2)
            })
        elif not scores['education']['cgpa_eligible']:
            concerns.append({
                'icon': '📉',
                'title': 'CGPA Below Requirement',
                'description': f"Required CGPA: {self.job['eligible_cgpa_min']}, Your CGPA: {self.student['cgpa']}",
                'details': f"Gap: {abs(scores['education']['cgpa_difference']):.2f} points",
                'action': 'Focus on improving academic performance'
            })

        # Projects explanation
        if scores['projects']['relevant_projects_count'] > 0:
            projects = [p['title'] for p in scores['projects']['projects'][:3]]
            supporting_reasons.append({
                'icon': '💼',
                'title': 'Relevant Project Experience',
                'description': f"You have {scores['projects']['relevant_projects_count']} relevant projects",
                'details': f"Projects: {', '.join(projects)}",
                'score_contribution': round(scores['projects']['score'] * self.weights['projects'], 2)
            })

        # Courses explanation
        if scores['courses']['relevant_courses_count'] > 0:
            course_names = [c['name'] for c in scores['courses']['courses'][:3]]
            supporting_reasons.append({
                'icon': '📚',
                'title': 'Relevant Coursework',
                'description': f"Completed {scores['courses']['relevant_courses_count']} relevant courses",
                'details': f"Courses: {', '.join(course_names)}",
                'score_contribution': round(scores['courses']['score'] * self.weights['courses'], 2)
            })

        # CGPA explanation
        if scores['cgpa']['exceeds_by'] > 0.5:
            supporting_reasons.append({
                'icon': '⭐',
                'title': 'Strong Academic Performance',
                'description': f"Your CGPA ({self.student['cgpa']}) exceeds requirement by {scores['cgpa']['exceeds_by']:.2f}",
                'score_contribution': round(scores['cgpa']['score'] * self.weights['cgpa'], 2)
            })

        return {
            'primary_reasons': sorted(primary_reasons, key=lambda x: x['score_contribution'], reverse=True),
            'supporting_reasons': sorted(supporting_reasons, key=lambda x: x['score_contribution'], reverse=True),
            'concerns': concerns,
            'summary': self.generate_summary(primary_reasons, supporting_reasons, concerns)
        }

    def generate_summary(self, primary, supporting, concerns):
        """
        Generate a concise summary statement
        """
        if len(primary) >= 2:
            return f"Excellent match! {primary[0]['title']} and {primary[1]['title']}."
        elif len(primary) == 1 and len(supporting) >= 1:
            return f"Good match! {primary[0]['title']}, plus {len(supporting)} supporting factors."
        elif len(concerns) > 0:
            return f"Potential match with upskilling. Focus on: {concerns[0]['title']}."
        else:
            return "Moderate match. Review details for improvement areas."

    def classify_recommendation(self, overall_score, scores):
        """
        Classify recommendation type based on score and factors
        """
        if overall_score >= 85 and scores['skills']['score'] >= 80:
            return 'Perfect_Match'
        elif overall_score >= 70:
            return 'Good_Match'
        elif overall_score >= 50:
            return 'Potential_Match'
        else:
            return 'Upskill_Opportunity'

    # Helper methods
    def get_student_skills(self):
        """Get all skills for the student"""
        return [s for s in self.dataset['student_skills'] 
                if s['s_id'] == self.student['s_id']]

    def get_student_projects(self):
        """Get all projects for the student"""
        return [p for p in self.dataset['projects'] 
                if p['std_id'] == self.student['s_id']]

    def get_student_courses(self):
        """Get all courses for the student"""
        return [c for c in self.dataset['courses'] 
                if c['s_id'] == self.student['s_id']]

    def get_department_name(self, dept_id):
        """Get department name from ID"""
        dept = next((d for d in self.dataset['departments'] 
                    if d['dept_id'] == dept_id), None)
        return dept['name'] if dept else 'Unknown'

    def find_relevant_courses(self, courses):
        """Find courses relevant to the job"""
        job_title_lower = self.job['title'].lower()
        job_desc_lower = self.job['description'].lower()
        
        # Get job skill names
        job_skill_names = set(s['skill_name'].lower() for s in self.job.get('required_skills', []))
        
        relevant = []
        keywords = {'data', 'machine', 'learning', 'software', 'engineering', 
                   'cloud', 'web', 'development', 'algorithm', 'database'}
        
        for course in courses:
            course_name_lower = course['course_name'].lower()
            
            # Check if course name matches job skills
            if any(skill in course_name_lower for skill in job_skill_names):
                relevant.append(course)
            # Check if course name contains relevant keywords
            elif any(keyword in course_name_lower for keyword in keywords):
                relevant.append(course)
                
        return relevant

    def calculate_average_grade(self, courses):
        """Calculate average GPA for courses"""
        if not courses:
            return 0
        total_gpa = sum(c['gpa'] for c in courses)
        return total_gpa / len(courses)


def print_header(text, char='='):
    """Print a formatted header"""
    print(f"\n{char * 80}")
    print(f"{text.center(80)}")
    print(f"{char * 80}\n")


def print_section(title):
    """Print a section title"""
    print(f"\n{'─' * 80}")
    print(f"  {title}")
    print(f"{'─' * 80}")


def display_match_result(student, job, result, company_name):
    """Display detailed match results"""
    
    print_header(f"JOB MATCH ANALYSIS", '═')
    
    # Student and Job Info
    print(f"👤 Student: {student['name']} ({student['email']})")
    print(f"   Department: {student.get('dept_name', 'N/A')} | Batch: {student['batch']} | CGPA: {student['cgpa']}")
    print(f"\n💼 Job: {job['title']} at {company_name}")
    print(f"   Type: {job['job_type']} | Mode: {job['work_mode']}")
    print(f"   Salary: ${job['salary_range_min']:,} - ${job['salary_range_max']:,}")
    
    # Overall Match Score
    print_section("📊 OVERALL MATCH SCORE")
    score = result['match_score']
    recommendation = result['recommendation_type']
    
    # Progress bar
    filled = int(score / 5)
    bar = '█' * filled + '░' * (20 - filled)
    
    # Color based on score
    if score >= 85:
        status = "🟢 EXCELLENT MATCH"
    elif score >= 70:
        status = "🟡 GOOD MATCH"
    elif score >= 50:
        status = "🟠 POTENTIAL MATCH"
    else:
        status = "🔴 NEEDS IMPROVEMENT"
    
    print(f"\n  {status}")
    print(f"  {bar} {score:.1f}/100")
    print(f"  Recommendation: {recommendation.replace('_', ' ')}")
    
    # Explanation Summary
    print_section("💭 MATCH SUMMARY")
    print(f"\n  {result['explanation']['summary']}\n")
    
    # Primary Reasons
    if result['explanation']['primary_reasons']:
        print_section("✨ PRIMARY STRENGTHS")
        for reason in result['explanation']['primary_reasons']:
            print(f"\n  {reason['icon']} {reason['title']}")
            print(f"     {reason['description']}")
            print(f"     {reason['details']}")
            print(f"     Contributes: {reason['score_contribution']:.1f} points to overall score")
    
    # Supporting Reasons
    if result['explanation']['supporting_reasons']:
        print_section("➕ SUPPORTING FACTORS")
        for reason in result['explanation']['supporting_reasons']:
            print(f"\n  {reason['icon']} {reason['title']}")
            print(f"     {reason['description']}")
            print(f"     {reason['details']}")
            print(f"     Contributes: {reason['score_contribution']:.1f} points")
    
    # Concerns
    if result['explanation']['concerns']:
        print_section("⚠️  AREAS FOR IMPROVEMENT")
        for concern in result['explanation']['concerns']:
            print(f"\n  {concern['icon']} {concern['title']}")
            print(f"     {concern['description']}")
            print(f"     {concern['details']}")
            print(f"     Recommendation: {concern['action']}")
    
    # Detailed Score Breakdown
    print_section("📈 DETAILED SCORE BREAKDOWN")
    
    scores_breakdown = result['scores_breakdown']
    components = [
        ('Skills Match', 'skills', 40),
        ('Education Eligibility', 'education', 20),
        ('Project Experience', 'projects', 15),
        ('Relevant Coursework', 'courses', 15),
        ('Academic Performance', 'cgpa', 10)
    ]
    
    print()
    for name, key, weight in components:
        score = scores_breakdown[key]['score']
        weighted_score = score * (weight / 100)
        bar_length = int(score / 5)
        bar = '█' * bar_length + '░' * (20 - bar_length)
        print(f"  {name:.<30} {bar} {score:>5.1f}/100 (Weight: {weight}%) → {weighted_score:>5.2f}")
    
    # Skills Details
    print_section("🎯 SKILLS ANALYSIS")
    skills_data = scores_breakdown['skills']
    
    print(f"\n  Matched Skills: {len(skills_data['matched_skills'])}/{len(skills_data['matched_skills']) + len(skills_data['missing_skills'])}")
    print(f"  Match Percentage: {skills_data['match_percentage']:.1f}%")
    print(f"  Avg Proficiency Match: {skills_data['avg_proficiency_match']:.1%}\n")
    
    if skills_data['matched_skills']:
        print("  ✅ Your Matching Skills:")
        for skill in skills_data['matched_skills'][:10]:  # Show top 10
            match_indicator = '✓' if skill['is_verified'] else '○'
            proficiency_pct = skill['proficiency_match'] * 100
            print(f"     {match_indicator} {skill['name']:<25} "
                  f"Required: {skill['required_level']:<12} "
                  f"Your Level: {skill['student_level']:<12} "
                  f"Match: {proficiency_pct:.0f}%")
    
    if skills_data['missing_skills']:
        print("\n  ❌ Missing Skills:")
        for skill in skills_data['missing_skills']:
            mandatory = "MANDATORY" if skill['is_mandatory'] else "Optional"
            print(f"     • {skill['name']:<25} Level: {skill['required_level']:<12} ({mandatory})")
    
    # Projects Details
    if scores_breakdown['projects']['relevant_projects_count'] > 0:
        print_section("💼 RELEVANT PROJECTS")
        projects_data = scores_breakdown['projects']
        print(f"\n  Relevant Projects: {projects_data['relevant_projects_count']}/{projects_data['total_projects']}\n")
        
        for proj in projects_data['projects']:
            verified = '✓' if proj['is_verified'] else '○'
            print(f"     {verified} {proj['title']}")
            print(f"        Matched Skills ({proj['matched_skills_count']}): {', '.join(proj['matched_skills'])}")
    
    # Courses Details
    if scores_breakdown['courses']['relevant_courses_count'] > 0:
        print_section("📚 RELEVANT COURSEWORK")
        courses_data = scores_breakdown['courses']
        print(f"\n  Relevant Courses: {courses_data['relevant_courses_count']}")
        print(f"  Average Grade: {courses_data['average_grade']:.2f}/4.00\n")
        
        for course in courses_data['courses'][:8]:  # Show top 8
            print(f"     • {course['name']:<40} Grade: {course['grade']}")
    
    # Education Details
    print_section("🎓 EDUCATION ELIGIBILITY")
    edu_data = scores_breakdown['education']
    
    eligibility = [
        ('Batch', edu_data['batch_eligible']),
        ('Department', edu_data['department_eligible']),
        ('CGPA', edu_data['cgpa_eligible'])
    ]
    
    print()
    for criterion, eligible in eligibility:
        status = '✅' if eligible else '❌'
        print(f"  {status} {criterion} Requirement")
    
    print(f"\n  Your CGPA: {scores_breakdown['cgpa']['student_cgpa']:.2f}")
    print(f"  Required CGPA: {scores_breakdown['cgpa']['required_cgpa']:.2f}")
    print(f"  Difference: {'+' if edu_data['cgpa_difference'] >= 0 else ''}{edu_data['cgpa_difference']:.2f}")
    
    print("\n" + "═" * 80 + "\n")


def main():
    """Main demonstration function"""
    
    # Load demo data
    print("Loading demo data...")
    with open('demo_data.json', 'r') as f:
        dataset = json.load(f)
    
    print(f"✅ Loaded {len(dataset['students'])} students")
    print(f"✅ Loaded {len(dataset['jobs'])} jobs")
    print(f"✅ Loaded {len(dataset['companies'])} companies\n")
    
    # Enrich student data with department names
    for student in dataset['students']:
        dept = next((d for d in dataset['departments'] 
                    if d['dept_id'] == student['dept_id']), None)
        student['dept_name'] = dept['name'] if dept else 'Unknown'
    
    # Demo scenarios
    scenarios = [
        {
            'title': 'Scenario 1: High-Performer vs. Data Science Role',
            'student_idx': 0,  # High CGPA student
            'job_idx': 1       # Data Scientist Intern
        },
        {
            'title': 'Scenario 2: Average Student vs. Junior Software Engineer',
            'student_idx': 4,  # Average student
            'job_idx': 0       # Junior Software Engineer
        },
        {
            'title': 'Scenario 3: Developing Student vs. Cloud Engineer',
            'student_idx': 7,  # Developing student
            'job_idx': 3       # Cloud Engineer
        }
    ]
    
    # Run demonstrations
    for i, scenario in enumerate(scenarios, 1):
        student = dataset['students'][scenario['student_idx']]
        job = dataset['jobs'][scenario['job_idx']]
        company = next(c for c in dataset['companies'] if c['company_id'] == job['company_id'])
        
        print(f"\n{'=' * 80}")
        print(f"  {scenario['title']}")
        print(f"{'=' * 80}\n")
        
        # Create matcher and generate results
        matcher = ExplainableJobMatcher(student, job, dataset)
        result = matcher.generate_match_with_explanation()
        
        # Display results
        display_match_result(student, job, result, company['name'])
        
        if i < len(scenarios):
            input("\n▶️  Press Enter to view next scenario...\n")
    
    # Summary statistics
    print_header("📊 BATCH ANALYSIS SUMMARY", '═')
    
    print("\nAnalyzing all students against all jobs...\n")
    
    match_summary = {
        'Perfect_Match': 0,
        'Good_Match': 0,
        'Potential_Match': 0,
        'Upskill_Opportunity': 0
    }
    
    all_scores = []
    
    for student in dataset['students'][:5]:  # First 5 students
        for job in dataset['jobs'][:3]:  # First 3 jobs
            matcher = ExplainableJobMatcher(student, job, dataset)
            result = matcher.generate_match_with_explanation()
            match_summary[result['recommendation_type']] += 1
            all_scores.append(result['match_score'])
    
    print("Match Distribution:")
    for match_type, count in match_summary.items():
        percentage = (count / len(all_scores)) * 100
        bar_length = int(percentage / 5)
        bar = '█' * bar_length
        print(f"  {match_type.replace('_', ' '):<25} {bar:<20} {count:>3} ({percentage:>5.1f}%)")
    
    print(f"\nOverall Statistics:")
    print(f"  Average Match Score: {sum(all_scores) / len(all_scores):.2f}")
    print(f"  Highest Match Score: {max(all_scores):.2f}")
    print(f"  Lowest Match Score: {min(all_scores):.2f}")
    
    print("\n" + "═" * 80)
    print("✨ XAI Job Matching Demonstration Complete!")
    print("═" * 80 + "\n")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError:
        print("❌ Error: demo_data.json not found!")
        print("Please run demoData.py first to generate the demo data.")
    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrupted by user.")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

