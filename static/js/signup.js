const roleOptions = document.querySelectorAll('input[name="role"]');

const studentOption = document.getElementById('studentOption');
const professorOption = document.getElementById('professorOption');

const studentFields = document.getElementById('studentFields');
const professorFields = document.getElementById('professorFields');

const signupForm = document.getElementById('signupForm');

const password = document.getElementById('password');
const confirmPassword = document.getElementById('confirmPassword');

const formMessage = document.getElementById('formMessage');

const STORAGE_KEY = 'qrollcall_signup_draft';


function changeRole() {

    const selectedRole = document.querySelector('input[name="role"]:checked');

    if (!selectedRole) {
        return;
    }

    if (selectedRole.value === 'student') {

        studentFields.hidden = false;
        professorFields.hidden = true;

        studentOption.classList.add('active');
        professorOption.classList.remove('active');

        studentFields.querySelectorAll('input, select').forEach(field => {
            field.disabled = false;
            field.required = field.name !== 'middle_name';
        });

        professorFields.querySelectorAll('input, select').forEach(field => {
            field.disabled = true;
            field.required = false;
        });

    } else {

        studentFields.hidden = true;
        professorFields.hidden = false;

        professorOption.classList.add('active');
        studentOption.classList.remove('active');

        professorFields.querySelectorAll('input, select').forEach(field => {
            field.disabled = false;
            field.required = true;
        });

        studentFields.querySelectorAll('input, select').forEach(field => {
            field.disabled = true;
            field.required = false;
        });

    }

    saveFormData();
}


function saveFormData() {

    const formData = {};

    signupForm.querySelectorAll('input, select').forEach(field => {

        if (
            field.type === 'password' ||
            field.type === 'submit' ||
            field.name === ''
        ) {
            return;
        }

        if (field.type === 'radio') {

            if (field.checked) {
                formData[field.name] = field.value;
            }

        } else {

            formData[field.name] = field.value;

        }

    });

    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(formData));
}


function restoreFormData() {

    const savedData = sessionStorage.getItem(STORAGE_KEY);

    if (!savedData) {
        changeRole();
        return;
    }

    const formData = JSON.parse(savedData);

    if (formData.role) {

        const savedRole = document.querySelector(
            `input[name="role"][value="${formData.role}"]`
        );

        if (savedRole) {
            savedRole.checked = true;
        }

    }

    signupForm.querySelectorAll('input, select').forEach(field => {

        if (field.type === 'password') {
            return;
        }

        if (field.type === 'radio') {

            field.checked = formData[field.name] === field.value;

        } else if (formData[field.name] !== undefined) {

            field.value = formData[field.name];

        }

    });

    changeRole();
}


signupForm.querySelectorAll('input, select').forEach(field => {

    if (field.type === 'password') {
        return;
    }

    field.addEventListener('input', saveFormData);
    field.addEventListener('change', saveFormData);

});


roleOptions.forEach(option => {
    option.addEventListener('change', changeRole);
});


document.querySelectorAll('.toggle-password').forEach(button => {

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


signupForm.addEventListener('submit', function (event) {

    const selectedRole = document.querySelector('input[name="role"]:checked');

    if (!selectedRole) {

        event.preventDefault();

        formMessage.textContent = 'Please select an account type.';
        formMessage.style.color = '#B33A3A';

        return;
    }

    if (!signupForm.checkValidity()) {

        event.preventDefault();
        signupForm.reportValidity();

        return;
    }

    if (password.value !== confirmPassword.value) {

        event.preventDefault();

        formMessage.textContent = 'Passwords do not match.';
        formMessage.style.color = '#B33A3A';

        confirmPassword.focus();

        return;
    }

    saveFormData();

});


restoreFormData();