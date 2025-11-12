import json
import random
from datetime import datetime, timedelta
from uuid import uuid4


class DemoDataGenerator:
    """
    Generate realistic demo data for testing XAI Job Matching feature
    """

    def __init__(self):
        self.skills_db = self._init_skills()
        self.companies = self._init_companies()

    def _init_skills(self):
        """Initialize skill master data"""
        skills = {
            'Programming': [
                'Python', 'JavaScript', 'Java', 'C++', 'Go', 'TypeScript',
                'SQL', 'NoSQL', 'React', 'Node.js', 'Django', 'Flask'
            ],
            'Data Science': [
                'Machine Learning', 'Deep Learning', 'Data Visualization',
                'Statistical Analysis', 'Pandas', 'NumPy', 'TensorFlow',
                'PyTorch', 'Tableau', 'Power BI', 'Excel', 'R'
            ],
            'Cloud & DevOps': [
                'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes',
                'CI/CD', 'Jenkins', 'Git', 'Linux'
            ],
            'Soft Skills': [
                'Communication', 'Team Leadership', 'Problem Solving',
                'Project Management', 'Critical Thinking'
            ]
        }

        skill_master = []
        for category, skill_list in skills.items():
            for skill in skill_list:
                skill_master.append({
                    'skill_master_id': str(uuid4()),
                    'name': skill,
                    'category': category
                })
        return skill_master

    def _init_companies(self):
        """Initialize company data"""
        return [
            {'name': 'TechCorp', 'industry': 'Software', 'size': 'Large'},
            {'name': 'DataViz Inc', 'industry': 'Analytics', 'size': 'Medium'},
            {'name': 'CloudSystems', 'industry': 'Cloud Services', 'size': 'Enterprise'},
            {'name': 'AI Innovations', 'industry': 'Artificial Intelligence', 'size': 'Startup'},
            {'name': 'FinTech Solutions', 'industry': 'Finance', 'size': 'Medium'}
        ]

    def generate_universities(self, count=2):
        """Generate university data"""
        universities = []
        uni_names = ['MIT', 'Stanford', 'IBA Karachi', 'NUST', 'LUMS']

        for i in range(count):
            universities.append({
                'university_id': str(uuid4()),
                'name': uni_names[i],
                'code': f'UNI{i+1:03d}',
                'location': ['Boston', 'California', 'Karachi', 'Islamabad', 'Lahore'][i]
            })
        return universities

    def generate_departments(self, university_id):
        """Generate department data"""
        depts = ['Computer Science', 'Software Engineering', 'Data Science',
                 'Information Technology', 'Business Analytics']

        departments = []
        for dept in depts:
            departments.append({
                'dept_id': str(uuid4()),
                'university_id': university_id,
                'name': dept,
                'code': dept[:2].upper() + dept.split()[-1][:2].upper()
            })
        return departments

    def generate_students(self, university_id, dept_id, count=10):
        """Generate diverse student profiles"""
        students = []

        profiles = [
            # Strong student
            {
                'cgpa': random.uniform(3.5, 4.0),
                'skills_count': random.randint(8, 12),
                'projects_count': random.randint(4, 6),
                'courses_count': random.randint(20, 25),
                'skill_proficiency': 'high'
            },
            # Average student
            {
                'cgpa': random.uniform(3.0, 3.5),
                'skills_count': random.randint(5, 8),
                'projects_count': random.randint(2, 4),
                'courses_count': random.randint(15, 20),
                'skill_proficiency': 'medium'
            },
            # Developing student
            {
                'cgpa': random.uniform(2.5, 3.0),
                'skills_count': random.randint(3, 6),
                'projects_count': random.randint(1, 3),
                'courses_count': random.randint(12, 18),
                'skill_proficiency': 'low'
            }
        ]

        for i in range(count):
            profile = profiles[i % 3]
            s_id = str(uuid4())

            student = {
                's_id': s_id,
                'university_id': university_id,
                'dept_id': dept_id,
                'name': f'Student {i+1}',
                'email': f'student{i+1}@university.edu',
                'batch': random.choice([2021, 2022, 2023, 2024]),
                'semester': random.randint(5, 8),
                'cgpa': round(profile['cgpa'], 2),
                'graduation_year': 2025,
                'is_verified': True,
                'is_profile_complete': True,
                'account_status': 'Active'
            }
            students.append(student)

        return students

    def generate_student_skills(self, student, skill_count, proficiency_level):
        """Generate student skills with varying proficiency"""
        skills = []

        # Select random skills
        selected_skills = random.sample(self.skills_db,
                                       min(skill_count, len(self.skills_db)))

        proficiency_dist = {
            'high': ['Expert', 'Advanced', 'Intermediate'],
            'medium': ['Advanced', 'Intermediate', 'Beginner'],
            'low': ['Intermediate', 'Beginner', 'Beginner']
        }

        for skill in selected_skills:
            proficiency = random.choice(proficiency_dist[proficiency_level])

            skills.append({
                'skill_id': str(uuid4()),
                's_id': student['s_id'],
                'skill_master_id': skill['skill_master_id'],
                'skill_name': skill['name'],
                'proficiency_level': proficiency,
                'test_score': random.uniform(60, 95) if proficiency in ['Advanced', 'Expert'] else random.uniform(40, 70),
                'is_verified': random.choice([True, False]),
                'years_of_experience': random.uniform(0.5, 3.0)
            })

        return skills

    def generate_projects(self, student, count):
        """Generate student projects"""
        project_templates = [
            {
                'title': 'E-commerce Platform',
                'skills': ['Python', 'Django', 'React', 'PostgreSQL', 'AWS']
            },
            {
                'title': 'Machine Learning Prediction Model',
                'skills': ['Python', 'TensorFlow', 'Pandas', 'Data Visualization']
            },
            {
                'title': 'Real-time Chat Application',
                'skills': ['Node.js', 'WebSocket', 'React', 'MongoDB']
            },
            {
                'title': 'Data Analytics Dashboard',
                'skills': ['Python', 'Tableau', 'SQL', 'Data Visualization']
            },
            {
                'title': 'Mobile Banking App',
                'skills': ['React Native', 'Node.js', 'Security', 'API Development']
            },
            {
                'title': 'Cloud Infrastructure Automation',
                'skills': ['AWS', 'Terraform', 'Python', 'Docker']
            }
        ]

        projects = []
        for i in range(count):
            template = random.choice(project_templates)
            p_id = str(uuid4())

            project = {
                'p_id': p_id,
                'std_id': student['s_id'],
                'title': template['title'],
                'description': f'Developed {template["title"]} using modern technologies',
                'start_date': (datetime.now() - timedelta(days=random.randint(180, 720))).date().isoformat(),
                'end_date': (datetime.now() - timedelta(days=random.randint(0, 180))).date().isoformat(),
                'github_link': f'https://github.com/student{i}/project{i}',
                'is_verified': random.choice([True, False]),
                'skills': template['skills']
            }
            projects.append(project)

        return projects

    def generate_courses(self, student, count):
        """Generate student courses"""
        course_templates = [
            {'name': 'Data Structures', 'code': 'CS201', 'credits': 3},
            {'name': 'Algorithms', 'code': 'CS301', 'credits': 3},
            {'name': 'Database Systems', 'code': 'CS401', 'credits': 4},
            {'name': 'Machine Learning', 'code': 'CS501', 'credits': 3},
            {'name': 'Web Development', 'code': 'CS305', 'credits': 3},
            {'name': 'Software Engineering', 'code': 'CS402', 'credits': 4},
            {'name': 'Cloud Computing', 'code': 'CS502', 'credits': 3},
            {'name': 'Data Science', 'code': 'CS601', 'credits': 4},
            {'name': 'Mobile App Development', 'code': 'CS403', 'credits': 3},
            {'name': 'Computer Networks', 'code': 'CS302', 'credits': 3}
        ]

        courses = []
        grade_map = {
            4.0: 'A+', 3.7: 'A', 3.3: 'A-',
            3.0: 'B+', 2.7: 'B', 2.3: 'B-'
        }

        for i in range(count):
            course_template = random.choice(course_templates)
            gpa = random.uniform(student['cgpa'] - 0.5, min(4.0, student['cgpa'] + 0.3))

            courses.append({
                'c_id': str(uuid4()),
                's_id': student['s_id'],
                'course_name': course_template['name'],
                'course_code': course_template['code'],
                'credit_hours': course_template['credits'],
                'gpa': round(gpa, 2),
                'grade': self._gpa_to_grade(gpa),
                'semester_taken': random.randint(1, student['semester']),
                'year_taken': random.randint(2021, 2024),
                'is_verified': True
            })

        return courses

    def _gpa_to_grade(self, gpa):
        """Convert GPA to letter grade"""
        if gpa >= 3.7: return 'A' if gpa < 4.0 else 'A+'
        elif gpa >= 3.3: return 'A-'
        elif gpa >= 3.0: return 'B+'
        elif gpa >= 2.7: return 'B'
        else: return 'B-'

    def generate_jobs(self, company, count=5):
        """Generate diverse job postings"""
        job_templates = [
            {
                'title': 'Junior Software Engineer',
                'skills': ['Python', 'JavaScript', 'SQL', 'Git', 'Problem Solving'],
                'required_levels': ['Intermediate', 'Intermediate', 'Beginner', 'Beginner', 'Intermediate'],
                'cgpa_min': 3.0,
                'experience': '0-1 years',
                'job_type': 'Full-Time'
            },
            {
                'title': 'Data Scientist Intern',
                'skills': ['Python', 'Machine Learning', 'Statistical Analysis', 'Data Visualization', 'Pandas'],
                'required_levels': ['Intermediate', 'Beginner', 'Beginner', 'Intermediate', 'Intermediate'],
                'cgpa_min': 3.2,
                'experience': '0-1 years',
                'job_type': 'Internship'
            },
            {
                'title': 'Full Stack Developer',
                'skills': ['React', 'Node.js', 'MongoDB', 'JavaScript', 'API Development'],
                'required_levels': ['Advanced', 'Intermediate', 'Intermediate', 'Advanced', 'Intermediate'],
                'cgpa_min': 3.0,
                'experience': '1-2 years',
                'job_type': 'Full-Time'
            },
            {
                'title': 'Cloud Engineer',
                'skills': ['AWS', 'Docker', 'Kubernetes', 'Python', 'Linux'],
                'required_levels': ['Intermediate', 'Intermediate', 'Beginner', 'Intermediate', 'Intermediate'],
                'cgpa_min': 3.0,
                'experience': '0-2 years',
                'job_type': 'Full-Time'
            },
            {
                'title': 'ML Engineer',
                'skills': ['Python', 'TensorFlow', 'Deep Learning', 'Machine Learning', 'Data Science'],
                'required_levels': ['Advanced', 'Intermediate', 'Intermediate', 'Advanced', 'Intermediate'],
                'cgpa_min': 3.3,
                'experience': '1-3 years',
                'job_type': 'Full-Time'
            }
        ]

        jobs = []
        for template in job_templates[:count]:
            j_id = str(uuid4())

            job = {
                'j_id': j_id,
                'company_id': company['company_id'],
                'title': template['title'],
                'description': f'{template["title"]} position requiring expertise in modern technologies',
                'job_type': template['job_type'],
                'work_mode': random.choice(['Remote', 'Onsite', 'Hybrid']),
                'salary_range_min': random.randint(40000, 60000),
                'salary_range_max': random.randint(70000, 100000),
                'experience_required': template['experience'],
                'eligible_batches': [2021, 2022, 2023, 2024],
                'eligible_departments': ['Computer Science', 'Software Engineering', 'Data Science'],
                'eligible_cgpa_min': template['cgpa_min'],
                'status': 'Open',
                'application_deadline': (datetime.now() + timedelta(days=30)).isoformat(),
                'required_skills': []
            }

            # Add skills
            for i, skill_name in enumerate(template['skills']):
                skill = next((s for s in self.skills_db if s['name'] == skill_name), None)
                if skill:
                    job['required_skills'].append({
                        'job_skill_id': str(uuid4()),
                        'j_id': j_id,
                        'skill_master_id': skill['skill_master_id'],
                        'skill_name': skill_name,
                        'required_level': template['required_levels'][i],
                        'is_mandatory': i < 3,  # First 3 are mandatory
                        'weight': 1.5 if i < 3 else 1.0
                    })

            jobs.append(job)

        return jobs

    def generate_complete_dataset(self):
        """Generate complete dataset for testing"""
        print("🚀 Generating demo data for XAI Job Matching...\n")

        # Generate base data
        universities = self.generate_universities(1)
        uni = universities[0]
        print(f"✅ Generated {len(universities)} university")

        departments = self.generate_departments(uni['university_id'])
        dept = departments[0]
        print(f"✅ Generated {len(departments)} departments")

        # Generate students with varying profiles
        students = []
        all_student_skills = []
        all_projects = []
        all_courses = []

        profiles = [
            {'count': 3, 'skills': 10, 'projects': 5, 'courses': 20, 'level': 'high'},
            {'count': 4, 'skills': 7, 'projects': 3, 'courses': 18, 'level': 'medium'},
            {'count': 3, 'skills': 4, 'projects': 2, 'courses': 15, 'level': 'low'}
        ]

        for profile in profiles:
            batch_students = self.generate_students(uni['university_id'], dept['dept_id'], profile['count'])

            for student in batch_students:
                students.append(student)

                # Generate skills
                skills = self.generate_student_skills(student, profile['skills'], profile['level'])
                all_student_skills.extend(skills)

                # Generate projects
                projects = self.generate_projects(student, profile['projects'])
                all_projects.extend(projects)

                # Generate courses
                courses = self.generate_courses(student, profile['courses'])
                all_courses.extend(courses)

        print(f"✅ Generated {len(students)} students with diverse profiles")
        print(f"   - {len(all_student_skills)} student skills")
        print(f"   - {len(all_projects)} projects")
        print(f"   - {len(all_courses)} courses")

        # Generate companies and jobs
        companies = []
        all_jobs = []

        for company_data in self.companies[:3]:
            company_id = str(uuid4())
            company = {
                'company_id': company_id,
                'name': company_data['name'],
                'industry': company_data['industry'],
                'size': company_data['size'],
                'is_verified': True
            }
            companies.append(company)

            jobs = self.generate_jobs(company, 5)
            all_jobs.extend(jobs)

        print(f"✅ Generated {len(companies)} companies")
        print(f"✅ Generated {len(all_jobs)} job postings")

        return {
            'universities': universities,
            'departments': departments,
            'students': students,
            'student_skills': all_student_skills,
            'projects': all_projects,
            'courses': all_courses,
            'skill_master': self.skills_db,
            'companies': companies,
            'jobs': all_jobs
        }

    def export_to_sql(self, dataset, filename='demo_data.sql'):
        """Export dataset to SQL insert statements"""
        with open(filename, 'w') as f:
            # Write header
            f.write("-- ============================================\n")
            f.write("-- DEMO DATA FOR XAI JOB MATCHING TESTING\n")
            f.write("-- ============================================\n\n")

            # Write each table
            self._write_sql_inserts(f, 'University', dataset['universities'])
            self._write_sql_inserts(f, 'Department', dataset['departments'])
            self._write_sql_inserts(f, 'Skill_Master', dataset['skill_master'])
            self._write_sql_inserts(f, 'Student', dataset['students'])
            self._write_sql_inserts(f, 'Student_Skills', dataset['student_skills'])
            self._write_sql_inserts(f, 'Projects', dataset['projects'])
            self._write_sql_inserts(f, 'Courses', dataset['courses'])
            self._write_sql_inserts(f, 'Company', dataset['companies'])

            # Jobs with special handling for required_skills
            for job in dataset['jobs']:
                skills = job.pop('required_skills')
                self._write_sql_insert(f, 'Jobs', job)
                for skill in skills:
                    self._write_sql_insert(f, 'Job_Skills', skill)

        print(f"\n💾 Exported to {filename}")

    def _write_sql_inserts(self, f, table_name, records):
        """Write SQL INSERT statements for a table"""
        f.write(f"\n-- {table_name}\n")
        for record in records:
            self._write_sql_insert(f, table_name, record)

    def _write_sql_insert(self, f, table_name, record):
        """Write single SQL INSERT statement"""
        columns = ', '.join(record.keys())
        values = ', '.join([self._format_value(v) for v in record.values()])
        f.write(f"INSERT INTO {table_name} ({columns}) VALUES ({values});\n")

    def _format_value(self, value):
        """Format value for SQL"""
        if value is None:
            return 'NULL'
        elif isinstance(value, str):
            return f"'{value.replace('\'', '\'\'')}'"
        elif isinstance(value, bool):
            return 'TRUE' if value else 'FALSE'
        elif isinstance(value, (list, dict)):
            return f"'{json.dumps(value)}'"
        else:
            return str(value)

    def export_to_json(self, dataset, filename='demo_data.json'):
        """Export dataset to JSON"""
        with open(filename, 'w') as f:
            json.dump(dataset, f, indent=2, default=str)
        print(f"💾 Exported to {filename}")


# Generate demo data
if __name__ == "__main__":
    generator = DemoDataGenerator()
    dataset = generator.generate_complete_dataset()

    # Export to both formats
    generator.export_to_json(dataset)
    generator.export_to_sql(dataset)

    # Print summary
    print("\n" + "="*50)
    print("📊 DATASET SUMMARY")
    print("="*50)
    print(f"Students: {len(dataset['students'])}")
    print(f"  - High performers: 3 students (CGPA 3.5-4.0)")
    print(f"  - Average performers: 4 students (CGPA 3.0-3.5)")
    print(f"  - Developing: 3 students (CGPA 2.5-3.0)")
    print(f"\nSkills Master: {len(dataset['skill_master'])} skills")
    print(f"Student Skills: {len(dataset['student_skills'])} skill entries")
    print(f"Projects: {len(dataset['projects'])} projects")
    print(f"Courses: {len(dataset['courses'])} course records")
    print(f"Companies: {len(dataset['companies'])} companies")
    print(f"Jobs: {len(dataset['jobs'])} job postings")
    print("\n✨ Data generation complete!")