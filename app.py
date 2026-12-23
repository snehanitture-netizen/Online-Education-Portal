import os
import sqlite3
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from flask_wtf import FlaskForm, CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash
from wtforms import EmailField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length


BASE_DIR = Path(__file__).resolve().parent
DATABASE = Path(os.environ.get("PORTAL_DATABASE", BASE_DIR / "instance" / "portal.db"))

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", "local-development-key-change-before-deploying"),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)
CSRFProtect(app)

COURSES = [
    {"slug": "java-foundations", "title": "Java Foundations", "category": "Java", "level": "Beginner", "length": "8 weeks", "description": "Build a strong base in syntax, object-oriented thinking, and the JVM.", "glyph": "J", "tone": "moss", "tag": "CORE"},
    {"slug": "modern-java-spring", "title": "Modern Java & Spring Boot", "category": "Java", "level": "Intermediate", "length": "10 weeks", "description": "Create production-minded APIs with modern Java and Spring Boot.", "glyph": "<> ", "tone": "coral", "tag": "BACKEND"},
    {"slug": "python-foundations", "title": "Python: From Zero to Useful", "category": "Python", "level": "Beginner", "length": "6 weeks", "description": "Learn expressive Python through automation, data, and small projects.", "glyph": "Py", "tone": "sun", "tag": "POPULAR"},
    {"slug": "python-data-science", "title": "Data Science with Python", "category": "Python", "level": "Intermediate", "length": "9 weeks", "description": "Explore data wrangling, visualization, and practical machine learning.", "glyph": "{ }", "tone": "blue", "tag": "DATA"},
    {"slug": "native-c-memory", "title": "Native C & Memory", "category": "Native C", "level": "Intermediate", "length": "8 weeks", "description": "Understand pointers, memory, compilation, and systems-level debugging.", "glyph": "C", "tone": "ink", "tag": "SYSTEMS"},
    {"slug": "javascript-essentials", "title": "JavaScript Essentials", "category": "JavaScript", "level": "Beginner", "length": "6 weeks", "description": "Get fluent with modern JavaScript, the DOM, and asynchronous code.", "glyph": "JS", "tone": "sun", "tag": "CORE"},
    {"slug": "react-components", "title": "React & Component Design", "category": "JavaScript", "level": "Intermediate", "length": "8 weeks", "description": "Build interactive interfaces with React, state, and reusable components.", "glyph": "⚛", "tone": "blue", "tag": "FRONTEND"},
    {"slug": "node-express-apis", "title": "Node.js & Express APIs", "category": "JavaScript", "level": "Intermediate", "length": "7 weeks", "description": "Take JavaScript to the server and design clean REST APIs with Node.", "glyph": "N", "tone": "moss", "tag": "BACKEND"},
    {"slug": "typescript-practice", "title": "TypeScript in Practice", "category": "JavaScript", "level": "Intermediate", "length": "5 weeks", "description": "Add confident types to JavaScript apps and scale them with clarity.", "glyph": "TS", "tone": "coral", "tag": "TYPES"},
]

