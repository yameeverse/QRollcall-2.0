
document.addEventListener("DOMContentLoaded", function () {

    // ========================================
    // CURRENT DATE
    // ========================================

    const currentDate = document.getElementById("currentDate");

    if (currentDate) {
        currentDate.textContent = new Date().toLocaleDateString("en-US", {
            weekday: "long",
            month: "long",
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
        });


        // CLOSE SIDEBAR WHEN CLICKING OUTSIDE

        document.addEventListener("click", function (event) {

            if (
                window.innerWidth <= 760 &&
                sidebar.classList.contains("show") &&
                !sidebar.contains(event.target) &&
                !menuToggle.contains(event.target)
            ) {
                sidebar.classList.remove("show");
            }

        });


        // CLOSE SIDEBAR AFTER SELECTING A MENU LINK

        const navLinks = sidebar.querySelectorAll(".nav-link");

        navLinks.forEach(function (link) {

            link.addEventListener("click", function () {

                if (window.innerWidth <= 760) {
                    sidebar.classList.remove("show");
                }

            });

        });


        // RESET SIDEBAR WHEN RESIZING TO DESKTOP

        window.addEventListener("resize", function () {

            if (window.innerWidth > 760) {
                sidebar.classList.remove("show");
            }

        });

    }

});
