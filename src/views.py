from flask import abort, render_template
from models import courses

def index():
    return render_template('index.html')

def course(course_id):
    # IDs are 1-based positions in the courses list
    if not 1 <= course_id <= len(courses):
        abort(404)
    return render_template('course.html', course=courses[course_id - 1])
