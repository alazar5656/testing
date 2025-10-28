# Online Examination System

A comprehensive web-based examination platform built with Django and Bootstrap, featuring secure online exams, real-time monitoring, and detailed analytics.

## Features

### For Students
- **User Registration & Authentication**: Secure account creation with profile management
- **Exam Dashboard**: View available exams, upcoming tests, and performance statistics
- **Online Exam Interface**: Take exams with timer, question navigation, and auto-save
- **Results & Analytics**: View detailed results, grades, and performance trends
- **Mobile Responsive**: Take exams on any device

### For Teachers
- **Exam Creation**: Create comprehensive exams with multiple question types
- **Question Bank**: Manage reusable questions across different exams
- **Student Management**: Track student enrollments and performance
- **Results Analysis**: Detailed analytics and reporting tools
- **Grading System**: Automatic and manual grading options

### For Administrators
- **User Management**: Manage students, teachers, and system settings
- **System Analytics**: Platform-wide statistics and performance metrics
- **Content Management**: Oversee all exams, questions, and results
- **Security Features**: Monitor exam integrity and prevent cheating

## Technical Features

- **Secure Exam Environment**: Anti-cheating mechanisms and session monitoring
- **Real-time Timer**: Automatic submission when time expires
- **Question Types**: Multiple choice, True/False, Short answer, Essay questions
- **Randomization**: Randomize questions and answer choices
- **Auto-save**: Prevent data loss with automatic answer saving
- **Detailed Reporting**: Comprehensive analytics and export functionality

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup Instructions

1. **Extract the project files**
   ```bash
   unzip exam_system.zip
   cd exam_system
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run database migrations**
   ```bash
   python manage.py migrate
   ```

4. **Create a superuser (admin)**
   ```bash
   python manage.py createsuperuser
   ```

5. **Start the development server**
   ```bash
   python manage.py runserver
   ```

6. **Access the application**
   - Open your browser and go to `http://127.0.0.1:8000/`
   - Admin panel: `http://127.0.0.1:8000/admin/`

## Default Pages and URLs

The system includes 30+ pages covering all functionality:

### Public Pages
- Home page (`/`)
- About us (`/about/`)
- Contact (`/contact/`)
- FAQ (`/faq/`)
- Help Center (`/help/`)
- Privacy Policy (`/privacy/`)
- Terms of Service (`/terms/`)

### Authentication
- User Registration (`/accounts/register/`)
- Login (`/accounts/login/`)
- Profile Management (`/accounts/profile/`)
- Password Change (`/accounts/password/change/`)

### Student Portal
- Student Dashboard (`/student/dashboard/`)
- Available Exams (`/student/exams/`)
- Take Exam (`/student/exams/<id>/take/`)
- My Results (`/student/results/`)
- Exam History (`/student/history/`)

### Teacher Portal
- Teacher Dashboard (`/teacher/dashboard/`)
- My Exams (`/teacher/exams/`)
- Create Exam (`/teacher/exams/create/`)
- Manage Questions (`/teacher/exams/<id>/questions/`)
- View Results (`/teacher/results/`)
- Analytics (`/teacher/analytics/`)

### Admin Features
- Complete Django admin interface
- User management
- Exam and question management
- Results and statistics

## Usage Guide

### For Students
1. Register an account with user type "Student"
2. Complete your profile information
3. Browse available exams from your dashboard
4. Enroll in exams you want to take
5. Take exams during the scheduled time
6. View your results and track your progress

### For Teachers
1. Register an account with user type "Teacher"
2. Complete your profile with teaching credentials
3. Create subjects and exams
4. Add questions to your exams
5. Set exam schedules and publish
6. Monitor student performance and provide feedback

### For Administrators
1. Access the admin panel with superuser credentials
2. Manage users, subjects, and system settings
3. Monitor platform usage and statistics
4. Handle user support and system maintenance

## Security Features

- **User Authentication**: Secure login system with session management
- **Exam Integrity**: Timer controls and automatic submission
- **Data Protection**: Encrypted passwords and secure data handling
- **Access Control**: Role-based permissions for different user types
- **Audit Trail**: Comprehensive logging of all user activities

## Technology Stack

- **Backend**: Django 5.2.6 (Python web framework)
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5.3
- **Database**: SQLite (default), supports PostgreSQL, MySQL
- **UI Framework**: Bootstrap with custom styling
- **Icons**: Font Awesome 6.4
- **Charts**: Chart.js for analytics visualization

## File Structure

```
exam_system/
├── exam_system/          # Main project settings
├── accounts/             # User management app
├── exams/               # Exam management app
├── results/             # Results and analytics app
├── student/             # Student-specific views
├── teacher/             # Teacher-specific views
├── templates/           # HTML templates
├── static/              # CSS, JS, images
├── media/               # User uploads
├── requirements.txt     # Python dependencies
└── manage.py           # Django management script
```

## Customization

The system is highly customizable:

- **Themes**: Modify CSS files in `static/css/`
- **Templates**: Update HTML templates in `templates/`
- **Settings**: Configure in `exam_system/settings.py`
- **Models**: Extend database models in respective apps
- **Business Logic**: Modify views and forms as needed

## Support

For questions or issues:
- Check the FAQ page within the application
- Review the Help Center documentation
- Contact system administrators through the contact form

## License

This project is created for educational and demonstration purposes. Feel free to modify and use according to your needs.

---

**Note**: This is a complete, functional examination system with all major features implemented. The system includes proper security measures, user management, and a comprehensive admin interface for managing all aspects of online examinations.