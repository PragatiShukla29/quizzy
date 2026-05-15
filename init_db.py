from app import app
from models import db, User, Question
from werkzeug.security import generate_password_hash

QUESTIONS = [
    # ── Programming · Easy ──────────────────────────────────────────────
    ("What is the output of print(2 ** 3) in Python?", "5", "6", "8", "9", "C", "Programming", "Easy"),
    ("Which keyword defines a function in Python?", "func", "define", "function", "def", "D", "Programming", "Easy"),
    ("What is the index of the first element in a Python list?", "0", "1", "-1", "None", "A", "Programming", "Easy"),
    ("Which symbol is used for single-line comments in Python?", "//", "#", "/*", "--", "B", "Programming", "Easy"),
    ("What does len([1, 2, 3]) return?", "2", "4", "3", "0", "C", "Programming", "Easy"),
    ("Which of these is a mutable data type in Python?", "Tuple", "List", "String", "Integer", "B", "Programming", "Easy"),
    ("Which keyword imports a module in Python?", "import", "include", "require", "use", "A", "Programming", "Easy"),
    ("What does the // operator do in Python?", "Division", "Modulo", "Exponent", "Floor division", "D", "Programming", "Easy"),
    ("What is the output of bool(0) in Python?", "False", "True", "0", "None", "A", "Programming", "Easy"),
    ("Which list method adds an element to the end?", "add()", "push()", "append()", "insert()", "C", "Programming", "Easy"),

    # ── Programming · Medium ─────────────────────────────────────────────
    ("What data type is the result of: x = [1, 2, 3]?", "Tuple", "List", "Dictionary", "Set", "B", "Programming", "Medium"),
    ("Which of the following is NOT a core data type in Python?", "Lists", "Dictionary", "Class", "Tuple", "C", "Programming", "Medium"),
    ("What does *args allow in a function?", "Keyword arguments only", "Variable positional arguments", "Default arguments", "None of these", "B", "Programming", "Medium"),
    ("What is a lambda function?", "A named recursive function", "A class method", "An anonymous inline function", "A built-in function", "C", "Programming", "Medium"),
    ("What does map(func, lst) return?", "A list", "A tuple", "A dict", "An iterator", "D", "Programming", "Medium"),
    ("What is the purpose of __init__ in a class?", "Constructor to initialize object attributes", "To delete the object", "To copy the object", "To print the object", "A", "Programming", "Medium"),
    ("Which data structure follows LIFO order?", "Queue", "Stack", "Tree", "Graph", "B", "Programming", "Medium"),
    ("What does a decorator do in Python?", "Deletes a function", "Renames a function", "Wraps a function to extend its behavior", "Compiles a function", "C", "Programming", "Medium"),
    ("What is the output of list(range(1, 10, 2))?", "[1,2,3,4]", "[2,4,6,8]", "[1,3,5,7,9]", "[0,2,4,6,8]", "C", "Programming", "Medium"),
    ("What does enumerate() return when iterating?", "Only values", "Only indices", "Index-value pairs", "A dictionary", "C", "Programming", "Medium"),
    ("What is the difference between == and is in Python?", "No difference", "== checks identity, is checks value", "== checks value, is checks identity", "Both check memory", "C", "Programming", "Medium"),
    ("What does the keyword 'global' do inside a function?", "Creates a new variable", "Deletes a variable", "Refers to a variable in global scope", "Makes variable constant", "C", "Programming", "Medium"),

    # ── Programming · Hard ───────────────────────────────────────────────
    ("What is a metaclass in Python?", "A class of a class", "A class that inherits from another", "A built-in module", "A way to create multiple instances", "A", "Programming", "Hard"),
    ("What is the GIL in CPython?", "A garbage collector", "Global Interpreter Lock — allows only one thread to execute at a time", "A memory allocator", "A code optimizer", "B", "Programming", "Hard"),
    ("What is the difference between deep copy and shallow copy?", "Deep copy copies nested objects; shallow copy copies only references", "They are the same", "Shallow copies everything; deep copies references", "Deep copy is faster", "A", "Programming", "Hard"),
    ("What does 'yield' do in a Python function?", "Ends the function", "Raises an exception", "Returns a value and pauses, making it a generator", "Imports a module", "C", "Programming", "Hard"),
    ("What is a closure in Python?", "A way to close a file", "An inner function that remembers its enclosing scope", "A private class method", "A locked dictionary", "B", "Programming", "Hard"),
    ("What is MRO (Method Resolution Order) in Python?", "The order classes are searched for a method or attribute", "Memory Read Order", "Method Return Object", "Module Resolution Ordering", "A", "Programming", "Hard"),
    ("What is the average time complexity of a dict lookup in Python?", "O(n)", "O(log n)", "O(1)", "O(n²)", "C", "Programming", "Hard"),
    ("What does __slots__ do in a Python class?", "Enables inheritance", "Restricts instance attributes, reducing memory usage", "Makes all attributes public", "Defines abstract methods", "B", "Programming", "Hard"),
    ("Difference between @classmethod and @staticmethod?", "classmethod receives cls; staticmethod receives nothing extra", "No difference", "staticmethod receives cls; classmethod receives nothing", "Both receive self", "A", "Programming", "Hard"),
    ("What is monkey patching?", "A testing framework", "Fixing bugs in production", "Dynamically modifying a class or module at runtime", "A design pattern", "C", "Programming", "Hard"),
    ("How does multiprocessing differ from threading in Python?", "No difference", "Multiprocessing bypasses the GIL by using separate processes", "Threading is faster always", "Multiprocessing uses one CPU core", "B", "Programming", "Hard"),
    ("What enables the context manager protocol (with statement)?", "__open__ and __close__", "__start__ and __stop__", "__init__ and __del__", "__enter__ and __exit__", "D", "Programming", "Hard"),
    ("What is the output of [i**2 for i in range(5)]?", "[1,4,9,16,25]", "[0,2,4,6,8]", "[0,1,4,9,16]", "[1,2,3,4,5]", "C", "Programming", "Hard"),
    ("What is tail recursion?", "Recursion with no base case", "When the recursive call is the last operation in the function", "A loop converted to recursion", "Recursion using yield", "B", "Programming", "Hard"),
    ("What does __getattr__ do vs __getattribute__?", "__getattr__ is called always; __getattribute__ only on missing", "__getattribute__ is called always; __getattr__ only on missing attributes", "They are identical", "Neither is a real method", "B", "Programming", "Hard"),
    ("What is the output of type(lambda: None).__name__?", "function", "lambda", "NoneType", "method", "A", "Programming", "Hard"),
    ("Which built-in function returns an object's memory address?", "id()", "addr()", "ref()", "mem()", "A", "Programming", "Hard"),

    # ── Aptitude · Easy ──────────────────────────────────────────────────
    ("What is 15% of 200?", "20", "25", "30", "35", "C", "Aptitude", "Easy"),
    ("A car travels at 60 km/h. How far does it go in 2.5 hours?", "120 km", "130 km", "150 km", "180 km", "C", "Aptitude", "Easy"),
    ("What is 25% of 80?", "20", "25", "30", "15", "A", "Aptitude", "Easy"),
    ("What is the square root of 144?", "11", "12", "13", "14", "B", "Aptitude", "Easy"),
    ("What is 3/4 expressed as a percentage?", "65%", "70%", "80%", "75%", "D", "Aptitude", "Easy"),
    ("How many seconds are in one hour?", "600", "1800", "3600", "7200", "C", "Aptitude", "Easy"),
    ("If 3x = 12, what is x?", "4", "3", "6", "9", "A", "Aptitude", "Easy"),
    ("What is 18% of 50?", "8", "9", "10", "11", "B", "Aptitude", "Easy"),
    ("What is the next prime number after 7?", "8", "9", "10", "11", "D", "Aptitude", "Easy"),
    ("A dozen eggs = how many eggs?", "10", "12", "24", "6", "B", "Aptitude", "Easy"),

    # ── Aptitude · Medium ────────────────────────────────────────────────
    ("If 5x = 25, what is the value of 3x + 2?", "15", "17", "19", "21", "B", "Aptitude", "Medium"),
    ("A shopkeeper sells an item at 20% profit. If cost price = ₹500, what is the selling price?", "₹550", "₹580", "₹600", "₹620", "C", "Aptitude", "Medium"),
    ("Two numbers are in ratio 3:5 and their sum is 64. Find the larger number.", "24", "32", "36", "40", "D", "Aptitude", "Medium"),
    ("Convert 72 km/h to m/s.", "18 m/s", "20 m/s", "22 m/s", "25 m/s", "B", "Aptitude", "Medium"),
    ("Simple interest on ₹2000 at 5% per annum for 3 years?", "₹200", "₹300", "₹350", "₹400", "B", "Aptitude", "Medium"),
    ("Pipe A fills a tank in 4 hours, Pipe B in 6 hours. Together, in how many hours?", "2 hours", "2.4 hours", "3 hours", "3.5 hours", "B", "Aptitude", "Medium"),
    ("Average of 5 numbers is 20. If one is removed, average becomes 18. What was the removed number?", "20", "24", "26", "28", "D", "Aptitude", "Medium"),
    ("12 men complete a work in 8 days. How many days will 16 men take?", "6 days", "7 days", "8 days", "10 days", "A", "Aptitude", "Medium"),
    ("A boat goes upstream at 8 km/h and downstream at 12 km/h. Speed of the stream?", "1 km/h", "2 km/h", "3 km/h", "4 km/h", "B", "Aptitude", "Medium"),
    ("Find the next number: 2, 6, 12, 20, 30, ?", "36", "40", "42", "44", "C", "Aptitude", "Medium"),
    ("What is the LCM of 12 and 18?", "24", "30", "36", "48", "C", "Aptitude", "Medium"),
    ("A train 150m long passes a pole in 10 seconds. Speed of train in km/h?", "54", "60", "72", "48", "A", "Aptitude", "Medium"),

    # ── Aptitude · Hard ──────────────────────────────────────────────────
    ("A train 120m long at 60 km/h passes a boy running at 6 km/h in opposite direction. Time?", "6.54 sec", "44.32 sec", "55 sec", "30.2 sec", "A", "Aptitude", "Hard"),
    ("Compound interest on ₹10000 at 10% p.a. for 2 years?", "₹11000", "₹12100", "₹12000", "₹11200", "B", "Aptitude", "Hard"),
    ("Probability of getting at least one head when flipping a coin twice?", "1/4", "1/2", "3/4", "1", "C", "Aptitude", "Hard"),
    ("In how many ways can 5 people be arranged in a row?", "25", "60", "100", "120", "D", "Aptitude", "Hard"),
    ("A can do a work in 10 days, B in 15 days. Together with C they finish in 5 days. C alone takes?", "30 days", "20 days", "25 days", "35 days", "A", "Aptitude", "Hard"),
    ("Successive discounts of 20% and 10%. Net discount percentage?", "30%", "27%", "28%", "25%", "C", "Aptitude", "Hard"),
    ("A cistern fills in 9 hours and empties in 12 hours. If both open, time to fill?", "21 hours", "36 hours", "30 hours", "24 hours", "B", "Aptitude", "Hard"),
    ("Probability of rolling a sum of 7 with two dice?", "1/12", "1/8", "1/6", "1/4", "C", "Aptitude", "Hard"),
    ("Find the missing term: 3, 7, 13, 21, 31, ?", "38", "41", "43", "45", "C", "Aptitude", "Hard"),
    ("Two trains 200m each, running opposite at 60 and 90 km/h. Time to cross each other?", "5.76 sec", "6.5 sec", "7.2 sec", "8.0 sec", "A", "Aptitude", "Hard"),
    ("If log(2)=0.301 and log(3)=0.477, what is log(12)?", "0.778", "1.079", "1.204", "0.954", "B", "Aptitude", "Hard"),
    ("A 40L mixture has alcohol:water = 3:1. How much water to add to make it 1:1?", "10L", "15L", "20L", "25L", "C", "Aptitude", "Hard"),
    ("Ages of A and B are in ratio 3:2. Their sum is 25. What is A's age?", "10", "12", "14", "15", "D", "Aptitude", "Hard"),
    ("Number of diagonals in a hexagon?", "9", "12", "6", "8", "A", "Aptitude", "Hard"),
    ("HCF of 48 and 72?", "12", "24", "36", "48", "B", "Aptitude", "Hard"),
    ("If the perimeter of a square is 64 cm, what is its area?", "128 cm²", "196 cm²", "256 cm²", "324 cm²", "C", "Aptitude", "Hard"),
    ("A and B invest in ratio 3:5. Total profit = ₹2400. B's share?", "₹900", "₹1200", "₹1000", "₹1500", "D", "Aptitude", "Hard"),
]


def init_db():
    with app.app_context():
        db.create_all()

        # Admin user
        if not User.query.filter_by(username='admin').first():
            print("Creating admin user...")
            admin = User(
                username='admin',
                password_hash=generate_password_hash('admin'),
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            print("Admin created: username='admin', password='admin'")

        # Questions
        existing = Question.query.count()
        if existing == 0:
            print(f"Inserting {len(QUESTIONS)} questions...")
            for (text, a, b, c, d, correct, cat, diff) in QUESTIONS:
                db.session.add(Question(
                    text=text,
                    option_a=a, option_b=b, option_c=c, option_d=d,
                    correct_option=correct,
                    category=cat,
                    difficulty=diff
                ))
            db.session.commit()
            print("All questions inserted.")
        else:
            print(f"Database already has {existing} questions. Skipping seed.")

        print("DB init complete.")


if __name__ == "__main__":
    init_db()
