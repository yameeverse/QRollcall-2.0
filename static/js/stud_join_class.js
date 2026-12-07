const joinClassForm = document.getElementById('joinClassForm');
const classCodeInput = document.getElementById('class_code');

classCodeInput.addEventListener('input', function () {
    this.value = this.value.toUpperCase();
});

joinClassForm.addEventListener('submit', function (event) {
    if (!joinClassForm.checkValidity()) {
        event.preventDefault();
        joinClassForm.reportValidity();
    }
});