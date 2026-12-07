
document.addEventListener("DOMContentLoaded", function () {

    // ========================================
    // CURRENT DATE
    // ========================================

    const currentDate = document.getElementById("currentDate");

    if (currentDate) {

        const today = new Date();

        currentDate.textContent = today.toLocaleDateString("en-PH", {
            weekday: "long",
            month: "long",
            day: "numeric",
            year: "numeric"
        });

    }


    // ========================================
    // MOBILE SIDEBAR
    // ========================================

    const sidebar = document.getElementById("sidebar");
    const menuToggle = document.getElementById("menuToggle");

    if (sidebar && menuToggle) {

        menuToggle.addEventListener("click", function () {

            sidebar.classList.toggle("show");
            document.body.classList.toggle("sidebar-open");

        });


        // CLOSE SIDEBAR WHEN CLICKING OUTSIDE

        document.addEventListener("click", function (event) {

            const clickedInsideSidebar = sidebar.contains(event.target);
            const clickedMenuButton = menuToggle.contains(event.target);

            if (
                window.innerWidth <= 760 &&
                !clickedInsideSidebar &&
                !clickedMenuButton
            ) {

                sidebar.classList.remove("show");
                document.body.classList.remove("sidebar-open");

            }

        });


        // CLOSE SIDEBAR AFTER SELECTING A LINK

        const navLinks = sidebar.querySelectorAll(".nav-link");

        navLinks.forEach(function (link) {

            link.addEventListener("click", function () {

                if (window.innerWidth <= 760) {

                    sidebar.classList.remove("show");
                    document.body.classList.remove("sidebar-open");

                }

            });

        });


        // RESET SIDEBAR WHEN SCREEN SIZE CHANGES

        window.addEventListener("resize", function () {

            if (window.innerWidth > 760) {

                sidebar.classList.remove("show");
                document.body.classList.remove("sidebar-open");

            }

        });

    }


    // ========================================
    // EDIT STUDENT PROFILE
    // ========================================

    const editProfileForm = document.getElementById("editProfileForm");
    const editProfileBtn = document.getElementById("editProfileBtn");
    const cancelEditBtn = document.getElementById("cancelEditBtn");
    const profileEditActions = document.getElementById("profileEditActions");

    const editableFields = [
        document.getElementById("first_name"),
        document.getElementById("middle_name"),
        document.getElementById("last_name"),
        document.getElementById("email")
    ];

    // SAVE ORIGINAL VALUES

    const originalValues = {};

    editableFields.forEach(function (field) {

        if (field) {
            originalValues[field.id] = field.value;
        }

    });


    // UNLOCK PROFILE FIELDS

    if (editProfileBtn && profileEditActions) {

        editProfileBtn.addEventListener("click", function () {

            editableFields.forEach(function (field) {

                if (field) {
                    field.readOnly = false;
                }

            });

            editProfileBtn.hidden = true;
            profileEditActions.hidden = false;

            if (editableFields[0]) {
                editableFields[0].focus();
            }

        });

    }


    // CANCEL EDITING

    if (cancelEditBtn) {

        cancelEditBtn.addEventListener("click", function () {

            editableFields.forEach(function (field) {

                if (field) {

                    field.value = originalValues[field.id];
                    field.readOnly = true;

                }

            });

            if (editProfileBtn) {
                editProfileBtn.hidden = false;
            }

            if (profileEditActions) {
                profileEditActions.hidden = true;
            }

        });

    }


    // PREVENT DOUBLE SUBMISSION

    if (editProfileForm) {

        editProfileForm.addEventListener("submit", function () {

            const saveButton = editProfileForm.querySelector(".save-profile-btn");

            if (saveButton) {

                saveButton.disabled = true;
                saveButton.textContent = "Saving...";

            }

        });

    }


    // ========================================
    // PROFILE PICTURE AUTOMATIC UPLOAD
    // ========================================

    const profilePictureInput = document.getElementById("profilePictureInput");
    const profilePictureForm = document.getElementById("profilePictureForm");
    const selectedFileName = document.getElementById("selectedFileName");

    if (profilePictureInput && profilePictureForm) {

        profilePictureInput.addEventListener("change", function () {

            const file = profilePictureInput.files[0];

            if (!file) {
                return;
            }


            // ALLOWED IMAGE TYPES

            const allowedTypes = [
                "image/jpeg",
                "image/png",
                "image/webp"
            ];


            // MAXIMUM FILE SIZE: 2 MB

            const maximumSize = 2 * 1024 * 1024;


            // CHECK FILE TYPE

            if (!allowedTypes.includes(file.type)) {

                alert("Please select a JPG, JPEG, PNG, or WEBP image.");

                profilePictureInput.value = "";
                return;

            }


            // CHECK FILE SIZE

            if (file.size > maximumSize) {

                alert("Your image must not be larger than 2 MB.");

                profilePictureInput.value = "";
                return;

            }


            // AUTOMATICALLY UPLOAD PHOTO

            if (selectedFileName) {

                selectedFileName.textContent = "Uploading: " + file.name;

            }

            profilePictureForm.submit();

        });

    }

});
