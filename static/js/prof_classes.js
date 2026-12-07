
document.addEventListener("DOMContentLoaded", function () {

    // ========================================
    // CURRENT DATE
    // ========================================

    const currentDate = document.getElementById("currentDate");

    if (currentDate) {
        const today = new Date();

        currentDate.textContent = today.toLocaleDateString("en-US", {
            weekday: "long",
            month: "long",
            day: "numeric",
            year: "numeric"
        });
    }


    // ========================================
    // MOBILE SIDEBAR
    // ========================================

    const menuToggle = document.getElementById("menuToggle");
    const sidebar = document.getElementById("sidebar");

    function closeSidebar() {
        if (sidebar) {
            sidebar.classList.remove("show");
        }

        document.body.classList.remove("sidebar-open");
    }

    if (menuToggle && sidebar) {

        menuToggle.addEventListener("click", function (event) {
            event.stopPropagation();

            sidebar.classList.toggle("show");
            document.body.classList.toggle(
                "sidebar-open",
                sidebar.classList.contains("show")
            );
        });


        document.addEventListener("click", function (event) {

            if (
                window.innerWidth <= 760 &&
                sidebar.classList.contains("show") &&
                !sidebar.contains(event.target) &&
                !menuToggle.contains(event.target)
            ) {
                closeSidebar();
            }

        });


        // CLOSE MOBILE SIDEBAR AFTER NAVIGATION
        const sidebarLinks = sidebar.querySelectorAll(".nav-link");

        sidebarLinks.forEach(function (link) {

            link.addEventListener("click", function () {
                closeSidebar();
            });

        });


        window.addEventListener("resize", function () {

            if (window.innerWidth > 760) {
                closeSidebar();
            }

        });

    }


    // ========================================
    // CLASS SEARCH AND FILTERS
    // ========================================

    const searchInput = document.getElementById("classSearch");
    const programFilter = document.getElementById("programFilter");
    const yearFilter = document.getElementById("yearFilter");
    const sectionFilter = document.getElementById("sectionFilter");

    const classCards = document.querySelectorAll(".class-card");
    const classesGrid = document.getElementById("classesGrid");
    const noResults = document.getElementById("noResults");
    const classCount = document.getElementById("classCount");


    function filterClasses() {

        if (!classCards.length) {
            return;
        }

        const searchText = searchInput
            ? searchInput.value.toLowerCase().trim()
            : "";

        const selectedProgram = programFilter
            ? programFilter.value.toLowerCase()
            : "all";

        const selectedYear = yearFilter
            ? yearFilter.value.toLowerCase()
            : "all";

        const selectedSection = sectionFilter
            ? sectionFilter.value.toLowerCase()
            : "all";

        let visibleCount = 0;


        classCards.forEach(function (card) {

            const cardText = card.textContent.toLowerCase();

            const cardProgram = card.dataset.program || "";
            const cardYear = card.dataset.year || "";
            const cardSection = card.dataset.section || "";

            const matchesSearch = cardText.includes(searchText);

            const matchesProgram =
                selectedProgram === "all" ||
                cardProgram === selectedProgram;

            const matchesYear =
                selectedYear === "all" ||
                cardYear === selectedYear;

            const matchesSection =
                selectedSection === "all" ||
                cardSection === selectedSection;


            if (
                matchesSearch &&
                matchesProgram &&
                matchesYear &&
                matchesSection
            ) {
                card.style.display = "";
                visibleCount++;
            } else {
                card.style.display = "none";
            }

        });


        // UPDATE CLASS COUNT
        if (classCount) {
            classCount.textContent =
                visibleCount +
                (visibleCount === 1 ? " Class" : " Classes");
        }


        // SHOW OR HIDE NO RESULTS MESSAGE
        if (noResults) {
            noResults.style.display =
                visibleCount === 0 ? "block" : "none";
        }


        // HIDE GRID WHEN THERE ARE NO MATCHING CLASSES
        if (classesGrid) {
            classesGrid.style.display =
                visibleCount === 0 ? "none" : "grid";
        }

    }


    // SEARCH EVENT
    if (searchInput) {
        searchInput.addEventListener("input", filterClasses);
    }


    // FILTER EVENTS
    if (programFilter) {
        programFilter.addEventListener("change", filterClasses);
    }

    if (yearFilter) {
        yearFilter.addEventListener("change", filterClasses);
    }

    if (sectionFilter) {
        sectionFilter.addEventListener("change", filterClasses);
    }

});
