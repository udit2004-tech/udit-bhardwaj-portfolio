"""Original blog articles for the portfolio.

Each article is a simple dictionary. To add a new built-in article, copy one
block, change the slug/title/body, and restart the app. Articles added from
the admin dashboard are stored in the database and merged with these.
Body text: blank lines separate paragraphs. A block starting with "CODE:"
is rendered as a code block.
"""

ARTICLES = [
    {
        "slug": "python-variables-input-trap",
        "title": "Python Variables and the input() Trap Every Beginner Hits",
        "category": "Python Programming",
        "date": "2026-12-22",
        "tags": ["Python", "Beginners", "input()"],
        "excerpt": "Why \"21\" + 1 gives an error in Python, how variables really store values, and the int() fix explained simply.",
        "body": """A variable in Python is a name that points to a value. When you write age = 21, Python stores the number 21 and lets you use the name age wherever you need it. The type of the value matters: 21 is an integer, while "21" in quotes is text, called a string.

The most common beginner trap is input(). Whatever the user types, input() always returns a string. So if a student types 21 for their age and your program does age + 1, Python tries to add text and a number, and raises a TypeError. The program is not broken; it is protecting you from mixing types.

The fix is to convert the input before doing maths. Wrap it with int() for whole numbers or float() for decimal numbers, and only then calculate.

CODE:age = int(input("Enter your age: "))
print("Next year you will be", age + 1)

A good habit is to print type(age) while learning. Seeing <class 'str'> versus <class 'int'> makes the trap obvious in seconds. Once variables and types are clear, conditions, loops and functions become much easier, because almost every beginner error is really a type error in disguise.""",
    },
    {
        "slug": "git-github-workflow-beginners",
        "title": "Git and GitHub Workflow for Students: From First Commit to Push",
        "category": "Git and GitHub",
        "date": "2026-12-22",
        "tags": ["Git", "GitHub", "Students"],
        "excerpt": "The exact daily Git workflow I use for my projects: init, add, commit, remote, push - and how to read git status without fear.",
        "body": """Git tracks changes in your project folder, and GitHub stores a copy online so recruiters and clients can see your work. The workflow is always the same five steps, whether the project is a college assignment or a live CRM.

First, initialise the repository once with git init. Then, whenever you finish a small piece of work, stage it with git add, save a snapshot with git commit and a clear message, and upload it with git push. A good commit message says what changed, like "Add Excel import for leads", not "update".

CODE:git init
git add .
git commit -m "First version of portfolio website"
git remote add origin https://github.com/your-username/your-repo.git
git push -u origin main

Two habits save beginners again and again. Run git status before every commit so you know exactly what will be saved, and keep a .gitignore file so secrets, virtual environments and databases never reach GitHub. My own NEXORA CRM repository follows this same workflow, with each weekly feature arriving as its own clear commit.""",
    },
    {
        "slug": "flask-contact-form-sqlite",
        "title": "Building a Working Flask Contact Form with SQLite Storage",
        "category": "Flask",
        "date": "2026-12-22",
        "tags": ["Flask", "SQLite", "Forms", "Security"],
        "excerpt": "A contact form that actually works: server-side validation, parameterized SQL, CSRF protection and a honeypot spam trap.",
        "body": """A portfolio contact form is only useful if messages are really saved. With Flask and SQLite you can do this in one small route: read the form fields, validate them on the server, and insert them into a table. This very website uses exactly that design.

Validation must happen on the server, not only in the browser, because anyone can bypass JavaScript. Check that the name is present, the email looks like an email, and the message is a sensible length. Return a friendly error instead of crashing.

CODE:connection.execute(
    "INSERT INTO contact_messages (name, email, subject, message) VALUES (?, ?, ?, ?)",
    (name, email, subject, message),
)

Notice the question marks. Parameterized queries send values separately from the SQL text, which prevents SQL injection. Add three more protections and the form is production-ready for a personal site: a CSRF token so other websites cannot submit in a visitor's name, a hidden honeypot field that only spam bots fill, and a simple rate limit per IP address. Finally, never show database errors to visitors; log the detail privately and show a generic message with your email as a fallback.""",
    },
    {
        "slug": "sql-where-vs-having",
        "title": "SQL WHERE vs HAVING: The Interview Question Explained with Examples",
        "category": "Database Management",
        "date": "2026-12-22",
        "tags": ["SQL", "DBMS", "Interview"],
        "excerpt": "WHERE filters rows before grouping, HAVING filters groups after aggregation. One example makes the difference permanent.",
        "body": """WHERE and HAVING both filter, but at different moments. WHERE runs first and removes individual rows before any grouping. HAVING runs after GROUP BY and filters the grouped results, so it can use aggregate functions like COUNT and SUM.

Imagine a sales table. To see only completed orders, filter rows with WHERE status = 'completed'. To see only customers who placed more than five completed orders, group by customer and filter the groups with HAVING COUNT(*) > 5.

CODE:SELECT customer_id, COUNT(*) AS total_orders
FROM orders
WHERE status = 'completed'
GROUP BY customer_id
HAVING COUNT(*) > 5;

A memory trick: WHERE works on rows, HAVING works on groups. If your condition mentions an aggregate function, it almost certainly belongs in HAVING. If it mentions a plain column value, it belongs in WHERE, and putting it there is also faster because fewer rows reach the grouping step. This single distinction answers a large share of beginner SQL interview questions.""",
    },
    {
        "slug": "bca-students-start-ai-career",
        "title": "How BCA Students Can Start a Career in AI: A Practical Roadmap",
        "category": "AI and Machine Learning",
        "date": "2026-12-22",
        "tags": ["BCA", "AI Career", "Roadmap"],
        "excerpt": "Python first, then data, then machine learning - with real projects at every step instead of only watching tutorials.",
        "body": """AI careers look intimidating from a BCA classroom, but the entry path is refreshingly concrete. Start with Python until variables, loops, functions and files feel boring. Then learn SQL properly, because every AI system eventually reads data from a database, and analysts who can query data are useful from day one.

Next comes data handling: cleaning spreadsheets, making charts, and explaining what the numbers mean. Only after that should machine learning begin, with one honest project. In my Annapurna AI platform, a RandomForest model forecasts surplus food quantities, and I measured it with MAE, RMSE and MAPE instead of claiming it was simply accurate.

The pattern that works is project, measure, publish. Build something small, report its real numbers, put the code on GitHub, and write about what you learned. Certifications help, internships help more, but a portfolio of working projects is what convinces a recruiter that a BCA student can actually deliver. AI is not a shortcut around fundamentals; it is a reward for having them.""",
    },
    {
        "slug": "building-nexora-crm-lessons",
        "title": "Lessons from Building NEXORA CRM: Shipping a Real Product as a Student",
        "category": "Web Development",
        "date": "2026-12-22",
        "tags": ["Django", "CRM", "Projects", "Deployment"],
        "excerpt": "Multi-tenant roles, an AI agent, WhatsApp buttons and Excel import - what building and deploying a live CRM taught me.",
        "body": """NEXORA CRM began as a simple question: could one student build the kind of software a small business actually runs on? The answer became a multi-tenant Django application with leads, customers, deals, invoices, tasks, tickets and HR, where every company sees only its own data and every role sees only what it should.

Three lessons stand out. First, tenant isolation must be designed on day one, not patched later; every query in NEXORA is scoped to the user's company, and tests prove one company cannot read another's records. Second, honest features beat impressive demos. The Nexora AI agent uses explainable local logic by default and only calls an external AI API when a key is configured, clearly labelled either way. Third, small weekly features compound: WhatsApp click-to-chat one week, Excel import the next, each tested and deployed live.

The project now has 94 automated tests and runs free on PythonAnywhere. For any student, the message is simple: pick one real problem, build the complete boring parts properly, test them, publish the link, and keep improving in public. That is how a college project becomes a portfolio that recruiters and clients both trust.""",
    },
]
