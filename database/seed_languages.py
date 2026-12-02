"""Extra curriculum: programming languages. Same tuple formats as seed_data.py.
TOPICS: (name, description, difficulty, docs_url, [prerequisite names])
QUESTIONS: name -> 4 x (text, correct answer, [3 wrong answers]); the first two are diagnostic questions.
"""
LANG_TOPICS = [
    # ---------- Java ----------
    ("Java: Basics", "Syntax, primitive types, operators, control flow and methods.", 1, "https://dev.java/learn/", []),
    ("Java: OOP", "Classes, inheritance, polymorphism, abstraction and encapsulation.", 2, "https://dev.java/learn/", ["Java: Basics"]),
    ("Java: Collections", "Lists, sets, maps, iteration and sorting with the Collections Framework.", 2, "https://dev.java/learn/", ["Java: OOP"]),
    ("Java: Exceptions and Threads", "Exception handling and concurrent programming with threads.", 3, "https://dev.java/learn/", ["Java: Collections"]),
    ("Java: JDBC", "Connecting Java programs to relational databases.", 3, "https://dev.java/learn/", ["Java: Exceptions and Threads"]),
    # ---------- C ----------
    ("C: Basics", "Program structure, data types, operators and control flow in C.", 1, "https://www.learn-c.org/", []),
    ("C: Pointers and Arrays", "Addresses, pointers, pointer arithmetic and arrays.", 2, "https://www.learn-c.org/", ["C: Basics"]),
    ("C: Functions and Strings", "Functions, parameter passing and null-terminated strings.", 2, "https://www.learn-c.org/", ["C: Pointers and Arrays"]),
    ("C: Structures and Memory", "Structs and dynamic memory allocation.", 3, "https://www.learn-c.org/", ["C: Functions and Strings"]),
    ("C: File Handling", "Reading and writing files with the standard I/O library.", 3, "https://www.learn-c.org/", ["C: Structures and Memory"]),
    # ---------- C++ ----------
    ("C++: Basics", "Streams, references, constants and type deduction in C++.", 1, "https://www.learncpp.com/", []),
    ("C++: Classes and OOP", "Classes, constructors, inheritance and virtual functions.", 2, "https://www.learncpp.com/", ["C++: Basics"]),
    ("C++: STL and Templates", "Standard containers, algorithms and generic programming.", 2, "https://www.learncpp.com/", ["C++: Classes and OOP"]),
    ("C++: Memory and Smart Pointers", "RAII, dynamic memory and smart pointers.", 3, "https://www.learncpp.com/", ["C++: STL and Templates"]),
    ("C++: Modern C++ and Threads", "Move semantics and multithreading in modern C++.", 3, "https://www.learncpp.com/", ["C++: Memory and Smart Pointers"]),
    # ---------- JavaScript ----------
    ("JavaScript: Basics", "Variables, types, operators and control flow.", 1, "https://developer.mozilla.org/en-US/docs/Learn/JavaScript", []),
    ("JavaScript: Functions and DOM", "Functions, closures and manipulating web pages.", 2, "https://developer.mozilla.org/en-US/docs/Learn/JavaScript", ["JavaScript: Basics"]),
    ("JavaScript: Async Programming", "Promises, async/await and network requests.", 2, "https://developer.mozilla.org/en-US/docs/Learn/JavaScript", ["JavaScript: Functions and DOM"]),
    ("JavaScript: ES6 and Modules", "Modern syntax, array methods and modules.", 2, "https://developer.mozilla.org/en-US/docs/Learn/JavaScript", ["JavaScript: Async Programming"]),
    ("JavaScript: Node.js and Express", "Server-side JavaScript and building web APIs.", 3, "https://nodejs.org/en/learn", ["JavaScript: ES6 and Modules"]),
    # ---------- SQL ----------
    ("SQL: Basics", "SELECT, filtering, sorting and basic queries.", 1, "https://www.w3schools.com/sql/", []),
    ("SQL: Joins and Aggregation", "Combining tables and summarising data with GROUP BY.", 2, "https://www.w3schools.com/sql/", ["SQL: Basics"]),
    ("SQL: Database Design", "Keys, relationships and normalisation.", 2, "https://www.w3schools.com/sql/", ["SQL: Basics"]),
    ("SQL: Subqueries and Indexes", "Nested queries and index-based performance tuning.", 3, "https://www.w3schools.com/sql/", ["SQL: Joins and Aggregation", "SQL: Database Design"]),
    ("SQL: Transactions", "ACID properties, commit and rollback.", 3, "https://www.w3schools.com/sql/", ["SQL: Subqueries and Indexes"]),
]

