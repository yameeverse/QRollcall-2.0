
document.addEventListener("DOMContentLoaded", function () {

    const currentDate = document.getElementById("currentDate");
    const menuToggle = document.getElementById("menuToggle");
    const sidebar = document.getElementById("sidebar");
    const navLinks = document.querySelectorAll(".sidebar-nav .nav-link");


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

        // TOGGLE SIDEBAR

        menuToggle.addEventListener("click", function () {

            sidebar.classList.toggle("show");

            document.body.classList.toggle(
                "sidebar-open",
                sidebar.classList.contains("show")
            );

        });


        // CLOSE WHEN CLICKING OUTSIDE

        document.addEventListener("click", function (event) {

            const clickedInsideSidebar = sidebar.contains(event.target);
            const clickedMenuButton = menuToggle.contains(event.target);

            if (
                sidebar.classList.contains("show") &&
                !clickedInsideSidebar &&
                !clickedMenuButton
            ) {

                closeSidebar();

            }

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


        // CLOSE WHEN SCREEN BECOMES DESKTOP SIZE

        window.addEventListener("resize", function () {

            if (window.innerWidth > 760) {

                closeSidebar();

            }

        });

    }


    // ========================================
    // SIDEBAR NAVIGATION
    // ========================================

    navLinks.forEach(function (link) {

        link.addEventListener("click", function () {

            closeSidebar();

            // Keep the default link behavior.
            // Flask will open the page specified by href.

        });

    });


});
