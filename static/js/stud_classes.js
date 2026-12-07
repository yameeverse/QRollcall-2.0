
document.addEventListener("DOMContentLoaded", function () {

    // ========================================
    // CURRENT DATE
    // ========================================

    const currentDate = document.getElementById("currentDate");

    if (currentDate) {
        const today = new Date();

        currentDate.textContent = today.toLocaleDateString("en-PH", {
            weekday: "short",
            month: "short",
            day: "numeric",
            year: "numeric"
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

        window.addEventListener("resize", function () {

            if (window.innerWidth > 760) {
                sidebar.classList.remove("show");
                document.body.classList.remove("sidebar-open");
            }

        });
    }


    // ========================================
    // CLASS SEARCH
    // ========================================

    const classSearch = document.getElementById("classSearch");
    const classCards = document.querySelectorAll(".class-card");
    const noSearchResults = document.getElementById("noSearchResults");

    if (classSearch) {

        classSearch.addEventListener("input", function () {

            const searchValue = classSearch.value.toLowerCase().trim();
            let visibleCount = 0;

            classCards.forEach(function (card) {

                const cardText = card.textContent.toLowerCase();

                if (cardText.includes(searchValue)) {
                    card.style.display = "";
                    visibleCount++;
                } else {
                    card.style.display = "none";
                }

            });

            if (noSearchResults) {

                if (classCards.length > 0 && visibleCount === 0) {
                    noSearchResults.style.display = "block";
                } else {
                    noSearchResults.style.display = "none";
                }

            }

        });
    }


    // ========================================
    // CLASS CODE INPUT
    // ========================================

    const classCode = document.getElementById("classCode");

    if (classCode) {

        classCode.addEventListener("input", function () {
            classCode.value = classCode.value.toUpperCase();
        });

    }

});