LANG_QUESTIONS = {
    "Java: Basics": [
        ("Which keyword declares a constant variable in Java?", "final", ["const", "static", "constant"]),
        ("What is the signature of the Java program entry point?", "public static void main(String[] args)", ["public void main()", "static main(String args)", "void start(String[] args)"]),
        ("How many bits is an int in Java?", "32", ["16", "64", "It depends on the platform"]),
        ("Which of these is NOT a primitive type?", "String", ["int", "boolean", "char"]),
    ],
    "Java: OOP": [
        ("Which keyword is used to inherit from a class?", "extends", ["implements", "inherits", "super"]),
        ("Method overloading means:", "same method name with different parameter lists in one class", ["a subclass replaces a parent method with the same signature", "hiding a field of the parent class", "calling the parent constructor"]),
        ("Which of these cannot be instantiated directly?", "An abstract class", ["A concrete class", "A final class", "A public class"]),
        ("Which access modifier allows access only within the same class?", "private", ["protected", "public", "default (package-private)"]),
    ],
    "Java: Collections": [
        ("Which collection does not allow duplicate elements?", "HashSet", ["ArrayList", "LinkedList", "Vector"]),
        ("Which structure stores key-value pairs?", "HashMap", ["HashSet", "ArrayList", "ArrayDeque"]),
        ("What is the time complexity of ArrayList.get(index)?", "O(1)", ["O(n)", "O(log n)", "O(n log n)"]),
        ("Which interface defines the natural ordering of a class?", "Comparable", ["Iterable", "Serializable", "Cloneable"]),
    ],
    "Java: Exceptions and Threads": [
        ("Which of these is a checked exception?", "IOException", ["NullPointerException", "ArithmeticException", "IndexOutOfBoundsException"]),
        ("Which block always runs after a try block?", "finally", ["catch", "throws", "else"]),
        ("Which interface represents a task that a thread can run?", "Runnable", ["Serializable", "Comparable", "Iterator"]),
        ("The synchronized keyword is used to:", "control access to shared code by multiple threads", ["make a method run faster", "prevent a class from being inherited", "declare a constant"]),
    ],
    "Java: JDBC": [
        ("JDBC stands for:", "Java Database Connectivity", ["Java Data Binding Class", "Java Direct Buffer Control", "Joint Database Compiler"]),
        ("Which interface is used to run parameterised SQL safely?", "PreparedStatement", ["Statement", "ResultSet", "DriverManager"]),
        ("What does DriverManager.getConnection() do?", "opens a connection to the database", ["executes a query", "closes the result set", "creates a table"]),
        ("Which construct closes JDBC resources automatically?", "try-with-resources", ["finalize()", "a synchronized block", "a static initializer"]),
    ],
    "C: Basics": [
        ("Which header file is needed for printf?", "stdio.h", ["stdlib.h", "string.h", "math.h"]),
        ("What is the size of a char in C?", "1 byte", ["2 bytes", "4 bytes", "8 bytes"]),
        ("Which operator gives the remainder of a division?", "%", ["/", "&", "^"]),
        ("Which loop always runs its body at least once?", "do...while", ["for", "while", "foreach"]),
    ],
    "C: Pointers and Arrays": [
        ("What does &x give in C?", "the address of x", ["the value of x", "the size of x", "a pointer to a pointer"]),
        ("For int a[5], a[2] is equivalent to:", "*(a + 2)", ["*a + 2", "&a + 2", "a * 2"]),
        ("Which declares a pointer to an int?", "int *p;", ["int p*;", "pointer int p;", "int &p;"]),
        ("A NULL pointer is:", "a pointer that points to nothing", ["a pointer to the value zero", "an uninitialised pointer", "a pointer to the end of a string"]),
    ],
    "C: Functions and Strings": [
        ("A C string ends with which character?", "'\\0'", ["'\\n'", "EOF", "a space"]),
        ("Pass by value means the function:", "receives a copy of the argument", ["receives the original variable", "receives only the address", "cannot return a value"]),
        ("Which function copies one string into another?", "strcpy", ["strcmp", "strlen", "strchr"]),
        ("What does strlen(\"abc\") return?", "3", ["4", "2", "0"]),
    ],
    "C: Structures and Memory": [
        ("Which function allocates memory on the heap?", "malloc", ["free", "sizeof", "new"]),
        ("Which function releases memory obtained with malloc?", "free", ["delete", "release", "dealloc"]),
        ("How do you access a struct member through a pointer?", "->", ["::", "=>", "#"]),
        ("A memory leak happens when:", "allocated memory is never freed", ["memory is freed twice", "a pointer is NULL", "an array index is too large"]),
    ],
    "C: File Handling": [
        ("Which standard function opens a file?", "fopen", ["fclose", "fprint", "fnew"]),
        ("File mode \"w\" does what?", "creates the file or truncates it for writing", ["appends to the end of the file", "opens the file read-only", "opens for reading and writing without truncating"]),
        ("Why call fclose(fp)?", "to flush buffers and release the file", ["to delete the file", "to rewind the file", "to lock the file"]),
        ("fgets reads:", "a line up to a size limit", ["a single character", "a binary block", "the entire file"]),
    ],
    "C++: Basics": [
        ("Which object prints to the console?", "std::cout", ["std::cin", "std::getline", "std::vector"]),
        ("Which line declares a reference?", "int &r = x;", ["int *r = x;", "int r& = &x;", "ref int r = x;"]),
        ("Which keyword defines a compile-time constant?", "constexpr", ["mutable", "volatile", "register"]),
        ("What does the auto keyword do?", "deduces the type from the initialiser", ["allocates memory automatically", "makes a variable global", "frees memory"]),
    ],
    "C++: Classes and OOP": [
        ("Which special function initialises an object?", "constructor", ["destructor", "operator", "friend"]),
        ("Which keyword allows a function to be overridden in a derived class?", "virtual", ["static", "friend", "inline"]),
        ("When does a destructor run?", "when the object is destroyed", ["when the object is created", "when the object is copied", "when the program starts"]),
        ("What is the default access level of members in a class?", "private", ["public", "protected", "there is none"]),
    ],
    "C++: STL and Templates": [
        ("Which STL container is a dynamic array?", "std::vector", ["std::map", "std::set", "std::pair"]),
        ("Which line starts a template declaration?", "template <typename T>", ["generic <class T>", "template {T}", "typename T()"]),
        ("std::map keeps its keys:", "sorted", ["in insertion order", "unordered", "duplicated"]),
        ("Which function sorts a range?", "std::sort", ["std::order", "std::arrange", "std::sorted"]),
    ],
    "C++: Memory and Smart Pointers": [
        ("Which smart pointer has a single owner?", "std::unique_ptr", ["std::shared_ptr", "std::weak_ptr", "a raw pointer"]),
        ("RAII means:", "acquire a resource in a constructor and release it in the destructor", ["run all initialisation at start", "reference all instances itself", "release memory after the program ends"]),
        ("Memory allocated with new[] must be released with:", "delete[]", ["delete", "free", "destroy"]),
        ("std::shared_ptr frees the object when:", "the last owner is destroyed", ["the first owner is destroyed", "the program starts", "it is never freed"]),
    ],
    "C++: Modern C++ and Threads": [
        ("std::move does what?", "casts its argument to an rvalue so it can be moved", ["copies the object", "deletes the object", "allocates new memory"]),
        ("Which syntax declares an rvalue reference?", "T&&", ["T&", "T*&", "&T"]),
        ("Which class starts a new thread?", "std::thread", ["std::process", "std::run", "std::worker"]),
        ("Which type protects shared data from simultaneous access?", "std::mutex", ["std::vector", "std::move", "std::optional"]),
    ],
    "JavaScript: Basics": [
        ("Which keyword declares a block-scoped variable?", "let", ["var", "define", "dim"]),
        ("What does typeof null return?", "\"object\"", ["\"null\"", "\"undefined\"", "\"number\""]),
        ("Which operator compares both value and type?", "===", ["==", "=", "~="]),
        ("What is the result of \"5\" + 3?", "\"53\"", ["8", "\"8\"", "NaN"]),
    ],
    "JavaScript: Functions and DOM": [
        ("Which is a valid arrow function?", "(a, b) => a + b", ["function => (a, b)", "(a, b) -> a + b", "fn(a, b) => a + b"]),
        ("Which method selects an element by its id?", "document.getElementById", ["document.id()", "window.find()", "document.select()"]),
        ("A closure is:", "a function that remembers variables from its outer scope", ["a loop that ends early", "a class with private fields", "a function that closes the file"]),
        ("Which method attaches an event handler?", "addEventListener", ["attachClick", "onEvent", "listen"]),
    ],
    "JavaScript: Async Programming": [
        ("Which are the states of a Promise?", "pending, fulfilled, rejected", ["open, closed, failed", "start, run, stop", "queued, running, done"]),
        ("An async function always returns:", "a Promise", ["undefined", "a callback", "a string"]),
        ("Where can await be used?", "inside async functions (and at the top level of modules)", ["only inside loops", "only inside classes", "anywhere in a script"]),
        ("Which built-in function makes a network request?", "fetch()", ["get()", "http()", "load()"]),
    ],
    "JavaScript: ES6 and Modules": [
        ("Which line destructures property a from obj?", "const { a } = obj;", ["const a = {} obj;", "const [a] = obj.a;", "const obj => a;"]),
        ("The spread operator is written as:", "...", ["::", "=>", "??"]),
        ("Which statement exports a default value from a module?", "export default", ["public default", "exports = default", "default export()"]),
        ("Array.map() returns:", "a new array", ["undefined", "the same array, modified", "a number"]),
    ],
    "JavaScript: Node.js and Express": [
        ("Node.js is:", "a JavaScript runtime built on the V8 engine", ["a web browser", "a relational database", "a CSS framework"]),
        ("How do you handle a GET request in Express?", "app.get(path, handler)", ["app.read(path)", "app.request(path)", "app.listenGet(path)"]),
        ("npm is:", "a package manager", ["a compiler", "a database", "a text editor"]),
        ("Middleware in Express is:", "functions that run between the request and the response", ["a database layer", "a template engine", "the HTTP server itself"]),
    ],
    "SQL: Basics": [
        ("Which statement retrieves data from a table?", "SELECT", ["GET", "FETCH", "OPEN"]),
        ("Which clause filters rows?", "WHERE", ["ORDER BY", "GROUP BY", "LIMIT"]),
        ("Which clause sorts the result?", "ORDER BY", ["SORT BY", "GROUP BY", "ARRANGE"]),
        ("How do you remove duplicate rows from a result?", "SELECT DISTINCT", ["SELECT ONLY", "DROP DUPLICATE", "SELECT REMOVE"]),
    ],
    "SQL: Joins and Aggregation": [
        ("INNER JOIN returns:", "rows that match in both tables", ["all rows of the left table only", "all rows of the right table only", "every combination of rows"]),
        ("LEFT JOIN keeps:", "all rows from the left table", ["only matching rows", "all rows from the right table only", "no rows without a match"]),
        ("Which function counts rows?", "COUNT(*)", ["TOTAL(*)", "NUMBER(*)", "SUMROWS()"]),
        ("HAVING differs from WHERE because it:", "filters groups after aggregation", ["filters before reading the table", "sorts the rows", "joins two tables"]),
    ],
    "SQL: Database Design": [
        ("A primary key:", "uniquely identifies each row", ["lists all columns", "stores a backup", "allows duplicate values"]),
        ("A foreign key:", "references the primary key of another table", ["sorts a table", "encrypts a column", "is always optional text"]),
        ("Normalisation is used to:", "reduce data redundancy", ["increase the number of tables always", "compress the database", "speed up the network"]),
        ("First normal form requires:", "atomic (single) values in each column", ["no primary key", "only one table", "all columns numeric"]),
    ],
    "SQL: Subqueries and Indexes": [
        ("A subquery is:", "a query nested inside another query", ["a stored backup", "a copy of a table", "a type of index"]),
        ("The main purpose of an index is to:", "speed up lookups", ["encrypt data", "delete duplicates", "back up the table"]),
        ("EXISTS tests whether:", "a subquery returns any rows", ["a table exists on disk", "a column is NULL", "an index is unique"]),
        ("A downside of adding many indexes is:", "slower writes and more storage", ["slower reads always", "loss of the primary key", "no downside exists"]),
    ],
    "SQL: Transactions": [
        ("In ACID, atomicity means:", "a transaction is all-or-nothing", ["data is encrypted", "queries run faster", "tables are normalised"]),
        ("COMMIT:", "makes the transaction's changes permanent", ["undoes the changes", "locks the database", "deletes the table"]),
        ("ROLLBACK:", "undoes changes made since the transaction began", ["saves the changes permanently", "creates an index", "starts a new connection"]),
        ("Isolation means:", "concurrent transactions do not see each other's partial changes", ["data is stored in one place", "all users share one transaction", "queries cannot join tables"]),
    ],
}
