const loginForm = document.getElementById('loginForm');

const passwordButtons = document.querySelectorAll('.toggle-password');


passwordButtons.forEach(button => {

    button.addEventListener('click', function () {

        const target = document.getElementById(this.dataset.target);

        if (target.type === 'password') {

            target.type = 'text';
            this.textContent = 'Hide';
            this.setAttribute('aria-label', 'Hide password');

        } else {

            target.type = 'password';
            this.textContent = 'Show';
            this.setAttribute('aria-label', 'Show password');

        }

    });

});


loginForm.addEventListener('submit', function (event) {

    if (!loginForm.checkValidity()) {

        event.preventDefault();
        loginForm.reportValidity();

    }

});


const registered = new URLSearchParams(window.location.search).get('registered');

if (registered === '1') {
    sessionStorage.removeItem('qrollcall_signup_draft');
}