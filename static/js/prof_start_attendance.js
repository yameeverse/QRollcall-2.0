
document.addEventListener("DOMContentLoaded", function () {

    const searchInput = document.getElementById("classSearch");
    const clearSearch = document.getElementById("clearSearch");
    const classOptions = document.querySelectorAll(".class-option");
    const noSearchResults = document.getElementById("noSearchResults");
    const selectedClassText = document.getElementById("selectedClassText");
    const selectedClassInfo = document.querySelector(".selected-class-info");
    const startScanningBtn = document.getElementById("startScanningBtn");

    // ========================================
    // SEARCH CLASSES
    // ========================================

    function searchClasses() {

        const searchValue = searchInput.value.toLowerCase().trim();
        let visibleCount = 0;

        classOptions.forEach(function (option) {

            const classText = option.textContent.toLowerCase();
            const matches = classText.includes(searchValue);

            option.style.display = matches ? "block" : "none";

            if (matches) {
                visibleCount++;
            }

        });

        if (noSearchResults) {
            noSearchResults.style.display =
                classOptions.length > 0 && visibleCount === 0
                    ? "block"
                    : "none";
        }

        searchInput.parentElement.classList.toggle(
            "has-value",
            searchValue !== ""
        );

    }


    // ========================================
    // UPDATE SELECTED CLASS
    // ========================================

    function updateSelectedClass() {

        const selected = document.querySelector(
            'input[name="class_id"]:checked'
        );

        if (!selected) {

            selectedClassText.textContent = "No class selected";
            selectedClassInfo.classList.remove("has-selection");
            startScanningBtn.disabled = true;

            return;

        }

        const selectedOption = selected.closest(".class-option");

        const classCode = selectedOption.querySelector(
            ".class-subject-code"
        ).textContent.trim();

        const className = selectedOption.querySelector(
            ".class-subject-name"
        ).textContent.trim();

        const section = selectedOption.querySelector(
            ".class-section"
        ).textContent.trim();

        selectedClassText.textContent =
            "Selected: " + classCode + " - " + className + " (" + section + ")";

        selectedClassInfo.classList.add("has-selection");

        startScanningBtn.disabled = false;

    }


    // ========================================
    // SEARCH EVENT
    // ========================================

    if (searchInput) {
        searchInput.addEventListener("input", searchClasses);
    }


    // ========================================
    // CLEAR SEARCH
    // ========================================

    if (clearSearch && searchInput) {

        clearSearch.addEventListener("click", function () {

            searchInput.value = "";

            searchClasses();

            searchInput.focus();

        });

    }


    // ========================================
    // CLASS SELECTION
    // ========================================

    classOptions.forEach(function (option) {

        const radio = option.querySelector(
            'input[name="class_id"]'
        );

        option.addEventListener("click", function () {

            if (radio) {

                radio.checked = true;

                updateSelectedClass();

            }

        });

        if (radio) {
            radio.addEventListener("change", updateSelectedClass);
        }

    });


    // ========================================
    // INITIAL STATE
    // ========================================

    searchClasses();
    updateSelectedClass();

});
