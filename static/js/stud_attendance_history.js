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
    // ATTENDANCE SEARCH
    // ========================================

    const historySearch = document.getElementById("historySearch");
    const historyRows = document.querySelectorAll(".history-table tbody tr");

    if (historySearch) {

        historySearch.addEventListener("input", function () {

            const searchValue = this.value.toLowerCase();

            historyRows.forEach(function (row) {

                row.style.display = row.textContent.toLowerCase().includes(searchValue)
                    ? ""
                    : "none";

            });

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

});