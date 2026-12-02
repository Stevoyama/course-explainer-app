import unittest
import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from app import app
from models import contact_info, courses

class AppTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_index(self):
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Welcome to the Course Explainer', response.data)

    def test_index_lists_course_titles(self):
        response = self.app.get('/')
        self.assertEqual(response.data.count(b'<html'), 1)
        self.assertNotIn('Course 1', response.text)
        for course_id, course in enumerate(courses, start=1):
            with self.subTest(course_id=course_id):
                self.assertIn(f'<a href="/course/{course_id}">{course.title}</a>', response.text)

    def test_index_course_cards(self):
        response = self.app.get('/')
        self.assertIn('<ul class="course-grid">', response.text)
        self.assertEqual(response.text.count('<li class="course-card">'), len(courses))
        self.assertIn(f'{len(courses)} courses</span>', response.text)
        for course_id, course in enumerate(courses, start=1):
            with self.subTest(course_id=course_id):
                self.assertIn(f'>{course_id:02d}</span>', response.text)
                self.assertIn(f'<p class="course-card-desc">{course.description}</p>', response.text)
                self.assertIn(f'<dt>Instructor</dt><dd>{course.instructor}</dd>', response.text)
                self.assertIn(f'<dt>Duration</dt><dd>{course.duration}</dd>', response.text)

    def test_index_empty_courses(self):
        saved = courses[:]
        courses.clear()
        try:
            response = self.app.get('/')
        finally:
            courses.extend(saved)
        self.assertEqual(response.status_code, 200)
        self.assertIn('No courses are available right now.', response.text)
        self.assertIn('0 courses</span>', response.text)
        self.assertNotIn('course-grid', response.text)

    def test_index_single_course_count_is_singular(self):
        saved = courses[:]
        del courses[1:]
        try:
            response = self.app.get('/')
        finally:
            courses[:] = saved
        self.assertIn('1 course</span>', response.text)

    def test_go_course_exists(self):
        self.assertIn('Go Programming', [c.title for c in courses])
        response = self.app.get('/')
        self.assertIn('Go Programming', response.text)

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

    VALID_FORM = {'name': 'Ada Lovelace', 'email': 'ada@example.com', 'address': '12 Analytical Engine Road'}

    def test_contact_page(self):
        response = self.app.get('/contact')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.count(b'<html'), 1)
        self.assertIn('<title>Contact Us - Course Explainer</title>', response.text)
        self.assertIn('<form class="contact-form" method="post" action="/contact"', response.text)
        for field in ('name', 'email', 'address'):
            self.assertIn(f'id="contact-{field}" name="{field}"', response.text)
        self.assertIn('placeholder="Enter your full name"', response.text)
        self.assertIn('placeholder="your.email@example.com"', response.text)
        self.assertIn('<textarea id="contact-address"', response.text)
        self.assertIn('Send Message</button>', response.text)
        self.assertNotIn('field-error', response.text)
        self.assertNotIn('is-invalid', response.text)

    def test_contact_empty_submit_shows_all_errors(self):
        response = self.app.post('/contact', data={})
        self.assertEqual(response.status_code, 400)
        self.assertIn('Please enter your name', response.text)
        self.assertIn('Please enter a valid email address', response.text)
        self.assertIn('Please enter your address (minimum 10 characters)', response.text)
        self.assertEqual(response.text.count('class="is-invalid" aria-invalid="true"'), 3)
        self.assertIn('aria-describedby="contact-email-error"', response.text)

    def test_contact_field_validation(self):
        cases = {
            'name': ('   ', 'Please enter your name'),
            'email': ('not-an-email', 'Please enter a valid email address'),
            'address': ('short', 'Please enter your address (minimum 10 characters)'),
        }
        for field, (bad_value, message) in cases.items():
            with self.subTest(field=field):
                data = dict(self.VALID_FORM, **{field: bad_value})
                response = self.app.post('/contact', data=data)
                self.assertEqual(response.status_code, 400)
                self.assertIn(message, response.text)
                self.assertEqual(response.text.count('field-error'), 1)

    def test_contact_rejects_overlong_values(self):
        response = self.app.post('/contact', data=dict(self.VALID_FORM, name='x' * 101))
        self.assertEqual(response.status_code, 400)
        self.assertIn('Please keep this under 100 characters', response.text)

    def test_contact_invalid_submit_keeps_values_escaped(self):
        data = dict(self.VALID_FORM, email='bad', name='<b>Ada</b>')
        response = self.app.post('/contact', data=data)
        self.assertIn('value="&lt;b&gt;Ada&lt;/b&gt;"', response.text)
        self.assertNotIn('<b>Ada</b>', response.text)
        self.assertIn('12 Analytical Engine Road</textarea>', response.text)

    def test_contact_valid_submit(self):
        response = self.app.post('/contact', data=self.VALID_FORM)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Thanks for getting in touch!", response.text)
        self.assertNotIn('field-error', response.text)
        self.assertNotIn('Ada Lovelace', response.text)

    def test_contact_social_links(self):
        response = self.app.get('/contact')
        self.assertIn('Follow Us', response.text)
        self.assertEqual([l['label'] for l in contact_info['social_links']], ['Twitter', 'LinkedIn', 'GitHub'])
        for link in contact_info['social_links']:
            with self.subTest(label=link['label']):
                self.assertIn(f'<a href="{link["url"]}" target="_blank" rel="noopener noreferrer">', response.text)
                self.assertIn(f'</svg>{link["label"]}<span class="visually-hidden">', response.text)

    def test_contact_skips_non_https_social_links(self):
        bad = {'label': 'Evil', 'url': 'javascript:alert(1)', 'icon': 'github'}
        contact_info['social_links'].append(bad)
        try:
            response = self.app.get('/contact')
        finally:
            contact_info['social_links'].remove(bad)
        self.assertNotIn('javascript:', response.text)
        self.assertNotIn('Evil', response.text)

    def test_contact_hides_follow_us_without_links(self):
        saved = contact_info['social_links']
        contact_info['social_links'] = []
        try:
            response = self.app.get('/contact')
        finally:
            contact_info['social_links'] = saved
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('Follow Us', response.text)
        self.assertIn('Send Message', response.text)

    def test_nav_links_to_contact(self):
        for path in ('/', '/course/1', '/contact'):
            with self.subTest(path=path):
                self.assertIn('href="/contact"', self.app.get(path).text)
        self.assertIn('aria-current="page">Contact', self.app.get('/contact').text)
        self.assertNotIn('aria-current', self.app.get('/').text)

    def test_unknown_contact_path_returns_404(self):
        for path in ('/contact/extra', '/contact/'):
            with self.subTest(path=path):
                self.assertEqual(self.app.get(path).status_code, 404)

if __name__ == '__main__':
    unittest.main()