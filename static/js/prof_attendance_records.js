document.addEventListener("DOMContentLoaded", function () {

    const currentDate = document.getElementById("currentDate");
    const menuToggle = document.getElementById("menuToggle");
    const sidebar = document.getElementById("sidebar");

    const searchInput = document.getElementById("recordSearch");
    const statusFilter = document.getElementById("statusFilter");

    const sessionRows = document.querySelectorAll(".record-row");
    const noResults = document.getElementById("noResults");
    const recordsTable = document.getElementById("recordsTable");


    // ========================================
    // CURRENT DATE
    // ========================================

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


        // CLOSE WHEN CLICKING OUTSIDE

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


        // CLOSE WHEN CLICKING A NAVIGATION LINK

        const navLinks = sidebar.querySelectorAll(".nav-link");

        navLinks.forEach(function (link) {

            link.addEventListener("click", function () {

                closeSidebar();

            });

        });


        // CLOSE WHEN PRESSING ESCAPE

        document.addEventListener("keydown", function (event) {

            if (
                event.key === "Escape" &&
                sidebar.classList.contains("show")
            ) {

                closeSidebar();

            }

        });


        // CLOSE WHEN RESIZING TO DESKTOP

        window.addEventListener("resize", function () {

            if (window.innerWidth > 760) {

                closeSidebar();

            }

        });

    }


    // ========================================
    // SEARCH AND STATUS FILTER
    // ========================================

    function filterSessions() {

        if (!sessionRows.length) {
            return;
        }

        const searchText = searchInput
            ? searchInput.value.toLowerCase().trim()
            : "";

        const selectedStatus = statusFilter
            ? statusFilter.value.toLowerCase()
            : "all";

        let visibleCount = 0;


        sessionRows.forEach(function (row) {

            const rowText = row.textContent.toLowerCase();

            const rowStatus = row.dataset.status
                ? row.dataset.status.toLowerCase()
                : "";

            const matchesSearch = rowText.includes(searchText);

            const matchesStatus =
                selectedStatus === "all" ||
                rowStatus === selectedStatus;


            if (matchesSearch && matchesStatus) {

                row.style.display = "";
                visibleCount++;

            } else {

                row.style.display = "none";

            }

        });


        // SHOW OR HIDE NO RESULTS

        if (noResults) {

            noResults.style.display =
                visibleCount === 0 ? "block" : "none";

        }


        // SHOW OR HIDE TABLE

        if (recordsTable) {

            recordsTable.style.display =
                visibleCount === 0 ? "none" : "";

        }

    }


    if (searchInput) {

        searchInput.addEventListener("input", filterSessions);

    }


    if (statusFilter) {

        statusFilter.addEventListener("change", filterSessions);

    }

});