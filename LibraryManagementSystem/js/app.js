document.addEventListener('DOMContentLoaded', () => {
    
    // --- DATABASE (LOCAL STORAGE) INITIALIZATION ---
    const db = {
        getUsers: () => JSON.parse(localStorage.getItem('lib_users') || '[]'),
        setUsers: (users) => localStorage.setItem('lib_users', JSON.stringify(users)),
        getBooks: () => JSON.parse(localStorage.getItem('lib_books') || '[]'),
        setBooks: (books) => localStorage.setItem('lib_books', JSON.stringify(books)),
        getIssued: () => JSON.parse(localStorage.getItem('lib_issued') || '[]'),
        setIssued: (issued) => localStorage.setItem('lib_issued', JSON.stringify(issued)),
        getCurrentUser: () => JSON.parse(sessionStorage.getItem('lib_current_user'))
    };

    // --- MODAL MANAGEMENT ---
    const openModalButtons = document.querySelectorAll('[data-modal]');
    const closeButtons = document.querySelectorAll('[data-close]');
    const overlays = document.querySelectorAll('.modal-overlay');

    const openModal = (modalId) => {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.add('active');
            document.body.style.overflow = 'hidden';
            
            // Trigger specific view updates when opening modals
            if (modalId === 'viewAllBooksModal') updateBooksTable();
            if (modalId === 'viewMembersModal') updateMembersTable();
        }
    };

    const closeModal = (modal) => {
        if (modal) {
            modal.classList.remove('active');
            document.body.style.overflow = '';
        }
    };

    openModalButtons.forEach(button => {
        button.addEventListener('click', (e) => {
            e.preventDefault();
            openModal(button.getAttribute('data-modal'));
        });
    });

    closeButtons.forEach(button => {
        button.addEventListener('click', (e) => {
            e.preventDefault();
            closeModal(button.closest('.modal-overlay'));
        });
    });

    overlays.forEach(overlay => {
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) closeModal(overlay);
        });
    });

    // --- AUTHENTICATION LOGIC ---
    
    // Login Form
    const loginForm = document.querySelector('form[action="dashboard.html"]');
    if (loginForm) {
        loginForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const username = loginForm.querySelectorAll('input')[0].value;
            const password = loginForm.querySelectorAll('input')[1].value;
            
            const users = db.getUsers();
            const user = users.find(u => u.username === username && u.password === password);
            
            if (user || (username === 'admin' && password === 'admin')) {
                sessionStorage.setItem('lib_current_user', JSON.stringify(user || {username: 'admin', name: 'Administrator'}));
                window.location.href = 'dashboard.html';
            } else {
                alert('Invalid username or password!');
            }
        });
    }

    // Signup Form
    const signupForm = document.querySelector('form[action="index.html"]');
    if (signupForm) {
        signupForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const inputs = signupForm.querySelectorAll('input');
            const newUser = {
                name: inputs[0].value,
                email: inputs[1].value,
                username: inputs[2].value,
                password: inputs[3].value
            };
            
            const users = db.getUsers();
            if (users.find(u => u.username === newUser.username)) {
                alert('Username already exists!');
                return;
            }
            
            users.push(newUser);
            db.setUsers(users);
            alert('Account created successfully! Please login.');
            window.location.href = 'index.html';
        });
    }

    // --- DASHBOARD LOGIC ---

    // Add Book
    const addBookForm = document.querySelector('#addBookModal form');
    if (addBookForm) {
        addBookForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const inputs = addBookForm.querySelectorAll('input');
            const newBook = {
                no: inputs[0].value,
                name: inputs[1].value,
                author: inputs[2].value,
                publisher: inputs[3].value,
                price: inputs[4].value,
                isbn: inputs[5].value
            };
            
            const books = db.getBooks();
            if (books.find(b => b.no === newBook.no)) {
                alert('Book number already exists!');
                return;
            }
            
            books.push(newBook);
            db.setBooks(books);
            alert('Book added successfully!');
            addBookForm.reset();
            closeModal(document.getElementById('addBookModal'));
        });
    }

    // Edit Book (Load data)
    const editBookNoInput = document.querySelector('#editBookModal input[placeholder*="fetch"]');
    if (editBookNoInput) {
        editBookNoInput.addEventListener('blur', () => {
            const bookNo = editBookNoInput.value;
            const books = db.getBooks();
            const book = books.find(b => b.no === bookNo);
            if (book) {
                document.querySelector('#editBookModal input[placeholder="Book Name"]').value = book.name;
                document.querySelector('#editBookModal input[placeholder="Price"]').value = book.price;
            }
        });
    }

    // Edit Book (Submit)
    const editBookForm = document.querySelector('#editBookModal form');
    if (editBookForm) {
        editBookForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const bookNo = editBookNoInput.value;
            const name = document.querySelector('#editBookModal input[placeholder="Book Name"]').value;
            const price = document.querySelector('#editBookModal input[placeholder="Price"]').value;
            
            let books = db.getBooks();
            const index = books.findIndex(b => b.no === bookNo);
            if (index !== -1) {
                books[index].name = name;
                books[index].price = price;
                db.setBooks(books);
                alert('Book updated successfully!');
                editBookForm.reset();
                closeModal(document.getElementById('editBookModal'));
            } else {
                alert('Book not found!');
            }
        });
    }

    // Delete Book
    const deleteBookForm = document.querySelector('#deleteBookModal form');
    if (deleteBookForm) {
        deleteBookForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const bookNo = deleteBookForm.querySelector('input').value;
            let books = db.getBooks();
            const initialLength = books.length;
            books = books.filter(b => b.no !== bookNo);
            
            if (books.length < initialLength) {
                db.setBooks(books);
                alert('Book deleted successfully!');
                deleteBookForm.reset();
                closeModal(document.getElementById('deleteBookModal'));
            } else {
                alert('Book not found!');
            }
        });
    }

    // Search Book
    const searchBtn = document.querySelector('#searchBookModal button');
    if (searchBtn) {
        searchBtn.addEventListener('click', () => {
            const query = document.querySelector('#searchBookModal input').value.toLowerCase();
            const books = db.getBooks();
            const results = books.filter(b => b.no.toLowerCase().includes(query) || b.name.toLowerCase().includes(query));
            
            const resultsTable = document.getElementById('searchResults');
            resultsTable.innerHTML = '';
            
            if (results.length === 0) {
                resultsTable.innerHTML = '<tr><td colspan="4" class="empty-state">No data to display</td></tr>';
            } else {
                results.forEach(b => {
                    resultsTable.innerHTML += `
                        <tr>
                            <td>${b.no}</td>
                            <td>${b.name}</td>
                            <td>${b.author}</td>
                            <td>$${b.price}</td>
                        </tr>
                    `;
                });
            }
        });
    }

    // Issue Book
    const issueBookForm = document.querySelector('#issueBookModal form');
    if (issueBookForm) {
        issueBookForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const inputs = issueBookForm.querySelectorAll('input');
            const issueData = {
                bookNo: inputs[0].value,
                memberId: inputs[1].value,
                memberName: inputs[2].value,
                date: new Date().toLocaleDateString()
            };
            
            const books = db.getBooks();
            const book = books.find(b => b.no === issueData.bookNo);
            if (!book) {
                alert('Book does not exist!');
                return;
            }
            
            const issued = db.getIssued();
            if (issued.find(i => i.bookNo === issueData.bookNo)) {
                alert('Book is already issued!');
                return;
            }
            
            issued.push(issueData);
            db.setIssued(issued);
            alert('Book issued successfully!');
            issueBookForm.reset();
            closeModal(document.getElementById('issueBookModal'));
        });
    }

    // Return Book
    const returnBookForm = document.querySelector('#returnBookModal form');
    if (returnBookForm) {
        returnBookForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const memId = returnBookForm.querySelectorAll('input')[0].value;
            const bookNo = returnBookForm.querySelectorAll('input')[1].value;
            
            let issued = db.getIssued();
            const initialLength = issued.length;
            issued = issued.filter(i => !(i.bookNo === bookNo && i.memberId === memId));
            
            if (issued.length < initialLength) {
                db.setIssued(issued);
                alert('Book returned successfully!');
                returnBookForm.reset();
                closeModal(document.getElementById('returnBookModal'));
            } else {
                alert('Issue record not found for this member and book!');
            }
        });
    }

    // View All Books Table
    const updateBooksTable = () => {
        const tbody = document.querySelector('#viewAllBooksModal tbody');
        const books = db.getBooks();
        tbody.innerHTML = '';
        if (books.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" class="empty-state">No books in database</td></tr>';
        } else {
            books.forEach(b => {
                tbody.innerHTML += `
                    <tr>
                        <td>${b.no}</td>
                        <td>${b.name}</td>
                        <td>${b.author}</td>
                        <td>${b.publisher}</td>
                        <td>$${b.price}</td>
                    </tr>
                `;
            });
        }
    };

    // View Members Table
    const updateMembersTable = () => {
        const tbody = document.querySelector('#viewMembersModal tbody');
        const users = db.getUsers();
        const issued = db.getIssued();
        tbody.innerHTML = '';
        if (users.length === 0) {
            tbody.innerHTML = '<tr><td colspan="4" class="empty-state">No members registered</td></tr>';
        } else {
            users.forEach(u => {
                const count = issued.filter(i => i.memberId === u.username).length;
                tbody.innerHTML += `
                    <tr>
                        <td>${u.username}</td>
                        <td>${u.name}</td>
                        <td>${u.email}</td>
                        <td>${count}</td>
                    </tr>
                `;
            });
        }
    };

});
