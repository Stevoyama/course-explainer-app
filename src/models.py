class Course:
    def __init__(self, title, description, instructor, duration):
        self.title = title
        self.description = description
        self.instructor = instructor
        self.duration = duration

    def __repr__(self):
        return f"<Course {self.title} by {self.instructor}>"

courses = [
    Course("Introduction to Python", "Learn the basics of Python programming.", "John Doe", "4 weeks"),
    Course("Web Development with Flask", "Build web applications using Flask.", "Jane Smith", "6 weeks"),
    Course("Data Science Fundamentals", "An introduction to data science concepts and tools.", "Alice Johnson", "8 weeks"),
    Course("Go Programming", "Learn Go (Golang) for building fast, concurrent applications.", "Bob Williams", "5 weeks"),
]

# Placeholder contact details shown on /contact. Replace these with real values.
# "icon" picks the inline SVG drawn next to the link (twitter, linkedin or github).
contact_info = {
    "intro": "We'd love to hear from you! Fill out the form below to get in touch with our team, or connect with us on social media.",
    "social_links": [
        {"label": "Twitter", "url": "https://twitter.com/example", "icon": "twitter"},
        {"label": "LinkedIn", "url": "https://www.linkedin.com/company/example", "icon": "linkedin"},
        {"label": "GitHub", "url": "https://github.com/example", "icon": "github"},
    ],
}
