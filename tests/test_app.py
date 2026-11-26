import unittest
import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from app import app
from models import courses

class AppTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_index(self):
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Welcome to the Course Explainer', response.data)

    def test_course(self):
        response = self.app.get('/course/1')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Course Details', response.data)
        self.assertNotIn(b'...existing code...', response.data)
        self.assertEqual(response.data.count(b'<html'), 1)

    def test_course_shows_matching_course(self):
        for course_id, course in enumerate(courses, start=1):
            with self.subTest(course_id=course_id):
                response = self.app.get(f'/course/{course_id}')
                self.assertEqual(response.status_code, 200)
                for value in (course.title, course.description, course.instructor, course.duration):
                    self.assertIn(value, response.text)

    def test_unknown_course_returns_404(self):
        for course_id in ('0', '-1', str(len(courses) + 1), 'abc'):
            with self.subTest(course_id=course_id):
                response = self.app.get(f'/course/{course_id}')
                self.assertEqual(response.status_code, 404)

if __name__ == '__main__':
    unittest.main()