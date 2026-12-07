document.addEventListener("DOMContentLoaded", function () {

    // ========================================
    // CURRENT DATE
    // ========================================

    const currentDate = document.getElementById("currentDate");

    if (currentDate) {
        const today = new Date();

        currentDate.textContent = today.toLocaleDateString("en-PH", {
            weekday: "long",
            year: "numeric",
            month: "long",
            day: "numeric"
        });
    }


    // ========================================
    // SIDEBAR MENU
    // ========================================

    const menuToggle = document.getElementById("menuToggle");
    const sidebar = document.getElementById("sidebar");

    if (menuToggle && sidebar) {

        menuToggle.addEventListener("click", function () {
            sidebar.classList.toggle("show");
            document.body.classList.toggle("sidebar-open");
        });

        document.addEventListener("click", function (event) {

            if (
                window.innerWidth <= 760 &&
                sidebar.classList.contains("show") &&
                !sidebar.contains(event.target) &&
                !menuToggle.contains(event.target)
            ) {
                sidebar.classList.remove("show");
                document.body.classList.remove("sidebar-open");
            }

        });

        const sidebarLinks = sidebar.querySelectorAll(".nav-link");

        sidebarLinks.forEach(function (link) {

            link.addEventListener("click", function () {
                sidebar.classList.remove("show");
                document.body.classList.remove("sidebar-open");
            });

        });

        window.addEventListener("resize", function () {

            if (window.innerWidth > 760) {
                sidebar.classList.remove("show");
                document.body.classList.remove("sidebar-open");
            }

        });

    }


    // ========================================
    // EDIT PROFILE
    // ========================================

    const editProfileBtn = document.getElementById("editProfileBtn");
    const cancelEditBtn = document.getElementById("cancelEditBtn");
    const editProfileForm = document.getElementById("editProfileForm");
    const profileEditActions = document.getElementById("profileEditActions");
    const saveProfileBtn = document.getElementById("saveProfileBtn");

    const editableFields = [
        document.getElementById("firstName"),
        document.getElementById("middleName"),
        document.getElementById("lastName"),
        document.getElementById("emailAddress")
    ];

    let originalValues = {};

    function enableEditing() {

        originalValues = {};

        editableFields.forEach(function (field) {

            if (field) {
                originalValues[field.id] = field.value;
                field.readOnly = false;
            }

        });

        if (profileEditActions) {
            profileEditActions.classList.add("show");
        }

        if (editProfileBtn) {
            editProfileBtn.style.display = "none";
        }

        if (editableFields[0]) {
            editableFields[0].focus();
        }

    }

    function cancelEditing() {

        editableFields.forEach(function (field) {

            if (field) {
                field.value = originalValues[field.id] || "";
                field.readOnly = true;
            }

        });

        if (profileEditActions) {
            profileEditActions.classList.remove("show");
        }

        if (editProfileBtn) {
            editProfileBtn.style.display = "inline-flex";
        }

    }

    if (editProfileBtn) {
        editProfileBtn.addEventListener("click", enableEditing);
    }

    if (cancelEditBtn) {
        cancelEditBtn.addEventListener("click", cancelEditing);
    }

    if (editProfileForm) {

        editProfileForm.addEventListener("submit", function () {

            if (saveProfileBtn) {
                saveProfileBtn.disabled = true;
                saveProfileBtn.innerHTML =
                    '<i class="fa-solid fa-spinner fa-spin"></i> Saving...';
            }

        });

    }


    // ========================================
    // PROFILE PICTURE PREVIEW
    // ========================================

    const profilePictureInput = document.getElementById("profilePictureInput");
    const profilePicturePreview = document.getElementById("profilePicturePreview");
    const profileInitial = document.getElementById("profileInitial");
    const selectedFileName = document.getElementById("selectedFileName");
    const profilePictureForm = document.getElementById("profilePictureForm");

    if (profilePictureInput) {

        profilePictureInput.addEventListener("change", function () {

            const file = this.files[0];

            if (!file) {
                return;
            }

            const allowedTypes = [
                "image/jpeg",
                "image/png",
                "image/webp"
            ];

            if (!allowedTypes.includes(file.type)) {

                alert("Please select a JPG, JPEG, PNG, or WEBP image.");

                this.value = "";

                return;
            }

            if (file.size > 2 * 1024 * 1024) {

                alert("The selected image must not exceed 2 MB.");

                this.value = "";

                return;
            }

            if (selectedFileName) {
                selectedFileName.textContent = file.name;
            }

            const reader = new FileReader();

            reader.onload = function (event) {

                if (profilePicturePreview) {

                    profilePicturePreview.src = event.target.result;
                    profilePicturePreview.classList.remove("hidden-preview");
                    profilePicturePreview.style.display = "block";

                }

                if (profileInitial) {
                    profileInitial.style.display = "none";
                }

            };

            reader.readAsDataURL(file);

        });

    }


    // ========================================
    // PROFILE PICTURE FORM
    // ========================================

    if (profilePictureForm) {

        profilePictureForm.addEventListener("submit", function (event) {

            if (!profilePictureInput || !profilePictureInput.files.length) {

                event.preventDefault();

                alert("Please choose a profile picture first.");

            }

        });

    }


    // ========================================
    // REMOVE PROFILE PICTURE
    // ========================================

    const removeProfilePictureForm =
        document.getElementById("removeProfilePictureForm");

    if (removeProfilePictureForm) {

        removeProfilePictureForm.addEventListener("submit", function (event) {

            const confirmed = confirm(
                "Are you sure you want to remove your profile picture?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    }

});