COURSE_MATERIALS = {
    "java-foundations": {
        "topics": [
            {"title": "Set up Java and run your first program", "detail": "Install a JDK, use the compiler, and understand the edit-compile-run loop."},
            {"title": "Types, variables, and control flow", "detail": "Work with primitives, strings, conditions, loops, and methods."},
            {"title": "Classes and object-oriented design", "detail": "Model ideas with classes, objects, constructors, and encapsulation."},
            {"title": "Collections and generics", "detail": "Choose lists, maps, and sets; write reusable code with generic types."},
            {"title": "Exceptions, files, and testing", "detail": "Handle errors, read and write files, and test behavior with JUnit."},
            {"title": "Capstone: command-line library", "detail": "Combine classes, collections, and tests in a small catalog application."},
        ],
        "resources": [
            {"label": "Dev.java: learn Java", "url": "https://dev.java/learn/"},
            {"label": "The Java Tutorials", "url": "https://docs.oracle.com/javase/tutorial/"},
            {"label": "Exercism Java practice track", "url": "https://exercism.org/tracks/java"},
        ],
    },
    "modern-java-spring": {
        "topics": [
            {"title": "Modern Java language features", "detail": "Use records, pattern matching, streams, and contemporary collection APIs."},
            {"title": "Build a Spring Boot application", "detail": "Create a project, configure dependencies, and understand application startup."},
            {"title": "REST controllers and request validation", "detail": "Design resource-oriented endpoints and validate incoming data."},
            {"title": "Persistence with Spring Data", "detail": "Map entities, use repositories, and manage database changes."},
            {"title": "Testing and error handling", "detail": "Test service and web layers; return consistent API errors."},
            {"title": "Capstone: course catalog API", "detail": "Deliver a documented API with CRUD operations and integration tests."},
        ],
        "resources": [
            {"label": "Spring Guides", "url": "https://spring.io/guides"},
            {"label": "Spring Boot reference documentation", "url": "https://docs.spring.io/spring-boot/index.html"},
            {"label": "Dev.java: Java language updates", "url": "https://dev.java/learn/"},
        ],
    },
    "python-foundations": {
        "topics": [
            {"title": "Python setup and first steps", "detail": "Run scripts, use the REPL, and work with variables and basic expressions."},
            {"title": "Strings, collections, and control flow", "detail": "Process text and data with lists, dictionaries, loops, and conditions."},
            {"title": "Functions and useful modules", "detail": "Break problems into functions and use Python's standard library."},
            {"title": "Files, exceptions, and packages", "detail": "Read and write files, handle errors, and organize reusable code."},
            {"title": "Testing and debugging", "detail": "Write focused tests and inspect failures with tracebacks and a debugger."},
            {"title": "Capstone: personal task tracker", "detail": "Build a tested command-line tool that saves and searches tasks."},
        ],
        "resources": [
            {"label": "Python tutorial", "url": "https://docs.python.org/3/tutorial/"},
            {"label": "Automate the Boring Stuff with Python", "url": "https://automatetheboringstuff.com/"},
            {"label": "Exercism Python practice track", "url": "https://exercism.org/tracks/python"},
        ],
    },
    "python-data-science": {
        "topics": [
            {"title": "Notebook workflow and NumPy", "detail": "Explore data interactively and work with arrays and vectorized operations."},
            {"title": "Load and clean data with pandas", "detail": "Read tabular data, handle missing values, and reshape data frames."},
            {"title": "Explore and communicate findings", "detail": "Summarize distributions and build clear charts with Matplotlib."},
            {"title": "Prepare features for modeling", "detail": "Split datasets, encode categories, and scale numeric features."},
            {"title": "Train and evaluate a model", "detail": "Build a scikit-learn pipeline and assess it with appropriate metrics."},
            {"title": "Capstone: an end-to-end data study", "detail": "Document a question, analysis, model, and limitations in a notebook."},
        ],
        "resources": [
            {"label": "pandas getting started", "url": "https://pandas.pydata.org/docs/getting_started/index.html"},
            {"label": "Jupyter documentation", "url": "https://docs.jupyter.org/en/latest/"},
            {"label": "scikit-learn getting started", "url": "https://scikit-learn.org/stable/getting_started.html"},
        ],
    },
    "native-c-memory": {
        "topics": [
            {"title": "Compile and inspect a C program", "detail": "Use a compiler, warnings, header files, and the build-run-debug cycle."},
            {"title": "Pointers, arrays, and strings", "detail": "Trace addresses and values; understand how arrays and C strings behave."},
            {"title": "Dynamic memory and ownership", "detail": "Allocate and release memory safely with malloc, calloc, realloc, and free."},
            {"title": "Structs and data structures", "detail": "Compose records and implement linked structures with clear ownership rules."},
            {"title": "Files, processes, and diagnostics", "detail": "Work with file streams and use compiler warnings and memory tools."},
            {"title": "Capstone: a native text index", "detail": "Build a small file indexer and validate it with tests and sanitizers."},
        ],
        "resources": [
            {"label": "Beej's Guide to C Programming", "url": "https://beej.us/guide/bgc/"},
            {"label": "cppreference: C language", "url": "https://en.cppreference.com/w/c"},
            {"label": "GNU C Library manual", "url": "https://www.gnu.org/software/libc/manual/"},
        ],
    },
    "javascript-essentials": {
        "topics": [
            {"title": "Values, variables, and functions", "detail": "Use modern syntax, understand scope, and write small pure functions."},
            {"title": "Objects, arrays, and iteration", "detail": "Transform data with object and array methods and destructuring."},
            {"title": "The browser and the DOM", "detail": "Respond to user events and update accessible page content."},
            {"title": "Asynchronous JavaScript", "detail": "Use promises, async functions, and fetch for network requests."},
            {"title": "Modules and error handling", "detail": "Split code into modules and handle expected failures clearly."},
            {"title": "Capstone: interactive study planner", "detail": "Create a small browser app with saved items and dynamic filtering."},
        ],
        "resources": [
            {"label": "MDN JavaScript Guide", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide"},
            {"label": "JavaScript.info: The Modern JavaScript Tutorial", "url": "https://javascript.info/"},
            {"label": "Exercism JavaScript practice track", "url": "https://exercism.org/tracks/javascript"},
        ],
    },
    "react-components": {
        "topics": [
            {"title": "Components, JSX, and props", "detail": "Compose a UI from small components and pass data through props."},
            {"title": "State and user interactions", "detail": "Model changing UI with state and respond to events."},
            {"title": "Lists, forms, and component design", "detail": "Render collections, build controlled forms, and reuse patterns."},
            {"title": "Effects and data fetching", "detail": "Synchronize with external systems and handle loading and error states."},
            {"title": "Accessibility and testing", "detail": "Use semantic markup and verify behavior with component tests."},
            {"title": "Capstone: searchable reading list", "detail": "Build a responsive app with reusable components and persistent state."},
        ],
        "resources": [
            {"label": "React: Learn", "url": "https://react.dev/learn"},
            {"label": "React reference", "url": "https://react.dev/reference/react"},
            {"label": "Vite getting started", "url": "https://vite.dev/guide/"},
        ],
    },
    "node-express-apis": {
        "topics": [
            {"title": "Node.js runtime and modules", "detail": "Run JavaScript on the server and organize code with modules."},
            {"title": "HTTP fundamentals and Express", "detail": "Handle requests, responses, routing, and middleware."},
            {"title": "Design REST endpoints", "detail": "Choose resource paths, status codes, and consistent JSON formats."},
            {"title": "Validation and persistence", "detail": "Validate input and connect the service to a database."},
            {"title": "Testing and API documentation", "detail": "Test routes and describe request and response contracts."},
            {"title": "Capstone: notes service", "detail": "Deliver a tested API with filtering, validation, and clear documentation."},
        ],
        "resources": [
            {"label": "Node.js documentation", "url": "https://nodejs.org/en/learn"},
            {"label": "Express documentation", "url": "https://expressjs.com/en/guide/routing.html"},
            {"label": "npm documentation", "url": "https://docs.npmjs.com/"},
        ],
    },
    "typescript-practice": {
        "topics": [
            {"title": "Types, inference, and annotations", "detail": "Read inferred types and add annotations where they clarify intent."},
            {"title": "Unions, narrowing, and control flow", "detail": "Represent alternatives and safely refine values before using them."},
            {"title": "Objects, generics, and reusable types", "detail": "Model structured data and write flexible generic functions."},
            {"title": "Modules and project configuration", "detail": "Configure a TypeScript project and understand its compile-time checks."},
            {"title": "Typed APIs and runtime validation", "detail": "Type external data carefully and validate it at runtime boundaries."},
            {"title": "Capstone: typed utility library", "detail": "Build and test a small reusable package with a stable public API."},
        ],
        "resources": [
            {"label": "The TypeScript Handbook", "url": "https://www.typescriptlang.org/docs/handbook/intro.html"},
            {"label": "TypeScript Playground", "url": "https://www.typescriptlang.org/play"},
            {"label": "TypeScript project configuration", "url": "https://www.typescriptlang.org/tsconfig/"},
        ],
    },
}


def get_db():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_db():
    with get_db() as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )"""
        )


class RegisterForm(FlaskForm):
    name = StringField("Full name", validators=[DataRequired(), Length(min=2, max=80)])
    email = EmailField("Email address", validators=[DataRequired(), Email(), Length(max=254)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8, max=128)])
    confirm_password = PasswordField(
        "Confirm password", validators=[DataRequired(), EqualTo("password", message="Passwords must match.")]
    )
    submit = SubmitField("Create account")


class LoginForm(FlaskForm):
    email = EmailField("Email address", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Log in")


@app.context_processor
def inject_user():
    return {"current_user": session.get("user_name")}


@app.get("/")
def index():
    category = request.args.get("category", "All")
    query = request.args.get("q", "").strip()
    courses = COURSES
    if category != "All":
        courses = [course for course in courses if course["category"] == category]
    if query:
        needle = query.casefold()
        courses = [
            course for course in courses
            if needle in course["title"].casefold()
            or needle in course["description"].casefold()
            or needle in course["category"].casefold()
        ]
    return render_template("index.html", courses=courses, categories=["All", "Java", "Python", "Native C", "JavaScript"], active_category=category, query=query)


@app.get("/courses/<slug>")
def course_detail(slug):
    course = next((course for course in COURSES if course["slug"] == slug), None)
    if course is None:
        abort(404)
    return render_template("course.html", course=course, materials=COURSE_MATERIALS[slug])


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("index"))
    form = RegisterForm()
    if form.validate_on_submit():
        name = form.name.data.strip()
        email = form.email.data.strip().casefold()
        try:
            with get_db() as connection:
                cursor = connection.execute(
                    "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                    (name, email, generate_password_hash(form.password.data)),
                )
                session.clear()
                session["user_id"] = cursor.lastrowid
                session["user_name"] = name
            flash("Your learning account is ready.", "success")
            return redirect(url_for("index"))
        except sqlite3.IntegrityError:
            form.email.errors.append("An account with this email already exists.")
    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("index"))
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().casefold()
        with get_db() as connection:
            user = connection.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], form.password.data):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            flash("Welcome back. Your next lesson is waiting.", "success")
            return redirect(url_for("index"))
        flash("Email or password is incorrect.", "error")
    return render_template("login.html", form=form)


@app.post("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))


initialize_db()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")