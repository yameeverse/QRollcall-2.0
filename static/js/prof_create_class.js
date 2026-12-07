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

    if (menuToggle && sidebar) {

        menuToggle.addEventListener("click", function (event) {
            event.stopPropagation();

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
    // CREATE CLASS FORM VALIDATION
    // ========================================

    const createClassForm = document.getElementById("createClassForm");

    if (createClassForm) {

        createClassForm.addEventListener("submit", function (event) {

            if (!createClassForm.checkValidity()) {
                event.preventDefault();
                createClassForm.reportValidity();
            }

        });

    }

});