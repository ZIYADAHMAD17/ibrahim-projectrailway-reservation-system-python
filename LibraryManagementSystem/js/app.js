document.addEventListener('DOMContentLoaded', () => {
    
    // Modal Management
    const openModalButtons = document.querySelectorAll('[data-modal]');
    const closeButtons = document.querySelectorAll('[data-close]');
    const overlays = document.querySelectorAll('.modal-overlay');

    // Function to open modal
    const openModal = (modalId) => {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.add('active');
            // Prevent body scroll
            document.body.style.overflow = 'hidden';
        }
    };

    // Function to close modal
    const closeModal = (modal) => {
        if (modal) {
            modal.classList.remove('active');
            // Restore body scroll
            document.body.style.overflow = '';
        }
    };

    // Attach click events to open buttons
    openModalButtons.forEach(button => {
        button.addEventListener('click', (e) => {
            e.preventDefault();
            const modalId = button.getAttribute('data-modal');
            openModal(modalId);
        });
    });

    // Attach click events to close buttons
    closeButtons.forEach(button => {
        button.addEventListener('click', (e) => {
            e.preventDefault();
            const modal = button.closest('.modal-overlay');
            closeModal(modal);
        });
    });

    // Close modal when clicking outside the content
    overlays.forEach(overlay => {
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) {
                closeModal(overlay);
            }
        });
    });

    // Close modal on Escape key
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            const activeModal = document.querySelector('.modal-overlay.active');
            if (activeModal) {
                closeModal(activeModal);
            }
        }
    });

    // Mock Form Submissions
    const forms = document.querySelectorAll('.mock-form');
    forms.forEach(form => {
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            
            // Get the modal containing this form
            const modal = form.closest('.modal-overlay');
            const title = modal.querySelector('h2').innerText;

            // Show a simple alert (in a real app, this would be a nice toast notification)
            alert(`${title} request processed successfully!`);
            
            // Reset form and close modal
            form.reset();
            closeModal(modal);
        });
    });

});
