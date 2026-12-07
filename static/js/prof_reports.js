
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
    // DATE FILTER VALIDATION
    // ========================================

    const reportFilterForm = document.getElementById("reportFilterForm");
    const startDate = document.getElementById("start_date");
    const endDate = document.getElementById("end_date");

    if (reportFilterForm && startDate && endDate) {

        reportFilterForm.addEventListener("submit", function (event) {

            if (
                startDate.value &&
                endDate.value &&
                startDate.value > endDate.value
            ) {
                event.preventDefault();

                alert("The start date cannot be later than the end date.");
            }

        });

        startDate.addEventListener("change", function () {
            endDate.min = startDate.value;
        });

        endDate.addEventListener("change", function () {
            startDate.max = endDate.value;
        });
    }


    // ========================================
    // ATTENDANCE BREAKDOWN BARS
    // ========================================

    const progressBars = document.querySelectorAll(".progress-fill");

    progressBars.forEach(function (bar) {

        let percentage = Number(bar.dataset.percentage);

        if (Number.isNaN(percentage)) {
            percentage = 0;
        }

        percentage = Math.max(0, Math.min(100, percentage));

        bar.style.width = percentage + "%";

    });


    // ========================================
    // EXPORT CLASS REPORT TO CSV
    // ========================================

    const exportButton = document.getElementById("exportReport");
    const reportTable = document.getElementById("classReportTable");

    if (exportButton && reportTable) {

        exportButton.addEventListener("click", function () {

            const rows = reportTable.querySelectorAll("thead tr, tbody tr");
            const csvRows = [];

            let hasData = false;

            rows.forEach(function (row) {

                const cells = row.querySelectorAll("th, td");
                const rowData = [];

                cells.forEach(function (cell) {

                    let text = cell.innerText
                        .replace(/\s+/g, " ")
                        .trim();

                    text = text.replace(/"/g, '""');

                    rowData.push('"' + text + '"');

                });

                if (rowData.length > 0) {

                    csvRows.push(rowData.join(","));

                    if (row.closest("tbody") && !row.querySelector(".empty-report")) {
                        hasData = true;
                    }
                }

            });

            if (!hasData) {
                alert("There are no attendance records to export.");
                return;
            }

            const csvContent = "\uFEFF" + csvRows.join("\n");

            const file = new Blob([csvContent], {
                type: "text/csv;charset=utf-8;"
            });

            const fileURL = URL.createObjectURL(file);

            const downloadLink = document.createElement("a");

            downloadLink.href = fileURL;
            downloadLink.download = "qrollcall_attendance_report.csv";

            document.body.appendChild(downloadLink);
            downloadLink.click();

            document.body.removeChild(downloadLink);

            URL.revokeObjectURL(fileURL);

        });
    }

});
