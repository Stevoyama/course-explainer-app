import re

from flask import abort, render_template, request
from models import contact_info, courses

def index():
    return render_template('index.html', courses=courses)

def course(course_id):
    # IDs are 1-based positions in the courses list
    if not 1 <= course_id <= len(courses):
        abort(404)
    return render_template('course.html', course=courses[course_id - 1])

EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
FIELD_LIMITS = {'name': 100, 'email': 254, 'address': 1000}
ADDRESS_MIN_LENGTH = 10


def validate_contact_form(form):
    """Return (values, errors) for the contact form; errors maps field -> message."""
    values = {field: form.get(field, '').strip() for field in FIELD_LIMITS}
    errors = {}
    if not values['name']:
        errors['name'] = 'Please enter your name'
    if not EMAIL_RE.match(values['email']):
        errors['email'] = 'Please enter a valid email address'
    if len(values['address']) < ADDRESS_MIN_LENGTH:
        errors['address'] = f'Please enter your address (minimum {ADDRESS_MIN_LENGTH} characters)'
    for field, limit in FIELD_LIMITS.items():
        if field not in errors and len(values[field]) > limit:
            errors[field] = f'Please keep this under {limit} characters'
    return values, errors


def contact():
    # Only link out to https URLs, so a bad value (e.g. "javascript:") is never rendered
    social_links = [
        link for link in contact_info.get('social_links', [])
        if isinstance(link.get('url'), str) and link['url'].startswith('https://')
    ]
    values, errors, sent = {}, {}, False
    if request.method == 'POST':
        values, errors = validate_contact_form(request.form)
        if not errors:
            # No persistence yet: acknowledge the message and clear the form.
            sent, values = True, {}
    return render_template(
        'contact.html',
        contact=contact_info,
        social_links=social_links,
        values=values,
        errors=errors,
        sent=sent,
        address_min_length=ADDRESS_MIN_LENGTH,
        limits=FIELD_LIMITS,
    ), (400 if errors else 200)
